from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone
from app.database import get_db
from app.models.sensor import Sensor
from app.models.sensor_reading import SensorReading
from app.models.location import Location
from app.models.user import User
from app.schemas.schemas import (
    SensorCreate,
    SensorUpdate,
    SensorOut,
    SensorReadingCreate,
    SensorReadingOut,
)
from app.services.auth_service import get_current_user, role_required

router = APIRouter(prefix="/sensors", tags=["Sensors"])


@router.get("", response_model=List[SensorOut])
@router.get("/", response_model=List[SensorOut])
def list_sensors(
    location_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Sensor).filter(Sensor.is_active == True)
    if location_id:
        query = query.filter(Sensor.location_id == location_id)
    return query.all()


@router.post("", response_model=SensorOut, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=SensorOut, status_code=status.HTTP_201_CREATED)
def create_sensor(
    sensor_data: SensorCreate,
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin", "officer"])),
):
    loc = db.query(Location).filter(Location.id == sensor_data.location_id).first()
    if not loc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Location not found")

    new_sensor = Sensor(
        name=sensor_data.name,
        sensor_type=sensor_data.sensor_type,
        location_id=sensor_data.location_id,
        status="active",
        battery_level=100.0,
        is_active=True,
    )
    db.add(new_sensor)
    db.commit()
    db.refresh(new_sensor)
    return new_sensor


@router.get("/{sensor_id}", response_model=SensorOut)
def get_sensor(sensor_id: int, db: Session = Depends(get_db)):
    sensor = db.query(Sensor).filter(Sensor.id == sensor_id).first()
    if not sensor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sensor not found")
    return sensor


@router.put("/{sensor_id}", response_model=SensorOut)
def update_sensor(
    sensor_id: int,
    sensor_data: SensorUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin", "officer"])),
):
    sensor = db.query(Sensor).filter(Sensor.id == sensor_id).first()
    if not sensor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sensor not found")

    update_dict = sensor_data.model_dump(exclude_unset=True)
    for k, v in update_dict.items():
        setattr(sensor, k, v)

    db.commit()
    db.refresh(sensor)
    return sensor


@router.delete("/{sensor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sensor(
    sensor_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin"])),
):
    sensor = db.query(Sensor).filter(Sensor.id == sensor_id).first()
    if not sensor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sensor not found")
    sensor.is_active = False
    db.commit()
    return None


# ── IoT / ESP32 Sensor Readings Ingestion ────────────────────────────────────

@router.post("/readings", response_model=SensorReadingOut, status_code=status.HTTP_201_CREATED)
def submit_reading(
    reading_data: SensorReadingCreate,
    db: Session = Depends(get_db),
):
    """
    Ingest environmental reading from physical IoT sensors (ESP32), 
    manual inputs, or simulated telemetry.
    """
    sensor_id = reading_data.sensor_id
    if not sensor_id:
        existing_sensor = db.query(Sensor).filter(Sensor.location_id == reading_data.location_id).first()
        if existing_sensor:
            sensor_id = existing_sensor.id

    new_reading = SensorReading(
        sensor_id=sensor_id,
        location_id=reading_data.location_id,
        rainfall=reading_data.rainfall,
        water_level=reading_data.water_level,
        humidity=reading_data.humidity,
        temperature=reading_data.temperature,
        wind_speed=reading_data.wind_speed,
        source=reading_data.source or "sensor",
        recorded_at=datetime.now(timezone.utc),
    )
    db.add(new_reading)

    # Update sensor's last reading timestamp if sensor exists
    if reading_data.sensor_id:
        sensor = db.query(Sensor).filter(Sensor.id == reading_data.sensor_id).first()
        if sensor:
            sensor.last_reading_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(new_reading)
    return new_reading


@router.get("/readings", response_model=List[SensorReadingOut])
def list_readings(
    location_id: Optional[int] = None,
    sensor_id: Optional[int] = None,
    limit: int = Query(50, le=500),
    db: Session = Depends(get_db),
):
    query = db.query(SensorReading)
    if location_id:
        query = query.filter(SensorReading.location_id == location_id)
    if sensor_id:
        query = query.filter(SensorReading.sensor_id == sensor_id)
    return query.order_by(SensorReading.recorded_at.desc()).limit(limit).all()
