import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # "shipper", "transporter", "admin"
    phone = Column(String(20), nullable=True)
    company = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    shipments = relationship("Shipment", back_populates="shipper")
    trucks = relationship("Truck", back_populates="transporter")


class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True)
    shipper_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    origin = Column(String(100), nullable=False, index=True)
    destination = Column(String(100), nullable=False, index=True)
    cargo_type = Column(String(100), nullable=False)
    weight = Column(Float, nullable=False)  # Metric tons
    preferred_date = Column(String(20), nullable=False)  # YYYY-MM-DD
    pickup_window = Column(String(50), nullable=True)
    status = Column(String(30), default="pending")  # pending, confirmed, picked_up, in_transit, delivered, cancelled
    cargo_image = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    shipper = relationship("User", back_populates="shipments")
    bookings = relationship("Booking", back_populates="shipment")


class Truck(Base):
    __tablename__ = "trucks"

    id = Column(Integer, primary_key=True, index=True)
    transporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    truck_number = Column(String(50), nullable=False)
    capacity = Column(Float, nullable=False)  # Metric tons
    route_origin = Column(String(100), nullable=False, index=True)
    route_destination = Column(String(100), nullable=False, index=True)
    available_date = Column(String(20), nullable=False)  # YYYY-MM-DD
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    transporter = relationship("User", back_populates="trucks")
    bookings = relationship("Booking", back_populates="truck")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    shipment_id = Column(Integer, ForeignKey("shipments.id"), nullable=False)
    truck_id = Column(Integer, ForeignKey("trucks.id"), nullable=False)
    requester_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(30), default="requested")  # requested, confirmed, picked_up, in_transit, delivered, cancelled
    price = Column(Float, nullable=True)
    tracking_token = Column(String(64), unique=True, index=True, nullable=True)
    current_lat = Column(Float, nullable=True)
    current_lng = Column(Float, nullable=True)
    current_location_name = Column(String(255), nullable=True)
    last_updated_gps = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    shipment = relationship("Shipment", back_populates="bookings")
    truck = relationship("Truck", back_populates="bookings")
    history = relationship("StatusHistory", back_populates="booking", cascade="all, delete-orphan")


class StatusHistory(Base):
    __tablename__ = "status_history"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    status = Column(String(30), nullable=False)
    notes = Column(String(255), nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    booking = relationship("Booking", back_populates="history")
