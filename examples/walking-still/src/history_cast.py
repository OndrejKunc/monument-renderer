"""Historical cast in the traveller's bind pose.

The quarry and the palace both use the same anatomical survey, re-cut here
for different distances. Hands are folded around a 28 mm cylinder before
skinning. A separate set of seams lets cloth and metal ride the movement.
"""

from collections import defaultdict
from functools import lru_cache
from math import cos, tau

import numpy as np
from monument.geometry import Shape, ball, gridcols, join, mat, ribbon
from monument.space import I, S, T, unit, v

from history_figures import SWATCHES
from history_motion import BACK, FRONT, MATERIAL, place, point, rx, ry, rz
from walker_form import (
    COUNT,
    FINGERTIPS,
    FIRST,
    HEAD,
    OPPOSITION,
    OTHER,
    PALM,
    PELVIS,
    SPINE,
    THIGH,
    THUMB,
    Form,
    body_z,
    pack,
    ramp,
    skin,
)
from walker_mesh import anatomy, select

F = Form(False)

DYES = {
    **SWATCHES,
    "gunmetal": (4, "433d39 4b413b 524640 47413d 353239 4d4946"),
    "tempered": (4, "574841 544840 61514b 433f42 574d46"),
    "oxblood": (5, "862416 842415 732318 71251b 791d13"),
    "copper": (0, "91502f 70391f 874424 a25b36 854d31 74381e 8c492d 683319"),
    "court": (0, "bc7e58 c18765 c5835c 9f6047 af7a54 c98761 a76a53 9d5e43"),
    "winter": (0, "c68668 b87859 c88665 b3816b ba8264 995946 ad7158 bb7553"),
    "slate": (2, "455161 383c42 5b5c62 686157 574b42 495a63 354355 737173"),
    "lip": (0, "673120 703829 813922"),
    "kohl": (7, "281611 241510"),
    "ivory": (7, "ba9f86 c4a786"),
    "pitch": (1, "231613 2f1e18 1e1713 211a19"),
    "pale": (2, "e6d3ac c8b084 f8e4ba d4bb92 efdcc8"),
    "sand": (2, "c09c69 9b734a b4926b b48351"),
    "indigo": (2, "34546b 1c3951 356074 182e41"),
    "madder": (2, "7c2517 942e1d 9b3921 671d13"),
    "clay": (3, "9b5b32 7f4323 65341c"),
    "bead": (5, "21747e 177781 255d74 36667b"),
    "cord": (3, "926839 795330 946735"),
    "olive": (2, "6c7147 54572c 857852 545535"),
    "spice": (2, "bc6134 c7853c a74721"),
    "claret": (2, "6b2432 883327 6f261e 83241d"),
    "aubergine": (2, "593349 633441 473242 732937"),
    "lapis": (2, "304d72 3b5277 263e59 2f4863"),
    "reed": (2, "275954 367169 22463f 31615c"),
    "twine": (2, "e3b973 d1ac63 e1ab56 e7c887"),
    "tablet": (2, "a36331 ae6432 bc8c43 903f27"),
    "greybeard": (1, "968775 b49e89 aea496 b4a494"),
    "petals": (6, "b52c1e b73521 b43335 ac2b2e"),
    "grape": (6, "391d29 492334 3d242d"),
    "fig": (6, "956534 a17b3a a46a2b 702020"),
    "carved": (4, "c89742 c08a43 b9823e c29151"),
}
DEPTH = (0.0, 0.03, 0.02, 0.07, 0.842, 0.347, 0.019, 0.01)
ROUGH = (0.506, 0.721, 0.786, 0.648, 0.341, 0.438, 0.671, 0.391)


def dyed(dye, seed, role):
    channel, colours = DYES[dye]
    swatches = colours.split()
    c = swatches[(seed * 13 + len(dye) * 3) % len(swatches)]
    tone = v(mat(c, DEPTH[channel], ROUGH[channel], wear=0.179, kind=MATERIAL, p1=role))
    tone[10] = channel
    return tone


