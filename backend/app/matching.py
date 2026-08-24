from datetime import datetime
from typing import List, Tuple
from sqlalchemy.orm import Session
from .models import Shipment, Truck, Booking

# Approximate road distances in km between major Indian freight hubs
DISTANCES = {
    ("Mumbai", "Delhi"): 1400,
    ("Mumbai", "Bengaluru"): 980,
    ("Mumbai", "Hyderabad"): 710,
    ("Mumbai", "Pune"): 150,
    ("Mumbai", "Chennai"): 1340,
    ("Mumbai", "Kolkata"): 2050,
    ("Mumbai", "Ahmedabad"): 530,
    ("Mumbai", "Jaipur"): 1150,
    ("Mumbai", "Lucknow"): 1370,
    ("Delhi", "Bengaluru"): 2150,
    ("Delhi", "Hyderabad"): 1550,
    ("Delhi", "Chennai"): 2180,
    ("Delhi", "Pune"): 1410,
    ("Delhi", "Kolkata"): 1530,
    ("Delhi", "Ahmedabad"): 940,
    ("Delhi", "Jaipur"): 280,
    ("Delhi", "Lucknow"): 550,
    ("Bengaluru", "Hyderabad"): 570,
    ("Bengaluru", "Chennai"): 350,
    ("Bengaluru", "Pune"): 840,
    ("Bengaluru", "Kolkata"): 1880,
    ("Bengaluru", "Ahmedabad"): 1500,
    ("Bengaluru", "Jaipur"): 1870,
    ("Bengaluru", "Lucknow"): 1950,
    ("Hyderabad", "Chennai"): 630,
    ("Hyderabad", "Pune"): 560,
    ("Hyderabad", "Kolkata"): 1500,
    ("Hyderabad", "Ahmedabad"): 1240,
    ("Hyderabad", "Jaipur"): 1530,
    ("Hyderabad", "Lucknow"): 1370,
    ("Chennai", "Pune"): 1180,
    ("Chennai", "Kolkata"): 1670,
    ("Chennai", "Ahmedabad"): 1850,
    ("Chennai", "Jaipur"): 2100,
    ("Chennai", "Lucknow"): 2000,
    ("Pune", "Kolkata"): 1900,
    ("Pune", "Ahmedabad"): 670,
    ("Pune", "Jaipur"): 1260,
    ("Pune", "Lucknow"): 1420,
    ("Kolkata", "Ahmedabad"): 2000,
    ("Kolkata", "Jaipur"): 1700,
    ("Kolkata", "Lucknow"): 1000,
    ("Ahmedabad", "Jaipur"): 660,
    ("Ahmedabad", "Lucknow"): 1100,
    ("Jaipur", "Lucknow"): 580
}

def get_distance(origin: str, destination: str) -> int:
    return DISTANCES.get((origin, destination)) or DISTANCES.get((destination, origin)) or 800

def calculate_estimated_price(origin: str, destination: str, weight_tons: float) -> float:
    dist = get_distance(origin, destination)
    # Average Indian freight base rate: ~₹3.50 per ton-km
    return round(dist * weight_tons * 3.5, 2)

def calculate_date_difference(d1_str: str, d2_str: str) -> int:
    try:
        dt1 = datetime.strptime(d1_str, "%Y-%m-%d")
        dt2 = datetime.strptime(d2_str, "%Y-%m-%d")
        return abs((dt1 - dt2).days)
    except Exception:
        return 0

MATCH_DATE_WINDOW_DAYS = 3

def find_matching_trucks_for_shipment(db: Session, shipment: Shipment) -> List[Tuple[Truck, int, float, int]]:
    """
    Finds available trucks matching the shipment's route, date window, and capacity.
    Returns list of (Truck, distance_km, estimated_price_inr, date_diff_days).
    """
    active_truck_ids = [
        b.truck_id for b in db.query(Booking).filter(
            Booking.status.in_(["confirmed", "picked_up", "in_transit"])
        ).all()
    ]

    candidate_trucks = db.query(Truck).filter(
        Truck.is_available == True,
        Truck.route_origin.ilike(shipment.origin),
        Truck.route_destination.ilike(shipment.destination),
        Truck.capacity >= shipment.weight,
        ~Truck.id.in_(active_truck_ids) if active_truck_ids else True
    ).all()

    matches = []
    for truck in candidate_trucks:
        diff_days = calculate_date_difference(truck.available_date, shipment.preferred_date)
        if diff_days <= MATCH_DATE_WINDOW_DAYS:
            dist = get_distance(shipment.origin, shipment.destination)
            price = calculate_estimated_price(shipment.origin, shipment.destination, shipment.weight)
            matches.append((truck, dist, price, diff_days))

    return matches

def find_matching_shipments_for_truck(db: Session, truck: Truck) -> List[Tuple[Shipment, int, float, int]]:
    """
    Finds pending shipments matching the truck's available return route, date window, and capacity.
    Returns list of (Shipment, distance_km, estimated_price_inr, date_diff_days).
    """
    booked_shipment_ids = [
        b.shipment_id for b in db.query(Booking).filter(
            Booking.status.in_(["confirmed", "picked_up", "in_transit", "delivered"])
        ).all()
    ]

    candidate_shipments = db.query(Shipment).filter(
        Shipment.status.in_(["pending", "requested"]),
        Shipment.origin.ilike(truck.route_origin),
        Shipment.destination.ilike(truck.route_destination),
        Shipment.weight <= truck.capacity,
        ~Shipment.id.in_(booked_shipment_ids) if booked_shipment_ids else True
    ).all()

    matches = []
    for shipment in candidate_shipments:
        diff_days = calculate_date_difference(shipment.preferred_date, truck.available_date)
        if diff_days <= MATCH_DATE_WINDOW_DAYS:
            dist = get_distance(truck.route_origin, truck.route_destination)
            price = calculate_estimated_price(truck.route_origin, truck.route_destination, shipment.weight)
            matches.append((shipment, dist, price, diff_days))

    return matches
