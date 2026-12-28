-- RoadEye PostgreSQL / PostGIS initialization script
-- Enables PostGIS and useful indexing extensions for municipal road networks.

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
