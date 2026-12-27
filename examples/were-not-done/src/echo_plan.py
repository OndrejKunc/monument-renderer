"""Clip two public domain Natural Earth shorelines to a local 12 nautical mile plan."""

from space import *
from shapely.geometry import shape
from shapely import clip_by_rect
import shapefile, json
import cv2
from PIL import Image, ImageDraw, ImageFont
from typefoundry import TYPES

LAND = ASSETS / "strait.json"
RANGE = 12.0
BREADTH = RANGE * 1.852
CENTER = (1.518, 51.016)
KM = (111.32 * cos(rad * CENTER[1]), 110.948)


def generate():
    data = []
    with shapefile.Reader(str(CACHE / "ne_10m_land.zip")) as file:
        for record in file.iterShapes(bbox=[0.5, 50.0, 2.8, 51.8]):
            footprint = clip_by_rect(shape(record.__geo_interface__), 1.0, 50.68, 2.1, 51.501)
            for poly in getattr(footprint, "geoms", [footprint]):
                if poly.geom_type != "Polygon" or poly.is_empty:
                    continue
                q = (np.asarray(poly.exterior.coords)[:, :2] - CENTER) * KM / BREADTH
                data.append(np.round(q, 7).tolist())
    LAND.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8")
    print("English Channel", len(data), "rings", sum(map(len, data)), "points")


def overlay(n=2304):
    # The glass faceplate and these separations use the radius as one unit.
    def xy(x, y):
        return round((0.5 + 0.461 * x) * n), round((0.5 - 0.461 * y) * n)

    land = np.zeros((n, n), "u1")
    for loop in json.loads(LAND.read_text(encoding="utf8")):
        cv2.fillPoly(land, [np.array([xy(x, y) for x, y in loop], np.int32)], 255)
    shore = cv2.distanceTransform(land, cv2.DIST_L2, 5) - cv2.distanceTransform(
        255 - land, cv2.DIST_L2, 5
    )
    vec = np.zeros((n, n, 4), "u1")
    vec[..., 0] = np.clip(128.0 + shore * 1.224, 0, 255)
    # Alpha separation is the acquired-track lettering.
    for layer in (1, 2, 3):
        img = Image.new("L", (n, n), 0)
        dr = ImageDraw.Draw(img)

        def txt(x, y, name, h, w=211):
            face = ImageFont.truetype(str(TYPES / "BarlowCondensed-Bold.ttf"), round(h * n * 0.644))
            dr.text(xy(x, y), name, font=face, anchor="mm", fill=w)

        def polar(a, r):
            return xy(sin(rad * a) * r, cos(rad * a) * r)

        def line(a, b, f, t, w=2, c=255):
            dr.line((polar(a, f), polar(b, t)), width=w, fill=c)

        def circle(r, v, w=2):
            dr.ellipse((xy(-r, r), xy(r, -r)), outline=v, width=w)

        if layer == 1:
            for j in range(360):
                big = j % 10 == 0
                mid = j % 5 == 0
                line(
                    j,
                    j,
                    0.981 if big else 1.005 if mid else 1.019,
                    1.038,
                    3 if big else 2,
                    164 if mid else 101,
                )
            for j in range(0, 360, 10):
                for i in range(1, 21):
                    line(j, j, i / 21.0, (i + 0.66) / 21.0, 2, 119 if j % 30 == 0 else 47)
            for i in range(1, 5):
                circle(i * 0.25, 117 if i != 4 else 183, 2)
            for i in range(12):
                if i % 3 == 0:
                    txt(
                        0.913 * sin(i * tau / 12),
                        0.913 * cos(i * tau / 12),
                        "NESW"[i // 3],
                        0.061,
                        252,
                    )
                else:
                    txt(
                        0.923 * sin(i * tau / 12),
                        0.923 * cos(i * tau / 12),
                        f"{i * 30:03}",
                        0.032,
                        201,
                    )
            for i in (3, 6, 9):
                txt(-i / 12.0 + 0.027, 0.023, str(i), 0.023)
        elif layer == 2:
            txt(-0.531, 0.498, "DOVER", 0.034)
            txt(0.472, -0.633, "GRIS-NEZ", 0.032)
            txt(-0.623, -0.376, "12 NM", 0.045, 233)
            txt(-0.623, -0.431, "N UP", 0.031, 177)
            for i in range(11):
                x = -0.707 + i * 0.016
                dr.line((xy(x, -0.488), xy(x, -0.502 if i % 5 else -0.514)), fill=183, width=2)
            dr.line((xy(-0.707, -0.487), xy(-0.544, -0.487)), fill=183, width=2)
        else:
            txt(0.507, 0.526, "TRACK  03", 0.039, 237)
            dr.line((xy(0.305, 0.474), xy(0.471, 0.474), xy(0.603, 0.474)), width=2, fill=191)
        vec[..., layer] = np.asarray(img)
    return vec


if __name__ == "__main__":
    generate()
