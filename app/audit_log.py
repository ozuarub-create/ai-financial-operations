from __future__ import annotations
import json
from dataclasses import asdict
from pathlib import Path


def export_audit(records: dict, path: str | Path):
    payload = []
    for rec in records.values():
        payload.append(asdict(rec))
    Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")
