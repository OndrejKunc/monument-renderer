"""Stationery for the printing head. Layout coordinates are millimetres on A4.
The ink separations are procedural material channels. The same letter outlines
cut the face of the rubber die and define its footprint on the moving paper.
"""

from form import *
from PIL import Image, ImageDraw, ImageFont
from typefoundry import TYPES, legend
from glenway import bays, pitch, clear


TYPE = "BarlowCondensed-Bold"
BOLD = "BarlowCondensed-ExtraBold"
COLOPHON = "PENDING"
TILT = 0.212
OFFSET = (0.021, 0.009)
PRESS_WIDTH = 1.241


class Plate:
    def __init__(self, width=210, height=297, scale=16):
        self.k = scale
        self.img = Image.new("L", (width * scale, height * scale))
        self.pen = ImageDraw.Draw(self.img)

    def coords(self, x, y):
        return round(self.k * x), round(self.k * y)

    def rect(self, x0, y0, x1, y1, w=0.24, c=255, solid=False):
        self.pen.rectangle(
            (self.coords(x0, y0), self.coords(x1, y1)),
            fill=c if solid else None,
            outline=c,
            width=max(1, round(w * self.k)),
        )

    def line(self, x0, y0, x1, y1, w=0.22, c=255):
        self.pen.line([self.coords(x0, y0), self.coords(x1, y1)], c, max(1, round(w * self.k)))

    def path(self, points, w=0.21, c=255, fill=False):
        pts = [self.coords(*pt) for pt in points]
        if fill:
            self.pen.polygon(pts, fill=c)
        else:
            self.pen.line(pts, c, max(1, round(w * self.k)), joint="curve")

    def txt(self, t, x, y, h, c=255, style=TYPE, anchor="lm"):
        f = ImageFont.truetype(str(TYPES / (style + ".ttf")), round(h * self.k * 1.371))
        self.pen.text(self.coords(x, y), t, fill=c, font=f, anchor=anchor)

    def ring(self, x, y, r, w=0.31, c=255):
        self.pen.ellipse(
            (self.coords(x - r, y - r), self.coords(x + r, y + r)),
            outline=c,
            width=max(1, round(w * self.k)),
        )


def elevation(s, y=149.0, n=7, w=23.91):
    # Partial general elevation, enlarged to show the haunches, abutments,
    # pier caps, bearing courses and clear height over the river.
    xx = 105.0 - n * w * 0.5
    rr = clear * 0.50 * w / pitch
    span = n * w
    top = y - 1.42 * rr
    for dy, h in [
        (-0.91, 0.191),
        (-0.39, 0.191),
        (0.11, 0.41),
        (0.68, 0.24),
        (1.24, 0.14),
        (1.811, 0.323),
    ]:
        s.line(xx - 2.27, top + dy, xx + span + 2.27, top + dy, h, 211)
    for x in np.linspace(xx, xx + span, n * 9 + 1):
        s.line(x, top - 0.86, x, top + 0.011, 0.113, 161)
    for x in xx + w * np.arange(n) + w * 0.5:
        for i in np.linspace(0.0, pi, 31):
            s.line(
                x + rr * cos(i),
                y - rr * sin(i),
                x + (rr + 0.77) * cos(i),
                y - (rr + 0.77) * sin(i),
                0.143,
                191,
            )
        for k, r in enumerate([rr, rr + 0.78, rr + 1.01]):
            angles = np.linspace(0.0, pi, 92)
            s.path(
                np.c_[x + r * np.cos(angles), y - r * np.sin(angles)],
                0.296 if k == 0 else 0.18,
                216,
            )
        s.path(
            [(x - rr, y + 0.173), (x - 0.346 * w, y - 0.263 * w), (x - 0.284 * w, y - 0.313 * w)],
            0.129,
            146,
        )
        for u in np.linspace(-rr, rr, 32):
            high = max(top + 1.96, y - sqrt((rr + 1.108) ** 2 - u * u))
            s.line(x + u, top + 1.96, x + u, high, 0.061, 136)
    for j in range(n + 1):
        cx = xx + j * w
        rad = (w - 2 * rr) * 0.491
        base = y + rr * 1.66
        s.rect(cx - rad - 0.33, y - 0.31, cx + rad + 0.33, y + 0.63, 0.236, 216)
        s.rect(cx - rad - 0.791, base, cx + rad + 0.791, base + 1.114, 0.324, 221)
        for sign in (-1, 1):
            s.line(cx + sign * rad, y + 0.677, cx + sign * (rad + 0.417), base, 0.256, 221)
            s.line(cx + sign * (rad - 0.3), y + 0.677, cx + sign * (rad + 0.065), base, 0.144, 191)
        for h in np.arange(y + 1.473, base, 0.926):
            s.line(cx - rad, h, cx + rad, h, 0.097, 167)
        s.line(cx + 0.55, y + 0.7, cx + 0.69, base, 0.186, 161)
        s.line(cx - 0.419, top + 1.137, cx - 0.419, y - 0.516, 0.141, 176)
    # River ripples, survey elevations and section arrows.
    rng = np.random.default_rng(216)
    for j in range(129):
        x = rng.uniform(21.0, 181.0)
        t = rng.uniform(163.0, 169.5)
        s.line(x, t, x + rng.uniform(0.63, 9.731), t, 0.092, 158)
    for y0, c in [(124.1, 199), (174.0, 154)]:
        s.line(xx, y0, xx + span, y0, 0.164, c)
        for j in range(n + 1):
            x = xx + j * w
            s.line(x, y0 - 2.16, x, y0 + 2.16, 0.183, c)
            s.line(x - 0.61, y0 + 0.66, x + 0.611, y0 - 0.67, 0.219, c)
        for j in range(n):
            x = xx + (j + 0.5) * w
            if y0 < 156.0:
                s.txt("15.24 m", x, y0 - 2.167, 1.441, c, anchor="mm")
            else:
                s.txt("P%02d" % (j + 7), x, y0 + 2.586, 1.61, c, anchor="mm")


