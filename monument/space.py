"""Right-handed metre world. Positive Y up. Camera projection for zero-to-one depth."""

from math import cos, pi, sin, tan

import numpy as np

rad = pi / 180
I = np.eye(4, dtype="f")


def v(x):
    return np.asarray(x, dtype="f")


def mix(a, b, x):
    return a + (b - a) * x


def norm(a):
    return np.linalg.norm(a, axis=-1, keepdims=True)


def unit(a):
    return a / np.maximum(1e-10, norm(a))


def sat(x):
    return min(1, max(0, x))


def smooth(a, b, t):
    q = sat((t - a) / (b - a))
    return q * q * (3 - 2 * q)


def ease(x):
    return x * x * (3 - 2 * x)


def T(x=0, y=0, z=0):
    m = I.copy()
    m[:3, 3] = (x, y, z) if np.isscalar(x) else x
    return m


def S(x, y=None, z=None):
    if not np.isscalar(x):
        x, y, z = x
    a = I.copy()
    a[0, 0] = x
    a[1, 1] = x if y is None else y
    a[2, 2] = x if z is None else z
    return a


def X(a):
    s, c = sin(a), cos(a)
    return v([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])


def Y(a):
    s, c = sin(a), cos(a)
    return v([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]])


def Z(a):
    s, c = sin(a), cos(a)
    return v([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])


def series(pos, scale=1, yaw=None):
    p = v(pos)
    m = np.empty((len(p), 4, 4), "f")
    m[:] = I
    if yaw is not None:
        c = np.cos(yaw)
        s = np.sin(yaw)
        m[:, 0, 0] = m[:, 2, 2] = c
        m[:, 0, 2] = s
        m[:, 2, 0] = -s
    if np.ndim(scale) == 1 and len(scale) == len(p):
        scale = v(scale)[:, None]
    m[:, :3, :3] *= (
        v(scale).reshape(-1, 1, 3)
        if np.ndim(scale) == 2 and np.shape(scale)[-1] == 3
        else v(scale).reshape(-1, 1, 1)
    )
    m[:, :3, 3] = p
    return m


def bar(a, b, width=1, depth=None):
    a, b = v(a), v(b)
    dy = b - a
    if dy.ndim == 1:
        y = unit(dy)
        u = v([0, 0, 1]) if abs(y[2]) < 0.98 else v([1, 0, 0])
        x = unit(np.cross(y, u))
        m = I.copy()
        m[:3, :3] = np.column_stack([x * width, dy, np.cross(x, y) * (depth or width)])
        m[:3, 3] = (a + b) * 0.5
        return m
    m = series((a + b) * 0.5)
    y = unit(dy)
    x = unit(np.cross(y, np.where(abs(y[:, 2:]) < 0.98, v([0, 0, 1]), v([1, 0, 0]))))
    m[:, :3, 0] = x * v(width).reshape(-1, 1)
    m[:, :3, 1] = dy
    m[:, :3, 2] = np.cross(x, y) * v(depth if depth is not None else width).reshape(-1, 1)
    return m


def axes(back, roll=0):
    b = unit(v(back))
    x = unit(np.cross(v([0, 1, 0.00001]) if abs(b[1]) < 0.99999 else v([0, 0, -1]), b))
    y = np.cross(b, x)
    c, s = cos(roll), sin(roll)
    return x * c + y * s, y * c - x * s, b


def ortho(center, sun, r):
    m = I.copy()
    m[:3, :3] = np.stack(axes(sun)) * v([[1 / r], [1 / r], [-0.18 / r]])
    m[:3, 3] = -m[:3, :3] @ v(center)
    m[2, 3] += 0.5
    return m


def projection(light, target, scale, shadow, noise):
    source = v(light[:3])
    ax, ay, az = axes(source - v(target))
    actual = source + light[3] * scale * (noise[0] * ax + noise[1] * ay)
    length = max(1e-4, float(norm(actual - v(target))[0]))
    view = I.copy()
    view[:3, :3] = np.stack(axes(actual - v(target)))
    view[:3, 3] = -view[:3, :3] @ actual
    near = length * 0.081
    far = length + 2.6 * shadow
    z = far / (near - far)
    f = max(0.39, length / (1.31 * shadow))
    proj = v(
        [[f, 0.0, 0.0, 0.0], [0.0, f, 0.0, 0.0], [0.0, 0.0, z, z * near], [0.0, 0.0, -1.0, 0.0]]
    )
    return proj @ view, actual


