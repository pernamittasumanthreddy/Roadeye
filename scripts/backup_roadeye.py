"""Create a timestamped RoadEye backup archive (SQLite DB snapshot + SHA-256 manifest)."""

from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def create_backup(repo_root: Path, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    zip_path = out_dir / f"roadeye_backup_{ts}.zip"
    candidates = [
        repo_root / "backend" / "db.sqlite3",
        repo_root / "ai_engine" / "model_registry" / "baseline_evaluation.json",
    ]
    manifest: dict[str, str] = {}
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in candidates:
            if f.exists():
                rel = f.relative_to(repo_root).as_posix()
                zf.write(f, arcname=rel)
                manifest[rel] = sha256_file(f)
        zf.writestr("manifest.json", json.dumps({"created_utc": ts, "files": manifest}, indent=2))
    return zip_path


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    archive = create_backup(root, root / "backups")
    print(f"Created backup archive: {archive}")
