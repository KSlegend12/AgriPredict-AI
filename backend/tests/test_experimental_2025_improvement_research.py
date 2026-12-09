"""Automated verification tests for experimental_2025_improvement_research."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = PROJECT_ROOT / "backend" / "ml" / "experiments" / "experimental_2025_improvement_research"

APPROVED_DISTRICTS = ["Akola", "Amravati", "Buldhana", "Nagpur", "Wardha", "Washim"]
CV_YEARS = list(range(2011, 2024))

PROTECTED_KNOWN_HASHES = {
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


def test_protected_artifacts_intact() -> None:
    manifest = json.loads((EXP_DIR / "experiment_manifest.json").read_text(encoding="utf-8"))
    assert manifest["protected_artifacts_unchanged"] is True
    assert manifest["protected_artifacts_sha256_before"] == manifest["protected_artifacts_sha256_after"]
    for path, expected in PROTECTED_KNOWN_HASHES.items():
        assert _sha256(path) == expected


def test_strict_six_district_and_pre2024_isolation() -> None:
    oof = pd.read_csv(EXP_DIR / "oof_predictions.csv")
    dist_df = pd.read_csv(EXP_DIR / "district_comparison.csv")
    yr_df = pd.read_csv(EXP_DIR / "year_comparison.csv")
    audit = json.loads((EXP_DIR / "uncertainty_and_audit.json").read_text(encoding="utf-8"))

    assert len(oof) == 78
    assert sorted(oof["district"].unique().tolist()) == sorted(APPROVED_DISTRICTS)
    assert "Yavatmal" not in set(oof["district"].unique())
    assert sorted(dist_df["district"].unique().tolist()) == sorted(APPROVED_DISTRICTS)
    assert sorted(oof["year"].unique().tolist()) == CV_YEARS
    assert sorted(yr_df["year"].unique().tolist()) == CV_YEARS
    assert 2024 not in set(oof["year"].unique())
    assert 2025 not in set(oof["year"].unique())
    assert not oof["is_synthetic_target"].astype(bool).any()

    rules = audit["strict_scope_and_rules"]
    assert rules["approved_districts"] == APPROVED_DISTRICTS
    assert rules["excluded_district"] == "Yavatmal"
    assert rules["n_real_oof_targets"] == 78
    assert rules["n_synthetic_validation_targets"] == 0
    assert rules["years_2024_or_2025_accessed"] is False
    assert rules["arbitrary_district_offsets_used"] is False


def test_fold_causality_and_reference_reproduction() -> None:
    pooled = pd.read_csv(EXP_DIR / "pooled_comparison.csv")
    reg = pd.read_csv(EXP_DIR / "regime_comparison.csv")
    lodo = pd.read_csv(EXP_DIR / "lodo_comparison.csv")
    audit = json.loads((EXP_DIR / "uncertainty_and_audit.json").read_text(encoding="utf-8"))

    assert len(pooled) == 9
    assert (pooled["n_obs"] == 78).all()

    ref1 = pooled[pooled["model_id"] == "Ref1_Locked_2025_Exp_HGB_w0.10"].iloc[0]
    ref2 = pooled[pooled["model_id"] == "Ref2_Yield_Anomaly_HGB_reg"].iloc[0]
    ref3 = pooled[pooled["model_id"] == "Ref3_UI_Thermal_Ridge_6D"].iloc[0]
    assert abs(float(ref1["mae_kg_ha"]) - 109.957306) < 1e-4
    assert abs(float(ref2["mae_kg_ha"]) - 101.311109) < 1e-4
    assert abs(float(ref3["mae_kg_ha"]) - 104.749647) < 1e-4

    folds = audit["fold_by_fold_audit"]
    assert len(folds) == 13
    for f in folds:
        ty = f["fold_year"]
        assert f["max_train_real_year"] < ty
        if f["max_train_synth_anchor_year"] is not None:
            assert f["max_train_synth_anchor_year"] < ty
        assert f["n_val_real"] == 6

    for rtype in ["yield_regime", "anomaly_regime"]:
        sub = reg[reg["regime_type"] == rtype]
        for mid in pooled["model_id"]:
            assert int(sub[sub["model_id"] == mid]["n_obs"].sum()) == 78

    pooled_lodo = lodo[lodo["scope"] == "Pooled_LODO"]
    assert len(pooled_lodo) == 9
    assert (pooled_lodo["n_obs"] == 78).all()


def test_bootstrap_uncertainty_flags_consistent() -> None:
    audit = json.loads((EXP_DIR / "uncertainty_and_audit.json").read_text(encoding="utf-8"))
    for row in audit["year_cluster_bootstrap_uncertainty"]:
        crosses = row["delta_mae_ci95_low"] <= 0.0 <= row["delta_mae_ci95_high"]
        assert row["delta_mae_ci_crosses_zero"] is crosses
        assert row["statistically_significant_mae_alpha_0_05"] is (not crosses)
