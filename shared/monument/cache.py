"""Small immutable texture caches shared by independent render processes."""

from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np


def texture(path: Path, shape: tuple[int, ...], build) -> np.ndarray:
    """Load a checked array or publish it atomically, on the same filesystem."""
    path = Path(path)
    try:
        pixels = np.load(path, allow_pickle=False)
    except FileNotFoundError:
        pixels = None
    if pixels is not None:
        if pixels.dtype != np.uint8 or pixels.shape != shape:
            raise ValueError(f"Unexpected texture in {path}, expected uint8 {shape}")
        return pixels

    path.parent.mkdir(parents=True, exist_ok=True)
    pixels = build()
    if pixels.shape != shape or pixels.dtype != np.uint8:
        raise ValueError(f"Texture builder must return uint8 {shape}")
    with NamedTemporaryFile(dir=path.parent, suffix=".npy", delete=False) as handle:
        scratch = Path(handle.name)
        try:
            np.save(handle, pixels, allow_pickle=False)
        except BaseException:
            handle.close()
            scratch.unlink(missing_ok=True)
            raise
    try:
        if not path.exists():
            scratch.replace(path)
    finally:
        scratch.unlink(missing_ok=True)
    return pixels


def _sha(path):
    from hashlib import file_digest

    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def fingerprint(files):
    """Stable digest of a mapping of logical names to local source files.

    Keep absolute paths and modification times out of the result. Call once
    per render run. Only explicit inputs belong here, never a cache directory.
    """
    from hashlib import sha256

    result = sha256()
    for name in sorted(files):
        result.update(name.encode("utf-8") + b"\0")
        result.update(bytes.fromhex(_sha(Path(files[name]))))
    return result.hexdigest()


def _receipt(path, settings):
    import json

    details = {
        "version": 1,
        "settings": settings,
        "size": path.stat().st_size,
        "sha256": _sha(path),
    }
    return json.dumps(details, allow_nan=False, sort_keys=True, indent=2) + "\n"


def record(path, settings):
    """Seal a completed output. A torn publication cannot pass matches()."""
    path = Path(path)
    text = _receipt(path, settings)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        scratch = Path(handle.name)
        try:
            handle.write(text.encode("utf-8"))
        except BaseException:
            handle.close()
            scratch.unlink(missing_ok=True)
            raise
    try:
        scratch.replace(path.with_name(path.name + ".json"))
    finally:
        scratch.unlink(missing_ok=True)


def matches(path, settings):
    """Both the recipe and the exact encoded payload must agree with the receipt."""
    path = Path(path)
    try:
        saved = path.with_name(path.name + ".json").read_bytes()
        return saved == _receipt(path, settings).encode("utf-8")
    except FileNotFoundError:
        return False
