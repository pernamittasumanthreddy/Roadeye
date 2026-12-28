# RoadEye — Production Deployment Runbook

## 1. Environment Preparation
```bash
cp .env.example .env
# Update DJANGO_SECRET_KEY, POSTGRES_PASSWORD, DJANGO_ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS
```

## 2. Launch Full Stack
```bash
docker compose -f docker-compose.yml -f infrastructure/docker/docker-compose.prod.yml up -d --build
```

## 3. Initial Verification
- Backend liveness: `GET /api/v1/health/`
- Deep readiness check: `check_system_readiness()` (DB + writable media storage)
- Interactive API docs: `GET /api/docs/`

## 4. Backups
```bash
python scripts/backup_roadeye.py
```
Generates a timestamped archive with SHA-256 checksum manifest inside `backups/`.
