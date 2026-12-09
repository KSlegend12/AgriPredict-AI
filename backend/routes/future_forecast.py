from pathlib import Path
import json
import logging

import pandas as pd
from fastapi import APIRouter, HTTPException

from backend.ml.future_forecasting.predictor import (
    DISTRICTS,
    SCENARIOS,
    forecast_all,
    forecast_district,
)

logger = logging.getLogger("agripredict.future_forecast")


# =========================================================
# PATH RESOLUTION (anchored to __file__, not CWD)
# =========================================================

_HERE = Path(__file__).resolve().parent
_REPO_ROOT = _HERE.parents[1]

EXPERIMENT_2025_DIR = (
    _REPO_ROOT / "backend" / "ml" / "experiments" / "experimental_2025_six_district_synthetic"
)
DISTRICT_RESULTS_2025_PATH = EXPERIMENT_2025_DIR / "2025_six_district_predictions.csv"
METRICS_2025_PATH = EXPERIMENT_2025_DIR / "2025_six_district_metrics.json"
SIX_DISTRICTS_2025 = ["Akola", "Amravati", "Buldhana", "Nagpur", "Wardha", "Washim"]
PREDICTIONS_2026_PATH = _REPO_ROOT / "data" / "cotton_2026_experimental_predictions.csv"


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/api/cotton/future-forecast",
    tags=["Cotton Future Forecast"],
)


# =========================================================
# EXISTING 2027-2031 FORECAST ROUTES
# =========================================================

@router.get("/districts")
def future_forecast_districts():
    return {
        "districts": DISTRICTS,
        "forecast_years": [2027, 2028, 2029, 2030, 2031],
        "scenarios": list(SCENARIOS),
    }


