"""Unit tests for RDD2022 importer, confusion matrix plots, GPS deduplicator, and PCI index."""

from __future__ import annotations

from ai_engine.datasets.rdd2022_importer import convert_voc_directory, voc_xml_to_yolo_lines
from ai_engine.detection.deduplicator import deduplicate_survey_defects
from ai_engine.evaluation.report_plots import save_confusion_matrix_png
from ai_engine.prediction.pci_index import compute_segment_pci

SAMPLE_VOC_XML = """<annotation>
  <size><width>600</width><height>400</height></size>
  <object><name>D40</name><bndbox><xmin>100</xmin><ymin>150</ymin><xmax>250</xmax><ymax>270</ymax></bndbox></object>
  <object><name>D20</name><bndbox><xmin>300</xmin><ymin>180</ymin><xmax>500</xmax><ymax>360</ymax></bndbox></object>
  <object><name>UNKNOWN</name><bndbox><xmin>1</xmin><ymin>1</ymin><xmax>10</xmax><ymax>10</ymax></bndbox></object>
</annotation>"""


def test_rdd2022_voc_conversion(tmp_path):
    lines = voc_xml_to_yolo_lines(SAMPLE_VOC_XML)
    assert len(lines) == 2
    xml_dir = tmp_path / "xml"
    lbl_dir = tmp_path / "labels"
    xml_dir.mkdir()
    (xml_dir / "India_0001.xml").write_text(SAMPLE_VOC_XML, encoding="utf-8")
    summary = convert_voc_directory(xml_dir, lbl_dir)
    assert summary["files_converted"] == 1
    assert summary["boxes_written"] == 2
    assert (lbl_dir / "India_0001.txt").exists()


def test_confusion_matrix_png_export(tmp_path):
    out = save_confusion_matrix_png([[12, 2], [1, 15]], ["Pothole", "Crack"], tmp_path / "cm.png")
    assert out.exists() and out.stat().st_size > 5000


def test_gps_deduplicator():
    items = [
        {"defect_class": "pothole", "latitude": 17.4401, "longitude": 78.3489, "confidence": 0.91},
        {"defect_class": "pothole", "latitude": 17.44013, "longitude": 78.34892, "confidence": 0.62},
        {"defect_class": "alligator_crack", "latitude": 17.44011, "longitude": 78.34891, "confidence": 0.77},
    ]
    kept, suppressed = deduplicate_survey_defects(items, distance_threshold_m=10.0)
    assert len(kept) == 2
    assert len(suppressed) == 1
    assert suppressed[0]["confidence"] == 0.62


def test_segment_pci_scoring():
    clean = compute_segment_pci([])
    assert clean["pci_score"] == 100.0 and clean["condition_rating"] == "Satisfactory"
    bad = compute_segment_pci(
        [
            {"defect_class": "pothole", "severity_level": "critical", "area_sqm": 2.0},
            {"defect_class": "alligator_crack", "severity_level": "high", "area_sqm": 3.5},
        ]
    )
    assert bad["pci_score"] < 40.0
