"""Automated verification tests for research-only production_candidate_evaluation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EVAL_DIR = PROJECT_ROOT / "backend" / "ml" / "experiments" / "production_candidate_evaluation"

APPROVED_DISTRICTS = ["Akola", "Amravati", "Buldhana", "Nagpur", "Wardha", "Washim"]
CV_YEARS = list(range(2011, 2024))
MODEL_IDS = [
    "Prod_GradientBoosting_6D",
    "UI_Thermal_Ridge_6D",
    "Locked_2025_Exp_HGB_w0.10",
    "Candidate_Yield_Anomaly_HGB_reg",
]

PROTECTED_HASHES = {
    PROJECT_ROOT / "backend" / "ml" / "artifacts" / "final_model.pkl": (
        "3b0c2fda194cd923e4957b4637f3a97e5df3fd885623c9eb182588dca816bd8e"
    ),
    PROJECT_ROOT / "backend" / "data" / "vidarbha_cotton_model_ready_1997_2024.csv": (
        "1430370e066b41431cc164fb6f12759f7d1e97bb1cb4f590f77cad2b4ee53091"
    ),
    PROJECT_ROOT / "data" / "vidarbha_cotton_model_ready_1997_2024.csv": (
        "1430370e066b41431cc164fb6f12759f7d1e97bb1cb4f590f77cad2b4ee53091"
    ),
    PROJECT_ROOT
    / "backend"
    / "ml"
    / "experiments"
    / "experimental_2025_six_district_synthetic"
    / "locked_experimental_2025_model.joblib": (
        "01a755e83fe0303b22c0bdfacfeb6b5882ccba2edbe8c70924970f71cbb8b05e"
    ),
    PROJECT_ROOT
    / "backend"
    / "ml"
    / "experiments"
    / "experimental_2025_six_district_synthetic"
    / "2025_six_district_predictions.csv": (
        "967127904ac4e7af7ae6567913e7ecb1edfce1db7a4fb9926c6f4d461ba5ea4c"
    ),
    PROJECT_ROOT
    / "backend"
    / "ml"
    / "experiments"
    / "experimental_2025_six_district_synthetic"
    / "2025_six_district_metrics.json": (
        "a80d34381ce91fd9beecf2b877d83f7c76f0dfe76bd3fdebafa140b6a3b31903"
    ),
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def test_protected_artifacts_unchanged() -> None:
    for path, expected in PROTECTED_HASHES.items():
        assert path.exists(), f"Missing protected file: {path}"
        assert _sha256(path) == expected, f"Protected hash modified for {path}"


def test_strict_six_district_scope_and_real_only_targets() -> None:
    oof = pd.read_csv(EVAL_DIR / "oof_predictions.csv")
    dist_df = pd.read_csv(EVAL_DIR / "district_comparison.csv")
    audit = json.loads((EVAL_DIR / "provenance_and_leakage_audit.json").read_text(encoding="utf-8"))

    assert len(oof) == 78
    assert sorted(oof["district"].unique().tolist()) == sorted(APPROVED_DISTRICTS)
    assert "Yavatmal" not in set(oof["district"].unique())
    assert sorted(dist_df["district"].unique().tolist()) == sorted(APPROVED_DISTRICTS)
    assert "Yavatmal" not in set(dist_df["district"].unique())
    assert not oof["is_synthetic_target"].astype(bool).any()

    prov = audit["data_provenance_and_scope"]
    assert prov["approved_districts"] == APPROVED_DISTRICTS
    assert prov["excluded_district"] == "Yavatmal"
    assert prov["cv_validation_real_only_rows"] == 78
    assert prov["cv_validation_synthetic_target_rows"] == 0
    assert prov["years_2024_or_2025_accessed"] is False


def test_chronological_fold_integrity_and_no_future_access() -> None:
    oof = pd.read_csv(EVAL_DIR / "oof_predictions.csv")
    yr_df = pd.read_csv(EVAL_DIR / "year_comparison.csv")
    audit = json.loads((EVAL_DIR / "provenance_and_leakage_audit.json").read_text(encoding="utf-8"))

    assert sorted(oof["year"].unique().tolist()) == CV_YEARS
    assert sorted(yr_df["year"].unique().tolist()) == CV_YEARS
    assert 2024 not in set(oof["year"].unique())
    assert 2025 not in set(oof["year"].unique())
    assert oof["base_exp_dist_mean"].notna().all()
    assert oof["rolling_3yr_yield_mean_kg_ha"].notna().all()

    folds = audit["fold_by_fold_audit"]
    assert len(folds) == 13
    for fold in folds:
        ty = fold["fold_year"]
        assert fold["max_train_real_year"] < ty
        if fold["max_train_synth_anchor_year"] is not None:
            assert fold["max_train_synth_anchor_year"] < ty
        assert fold["n_val_real"] == 6


def test_pooled_and_stratified_outputs_complete_and_exact() -> None:
    pooled = pd.read_csv(EVAL_DIR / "pooled_comparison.csv")
    dist_df = pd.read_csv(EVAL_DIR / "district_comparison.csv")
    yr_df = pd.read_csv(EVAL_DIR / "year_comparison.csv")
    reg_df = pd.read_csv(EVAL_DIR / "regime_comparison.csv")
    audit = json.loads((EVAL_DIR / "provenance_and_leakage_audit.json").read_text(encoding="utf-8"))

    assert sorted(pooled["model_id"].tolist()) == sorted(MODEL_IDS)
    assert (pooled["n_obs"] == 78).all()
    assert len(dist_df) == 6 * len(MODEL_IDS)
    assert (dist_df["n_obs"] == 13).all()
    assert len(yr_df) == 13 * len(MODEL_IDS)
    assert (yr_df["n_obs"] == 6).all()

    for rtype in ["yield_regime", "anomaly_regime"]:
        sub = reg_df[reg_df["regime_type"] == rtype]
        for mid in MODEL_IDS:
            assert int(sub[sub["model_id"] == mid]["n_obs"].sum()) == 78

    cand = pooled[pooled["model_id"] == "Candidate_Yield_Anomaly_HGB_reg"].iloc[0]
    locked = pooled[pooled["model_id"] == "Locked_2025_Exp_HGB_w0.10"].iloc[0]
    assert abs(float(cand["mae_kg_ha"]) - 101.311109) < 1e-4
    assert abs(float(cand["rmse_kg_ha"]) - 144.166927) < 1e-4
    assert abs(float(locked["mae_kg_ha"]) - 109.957306) < 1e-4
    assert abs(float(locked["rmse_kg_ha"]) - 147.760714) < 1e-4

    # Verify statistical significance flag strictly reflects whether bootstrap CI excludes 0
    for item in audit["statistical_uncertainty_year_cluster_bootstrap"]:
        crosses_zero = item["delta_mae_ci95_low"] <= 0.0 <= item["delta_mae_ci95_high"]
        assert item["delta_mae_ci_crosses_zero"] is crosses_zero
        assert item["statistically_significant_alpha_0_05"] is (not crosses_zero)