@router.get("/all")
def future_forecast_all():
    try:
        return {
            "origin_year": 2024,
            "forecast_years": [2027, 2028, 2029, 2030, 2031],
            "data": forecast_all(),
        }

    except FileNotFoundError as exc:
        logger.error("Future forecast artifact missing: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="Future forecast model artifacts are not available.",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception as exc:
        logger.error("Future forecast all error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while generating future forecasts.",
        )


# =========================================================
# 2025 EXPERIMENTAL OUT-OF-SAMPLE EVALUATION
# =========================================================

@router.get("/2025/{district}")
def experimental_2025_forecast(district: str):
    """
    Return the locked 2025 experimental HistGradientBoosting six-district
    end-of-season hindcast prediction and provisional Third Advance Estimate benchmark.

    IMPORTANT:
    - This endpoint does NOT retrain or alter the production GradientBoosting model.
    - It reads strictly from the verified artifacts in
      backend/ml/experiments/experimental_2025_six_district_synthetic/.
    - Supported scope: 6 districts only (Akola, Amravati, Buldhana, Nagpur, Wardha, Washim).
    - Yavatmal is strictly excluded.
    - Training: 1997-2024 (166 real + 858 provenance-filtered synthetic rows, w=0.10)
    - Test: 2025 (end-of-season hindcast using observed 2025 weather)
    """

    try:
        if not DISTRICT_RESULTS_2025_PATH.exists():
            raise HTTPException(
                status_code=404,
                detail="2025 six-district experimental district predictions are not available.",
            )

        if not METRICS_2025_PATH.exists():
            raise HTTPException(
                status_code=404,
                detail="2025 six-district experimental metrics file is not available.",
            )

        matched_district = next(
            (d for d in SIX_DISTRICTS_2025 if d.lower() == district.strip().lower()),
            None,
        )
        if matched_district is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Unsupported district for 2025 evaluation: {district}. "
                    f"Supported districts: {', '.join(SIX_DISTRICTS_2025)}."
                ),
            )

        df = pd.read_csv(DISTRICT_RESULTS_2025_PATH)
        metrics_payload = json.loads(METRICS_2025_PATH.read_text(encoding="utf-8"))

        required_columns = [
            "district",
            "year",
            "benchmark_label",
            "evaluation_type",
            "model_name",
            "strategy",
            "synthetic_weight",
            "actual_third_advance_kg_ha",
            "predicted_yield_kg_ha",
            "signed_error_kg_ha",
            "absolute_error_kg_ha",
            "percentage_error_pct",
        ]
        missing_columns = [c for c in required_columns if c not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "2025 six-district predictions CSV has missing columns.",
                    "missing_columns": missing_columns,
                },
            )

        df_six = df[df["district"].isin(SIX_DISTRICTS_2025)].copy()
        if len(df_six) != len(SIX_DISTRICTS_2025) or "Yavatmal" in set(df["district"].astype(str)):
            raise HTTPException(
                status_code=500,
                detail="2025 experimental CSV failed six-district scope validation.",
            )

        district_rows = df_six[
            df_six["district"].astype(str).str.lower() == matched_district.lower()
        ].copy()
        if district_rows.empty:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown district: {district}",
            )

        row = district_rows.iloc[0]
        locked_cfg = metrics_payload.get("locked_config", {})
        overall = metrics_payload.get("overall_metrics_six_district", {})
        overall_mae = float(overall["mae"])
        overall_rmse = float(overall["rmse"])
        overall_r2 = float(overall["r2"])
        overall_mape = float(overall["mape"])
        overall_mape_score = 100.0 - overall_mape

        actual = float(row["actual_third_advance_kg_ha"])
        predicted = float(row["predicted_yield_kg_ha"])
        signed_error = float(row["signed_error_kg_ha"])
        abs_error = float(row["absolute_error_kg_ha"])
        pct_error = float(row["percentage_error_pct"])

        model_name = str(locked_cfg.get("model_name", row["model_name"]))
        benchmark_label = str(
            metrics_payload.get(
                "benchmark_classification",
                "2025-26 Third Advance Estimate (provisional; not final audited actuals)",
            )
        )
        evaluation_type = str(
            metrics_payload.get(
                "evaluation_type",
                "End-of-season hindcast using observed 2025 weather",
            )
        )

        district_results = [
            {
                "district": str(r["district"]),
                "actual_yield_kg_ha": float(r["actual_third_advance_kg_ha"]),
                "predicted_yield_kg_ha": float(r["predicted_yield_kg_ha"]),
                "signed_error_kg_ha": float(r["signed_error_kg_ha"]),
                "abs_error_kg_ha": float(r["absolute_error_kg_ha"]),
                "pct_error": float(r["percentage_error_pct"]),
            }
            for _, r in df_six.sort_values("district").iterrows()
        ]

        return {
            "target_year": 2025,
            "district": str(row["district"]),
            "supported_districts": list(SIX_DISTRICTS_2025),
            "prediction_type": "experimental_end_of_season_hindcast",
            "evaluation_type": evaluation_type,
            "actual_target_available": True,
            "model": {
                "name": model_name,
                "training_period": "1997-2024",
                "test_year": 2025,
                "strategy": str(locked_cfg.get("strategy", row["strategy"])),
                "synthetic_weight": float(locked_cfg.get("synthetic_weight", row["synthetic_weight"])),
                "training_rows_real": int(locked_cfg.get("final_training_rows_real", 0)),
                "training_rows_synthetic": int(locked_cfg.get("final_training_rows_synth", 0)),
                "training_rows_total": int(locked_cfg.get("final_training_rows_total", 0)),
            },
            "prediction": {
                "predicted_yield_kg_ha": round(predicted, 2),
            },
            "actual": {
                "yield_kg_ha": round(actual, 2),
                "source": benchmark_label,
                "is_provisional": True,
            },
            "error": {
                "error_kg_ha": round(signed_error, 2),
                "abs_error_kg_ha": round(abs_error, 2),
                "pct_error": round(pct_error, 2),
            },
            "overall_metrics": {
                "MAE_kg_ha": overall_mae,
                "RMSE_kg_ha": overall_rmse,
                "R2": overall_r2,
                "MAPE_percent": overall_mape,
                "MAPE_derived_score": round(overall_mape_score, 4),
            },
            "district_results": district_results,
            "source": (
                "backend/ml/experiments/experimental_2025_six_district_synthetic/"
                "2025_six_district_metrics.json"
            ),
            "note": (
                "Experimental end-of-season hindcast using observed 2025 weather and "
                "HistGradientBoosting (166 real + 858 provenance-filtered synthetic rows, w=0.10), "
                "evaluated against provisional 2025-26 Third Advance Estimates. "
                "Negative R2 (-0.0857) indicates it is not uniformly better than a simple mean baseline. "
                "Production GradientBoosting and the 2024 holdout evaluation remain unchanged."
            ),
        }

    except HTTPException:
        raise

    except Exception as exc:
        logger.error("2025 experimental forecast internal error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while retrieving 2025 forecast results.",
        )


