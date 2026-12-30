"""The dawn country beyond the final crest.

The survey is a fan of world-space triangles. Range grows geometrically,
so crags a kilometre inland retain small facets while the first outcrop is
resolved to centimetres. All roads and settlement foundations sample the
same triangulation. No changes to the terrain or camera as dawn arrives.
"""

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

from score import V2
from alps_land import grad, relief_noise
from monument.geometry import Shape, gridcols, mat
from monument.space import unit, v


def relief(x, z, t, u):
    """Two side ranges shelter the low passes along the axis of the sun."""
    # Uplift along a system of faults. The central hanging valley cuts a
    # descending channel through the foothills into the lower cloud basin.
    knots = v([6.0, 26.0, 53.0, 87.0, 139.0, 208.0, 374.0, 513.0, 751.0, 1090.0, 1260.0])
    floor = v([-8.6, -14.9, -21.3, -26.4, -34.0, -43.0, -53.0, -51.0, -43.0, -21.0, -17.0])
    bed = v(np.interp(x, knots, floor))
    shelves = np.minimum((x + 8.0) * 0.096, 29.0)
    folds = relief_noise(373, t + 0.23 * u, u - 0.061 * t)
    rock = relief_noise(107, t - 0.17 * u, u + 0.17 * t)
    warp = 0.037 * folds(0.231, 0.831) + 0.013 * rock(0.114, 0.94)
    inland = grad(0.131, 0.481, np.abs(u + 0.121))
    strand = u + warp * (0.44 + 0.56 * inland)
    swells = np.zeros_like(x)
    for offset, amp, cycle, wave, rise, spread, phase in (
        (-0.547, 0.067, 3.8, 0.22, 1.36, 0.121, 0.34),
        (-0.276, 0.091, 3.2, 1.67, 1.0, 0.091, 1.22),
        (-0.046, 0.113, 2.77, -0.32, 0.93, 0.067, -0.67),
        (0.193, 0.119, 3.331, 2.0, 1.24, 0.099, 0.311),
        (0.467, 0.089, 2.67, 0.76, 1.73, 0.113, 2.35),
    ):
        axis = offset + amp * np.sin(cycle * t + wave)
        belt = np.exp(-(((strand - axis) / spread * 0.91) ** 2))
        exposed = 0.87 + 0.31 * np.sin(4.21 * t + phase + u * 5.61)
        swells += rise * belt * exposed
    rockiness = folds(0.132, 0.67) + 0.47 * rock(0.091, 0.413, 0.357)
    valleys = 0.383 + 0.49 * inland + 0.183 * grad(135.0, 371.0, x)
    bed += (
        shelves
        * valleys
        * (swells + 0.146 * rockiness + 0.183 * folds(0.311, 0.814, 2.43))
        * grad(14.0, 55.0, x)
    )

    # Each massif carries a broken arête, its own runout and a dipping
    # bedding plane. Leave the low V of the eastern pass open at z/x=-.16.
    a = x + (x + 8.0) * (0.054 * rock(0.184, 0.523, 0.77) + 0.022 * folds(0.071, 0.61, 1.7))
    b = z + (x + 8.0) * (0.041 * folds(0.197, 0.57, 0.11) + 0.023 * rock(0.094, 0.431, 0.83))
    for cx, bearing, h, reach, radius, slope in (
        (151.0, -0.731, 23.0, 121.0, 46.0, -0.063),
        (209.0, 0.524, 28.0, 144.0, 48.0, -0.21),
        (278.0, -0.461, 8.0, 144.0, 54.0, 0.331),
        (411.0, 0.276, 26.0, 216.0, 67.0, -0.18),
        (510.0, -0.693, 83.0, 264.0, 126.0, 0.12),
        (583.0, -0.349, 43.0, 194.0, 79.0, -0.171),
        (631.0, 0.468, 121.0, 297.0, 154.0, -0.074),
        (679.0, 0.031, 34.0, 234.0, 103.0, 0.179),
        (771.0, -0.511, 169.0, 364.0, 202.0, -0.143),
        (846.0, 0.248, 141.0, 312.0, 181.0, 0.077),
        (937.0, -0.337, 111.0, 294.0, 167.0, 0.019),
        (969.0, -0.047, 65.0, 273.0, 149.0, -0.034),
        (1016.0, 0.09, 143.0, 349.0, 179.0, 0.083),
        (1077.0, -0.828, 273.0, 429.0, 344.0, 0.179),
        (1083.0, 0.434, 253.0, 462.0, 271.0, 0.287),
        (1138.0, -0.292, 95.0, 376.0, 216.0, -0.241),
        (1172.0, -0.164, 37.0, 281.0, 239.0, -0.042),
    ):
        forward = (a - cx) / reach
        across = (b - bearing * (cx + 8.0) - (a - cx) * slope) / radius
        r = np.sqrt(forward * forward + across * across + 0.63 * np.abs(forward * across))
        ridge = h - (h + 53.0) * r
        # A rounded glacial saddle where the talus fans overlap.
        bed = np.maximum(bed, ridge) + 7.3 * np.maximum(0.0, 1.0 - np.abs(bed - ridge) / 29.2) ** 2

    # One low surviving shoulder projects above the cloud sea. This is
    # where the main road reaches the high court.
    spine = (x - 308.0 + 0.37 * (z + 29.0) + 3.1 * warp) / 57.0
    crest = (z + 29.0 + 0.17 * (x - 308.0) + 27.0 * warp) / 23.0
    saddle = -26.34 - 21.7 * (spine**2 + crest**2 + 0.23 * np.abs(spine * crest)) ** 1.31
    bed = np.maximum(bed, saddle) + 3.6 * np.maximum(0.0, 1.0 - np.abs(bed - saddle) / 14.4) ** 2

    # Weathering from the same measured Mont Blanc bedrock as the first
    # summit. Remove the macro relief, preserving ravines and scree.
    with np.load(V2.parent / "assets" / "montblanc.npz") as source:
        alps = source["h"].astype("f")
    grooves = alps - cv2.GaussianBlur(alps, (0, 0), 12.6)
    ice = cv2.remap(
        grooves,
        83.0 + t * 254.0 + u * 96.0,
        801.0 + u * 403.0 - t * 49.0,
        cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REFLECT_101,
    )
    # A second, larger exposure runs obliquely to the erosion gullies.
    # Keep these overturned strata away from the floor of the basin.
    bands = alps - cv2.GaussianBlur(alps, (0, 0), 23.1)
    ribs = cv2.remap(
        bands,
        411.0 + t * 143.0 - u * 253.0,
        -113.0 + u * 349.0 + t * 239.0,
        cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REFLECT_101,
    )
    split = np.abs(rock(0.031, 0.731, 0.33))
    stone = 0.59 * folds(0.017, 0.84) + 0.34 * rock(0.014, 0.413, 0.391) - 0.96 * split + 0.783
    fracture = 0.117 * np.tanh(ice / 117.0) + 0.069 * (ice / 97.0) + 0.024 * stone
    uplift = grad(-34.0, 63.0, bed)
    erosion = 0.026 + 0.039 * inland + 0.111 * uplift
    height = bed + np.minimum(x + 8.0, 908.0) * fracture * erosion * grad(12.0, 51.0, x)
    height += (
        np.minimum(x + 8.0, 845.0)
        * grad(-34.0, 38.0, bed)
        * (0.26 + 0.74 * inland)
        * (0.029 * (ribs / 162.0) - 0.003)
        * grad(12.0, 51.0, x)
    )
    # Close under the launch ridge and beyond the last summit.
    return (
        height
        - (x + 8.0) * 0.117 * grad(1193.0, 1260.0, x)
        - 74.0 * grad(21.0, 6.0, x) * grad(0.37, 0.77, u)
    )


