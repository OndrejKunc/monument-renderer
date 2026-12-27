"""Print the author's signature with the existing die strike, once per release."""

from functools import lru_cache
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from coda import BEAT
from words import ASSETS, Lettering, bt709, spread

import os

CREDIT = os.environ.get("MONUMENT_BYLINE", "Made with Monument")
ON = BEAT + 0.08
FADE = 0.21


@lru_cache(maxsize=3)
def plate(w, h):
    # Identical type and colour on all three platforms. The X baseline
    # sits below the source notes. The mobile cut stays inside the medal
    # and away from the right controls and bottom title of the player.
    top, size, scale = {
        (1920, 1080): (955, 22, 1),
        (3840, 2160): (1652, 25, 2),
        (1080, 1920): (1176, 24, 1),
    }[w, h]
    ww, hh = 620 * scale, 78 * scale
    left = (w - ww) // 2
    s = 4
    font = ImageFont.truetype(str(ASSETS / "type" / "Cinzel.ttf"), s * size * scale)
    font.set_variation_by_axes([680])
    pos = spread(CREDIT, font, 0.69 * s * scale)
    canvas = Image.new("L", (s * ww, s * hh))
    drawer = ImageDraw.Draw(canvas)
    dx = (ww * s - pos[-1]) * 0.5
    for i, char in enumerate(CREDIT):
        drawer.text((dx + pos[i], s * 49 * scale), char, font=font, anchor="ls", fill=255)
    ink = np.asarray(canvas.resize((ww, hh), Image.Resampling.LANCZOS), "f") / 255.0
    soft = cv2.GaussianBlur(
        cv2.dilate(ink, np.ones((scale * 2 + 1,) * 2, np.uint8)),
        (scale * 14 + 1,) * 2,
        scale * 2.65,
    )
    y, x = np.mgrid[:hh, :ww].astype("f")
    cover = np.exp(
        -(((y - 39 * scale) / (22.0 * scale)) ** 4)
        - ((x - ww * 0.5) / (pos[-1] * 0.5 / s + 12.0 * scale)) ** 6
    )
    shade = 1.0 - (1.0 - soft * 0.94) * (1.0 - cover * 0.38)
    return left, top, ink[..., None], shade[..., None]


def add(image, song_time):
    if song_time < ON:
        return
    h, w, channels = image.shape
    assert channels == 3 and image.dtype == np.uint8
    alpha = min(1.0, (song_time - ON) / FADE)
    alpha = alpha * alpha * (3.0 - 2.0 * alpha)
    x, y, ink, shade = plate(w, h)
    part = image[y : y + ink.shape[0], x : x + ink.shape[1]]
    base = part * (1.0 - shade) + bt709((4.0, 9.0, 18.0)) * shade
    letters = base * (1.0 - ink) + bt709((243.0, 211.0, 151.0)) * ink
    part[:] = (part * (1.0 - alpha) + alpha * letters + 0.5).astype("u1")


class UploadLettering(Lettering):
    """Use the last two seconds of the original song in both edits."""

    def add(self, image, t, yuv=False):
        assert yuv
        super().add(image, t, yuv=yuv)
        if self.shorts:
            from single import START, FRAMES
            from render import FPS, N

            # The excerpt's last shots return to the original closing beat.
            t += (N - START - FRAMES) / FPS
        add(image, t)


def verify(file, gate, rate):
    """Check all fully visible letter strokes against the printed outline."""
    from render import FF, exe

    x, y, ink, shade = plate(*gate)
    foreground = ink[..., 0] > 0.91
    outline = (ink[..., 0] < 0.04) & (shade[..., 0] > 0.55)
    assert min(foreground.sum(), outline.sum()) > 180
    h, w = foreground.shape
    cmd = exe(FF) + [
        "-nostdin",
        "-xerror",
        "-threads",
        "4",
        "-sseof",
        "-2",
        "-i",
        str(file),
        "-an",
        "-vf",
        f"extractplanes=y,crop={w}:{h}:{x}:{y}:exact=1",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
    band = np.frombuffer(subprocess.check_output(cmd), np.uint8).reshape((rate * 2, h, w))
    light = np.median(band[:, foreground], axis=1)
    dark = np.median(band[:, outline], axis=1)
    contrast = int((light - dark).min())
    assert contrast > 100, (file, contrast)
    return dict(text=CREDIT, contrast=contrast, checked_frames=rate * 2)