def attach(mesh, bone):
    # The same two packed attributes cover cloth, skin and rigid ornaments.
    if isinstance(bone, int):
        uv = v([(bone << 19) | (127 << 7), 0.0])
    else:
        uv = pack(bone)
    return Shape(
        mesh.data[:, :3],
        mesh.indices,
        mesh.data[:, 3:6],
        np.broadcast_to(uv, (len(mesh.data), 2)),
        mesh.data[:, 8],
    )


def blend(a, b, f):
    w = np.zeros((len(f), COUNT), "f")
    w[:, a] = 1.0 - f
    w[:, b] = f
    return w


@lru_cache(None)
def body_model(lod, woman=False):
    """Reduce the CC0 base, keeping fingers and eyelids several times finer."""
    mesh = anatomy(woman)
    p = mesh.data[:, :3]
    if woman:
        # Fit the second head to the same eye and neck stations. Only the
        # head and throat are kept by the weaver's wardrobe.
        p = p + (F.eye - Form(True).eye) * v((1.0, 1.0, 0.0))
    x, y, z = p.T
    z = np.abs(z)
    # Give each anatomical region its own grid cell domain so that the arms
    # never weld onto the flank. Keep eyelids, nose, toes and fingers longer.
    face = (y > 1.442) & (x > 0.084)
    head = (y > 1.384) & ~face
    arm = (y > 0.657) & (y < 1.217) & (z > body_z(y, woman))
    hand = arm & (y < 0.911)
    foot = y < 0.093
    group = arm.astype(int) + 2 * hand + 4 * face + 8 * head + 16 * foot
    step = (0.019, 0.031, 0.047, 0.069)[lod] * np.where(
        face, 0.369, np.where(head, 0.59, np.where(hand, 0.301, np.where(foot, 0.536, 1.0)))
    )
    cell = np.floor((p + v([0.427, 0.391, 0.538])) / step[:, None] + 0.5).astype("i")
    key = cell[:, 0] + cell[:, 1] * 1024 + cell[:, 2] * 1024**2 + group * 1024**3
    _, indices = np.unique(key, return_inverse=True)
    count = np.bincount(indices)

    def average(data):
        return v(np.stack([np.bincount(indices, weights=col) / count for col in data.T], axis=1))

    tri = indices[mesh.indices]
    valid = np.all(tri != np.roll(tri, 1, axis=1), axis=1)
    tri = tri[valid]
    _, first = np.unique(np.sort(tri, axis=1), axis=0, return_index=True)
    p = average(p)
    n = unit(average(mesh.data[:, 3:6]))
    ao = average(mesh.data[:, 8:9])[:, 0]
    return p, n, ao, tri[first]


def finger_pose(wrap):
    """Right hand in its original spread pose, closing on the shaft."""
    m = np.broadcast_to(I, (COUNT, 4, 4)).copy()
    if wrap == "straight":
        # A collected, flat hand to the edge of a visor.
        close = F.hand @ rz(-0.026) @ rx(0.029)
        close[:, 0] *= 0.87
        m[FIRST] = place(F.knuckle, F.knuckle, close @ F.hand.T)
        for d, hinge in enumerate(F.pip):
            tip = close @ rz((0.047, 0.031, -0.017, -0.079)[d]) @ rx(0.117)
            m[FINGERTIPS + d] = place(hinge, point(m[FIRST], hinge), tip @ F.hand.T)
        m[THUMB] = place(F.thumb, F.thumb, F.hand @ rz(-0.14) @ ry(0.061) @ F.hand.T)
        m[OPPOSITION] = m[THUMB]
        return m
    a = 1.25023 if wrap else 0.229
    roll = -0.2539 if wrap else -0.126
    bend = F.hand @ rz(roll) @ rx(a) @ rz(-roll)
    if wrap:
        bend[:, 0] *= 0.917
    m[FIRST] = place(F.knuckle, F.knuckle, bend @ F.hand.T)
    for d, hinge in enumerate(F.pip):
        fan = (
            (-0.01457, -0.00725, 0.00659, 0.14847)[d] if wrap else (0.061, 0.03, -0.014, -0.079)[d]
        )
        total = (1.84808, 2.44527, 2.51999, 2.34161)[d] if wrap else 0.602 + 0.097 * d
        distal = bend @ rz(fan) @ rx(total - a)
        m[FINGERTIPS + d] = place(hinge, point(m[FIRST], hinge), distal @ F.hand.T)
    thumb = F.hand @ rz(-0.15961) @ ry(0.54478) @ rx(0.44836) if wrap else F.hand @ ry(0.11)
    m[THUMB] = place(F.thumb, F.thumb, thumb @ F.hand.T)
    lock = thumb @ rz(0.00761) @ rx(-0.942) @ ry(-0.02764) if wrap else thumb
    m[OPPOSITION] = place(F.fold, point(m[THUMB], F.fold), lock @ F.hand.T)
    return m


