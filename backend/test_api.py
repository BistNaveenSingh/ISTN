import sys
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_tests():
    print("=== 1. Health Check ===")
    res = client.get("/api/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print(" Health check OK:", res.json())

    print("\n=== 2. Auth: Register/Login Shipper ===")
    shipper_email = f"test_shipper_{secrets.token_hex(4)}@test.com"
    res = client.post("/api/auth/register", json={
        "name": "Test Shipper", "email": shipper_email, "password": "password123", "role": "shipper", "phone": "+91 99999 11111", "company": "Test Shipper Logistics"
    })
    if res.status_code != 200:
        res = client.post("/api/auth/login", json={"email": shipper_email, "password": "password123"})
    assert res.status_code == 200, f"Shipper auth failed: {res.text}"
    shipper_token = res.json()["access_token"]
    shipper_headers = {"Authorization": f"Bearer {shipper_token}"}
    print(" Shipper Auth OK. User:", res.json()["user"]["name"])

    print("\n=== 3. Auth: Register/Login Transporter ===")
    trans_email = f"test_trans_{secrets.token_hex(4)}@test.com"
    res = client.post("/api/auth/register", json={
        "name": "Test Transporter", "email": trans_email, "password": "password123", "role": "transporter", "phone": "+91 88888 22222", "company": "Test Roadways"
    })
    if res.status_code != 200:
        res = client.post("/api/auth/login", json={"email": trans_email, "password": "password123"})
    assert res.status_code == 200, f"Transporter auth failed: {res.text}"
    transporter_token = res.json()["access_token"]
    transporter_headers = {"Authorization": f"Bearer {transporter_token}"}
    print(" Transporter Auth OK. User:", res.json()["user"]["name"])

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

    print("\n=== 7. Create Booking Flow ===")
    booking_payload = {
        "shipment_id": new_shipment["id"],
        "truck_id": new_truck["id"],
        "price": match["estimated_price_inr"]
    }
    res = client.post("/api/bookings", json=booking_payload, headers=shipper_headers)
    assert res.status_code == 200, f"Create booking failed: {res.text}"
    booking = res.json()
    print(" Booking Created:", f"ID #{booking['id']} | Status: {booking['status']}")

    print("\n=== 8. Status Progression & Tracking Token Generation ===")
    # Transition to confirmed
    res = client.put(f"/api/bookings/{booking['id']}/status", json={"status": "confirmed", "notes": "Confirmed"}, headers=transporter_headers)
    assert res.status_code == 200

    # Transition to picked_up -> must generate tracking_token!
    res = client.put(f"/api/bookings/{booking['id']}/status", json={"status": "picked_up", "notes": "Cargo loaded into truck"}, headers=transporter_headers)
    assert res.status_code == 200
    picked_booking = res.json()
    tracking_token = picked_booking.get("tracking_token")
    assert tracking_token is not None, "Tracking token must be generated upon cargo load (picked_up)"
    print(f" Cargo Loaded into Truck! Live Tracking Token generated: {tracking_token}")

    print("\n=== 9. Transporter Transmits Live GPS Location Update ===")
    location_payload = {
        "current_lat": 18.5204,
        "current_lng": 73.8567,
        "current_location_name": "NH48 Express Toll Plaza near Pune"
    }
    res = client.put(f"/api/bookings/{booking['id']}/location", json=location_payload, headers=transporter_headers)
    assert res.status_code == 200, f"Location update failed: {res.text}"
    updated_loc = res.json()
    print(f" Live Location Updated: {updated_loc['current_location_name']} ({updated_loc['current_lat']}, {updated_loc['current_lng']})")

    print("\n=== 10. Public Receiver Tracking Query (No Auth Required) ===")
    res = client.get(f"/api/bookings/track/{tracking_token}")
    assert res.status_code == 200, f"Public tracking failed: {res.text}"
    track_info = res.json()
    assert track_info["current_location_name"] == "NH48 Express Toll Plaza near Pune"
    print(f" Public Receiver Tracking OK: Status={track_info['status']}, Vehicle Location={track_info['current_location_name']}")

    print("\n========================================================")
    print(" ALL BACKEND API & LIVE TRACKING TESTS PASSED SUCCESSFULLY! ")
    print("========================================================")

if __name__ == "__main__":
    import secrets
    try:
        run_tests()
    except Exception as e:
        print(f"TEST FAILED: {e}")
        sys.exit(1)
