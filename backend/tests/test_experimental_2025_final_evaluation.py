"""Verification tests for Phase A/B/C final 2025 candidate evaluation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from backend.ml.experiments.experimental_2025_final_evaluation.run_final_2025_evaluation import (
    BASE_36_FEATURES,
    SIX_DISTRICTS,
    predict_exp5_bundle,
    predict_exp6_bundle,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EVAL_DIR = PROJECT_ROOT / "backend" / "ml" / "experiments" / "experimental_2025_final_evaluation"
INPUT_2025_PATH = PROJECT_ROOT / "data" / "cotton_2025_experimental_model_input.csv"

PROTECTED_KNOWN_HASHES = {
    PROJECT_ROOT / "backend" / "ml" / "artifacts" / "final_model.pkl": (
        "3b0c2fda194cd923e4957b4637f3a97e5df3fd885623c9eb182588dca816bd8e"
    ),
    PROJECT_ROOT / "backend" / "ml" / "artifacts" / "final_cotton_yield_model.joblib": (
        "bd9a128f10b595271d686f074b40a6f129b400ae321a7f857214342855974a5b"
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
    PROJECT_ROOT / "data" / "cotton_2025_experimental_predictions.csv": (
        "2732d9b7e8fbbb7e887d94ac26a8ae2568a5347a83ee9d7b4e9c8310a3231dec"
    ),
    PROJECT_ROOT / "data" / "cotton_2026_experimental_predictions.csv": (
        "1e7258012ea145c368b2bed330906a0832d9ef938cf520a6d73abd426b48af59"
    ),
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def test_protected_artifacts_unchanged() -> None:
    gate = json.loads((EVAL_DIR / "phase_c_decision_gate.json").read_text(encoding="utf-8"))
    assert gate["protected_artifacts_unchanged"] is True
    assert gate["application_files_modified"] is False
    for path, expected in PROTECTED_KNOWN_HASHES.items():
        assert path.exists(), f"Missing protected artifact: {path}"
        assert _sha256(path) == expected


def test_phase_a_audit_passed_and_leak_free() -> None:
    audit = json.loads((EVAL_DIR / "phase_a_pipeline_audit.json").read_text(encoding="utf-8"))
    assert audit["phase_a_passed"] is True
    assert audit["benchmark_2025_accessed_during_phase_a"] is False
    assert audit["district_scope"]["approved_districts"] == SIX_DISTRICTS
    assert audit["district_scope"]["excluded_district"] == "Yavatmal"
    assert audit["district_scope"]["yavatmal_present_in_training"] is False
    assert audit["district_scope"]["yavatmal_present_in_2025_inference"] is False
    assert audit["feature_schema_and_2025_lag_parity"]["exact_base_36_column_order_match"] is True
    assert audit["feature_schema_and_2025_lag_parity"]["n_2025_missing_feature_values"] == 0
    for rec in audit["feature_schema_and_2025_lag_parity"]["per_district_2025_anchor_and_lag_verification"]:
        assert rec["max_lag_diff_kg_ha"] == 0.0
    assert audit["serialization_roundtrip_check"]["exp5_max_abs_diff_after_reload"] == 0.0
    assert audit["serialization_roundtrip_check"]["exp6_max_abs_diff_after_reload"] == 0.0


def test_serialized_candidates_reproduce_phase_b_predictions() -> None:
    df_in = pd.read_csv(INPUT_2025_PATH)
    df_2025 = df_in[df_in["district"].isin(SIX_DISTRICTS)].sort_values("district").reset_index(drop=True)
    assert len(df_2025) == 6
    assert list(df_2025.columns) == BASE_36_FEATURES

    exp5_bundle = joblib.load(EVAL_DIR / "exp5_1997_2024_candidate.joblib")
    exp6_bundle = joblib.load(EVAL_DIR / "exp6_1997_2024_candidate.joblib")
    p5 = predict_exp5_bundle(exp5_bundle, df_2025)
    p6 = predict_exp6_bundle(exp6_bundle, df_2025)

    df_dist = pd.read_csv(EVAL_DIR / "phase_b_2025_comparison_district.csv")
    assert sorted(df_dist["district"].unique().tolist()) == sorted(SIX_DISTRICTS)
    assert "Yavatmal" not in set(df_dist["district"].unique())

    p5_csv = (
        df_dist[df_dist["model_id"] == "Exp5_Hybrid_Blend_ExpAnom_ThermalRidge"]
        .sort_values("district")["predicted_yield_kg_ha"]
        .to_numpy(dtype=float)
    )
    p6_csv = (
        df_dist[df_dist["model_id"] == "Exp6_Hybrid_Blend_EWMAnom40_ThermalRidge"]
        .sort_values("district")["predicted_yield_kg_ha"]
        .to_numpy(dtype=float)
    )
    assert np.max(np.abs(p5 - p5_csv)) < 0.01
    assert np.max(np.abs(p6 - p6_csv)) < 0.01


def test_phase_c_rejected_candidates_and_stopped() -> None:
    gate = json.loads((EVAL_DIR / "phase_c_decision_gate.json").read_text(encoding="utf-8"))
    assert gate["any_candidate_passed_gate"] is False
    for cid in ["Exp5_Hybrid_Blend_ExpAnom_ThermalRidge", "Exp6_Hybrid_Blend_EWMAnom40_ThermalRidge"]:
        assert gate["candidate_evaluations"][cid]["passed_decision_gate"] is False
        assert gate["candidate_evaluations"][cid]["criteria"]["overall_mae_improves"] is False
