from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models import Truck, User
from ..schemas import TruckCreate, TruckResponse
from ..auth import get_current_user

router = APIRouter(prefix="/api/trucks", tags=["Trucks"])

@router.post("", response_model=TruckResponse)
def create_truck(
    truck_in: TruckCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "transporter" and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only transporters can register truck availability"
        )
    if truck_in.route_origin.strip().lower() == truck_in.route_destination.strip().lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Route origin and destination must be different cities"
        )

    truck = Truck(
        transporter_id=current_user.id,
        truck_number=truck_in.truck_number.strip(),
        capacity=truck_in.capacity,
        route_origin=truck_in.route_origin.strip(),
        route_destination=truck_in.route_destination.strip(),
        available_date=truck_in.available_date,
        is_available=True
    )
    db.add(truck)
    db.commit()
    db.refresh(truck)
    return truck

@router.get("", response_model=List[TruckResponse])
def get_all_trucks(
    route_origin: Optional[str] = None,
    route_destination: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Truck).filter(Truck.is_available == True)
    if route_origin:
        query = query.filter(Truck.route_origin.ilike(f"%{route_origin}%"))
    if route_destination:
        query = query.filter(Truck.route_destination.ilike(f"%{route_destination}%"))
    return query.order_by(Truck.created_at.desc()).all()

@router.get("/my", response_model=List[TruckResponse])
def get_my_trucks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Truck).filter(Truck.transporter_id == current_user.id).order_by(Truck.created_at.desc()).all()

@router.get("/{truck_id}", response_model=TruckResponse)
def get_truck(truck_id: int, db: Session = Depends(get_db)):
    truck = db.query(Truck).filter(Truck.id == truck_id).first()
    if not truck:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Truck not found")
    return truck
