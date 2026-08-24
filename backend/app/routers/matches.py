from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Shipment, Truck, User
from ..schemas import MatchResponse
from ..auth import get_current_user
from ..matching import find_matching_trucks_for_shipment, find_matching_shipments_for_truck

router = APIRouter(prefix="/api/matches", tags=["Matching Engine"])

@router.get("/shipment/{shipment_id}", response_model=List[MatchResponse])
def get_matches_for_shipment(shipment_id: int, db: Session = Depends(get_db)):
    shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
    if not shipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shipment not found")

    matches = find_matching_trucks_for_shipment(db, shipment)
    results = []
    for truck, dist, price, diff in matches:
        results.append(MatchResponse(
            shipment=shipment,
            truck=truck,
            estimated_distance_km=dist,
            estimated_price_inr=price,
            date_difference_days=diff
        ))
    return results

@router.get("/truck/{truck_id}", response_model=List[MatchResponse])
def get_matches_for_truck(truck_id: int, db: Session = Depends(get_db)):
    truck = db.query(Truck).filter(Truck.id == truck_id).first()
    if not truck:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Truck not found")

    matches = find_matching_shipments_for_truck(db, truck)
    results = []
    for shipment, dist, price, diff in matches:
        results.append(MatchResponse(
            shipment=shipment,
            truck=truck,
            estimated_distance_km=dist,
            estimated_price_inr=price,
            date_difference_days=diff
        ))
    return results

@router.get("/my", response_model=List[MatchResponse])
def get_my_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    results = []
    if current_user.role == "shipper":
        my_shipments = db.query(Shipment).filter(
            Shipment.shipper_id == current_user.id,
            Shipment.status.in_(["pending", "requested"])
        ).all()
        for s in my_shipments:
            matches = find_matching_trucks_for_shipment(db, s)
            for truck, dist, price, diff in matches:
                results.append(MatchResponse(
                    shipment=s,
                    truck=truck,
                    estimated_distance_km=dist,
                    estimated_price_inr=price,
                    date_difference_days=diff
                ))
    elif current_user.role == "transporter":
        my_trucks = db.query(Truck).filter(
            Truck.transporter_id == current_user.id,
            Truck.is_available == True
        ).all()
        for t in my_trucks:
            matches = find_matching_shipments_for_truck(db, t)
            for shipment, dist, price, diff in matches:
                results.append(MatchResponse(
                    shipment=shipment,
                    truck=t,
                    estimated_distance_km=dist,
                    estimated_price_inr=price,
                    date_difference_days=diff
                ))
    return results
