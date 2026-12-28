# ADR-002: Dual SQLite Development / PostgreSQL + PostGIS Production

- **Status:** Accepted
- **Date:** 2026-12-28

## Context
Contributors and evaluators should be able to boot RoadEye immediately without installing Docker or PostgreSQL, while production deployments require PostGIS spatial indexing and concurrency.

## Decision
Select the database backend via the `DB_ENGINE` environment variable (`sqlite` default for local development, `postgres` for Docker Compose / production with `postgis/postgis:16-3.4`).

## Consequences
- Zero-config local testing and CI speed.
- Production indexes maintained under `database/schemas/002_spatial_indexes.sql`.
