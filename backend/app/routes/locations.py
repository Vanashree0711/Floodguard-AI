from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.location import Location
from app.models.user import User
from app.schemas.schemas import LocationCreate, LocationUpdate, LocationOut
from app.services.auth_service import get_current_user, role_required

router = APIRouter(prefix="/locations", tags=["Locations"])


@router.get("", response_model=List[LocationOut])
@router.get("/", response_model=List[LocationOut])
def list_locations(db: Session = Depends(get_db)):
    return db.query(Location).filter(Location.is_active == True).all()


@router.post("", response_model=LocationOut, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=LocationOut, status_code=status.HTTP_201_CREATED)
def create_location(
    loc_data: LocationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin", "officer"])),
):
    new_loc = Location(
        name=loc_data.name,
        latitude=loc_data.latitude,
        longitude=loc_data.longitude,
        region=loc_data.region or "",
        river_basin=loc_data.river_basin or "",
        elevation=loc_data.elevation or 0.0,
        population=loc_data.population or 0,
        risk_level=loc_data.risk_level or "Low",
        is_active=True,
    )
    db.add(new_loc)
    db.commit()
    db.refresh(new_loc)
    return new_loc


@router.get("/{location_id}", response_model=LocationOut)
def get_location(location_id: int, db: Session = Depends(get_db)):
    loc = db.query(Location).filter(Location.id == location_id).first()
    if not loc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Location not found")
    return loc


@router.put("/{location_id}", response_model=LocationOut)
def update_location(
    location_id: int,
    loc_data: LocationUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin", "officer"])),
):
    loc = db.query(Location).filter(Location.id == location_id).first()
    if not loc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Location not found")

    update_dict = loc_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(loc, key, value)

    db.commit()
    db.refresh(loc)
    return loc


@router.delete("/{location_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_location(
    location_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(role_required(["admin"])),
):
    loc = db.query(Location).filter(Location.id == location_id).first()
    if not loc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Location not found")
    loc.is_active = False
    db.commit()
    return None
