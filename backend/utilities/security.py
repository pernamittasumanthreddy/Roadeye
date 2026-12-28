"""Upload magic-byte signature validation & security utilities."""

from __future__ import annotations

from django.core.exceptions import ValidationError

IMAGE_MAGIC_SIGNATURES: tuple[tuple[str, tuple[bytes, ...]], ...] = (
    ("jpeg", (b"\xff\xd8\xff",)),
    ("png", (b"\x89PNG\r\n\x1a\n",)),
    ("webp", (b"RIFF",)),
    ("bmp", (b"BM",)),
    ("gif", (b"GIF87a", b"GIF89a")),
)

BLOCKED_PREFIXES: tuple[bytes, ...] = (
    b"MZ",        # Windows PE executable
    b"\x7fELF",   # Linux ELF binary
    b"<!DOCTYP",  # HTML disguised as media
    b"<html",
    b"<script",
    b"<?php",
)


def verify_image_magic_bytes(raw_bytes: bytes) -> str:
    """Validate uploaded bytes match a genuine image header and are not disguised scripts/binaries."""
    if len(raw_bytes) < 12:
        raise ValidationError("Uploaded image file is too small or truncated.")
    lower_head = raw_bytes[:32].lstrip().lower()
    for bad in BLOCKED_PREFIXES:
        if lower_head.startswith(bad.lower()):
            raise ValidationError("Blocked potentially unsafe file content disguised as an image.")
    for fmt, sigs in IMAGE_MAGIC_SIGNATURES:
        if any(raw_bytes.startswith(sig) for sig in sigs):
            if fmt == "webp" and raw_bytes[8:12] != b"WEBP":
                continue
            return fmt
    raise ValidationError("File signature does not match a supported image format (JPEG, PNG, WEBP, BMP).")
