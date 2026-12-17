-- PhysioTrack PostgreSQL initialization script
-- Ensures standard UUID and cryptographic extensions are available in the application database.
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
