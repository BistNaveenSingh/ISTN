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

CITY_COORDS = {
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.7041, 77.1025),
    "Bengaluru": (12.9716, 77.5946),
    "Hyderabad": (17.3850, 78.4867),
    "Secunderabad": (17.4399, 78.4983),
    "Chennai": (13.0827, 80.2707),
    "Pune": (18.5204, 73.8567),
    "Kolkata": (22.5726, 88.3639),
    "Ahmedabad": (23.0225, 72.5714),
    "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462),
    "Warangal": (17.9689, 79.5941),
    "Hanamkonda": (18.0000, 79.5800),
    "Kazipet": (17.9800, 79.5200),
    "Nizamabad": (18.6725, 78.0941),
    "Karimnagar": (18.4386, 79.1288),
    "Khammam": (17.2473, 80.1514),
    "Mahbubnagar": (16.7488, 77.9844),
    "Nalgonda": (17.0577, 79.2684),
    "Suryapet": (17.1439, 79.6239),
    "Adilabad": (19.6641, 78.5320),
    "Siddipet": (18.1019, 78.8520),
    "Medak": (18.0454, 78.2618),
    "Wanaparthy": (16.3622, 78.0620),
    "Jagtial": (18.7944, 78.9126),
    "Nirmal": (19.0964, 78.3444),
    "Mancherial": (18.8679, 79.4639),
    "Kamareddy": (18.3228, 78.3444),
    "Kothagudem": (17.5524, 80.6175),
    "Sircilla": (18.3881, 78.8358),
    "Bhongir": (17.5113, 78.8874),
    "Bhadrachalam": (17.6700, 80.8900),
    "Banswada": (18.3800, 77.8800),
    "Bhainsa": (19.1000, 77.9600),
    "Bellampalli": (19.0500, 79.4900),
    "Gadwal": (16.2333, 77.8000),
    "Armoor": (18.7900, 78.2900),
    "Bodhan": (18.6600, 77.8900),
    "Metpally": (18.8100, 78.5800),
    "Kukatpally": (17.4947, 78.3996),
    "Gachibowli": (17.4401, 78.3489),
    "HITEC City": (17.4435, 78.3772),
    "Madhapur": (17.4483, 78.3915),
    "Uppal": (17.4056, 78.5593),
    "LB Nagar": (17.3457, 78.5522),
    "Miyapur": (17.4969, 78.3588),
    "Shamshabad": (17.2483, 78.4372),
    "Kompally": (17.5400, 78.4800),
    "Dilsukhnagar": (17.3688, 78.5247),
    "Patancheru": (17.5300, 78.2600),
    "BHEL": (17.5000, 78.2900),
    "Ameerpet": (17.4375, 78.4482),
}

import math

def calculate_lat_lng_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    R = 6371.0
    dLat = math.radians(lat2 - lat1)
    dLon = math.radians(lon2 - lon1)
    a = (math.sin(dLat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dLon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    straight_dist = R * c
    return max(30, round(straight_dist * 1.25))

def get_distance(origin: str, destination: str) -> int:
    if not origin or not destination:
        return 300
    clean_orig = origin.split(',')[0].strip()
    clean_dest = destination.split(',')[0].strip()
    
    if (clean_orig, clean_dest) in DISTANCES:
        return DISTANCES[(clean_orig, clean_dest)]
    if (clean_dest, clean_orig) in DISTANCES:
        return DISTANCES[(clean_dest, clean_orig)]

    c1 = CITY_COORDS.get(clean_orig) or next((v for k, v in CITY_COORDS.items() if k in origin), None)
    c2 = CITY_COORDS.get(clean_dest) or next((v for k, v in CITY_COORDS.items() if k in destination), None)

    if c1 and c2:
        return calculate_lat_lng_distance(c1[0], c1[1], c2[0], c2[1])

    return 320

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