# =========================================================
# 2026 EXPERIMENTAL SCENARIO-BASED FORECAST
# =========================================================

@router.get("/2026/{district}")
def experimental_2026_forecast(district: str):
    """
    Return the already-generated 2026 experimental
    Dry / Normal / Wet scenario predictions.

    IMPORTANT:
    - This endpoint does NOT retrain the production model.
    - It does NOT generate a new prediction.
    - It only serves the verified experimental CSV.
    - Actual 2026 yield is not available.
    """

    try:
        # -------------------------------------------------
        # Verified 2026 experimental prediction file
        # -------------------------------------------------

        prediction_path = PREDICTIONS_2026_PATH

        if not prediction_path.exists():
            raise HTTPException(
                status_code=404,
                detail="2026 experimental scenario predictions are not available.",
            )

        # Enforce strict six-district scope (reject Yavatmal and any unapproved district)
        matched_district = next(
            (d for d in DISTRICTS if d.lower() == district.strip().lower()),
            None,
        )
        if matched_district is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Unsupported district for 2026 forecast: {district}. "
                    f"Supported districts: {', '.join(DISTRICTS)}."
                ),
            )

        # -------------------------------------------------
        # Load predictions
        # -------------------------------------------------

        df = pd.read_csv(prediction_path)

        # -------------------------------------------------
        # Validate required columns
        # -------------------------------------------------

        required_columns = [
            "district",
            "target_year",
            "scenario",
            "predicted_yield_kg_ha",
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise HTTPException(
                status_code=500,
                detail={
                    "message": (
                        "2026 prediction file has missing columns."
                    ),
                    "missing_columns": missing_columns,
                },
            )

        # -------------------------------------------------
        # Filter strictly to six approved districts and find requested district
        # -------------------------------------------------

        df_six = df[df["district"].astype(str).isin(DISTRICTS)].copy()

        district_rows = df_six[
            df_six["district"].astype(str).str.lower()
            == matched_district.lower()
        ].copy()

        if district_rows.empty:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown district: {district}",
            )

        # -------------------------------------------------
        # Keep scenario order:
        # Dry -> Normal -> Wet
        # -------------------------------------------------

        scenario_order = {
            "dry": 0,
            "normal": 1,
            "wet": 2,
        }

        district_rows["_scenario_order"] = (
            district_rows["scenario"]
            .astype(str)
            .str.lower()
            .map(scenario_order)
            .fillna(99)
        )

        district_rows = district_rows.sort_values(
            "_scenario_order"
        )

        # -------------------------------------------------
        # Build scenario response
        # -------------------------------------------------

        scenarios = []

        for _, row in district_rows.iterrows():
            scenarios.append(
                {
                    "scenario": str(row["scenario"]),
                    "predicted_yield_kg_ha": round(
                        float(row["predicted_yield_kg_ha"]),
                        2,
                    ),
                }
            )

        # -------------------------------------------------
        # Final response
        # -------------------------------------------------

        return {
            "target_year": 2026,
            "district": str(
                district_rows.iloc[0]["district"]
            ),
            "prediction_type": (
                "scenario_based_experimental_prediction"
            ),
            "actual_target_available": False,
            "data_provenance": {
                "origin_features": "Historical features up to 2024",
                "weather_assumption": "Pre-season IMD weather scenarios (Dry: 80% monsoon rain, Normal: 100%, Wet: 120%)",
                "satellite_status": "Unobserved for 2026; not used in 2026 scenario prediction",
                "actual_yield_status": "Pending 2026-27 Government of Maharashtra final advance estimates",
            },
            "source": (
                "data/"
                "cotton_2026_experimental_predictions.csv"
            ),
            "scenarios": scenarios,
        }

    except HTTPException:
        raise

    except Exception as exc:
        logger.error("2026 experimental forecast internal error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while retrieving 2026 scenario predictions.",
        )


# =========================================================
# EXISTING 2027-2031 DISTRICT FORECAST ROUTE
# =========================================================

@router.get("/{district}")
def future_forecast(district: str):
    """
    Return the existing 2027-2031 forecast
    for a single district.

    This uses the existing future forecasting system.
    """

    try:
        return forecast_district(district)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except FileNotFoundError as exc:
        logger.error("Future forecast artifact missing: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="Future forecast model artifacts are not available.",
        )

    except Exception as exc:
        logger.error("Future forecast internal error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while generating the future forecast.",
        )