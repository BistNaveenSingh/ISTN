-- ===================================================================
-- India Shared Transport Network (ISTN) — Supabase PostgreSQL Schema
-- ===================================================================

-- 1. Create Users Table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL, -- "shipper", "transporter", "admin"
    phone VARCHAR(20),
    company VARCHAR(100),
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc')
);

CREATE INDEX IF NOT EXISTS ix_users_id ON users (id);
CREATE INDEX IF NOT EXISTS ix_users_email ON users (email);

-- 2. Create Shipments Table
CREATE TABLE IF NOT EXISTS shipments (
    id SERIAL PRIMARY KEY,
    shipper_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    origin VARCHAR(100) NOT NULL,
    destination VARCHAR(100) NOT NULL,
    cargo_type VARCHAR(100) NOT NULL,
    weight DOUBLE PRECISION NOT NULL, -- Metric tons
    preferred_date VARCHAR(20) NOT NULL, -- YYYY-MM-DD
    pickup_window VARCHAR(50),
    status VARCHAR(30) DEFAULT 'pending', -- pending, confirmed, picked_up, in_transit, delivered, cancelled
    notes TEXT,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc')
);

CREATE INDEX IF NOT EXISTS ix_shipments_id ON shipments (id);
CREATE INDEX IF NOT EXISTS ix_shipments_origin ON shipments (origin);
CREATE INDEX IF NOT EXISTS ix_shipments_destination ON shipments (destination);

-- 3. Create Trucks Table
CREATE TABLE IF NOT EXISTS trucks (
    id SERIAL PRIMARY KEY,
    transporter_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    truck_number VARCHAR(50) NOT NULL,
    capacity DOUBLE PRECISION NOT NULL, -- Metric tons
    route_origin VARCHAR(100) NOT NULL,
    route_destination VARCHAR(100) NOT NULL,
    available_date VARCHAR(20) NOT NULL, -- YYYY-MM-DD
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc')
);

CREATE INDEX IF NOT EXISTS ix_trucks_id ON trucks (id);
CREATE INDEX IF NOT EXISTS ix_trucks_route_origin ON trucks (route_origin);
CREATE INDEX IF NOT EXISTS ix_trucks_route_destination ON trucks (route_destination);

-- 4. Create Bookings Table
CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    shipment_id INTEGER NOT NULL REFERENCES shipments(id) ON DELETE CASCADE,
    truck_id INTEGER NOT NULL REFERENCES trucks(id) ON DELETE CASCADE,
    requester_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    status VARCHAR(30) DEFAULT 'requested', -- requested, confirmed, picked_up, in_transit, delivered, cancelled
    price DOUBLE PRECISION,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc'),
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc')
);

CREATE INDEX IF NOT EXISTS ix_bookings_id ON bookings (id);

-- 5. Create Status History Table
CREATE TABLE IF NOT EXISTS status_history (
    id SERIAL PRIMARY KEY,
    booking_id INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    status VARCHAR(30) NOT NULL,
    notes VARCHAR(255),
    timestamp TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc')
);

CREATE INDEX IF NOT EXISTS ix_status_history_id ON status_history (id);
