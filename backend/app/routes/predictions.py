from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone
from app.database import get_db
from app.models.location import Location
from app.models.prediction import Prediction
from app.models.sensor_reading import SensorReading
from app.models.user import User
from app.schemas.schemas import PredictionRequest, PredictionOut
from app.services.prediction_service import make_prediction
from app.services.auth_service import get_current_user, role_required
from app.ml.train_model import train_flood_model

router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.post("/predict", response_model=PredictionOut)
def run_prediction(
    req: PredictionRequest,
    db: Session = Depends(get_db),
):
    """
    Generate flood probability and risk classification using Random Forest ML model
    (or transparent demo fallback if model uninitialized).
    """
    loc = db.query(Location).filter(Location.id == req.location_id).first()
    if not loc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Location not found")

    # If any metric is not provided, look up the latest sensor reading for that location
    rainfall = req.rainfall
    water_level = req.water_level
    humidity = req.humidity
    temperature = req.temperature
    wind_speed = req.wind_speed

    latest_reading = (
        db.query(SensorReading)
        .filter(SensorReading.location_id == req.location_id)
        .order_by(SensorReading.recorded_at.desc())
        .first()
    )

    if latest_reading:
        if rainfall is None:
            rainfall = latest_reading.rainfall
        if water_level is None:
            water_level = latest_reading.water_level
        if humidity is None:
            humidity = latest_reading.humidity
        if temperature is None:
            temperature = latest_reading.temperature
        if wind_speed is None:
            wind_speed = latest_reading.wind_speed

    # Defaults if still None
    rainfall = rainfall if rainfall is not None else 15.0
    water_level = water_level if water_level is not None else 2.0
    humidity = humidity if humidity is not None else 65.0
    temperature = temperature if temperature is not None else 27.0
    wind_speed = wind_speed if wind_speed is not None else 12.0

    prediction = make_prediction(
        db=db,
        location_id=req.location_id,
        rainfall=rainfall,
        water_level=water_level,
        humidity=humidity,
        temperature=temperature,
        wind_speed=wind_speed,
    )
    return prediction


@router.get("", response_model=List[PredictionOut])
@router.get("/", response_model=List[PredictionOut])
def list_predictions(
    location_id: Optional[int] = None,
    risk_level: Optional[str] = None,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Prediction)
    if location_id:
        query = query.filter(Prediction.location_id == location_id)
    if risk_level:
        query = query.filter(Prediction.risk_level.ilike(risk_level))
    return query.order_by(Prediction.created_at.desc()).limit(limit).all()


@router.get("/{prediction_id}", response_model=PredictionOut)
def get_prediction(prediction_id: int, db: Session = Depends(get_db)):
    pred = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    if not pred:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prediction not found")
    return pred


@router.post("/batch")
def batch_predict(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Run automated predictions for all active monitored locations using their latest readings."""
    locations = db.query(Location).filter(Location.is_active == True).all()
    results = []

    for loc in locations:
        latest = (
            db.query(SensorReading)
            .filter(SensorReading.location_id == loc.id)
            .order_by(SensorReading.recorded_at.desc())
            .first()
        )
        rainfall = latest.rainfall if latest else 25.0
        water_level = latest.water_level if latest else 2.5
        humidity = latest.humidity if latest else 70.0
        temperature = latest.temperature if latest else 28.0
        wind_speed = latest.wind_speed if latest else 14.0

        pred = make_prediction(
            db=db,
            location_id=loc.id,
            rainfall=rainfall,
            water_level=water_level,
            humidity=humidity,
            temperature=temperature,
            wind_speed=wind_speed,
        )
        results.append({
            "location_id": loc.id,
            "location_name": loc.name,
            "flood_probability": pred.flood_probability,
            "risk_level": pred.risk_level,
            "model_used": pred.model_used,
        })

    return {
        "status": "success",
        "processed_locations": len(results),
        "results": results,
    }


@router.post("/train")
def train_model_endpoint(
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin", "officer"])),
):
    """Admin/Officer: Re-train the Random Forest classifier on dataset."""
    try:
        metrics = train_flood_model()
        return {
            "status": "success",
            "message": "Random Forest model successfully trained and saved.",
            "metrics": metrics,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model training failed: {str(e)}")
