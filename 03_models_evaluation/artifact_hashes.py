"""Portable fingerprints for Git text artifacts (Windows CRLF / Unix LF)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def canonical_text_sha256(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def text_sha256(path) -> str:
    return canonical_text_sha256(Path(path).read_bytes())


def frame_sha256(frame) -> str:
    return canonical_text_sha256(frame.to_csv(index=False, float_format="%.5f", lineterminator="\n").encode())


def selected_parameters_sha256(config: dict) -> str:
    """Separate actual model decisions from cache/serialization metadata."""
    fields = {key:config[key] for key in ("selected", "candidates", "max_epochs", "threshold_objective")}
    return hashlib.sha256(json.dumps(fields, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
