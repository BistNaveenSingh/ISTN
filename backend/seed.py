import datetime
from app.database import SessionLocal, engine, Base
from app.models import User, Shipment, Truck, Booking, StatusHistory
from app.auth import hash_password

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Check if data already exists
    if db.query(User).first():
        print("Database already contains data. Skipping seed.")
        db.close()
        return

    print("Seeding India Shared Transport Network database...")

    # 1. Create Demo Users
    pwd_hash = hash_password("demo123")

    shipper1 = User(
        name="Rajesh Sharma",
        email="shipper@demo.com",
        password_hash=pwd_hash,
        role="shipper",
        phone="+91 98765 43210",
        company="Apex Textiles Ltd"
    )
    shipper2 = User(
        name="Priya Patel",
        email="priya@cargohub.in",
        password_hash=pwd_hash,
        role="shipper",
        phone="+91 87654 32109",
        company="Deccan FMCG Corp"
    )
    transporter1 = User(
        name="Vikram Singh",
        email="transporter@demo.com",
        password_hash=pwd_hash,
        role="transporter",
        phone="+91 76543 21098",
        company="Singh Roadways"
    )
    transporter2 = User(
        name="Arun Kumar",
        email="arun@bharattrans.com",
        password_hash=pwd_hash,
        role="transporter",
        phone="+91 65432 10987",
        company="Bharat TransLogix"
    )
    admin_user = User(
        name="System Admin",
        email="admin@demo.com",
        password_hash=pwd_hash,
        role="admin",
        phone="+91 54321 09876",
        company="ISTN Operations"
    )

    db.add_all([shipper1, shipper2, transporter1, transporter2, admin_user])
    db.commit()

    # 2. Dates relative to today
    today = datetime.date.today()
    d1 = (today + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    d2 = (today + datetime.timedelta(days=2)).strftime("%Y-%m-%d")
    d3 = (today + datetime.timedelta(days=3)).strftime("%Y-%m-%d")
    d4 = (today + datetime.timedelta(days=4)).strftime("%Y-%m-%d")
    d5 = (today + datetime.timedelta(days=5)).strftime("%Y-%m-%d")

    # 3. Create Shipments
    s1 = Shipment(
        shipper_id=shipper1.id,
        origin="Mumbai",
        destination="Delhi",
        cargo_type="Textiles & Apparel",
        weight=24.5,
        preferred_date=d1,
        pickup_window="Morning (08:00 – 12:00)",
        status="in_transit",
        notes="High-density fabric bales. Require tarp cover."
    )
    s2 = Shipment(
        shipper_id=shipper1.id,
        origin="Bengaluru",
        destination="Hyderabad",
        cargo_type="Electronics & Tech",
        weight=12.0,
        preferred_date=d2,
        pickup_window="Afternoon (12:00 – 16:00)",
        status="pending",
        notes="Fragile server racks in palletized cartons."
    )
    s3 = Shipment(
        shipper_id=shipper1.id,
        origin="Chennai",
        destination="Pune",
        cargo_type="Automotive Parts",
        weight=18.2,
        preferred_date=d3,
        pickup_window="Morning (08:00 – 12:00)",
        status="pending",
        notes="Engine blocks and transmission casings."
    )
    s4 = Shipment(
        shipper_id=shipper2.id,
        origin="Delhi",
        destination="Mumbai",
        cargo_type="FMCG & Consumer Goods",
        weight=20.0,
        preferred_date=d2,
        pickup_window="Evening (16:00 – 20:00)",
        status="requested",
        notes="Packaged food products."
    )
    s5 = Shipment(
        shipper_id=shipper2.id,
        origin="Hyderabad",
        destination="Bengaluru",
        cargo_type="Heavy Machinery",
        weight=15.0,
        preferred_date=d4,
        pickup_window="Morning (08:00 – 12:00)",
        status="confirmed",
        notes="Industrial pumps and hydraulic equipment."
    )

    db.add_all([s1, s2, s3, s4, s5])
    db.commit()

    # 4. Create Trucks (Empty-return availability)
    t1 = Truck(
        transporter_id=transporter1.id,
        truck_number="MH-04-AB-1234 (TATA Signa 4225.T)",
        capacity=25.0,
        route_origin="Mumbai",
        route_destination="Delhi",
        available_date=d1,
        is_available=True
    )
    t2 = Truck(
        transporter_id=transporter1.id,
        truck_number="TS-07-CD-5678 (Ashok Leyland 3118)",
        capacity=16.0,
        route_origin="Hyderabad",
        route_destination="Bengaluru",
        available_date=d4,
        is_available=True
    )
    t3 = Truck(
        transporter_id=transporter2.id,
        truck_number="KA-01-EF-9012 (BharatBenz 3523R)",
        capacity=22.0,
        route_origin="Bengaluru",
        route_destination="Hyderabad",
        available_date=d2,
        is_available=True
    )
    t4 = Truck(
        transporter_id=transporter2.id,
        truck_number="DL-01-GH-3456 (Mahindra Blazo X 35)",
        capacity=22.0,
        route_origin="Delhi",
        route_destination="Mumbai",
        available_date=d2,
        is_available=True
    )
    t5 = Truck(
        transporter_id=transporter1.id,
        truck_number="TN-09-JK-7890 (Eicher Pro 6049)",
        capacity=20.0,
        route_origin="Chennai",
        route_destination="Pune",
        available_date=d3,
        is_available=True
    )

    db.add_all([t1, t2, t3, t4, t5])
    db.commit()

    # 5. Create Bookings & Status History
    b1 = Booking(
        shipment_id=s1.id,
        truck_id=t1.id,
        requester_id=shipper1.id,
        status="in_transit",
        price=120050.0
    )
    b2 = Booking(
        shipment_id=s5.id,
        truck_id=t2.id,
        requester_id=shipper2.id,
        status="confirmed",
        price=29925.0
    )
    b3 = Booking(
        shipment_id=s4.id,
        truck_id=t4.id,
        requester_id=transporter2.id,
        status="requested",
        price=98000.0
    )

    db.add_all([b1, b2, b3])
    db.commit()

    # History for b1
    h1 = StatusHistory(booking_id=b1.id, status="requested", notes="Booking request sent by Shipper Rajesh")
    h2 = StatusHistory(booking_id=b1.id, status="confirmed", notes="Booking confirmed by Transporter Vikram")
    h3 = StatusHistory(booking_id=b1.id, status="picked_up", notes="Cargo loaded and verified in Mumbai hub")
    h4 = StatusHistory(booking_id=b1.id, status="in_transit", notes="Vehicle in transit on NH48 towards Delhi")

    # History for b2
    h5 = StatusHistory(booking_id=b2.id, status="requested", notes="Booking initiated")
    h6 = StatusHistory(booking_id=b2.id, status="confirmed", notes="Booking confirmed by transporter")

    # History for b3
    h7 = StatusHistory(booking_id=b3.id, status="requested", notes="Transporter offered return trip availability")

    db.add_all([h1, h2, h3, h4, h5, h6, h7])
    db.commit()

    print("Seeding successfully completed!")
    db.close()

if __name__ == "__main__":
    seed_database()