def sunward(x, u, y):
    """Horizon angle on the fan, looking towards the morning star.

    The inverse mapping for an advancing ray depends only on the ratio
    of the two radii. Compute it once per layer, shared by every row.
    """
    high = np.full_like(y, -1.0)
    stride = np.unique(np.rint(np.geomspace(1, len(x) - 1, 62)).astype(int))
    for n in stride:
        ratio = (x[0] + 8.0) / (x[n] + 8.0)
        bearing = (u + 0.16) * ratio - 0.16
        index = (bearing - u[0]) / (u[1] - u[0])
        left = np.clip(index.astype(int), 0, len(u) - 2)
        alpha = v(index - left)
        far = y[n:, left] * (1.0 - alpha) + y[n:, left + 1] * alpha
        elevation = (far - y[:-n]) / (x[n:] - x[:-n])[:, None]
        np.maximum(high[:-n], elevation, out=high[:-n])
    return 1.0 - grad(0.039, 0.109, high)


class Basin:
    """A cross-section is identified by x and the bearing z / (x+8)."""

    def __init__(self, small=False):
        nx, nz = (416, 531) if small else (724, 873)
        self.x = np.geomspace(14.0, 1268.0, nx, dtype="f") - 8.0
        self.u = np.linspace(-1.11, 0.911, nz, dtype="f")
        x, u = np.meshgrid(self.x, self.u, indexing="ij")
        z = u * (x + 8.0)
        t = np.log((x + 8.0) / 16.0)
        y = relief(x, z, t, u)
        self.y = y
        self.position = np.stack((x, y, z), -1)
        slope, tilt = np.gradient(y, self.x, self.u)
        side = tilt / (x + 8.0)
        self.normal = unit(np.stack((side * u - slope, np.ones_like(x), -side), -1))
        self.heat = np.zeros_like(y)

    def mesh(self):
        x, y, z = self.position.transpose(2, 0, 1)
        light = sunward(self.x, self.u, y)
        crease = y - cv2.GaussianBlur(y, (0, 0), 3.7)
        ridge = y - cv2.GaussianBlur(y, (0, 0), 14.0)
        ao = np.clip(0.781 + (23.1 * crease + 6.33 * ridge) / (x + 8.0), 0.14, 1.0)
        st = np.stack((light, self.heat), -1)
        return Shape(self.position, gridcols(len(self.u), len(self.x)), self.normal, st, ao)

    def flank(self, land):
        """Continue the right abutment where the crane swings around them.

        A second fan turns towards +Z. Matching the entire last row of
        the main survey (light and normals included) keeps both welded.
        The other end descends under the moving bank of cloud.
        """
        steps = 89 if len(self.x) < 500 else 144
        s = np.linspace(0.0, 1.0, steps, dtype="f")[None, :]
        start = np.arctan(self.u[-1])
        theta = start + 0.722 * s
        reach = self.x[:, None] - 6.0
        x = 6.0 + reach * np.cos(theta) / np.cos(start)
        z = 14.0 * np.tan(theta) + reach * np.sin(theta) / np.cos(start)
        # Expose an older, lower range behind the first cliffs. Its deep
        # gaps reveal islands and sky early in the turn.
        r = np.broadcast_to(self.x[:, None], x.shape)
        u = np.broadcast_to(self.u[-1] + 1.271 * s, x.shape)
        t = np.log((r + 8.0) / 16.0)
        y = relief(r, (r + 8.0) * u, t, u)
        folds = relief_noise(771, t - 0.57 * s, s + 0.14 * t)
        rise = folds(0.151, 0.611, 2.1) * 0.063 + folds(0.061, 0.441, 3.8) * 0.031
        coast = np.exp(-(((r - 135.0 - 34.0 * s) / 92.0) ** 2))
        arch = 1.0 - grad(0.07, 0.279, np.abs(s - 0.231 + rise))
        y += grad(0.0, 0.081, s) * arch * (coast * 11.7 + np.minimum(r, 341.0) * rise)
        y -= (0.14 * r + 83.0) * grad(0.363, 0.917, s)
        y -= grad(0.0, 0.27, s) * (1.0 - grad(9.0, 84.0, r)) * 68.0
        position = np.stack((x, y, z), -1)
        position[:, 0] = self.position[:, -1]
        normal = unit(np.cross(np.gradient(position, axis=1), np.gradient(position, axis=0)))
        sun = grad(-41.0, 26.0, y) * (0.317 + 0.21 * grad(0.0, 0.71, normal[:, :, 0]))
        st = np.stack((sun, np.zeros_like(y)), -1)
        crease = y - cv2.GaussianBlur(y, (0, 0), 2.7)
        ao = np.clip(0.76 + 13.41 * crease / (r + 8.0), 0.24, 1.0)
        wing = Shape(position, gridcols(steps, len(self.x)), normal, st, ao)
        wing.data[::steps] = land.data[len(self.u) - 1 :: len(self.u)]
        return wing

    def headland(self, land):
        """Continue the other bank past the falls to the basalt arch.

        Parameterise the strip from west to east, so its final edge and
        the first edge of the road survey can share vertices and shading.
        The horizon must be continuous on the earlier look down the coast.
        """
        steps = 104 if len(self.x) < 500 else 207
        s = np.linspace(1.0, 0.0, steps, dtype="f")[None, :]
        start = np.arctan(-self.u[0])
        theta = start + 0.811 * s
        reach = self.x[:, None] - 6.0
        x = 6.0 + reach * np.cos(theta) / np.cos(start) - 8.0 * s
        z = 14.0 * self.u[0] - reach * np.sin(theta) / np.cos(start) - 0.11 * s
        r = np.broadcast_to(self.x[:, None], x.shape)
        t = np.log((r + 8.0) / 16.0)
        folds = relief_noise(861, t - 0.39 * s, s + 0.246 * t)
        spine = folds(0.231, 0.716, 1.63)
        fine = folds(0.081, 0.367, 0.841)
        a = s + 0.093 * spine + 0.036 * fine
        b = t + 0.147 * spine + 0.119 * folds(0.197, 0.754)
        # Descending sea cliffs with a few isolated needles. Their far
        # ridge is lit from the opposite bank, above the layer of mist.
        bed = -0.029 - 0.077 * s + 0.087 * spine + 0.036 * fine + 0.013 * folds(0.057, 0.144, 2.1)
        for u, level, h, w in (
            (0.13, 3.55, 0.181, 0.18),
            (0.39, 2.51, 0.204, 0.23),
            (0.281, 3.17, 0.239, 0.21),
            (0.64, 3.75, 0.214, 0.16),
            (0.52, 1.637, 0.179, 0.31),
            (0.73, 2.3, 0.13, 0.217),
        ):
            grade = np.hypot((a - u) / w, (b - level) / 0.571)
            bed += h * np.maximum(0.0, 1.0 - grade) ** 1.11
        y = -31.0 * (1.0 - grad(12.0, 57.0, r)) + np.minimum(r + 8.0, 830.0) * bed
        y -= grad(961.0, 1251.0, r) * 147.0
        y -= grad(0.69, 0.913, s) * (0.21 * r + 19.0)
        mix = grad(0.0, 0.121, s)
        y = (1.0 - mix) * self.y[:, 0, None] + y * mix
        position = np.stack((x, y, z), -1)
        position[:, -1] = self.position[:, 0]
        normal = unit(np.cross(np.gradient(position, axis=1), np.gradient(position, axis=0)))
        sun = grad(-31.0, 17.0, y) * (0.487 + 0.413 * grad(0.0, 0.693, normal[:, :, 0]))
        st = np.stack((sun, np.zeros_like(y)), -1)
        crease = y - cv2.GaussianBlur(y, (0, 0), 2.9)
        ao = np.clip(0.76 + 13.41 * crease / (r + 8.0), 0.24, 1.0)
        wing = Shape(position, gridcols(steps, len(self.x)), normal, st, ao)
        wing.data[steps - 1 :: steps] = land.data[:: len(self.u)]
        return wing

    def height(self, x, z):
        """Barycentric height on either side of the grid diagonal.

        Each cell is a trapezoid. Its width changes with range, so a
        bilinear interpolation of the four elevations would float roofs.
        """
        i = np.clip(np.searchsorted(self.x, x) - 1, 0, len(self.x) - 2)
        j = np.clip(np.searchsorted(self.u, z / (x + 8.0)) - 1, 0, len(self.u) - 2)
        a = (x - self.x[i]) / (self.x[i + 1] - self.x[i])
        edge = self.position[:, :, 2]
        span0 = edge[i, j + 1] - edge[i, j]
        span1 = edge[i + 1, j + 1] - edge[i + 1, j]
        along = z - ((1.0 - a) * edge[i, j] + a * edge[i + 1, j])
        b = (along - a * span1) / span0
        c = along / span1
        h = self.y
        near = h[i, j] * (1.0 - a - b) + h[i + 1, j + 1] * a + h[i, j + 1] * b
        far = h[i, j] * (1.0 - a) + h[i + 1, j + 1] * c + h[i + 1, j] * (a - c)
        return np.where(c >= a, near, far)


