"""Verification primitives used by the local encoders."""

import hashlib, json
from space import CACHE


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def digest(file):
    with file.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def read_report(file, key):
    path = CACHE / (file.stem + "-" + key + ".json")
    ensure(path.stat().st_mtime_ns >= file.stat().st_mtime_ns, f"Stale {key} for {file.name}")
    return json.loads(path.read_text(encoding="utf8"))
