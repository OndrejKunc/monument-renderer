"""Actors in the second plane.

A cached mesh is authored in a metre-scale, Z-forward bind pose. Vertex
channels carry the joint and influence of the robe, arms and head. The
GPU articulates a whole column in the colour, depth and shadow passes.
Only the actors nearest the traveller need the full cut of each garment.
"""

from collections import defaultdict
from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import (
    Shape,
    ball,
    cube,
    drum,
    join,
    mat,
    ribbon,
    rim,
    surface,
)
from monument.space import I, S, T, X, Y, Z, bar, unit, v

from history_craft import date_leaf, road_frond, taper

# Flags have their own wind solve. Here a joint carries both the gesturing
# forearm and its prop, so a branch never leaves the palm that holds it.
TORSO, HEAD, LEFT, RIGHT, LEG_L, LEG_R, HEM, TAIL, BOUGH = range(9)
ROLES = {"city": 1, "guard": 2, "soldier": 3, "hauler": 4, "cutter": 5}
SKIN, HAIR, TEXTILE, HIDE, METAL, GLAZE, GREEN, EYE = range(8)
# Palette, then the channels used by patina and fibre shaders.
SWATCHES = {
    "skin": (SKIN, "b1704b a66440 965333 76412b 9e613f 835237 b78361"),
    "hair": (HAIR, "1d1615 3c3028 291a11 4b3726 38231c"),
    "elder": (HAIR, "65564a 948270 867665"),
    "eye": (EYE, "32251b 3a3023"),
    "linen": (TEXTILE, "ead6ae d4bd91 e4cfac c7a173 d8b387"),
    "ochre": (TEXTILE, "bb7e3e c5824a a8652f 96522b"),
    "robe": (TEXTILE, "985730 c1a16e 6e422f d6b977 7f8674 b17042 687478 a65c44 36595d"),
    "shawl": (TEXTILE, "933622 b46936 426860 314656 6c2919 93675b 804231 b99865 a24023"),
    "veil": (TEXTILE, "ad864c 8c5a43 cfad78 693524 9f7c59 4b7073"),
    "cream": (TEXTILE, "ecdcc0 e6d8b8 d6bb91 e6cc9f"),
    "navy": (TEXTILE, "1b2b42 253043 304057 243a50 243955 202e45"),
    "cloak": (TEXTILE, "383f4c 564f41 514845 58463d 363b41 505057 3c4753"),
    "felt": (TEXTILE, "211e23 1b2029 282833 221f24"),
    "scarlet": (TEXTILE, "ba3526 9c211a bb3c1f 942616"),
    "wine": (TEXTILE, "781d1b 942315 762919 5a2020 80271b"),
    "fur": (HAIR, "4b3930 594338 6b5c51"),
    "band": (HIDE, "62442d 462b1f 543628"),
    "hide": (HIDE, "34211b 271b19 432b23 342720"),
    "lacing": (HIDE, "9a7648 856541 b57d4a"),
    "shaft": (HIDE, "553220 6e4025 6e452b"),
    "iron": (METAL, "544e47 594938 414043 4b4034"),
    "bright": (METAL, "b8b1a0 bbb9ae a89b89 b8b6a8"),
    "bronze": (METAL, "92805b 8b714f 967c4f 877453"),
    "brass": (METAL, "daa24b be8036 ca9647 e5ac49"),
    "lacquer": (GLAZE, "432b28 361e19 553324 302220"),
    "leaves": (GREEN, "637c35 778b46 709139 86a857"),
    "leaf_tip": (GREEN, "7e9141 99a854 7b9d47"),
}


def saturation(x):
    return np.clip(x, 0.0, 1.0)


def ease(a, b, q):
    f = saturation((q - a) / (b - a))
    return f * f * (3.0 - 2.0 * f)


@lru_cache(maxsize=8)
def bust(woman, lod):
    """Vertex-cluster decimation of the same CC0 facial volume as the traveller.
    Use about twice the sampling density across the eye and nose profile.
    No clothes, identity or expressive motion are taken from the lead actor.
    """
    from walker_mesh import anatomy

    source = anatomy(woman)
    p = source.data[:, :3]
    height = 1.53321 if woman else 1.57371
    lead = 0.1202 if woman else 0.12182
    offset = v((lead, height, 0.0))
    # Bound the patch below the throat, before the upper arms.
    subset = (p[:, 1] > height - 0.203) & (abs(p[:, 2]) < 0.121)
    tri = source.indices[subset[source.indices].all(axis=1)]
    active, inv = np.unique(tri.ravel(), return_inverse=True)
    loc = (p[active] - offset)[:, [2, 1, 0]]
    loc[:, 0] *= -1.0
    step = (0.0161, 0.027, 0.039)[lod]
    cells = np.floor((loc + v((0.317, 1.42, 0.451))) / step + 0.5).astype("i")
    fine = (loc[:, 2] > -0.031) & (abs(loc[:, 1] + 0.023) < 0.086) & (abs(loc[:, 0]) < 0.069)
    cells[fine] = np.floor((loc[fine] + v((0.317, 1.42, 0.451))) / (step * 0.607) + 0.5).astype("i")
    key = cells[:, 0] + cells[:, 1] * 512 + cells[:, 2] * 512**2 + fine * 512**3
    _, labels = np.unique(key, return_inverse=True)
    weights = np.bincount(labels)

    def average(data):
        return np.column_stack([np.bincount(labels, weights=d) / weights for d in data.T])

    pts = average(loc) + v((0.0, 1.59, 0.099))
    normals = average(source.data[active, 3:6][:, [2, 1, 0]]) * v([[-1.0, 1.0, 1.0]])
    shade = average(source.data[active, 8:9])[:, 0]
    indices = labels[inv].reshape(-1, 3)
    valid = np.all(indices != np.roll(indices, 1, axis=1), axis=1)
    reduced = indices[valid]
    _, first = np.unique(np.sort(reduced, axis=1), axis=0, return_index=True)
    return Shape(pts, reduced[first], unit(normals), ambient=np.clip(shade, 0.27, 1.0))


