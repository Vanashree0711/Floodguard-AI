from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    region = Column(String(100), nullable=True)
    river_basin = Column(String(100), nullable=True)
    elevation = Column(Float, nullable=True)
    population = Column(Integer, nullable=True)
    risk_level = Column(String(20), default="Low")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    sensors = relationship("Sensor", back_populates="location")
    sensor_readings = relationship("SensorReading", back_populates="location")
    weather_records = relationship("WeatherRecord", back_populates="location")
    predictions = relationship("Prediction", back_populates="location")
    alerts = relationship("Alert", back_populates="location")
