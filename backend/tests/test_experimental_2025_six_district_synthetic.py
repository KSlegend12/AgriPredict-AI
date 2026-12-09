"""
Automated scientific & regression tests for the isolated 2025 six-district
synthetic-expanded cotton yield hindcast experiment.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


REPO_ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = REPO_ROOT / "backend" / "ml" / "experiments" / "experimental_2025_six_district_synthetic"

SIX_DISTRICTS = ["Akola", "Amravati", "Buldhana", "Nagpur", "Wardha", "Washim"]
PROTECTED_HASHES = {
    REPO_ROOT / "data" / "vidarbha_cotton_model_ready_1997_2024.csv": (
        "1430370e066b41431cc164fb6f12759f7d1e97bb1cb4f590f77cad2b4ee53091"
    ),
    REPO_ROOT / "backend" / "ml" / "artifacts" / "final_model.pkl": (
        "3b0c2fda194cd923e4957b4637f3a97e5df3fd885623c9eb182588dca816bd8e"
    ),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def test_protected_production_files_untouched():
    for path, expected_hash in PROTECTED_HASHES.items():
        assert path.exists(), f"Missing protected file: {path}"
        assert sha256_file(path) == expected_hash, f"Hash mismatch for protected file: {path}"


def test_strict_six_district_scope_zero_yavatmal():
    datasets = [
        (EXP_DIR / "six_district_real_1997_2024.csv", 166),
        (EXP_DIR / "six_district_existing_synth_provenance_filtered.csv", 1024),
        (EXP_DIR / "six_district_biophysical_synth_1997_2024.csv", 1166),
        (EXP_DIR / "2025_six_district_predictions.csv", 6),
    ]
    for csv_path, expected_rows in datasets:
        assert csv_path.exists(), f"Missing deliverable CSV: {csv_path}"
        df = pd.read_csv(csv_path)
        assert len(df) == expected_rows
        assert "Yavatmal" not in set(df["district"].unique())
        assert set(df["district"].unique()) == set(SIX_DISTRICTS)


def test_anchor_leakage_audit_and_strict_cv_isolation():
    audit = json.loads((EXP_DIR / "provenance_and_leakage_audit.json").read_text(encoding="utf-8"))
    plus_audit = audit["plus_1000_synthetic_audit"]
    assert plus_audit["total_rows_7dist"] == 1194
    assert plus_audit["total_rows_6dist"] == 1024
    assert plus_audit["real_rows_6dist"] == 166
    assert plus_audit["synthetic_rows_6dist"] == 858
    assert plus_audit["yavatmal_rows_excluded"] == 170
    assert plus_audit["synthetic_rows_with_max_anchor_gt_year"] == 1000

    # Verify every 6-district synthetic row in filtered file has max_anchor_year <= 2023 (< 2024 and < 2025)
    df_ex = pd.read_csv(EXP_DIR / "six_district_existing_synth_provenance_filtered.csv")
    synth_rows = df_ex[df_ex["target_source_detail"].astype(str).str.contains("SYNTHETIC")]
    anchor_pat = re.compile(r"Anchors:\s*([A-Za-z]+)\s+(\d{4})\s+and\s+(\d{4})")
    for _, row in synth_rows.iterrows():
        m = anchor_pat.search(str(row["target_note"]))
        assert m is not None
        assert m.group(1) in SIX_DISTRICTS
        max_anchor = max(int(m.group(2)), int(m.group(3)))
        assert max_anchor <= 2023

    # Verify CV strictly ran on 2011-2023 (never touching 2024 or 2025) and validated on 6 real rows/fold
    folds_df = pd.read_csv(EXP_DIR / "cv_2011_2023_folds.csv")
    assert sorted(folds_df["fold_year"].unique().tolist()) == list(range(2011, 2024))
    assert 2024 not in set(folds_df["fold_year"].unique())
    assert 2025 not in set(folds_df["fold_year"].unique())
    assert (folds_df["n_val"] == 6).all()


def test_pre_2024_lock_before_2025_benchmark_access():
    locked = json.loads((EXP_DIR / "locked_model_config.json").read_text(encoding="utf-8"))
    assert locked["excluded_from_selection"] == [2024, 2025]
    assert locked["benchmark_2025_accessed_before_lock"] is False
    assert locked["district_scope"] == SIX_DISTRICTS
    assert locked["excluded_districts"] == ["Yavatmal"]
    assert locked["feature_count"] == 36

    summary_df = pd.read_csv(EXP_DIR / "cv_2011_2023_summary.csv")
    rank1 = summary_df.sort_values("cv_rank").iloc[0]
    assert str(rank1["model_name"]) == locked["model_name"]
    assert str(rank1["strategy"]) == locked["strategy"]
    assert float(rank1["synthetic_weight"]) == float(locked["synthetic_weight"])
    assert abs(float(rank1["oof_mae"]) - float(locked["cv_oof_mae"])) < 1e-6


def test_36_feature_schema_pre_2025_lags_and_reproducible_2025_metrics():
    locked = json.loads((EXP_DIR / "locked_model_config.json").read_text(encoding="utf-8"))
    features = locked["features"]
    assert len(features) == 36

    df_in = pd.read_csv(REPO_ROOT / "data" / "cotton_2025_experimental_model_input.csv")
    df_bench = pd.read_csv(REPO_ROOT / "data" / "cotton_2025_experimental_predictions.csv")
    df_real = pd.read_csv(EXP_DIR / "six_district_real_1997_2024.csv")

    df_in_6 = df_in[df_in["district"].isin(SIX_DISTRICTS)].sort_values("district").reset_index(drop=True)
    df_bench_6 = df_bench[df_bench["district"].isin(SIX_DISTRICTS)].sort_values("district").reset_index(drop=True)
    assert list(df_in_6[features].columns) == features
    assert int(df_in_6[features].isna().sum().sum()) == 0

    # Verify pre-2025 lag values match 2022-2024 real targets
    for _, row in df_in_6.iterrows():
        d_hist = df_real[df_real["district"] == row["district"]].set_index("year")["yield_target_kg_ha"]
        assert abs(float(row["previous_year_yield_kg_ha"]) - float(d_hist.loc[2024])) < 1e-4
        assert abs(float(row["previous_2year_yield_kg_ha"]) - float(d_hist.loc[2023])) < 1e-4
        assert abs(float(row["rolling_3yr_yield_mean_kg_ha"]) - float(d_hist.loc[[2022, 2023, 2024]].mean())) < 1e-4

    # Re-predict using saved joblib artifact and check exact parity + metric math
    model_path = EXP_DIR / "locked_experimental_2025_model.joblib"
    assert sha256_file(model_path) == locked["locked_model_artifact_sha256"]
    pipe = joblib.load(model_path)
    y_pred = pipe.predict(df_in_6[features])
    y_true = df_bench_6["third_advance_estimate_2025_26_kg_ha"].astype(float).values

    saved_preds = pd.read_csv(EXP_DIR / "2025_six_district_predictions.csv").sort_values("district").reset_index(drop=True)
    assert np.allclose(np.round(y_pred, 2), saved_preds["predicted_yield_kg_ha"].values, atol=1e-2)
    assert np.allclose(y_true, saved_preds["actual_third_advance_kg_ha"].values, atol=1e-2)

    for _, prow in saved_preds.iterrows():
        signed = prow["predicted_yield_kg_ha"] - prow["actual_third_advance_kg_ha"]
        assert abs(prow["signed_error_kg_ha"] - round(signed, 2)) <= 0.02
        assert abs(prow["absolute_error_kg_ha"] - round(abs(signed), 2)) <= 0.02
        pct = abs(signed) / prow["actual_third_advance_kg_ha"] * 100.0
        assert abs(prow["percentage_error_pct"] - round(pct, 2)) <= 0.02

    metrics_json = json.loads((EXP_DIR / "2025_six_district_metrics.json").read_text(encoding="utf-8"))
    overall = metrics_json["overall_metrics_six_district"]
    assert abs(overall["mae"] - float(mean_absolute_error(y_true, y_pred))) < 1e-5
    assert abs(overall["rmse"] - math.sqrt(float(mean_squared_error(y_true, y_pred)))) < 1e-5
    assert abs(overall["r2"] - float(r2_score(y_true, y_pred))) < 1e-5
    expected_mape = float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0)
    assert abs(overall["mape"] - expected_mape) < 1e-5
