from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=True)
    alert_type = Column(String(50), nullable=False)  # flood_warning, flood_watch, advisory
    risk_level = Column(String(20), nullable=False)  # Low, Moderate, High, Critical
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    recommended_action = Column(Text, nullable=True)
    status = Column(String(20), default="active")  # active, acknowledged, resolved, expired
    acknowledged_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime, nullable=True)

    location = relationship("Location", back_populates="alerts")
    prediction = relationship("Prediction", back_populates="alerts")
    acknowledger = relationship("User", back_populates="acknowledged_alerts", foreign_keys=[acknowledged_by])
