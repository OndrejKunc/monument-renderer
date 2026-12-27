"""Procedural photomask. The four channels are material properties, not colour.
R is fill, G is the local grating axis, B is film thickness and A is etch
height. A single repeated reticle supplies every exposure and the finished die.
"""

from functools import lru_cache
import numpy as np
import cv2

SIZE = 4096
VOID = (9, 127, 33, 12)
SEAL = (123, 114, 49, 81)
EDGE = (224, 129, 111, 237)
GAP = (22, 122, 41, 37)
BUS_X = (171, 23, 82, 179)
BUS_Z = (164, 235, 121, 176)
PAD = (239, 103, 158, 253)


def rect(a, x, y, w, h, tone):
    a[y : y + h, x : x + w] = tone


def border(a, inset, thickness, tone):
    h, w = a.shape[:2]
    p = inset
    q = thickness
    rect(a, p, p, w - 2 * p, q, tone)
    rect(a, p, h - p - q, w - 2 * p, q, tone)
    rect(a, p, p, q, h - 2 * p, tone)
    rect(a, w - p - q, p, q, h - 2 * p, tone)


def array_block(a, rng, axis=0):
    """Repeated memory bitlines with independent local clocks, wordline
    breaks, data buses and perimeter sense amplifiers.
    """
    if axis:
        a = np.swapaxes(a, 0, 1)
    h, w = a.shape[:2]
    d = int(rng.integers(43, 219))
    e = int(rng.integers(41, 143))
    angle = 31 if not axis else 224
    a[:] = (e, angle, d, 57)
    a[:, ::5] = (e + 51, angle, d, 137)
    a[::7, :] = (e + 19, angle, d + 19, 103)
    a[::7, ::5] = (197, 127, d, 151)
    # Differential bit-line bus and a staggered row of sense amps.
    pitch = int(rng.choice([59, 71, 79]))
    row = int(rng.choice([87, 97, 103]))
    for x in range(0, w, pitch):
        rect(a, x, 0, 8, h, GAP)
        rect(a, x + 1, 0, 2, h, BUS_Z if not axis else BUS_X)
        rect(a, x + 5, 0, 1, h, EDGE)
    for y in range(0, h, row):
        rect(a, 0, y, w, 12, VOID)
        a[y + 2 : y + 9, ::3] = (143, 255 - angle, 67, 179)
        a[y + 1 : y + 5, ::6] = (71, angle, 81, 137)
        rect(a, 0, y + 10, w, 2, BUS_X if not axis else BUS_Z)
    border(a, 0, 3, GAP)
    border(a, 3, 1, EDGE)