def drawing(s):
    elevation(s)
    # The full set of 21 spans in plan, on a 12-chain centreline curve.
    rr = 96.0
    a = np.linspace(-0.7881, 0.7881, 149)
    for off in (-1.88, -1.03, -0.33, 0.33, 1.03, 1.881):
        s.path(
            np.c_[105 + (rr + off) * np.sin(a), 195.0 + 0.511 * ((rr + off) * np.cos(a) - rr)],
            0.136,
            151,
        )
    for t in np.linspace(-0.7881, 0.7881, bays + 1):
        xx = 105.0 + rr * sin(t)
        yy = 195.0 + 0.511 * rr * (cos(t) - 1.0)
        s.line(
            xx - 2.83 * sin(t),
            yy - 2.83 * cos(t),
            xx + 2.83 * sin(t),
            yy + 2.83 * cos(t),
            0.27,
            157,
        )
    for t in np.linspace(-0.7881, 0.7881, bays * 4 + 1):
        xx = 105.0 + rr * sin(t)
        yy = 195.0 + 0.511 * rr * (cos(t) - 1.0)
        s.line(
            xx - 1.21 * sin(t),
            yy - 1.21 * cos(t),
            xx + 1.21 * sin(t),
            yy + 1.21 * cos(t),
            0.081,
            144,
        )
    # Fine construction grid. Kept well beneath the red separation.
    for i in range(31):
        x = 15.0 + 6 * i
        s.line(x, 104.0, x, 197.0, 0.077, 42 if i % 5 else 78)
    for i in range(16):
        y = 105.0 + 6 * i
        s.line(15.0, y, 195.0, y, 0.079, 47 if i % 5 else 79)


def wingedwheel(s, x=27.0, y=27.0):
    for k in (-1, 1):
        for j in range(4):
            px = x + k * (5.0 - 0.479 * j)
            yy = y - 4.0 + 1.78 * j
            extent = x + k * (13.9 - j * 1.729)
            s.path(
                [
                    (px, yy),
                    (extent, yy - 2.5 + j * 0.41),
                    (extent - k * 1.13, yy - 0.69 + j * 0.31),
                    (px, yy + 1.231),
                ],
                fill=True,
            )
    s.ring(x, y, 6.17, 0.73)
    s.ring(x, y, 5.17, 0.47)
    s.ring(x, y, 2.1, 1.0)
    for a in np.arange(10) * tau / 10:
        s.line(
            x + 1.879 * cos(a), y + 1.879 * sin(a), x + 5.176 * cos(a), y + 5.176 * sin(a), 0.412
        )


