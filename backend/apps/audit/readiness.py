"""Deep readiness probe checking database query execution and media storage writability."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from django.conf import settings
from django.db import connection


def check_system_readiness() -> dict[str, Any]:
    db_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        db_ok = False

    media_root = Path(settings.MEDIA_ROOT)
    media_ok = False
    try:
        media_root.mkdir(parents=True, exist_ok=True)
        probe = media_root / ".readiness_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        media_ok = True
    except OSError:
        media_ok = False

    ready = db_ok and media_ok
    return {
        "ready": ready,
        "checks": {
            "database": "ok" if db_ok else "error",
            "media_storage": "ok" if media_ok else "error",
            "demo_mode": bool(getattr(settings, "ROADEYE_DEMO_MODE", False)),
        },
    }