def standard_cells(a, rng, direction):
    """Short metal runs and contacts grouped along standard cell rows."""
    if direction:
        a = np.swapaxes(a, 0, 1)
    h, w = a.shape[:2]
    angle = 206 if direction else 46
    film = int(rng.integers(75, 197))
    base = int(rng.integers(33, 123))
    a[:] = (base, angle, film, 62)
    for y in range(0, h, 12):
        rect(a, 0, y, w, 1, (170, angle, film, 177))
        rect(a, 0, y + 6, w, 2, (base // 2, angle, film, 36))
        x = int(rng.integers(0, 8))
        while x < w:
            width = int(rng.integers(4, 21))
            trace = int(rng.integers(93, 201))
            rect(a, x, y + 2, width, 2, (trace, angle, film, 139))
            rect(a, x, y + 9, width + 1, 1, (trace, angle, film, 123))
            rect(a, x + 1, y + 1, 2, 7, (base + 9, 255 - angle, film - 18, 109))
            rect(a, x + 2, y + 2, 2, 2, PAD)
            x += width + int(rng.integers(2, 7))
    for k in range(11, w, 39):
        rect(a, k, 0, 1, h, EDGE)
        rect(a, k + 2, 0, 2, h, (91, 255 - angle, film + 16, 164))
    border(a, 0, 3, GAP)
    border(a, 3, 1, BUS_Z if not direction else BUS_X)


def tile(a, rng, code):
    h, w = a.shape[:2]
    a[:] = GAP
    border(a, 3, 4, SEAL)
    border(a, 8, 2, EDGE)
    area = a[13:-13, 13:-13]
    v, u = area.shape[:2]
    split = int(0.583 * u)
    wall = v // 3
    # Compute lane and two cache bays. Variants remain aligned to a common
    # floorplan so the scribe lanes survive even at a 40-pixel footprint.
    if code % 3 == 0:
        area = area[:, ::-1]
    if code % 2 == 0:
        area = area[::-1]
    if code % 4:
        array_block(area[:wall, :split], rng, code % 2)
        array_block(area[wall + 7 : 2 * wall, :split], rng, code % 2)
        standard_cells(area[2 * wall + 7 :, :split], rng, 1)
    else:
        standard_cells(area[: 2 * wall, :split], rng, 0)
        array_block(area[2 * wall + 7 :, :split], rng, 1)
    standard_cells(area[:wall, split + 11 :], rng, 0)
    array_block(area[wall + 7 :, split + 11 :], rng, (code + 1) % 2)
    rect(area, split + 2, 0, 3, v, BUS_Z)
    rect(area, split + 7, 0, 1, v, EDGE)
    rect(area, 0, wall + 2, u, 2, BUS_X)
    for y in range(17, v - 7, 37):
        rect(area, split + 1, y, 8, 7, PAD)


def half_bank(a, rng):
    # Dense repeated banks flank a wider crossbar. Four not-quite-identical
    # quadrants intentionally share a foundry grid and block size.
    a[:] = GAP
    h, w = a.shape[:2]
    side = 231
    for i in range(4):
        for j in range(3):
            y = (h - 119) * i // 4
            y1 = (h - 119) * (i + 1) // 4
            x = side + (w - side) * j // 3
            x1 = side + (w - side) * (j + 1) // 3
            tile(a[y + 11 : y1 - 9, x + 9 : x1 - 10], rng, i + 4 * j)
            rect(a, x, y1 - 6, x1 - x, 3, BUS_X)
            rect(a, x, y1 - 1, x1 - x, 1, EDGE)
            rect(a, x, y1 + 4, x1 - x, 2, BUS_X)
            rect(a, x + 3, y, 2, y1 - y, BUS_Z)
            rect(a, x - 6, y, 3, y1 - y, BUS_Z)
    for j in range(13):
        y = j * h // 13
        y1 = (j + 1) * h // 13
        array_block(a[y + 7 : y1 - 7, 4 : side - 14], rng, j % 2)
        rect(a, 4, y, side - 11, 4, SEAL)
    for j in range(25):
        x = side + (w - side) * j // 25
        x1 = side + (w - side) * (j + 1) // 25
        rect(a, x, h - 103, x1 - x - 4, 89, SEAL)
        rect(a, x + 5, h - 97, x1 - x - 14, 77, VOID)
        for k in range(4):
            rect(a, x + 8, h - 91 + 17 * k, x1 - x - 21, 8, BUS_X)
            rect(a, x + 8, h - 91 + 17 * k, 5, 5, PAD)
    for x in range(side - 9, side + 9, 4):
        rect(a, x, 0, 2, h, BUS_Z)


def street(a):
    # The seal ring, rows of probe pads and reticle alignment targets.
    n = SIZE
    for inset, t, tone in [
        (26, 46, GAP),
        (31, 3, SEAL),
        (40, 2, EDGE),
        (51, 3, BUS_Z),
        (63, 2, SEAL),
        (68, 101, GAP),
        (155, 6, EDGE),
        (163, 9, SEAL),
    ]:
        border(a, inset, t, tone)
    for j in range(4):
        e = np.rot90(a, j)
        for x in range(93, n - 125, 38):
            rect(e, x, 74, 32, 63, SEAL)
            rect(e, x + 3, 78, 26, 54, VOID)
            rect(e, x + 5, 81, 22, 47, PAD)
            rect(e, x + 7, 89, 18, 31, EDGE)
            rect(e, x + 11, 138, 10, 14, BUS_Z)
        for x in (194, 1024, 2021, 3013, 3864):
            rect(e, x - 41, 9, 83, 56, GAP)
            rect(e, x - 4, 12, 8, 51, EDGE)
            rect(e, x - 37, 33, 74, 7, EDGE)
            for k in range(5):
                rect(e, x + 12 + 6 * k, 12, 3, 17, BUS_Z)


def crossbar(a):
    n = SIZE // 2
    for j in range(4):
        e = np.rot90(a, j)
        for i in range(-9, 10):
            x = n + 7 * i
            rect(e, x, 178, 4, n - 334, BUS_Z if j % 2 == 0 else BUS_X)
            for y in range(211 + 13 * (i % 3), n - 361, 173):
                rect(e, x - 1, y, 6, 13, EDGE)
        for y in range(317, n - 182, 211):
            rect(e, n - 70, y, 141, 37, GAP)
            for i in range(-6, 7):
                rect(e, n + i * 11 - 3, y + 3, 6, 32, SEAL)
                rect(e, n + i * 11 - 2, y + 7, 4, 12, PAD)
                rect(e, n + i * 11 - 2, y + 23, 4, 6, EDGE)
    centre = a[n - 149 : n + 149, n - 149 : n + 149]
    centre[:] = VOID
    for j in range(12):
        border(centre, 3 + 6 * j, 3, SEAL if j % 3 else EDGE)
    border(centre, 79, 12, BUS_Z)
    border(centre, 91, 16, GAP)
    border(centre, 109, 4, EDGE)


@lru_cache(1)
def mask():
    """No image file is loaded. Layout is generated once per process."""
    a = np.empty((SIZE, SIZE, 4), "u1")
    a[:] = VOID
    rng = np.random.default_rng(34919)
    for i in range(4):
        half_bank(np.rot90(a, i)[176:1969, 176:1969], rng)
    street(a)
    crossbar(a)
    return a