# Coordinates in the survey are distance and bearing, never screen pixels.
# The numbered forks start on an older way. Between the gates the local
# grade, the cloud floor and the cost of a climb determine the actual route.
TRUNKS = (
    (
        -1,
        (
            (23.0, -0.058),
            (49.0, -0.031),
            (69.0, 0.041),
            (93.0, -0.027),
            (121.0, -0.073),
            (148.0, -0.21),
            (213.0, -0.143),
            (251.0, -0.133),
            (308.0, -0.092),
            (387.0, -0.117),
            (488.0, -0.143),
            (639.0, -0.094),
            (811.0, -0.177),
            (1054.0, -0.146),
        ),
    ),
    (
        0,
        (
            (54.0, 0.0),
            (72.0, -0.173),
            (95.0, -0.233),
            (128.0, -0.397),
            (196.0, -0.343),
            (254.0, -0.284),
            (351.0, -0.391),
            (472.0, -0.291),
            (633.0, -0.314),
            (899.0, -0.261),
        ),
    ),
    (
        0,
        (
            (79.0, 0.0),
            (123.0, 0.103),
            (167.0, 0.231),
            (196.0, 0.186),
            (267.0, 0.144),
            (326.0, 0.194),
            (420.0, 0.039),
            (557.0, 0.131),
            (647.0, 0.061),
            (826.0, 0.117),
        ),
    ),
    (
        1,
        (
            (87.0, 0.0),
            (102.0, -0.481),
            (141.0, -0.569),
            (203.0, -0.649),
            (277.0, -0.538),
            (341.0, -0.581),
            (437.0, -0.423),
            (583.0, -0.509),
        ),
    ),
    (
        2,
        (
            (131.0, 0.0),
            (159.0, 0.35),
            (237.0, 0.424),
            (325.0, 0.341),
            (412.0, 0.421),
            (569.0, 0.261),
        ),
    ),
    (
        0,
        (
            (136.0, 0.0),
            (179.0, 0.021),
            (234.0, -0.024),
            (367.0, 0.069),
            (494.0, -0.033),
            (567.0, 0.009),
            (689.0, -0.089),
            (917.0, -0.018),
        ),
    ),
    (
        1,
        (
            (121.0, 0.0),
            (169.0, -0.236),
            (213.0, -0.291),
            (323.0, -0.241),
            (413.0, -0.221),
            (562.0, -0.128),
        ),
    ),
)