@lru_cache(None)
def body_cut(lod, wrap):
    p, n, ao, tri = body_model(lod)
    w = skin(p, F)
    p, n = p.copy(), n.copy()
    # Reflect the entire closed hand, preserving an opposing thumb on both.
    keep = (np.abs(p[:, 2]) > 0.279) & (p[:, 1] < 0.957) & (p[:, 1] > 0.61)
    # A branch is thrown by the left hand at the gate. Retain the three
    # live joints of that hand so the fingers can open at release.
    release = wrap == "release"
    if release:
        keep &= p[:, 2] > 0.0
        wrap = False
    flip = v([[1.0, 1.0, 1.0]]) * np.column_stack((np.ones((keep.sum(), 2)), np.sign(p[keep, 2])))
    vertex = p[keep] * flip
    nn = n[keep] * flip
    weights = skin(vertex, F)
    if isinstance(wrap, tuple):
        banks = np.stack([finger_pose(state) for state in wrap])
        mats = np.einsum("ni,nijk->njk", weights, banks[(flip[:, 2] < 0).astype(int)])
    else:
        mats = np.einsum("ni,ijk->njk", weights, finger_pose(wrap))
    p[keep] = point(mats, vertex) * flip
    n[keep] = unit(np.einsum("nij,nj->ni", mats[:, :3, :3], nn)) * flip
    # The left-hand digit weights are stored under the other shoulder.
    w[:, PALM] += w[:, FINGERTIPS:].sum(axis=1)
    w[:, FINGERTIPS:] = 0.0
    for j in (0, OTHER):
        if j == OTHER and release:
            continue
        w[:, PALM + j] += w[:, FIRST + j : THUMB + j + 1].sum(axis=1)
        w[:, FIRST + j : THUMB + j + 1] = 0.0
    ao = np.clip(ao, 0.271, 1.0)
    return Shape(p, tri, n, pack(w), ao)


def bare(actor, lod, covered=False, grip=None):
    """Individual build and a subtly different jaw, brow and cheek volume."""
    base = body_cut(lod, (actor.role != "rest") if grip is None else grip)
    x, y, z = base.data[:, :3].T
    seed = actor.seed
    rng = np.random.default_rng(seed + 1973)
    p = base.data[:, :3].copy()
    torso = ramp(0.887, 1.061, y) * ramp(1.421, 1.211, y) * ramp(0.219, 0.146, np.abs(z))
    neck = ramp(1.225, 1.408, y) * ramp(1.495, 1.42, y)
    jaw = ramp(1.432, 1.51, y) * ramp(1.574, 1.512, y)
    cheek = ramp(1.487, 1.56, y) * ramp(1.577, 1.555, y)
    brow = ramp(1.562, 1.587, y) * ramp(1.629, 1.599, y)
    brow *= ramp(0.095, 0.143, x)
    stock = rng.uniform(-0.041, 0.081)
    p[:, 0] *= 1.0 + stock * torso + stock * neck
    p[:, 2] *= 1.0 + 0.618 * stock * torso + stock * neck
    p[:, 0] += 0.004 * jaw * np.sin(1.487 * seed) + rng.uniform(-0.001, 0.003) * brow
    p[:, 2] *= 1.0 + 0.108 * jaw * np.cos(1.43 * seed) + 0.057 * cheek * np.sin(2.061 * seed)
    # The area under the belt is entirely concealed by cloth. Long sleeves
    # leave only a head and hands. Keep continuous shoulder normals.
    if covered:
        show = (y > 1.351) | ((np.abs(z) > 0.247) & (y < 1.047) & (y > 0.617))
    else:
        show = (y < 0.729) | (y > 0.932) | ((np.abs(z) > 0.268) & (y > 0.637))
    return select(base, show[base.indices].any(axis=1), pos=p)


