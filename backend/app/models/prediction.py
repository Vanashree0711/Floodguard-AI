from sqlalchemy import Column, Integer, Float, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    flood_probability = Column(Float, nullable=False)
    risk_level = Column(String(20), nullable=False)  # Low, Moderate, High, Critical
    rainfall = Column(Float, nullable=True)
    water_level = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    temperature = Column(Float, nullable=True)
    wind_speed = Column(Float, nullable=True)
    contributing_factors = Column(Text, nullable=True)
    precautions = Column(Text, nullable=True)
    model_used = Column(String(50), default="demo_rule_based")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    location = relationship("Location", back_populates="predictions")
    alerts = relationship("Alert", back_populates="prediction")