def lanterns(points, width, rise, power, tint):
    """Gem-shaped lamps with buried stems. A smaller source remains solid
    in the depth pass even seen from the other side of a mountain."""
    centers = points[:, None, :]
    ring = v(
        [
            [0.0, -0.29, 0.0],
            [-1.0, 0.51, 0.0],
            [0.0, 0.51, 1.0],
            [1.0, 0.51, 0.0],
            [0.0, 0.51, -1.0],
            [0.0, 1.0, 0.0],
        ]
    )
    scale = np.stack((width, rise, width), -1)
    positions = centers + ring[None] * scale[:, None, :]
    faces = np.array(
        [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]]
    )
    tri = 6 * np.arange(len(points))[:, None, None] + faces[None]
    st = np.repeat(np.stack((power, tint), -1)[:, None, :], 6, 1)
    ao = np.broadcast_to(v([0.11, 1.0, 1.0, 1.0, 1.0, 0.77]), positions.shape[:2])
    return Shape(positions, tri, uv=st, ambient=ao)


def hamlets(basin, x, z, width, height, turn, seed, floors):
    """Foundations sunk under the lowest corner of each house or spire."""
    a = v([-1.0, -1.0, 1.0, 1.0, -0.91, -0.91, 0.91, 0.91, 0.0])[None, :]
    b = v([-0.71, 0.71, 0.71, -0.71, -0.64, 0.64, 0.64, -0.64, 0.0])[None, :]
    dx = (width * np.cos(turn))[:, None]
    dz = (width * np.sin(turn))[:, None]
    xx = x[:, None] + a * dx - b * dz
    zz = z[:, None] + a * dz + b * dx
    ground = basin.height(xx[:, :4], zz[:, :4])
    yy = np.empty_like(xx)
    sill = ground.min(axis=1) - 0.047 * height
    roof = np.maximum(ground.mean(axis=1) + 0.714 * height, ground.max(axis=1) + 0.13 * height)
    yy[:, :4] = sill[:, None]
    yy[:, 4:8] = roof[:, None]
    yy[:, 8] = roof + 0.286 * height
    positions = np.stack((xx, yy, zz), -1)
    wall = np.arange(4)
    other = np.roll(wall, -1)
    ridge = np.full_like(wall, 8)
    faces = np.concatenate(
        (
            np.stack((wall, other, other + 4), -1),
            np.stack((wall, other + 4, wall + 4), -1),
            np.stack((wall + 4, other + 4, ridge), -1),
        )
    )
    tri = 9 * np.arange(len(x))[:, None, None] + faces[None]
    floor = v([0.0, 0.0, 0.0, 0.0, 0.72, 0.72, 0.72, 0.72, 1.0])[None, :]
    st = np.stack(np.broadcast_arrays(floor, seed[:, None]), -1)
    return Shape(positions, tri, uv=st, ambient=np.broadcast_to(floors[:, None], yy.shape))