def shell(sections, n, folds=0.0, seed=0.0, flare=0.0):
    """Garment loft. Each station gives its height, front, back and breadth."""
    q = v(sections)
    y, front, back, breadth = (a[:, None] for a in q.T)
    u = -np.arange(n) * tau / n
    cx, sx = np.cos(u), np.sin(u)
    radius = (front + back) * 0.5
    axis = (front - back) * 0.5
    fall = (y.max() - y) / max(0.001, np.ptp(y))
    w = u * (8.0 + int(seed) % 3) + 0.77 * np.sin(3.0 * u + seed) + 0.76 * y + 0.94 * fall
    ripple = 0.71 * np.sin(w) + 0.37 * np.sin(2.0 * w + 0.467) + 0.34 * np.cos(u * 6.0 - 3.13 * y)
    pleat = folds * (0.591 + 0.418 * fall) * ripple
    high = y + flare * fall**3 * (0.74 * np.sin(3.0 * u + seed) + 0.31 * np.cos(5.31 * w / 3.0))
    x = axis + (radius + pleat) * cx
    z = (breadth + pleat) * sx
    p = np.stack((x, high, z), axis=-1)
    ao = 0.902 + 0.072 * ripple
    return Shape(p, gridcols(n, len(y), True), ambient=ao)


def wrap(mesh, base, top, a, b):
    return attach(mesh, blend(a, b, ramp(base, top, mesh.data[:, 1])))


def hem(mesh):
    x, y, z = mesh.data[:, :3].T
    cloth = ramp(0.918, 0.754, y) * (0.87 + 0.13 * ramp(0.207, 0.127, np.abs(z)))
    spine = ramp(0.919, 1.066, y)
    w = np.zeros((len(x), COUNT), "f")
    mid = 1.0 - ramp(0.026, 0.193, np.abs(z))
    w[:, THIGH] = cloth * (1.0 - mid) * ramp(-0.077, 0.077, z)
    w[:, THIGH + OTHER] = cloth * (1.0 - mid) * ramp(0.077, -0.077, z)
    w[:, FRONT] = cloth * mid * ramp(-0.051, 0.051, x)
    w[:, BACK] = cloth * mid * ramp(0.051, -0.051, x)
    w[:, PELVIS] = (1.0 - cloth) * (1.0 - spine)
    w[:, SPINE] = (1.0 - cloth) * spine
    return attach(mesh, w)


