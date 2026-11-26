from fastapi import APIRouter
from datetime import datetime, timezone
import os

router = APIRouter(tags=["System Health"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(BASE_DIR, "trained_models", "flood_model.joblib")


@router.get("/health")
def health_check():
    has_ml_model = os.path.exists(MODEL_PATH)
    return {
        "status": "healthy",
        "service": "FloodGuard AI Backend",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ml_model_loaded": has_ml_model,
        "prediction_engine": "RandomForestClassifier" if has_ml_model else "DemoRuleBased",
    }