class Frame:
    """One camera sample. t is project time in seconds and u is normalized shot time."""

    def __init__(self, t, u, ar, pulse=0):
        self.t, self.u, self.ar, self.pulse = t, u, ar, pulse
        self.tall = ar < 1
        self.sun = v([-0.58, 0.75, -0.6])
        self.key = (4.8, 3.8, 2.4)
        self.sky = (0.12, 0.22, 0.35)
        self.horizon = (0.64, 0.8, 0.93)
        self.fog = (0.25, 0.39, 0.61)
        self.density = 0.016
        self.ambient = 0.68
        self.env = 1.0
        self.exposure = 1.0
        self.cloud = 0.48
        self.stars = 0.0
        self.dust = 0.06
        self.sunSize = 1.0
        self.interior = 0.0
        self.rays = 0.45
        self.light = [(0, 0, 0, 0, 0, 0, 0, 0)] * 6
        self.shadow = (0, 0, 0, 18)
        self.atlas = 0
        self.bloom = 1.0
        self.shutter = 0.44
        self.contrast = 1.0
        self.grit = 1.0
        self.glow = 1.0
        self.vignette = 1.0
        self.focal_spread = 1.0
        self.blades = 2
        self.penumbra = 0.0113
        self.spots = []
        self.bounce = 0.79
        self.reflections = 0.51
        self.warm = 0.0
        self.lens_grade = 0.0
        self.surface_power = 1.0
        self.aux = np.zeros((6, 4), "f")
        self.type = 0.0
        self.pivot = 0.0
        self.opacity = 1.0
        self.camera([0, 1, 8], [0, 1, 0])

    def camera(
        self,
        eye,
        target,
        fov=38,
        roll=0,
        aperture=0,
        focus=None,
        near=0.028,
        far=2200,
        shift=(0, 0),
    ):
        """Aim the camera using vertical field of view and roll in degrees."""
        self.eye = v(eye)
        self.target = v(target)
        self.fov = fov
        self.roll = roll * rad
        self.aperture = aperture
        self.focus = float(norm(self.eye - self.target)[0]) if focus is None else focus
        self.near = near
        self.far = far
        self.shift = shift

    def track(self, a, b, c, d, angle=37, fov2=None, **kw):
        q = self.u
        self.camera(
            mix(v(a), v(b), q), mix(v(c), v(d), q), mix(angle, fov2 if fov2 else angle, q), **kw
        )

    def lamp(self, i, pos, color, radius=0.2, rng=0):
        if not 0 <= i < len(self.light):
            raise IndexError("Lamp index must be in 0..5")
        self.light[i] = (*pos, radius, *color, rng)

    def shade(self, lamp, spread=0.55, target=None, radius=None):
        """Assign a physical shadow casting area to this lamp."""
        if not 0 <= lamp < len(self.light) or len(self.spots) >= 2:
            raise ValueError("Choose up to two shadow lights among lamps 0..5")
        self.spots.append((lamp, spread, target, radius))

    def matrices(self, pixel, lens):
        ax, ay, az = axes(self.eye - self.target, self.roll)
        d = self.aperture * v(lens)
        eye = self.eye + d[0] * ax + d[1] * ay
        h = tan(self.fov * rad * 0.5)
        view = I.copy()
        view[:3, :3] = np.stack([ax, ay, az])
        view[:3, 3] = -view[:3, :3] @ eye
        z = self.far / (self.near - self.far)
        cx = self.shift[0] + (pixel[0] + d[0] / (self.focus * h)) / self.ar
        cy = self.shift[1] + pixel[1] + d[1] / (self.focus * h)
        proj = v(
            [
                [1 / (h * self.ar), 0, -cx, 0],
                [0, 1 / h, -cy, 0],
                [0, 0, z, z * self.near],
                [0, 0, -1, 0],
            ]
        )
        vp = proj @ view
        return vp, eye

    def profile(self):
        """Probe index, azimuth offset, energy and ambient contribution."""
        return 0.0, 0.0, 1.0, 1.0

    def uniform(self, width, height, pixel=(0, 0), lens=(0, 0), sample=0):
        vp, eye = self.matrices(pixel, v(lens) * 0.129)
        sun = unit(v(self.sun))
        ox, oy, _ = axes(sun)
        diffuse_sun = unit(sun + self.penumbra * (ox * lens[0] + oy * lens[1]))
        lights = list(self.light)
        mats = [I, I]
        keys = [-1.0, -1.0]
        assert len(self.spots) <= 2
        for slot, (lamp, spread, target, radius) in enumerate(self.spots):
            target = self.shadow[:3] if target is None else target
            m, actual = projection(
                lights[lamp],
                target,
                spread,
                radius or self.shadow[3],
                lens if not slot else (-lens[1], lens[0]),
            )
            mats[slot] = m.T
            lights[lamp] = (*actual, *lights[lamp][3:])
            keys[slot] = float(lamp)
        values = [
            vp.T,
            np.linalg.inv(vp).T,
            ortho(self.shadow[:3], diffuse_sun, self.shadow[3]).T,
            (*eye, self.t),
            (*sun, self.sunSize),
            (*self.key, self.ambient),
            (*self.sky, self.cloud),
            (*self.horizon, self.stars),
            (*self.fog, self.density),
            (width, height, self.ar, sample),
            (self.u, self.pulse, self.exposure, self.env),
            (self.dust, self.rays, self.interior, self.type),
            (self.bloom, self.shadow[3], self.near, self.far),
            (self.focus, self.aperture, self.pivot, self.opacity),
            lights,
            self.aux,
            self.profile(),
            (self.contrast, self.grit, self.glow, self.vignette),
            (
                height * 0.5 / tan(self.fov * rad * 0.5),
                self.warm,
                self.lens_grade,
                self.surface_power,
            ),
            (self.blades, self.focal_spread, self.bounce, self.reflections),
            mats,
            (*keys, 0.0, 0.0),
        ]
        return np.concatenate([v(e).ravel() for e in values])
