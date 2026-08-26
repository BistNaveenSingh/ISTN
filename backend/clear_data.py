from app.database import SessionLocal, engine, Base
from app.models import User, Shipment, Truck, Booking, StatusHistory

def clear_all_data():
    print("Recreating database tables code-first...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Database tables & columns updated successfully.")

if __name__ == "__main__":
    clear_all_data()
