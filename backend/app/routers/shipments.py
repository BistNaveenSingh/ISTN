from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models import Shipment, User
from ..schemas import ShipmentCreate, ShipmentResponse
from ..auth import get_current_user
from ..whatsapp import notify_shipment_created

router = APIRouter(prefix="/api/shipments", tags=["Shipments"])

@router.post("", response_model=ShipmentResponse)
def create_shipment(
    shipment_in: ShipmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "shipper" and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only shippers can post shipments"
        )
    if shipment_in.origin.strip().lower() == shipment_in.destination.strip().lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Origin and destination must be different cities"
        )

    shipment = Shipment(
        shipper_id=current_user.id,
        origin=shipment_in.origin.strip(),
        destination=shipment_in.destination.strip(),
        cargo_type=shipment_in.cargo_type,
        weight=shipment_in.weight,
        preferred_date=shipment_in.preferred_date,
        pickup_window=shipment_in.pickup_window,
        cargo_image=shipment_in.cargo_image,
        notes=shipment_in.notes,
        status="pending"
    )
    db.add(shipment)
    db.commit()
    db.refresh(shipment)

    # Trigger WhatsApp notification (fire-and-forget)
    notify_shipment_created(shipment, current_user)

    return shipment

@router.get("", response_model=List[ShipmentResponse])
def get_all_shipments(
    status_filter: Optional[str] = None,
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Shipment)
    if status_filter:
        query = query.filter(Shipment.status == status_filter)
    if origin:
        query = query.filter(Shipment.origin.ilike(f"%{origin}%"))
    if destination:
        query = query.filter(Shipment.destination.ilike(f"%{destination}%"))
    return query.order_by(Shipment.created_at.desc()).all()

@router.get("/my", response_model=List[ShipmentResponse])
def get_my_shipments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Shipment).filter(Shipment.shipper_id == current_user.id).order_by(Shipment.created_at.desc()).all()

@router.get("/{shipment_id}", response_model=ShipmentResponse)
def get_shipment(shipment_id: int, db: Session = Depends(get_db)):
    shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
    if not shipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shipment not found")
    return shipment
