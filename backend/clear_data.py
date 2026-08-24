from app.database import SessionLocal, engine, Base
from app.models import User, Shipment, Truck, Booking, StatusHistory

def clear_all_data():
    db = SessionLocal()
    try:
        print("Clearing demo data from database...")
        db.query(StatusHistory).delete()
        db.query(Booking).delete()
        db.query(Shipment).delete()
        db.query(Truck).delete()
        db.query(User).delete()
        db.commit()
        print("All demo data and demo logins have been successfully removed.")
    except Exception as e:
        db.rollback()
        print(f"Error clearing data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    clear_all_data()
