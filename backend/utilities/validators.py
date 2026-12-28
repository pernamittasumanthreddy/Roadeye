"""Domain validation helpers for Indian phone numbers, road codes, INR values, and filenames."""

from __future__ import annotations

import re

ROAD_CODE_RE = re.compile(r"^RD-[A-Z0-9]{2,8}-\d{2,5}$")
IN_PHONE_RE = re.compile(r"^(\+91[\-\s]?)?[6-9]\d{9}$")
UNSAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._\-]+")


def is_valid_road_code(code: str) -> bool:
    return bool(ROAD_CODE_RE.match((code or "").strip().upper()))


def is_valid_indian_phone(phone: str) -> bool:
    return bool(IN_PHONE_RE.match((phone or "").strip()))


def sanitize_filename(name: str, fallback: str = "upload.bin") -> str:
    cleaned = UNSAFE_FILENAME_RE.sub("_", (name or "").strip()).strip("._")
    return cleaned[:96] or fallback


def clamp_confidence(value: float, low: float = 0.05, high: float = 0.99) -> float:
    return max(low, min(high, float(value)))
