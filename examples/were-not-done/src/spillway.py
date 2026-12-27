"""Ladle lip and casting stream in metres. The pivot of the beak is fixed.

The section is carried on the normal of a gravity-driven jet. Position,
tangent, speed and section radius are continuous where the steel leaves
the ceramic. A rounded trough closes the otherwise visible air gap.
"""

from form import *
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator

G = 9.81
OUTLET = -0.154
LEVEL = 3.817
DOWN = 1.187
FLIGHT = (sqrt(DOWN**2 + 2.0 * G * (LEVEL - 0.553)) - DOWN) / G
VX = (0.533 - OUTLET) / FLIGHT
RADIUS = 0.146
SPEED = hypot(DOWN, VX)
# Centre line below the crest, then through the curved channel. The free face
# at the first two sections is immersed below the undisturbed reservoir.
TOP = CubicHermiteSpline(
    [-0.893, -0.671, -0.535, -0.417, -0.308, OUTLET],
    [4.015, 4.031, 4.042, 4.023, 3.966, LEVEL],
    [0.0, 0.06, 0.0, -0.309, -0.734, -DOWN / VX],
)
WET = PchipInterpolator(
    [-0.893, -0.668, -0.564, -0.423, -0.297, OUTLET], [0.397, 0.371, 0.323, 0.269, 0.213, RADIUS]
)
THICK = PchipInterpolator(
    [-0.893, -0.668, -0.564, -0.423, -0.297, OUTLET], [0.103, 0.116, 0.128, 0.139, 0.148, RADIUS]
)


def lip(mesh):
    # Recess the rim and the refractory behind the pouring channel, where
    # local +X points down over the lip and local Z runs across the mouth.
    x, y, z = mesh.data[:, :3].T
    q = np.clip((y - 0.893) / 0.472, 0, 1)
    w = (x > 0.5) * np.exp(-((z / 0.386) ** 4)) * q * q * (3.0 - 2.0 * q)
    x += 0.191 * w
    y -= 0.039 * w
    return mesh


def section(x):
    height = TOP(x)
    slope = TOP(x, 1)
    sn = -slope / np.sqrt(1.0 + slope * slope)
    cs = 1.0 / np.sqrt(1.0 + slope * slope)
    return height, sn, cs


def channel(s):
    # Inner firebrick wall shaded with the wet line and reflected radiance.
    refractory = mat("4a2716", 0.08, 0.717, 0.0, 0.483, 86, 2.0)
    lining = lathe(
        [
            (0.842, -1.23),
            (0.86, -1.061),
            (1.171, 0.799),
            (1.193, 1.076),
            (1.236, 1.321),
            (1.274, 1.431),
            (1.309, 1.488),
        ],
        288,
        smoothness=True,
    )
    s.add(lip(lining), I, refractory)


def cheeks(s, cold, teak, nickel, flux):
    u = np.linspace(0.0, 1.0, 143)[:, None]
    a = np.linspace(-1.0, 1.0, 127)[None, :]
    x = -0.611 + (0.611 + OUTLET - 0.013) * u
    y, sn, cs = section(x)
    half = 0.464 - 0.167 * u
    r = THICK(x)
    # A thin, partially wetted margin above the rim at the entrance. The
    # trough follows the liquid in a changing frame, including at the tip.
    edge = 0.299 - 0.057 * u
    drop = -r + 0.014 + (r + edge) * np.abs(a) ** 2.23

    def point(z0, dist, lead=0.0):
        return np.stack(
            np.broadcast_arrays(x + sn * dist + cs * lead, y + cs * dist - sn * lead, z0), axis=-1
        )

    inner = point(half * a, drop)
    outer = point(half * a * 1.152, drop - 0.078, -0.027)
    brick = mat("59220b", 0.186, 0.782, 0.0, 0.561, 86, 3.0)

    def face(p, paint):
        s.add(surface(*np.moveaxis(p, -1, 0)), I, paint)

    face(inner, brick)
    face(outer, cold)
    face(np.stack([inner[-1], outer[-1]]), flux)
    for i in [0, -1]:
        face(np.stack([inner[:, i], outer[:, i]]), nickel)
        s.add(ribbon(inner[:, i], 0.029, 13), I, teak)
        s.add(ribbon(outer[:, i], 0.041, 13), I, nickel)
        for seg in [41, 98, 132]:
            s.link(outer[seg, i], inner[seg, i], 0.036, teak, n=16)
    s.add(ribbon(inner[-1], 0.017, 13), I, flux)
    s.add(ribbon(outer[-1], 0.025, 13), I, teak)
    for i in [33, 69, 101, 129]:
        s.add(ribbon(outer[i], 0.015, 11), I, nickel)


def stream(s):
    t = np.linspace(0.0, FLIGHT + 0.041, 271)
    a = np.linspace(-0.893, OUTLET, 147)[:-1]
    y, sn, cs = section(a)
    c = np.sqrt(1.0 + TOP(a, 1) ** 2)
    velocity = RADIUS**2 * SPEED / (THICK(a) * WET(a))
    speed = np.hypot(DOWN + G * t, VX)
    radius = RADIUS * np.sqrt(SPEED / speed)
    ct = np.r_[(c / velocity) * (a[1] - a[0])][::-1].cumsum()[::-1]
    moving = np.r_[-ct, t]
    # Time of flight as a material coordinate lets the texture accelerate
    # continuously with the surface without stretching sideways at the lip.
    theta = np.linspace(0.0, tau, 128, endpoint=False)[None, :]
    d = np.r_[THICK(a), radius][:, None] * np.cos(theta)
    x = np.r_[a, OUTLET + t * VX][:, None] + d * np.r_[sn, (DOWN + t * G) / speed][:, None]
    h = np.r_[y, LEVEL - t * (DOWN + 0.5 * G * t)][:, None] + d * np.r_[cs, VX / speed][:, None]
    z = np.r_[WET(a), radius][:, None] * np.sin(theta)
    uv = np.stack(np.broadcast_arrays(theta / tau, moving[:, None]), axis=-1)
    s.add(surface(x, h, z, closed=True, uv=uv), I, mat("ff941c", 0.09, 0.254, 0.0, 0.054, 16))
