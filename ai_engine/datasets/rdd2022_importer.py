"""Convert RDD2022 Pascal-VOC XML annotations into normalized RoadEye YOLO `.txt` labels."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from ai_engine.constants import DEFECT_CLASSES

CLASS_TO_ID: dict[str, int] = {code: idx for idx, code in enumerate(DEFECT_CLASSES.keys())}

RDD_TO_ROADEYE: dict[str, str] = {
    "D00": "longitudinal_crack",
    "D10": "transverse_crack",
    "D20": "alligator_crack",
    "D40": "pothole",
    "D43": "damaged_marking",
    "D44": "damaged_marking",
}


def voc_xml_to_yolo_lines(xml_content: str) -> list[str]:
    """Parse one Pascal-VOC XML annotation string and emit normalized YOLO lines."""
    root = ET.fromstring(xml_content)
    size_el = root.find("size")
    if size_el is None:
        return []
    img_w = max(1.0, float(size_el.findtext("width", "0")))
    img_h = max(1.0, float(size_el.findtext("height", "0")))

    lines: list[str] = []
    for obj in root.findall("object"):
        raw_name = (obj.findtext("name") or "").strip()
        mapped = RDD_TO_ROADEYE.get(raw_name)
        if not mapped or mapped not in CLASS_TO_ID:
            continue
        box = obj.find("bndbox")
        if box is None:
            continue
        xmin = max(0.0, min(img_w, float(box.findtext("xmin", "0"))))
        ymin = max(0.0, min(img_h, float(box.findtext("ymin", "0"))))
        xmax = max(0.0, min(img_w, float(box.findtext("xmax", "0"))))
        ymax = max(0.0, min(img_h, float(box.findtext("ymax", "0"))))
        bw = xmax - xmin
        bh = ymax - ymin
        if bw <= 1.0 or bh <= 1.0:
            continue
        cx = (xmin + bw / 2.0) / img_w
        cy = (ymin + bh / 2.0) / img_h
        nw = bw / img_w
        nh = bh / img_h
        lines.append(f"{CLASS_TO_ID[mapped]} {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}")
    return lines


def convert_voc_directory(xml_dir: str | Path, out_labels_dir: str | Path) -> dict[str, int]:
    """Batch-convert every `.xml` annotation in `xml_dir` into YOLO label files."""
    src = Path(xml_dir)
    dst = Path(out_labels_dir)
    dst.mkdir(parents=True, exist_ok=True)
    files_converted = 0
    boxes_written = 0
    for xml_file in sorted(src.glob("*.xml")):
        lines = voc_xml_to_yolo_lines(xml_file.read_text(encoding="utf-8"))
        (dst / f"{xml_file.stem}.txt").write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        files_converted += 1
        boxes_written += len(lines)
    return {"files_converted": files_converted, "boxes_written": boxes_written}
