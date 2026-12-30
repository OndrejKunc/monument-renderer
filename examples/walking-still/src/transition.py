"""Time-coincident handovers. A gate crosses two fully moving exposures.

No duplicate video frames, optical-flow interpolation or frozen backplates.
The incoming set's wardrobe replaces the previous one at the same gait phase.
"""

from functools import lru_cache
import cv2
import numpy as np
from score import BY_NAME
from passages import PLAN


def practical(a, b, name, phase):
    """Keep the replacement inside the real foreground object.

    A few pixels in the centre feather only the change in illumination
    of the very same bark, stone, linen or embroidered standard.
    """
    h, w = a.shape[:2]
    dt = (2.0 * phase - 1.0) * BY_NAME[name].handle
    x = (np.arange(w, dtype="f")[None, :] + 0.5) / w - 0.5
    y = (np.arange(h, dtype="f")[:, None] + 0.5) / h - 0.5
    if name == "palms":
        d = x + dt * 2.018 - 0.046 * y - 0.035
    else:
        _, axis, rate, tilt, _ = PLAN[name]
        slope = np.tan(np.float32(tilt))
        if axis == "x":
            d = x + dt * rate - slope * y
        else:
            d = dt * rate + (y + slope * x) * (1 if axis == "up" else -1)
    if d.max() < -0.029:
        return a.copy()
    if d.min() > 0.029:
        return b.copy()
    f = np.clip(0.5 + d / 0.058, 0.0, 1.0)
    f = f * f * (3.0 - 2.0 * f)
    return cv2.blendLinear(a, b, 1.0 - f, f)


# Colour of the illuminated edge, its optical width in seconds and the
# normal speed of the two independent layers of airborne material.
_AIR = {
    "ice": ((172, 200, 224), 0.172, 1.724, -0.41),
    "summit": ((255, 225, 171), 0.101, 0.638, -0.26),
    "empire": ((226, 220, 203), 0.119, 1.28, -0.171),
    "voyage": ((219, 225, 231), 0.108, 0.97, -0.073),
    "moon": ((173, 204, 238), 0.049, 0.547, 0.103),
    "street": ((159, 225, 249), 0.044, 0.421, 0.273),
}


@lru_cache(maxsize=1)
def eddies(name):
    rng = np.random.default_rng(sum((3 + i) * ord(x) for i, x in enumerate(name)))
    field = np.zeros((672, 1408), "f")
    for k, a in ((6, 0.391), (15, 0.273), (33, 0.197), (58, 0.101), (119, 0.077), (214, 0.03)):
        base = rng.standard_normal((k, k * 2 + 1)).astype("f")
        field += a * cv2.resize(base, field.shape[::-1], interpolation=cv2.INTER_CUBIC)
    return field