def court(basin):
    """The two sail towers from the human city, now above the cloud sea.

    The oldest road passes between the bright inner spines. Three smaller
    courts climb towards them. Their foundations step into the hillside.
    """
    from monument.geometry import join

    pieces = []
    stations = [(308.0, -28.0 - 0.84, -1.0, 11.1, 0.81), (309.0, -28.0 + 1.14, 1.0, 14.1, 1.12)]
    for sign in (-1.0, 1.0):
        for i, (dx, offset, h, b) in enumerate(
            (
                (1.61, 3.97, 7.77, 1.03),
                (-2.71, 3.51, 5.4, 0.73),
                (2.43, 7.1, 5.83, 0.91),
                (-1.71, 6.81, 3.8, 0.61),
                (-4.9, 8.33, 2.9, 0.91),
            )
        ):
            stations.append(
                (308.0 + dx, -28.0 + sign * offset, sign, h + 1.57 * np.sin(i * 2.7 + sign), b)
            )
    for cx, cz, side, h, radius in stations:
        base = basin.height(cx, cz)
        lathe = np.linspace(0.0, 2.0 * np.pi, 19)[None, :]
        t = np.linspace(-0.11, 1.0, 31)[:, None]
        seat = np.maximum(t, 0.0)
        w = radius * (1.0 - 0.39 * seat - 0.47 * seat**6 + 0.31 * (1.0 - grad(0.0, 0.17, seat)))
        z = cz + side * (0.019 * seat + 0.067 * np.sin(2.91 * seat)) * h
        xx = cx + 0.731 * w * np.cos(lathe)
        zz = z + w * np.sin(lathe)
        yy = np.broadcast_to(base + t * h, xx.shape)
        faces = gridcols(xx.shape[1], xx.shape[0])
        st = np.stack(np.broadcast_arrays(seat, lathe), -1)
        pieces.append(Shape(np.stack((xx, yy, zz), -1), faces, uv=st, ambient=h / 14.1))

    # Bronze retaining walls follow the exposed ribs below the towers.
    for i in range(3):
        q = np.linspace(0.0, 2.0 * np.pi, 173)[None, :]
        t = v([-0.71, 0.61, 0.671, 0.89, 0.941, 1.0])[:, None]
        radius = v([1.0, 1.0, 1.003, 1.003, 1.0, 1.0])[:, None]
        arc = (8.53 + 3.7 * i) * (
            1.0 + 0.081 * np.sin(q * 3.0 + 0.17) + 0.067 * np.sin(4.0 * q + i)
        )
        xx = 308.0 + np.cos(q) * arc * 1.41 * radius
        zz = -28.0 + np.sin(q) * arc * radius
        yy = basin.height(xx, zz) + t * (0.73 + 0.113 * i)
        faces = gridcols(xx.shape[1], xx.shape[0])
        st = np.stack(np.broadcast_arrays(t, q), -1)
        pieces.append(Shape(np.stack((xx, yy, zz), -1), faces, uv=st, ambient=0.0))
    return join(*pieces)


