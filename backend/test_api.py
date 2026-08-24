import sys
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_tests():
    print("=== 1. Health Check ===")
    res = client.get("/api/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print(" Health check OK:", res.json())

    print("\n=== 2. Auth: Login Shipper ===")
    res = client.post("/api/auth/login", json={"email": "shipper@demo.com", "password": "demo123"})
    assert res.status_code == 200, f"Shipper login failed: {res.text}"
    shipper_token = res.json()["access_token"]
    shipper_headers = {"Authorization": f"Bearer {shipper_token}"}
    print(" Shipper Login OK. User:", res.json()["user"]["name"])

    print("\n=== 3. Auth: Login Transporter ===")
    res = client.post("/api/auth/login", json={"email": "transporter@demo.com", "password": "demo123"})
    assert res.status_code == 200, f"Transporter login failed: {res.text}"
    transporter_token = res.json()["access_token"]
    transporter_headers = {"Authorization": f"Bearer {transporter_token}"}
    print(" Transporter Login OK. User:", res.json()["user"]["name"])

    print("\n=== 4. Post New Shipment (Shipper) ===")
    shipment_payload = {
        "origin": "Pune",
        "destination": "Ahmedabad",
        "cargo_type": "Automotive Parts",
        "weight": 14.5,
        "preferred_date": "2026-08-28",
        "pickup_window": "Morning (08:00 – 12:00)",
        "notes": "Test shipment payload"
    }
    res = client.post("/api/shipments", json=shipment_payload, headers=shipper_headers)
    assert res.status_code == 200, f"Post shipment failed: {res.text}"
    new_shipment = res.json()
    print(" Shipment Created:", f"ID #{new_shipment['id']} ({new_shipment['origin']} -> {new_shipment['destination']}, {new_shipment['weight']}t)")

    print("\n=== 5. Post Empty-Return Truck Route (Transporter) ===")
    truck_payload = {
        "truck_number": "MH-12-PQ-9999 (BharatBenz 2823R)",
        "capacity": 18.0,
        "route_origin": "Pune",
        "route_destination": "Ahmedabad",
        "available_date": "2026-08-28"
    }
    res = client.post("/api/trucks", json=truck_payload, headers=transporter_headers)
    assert res.status_code == 200, f"Post truck failed: {res.text}"
    new_truck = res.json()
    print(" Truck Registered:", f"ID #{new_truck['id']} ({new_truck['route_origin']} -> {new_truck['route_destination']}, {new_truck['capacity']}t capacity)")

    print("\n=== 6. Matching Engine Verification ===")
    res = client.get(f"/api/matches/shipment/{new_shipment['id']}")
    assert res.status_code == 200, f"Match query failed: {res.text}"
    matches = res.json()
    assert len(matches) > 0, "Expected at least 1 match for the shipment"
    match = matches[0]
    print(f" Match Found! Truck #{match['truck']['id']} matches Shipment #{match['shipment']['id']}")
    print(f"   Route: {match['shipment']['origin']} -> {match['shipment']['destination']}")
    print(f"   Distance: {match['estimated_distance_km']} km | Estimated Price: INR {match['estimated_price_inr']:,.2f}")

    print("\n=== 7. Create Booking Flow ===")
    booking_payload = {
        "shipment_id": new_shipment["id"],
        "truck_id": new_truck["id"],
        "price": match["estimated_price_inr"]
    }
    res = client.post("/api/bookings", json=booking_payload, headers=shipper_headers)
    assert res.status_code == 200, f"Create booking failed: {res.text}"
    booking = res.json()
    print(" Booking Created:", f"ID #{booking['id']} | Status: {booking['status']} | Price: INR {booking['price']:,.2f}")

    print("\n=== 8. Status Progression (Requested -> Confirmed -> Picked Up -> In Transit -> Delivered) ===")
    statuses = ["confirmed", "picked_up", "in_transit", "delivered"]
    for s in statuses:
        res = client.put(f"/api/bookings/{booking['id']}/status", json={"status": s, "notes": f"Progressed to {s}"}, headers=transporter_headers)
        assert res.status_code == 200, f"Status update to {s} failed: {res.text}"
        updated_booking = res.json()
        print(f" Status Updated -> {updated_booking['status'].upper()}")

    print("\n=== 9. Verify Booking Detail & Audit History ===")
    res = client.get(f"/api/bookings/{booking['id']}", headers=shipper_headers)
    assert res.status_code == 200
    booking_detail = res.json()
    assert len(booking_detail["history"]) == 5, f"Expected 5 history entries, got {len(booking_detail['history'])}"
    print(f" Status History Log has {len(booking_detail['history'])} entries:")
    for h in booking_detail["history"]:
        print(f"   - [{h['timestamp']}] {h['status']}: {h['notes']}")

    print("\n========================================================")
    print(" ALL BACKEND API & MATCHING TESTS PASSED SUCCESSFULLY! ")
    print("========================================================")

if __name__ == "__main__":
    try:
        run_tests()
    except Exception as e:
        print(f"TEST FAILED: {e}")
        sys.exit(1)
