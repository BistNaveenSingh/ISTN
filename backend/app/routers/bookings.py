from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models import Booking, Shipment, Truck, StatusHistory, User
from ..schemas import BookingCreate, BookingResponse, StatusUpdate
from ..auth import get_current_user
from ..matching import calculate_estimated_price

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])

VALID_STATUSES = ["requested", "confirmed", "picked_up", "in_transit", "delivered", "cancelled"]

@router.post("", response_model=BookingResponse)
def create_booking(
    booking_in: BookingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    shipment = db.query(Shipment).filter(Shipment.id == booking_in.shipment_id).first()
    if not shipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shipment not found")

    truck = db.query(Truck).filter(Truck.id == booking_in.truck_id).first()
    if not truck:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Truck not found")

    # Check existing active booking
    existing_booking = db.query(Booking).filter(
        Booking.shipment_id == shipment.id,
        Booking.truck_id == truck.id,
        Booking.status != "cancelled"
    ).first()
    if existing_booking:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An active booking already exists for this shipment and truck"
        )

    # Determine booking price
    price = booking_in.price
    if not price:
        price = calculate_estimated_price(shipment.origin, shipment.destination, shipment.weight)

    booking = Booking(
        shipment_id=shipment.id,
        truck_id=truck.id,
        requester_id=current_user.id,
        status="requested",
        price=price
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)

    # Add initial status history
    history_entry = StatusHistory(
        booking_id=booking.id,
        status="requested",
        notes=f"Booking initiated by {current_user.name} ({current_user.role})"
    )
    db.add(history_entry)
    db.commit()
    db.refresh(booking)

    return booking

@router.get("/my", response_model=List[BookingResponse])
def get_my_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role == "admin":
        return db.query(Booking).order_by(Booking.created_at.desc()).all()
    elif current_user.role == "shipper":
        return db.query(Booking).join(Shipment).filter(Shipment.shipper_id == current_user.id).order_by(Booking.created_at.desc()).all()
    else:  # transporter
        return db.query(Booking).join(Truck).filter(Truck.transporter_id == current_user.id).order_by(Booking.created_at.desc()).all()

@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    return booking

@router.put("/{booking_id}/status", response_model=BookingResponse)
def update_booking_status(
    booking_id: int,
    status_in: StatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    new_status = status_in.status.lower()
    if new_status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}"
        )

    booking.status = new_status
    if booking.shipment:
        booking.shipment.status = new_status

    history_entry = StatusHistory(
        booking_id=booking.id,
        status=new_status,
        notes=status_in.notes or f"Status updated by {current_user.name}"
    )
    db.add(history_entry)
    db.commit()
    db.refresh(booking)

    return booking
