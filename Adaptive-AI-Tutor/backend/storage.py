from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


class LocalJSONStore:
    def __init__(self, base_dir: Path | None = None):
        self.base_dir = base_dir or DATA_DIR
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, name: str) -> Path:
        return self.base_dir / name

    def load(self, name: str, default: Any):
        path = self._path(name)
        if not path.exists():
            return default
        with path.open("r", encoding="utf-8") as handle:
            try:
                return json.load(handle)
            except json.JSONDecodeError:
                return default

    def save(self, name: str, payload: Any) -> None:
        path = self._path(name)
        with path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    def append(self, name: str, item: Any, default: Any | None = None):
        payload = self.load(name, default if default is not None else [])
        if not isinstance(payload, list):
            payload = []
        payload.append(item)
        self.save(name, payload)
        return payload
