# India Shared Transport Network (ISTN) — Coordination & Matching Platform

> **Pitch**: Empty return trips waste truck capacity. A truck going Hyderabad → Bengaluru returns empty, while a business in Bengaluru is separately searching for a truck to send goods to Hyderabad. ISTN closes this gap by matching available empty-return truck capacity with pending cargo shipments in real time.

---

## 🏗️ Architecture & Tech Stack

- **Backend**: Python + FastAPI (High performance asynchronous REST API)
- **Database**: SQLite with SQLAlchemy ORM (Portable, zero-configuration database)
- **Security & Auth**: JWT Bearer Tokens + Passlib/Bcrypt password hashing
- **Matching Engine**: Route match + ±3-day date window + capacity threshold
- **API Documentation**: Automatic interactive Swagger UI at `http://localhost:8000/docs`
- **Frontend**: Single-Page App with Tailwind CSS, Inter & JetBrains Mono typography, Material Symbols

---

## 📁 Project Structure

```
stitch_india_shared_transport_network/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app & CORS configuration
│   │   ├── database.py          # SQLite engine & SQLAlchemy session
│   │   ├── models.py            # User, Shipment, Truck, Booking, StatusHistory
│   │   ├── schemas.py           # Pydantic validation models
│   │   ├── auth.py              # JWT tokens & bcrypt password hashing
│   │   ├── matching.py          # Route & date matching engine + distance matrix
│   │   └── routers/
│   │       ├── auth.py          # /api/auth (register, login, me)
│   │       ├── shipments.py     # /api/shipments (CRUD, my shipments)
│   │       ├── trucks.py        # /api/trucks (register empty legs, query)
│   │       ├── bookings.py      # /api/bookings (lifecycle & status progress)
│   │       └── matches.py       # /api/matches (matching recommendations)
│   ├── requirements.txt         # Python dependencies
│   ├── seed.py                  # Seed script with demo users, shipments, trucks
│   ├── test_api.py              # Automated test suite (all flows verified)
│   ├── run.py                   # Server entry point
│   └── istn.db                  # SQLite database
├── index.html                   # Interactive web app (Industrial Logistics design)
└── README.md                    # Documentation
```

---

## ⚡ Quick Start Guide

### 1. Backend Setup & Run

Navigate to the `backend/` directory and install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

Seed demo data:
```bash
python seed.py
```

Start the FastAPI backend server:
```bash
python run.py
```
- The backend will start on **`http://localhost:8000`**
- Interactive Swagger docs: **`http://localhost:8000/docs`**
- Alternative Redoc: **`http://localhost:8000/redoc`**

### 2. Run Automated API Tests

Run the comprehensive test suite verifying auth, posting, matching, booking, and status updates:

```bash
cd backend
python test_api.py
```

### 3. Open the Frontend Application

Open `index.html` in any modern web browser or run:
```bash
start index.html
```

---

## 🔑 Demo Accounts

| Role | Email | Password | Access / Functionality |
|---|---|---|---|
| **Shipper** | `shipper@demo.com` | `demo123` | Post cargo, see matched return trucks, request bookings |
| **Transporter** | `transporter@demo.com` | `demo123` | Register return truck legs, accept requests, update statuses |
| **Admin** | `admin@demo.com` | `demo123` | Network-wide oversight, all shipments and bookings |

---

## 🧠 Matching Engine Logic

The matching algorithm in `backend/app/matching.py` pairs shipments and trucks based on 4 criteria:

1. **Route Alignment**: `truck.route_origin == shipment.origin` AND `truck.route_destination == shipment.destination`
2. **Date Window**: `|truck.available_date - shipment.preferred_date| <= 3 days`
3. **Weight & Capacity**: `truck.capacity >= shipment.weight`
4. **Availability Filter**: Truck does not have an active conflicting booking (`confirmed`, `picked_up`, or `in_transit`).

---

## 🔄 Booking & Status Lifecycle

The system tracks bookings through explicit audit states:
```
Requested ──▶ Confirmed ──▶ Picked Up ──▶ In Transit ──▶ Delivered
     │
     └──▶ Cancelled
```
Every status change creates an immutable entry in the `StatusHistory` table with timestamp and notes.