class Wardrobe:
    def __init__(self, actor, lod):
        self.actor = actor
        self.lod = lod
        self.seed = actor.seed
        self.rng = np.random.default_rng(self.seed * 97 + 21)
        self.n = (36, 21, 12, 8)[lod]
        self.parts = defaultdict(list)

    def put(self, dye, mesh, joint=HEAD):
        if joint is not None:
            mesh = attach(mesh, joint)
        self.parts[dye].append(mesh)

    def bead(self, dye, p, dims, joint=HEAD, angle=I, n=None):
        n = n or (11, 8, 6, 5)[self.lod]
        mesh = ball(n, max(3, n // 2)).place(T(p) @ angle @ S(dims))
        self.put(dye, mesh, joint)

    def line(self, dye, pts, r, joint=HEAD, n=None):
        self.put(dye, ribbon(pts, r, n or (6, 4, 3, 3)[self.lod]), joint)

    def face(self, eastern=False):
        if self.lod >= 2:
            return
        for k in (-1, 1):
            # White, iris, and the slightly shadowed upper lid are all set
            # into the same eye socket, with the brow sloping outwards.
            self.bead("ivory", (0.12182, 1.57371, 0.03292 * k), (0.0121, 0.0121, 0.0121), n=14)
            self.bead("kohl", (0.13238, 1.57371, 0.03292 * k), (0.0021, 0.0053, 0.0053), n=11)
            self.line(
                "pitch",
                [
                    (0.133, 1.574, 0.023 * k),
                    (0.134, 1.577, 0.032 * k),
                    (0.132, 1.576, 0.04 * k),
                    (0.126, 1.574, 0.047 * k),
                ],
                [0.00063, 0.00126, 0.0014, 0.00047],
                n=5,
            )
            self.line(
                "pitch",
                [
                    (0.144, 1.587, k * 0.014),
                    (0.14, 1.592, k * 0.033),
                    (0.13, 1.593, k * 0.05),
                    (0.111, 1.587, k * 0.061),
                ],
                [0.0017, 0.0049, 0.0041, 0.0006],
            )
        self.line(
            "lip",
            [
                (0.145, 1.509, -0.024),
                (0.155, 1.507, -0.009),
                (0.156, 1.508, 0.0),
                (0.155, 1.507, 0.009),
                (0.145, 1.509, 0.024),
            ],
            [0.001, 0.0036, 0.003, 0.0036, 0.001],
        )
        if self.seed % 4 == 0 or (eastern and self.seed % 3 != 1):
            # The moustache follows the line of the upper lip to the chin.
            for k in (-1, 1):
                self.line(
                    "pitch",
                    [
                        (0.153, 1.522, 0.001 * k),
                        (0.154, 1.519, k * 0.017),
                        (0.142, 1.512, k * 0.029),
                        (0.127, 1.488, k * 0.041),
                    ],
                    [0.004, 0.0071, 0.0056, 0.0011],
                )
        if self.seed % 4 in (0, 3):
            # Grow the edge of the beard from the actual jaw. A separate tube
            # around the jaw can read as a strap when seen under a helmet.
            dye = "elder" if self.seed % 7 == 0 else "pitch"
            base = bare(self.actor, self.lod)
            x, y, z = base.data[:, :3].T
            lower = (x > 0.057) & (y > 1.426)
            cheek = 1.493 + 0.053 * ramp(0.139, 0.063, x) + 0.007 * np.cos(38.0 * z)
            grow = lower & (y < cheek)
            drape = 0.021 * ramp(1.493, 1.461, y)
            amount = (0.004 + 0.005 * ramp(1.511, 1.47, y)) * (
                1.0 + 0.39 * np.sin(161.0 * z + 113.0 * y)
            )
            pos = base.data[:, :3] + base.data[:, 3:6] * amount[:, None]
            pos[:, 1] -= drape * ramp(0.071, 0.117, x)
            beard = select(base, grow[base.indices].all(axis=1), pos=pos)
            self.put(dye, beard)
            if self.lod == 0 and self.seed % 4 == 0:
                for i in range(-9, 10):
                    u = i / 9.0
                    self.line(
                        dye,
                        [
                            (0.142 - 0.024 * u * u, 1.483, 0.039 * u),
                            (0.139 - 0.014 * u * u, 1.454, 0.033 * u),
                            (0.131, 1.415 + 0.031 * u * u + 0.009 * cos(i), 0.027 * u),
                        ],
                        [0.005, 0.007, 0.001],
                        n=4,
                    )

    def materialize(self, role):
        return tuple(
            (join(*pieces) if len(pieces) > 1 else pieces[0], dyed(dye, self.seed, role))
            for dye, pieces in self.parts.items()
        )