def wrapped_rings(path, rx, n=12, rz=None, ripple=0.0, phase=0.0, flare=0.0):
    """Loft oval sections perpendicular to a bent centre line. A moving normal
    frame preserves the outside of an elbow through the turn of a sleeve.
    """
    p = v(path)
    tangent = unit(np.gradient(p, axis=0))
    u = v((0.0, 0.0, 1.0)) if abs(tangent[0, 2]) < 0.78 else v((1.0, 0.0, 0.0))
    axes = []
    for axis in tangent:
        u = unit(u - axis * np.dot(axis, u))
        axes.append(u)
    axis_z = v(axes)
    axis_x = np.cross(tangent, axis_z)
    a = np.arange(n) * tau / n
    t = np.linspace(0.0, 1.0, len(path))[:, None]
    fold = np.cos(a * (max(2, n // 3)) + 1.878 * t + phase)
    wave = (
        1.0
        + ripple * fold * (0.52 + 0.48 * np.sin(t * 5.61 + phase))
        + 0.023 * np.cos(2.71 * a - 3.1 * t)
    )
    width = v(rx)[:, None] * wave
    depth = v(rx if rz is None else rz)[:, None] * wave
    q = (
        axis_x[:, None, :] * (width * np.sin(a))[:, :, None]
        + axis_z[:, None, :] * (depth * np.cos(a))[:, :, None]
    )
    q += p[:, None, :]
    if flare:
        q += tangent[:, None, :] * (flare * np.sin(a * 4.82 - 0.41 * t + phase) * t**3)[:, :, None]
    mesh = surface(q[:, :, 0], q[:, :, 1], q[:, :, 2], closed=True)
    mesh.data[:, 8] = (0.905 + 0.081 * fold).ravel()
    return mesh


def elbow_tube(a, b, c, radii, n, cloth, seed):
    a, b, c = v(a), v(b), v(c)
    # Insert skinning rings at the two cloth compression lines.
    u = np.array(
        [
            0.0,
            0.021,
            0.18,
            0.31,
            0.424,
            0.469,
            0.493,
            0.528,
            0.611,
            0.746,
            0.83,
            0.872,
            0.93,
            0.97,
            1.0,
        ]
    )
    if n < 9:
        u = u[[0, 2, 4, 6, 8, 9, 12, 14]]
    elbow = 0.45
    l = np.clip(u / elbow, 0.0, 1.0)[:, None]
    r = np.clip((u - elbow) / (1.0 - elbow), 0.0, 1.0)[:, None]
    p = a + l * (b - a) + r * (c - b)
    p[1:-1] = 0.196 * p[:-2] + 0.608 * p[1:-1] + 0.196 * p[2:]
    if cloth:
        shape = np.interp(
            u,
            [0.0, 0.21, 0.37, 0.45, 0.51, 0.574, 0.732, 0.826, 0.914, 0.94, 0.98, 1.0],
            [1.0, 1.017, 0.91, 0.945, 1.088, 0.962, 1.022, 1.181, 0.932, 0.981, 1.01, 0.789],
        )
    else:
        shape = np.interp(
            u,
            [0.0, 0.114, 0.33, 0.447, 0.541, 0.699, 0.98, 1.0],
            [0.91, 1.047, 0.851, 0.84, 1.09, 1.036, 0.761, 0.83],
        )
    width = shape * np.interp(u, [0.0, 0.41, 0.63, 1.0], radii)
    return wrapped_rings(
        p, width, n, rz=width * 0.968, ripple=0.146 if cloth else 0.023, phase=seed
    )


def robe(sections, n, folds=0.0, phase=0.0):
    """Sections are (y, half-width, depth, forward, grouping)."""
    height, rx, rz, z0, gain = v(sections).T[:, :, None]
    a = np.arange(n) * tau / n
    count = max(4, n // 4)
    t = height + phase * 0.11
    front = np.maximum(0.0, -np.sin(a))
    wrap = (
        1.0
        + folds
        * gain
        * (
            0.81 * np.cos(count * a + 2.7 * t + 0.33 * np.sin(t * 2.41 + a * 3.0))
            + 0.37 * np.sin((count + 2) * a - 3.87 * t + phase)
        )
        + 0.034 * np.sin(3.0 * a - 0.79 * t)
    )
    x = rx * wrap * np.cos(a)
    z = z0 - rz * wrap * np.sin(a)
    sag = 0.017 * gain * np.sin(3.0 * a + 1.94 * t + phase) + 0.011 * gain * np.cos(
        7.0 * a - 3.17 * t
    )
    y = height + sag - 0.018 * gain * front
    mesh = surface(x, y, z, closed=True)
    mesh.data[:, 8] = np.clip(
        0.913
        + (wrap.ravel() - 1.0) * 0.87
        - 0.164 * gain.repeat(n, 1).ravel() * (height.repeat(n, 1).ravel() < 0.26),
        0.45,
        1.0,
    )
    return mesh


class Player:
    def __init__(self, role, pose, lod):
        self.role, self.pose, self.lod = role, pose, lod
        self.close = lod == 0
        self.mid = lod == 1
        self.body = defaultdict(list)
        self.woman = role == "city" and pose in (1, 4, 6, 9, 10)
        self.elder = role == "city" and pose in (0, 7)
        self.kneeling = role == "city" and pose in (10, 11)
        self.n = (16, 9, 6)[lod]
        self.low = (8, 6, 4)[lod]
        self.fine = (29, 13, 7)[lod]
        self.hair = "elder" if self.elder else "hair"
        self.phase = 0.73 * pose

    def put(self, dye, mesh, m=I, joint=TORSO, weight=1.0):
        part = mesh.place(m)
        part.data[:, 6] = joint
        part.data[:, 7] = weight
        self.body[dye].append(part)

    def oval(self, dye, p, dims, rot=I, joint=TORSO, n=None):
        k = n or self.low
        self.put(dye, ball(k, max(3, k // 2)), T(p) @ rot @ S(dims), joint)

    def box(self, dye, p, dims, rot=I, joint=TORSO):
        self.put(dye, cube(0), T(p) @ rot @ S(dims), joint)

    def rod(self, dye, a, b, r, joint=TORSO, n=5):
        self.put(dye, drum(n, 0), bar(a, b, r), joint)

    def cord(self, dye, path, r, joint=TORSO, n=5):
        self.put(dye, ribbon(path, r, n), I, joint)

    def ring(self, dye, p, r, w, rot=I, joint=TORSO, n=14):
        self.put(dye, rim(w, n, 4), T(p) @ rot @ S(r), joint)

    def band(self, dye, points, width, depth, joint=TORSO):
        # A strip with thickness and visible folded edges, along a polyline.
        self.put(
            dye, wrapped_rings(points, [width] * len(points), 6, rz=[depth] * len(points)), I, joint
        )

    def head(self):
        if self.close:
            # Morph the cheek and jaw proportions slightly within the headwear.
            model = bust(self.woman, 0)
            skin = model.place(
                T(y=1.59)
                @ S(
                    0.933 + 0.127 * sin(1.47 * self.pose),
                    0.934 + 0.103 * cos(2.77 * self.pose),
                    0.97 + 0.072 * sin(self.phase),
                )
                @ T(y=-1.59)
            )
            self.put("skin", skin, I, HEAD, ease(1.401, 1.532, skin.data[:, 1]))
        else:
            self.oval("skin", (0.0, 1.567, 0.007), (0.094, 0.131, 0.104), X(0.037), HEAD, self.n)
            self.oval("skin", (0.0, 1.564, 0.103), (0.019, 0.032, 0.027), X(0.26), HEAD)
        self.oval("skin", (0.0, 1.451, -0.014), (0.074, 0.109, 0.081), I, HEAD)
        if self.close:
            for sign in (-1, 1):
                x = 0.031 * sign * (0.933 + 0.127 * sin(1.47 * self.pose))
                # Dark lashes and a small recessed iris. The eye is a few pixels
                # across even in the leading row. Avoid bright white eye dots.
                self.oval(
                    "eye", (x, 1.589, 0.108), (0.011, 0.0059, 0.006), Z(sign * 0.071), HEAD, 6
                )
                self.cord(
                    self.hair,
                    [
                        (x * 0.42, 1.607, 0.113),
                        (x, 1.612, 0.111),
                        (x * 1.61, 1.61, 0.099),
                        (x * 1.79, 1.604, 0.091),
                    ],
                    [0.0027, 0.005, 0.004, 0.001],
                    HEAD,
                    4,
                )
            self.cord(
                "band",
                [(-0.022, 1.522, 0.106), (0.0, 1.519, 0.116), (0.021, 1.522, 0.106)],
                [0.001, 0.0027, 0.001],
                HEAD,
                3,
            )
        if not self.woman and (self.pose % 3 != 2 or self.kneeling):
            # Short moustache and a forked chin with a gathered silhouette.
            depth = 0.034 if self.role in ("guard", "soldier") else 0.073
            for sign in (-1, 1):
                self.cord(
                    self.hair,
                    [
                        (0.052 * sign, 1.556, 0.042),
                        (0.038 * sign, 1.512, 0.071),
                        (0.022 * sign, 1.467, 0.088),
                        (0.006 * sign, 1.463 - depth, 0.094),
                    ],
                    [0.014, 0.031, 0.034, 0.006],
                    HEAD,
                    7 if self.close else 5,
                )
                self.cord(
                    self.hair,
                    [
                        (0.0, 1.539, 0.112),
                        (0.018 * sign, 1.536, 0.113),
                        (0.037 * sign, 1.518, 0.103),
                    ],
                    [0.004, 0.011, 0.003],
                    HEAD,
                    5,
                )
            if self.close:
                for i in range(-4, 5):
                    a = i / 4.0
                    p = (0.041 * a, 1.491, 0.104 - 0.041 * a * a)
                    end = (0.026 * a - 0.006, 1.444 - depth + 0.033 * a * a, 0.107 - 0.026 * a * a)
                    self.cord(self.hair, [p, end], [0.009, 0.003], HEAD, 4)
        if self.role == "city" or self.role == "cutter" or self.role == "hauler":
            self.headcloth()
        elif self.role == "guard":
            self.helmet()
        else:
            self.shako()

    def curls(self):
        rng = np.random.default_rng(625 + self.pose)
        receding = self.elder
        y = 1.647 if receding else 1.663
        self.oval(self.hair, (0.0, y, -0.031), (0.106, 0.078, 0.092), X(-0.051), HEAD, self.n)
        self.oval(self.hair, (0.0, 1.578, -0.089), (0.087, 0.091, 0.069), X(-0.181), HEAD, self.low)
        count = 23 if self.close else 8
        for i in range(count):
            u = (0.293 if receding else 0.126) + rng.uniform(0.0, 1.0) * 0.713
            a = tau * u
            h = rng.uniform(-0.061, 0.018)
            center = (0.093 * sin(a), y + h, 0.103 * cos(a) - 0.011)
            self.oval(self.hair, center, (0.023, 0.041, 0.028), Y(a) @ X(-0.357), HEAD, 5)
        if self.woman:
            self.oval("hair", (0.0, 1.623, -0.153), (0.091, 0.077, 0.081), X(-0.426), HEAD, self.n)
            self.ring(
                "lacing",
                (0.0, 1.644, -0.149),
                (0.091, 0.093, 0.083),
                0.081,
                X(-0.439),
                HEAD,
                self.n,
            )
            for side in (-1, 1):
                points = [
                    (0.074 * side, 1.59, -0.119),
                    (0.122 * side, 1.489, -0.046),
                    (0.133 * side, 1.401, 0.092),
                    (0.107 * side, 1.278, 0.147),
                ]
                self.cord("hair", points, [0.017, 0.026, 0.023, 0.009], HEAD, 6)
                self.oval("brass", (0.102 * side, 1.531, -0.017), (0.007, 0.017, 0.007), I, HEAD, 5)
        if self.pose in (2, 6):
            self.ring(
                "linen" if self.pose == 2 else "shawl",
                (0.0, 1.646, -0.003),
                (0.118, 0.132, 0.132),
                0.113,
                Z(0.066) @ X(-0.153),
                HEAD,
                self.n,
            )

    def headcloth(self):
        # A mantle framing an open face. The opening broadens below the jaw.
        pose = self.pose
        dye = "linen" if self.role in ("hauler", "cutter") or pose % 3 == 2 else "veil"
        if self.role == "city" and pose in (0, 2, 3, 6, 12):
            self.curls()
            return
        if self.role == "hauler" and pose % 3 == 1:
            self.oval("hair", (0.0, 1.664, -0.017), (0.11, 0.069, 0.112), X(-0.11), HEAD, self.n)
            self.band(
                "linen",
                [
                    (-0.107, 1.63, 0.011),
                    (-0.081, 1.639, 0.082),
                    (0.0, 1.64, 0.124),
                    (0.091, 1.631, 0.074),
                    (0.106, 1.626, 0.016),
                ],
                0.017,
                0.009,
                HEAD,
            )
            return
        hooded = self.role == "city" and (self.woman or pose in (5, 7, 8, 11))
        if self.woman and pose in (1, 9):
            dye = "cream"
        self.oval(dye, (0.0, 1.674, -0.014), (0.116, 0.063, 0.133), Z(-0.071), HEAD, self.n)
        if hooded:
            a = np.linspace(0.681, 2 * pi - 0.681, 29 if self.close else 13)
            levels = (1.288, 1.334, 1.392, 1.48, 1.531, 1.6, 1.678, 1.722, 1.742)
            t = np.linspace(0.0, 1.0, len(levels))[:, None]
            f = np.array([0.237, 0.219, 0.153, 0.136, 0.128, 0.128, 0.134, 0.097, 0.012])[:, None]
            distance = np.array([0.176, 0.176, 0.153, 0.14, 0.132, 0.137, 0.157, 0.12, 0.038])[
                :, None
            ]
            phase = a + (1.0 - t) * (0.073 * sin(self.phase) + 0.027 * np.sin(a * 7.0 + t * 7.113))
            pleat = 1.0 + (0.071 - 0.03 * t) * np.sin(9.0 * a - 4.81 * t + self.phase)
            y = v(levels)[:, None] - 0.047 * np.sin(4.0 * a + 1.713 * t) * (1.0 - t) ** 3
            x = f * pleat * np.sin(phase)
            z = distance * pleat * np.cos(phase) - 0.026 + 0.054 * np.cos(phase) ** 2
            hood = surface(x, y, z)
            self.put(dye, hood, I, HEAD, ease(1.302, 1.6, hood.data[:, 1]))
            if self.close:
                hem = np.stack((x, y, z), axis=-1)[:, [0, -1]]
                for line in hem.transpose(1, 0, 2):
                    self.cord("cream", line, 0.007, HEAD, 5)
        if self.woman:
            self.cord(
                dye,
                [
                    (-0.093, 1.564, 0.081),
                    (-0.088, 1.643, 0.092),
                    (-0.019, 1.684, 0.106),
                    (0.068, 1.651, 0.097),
                    (0.099, 1.53, 0.087),
                ],
                [0.017, 0.019, 0.016, 0.018, 0.012],
                HEAD,
                6,
            )
            if self.close:
                for side in (-1, 1):
                    self.oval(
                        "brass", (0.102 * side, 1.531, -0.017), (0.008, 0.023, 0.008), I, HEAD, 6
                    )
            return
        count = 1 if not self.close else 3 if pose % 3 == 0 else 2
        for k in range(count):
            t = 0.11 * sin(0.3 + 1.61 * k + self.phase)
            self.ring(
                "cream" if k == 1 else dye,
                (0.0, 1.647 + 0.032 * k, -0.004),
                (0.121, 0.133, 0.137),
                0.153 - 0.013 * k,
                Z(t) @ X(-0.062 * k),
                HEAD,
                self.n,
            )
        if self.role == "city" and not self.woman and pose % 2 == 0:
            self.ring(
                "band", (0.0, 1.647, 0.0), (0.127, 0.131, 0.141), 0.054, Z(0.047), HEAD, self.n
            )

    def helmet(self):
        self.oval("lacquer", (0.0, 1.674, -0.019), (0.108, 0.109, 0.131), X(0.041), HEAD, self.n)
        self.ring("bronze", (0.0, 1.64, 0.0), (0.122, 0.091, 0.143), 0.087, X(0.024), HEAD, self.n)
        self.oval("hair", (0.0, 1.804, -0.019), (0.047, 0.079, 0.047), X(-0.221), HEAD)
        self.ring("brass", (0.0, 1.784, -0.024), (0.046, 0.044, 0.048), 0.131, I, HEAD, self.low)
        for sign in (-1, 1):
            self.oval(
                "iron", (0.094 * sign, 1.54, -0.023), (0.027, 0.121, 0.092), Z(sign * 0.219), HEAD
            )
            if self.close:
                self.cord(
                    "bronze",
                    [
                        (sign * 0.066, 1.732, 0.041),
                        (sign * 0.089, 1.66, 0.073),
                        (sign * 0.092, 1.586, 0.046),
                        (sign * 0.111, 1.476, 0.023),
                    ],
                    0.006,
                    HEAD,
                    5,
                )
        if self.pose % 3 == 1:
            self.cord(
                "scarlet",
                [(0.0, 1.812, -0.076), (0.0, 1.879, -0.188), (0.017, 1.72, -0.34)],
                [0.031, 0.041, 0.013],
                HEAD,
                6,
            )

    def shako(self):
        if self.pose in (2, 7):
            # A fur cap pulled low over the ears. Ice gathers around the rim.
            self.oval("fur", (0.0, 1.694, -0.017), (0.142, 0.147, 0.147), X(-0.109), HEAD, self.n)
            self.ring(
                "fur", (0.0, 1.661, -0.012), (0.136, 0.161, 0.143), 0.199, X(0.097), HEAD, self.n
            )
            self.oval("felt", (0.0, 1.777, -0.017), (0.118, 0.054, 0.121), X(-0.109), HEAD, self.n)
            for side in (-1, 1):
                self.oval(
                    "fur",
                    (0.111 * side, 1.565, 0.0),
                    (0.033, 0.103, 0.071),
                    X(-0.079),
                    HEAD,
                    self.low,
                )
            self.oval("brass", (0.0, 1.691, 0.136), (0.023, 0.026, 0.014), I, HEAD, 7)
            return
        if self.pose in (3, 5):
            self.oval("felt", (0.0, 1.686, -0.047), (0.117, 0.089, 0.147), X(0.253), HEAD, self.n)
            self.ring(
                "scarlet", (0.0, 1.647, 0.0), (0.111, 0.091, 0.119), 0.13, Z(0.084), HEAD, self.n
            )
            self.oval("scarlet", (0.0, 1.699, -0.193), (0.041, 0.043, 0.039), I, HEAD, self.low)
            for side in (-1, 1):
                self.oval(
                    "hair",
                    (0.077 * side, 1.579, -0.057),
                    (0.039, 0.091, 0.094),
                    Z(-0.046 * side),
                    HEAD,
                    self.low,
                )
            return
        flare = 0.977 if self.pose % 2 else 1.103
        self.put(
            "felt",
            taper(0.891, flare, self.n),
            T(0.0, 1.741, -0.017) @ X(-0.071) @ S(0.128, 0.253, 0.131),
            HEAD,
        )
        self.oval("hide", (0.0, 1.627, 0.093), (0.114, 0.012, 0.099), X(0.173), HEAD)
        self.ring(
            "lacing", (0.0, 1.852, -0.022), (0.134, 0.137, 0.14), 0.049, X(-0.071), HEAD, self.n
        )
        self.box("brass", (0.0, 1.724, 0.112), (0.057, 0.066, 0.013), Z(0.76), HEAD)
        self.oval(
            "scarlet" if self.pose % 2 else "fur",
            (-0.067, 1.937, 0.021),
            (0.044, 0.109, 0.048),
            Z(0.19),
            HEAD,
        )
        if self.close:
            for side in (-1, 1):
                self.cord(
                    "band",
                    [(0.11 * side, 1.634, 0.074), (0.083 * side, 1.527, 0.09), (0.0, 1.477, 0.084)],
                    [0.008, 0.011, 0.007],
                    HEAD,
                    5,
                )
                self.cord(
                    "brass",
                    [
                        (0.103 * side, 1.81, 0.079),
                        (0.052 * side, 1.786, 0.107),
                        (0.0, 1.783, 0.127),
                    ],
                    0.005,
                    HEAD,
                    4,
                )
            self.ring(
                "brass", (0.0, 1.796, 0.118), (0.021, 0.017, 0.024), 0.186, X(pi / 2), HEAD, 10
            )

    def torso(self):
        if self.role in ("city", "cutter"):
            self.tunic()
        elif self.role == "hauler":
            self.quarry()
        elif self.role == "guard":
            self.cuirass()
        else:
            self.greatcoat()

    def sash(self, dye, side):
        # The extra turn around the shoulder is visible when viewed obliquely.
        p = v(
            [
                [-0.152, 1.328, -0.112],
                [-0.16, 1.425, -0.041],
                [-0.159, 1.443, 0.067],
                [-0.117, 1.379, 0.134],
                [-0.091, 1.291, 0.164],
                [-0.031, 1.182, 0.16],
                [0.04, 1.121, 0.167],
                [0.139, 1.013, 0.126],
                [0.174, 0.911, 0.084],
                [0.167, 0.784, 0.094],
                [0.14, 0.614, 0.139],
                [0.156, 0.416, 0.163],
            ]
        )
        p[:, 0] *= side
        a = np.linspace(-1.0, 1.0, 9 if self.close else 5)
        extent = np.linspace(0.0, 1.0, len(p))[:, None]
        spread = (0.051 + 0.047 * extent) * a
        x = p[:, 0, None] + spread * 0.787
        y = p[:, 1, None] + spread * (0.43 + 0.263 * np.sin(4.3 * extent)) * side
        z = (
            p[:, 2, None]
            + 0.023 * np.cos(6.911 * a + 0.781 * extent)
            + 0.016 * np.sin(13.0 * a + 1.141 * extent)
        )
        panel = surface(x, y, z)
        self.put(dye, panel, I, HEM, 0.617)
        if self.close:
            for i in (0, -1):
                self.cord("cream", np.column_stack((x[:, i], y[:, i], z[:, i])), 0.004, HEM, 4)

    def tunic(self):
        sections = [
            (0.083, 0.247, 0.189, 0.011, 1.13),
            (0.103, 0.251, 0.188, 0.009, 1.08),
            (0.176, 0.239, 0.181, 0.009, 1.12),
            (0.312, 0.226, 0.173, 0.005, 1.0),
            (0.529, 0.214, 0.164, 0.0, 0.87),
            (0.741, 0.211, 0.157, 0.0, 0.94),
            (0.838, 0.192, 0.149, 0.011, 0.97),
            (0.919, 0.177, 0.147, 0.019, 0.73),
            (0.991, 0.165, 0.132, 0.009, 0.64),
            (1.047, 0.186, 0.133, 0.003, 1.07),
            (1.092, 0.179, 0.137, 0.003, 0.76),
            (1.217, 0.197, 0.143, 0.0, 0.63),
            (1.341, 0.224, 0.141, 0.0, 0.526),
            (1.397, 0.222, 0.12, -0.009, 0.57),
            (1.451, 0.114, 0.091, -0.019, 0.31),
            (1.463, 0.071, 0.061, -0.017, 0.19),
        ]
        if self.role == "cutter":
            sections = sections[4:]
        if self.kneeling:
            # The robe lies over both shins in a bell, then follows the folds of
            # the seated hip. The actor is lowered into the pose at placement.
            sections = [
                (0.508, 0.306, 0.443, 0.026, 1.14),
                (0.527, 0.331, 0.462, 0.026, 1.12),
                (0.599, 0.289, 0.422, 0.041, 1.01),
                (0.661, 0.26, 0.346, 0.083, 0.891),
                (0.726, 0.243, 0.279, 0.124, 0.74),
                (0.798, 0.219, 0.213, 0.066, 0.839),
            ] + sections[6:]
        dye = "robe" if self.role == "city" else "linen"
        if self.role == "city":
            width = 0.976 + 0.041 * sin(self.phase + 0.361)
            sections = [(y, w * width, d, l, t) for y, w, d, l, t in sections]
        self.put(
            dye,
            robe(sections, self.fine, 0.121, self.phase),
            I,
            HEM,
            0.341 if self.kneeling else 1.0,
        )
        if self.close and self.role == "city":
            hem = [
                (0.097, 0.255 * width, 0.194, 0.009, 1.113),
                (0.121, 0.251 * width, 0.193, 0.009, 1.107),
            ]
            if self.kneeling:
                hem = [(0.518, 0.325, 0.459, 0.026, 1.13), (0.543, 0.327, 0.461, 0.026, 1.113)]
            self.put(
                "cream" if self.pose % 2 else "shawl",
                robe(hem, self.fine, 0.121, self.phase),
                I,
                HEM,
                0.391,
            )
        if self.role != "city" or self.pose in (1, 2, 5, 7, 9):
            self.sash("shawl", 1 if self.pose % 2 else -1)
        if self.role == "city":
            # A second drape, hanging under its own weight down the back.
            a = np.linspace(0.17, pi - 0.17, 19 if self.close else 11)
            t = np.linspace(0.0, 1.0, 14 if self.close else 7)[:, None]
            x = (0.257 - 0.066 * t) * np.cos(a)
            y = (
                1.417
                - 0.163 * np.sin(a) * (1.0 - t)
                + t * (-(0.682 if self.kneeling else 0.924) + 0.173 * np.cos(a))
            )
            z = -0.174 * np.sin(a) - 0.053 - 0.046 * t + 0.027 * np.cos(11.0 * a + 4.112 * t)
            cape = surface(x, y, z)
            self.put("shawl", cape, I, TAIL)
        self.girdle("band" if self.pose % 2 else "lacing", 0.976, 0.063)
        if self.role == "city":
            # Loose loop of linen catches the rim along one shoulder.
            collar = [
                (-0.153, 1.411, -0.007),
                (-0.137, 1.397, 0.086),
                (-0.086, 1.334, 0.144),
                (0.031, 1.302, 0.157),
                (0.128, 1.366, 0.122),
                (0.164, 1.414, 0.021),
                (0.094, 1.416, -0.074),
            ]
            self.cord(
                "veil" if self.woman else "shawl",
                collar,
                [0.041, 0.056, 0.042, 0.034, 0.052, 0.044, 0.036],
                TORSO,
                8,
            )
            if self.close and self.pose in (1, 4, 6, 9, 10):
                chain = [
                    (0.127 * sin(i), 1.376 - 0.178 * cos(i), 0.079 + 0.089 * cos(i))
                    for i in np.linspace(-1.48, 1.48, 19)
                ]
                self.cord("brass", chain, 0.005, TORSO, 4)
                self.oval("bronze", (0.0, 1.181, 0.171), (0.017, 0.027, 0.009), I, TORSO, 6)
        else:
            self.box("band", (0.0, 0.777, 0.147), (0.27, 0.399, 0.034), X(0.103))
            for sign in (-1, 1):
                self.band(
                    "hide",
                    [
                        (sign * 0.14, 1.404, 0.086),
                        (sign * 0.103, 1.197, 0.153),
                        (sign * 0.121, 0.934, 0.16),
                    ],
                    0.014,
                    0.009,
                )

    def girdle(self, dye, y, h):
        self.put(
            dye,
            robe(
                [
                    (y - h * 0.5, 0.19, 0.155, 0.003, 0.41),
                    (y, 0.191, 0.157, 0.001, 0.34),
                    (y + h * 0.5, 0.192, 0.154, -0.001, 0.476),
                ],
                self.n,
                0.049,
                self.phase,
            ),
        )
        self.oval("band", (0.092, 0.961, 0.151), (0.027, 0.027, 0.035))
        if self.role == "city" and self.close:
            for sign in (-1, 1):
                knot = [
                    (0.096, 0.964, 0.179),
                    (0.124 + 0.013 * sign, 0.87, 0.151),
                    (0.142 + 0.034 * sign, 0.691, 0.131),
                ]
                self.cord("lacing", knot, 0.009, HEM, 5)

    def quarry(self):
        # Short linen kilt, folded front and sleeveless woven vest.
        self.put(
            "linen",
            robe(
                [
                    (0.589, 0.219, 0.182, 0.014, 0.89),
                    (0.629, 0.224, 0.181, 0.014, 0.88),
                    (0.742, 0.216, 0.159, 0.007, 0.94),
                    (0.927, 0.176, 0.144, 0.012, 0.72),
                    (0.978, 0.169, 0.138, 0.006, 0.42),
                ],
                self.fine,
                0.119,
                self.phase,
            ),
            I,
            HEM,
        )
        self.put(
            "cream",
            robe(
                [
                    (0.938, 0.169, 0.129, 0.0, 0.88),
                    (0.993, 0.179, 0.132, 0.0, 0.63),
                    (1.129, 0.157, 0.129, -0.006, 0.39),
                    (1.214, 0.172, 0.139, 0.0, 0.33),
                    (1.321, 0.209, 0.141, 0.0, 0.41),
                    (1.381, 0.207, 0.12, 0.0, 0.27),
                    (1.43, 0.109, 0.081, -0.017, 0.331),
                ],
                self.n,
                0.076,
                self.phase,
            ),
        )
        self.girdle("band", 0.939, 0.077)
        if self.close:
            self.band(
                "ochre",
                [
                    (0.097, 1.424, -0.09),
                    (0.137, 1.419, 0.066),
                    (0.085, 1.317, 0.164),
                    (-0.044, 1.124, 0.142),
                    (-0.121, 0.961, 0.124),
                ],
                0.031,
                0.011,
            )
            self.oval("bronze", (0.017, 0.935, 0.156), (0.033, 0.023, 0.009))

    def cuirass(self):
        self.put(
            "wine",
            robe(
                [
                    (0.569, 0.241, 0.179, 0.0, 0.91),
                    (0.611, 0.236, 0.171, 0.0, 0.83),
                    (0.747, 0.211, 0.167, 0.0, 0.818),
                    (0.951, 0.174, 0.132, 0.011, 0.59),
                    (1.041, 0.171, 0.133, 0.013, 0.613),
                ],
                self.n,
                0.121,
                self.phase,
            ),
            I,
            HEM,
        )
        self.put(
            "lacquer",
            robe(
                [
                    (0.943, 0.179, 0.141, 0.0, 0.217),
                    (1.107, 0.174, 0.137, 0.0, 0.333),
                    (1.261, 0.219, 0.161, 0.0, 0.21),
                    (1.391, 0.221, 0.127, 0.0, 0.191),
                    (1.454, 0.089, 0.073, -0.03, 0.187),
                ],
                self.n,
                0.034,
                self.phase,
            ),
        )
        self.put(
            "iron",
            robe(
                [
                    (0.658, 0.226, 0.187, 0.0, 0.13),
                    (0.789, 0.214, 0.172, 0.0, 0.28),
                    (0.964, 0.187, 0.154, 0.0, 0.211),
                ],
                self.n,
                0.091,
                self.phase,
            ),
            I,
            HEM,
        )
        self.girdle("band", 0.98, 0.087)
        self.box("brass", (0.0, 0.98, 0.168), (0.069, 0.057, 0.019))
        if self.close:
            # Lamellar scales and individual bronze thread heads.
            for j, y in enumerate(
                (0.668, 0.739, 0.81, 0.881, 1.013, 1.082, 1.151, 1.22, 1.289, 1.358)
            ):
                radius = np.interp(
                    y, [0.668, 0.87, 1.08, 1.245, 1.34], [0.234, 0.217, 0.189, 0.229, 0.23]
                )
                depth = np.interp(
                    y, [0.668, 0.87, 1.08, 1.245, 1.34], [0.188, 0.181, 0.151, 0.172, 0.149]
                )
                for i in range(-4, 5):
                    a = i * 0.298 + (0.04 if j % 2 else 0.0)
                    x = radius * sin(a)
                    z = depth * cos(a)
                    self.box(
                        "lacquer" if j % 3 else "iron",
                        (x, y, z),
                        (0.066, 0.072, 0.016),
                        Y(a) @ X(-0.093),
                    )
                    if (i + j) % 3 == 0:
                        self.oval(
                            "brass", (x, y + 0.016, z + 0.014), (0.009, 0.007, 0.007), I, TORSO, 4
                        )
        for side in (-1, 1):
            self.oval("iron", (0.21 * side, 1.349, 0.0), (0.081, 0.138, 0.122), Z(0.188 * side))
            self.cord(
                "bronze",
                [
                    (0.153 * side, 1.413, 0.094),
                    (0.142 * side, 1.336, 0.143),
                    (0.111 * side, 1.138, 0.144),
                    (0.134 * side, 0.983, 0.137),
                ],
                0.009,
                TORSO,
                4,
            )
        self.ring("scarlet", (0.0, 1.433, -0.021), (0.094, 0.093, 0.076), 0.218)

    def greatcoat(self):
        tone = "cloak" if self.pose in (2, 4, 5, 7) else "navy"
        low = 0.341 if tone == "cloak" else 0.527
        self.put(
            tone,
            robe(
                [
                    (low, 0.274, 0.197, -0.024, 1.17),
                    (low + 0.043, 0.258, 0.184, -0.017, 1.13),
                    (0.632, 0.237, 0.178, -0.021, 1.041),
                    (0.807, 0.217, 0.156, -0.009, 0.74),
                    (0.974, 0.172, 0.149, 0.0, 0.477),
                    (1.071, 0.184, 0.146, 0.0, 0.664),
                    (1.223, 0.191, 0.156, 0.01, 0.531),
                    (1.369, 0.231, 0.142, 0.0, 0.387),
                    (1.411, 0.222, 0.127, -0.017, 0.371),
                    (1.466, 0.096, 0.073, -0.027, 0.149),
                ],
                self.fine,
                0.096,
                self.phase,
            ),
            I,
            HEM,
        )
        self.girdle("hide", 0.976, 0.087)
        self.box("brass", (0.0, 0.973, 0.174), (0.059, 0.051, 0.011))
        self.ring("scarlet", (0.0, 1.441, -0.017), (0.11, 0.132, 0.087), 0.173, I, TORSO, self.n)
        self.box("band", (0.0, 1.19, -0.204), (0.357, 0.438, 0.191), X(0.073))
        self.put(
            "cloak", drum(self.n, 0), T(0.0, 1.443, -0.211) @ Z(pi / 2) @ S(0.067, 0.414, 0.079)
        )
        for sign in (-1, 1):
            # Buff cross-belts or one dark leather sling, depending on company.
            if sign > 0 or self.pose % 4 != 3:
                path = [
                    (0.144 * sign, 1.41, -0.077),
                    (0.166 * sign, 1.422, 0.089),
                    (0.127 * sign, 1.374, 0.126),
                    (0.037 * sign, 1.271, 0.178),
                    (-0.053 * sign, 1.154, 0.167),
                    (-0.129 * sign, 1.019, 0.136),
                ]
                self.band("cream" if tone == "navy" else "band", path, 0.036, 0.012)
            self.oval("scarlet", (0.217 * sign, 1.399, 0.0), (0.082, 0.029, 0.123), Z(0.088 * sign))
            if self.close:
                self.band(
                    "lacing",
                    [
                        (0.124 * sign, 1.316, -0.309),
                        (0.133 * sign, 1.441, -0.284),
                        (0.129 * sign, 1.5, -0.221),
                        (0.131 * sign, 1.431, -0.145),
                    ],
                    0.019,
                    0.008,
                )
        if self.pose in (2, 4, 7):
            self.cord(
                "fur",
                [
                    (0.121, 1.413, -0.01),
                    (0.091, 1.441, 0.127),
                    (-0.01, 1.419, 0.161),
                    (-0.114, 1.423, 0.119),
                    (-0.173, 1.441, -0.017),
                ],
                0.053,
                TORSO,
                7,
            )
        if self.pose in (1, 3, 5, 7):
            self.ring(
                "cloak", (0.0, 1.467, 0.013), (0.113, 0.091, 0.126), 0.331, X(-0.104), HEAD, self.n
            )
            self.ring(
                "band", (0.0, 1.433, 0.013), (0.121, 0.099, 0.131), 0.13, X(-0.143), HEAD, self.n
            )
            self.band(
                "cloak",
                [
                    (0.082, 1.457, -0.121),
                    (0.161, 1.361, -0.166),
                    (0.186, 1.029, -0.291),
                    (0.174, 0.821, -0.396),
                ],
                0.037,
                0.019,
                TAIL,
            )
        if self.close:
            for y in (1.053, 1.139, 1.211, 1.279, 1.344):
                self.oval("brass", (0.0, y, 0.161), (0.01, 0.01, 0.006), I, TORSO, 4)

    def arm_points(self, sign):
        pose = self.pose
        a = (sign * 0.199, 1.353, 0.0)
        b = (sign * 0.244, 1.096, 0.036)
        c = (sign * 0.24, 0.881, 0.123)
        palm = (sign * 0.233, 0.817, 0.117)
        if self.role == "city":
            if (sign < 0 and pose in (1, 2, 6)) or pose == 3 or (sign > 0 and pose in (5, 8, 9)):
                lift = 0.11 * sin(0.716 * pose + sign)
                b = (sign * 0.337, 1.342 + lift, 0.17)
                c = (sign * 0.383, 1.555 + lift, 0.286)
                palm = (sign * 0.392, 1.617 + lift, 0.324)
            elif pose in (4, 7, 10):
                b = (sign * 0.217, 1.123, 0.111)
                c = (sign * 0.048, 1.197, 0.23)
                palm = (sign * 0.019, 1.247, 0.273)
            elif pose == 11:
                b = (sign * 0.234, 1.179, 0.191)
                c = (sign * 0.157, 1.067, 0.39)
                palm = (sign * 0.124, 1.04, 0.472)
            elif pose == 12 and sign > 0:
                b = (0.26, 1.278, 0.113)
                c = (0.21, 1.356, 0.337)
                palm = (0.176, 1.392, 0.408)
            elif (pose == 0 and sign > 0) or (pose == 6 and sign > 0):
                b = (sign * 0.261, 1.182, 0.171)
                c = (sign * 0.071, 1.341, 0.197)
                palm = (0.0, 1.356, 0.181)
            elif pose == 5 and sign < 0:
                b = (-0.196, 1.19, 0.166)
                c = (-0.213, 1.279, 0.374)
                palm = (-0.204, 1.274, 0.461)
        elif self.role == "cutter":
            b = (sign * 0.243, 1.173, 0.13)
            c = (sign * 0.117, 1.205 + sign * 0.137, 0.317)
            palm = (sign * 0.059, 1.262 + sign * 0.094, 0.368)
        elif self.role == "hauler":
            b = (sign * 0.073 - 0.151, 1.163, 0.126)
            c = (-0.173 + 0.014 * sign, 1.091, 0.204 - 0.074 * sign)
            palm = (-0.24, 1.091, 0.282 - 0.071 * sign)
        elif sign > 0:
            b = (0.247, 1.093, 0.073)
            c = (0.239, 1.189, 0.237)
            palm = (0.231, 1.219, 0.296)
        elif self.role == "guard":
            b = (-0.237, 1.093, 0.031)
            c = (-0.239, 1.001, 0.236)
            palm = (-0.237, 0.974, 0.292)
        elif self.pose in (2, 4, 7):
            b = (-0.247, 1.173, 0.155)
            c = (-0.094, 1.337, 0.199)
            palm = (-0.041, 1.417, 0.181)
        return v(a), v(b), v(c), v(palm)

    def arms(self):
        articulated = self.role in ("guard", "soldier")
        for sign in (-1, 1):
            joint = LEFT if sign < 0 else RIGHT
            a, b, c, palm = self.arm_points(sign)
            material = {
                "city": "robe",
                "cutter": "linen",
                "soldier": "navy",
                "guard": "wine",
                "hauler": "skin",
            }[self.role]
            if self.role == "soldier" and self.pose in (2, 4, 5, 7):
                material = "cloak"
            exposed = self.role == "hauler"
            sleeves = (0.071, 0.054, 0.06, 0.041) if exposed else (0.091, 0.086, 0.084, 0.063)
            if self.role == "city":
                sleeves = (
                    (0.082, 0.071, 0.074, 0.054) if self.pose % 3 else (0.089, 0.082, 0.083, 0.061)
                )
            tube = elbow_tube(a, b, c, sleeves, self.n, not exposed, self.phase + sign)
            self.put(
                material,
                tube,
                I,
                joint,
                ease(0.0, 0.08, np.linalg.norm(tube.data[:, :3] - a, axis=1)),
            )
            if not exposed:
                cuff_color = (
                    "scarlet"
                    if self.role == "soldier"
                    else "band"
                    if self.role == "guard"
                    else "linen"
                )
                self.put(
                    cuff_color,
                    taper(1.0, 0.841, self.low),
                    bar(c + 0.179 * (b - c), c, 0.071),
                    joint,
                )
            self.oval(material, a, (sleeves[0], sleeves[0], sleeves[0]), I, joint)
            grip = "hide" if articulated else "skin"
            self.put(grip, taper(0.703, 1.0, self.low), bar(c, palm, 0.037), joint)
            self.oval(grip, palm, (0.034, 0.043, 0.039), I, joint)
            if self.close:
                direction = unit(palm - c)
                # Four fingers close around the staff. Open palms are spread.
                open_hand = self.role == "city" and self.pose in (0, 1, 3, 4, 5, 6, 7)
                for k in range(4):
                    edge = (k - 1.5) * 0.014
                    tip = palm + direction * (0.068 if open_hand else 0.034) + v([edge, 0.0, 0.012])
                    root = palm + v([0.76 * edge, 0.0, 0.0])
                    end = (
                        tip + direction * 0.019 + v([edge * 0.44, 0.0, 0.0])
                        if open_hand
                        else tip + v([-0.007 * sign, -0.033, 0.013])
                    )
                    self.cord(grip, [root, tip, end], [0.009, 0.008, 0.004], joint, 4)
                self.oval(
                    grip,
                    palm + v([-0.026 * sign, 0.011, 0.019]),
                    (0.013, 0.029, 0.016),
                    Z(sign * 0.371),
                    joint,
                    5,
                )
            if self.role == "city" and self.pose == 12 and sign > 0:
                self.put("leaf_tip", road_frond(1008), I, BOUGH)
            if self.role == "city" and self.pose == 11 and sign > 0:
                rot = Y(0.671) @ Z(0.13)
                self.put("leaves", date_leaf(4, False), T(palm) @ rot @ S(0.717), joint)
            if self.role == "city" and (
                (sign < 0 and self.pose in (1, 2, 3, 6)) or (sign > 0 and self.pose in (3, 5, 8, 9))
            ):
                rot = (
                    Z(-0.634 * sign + 0.349 * sin(self.pose * 1.873 + sign))
                    @ X(0.361)
                    @ Y(0.437 * sign)
                )
                start = palm - rot[:3, 1] * 0.121
                end = palm + rot[:3, 1] * 0.214
                self.cord("shaft", [start, palm, end], (0.008, 0.011, 0.009), joint, 5)
                hue = "leaf_tip" if self.pose in (1, 2, 9) else "leaves"
                self.put(
                    hue,
                    date_leaf(2 + self.pose % 2, not self.close),
                    T(end) @ rot @ Z(0.411) @ S(0.784 + 0.13 * sin(self.pose * 2.114)),
                    joint,
                )
            if articulated and sign > 0:
                self.weapon(palm, joint)
            if self.role == "guard" and sign < 0 and self.pose % 3 != 1:
                self.shield(palm, joint)
            if self.role == "cutter":
                if sign > 0:
                    self.rod(
                        "shaft",
                        palm + [0.0, -0.116, 0.033],
                        palm + [-0.014, 0.344, -0.091],
                        0.024,
                        joint,
                    )
                    self.box(
                        "iron",
                        palm + [-0.026, 0.291, -0.077],
                        (0.114, 0.112, 0.201),
                        X(-0.289),
                        joint,
                    )
                else:
                    self.rod(
                        "bright",
                        palm + [0.079, 0.126, -0.037],
                        palm + [-0.021, -0.079, 0.141],
                        0.012,
                        joint,
                    )

    def legs(self):
        for sign in (-1, 1):
            if self.kneeling:
                self.oval(
                    "hide", (0.14 * sign, 0.567, -0.366), (0.061, 0.049, 0.107), X(-0.422), TORSO
                )
                continue
            start = v((sign * 0.107, 0.823, -0.013))
            diff = 0.021 + 0.072 * sin(self.phase + 0.624)
            ankle = v((sign * (0.104 + 0.019 * sin(self.pose)), 0.076, sign * diff))
            knee = 0.51 * start + 0.49 * ankle + v([0.0, 0.0, 0.031])
            joint = LEG_L if sign < 0 else LEG_R
            hide = "skin" if self.role in ("city", "hauler") else "hide"
            hose = (
                "skin" if self.role == "hauler" else "cloak" if self.role == "soldier" else "felt"
            )
            if self.role == "city":
                self.put(
                    "skin",
                    taper(1.0, 0.84, self.low),
                    bar(ankle + [0.0, 0.089, 0.0], ankle, 0.043),
                    joint,
                )
            else:
                p = v([start, 0.54 * start + 0.46 * knee, knee, 0.47 * knee + 0.53 * ankle, ankle])
                r = [0.095, 0.079, 0.063, 0.071, 0.043]
                self.put(hose, wrapped_rings(p, r, self.low, ripple=0.097), I, joint)
                if self.role in ("soldier", "guard"):
                    self.put(
                        "hide",
                        taper(0.861, 1.113, self.low),
                        bar(ankle, knee + v([0.0, -0.037, 0.0]), 0.071),
                        joint,
                    )
            self.oval(hide, ankle + [0.0, -0.012, 0.037], (0.052, 0.056, 0.109), X(0.04), joint)
            self.oval(hide, ankle + [0.0, -0.033, 0.116], (0.067, 0.031, 0.081), I, joint)
            if hide == "skin":
                self.box("band", ankle + [0.0, -0.062, 0.062], (0.111, 0.027, 0.257), I, joint)
                self.cord(
                    "lacing",
                    [
                        ankle + [sign * 0.061, -0.045, 0.119],
                        ankle + [0.0, -0.003, 0.104],
                        ankle + [-sign * 0.057, -0.039, 0.091],
                    ],
                    0.009,
                    joint,
                    4,
                )

    def weapon(self, palm, joint):
        east = self.role == "guard"
        angle = 0.104 + 0.063 * sin(self.pose * 1.347)
        if not east:
            angle = (0.181, 0.374, 0.217, 0.84, 0.111, 0.573, 0.27, 0.39)[self.pose]
        direction = unit(v((0.033, 1.0, -angle)))
        top = palm + direction * (1.231 if east else 0.876)
        foot = palm - direction * (1.137 if east else 0.984)
        self.rod("shaft", foot, top, 0.016 if east else 0.022, joint, 6)
        if east:
            self.put(
                "bronze", taper(1.0, 0.021, 6), bar(top, top + direction * 0.231, 0.041), joint
            )
            self.oval("scarlet", top - direction * 0.074, (0.051, 0.131, 0.043), X(-angle), joint)
            if self.close:
                for i in range(5):
                    end = top - v([0.041 + i * 0.011, 0.216 - 0.023 * i, 0.117 - 0.043 * i])
                    self.cord("scarlet", [top - direction * 0.049, end], [0.014, 0.003], joint, 4)
        else:
            self.rod("bright", top - direction * 0.089, top + direction * 0.333, 0.011, joint)
            self.put(
                "band",
                taper(1.0, 0.617, 6),
                bar(foot, foot + direction * 0.467, 0.043, 0.071),
                joint,
            )
            if self.close:
                for dt in (0.171, 0.614, 0.786):
                    p = palm + dt * direction
                    self.rod("iron", p, p + 0.024 * direction, 0.027, joint)
                self.box("brass", palm - direction * 0.214, (0.063, 0.147, 0.056), X(-angle), joint)

    def shield(self, palm, joint):
        frame = T(palm) @ Y(-0.416) @ X(0.073)
        self.put("lacquer", drum(self.n, 0), frame @ X(pi / 2) @ S(0.284, 0.071, 0.36), joint)
        self.put("brass", ball(8, 5), frame @ T(z=0.047) @ S(0.083, 0.082, 0.054), joint)
        if self.close:
            self.put(
                "bronze",
                rim(0.027, 24, 4),
                frame @ T(z=0.031) @ X(pi / 2) @ S(0.28, 0.311, 0.359),
                joint,
            )
            for i in range(12):
                a = tau * i / 12
                self.put(
                    "brass",
                    ball(4, 3),
                    frame @ T(0.238 * cos(a), 0.302 * sin(a), 0.043) @ S(0.013),
                    joint,
                )

    def complete(self):
        self.legs()
        self.torso()
        self.arms()
        self.head()
        return tuple((dye, join(*pieces)) for dye, pieces in self.body.items())


@lru_cache(maxsize=66)
def player(role, pose, lod):
    return Player(role, pose, lod).complete()


@lru_cache(maxsize=512)
def palette(role, pose, dye):
    channel, colors = SWATCHES[dye]
    metal = (0.017, 0.036, 0.024, 0.061, 0.803, 0.291, 0.034, 0.053)[channel]
    rough = (0.681, 0.741, 0.776, 0.617, 0.369, 0.39, 0.721, 0.37)[channel]
    result = v([mat(x, metal, rough, 0.0, 0.147, 235, ROLES[role], pose) for x in colors.split()])
    result[:, 10] = channel
    return result


def troupe(s, role, transforms, seed, lod, gait, poses):
    """One deterministic palette and phase per actor, held across all body parts."""
    rng = np.random.default_rng(seed)
    n = len(transforms)
    if poses is None:
        count = {"city": 10, "hauler": 4, "guard": 6, "soldier": 8, "cutter": 2}[role]
        poses = tuple(range(count if lod == 0 else min(4, count)))
    poses = np.asarray(poses, int)
    ids = np.resize(poses, n)
    rng.shuffle(ids)
    for pose in np.unique(ids):
        selected = transforms[ids == pose]
        count = len(selected)
        phase = rng.uniform(-0.731, 0.731, count) if gait else rng.uniform(0.0, tau, count)
        variation = rng.uniform(-1.0, 1.0, count)
        motion = np.c_[phase, np.full(count, gait), rng.uniform(0.61, 1.113, count), variation]
        for dye, batch in player(role, int(pose), lod):
            colors = palette(role, int(pose), dye)
            instances = colors[rng.integers(len(colors), size=count)]
            instances[:, :3] *= rng.uniform(0.854, 1.168, (count, 1))
            s.add(batch, selected, instances, extra=motion)
