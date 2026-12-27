"""Atomic RGBA output for timelines and custom frame producers."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np


def encoder_path():
    value = os.getenv("MONUMENT_FFMPEG") or "ffmpeg"
    found = shutil.which(value)
    if not found:
        raise FileNotFoundError("Install FFmpeg with libx264 or set MONUMENT_FFMPEG")
    return found


def _encode(out, frames, width, height, fps):
    command = [
        encoder_path(),
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-video_size",
        f"{width}x{height}",
        "-framerate",
        str(fps),
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-movflags",
        "+faststart",
        str(out),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        try:
            with encoder.stdin as stream:
                for frame in frames:
                    stream.write(memoryview(frame))
        except BrokenPipeError as cause:
            raise subprocess.CalledProcessError(encoder.wait(), command) from cause
        if encoder.wait():
            raise subprocess.CalledProcessError(encoder.returncode, command)


def write(destination, frames, *, size, fps, count):
    """Publish a complete file or leave the previous version untouched."""
    path = Path(destination)
    ext = path.suffix.lower()
    w, h = size
    if not all(type(n) is int and n > 0 for n in (w, h, fps, count)):
        raise ValueError("Expected positive integer dimensions, frame rate and frame count")
    if ext not in (".mp4", ".png"):
        raise ValueError("Choose .mp4 for a movie or .png for a still")
    if ext == ".mp4" and (w % 2 or h % 2):
        raise ValueError("H.264 4:2:0 encoding requires even sizes")
    if ext == ".png" and count != 1:
        raise ValueError("A PNG needs exactly one frame")

    def checked():
        seen = 0
        for seen, frame in enumerate(frames, 1):
            if seen > count:
                raise ValueError(f"More than {count} frames supplied")
            if frame.dtype != np.uint8 or frame.shape != (h, w, 4):
                raise ValueError(f"Frame {seen - 1} must be RGBA8 with shape {(h, w, 4)}")
            yield np.ascontiguousarray(frame)
        if seen != count:
            raise ValueError(f"Received {seen} of {count} frames")

    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        out = Path(tmp) / path.name
        if ext == ".png":
            from PIL import Image

            (image,) = checked()
            Image.fromarray(image[:, :, :3]).save(out)
        else:
            _encode(out, checked(), w, h, fps)
        out.replace(path)
    return path
