"""Group unread notifications into concise executive alert digests."""

from __future__ import annotations

from collections import Counter
from typing import Any


def build_notification_digest(items: list[dict[str, Any]]) -> dict[str, Any]:
    unread = [i for i in items if not i.get("is_read", False)]
    by_type = Counter(str(i.get("notification_type", "system")) for i in unread)
    critical = [i for i in unread if i.get("severity") == "critical"]
    return {
        "total_items": len(items),
        "unread_count": len(unread),
        "critical_unread": len(critical),
        "by_type": dict(by_type),
    }
