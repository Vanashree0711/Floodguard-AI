from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone
from app.database import get_db
from app.models.location import Location
from app.models.weather_record import WeatherRecord
from app.models.user import User
from app.schemas.schemas import WeatherRecordCreate, WeatherRecordOut
from app.services.weather_service import fetch_current_weather
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("/current/{location_id}")
async def get_current_weather(
    location_id: int,
    db: Session = Depends(get_db),
):
    """
    Fetch real-time weather from Open-Meteo API for a monitored location.
    If the API is unreachable, falls back to clearly labeled demo weather.
    """
    loc = db.query(Location).filter(Location.id == location_id).first()
    if not loc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Location not found")

    weather_data = await fetch_current_weather(loc.latitude, loc.longitude)

    # Persist as weather record
    record = WeatherRecord(
        location_id=loc.id,
        rainfall=weather_data.get("rainfall", 0.0),
        temperature=weather_data.get("temperature", 25.0),
        humidity=weather_data.get("humidity", 50.0),
        wind_speed=weather_data.get("wind_speed", 10.0),
        pressure=weather_data.get("pressure", 1013.2),
        cloud_cover=weather_data.get("cloud_cover", 0.0),
        source=weather_data.get("source", "open_meteo"),
        recorded_at=datetime.now(timezone.utc),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "location_id": loc.id,
        "location_name": loc.name,
        "latitude": loc.latitude,
        "longitude": loc.longitude,
        "weather": weather_data,
        "is_simulated": weather_data.get("source") != "open_meteo",
        "data_notice": "Live API from Open-Meteo" if weather_data.get("source") == "open_meteo" else "Simulated fallback demo data",
    }


@router.post("/manual", response_model=WeatherRecordOut, status_code=status.HTTP_201_CREATED)
def manual_weather_entry(
    entry: WeatherRecordCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Manual environmental and weather data entry by monitoring officers."""
    loc = db.query(Location).filter(Location.id == entry.location_id).first()
    if not loc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Location not found")

    record = WeatherRecord(
        location_id=entry.location_id,
        rainfall=entry.rainfall,
        temperature=entry.temperature,
        humidity=entry.humidity,
        wind_speed=entry.wind_speed,
        pressure=entry.pressure or 1013.25,
        cloud_cover=entry.cloud_cover or 0.0,
        source="manual",
        recorded_at=datetime.now(timezone.utc),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/history/{location_id}", response_model=List[WeatherRecordOut])
def get_weather_history(
    location_id: int,
    limit: int = Query(30, le=200),
    db: Session = Depends(get_db),
):
    records = (
        db.query(WeatherRecord)
        .filter(WeatherRecord.location_id == location_id)
        .order_by(WeatherRecord.recorded_at.desc())
        .limit(limit)
        .all()
    )
    return records
