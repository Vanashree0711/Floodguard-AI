from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Sensor(Base):
    __tablename__ = "sensors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    sensor_type = Column(String(50), nullable=False)  # rain_gauge, water_level_sensor
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    status = Column(String(20), default="active")  # active, inactive, maintenance
    battery_level = Column(Float, default=100.0)
    last_reading_at = Column(DateTime, nullable=True)
    installed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    is_active = Column(Boolean, default=True)

    location = relationship("Location", back_populates="sensors")
    readings = relationship("SensorReading", back_populates="sensor")