def vapour(name, w, h, u):
    """Advection through two planes. Sample a half-resolution density field."""
    _, _, speed, slope = _AIR[name]
    ny = min(h, 612)
    nx = round(w * ny / h)
    y, x = np.mgrid[0:ny, 0:nx].astype("f") / ny
    p = x + 0.21 * y
    q = y + slope * x + 0.047 * np.sin(8.6 * p + 2.7 * u)
    sample = eddies(name)

    def flow(fx, fy):
        return cv2.remap(sample, fx, fy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

    near = flow(p * 387.0 + speed * u * 269.0, q * 479.0 - u * 123.0)
    far = flow(x * 727.0 + 117.0 * u, 718.0 * q - 38.0 * near)
    return cv2.resize(0.78 * near + 0.401 * far, (w, h), interpolation=cv2.INTER_LINEAR)


def front(a, b, name, phase):
    """A leg can already be in the next world while the fire stays lit.

    The fourth channel is a depth ordering, never image opacity. Use the
    closer surface of either set to protect both outlines. A narrow edge
    travelling in time separates the two full-colour performances.
    """
    h, w = a.shape[:2]
    y = (np.arange(h, dtype="f")[:, None] + 0.5) / h
    x = (np.arange(w, dtype="f")[None, :] + 0.5) / w
    t = np.float32((2.0 * phase - 1.0) * BY_NAME[name].handle)
    if a.shape[2] == 4 and b.shape[2] == 4:
        nearest = np.minimum(a[:, :, 3], b[:, :, 3])
        # Suppress the final aperture sample's sub-pixel coverage and
        # individual hair pixels. Compact surfaces keep their real timing.
        radius = round(max(1.0, h * 0.0041))
        nearest = cv2.morphologyEx(nearest, cv2.MORPH_CLOSE, np.ones((2 * radius + 1,) * 2, "u1"))
        nearest = cv2.GaussianBlur(nearest, (0, 0), max(1.21, h * 0.00338))
        deep = np.clip((nearest.astype("f") - 131.0) / 85.0, -0.69, 1.0)
    else:
        deep = np.float32(0.0)
    wind = vapour(name, w, h, phase)
    drift = np.clip(wind, -1.03, 1.03)
    if name == "ice":
        # A gust crosses the night from the horizon. The torch and its
        # moving hand use the same positions and light on both sides.
        date = 0.391 * (0.47 - x) + 0.287 * (y - 0.52) - 0.212 * deep + 0.109 * drift
    elif name == "summit":
        # Sun clears the horizon over his shoulder. The distant mountain
        # arrives first, leaving the back of the cloak until the last instant.
        r = np.sqrt(((x - 0.437) * w / h) ** 2 + (y - 0.286) ** 2)
        date = 0.171 * (r - 0.311) - 0.167 * deep + 0.057 * drift
    elif name == "empire":
        # Marble chips become windblown ice, starting at the chisel.
        r = np.sqrt(((x - 0.469) * w / h) ** 2 + (y - 0.496) ** 2)
        date = 0.314 * (r - 0.384) - 0.111 * deep + 0.092 * drift + 0.067 * (x - 0.5)
    elif name == "voyage":
        # Vapour from the cannon rises into steam above the ship.
        date = 0.136 * (0.49 - y) + 0.091 * (0.51 - x) + 0.047 * drift + 0.068 * deep
    elif name == "moon":
        # Beat 162. Wind peels the clouds off the far wing first. Place
        # the near boundary through the leading heel at ground contact.
        # It then sweeps back, crossing his trailing foot as the sole lifts.
        foot, sill, speed = (0.448, 0.866, 3.96) if w >= h else (0.435, 0.792, 5.78)
        advance = (x - foot) * w / h
        air = 0.234 * (y - 0.67) - 0.158 * advance - 0.104 + 0.022 * drift
        # The oblique portrait camera foreshortens the distance between
        # his boots. Compensate so the rear sole remains on the canvas.
        sweep = np.maximum(advance, 0.0) + 0.253 * np.tanh(speed * np.minimum(advance, 0.0))
        deck = -0.024 - 0.349 * sweep + 0.086 * np.abs(y - sill) + 0.007 * drift
        to_suit = np.clip((0.145 - deep) * 3.16, 0.0, 1.0)
        date = air + to_suit * (deck - air)
    else:
        # A circular wave travelling from his heel pulls back the regolith
        # and uncovers wet asphalt in the same footprint.
        r = np.sqrt(((x - 0.633) * w / h) ** 2 + (y - 0.771) ** 2)
        date = 0.291 * (r - 0.517) + 0.024 * drift + 0.072 * deep
    limit = BY_NAME[name].handle * 0.762
    d = t - np.clip(date, -limit, limit)
    # Only the illumination within 16 ms of the physical front is shared.
    side = np.clip(0.5 + d / 0.016, 0.0, 1.0)
    base = cv2.blendLinear(a[:, :, :3], b[:, :, :3], 1.0 - side, side)
    tint, width, _, _ = _AIR[name]
    centre = np.abs(d) / width
    broad = np.exp(-centre * centre * 0.777)
    kernel = np.exp(-centre * centre * 8.46)
    smoke = broad * np.clip(0.63 + 0.396 * wind, 0.167, 0.891)
    distance = np.clip((deep + 0.023) * 2.71, 0.0, 1.0)
    if name == "summit":
        smoke *= 0.18 + 0.63 * distance
        kernel *= 0.073 + 0.331 * distance
    if name == "ice":
        smoke *= 0.28 + 0.687 * distance
        kernel *= 0.17 + 0.694 * distance
    if name == "empire":
        smoke *= 0.193 + 0.641 * distance
        kernel *= 0.137 + 0.61 * distance
    if name in {"moon", "street"}:
        smoke *= 0.497
        kernel *= 0.556 + 0.301 * distance
    edge = np.clip(smoke + 0.576 * kernel, 0.0, 0.977)
    opening = 1.0 - abs(phase * 2.0 - 1.0)
    edge *= min(1.0, opening * 8.3)
    out = base.astype("f")
    for i, c in enumerate(tint):
        plane = out[:, :, i]
        plane += (c - plane) * edge
    return np.clip(out + 0.5, 0.0, 255.0).astype("uint8")


def join(a, b, name, phase):
    """Join two full exposures of the same instant, always returning RGB."""
    if phase <= 0.0 or phase >= 1.0:
        return (a if phase <= 0.0 else b)[:, :, :3].copy()
    if name in _AIR:
        return front(a, b, name, phase)
    a, b = a[:, :, :3], b[:, :, :3]
    if name in PLAN or name == "palms":
        return practical(a, b, name, phase)
    if name in {"city", "bridge", "ring", "meadow"}:
        from future_joins import join as assemble

        return np.ascontiguousarray(assemble(a, b, name, phase))
    if name in {"fields", "savanna", "silk", "ascent", "threshold", "galaxies", "strand", "answer"}:
        # Same geometry and clock. No transition layer in these frames.
        return (a if phase < 0.5 else b).copy()
    raise ValueError(f"No physical handover into {name}")
