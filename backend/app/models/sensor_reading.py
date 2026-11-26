from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(Integer, ForeignKey("sensors.id"), nullable=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    rainfall = Column(Float, nullable=True)
    water_level = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    temperature = Column(Float, nullable=True)
    wind_speed = Column(Float, nullable=True)
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    source = Column(String(50), default="sensor")  # sensor, manual, api

    sensor = relationship("Sensor", back_populates="readings")
    location = relationship("Location", back_populates="sensor_readings")