class Ways:
    def __init__(self, basin):
        self.basin = basin
        self.rng = np.random.default_rng(7741)
        self.roads = []
        self.drawings = []
        self.lights = []
        self.warm = np.zeros_like(basin.y)
        self.travel = np.log(basin.x + 8.0)
        # Sections on the back of a spur are more sheltered, but favor
        # lower saddles over climbs to the exposed peaks.
        angle = (basin.y - 4.0) / (basin.x + 8.0)[:, None]
        self.shadow = np.maximum.accumulate(angle, axis=0) - angle
        self.camp = grad(0.007, 0.071, self.shadow)
        rise = 1.0 - basin.normal[:, :, 1]
        cost = 0.73 * rise + 1.79 * rise**2 + 0.41 * self.camp
        cost += 0.36 * grad(-33.0, -58.0, basin.y) + 0.79 * grad(11.0, 63.0, basin.y)
        self.cost = cv2.GaussianBlur(cost, (0, 0), 1.77)

    def coordinates(self, x, z):
        b = self.basin
        i = (np.log(x + 8.0) - self.travel[0]) / (self.travel[1] - self.travel[0])
        j = (z / (x + 8.0) - b.u[0]) / (b.u[1] - b.u[0])
        return np.stack(np.broadcast_arrays(j, i), -1)

    def trace(self, knots, tier):
        """Trace a minimum-work trail through a corridor.

        Each successive cross-section chooses its predecessor by climb,
        local steepness and the horizontal length of the proposed segment.
        """
        from scipy.interpolate import PchipInterpolator

        xa, ua = np.array(knots).T
        a = np.log(xa + 8.0)
        path = PchipInterpolator(a, ua)
        t = np.linspace(a[0], a[-1], max(8, int(np.ceil(np.ptp(a) / 0.014))))
        x = np.exp(t) - 8.0
        corridor = np.linspace(-1.0, 1.0, 43)[None, :]
        opening = grad(0.0, 0.137, t - t[0]) * grad(0.0, 0.151, t[-1] - t)
        spread = (0.084 if tier > 0.5 else 0.057) * (0.083 + 0.917 * opening)
        wave = 0.011 * np.sin(t * 23.4 + self.rng.uniform(0.0, 6.28)) * opening
        u = path(t)[:, None] + wave[:, None] + spread[:, None] * corridor
        z = (x[:, None] + 8.0) * u
        y = self.basin.height(x[:, None], z)
        ij = self.coordinates(x[:, None], z)
        cost = cv2.remap(self.cost, v(ij), None, cv2.INTER_LINEAR)
        cost += 0.47 * corridor**2
        predecessors = np.empty_like(u, dtype=np.int32)
        score = cost[0] * 2.0
        for i in range(1, len(x)):
            dx = x[i] - x[i - 1]
            dz = (z[i, :, None] - z[i - 1]) / dx
            dy = (y[i, :, None] - y[i - 1]) / dx
            options = score[None, :] + 0.071 * dz**2 + 0.913 * np.abs(dy) + 0.43 * dy**2
            predecessors[i] = np.argmin(options, axis=1)
            score = np.min(options, axis=1) + cost[i]
        index = np.empty(len(x), dtype=np.int32)
        index[-1] = np.argmin(score)
        for i in range(len(x) - 1, 0, -1):
            index[i - 1] = predecessors[i, index[i]]
        u = gaussian_filter1d(u[np.arange(len(x)), index], 1.13)
        u[0] = ua[0]
        u[-1] = ua[-1]
        # More points on tight switchbacks. Keep tiny wall lamps at an
        # almost constant spacing along the ground, including steep grades.
        z = (x + 8.0) * u
        march = np.cumsum(np.r_[0.0, np.hypot(np.diff(x), np.diff(z)) / (x[:-1] + 8.0)])
        st = np.linspace(0.0, march[-1], max(9, round(march[-1] / 0.00187)))
        curve = PchipInterpolator(march, np.stack((x, z), -1))(st)
        return v(curve), v(st)

    def add(self, knots, tier=1.0):
        rng = self.rng
        curve, st = self.trace(knots, tier)
        x, z = curve.T
        self.roads.append(curve)
        # Each side of the bed is laid on the surveyed slope separately.
        # The slightly raised centre of the dust picks up the firelight.
        dx, dz = np.gradient(curve, axis=0).T
        reach = x + 8.0
        width = reach * (0.000497 + 0.000791 * tier)
        cross = v([-1.0, 0.0, 1.0])[None, :]
        step = cross * (width / np.hypot(dx, dz))[:, None]
        xx = x[:, None] - dz[:, None] * step
        zz = z[:, None] + dx[:, None] * step
        yy = self.basin.height(xx, zz) + reach[:, None] * (0.00034 - 0.00021 * cross**2)
        stuv = np.stack(np.broadcast_arrays(st[:, None], cross), -1)
        self.drawings.append(
            Shape(np.stack((xx, yy, zz), -1), gridcols(3, len(xx)), uv=stuv, ambient=tier)
        )
        ij = np.rint(self.coordinates(x, z)).astype("i")
        cv2.polylines(self.warm, [ij], False, float(0.39 + 0.61 * tier), 1)
        # Lanterns are off centre. They follow the two edges of the pass.
        keep = np.arange(1, len(curve), 2 if tier > 0.54 else 3)
        keep = keep[rng.random(len(keep)) < 0.493 + 0.39 * tier]
        if len(keep):
            side = rng.choice([0, 2], size=len(keep))
            sites = np.stack((xx[keep, side], yy[keep, side], zz[keep, side]), -1)
            power = rng.uniform(0.317, 1.31, len(keep)) * (0.47 + 0.531 * tier)
            tint = rng.uniform(0.03, 0.38, len(keep))
            lamp = width[keep] * rng.uniform(0.43, 0.91, len(keep))
            self.lights.append(lanterns(sites, lamp, lamp * 2.71, power, tint))

    def arteries(self):
        for parent, stops in TRUNKS:
            if parent >= 0:
                x = stops[0][0]
                z = np.interp(x, *self.roads[parent].T)
                stops = ((x, z / (x + 8.0)), *stops[1:])
            self.add(stops, 1.0 if len(self.roads) < 3 else 0.714)
        # A first generation of smaller passes. Some climb to a chapel
        # or a cluster of houses. Others reunite with a neighboring trail.
        rng = self.rng
        for i in range(34):
            route = self.roads[i % len(TRUNKS)]
            start = rng.uniform(0.043, 0.817)
            k = int(start * (len(route) - 1))
            x, z = route[k]
            turn = rng.choice([1.0, -1.0])
            u = z / (x + 8.0)
            end = np.clip(u + turn * rng.uniform(0.053, 0.184), -0.792, 0.561)
            if abs(end - u) < 0.047:
                continue
            finish = min(1091.0, x * rng.uniform(1.283, 2.13))
            if finish <= x + 11.0:
                continue
            k = turn * rng.uniform(-0.041, 0.056)
            if i % 3 == 0:
                old = [
                    np.interp(finish, *other.T) / (finish + 8.0)
                    for other in self.roads
                    if other[0, 0] < finish < other[-1, 0]
                ]
                if old:
                    end = min(old, key=lambda z0: abs(z0 - end))
            self.add(
                ((x, u), (0.56 * x + 0.44 * finish, 0.51 * u + 0.49 * end + k), (finish, end)),
                rng.uniform(0.26, 0.497),
            )

    def villages(self, rng):
        """Prime settlements sit by the low passes. Let the smaller
        villages spread along the old roads, keeping some of the long
        lonely stretches between them."""
        x, z = np.concatenate([road[::5] for road in self.roads]).T
        j, i = np.rint(self.coordinates(x, z)).astype("i").T
        reach = x + 8.0
        u = z / reach
        y = self.basin.height(x, z)
        incline = self.basin.normal[i, j, 1]
        lower = (y - 5.0) / reach
        score = 1.31 * grad(0.001, 0.019, self.shadow[i, j]) + 0.41 * (1.0 - incline)
        score += 0.39 * grad(-37.0, -52.0, y) + 0.24 * grad(11.0, 71.0, y)
        # From the first gate on the near slope to the white towers of
        # the eastern pass. Distance, bearing and size of each settlement.
        seats = (
            (76.0, 0.04, 0.89),
            (99.0, -0.26, 0.93),
            (111.0, 0.17, 0.73),
            (148.0, -0.52, 1.02),
            (166.0, 0.32, 1.14),
            (188.0, -0.17, 0.76),
            (227.0, -0.37, 0.718),
            (246.0, 0.09, 0.91),
            (308.0, -0.092, 1.37),
            (356.0, 0.218, 0.69),
            (458.0, -0.306, 1.04),
            (501.0, 0.041, 0.77),
            (574.0, -0.46, 0.61),
            (688.0, -0.183, 0.81),
            (767.0, 0.127, 0.71),
            (897.0, -0.276, 0.67),
            (944.0, -0.017, 0.59),
        )
        near = np.zeros_like(x)
        chosen = []

        def seat(index, scale):
            chosen.append((index, scale))
            d = np.hypot(u[index] - u, lower[index] - lower)
            np.maximum(near, grad(0.047 * scale + 0.019, 0.009 * scale, d), out=near)

        for cx, cu, scale in seats:
            d = np.hypot(np.log((cx + 8.0) / reach) * 0.413, cu - u)
            seat(np.argmin(d + 0.123 * score + 0.061 * near), scale)
        for index in np.argsort(0.37 * score + rng.random(len(x))):
            if x[index] < 47.0 or incline[index] < 0.541 or self.shadow[i[index], j[index]] > 0.009:
                continue
            if near[index] > 0.193:
                continue
            seat(index, rng.uniform(0.193, 0.564))
            if len(chosen) == 154:
                break
        ids, scale = zip(*chosen)
        idx = np.array(ids)
        tilt = self.basin.normal[i[idx], j[idx]]
        gx, gz = x[idx], z[idx]
        # A long lower city, terraced beneath the two high sails.
        terrace = v(
            [
                [257.0, -31.3, 0.51, 0.31],
                [267.0, -22.0, 0.479, 1.57],
                [277.0, -31.0, 0.74, -0.31],
                [291.0, -29.0, 0.71, 0.21],
                [289.0, -39.0, 0.45, 0.17],
                [306.0, -13.0, 0.6, 1.9],
                [314.0, -42.0, 0.51, 1.47],
                [337.0, -41.0, 0.37, -0.31],
            ]
        )
        tx, tz, weight, turn = terrace.T
        return (
            np.r_[gx, tx],
            np.r_[gz, tz],
            np.r_[v(scale), weight],
            np.r_[np.arctan2(-tilt[:, 0], tilt[:, 2]), turn],
        )

    def towns(self):
        rng = np.random.default_rng(4113)
        gx, gz, size, angle = self.villages(rng)
        # Elliptical neighborhoods follow the local contour. Fold their
        # terraces, leave gaps then taper each street towards the woods.
        count = np.ceil(401.0 * size**1.97).astype(int)
        center = np.cumsum(count) - count
        group = np.repeat(np.arange(len(count)), count)
        n = len(group)
        k = size[group]
        radius = np.sqrt((np.arange(n) - center[group]) / count[group])
        rise = angle[group]
        phi = rng.uniform(-np.pi, np.pi, n)
        rings = 3.0 + 9.0 * k
        r = (np.round(radius * rings) + rng.normal(0.0, 0.123, n)) / rings
        d = r * (0.807 + 0.173 * np.sin(3.0 * phi + rise) + 0.127 * np.cos(5.0 * phi - 0.73 * rise))
        span = (gx[group] + 8.0) * (0.081 * k + 0.001)
        across = span * d * np.cos(phi)
        along = span * (0.61 * d * np.sin(phi) + 0.121 * np.sin(4.7 * d * np.cos(phi)))
        x = gx[group] + across * np.cos(rise) - along * np.sin(rise)
        z = gz[group] + across * np.sin(rise) + along * np.cos(rise)
        reach = x + 8.0
        core = np.exp(-(radius**2) * 11.7)
        scale = reach * (0.721 + 0.376 * grad(370.0, 103.0, x)) * (0.73 + 0.27 * k)
        width = scale * rng.uniform(0.00053, 0.00164, n) * (0.91 + 0.42 * core)
        height = scale * rng.uniform(0.00171, 0.00461, n) * (0.79 + 2.731 * core * k)
        height[center] = scale[center] * (0.0067 + 0.0187 * size**1.39)
        height[(x - 286.0) ** 2 + (z + 28.0) ** 2 < 31.0**2] *= 0.84
        height[(x - 308.0) ** 2 + (z + 28.0) ** 2 < 9.3**2] *= 0.46
        width[center] *= 2.11
        seed = rng.random(n)
        floors = np.maximum(1.0, np.floor(height / (0.00201 * scale)))
        buildings = hamlets(self.basin, x, z, width, height, rise + phi, seed, floors)

        # Temple lights, hearths and outlying farms. Lamp glass is
        # predominantly honey and gradually gives way to pearl at dawn.
        tint = rng.uniform(0.097, 0.716, n) + 0.147 * core
        blue = rng.random(n) < (0.019 + 0.291 * grad(151.0, 517.0, x))
        tint[blue] = rng.uniform(1.38, 1.74, blue.sum())
        tint[center] = rng.uniform(0.52, 1.73, len(center))
        power = rng.uniform(0.081, 0.894, n) * (0.71 + 0.631 * core)
        power[center] *= 2.13
        lamp = scale * rng.uniform(0.00034, 0.00081, n)
        # A door flame by the front wall, never inside the foundation.
        sx = x - 1.11 * width
        sz = z + width * 0.13
        doors = np.stack((sx, self.basin.height(sx, sz), sz), -1)
        self.lights.append(lanterns(doors, lamp, lamp * 2.48, power, tint))
        # Windings of lights outside the walls, a dim outer halo without
        # the hard edge of the streets. The last points meet the spires.
        advance = (radius * 0.31 + 0.181) * span
        x += advance * rng.normal(0.0, 0.47, n)
        z += advance * rng.normal(0.0, 0.71, n)
        field = np.stack((x, self.basin.height(x, z), z), -1)
        # A steep site can push the roof well above the initial survey.
        # Seat each beacon on the actual ridgepole of its own building.
        field[center] = buildings.data.reshape(-1, 9, 9)[center, 8, :3]
        self.lights.append(lanterns(field, lamp * 0.811, lamp * 2.09, power * 0.54, tint))
        jj, ii = np.rint(self.coordinates(x, z)).astype("i").T
        np.add.at(self.warm, (ii, jj), power * 0.36)
        return buildings

    def scatter(self, s):
        from monument.geometry import join

        self.arteries()
        towers = self.towns()
        self.basin.heat = 1.34 * cv2.GaussianBlur(
            self.warm, (0, 0), 1.74
        ) + 1.14 * cv2.GaussianBlur(self.warm, (0, 0), 6.31)
        s.add(join(*self.drawings), surf=mat("854126", 0.0, 0.691, 0.0, 0.0, 572))
        s.add(join(*self.lights), surf=mat("f7c972", 0.0, 0.68, 0.0, 0.0, 573))
        s.add(towers, surf=mat("977d6c", 0.0, 0.67, 0.0, 0.0, 574))


