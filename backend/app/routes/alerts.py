from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone
from app.database import get_db
from app.models.alert import Alert
from app.models.user import User
from app.schemas.schemas import AlertOut
from app.services.auth_service import get_current_user, role_required

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=List[AlertOut])
@router.get("/", response_model=List[AlertOut])
def list_alerts(
    status_filter: Optional[str] = Query(None, alias="status"),
    risk_level: Optional[str] = None,
    location_id: Optional[int] = None,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Alert)
    if status_filter and status_filter.lower() != "all":
        query = query.filter(Alert.status.ilike(status_filter))
    if risk_level and risk_level.lower() != "all":
        query = query.filter(Alert.risk_level.ilike(risk_level))
    if location_id:
        query = query.filter(Alert.location_id == location_id)
    return query.order_by(Alert.created_at.desc()).limit(limit).all()


@router.get("/stats")
def alert_stats(db: Session = Depends(get_db)):
    total = db.query(Alert).count()
    active = db.query(Alert).filter(Alert.status.ilike("active")).count()
    acknowledged = db.query(Alert).filter(Alert.status.ilike("acknowledged")).count()
    resolved = db.query(Alert).filter(Alert.status.ilike("resolved")).count()
    critical = db.query(Alert).filter(Alert.risk_level.ilike("critical")).count()
    warning = db.query(Alert).filter(Alert.risk_level.ilike("high")).count()
    advisory = db.query(Alert).filter(Alert.risk_level.ilike("moderate")).count()

    return {
        "total": total,
        "active": active,
        "acknowledged": acknowledged,
        "resolved": resolved,
        "critical": critical,
        "warning": warning,
        "advisory": advisory,
    }


@router.get("/{alert_id}", response_model=AlertOut)
def get_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return alert


@router.put("/{alert_id}/acknowledge", response_model=AlertOut)
def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin", "officer"])),
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")

    alert.status = "acknowledged"
    alert.acknowledged_by = user.id
    alert.acknowledged_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(alert)
    return alert


@router.put("/{alert_id}/resolve", response_model=AlertOut)
def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin", "officer"])),
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")

    alert.status = "resolved"
    db.commit()
    db.refresh(alert)
    return alert
