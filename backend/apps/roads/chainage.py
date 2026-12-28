"""Road segment chainage validation and linear splitting helpers."""

from __future__ import annotations


def validate_chainage_ranges(segments: list[tuple[float, float]]) -> list[str]:
    """Detect negative lengths or overlapping chainage intervals along a corridor."""
    errors: list[str] = []
    ordered = sorted(segments, key=lambda s: s[0])
    for idx, (s, e) in enumerate(ordered):
        if e <= s:
            errors.append(f"Segment {idx + 1}: end chainage ({e}) must exceed start ({s}).")
        if idx > 0 and s < ordered[idx - 1][1]:
            errors.append(f"Segment {idx + 1}: overlaps previous segment ending at {ordered[idx - 1][1]} km.")
    return errors


def split_road_chainages(length_km: float, segment_length_km: float = 0.5) -> list[tuple[float, float]]:
    """Split a corridor length into even contiguous (start_km, end_km) segments."""
    if length_km <= 0 or segment_length_km <= 0:
        return []
    out: list[tuple[float, float]] = []
    cur = 0.0
    while cur < length_km - 1e-6:
        nxt = min(length_km, round(cur + segment_length_km, 3))
        out.append((round(cur, 3), round(nxt, 3)))
        cur = nxt
    return out
