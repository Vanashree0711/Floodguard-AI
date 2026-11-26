from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ── User Schemas ──────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., max_length=100)
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    role: str
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None


# ── Location Schemas ──────────────────────────────────────────

class LocationCreate(BaseModel):
    name: str = Field(..., max_length=100)
    latitude: float
    longitude: float
    region: Optional[str] = None
    river_basin: Optional[str] = None
    elevation: Optional[float] = None
    population: Optional[int] = None
    risk_level: Optional[str] = "Low"


class LocationUpdate(BaseModel):
    name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    region: Optional[str] = None
    river_basin: Optional[str] = None
    elevation: Optional[float] = None
    population: Optional[int] = None
    risk_level: Optional[str] = None
    is_active: Optional[bool] = None


class LocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    latitude: float
    longitude: float
    region: Optional[str] = None
    river_basin: Optional[str] = None
    elevation: Optional[float] = None
    population: Optional[int] = None
    risk_level: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime] = None


# ── Sensor Schemas ────────────────────────────────────────────

class SensorCreate(BaseModel):
    name: str = Field(..., max_length=100)
    sensor_type: str
    location_id: int
    status: Optional[str] = "active"
    battery_level: Optional[float] = 100.0


class SensorUpdate(BaseModel):
    name: Optional[str] = None
    sensor_type: Optional[str] = None
    location_id: Optional[int] = None
    status: Optional[str] = None
    battery_level: Optional[float] = None
    is_active: Optional[bool] = None


class SensorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sensor_type: str
    location_id: int
    status: str
    battery_level: Optional[float] = None
    last_reading_at: Optional[datetime] = None
    installed_at: Optional[datetime] = None
    is_active: bool


# ── Sensor Reading Schemas ────────────────────────────────────

class SensorReadingCreate(BaseModel):
    sensor_id: Optional[int] = None
    location_id: int
    rainfall: Optional[float] = 0.0
    water_level: Optional[float] = 0.0
    humidity: Optional[float] = 50.0
    temperature: Optional[float] = 25.0
    wind_speed: Optional[float] = 10.0
    source: Optional[str] = "sensor"


class SensorReadingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sensor_id: int
    location_id: int
    rainfall: Optional[float] = None
    water_level: Optional[float] = None
    humidity: Optional[float] = None
    temperature: Optional[float] = None
    wind_speed: Optional[float] = None
    recorded_at: Optional[datetime] = None
    source: Optional[str] = None


# ── Weather Record Schemas ────────────────────────────────────

class WeatherRecordCreate(BaseModel):
    location_id: int
    rainfall: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    wind_speed: Optional[float] = None
    pressure: Optional[float] = None
    cloud_cover: Optional[float] = None
    source: Optional[str] = "manual"


class WeatherRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location_id: int
    rainfall: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    wind_speed: Optional[float] = None
    pressure: Optional[float] = None
    cloud_cover: Optional[float] = None
    recorded_at: Optional[datetime] = None
    source: Optional[str] = None


# ── Prediction Schemas ────────────────────────────────────────

class PredictionRequest(BaseModel):
    location_id: int
    rainfall: Optional[float] = None
    water_level: Optional[float] = None
    humidity: Optional[float] = None
    temperature: Optional[float] = None
    wind_speed: Optional[float] = None


class PredictionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location_id: int
    flood_probability: float
    risk_level: str
    rainfall: Optional[float] = None
    water_level: Optional[float] = None
    humidity: Optional[float] = None
    temperature: Optional[float] = None
    wind_speed: Optional[float] = None
    contributing_factors: Optional[str] = None
    precautions: Optional[str] = None
    model_used: Optional[str] = None
    created_at: Optional[datetime] = None


# ── Alert Schemas ─────────────────────────────────────────────

class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location_id: int
    prediction_id: Optional[int] = None
    alert_type: str
    risk_level: str
    title: str
    description: Optional[str] = None
    recommended_action: Optional[str] = None
    status: str
    acknowledged_by: Optional[int] = None
    acknowledged_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None


class AlertUpdate(BaseModel):
    status: Optional[str] = None
    acknowledged_by: Optional[int] = None


# ── Dashboard / Analytics Schemas ─────────────────────────────

class DashboardStats(BaseModel):
    total_locations: int = 0
    high_risk_locations: int = 0
    high_risk_count: int = 0
    active_alerts: int = 0
    total_predictions: int = 0
    active_sensors: int = 0
    total_readings: int = 0
    last_updated: Optional[datetime] = None


class EnvironmentalMetrics(BaseModel):
    rainfall: float = 0.0
    water_level: float = 0.0
    humidity: float = 0.0
    temperature: float = 0.0
    wind_speed: float = 0.0
    avg_rainfall: float = 0.0
    avg_water_level: float = 0.0
    avg_humidity: float = 0.0
    avg_temperature: float = 0.0
    avg_wind_speed: float = 0.0
    reading_count: int = 0
    recorded_at: Optional[datetime] = None
