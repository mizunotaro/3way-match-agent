"""Evidence file access helpers.

For the initial PoC we assume an upstream OCR/LLM step can convert PDFs into JSON payloads.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable


class EvidenceRepository:
    def __init__(self, evidence_dir: Path):
        self._evidence_dir = evidence_dir

    def iter_json_payloads(self) -> Iterable[dict]:
        if not self._evidence_dir.exists():
            return []
        return (json.loads(path.read_text(encoding="utf-8")) for path in sorted(self._evidence_dir.glob("*.json")))
