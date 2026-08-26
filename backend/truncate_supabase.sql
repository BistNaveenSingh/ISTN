-- Truncate all tables and reset primary key auto-increment sequences in Supabase PostgreSQL
TRUNCATE TABLE status_history, bookings, shipments, trucks, users RESTART IDENTITY CASCADE;
