"""Geographic attribution in the existing X end frame, below the die."""

from functools import lru_cache

import cv2
import numpy as np
import subprocess
from PIL import Image, ImageDraw, ImageFont

from coda import START
from words import ASSETS, CUES, bt709, spread

LINES = (
    "Venice map data © OpenStreetMap contributors   •   openstreetmap.org/copyright   •   Free ODbL extract on request",
    "Paris data © IGN France, BD TOPO® (26.12.2026)   •   Terrain from Mapzen, USGS, EU-DEM   •   NASA, GEBCO",
    "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium",
    "Adapted data © Kartverket and © ESA WorldCover   •   CC BY 4.0   •   creativecommons.org/licenses/by/4.0/",
)

WIDTH, TOP, HEIGHT = 1920, 850, 150
ON = START + 0.017
assert CUES[-1].b < START


@lru_cache(maxsize=1)
def masks():
    """Antialias at 4x and retain the moving enamel behind the letters."""
    scale, size = 4, 19
    typeface = ASSETS / "type" / "BarlowCondensed-Bold.ttf"
    font = ImageFont.truetype(str(typeface), scale * size)
    canvas = Image.new("L", (WIDTH * scale, HEIGHT * scale))
    draw = ImageDraw.Draw(canvas)
    for i, line in enumerate(LINES):
        advances = spread(line, font, 0.27 * scale)
        x0 = (WIDTH * scale - advances[-1]) * 0.5
        assert x0 > WIDTH * scale * 0.17
        baseline = (HEIGHT * 0.5 + (i - 1.5) * 22.75 + size * 0.31) * scale
        for offset, char in zip(advances, line):
            draw.text((x0 + offset, baseline), char, fill=255, font=font, anchor="ls")
    ink = np.asarray(canvas.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS), "f") / 255.0
    soft = cv2.GaussianBlur(cv2.dilate(ink, np.ones((3, 3), np.uint8)), (15, 15), 2.67)
    y, x = np.mgrid[:HEIGHT, :WIDTH].astype("f")
    falloff = np.exp(-(((y - HEIGHT * 0.5) / 53.0) ** 6) - ((x - WIDTH * 0.5) / 545.0) ** 6)
    shade = 1.0 - (1.0 - soft * 0.94) * (1.0 - falloff * 0.52)
    return ink[..., None], shade[..., None]


def add(image, t):
    if t < ON:
        return
    assert image.shape == (1080, WIDTH, 3) and image.dtype == np.uint8
    phase = min(1.0, (t - ON) / 0.16)
    alpha = phase * phase * (3.0 - 2.0 * phase)
    ink, shadow = masks()
    band = image[TOP : TOP + HEIGHT]
    base = band * (1.0 - shadow) + bt709((4.0, 9.0, 18.0)) * shadow
    letters = base * (1.0 - ink) + bt709((207.0, 193.0, 164.0)) * ink
    band[:] = ((1.0 - alpha) * band + alpha * letters + 0.5).astype("u1")


def verify(file, frames=90):
    """Check all four lines in the decoded final three seconds of the X print."""
    from render import FF, exe

    cmd = exe(FF) + [
        "-nostdin",
        "-xerror",
        "-threads",
        "3",
        "-sseof",
        "-3",
        "-i",
        str(file),
        "-an",
        "-vf",
        f"crop={WIDTH}:{HEIGHT}:0:{TOP},extractplanes=y",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
    y = np.frombuffer(subprocess.check_output(cmd), np.uint8).reshape((frames, HEIGHT, WIDTH))
    ink, shadow = (a[:, :, 0] for a in masks())
    result = []
    for line in range(4):
        mid = int(round(HEIGHT * 0.5 + (line - 1.5) * 22.75))
        stripe = np.zeros(ink.shape, bool)
        stripe[mid - 10 : mid + 11] = True
        foreground = (ink > 0.92) & stripe
        outline = (ink < 0.03) & (shadow > 0.74) & stripe
        assert foreground.sum() > 1200 and outline.sum() > 1200
        # The first four frames are still fading in.
        light = np.median(y[5:, foreground], axis=1)
        dark = np.median(y[5:, outline], axis=1)
        delta = int((light - dark).min())
        assert delta >= 95, (line, delta)
        result.append(delta)
    return result
