"""Overlapping high-resolution image tiling and coordinate mapping back to full frame."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ImageTile:
    index: int
    x0: int
    y0: int
    x1: int
    y1: int
    crop: np.ndarray


def split_into_tiles(image: np.ndarray, tile_size: int = 512, overlap: int = 64) -> list[ImageTile]:
    """Slice a large road image into overlapping tiles preserving original pixel offsets."""
    h, w = image.shape[:2]
    step = max(1, tile_size - overlap)
    tiles: list[ImageTile] = []
    idx = 0
    for y in range(0, h, step):
        y1 = min(h, y + tile_size)
        y0 = max(0, y1 - tile_size)
        for x in range(0, w, step):
            x1 = min(w, x + tile_size)
            x0 = max(0, x1 - tile_size)
            tiles.append(ImageTile(index=idx, x0=x0, y0=y0, x1=x1, y1=y1, crop=image[y0:y1, x0:x1].copy()))
            idx += 1
            if x1 == w:
                break
        if y1 == h:
            break
    return tiles


def remap_tile_bbox(bbox_xywh: tuple[int, int, int, int], tile: ImageTile) -> tuple[int, int, int, int]:
    """Translate a bounding box from tile-local coordinates back to full-frame coordinates."""
    bx, by, bw, bh = bbox_xywh
    return (bx + tile.x0, by + tile.y0, bw, bh)
