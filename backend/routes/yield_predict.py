import logging
from fastapi import APIRouter, HTTPException
from backend.schemas.request_schemas import YieldPredictRequest
from backend.ml.predictor import predictor_instance
from backend.config import ALLOWED_CROPS, SUPPORTED_VIDARBHA_DISTRICTS

logger = logging.getLogger("agripredict.yield")

router = APIRouter()

@router.post("/api/yield/predict")
def predict_yield(req: YieldPredictRequest):
    """Legacy yield prediction endpoint strictly restricted to Cotton and six approved Vidarbha districts."""
    if req.crop not in ALLOWED_CROPS:
        raise HTTPException(
            status_code=422,
            detail=f"Crop '{req.crop}' is not supported. AgriPredict-AI is strictly dedicated to Vidarbha Cotton."
        )
    if req.district not in SUPPORTED_VIDARBHA_DISTRICTS:
        raise HTTPException(
            status_code=422,
            detail=f"District '{req.district}' is not supported. Only {', '.join(SUPPORTED_VIDARBHA_DISTRICTS)} are approved."
        )
    try:
        inputs = req.model_dump()
        result = predictor_instance.predict_yield_with_history(inputs)
        result["deprecated"] = True
        result["scope"] = "cotton_only_six_districts"
        result["deprecation_notice"] = (
            "Legacy /api/yield/predict is restricted to Cotton and six approved Vidarbha districts; "
            "use POST /api/cotton/predict (candidate_six_district_thermal) for verified predictions."
        )
        return result
    except HTTPException:
        raise
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as e:
        logger.error("Yield prediction error: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail="An internal error occurred during crop yield prediction.")