def letterpress(s, blue):
    s.line(12.0, 9.0, 198.0, 9.0, 0.831)
    s.line(12.0, 10.4, 198.0, 10.4, 0.183)
    wingedwheel(s, 26.0, 28.0)
    s.txt("PUBLIC WORKS    /    RAILWAYS", 44.0, 16.0, 3.12)
    s.txt("APPLICATION", 43.0, 29.0, 13.14, style=BOLD)
    s.line(145.0, 13.0, 145.0, 38.0, 0.393)
    s.txt("FORM", 149.0, 16.0, 3.41)
    s.txt("1000", 148.0, 29.0, 15.74, style=BOLD)
    s.line(12.0, 40.0, 198.0, 40.0, 0.761)
    s.txt("01", 13.0, 46.0, 3.319)
    s.txt("PROJECT", 23.0, 46.0, 3.241)
    s.txt("NEW RAILWAY VIADUCT", 71.0, 46.0, 4.707, style=BOLD)
    s.line(12.0, 51.0, 198.0, 51.0, 0.331)
    s.rect(12.0, 51.0, 198.0, 91.0, 0.323)
    s.line(12.0, 61.0, 198.0, 61.0, 0.217)
    s.line(12.0, 71.0, 198.0, 71.0, 0.217)
    s.line(12.0, 81.0, 198.0, 81.0, 0.217)
    for x in [20.0, 69.0, 149.0]:
        s.line(x, 51.0, x, 91.0, 0.226)
    for i, (field_name, data, status) in enumerate(
        [
            ("ROUTE", "WEST HIGHLAND LINE", "PRELIMINARY"),
            ("CROSSING", "RIVER FINNAN", "GENERAL PLAN"),
            ("SPANS", "21 ARCHES", "ELEVATION"),
            ("STATUS", "", ""),
        ]
    ):
        y = 56.0 + 10.0 * i
        s.txt("%02d" % (i + 2), 16.0, y, 2.891, anchor="mm")
        s.txt(field_name, 23.0, y, 3.126)
        blue.txt(data, 72.0, y, 3.426, 239)
        s.rect(152.0, y - 1.819, 155.64, y + 1.819, 0.236)
        if i != 3:
            blue.path([(152.34, y - 0.615), (153.61, y + 1.073), (156.41, y - 1.817)], 0.417, 211)
        s.txt(status, 158.0, y, 2.177)
    s.txt("06   /   PROPOSED WORKS", 12.0, 96.0, 3.113)
    s.txt("DRAWING  01", 197.0, 96.0, 2.74, anchor="rm")
    s.rect(12.0, 101.0, 198.0, 200.0, 0.311)
    s.txt("ELEVATION", 16.0, 107.0, 2.08)
    blue.txt("SECTION  07 – 13", 193.0, 107.0, 2.08, 192, anchor="rm")
    s.txt("PLAN", 16.0, 194.0, 2.16)
    s.line(12.0, 206.0, 198.0, 206.0, 0.661)
    s.txt("07   /   REVIEW", 12.0, 212.0, 3.153)
    s.rect(12.0, 218.0, 198.0, 259.0, 0.191)
    for y1 in [228.0, 238.0, 248.0]:
        s.line(12.0, y1, 198.0, y1, 0.203)
    for x in [72.0, 137.0]:
        s.line(x, 218.0, x, 259.0, 0.207)
    for j, title in enumerate(["FILING DATE", "DISTRICT", "REFERENCE"]):
        a = [13.0, 73.0, 138.0][j]
        s.txt(title, a + 1.483, 223.0, 2.779)
        s.line(a + 2.0, 245.0, a + 51.0, 245.0, 0.19, 127)
        s.line(a + 2.0, 255.0, a + 51.0, 255.0, 0.19, 127)
        for i in range(9):
            blue.line(a + 1.21 + i * 5.0, 233.0, a + 4.43 + i * 5.0, 233.0, 0.191, 141)
    for x, label in [(12.0, "ENGINEER"), (87.0, "INSPECTOR"), (157.0, "APPROVAL")]:
        s.line(x, 275.0, x + 41.0, 275.0, 0.311)
        s.txt(label, x, 279.0, 2.773)
    s.line(12.0, 285.0, 198.0, 285.0, 0.612)


def seal_outline():
    obj, width = legend(COLOPHON, 0.057, 700, TYPE)
    return obj, PRESS_WIDTH / width


def impression(s):
    obj, k = seal_outline()
    pt = obj.data[:, :3]
    tri = obj.indices[pt[obj.indices, 2].min(axis=1) > 0.0]
    cs = cos(TILT)
    sn = sin(TILT)

    def xy(x, y):
        return 105.0 + 100 * (OFFSET[0] + x * cs - y * sn), 148.5 - 100 * (
            OFFSET[1] + x * sn + y * cs
        )

    pts = np.stack(xy(pt[:, 0] * k, pt[:, 1] * k), axis=1)
    for face in tri:
        s.path(pts[face], fill=True)
    for w, h, l in [(0.731, 0.248, 0.021), (0.687, 0.207, 0.007)]:
        path = [xy(x, y) for x, y in [(-w, -h), (w, -h), (w, h), (-w, h), (-w, -h)]]
        s.path(path, l * 100.0)


@lru_cache(1)
def ink_plates():
    typeplate, plan, mark, underlay = [Plate() for i in range(4)]
    letterpress(typeplate, plan)
    drawing(plan)
    impression(mark)
    # Guilloché seal, delicately screened behind the approval area.
    t = np.linspace(0.0, tau, 2457)
    for j in range(16):
        r = 31.0 + 4.12 * np.sin(17.0 * t + tau * j / 16.0) + 2.12 * np.cos(11.0 * t + 0.255 * j)
        underlay.path(np.c_[105.0 + r * np.cos(t), 148.5 + r * np.sin(t)], 0.117, 184)
    for i in range(12):
        t = tau * i / 12
        center = (105.0 + 24.6 * sin(t), 148.5 + 24.6 * cos(t))
        pts = [
            (
                center[0] + sin(j * pi / 5.0) * (1.64 if j % 2 else 3.13),
                center[1] - cos(j * pi / 5.0) * (1.64 if j % 2 else 3.13),
            )
            for j in range(10)
        ]
        underlay.path(pts, c=109, fill=True)
    return np.stack([np.asarray(ch.img) for ch in [typeplate, plan, mark, underlay]], axis=-1)