def treeline(basin, land):
    """Sparse subalpine spruce woods on the last dark ridges.

    Groves vary in aspect and follow the contours. A small bed of shade
    beneath the needles helps the trees remain legible on a wide gate.
    """
    rng = np.random.default_rng(41309)
    n = 413
    root = np.exp(rng.uniform(np.log(42.0), np.log(324.0), n))
    offset = rng.uniform(-0.731, 0.751, n)
    radius = rng.uniform(0.016, 0.079, n)
    turn = rng.uniform(-np.pi, np.pi, n)
    a, c = rng.normal(size=(2, 311, n))
    along = (a + 0.34 * np.sin(c * 4.31)) * radius
    across = (0.57 * c + 0.23 * np.sin(a * 2.7)) * radius
    x = (root * (1.0 + along * np.cos(turn) - across * np.sin(turn))).ravel() - 8.0
    u = (offset + along * np.sin(turn) + across * np.cos(turn)).ravel()
    i = np.clip(np.searchsorted(basin.x, x), 0, len(basin.x) - 1)
    j = np.clip(np.searchsorted(basin.u, u), 0, len(basin.u) - 1)
    slope = basin.normal[i, j, 1]
    y = basin.y[i, j]
    # The shoulders receive the morning light. Leave steep granite, the
    # lanes and low ground beneath the cloud lid alone.
    threshold = grad(0.51, 0.937, slope) * grad(-41.0, -26.0, y) * grad(18.0, -7.0, y)
    threshold *= grad(0.171, 0.021, basin.heat[i, j])
    keep = (rng.random(len(x)) < threshold) & (x > 31.0) & (x < 331.0) & (np.abs(u) < 0.807)
    select = np.flatnonzero(keep)[:15800]
    i, j = i[select], j[select]
    x = x[select]
    z = u[select] * (x + 8.0)
    y = basin.height(x, z)
    field = land.data.reshape(*basin.y.shape, 9)
    shadow = np.zeros_like(basin.y)
    np.add.at(shadow, (i, j), 1.0)
    shadow = cv2.GaussianBlur(shadow, (0, 0), 1.71)
    field[:, :, 8] *= 1.0 - 0.47 * grad(0.01, 0.53, shadow)
    n = len(x)
    height = (x + 8.0) * rng.lognormal(-5.347, 0.374, n)
    radius = height * rng.uniform(0.123, 0.267, n)
    twist = rng.uniform(-np.pi, np.pi, n)
    # Three concentric whorls. Roots are buried, the tallest shoots lean
    # along the prevailing wind. Break up both silhouette and tree line.
    stacks = v([-0.19, 0.214, 0.491])
    tips = v([0.476, 0.741, 1.0])
    wind = rng.uniform(-0.07, 0.23, n)[:, None, None]
    azimuth = (
        twist[:, None, None]
        + np.arange(3)[None, :, None] * 0.617
        + v([0.0, 1.571, 3.142, 4.713, 0.0])[None, None, :]
    )
    span = (
        radius[:, None, None]
        * v([1.0, 0.817, 0.537])[None, :, None]
        * v([1.0, 0.941, 1.0, 0.83, 0.0])
    )
    t = np.concatenate((stacks[:, None] + v([0.0, 0.071, -0.059, 0.063]), tips[:, None]), axis=1)
    levels = height[:, None, None] * t[None]
    xx = x[:, None, None] + span * np.cos(azimuth) + wind * levels
    yy = y[:, None, None] + levels
    zz = z[:, None, None] + span * np.sin(azimuth) + 0.036 * levels
    positions = np.stack((xx, yy, zz), -1)
    faces = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    tri = 5 * np.arange(3 * n)[:, None, None] + faces[None]
    st = np.stack(np.broadcast_arrays(t[None], rng.random(n)[:, None, None]), -1)
    light = np.broadcast_to(field[i, j, 6, None, None], xx.shape)
    return Shape(positions, tri, uv=st, ambient=light)


def horizon(s):
    from monument.geometry import join

    heights = Basin(s.small)
    Ways(heights).scatter(s)
    land = heights.mesh()
    s.add(treeline(heights, land), surf=mat("273d43", 0.0, 0.87, 0.0, 0.0, 576))
    s.add(
        join(land, heights.flank(land), heights.headland(land)),
        surf=mat("34455a", 0.0, 0.77, 0.0, 0.0, 571),
    )
    s.add(court(heights), surf=mat("aa8951", 0.0, 0.58, 0.0, 0.0, 575))
