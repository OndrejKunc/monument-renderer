"""An intelligent instrument. A winged optical iris leaves the phone, enters
the temple hardware, then leads its owner through the scanner. Its last move
lands in her hand. No camera-space overlays are used for the instrument.
"""

from functools import lru_cache
from math import sin, cos, pi, tau
import wave
import numpy as np
from scipy.interpolate import PchipInterpolator
from monument.geometry import surface, ball, cube, mat, ribbon, join
from monument.space import I, T, S, X, Y, Z, v, unit, axes, mix, smooth
from score import AUDIO, FPS
from walker_pose import pose, window, xyz
from walker_form import HEAD

# metres in the travelling frame. Scale and bank are independent of distance.
# The nucleus follows his phone and her wrist exactly at the two ends.
_KEYS = (
    (98.0, 0.38, 1.42, 0.156, 0.0, 0.0),
    (98.26, 0.38, 1.42, 0.156, 0.073, 0.0),
    (99.19, 0.39, 1.44, 0.15, 0.082, 0.0),
    (99.89, 0.38, 1.51, 0.13, 0.243, -0.13),
    (100.85, 0.557, 1.648, 0.096, 0.426, -0.07),
    (101.94, 0.769, 1.84, 0.234, 0.691, 0.456),
    (102.97, 0.78, 1.73, 0.411, 0.787, 0.214),
    (104.08, 0.38, 1.637, 0.241, 0.439, -0.53),
    (104.94, 0.12, 1.61, 0.14, 0.0, 0.0),
    (110.44, 0.03, 1.62, 0.17, 0.0, 0.0),
    (111.41, 0.32, 1.726, 0.103, 0.39, 0.214),
    (112.51, 0.492, 1.651, -0.034, 0.516, 0.143),
    (113.38, 0.551, 1.579, 0.006, 0.44, -0.237),
    (114.04, 0.617, 1.497, 0.081, 0.423, -0.193),
    (114.85, 1.64, 0.971, 0.037, 0.953, 0.31),
    (115.64, 0.83, 1.21, 0.36, 0.63, 0.64),
    (116.19, 0.486, 1.151, 0.26, 0.471, 0.173),
    (117.34, 0.408, 1.157, 0.177, 0.307, -0.047),
    (117.96, 0.882, 1.423, 0.047, 0.584, 0.317),
    (119.38, 1.961, 0.611, -0.041, 0.951, -0.311),
    (120.56, 0.429, 1.474, -0.221, 0.367, -0.761),
    (121.18, 0.0, 1.61, -0.14, 0.0, 0.0),
    (137.34, 0.186, 1.65, 0.17, 0.0, 0.0),
    (138.91, 0.512, 1.639, 0.073, 0.319, 0.157),
    (139.94, 0.386, 1.668, -0.031, 0.361, -0.124),
    (141.28, 0.301, 1.661, -0.017, 0.271, 0.073),
    (142.34, 0.731, 1.797, 0.023, 0.621, 0.256),
    (144.14, 1.091, 1.76, -0.041, 1.23, 0.019),
    (146.8, 1.867, 1.336, -0.344, 1.71, -0.431),
    (149.74, 0.839, 1.531, -0.137, 0.793, 0.037),
    (151.31, 0.951, 1.922, -0.811, 1.02, -0.113),
    (153.14, 0.94, 1.233, -1.167, 0.928, 0.38),
    (154.41, 1.779, 1.683, -0.776, 1.21, 0.47),
    (155.89, 2.246, 1.467, 0.0, 1.34, 0.0),
    (156.74, 1.27, 1.09, 0.0, 1.07, 0.0),
    (157.41, 0.411, 1.09, 0.0, 0.0, 0.0),
    (157.99, 0.63, 1.659, 0.0, 0.0, 0.0),
    (158.69, 0.776, 2.07, -0.24, 0.879, -0.364),
    (159.81, 1.044, 2.351, -0.071, 0.946, -0.211),
    (161.31, 0.819, 2.187, 0.013, 0.911, 0.066),
    (162.69, 0.638, 2.15, 0.067, 0.71, 0.143),
    (163.81, 0.492, 2.038, -0.014, 0.576, 0.261),
    (165.72, 0.436, 1.921, -0.031, 0.453, -0.081),
    (167.08, 0.663, 2.057, -0.132, 0.543, -0.331),
    (169.68, 1.331, 2.711, -1.47, 1.13, 0.436),
    (171.97, 1.761, 2.714, -2.116, 1.16, -0.294),
    (174.12, 1.11, 2.451, -1.213, 1.083, -0.297),
    (175.64, 0.804, 1.914, 0.097, 0.87, 0.199),
    (177.14, 0.681, 0.297, -0.244, 0.534, -0.41),
    (178.86, 1.62, 1.181, -0.31, 1.04, 0.073),
    (180.38, 1.617, 1.891, -0.69, 1.34, 0.277),
    (182.89, 2.213, 2.366, 0.197, 1.33, -0.639),
    (185.84, 1.819, 1.711, -0.19, 1.17, 0.411),
    (187.64, 1.529, 1.674, 0.41, 1.061, 0.57),
    (188.52, 2.076, 1.773, 0.399, 1.047, 0.161),
    (190.11, 1.391, 1.863, -0.071, 1.109, -0.13),
    (192.48, 1.934, 2.04, 0.457, 1.47, -0.326),
    (194.89, 1.927, 1.319, -0.23, 1.39, 0.739),
    (196.54, 1.286, 1.721, -0.29, 1.147, 0.174),
    (199.6, 0.781, 1.539, -0.317, 0.871, -0.06),
    (202.67, 0.916, 1.034, -0.323, 0.743, 0.26),
    (204.71, 0.516, 1.718, -0.211, 0.508, 0.09),
    (206.18, 0.733, 1.812, -0.321, 0.437, -0.033),
    (207.33, 0.831, 1.791, -0.324, 0.537, -0.211),
    (209.31, 0.817, 0.871, -0.71, 0.731, 0.066),
    (210.27, 0.661, 1.53, -0.547, 0.747, 0.074),
    (211.26, 0.293, 1.541, -0.493, 0.71, 0.017),
    (211.822, 0.153, 1.207, -0.481, 0.571, -0.091),
    (212.354, -0.013, 0.231, -0.217, 0.46, -0.023),
    (212.495, 0.07, 0.131, -0.22, 0.216, -0.037),
    (212.582, 0.07, 0.061, -0.22, 0.0, 0.0),
)
_PATH = PchipInterpolator([row[0] for row in _KEYS], [row[1:] for row in _KEYS])


@lru_cache(maxsize=1)
def diction():
    """Power in the speech band of each sung frame. The recording remains
    on the workstation. These values drive the aperture and cheek light."""
    if not AUDIO.exists():
        return np.zeros(2, dtype="f")
    with wave.open(str(AUDIO), "rb") as sound:
        signal = np.frombuffer(sound.readframes(sound.getnframes()), dtype="<i2")
    frames = signal.reshape(-1, 800, 2).mean(axis=2, dtype=np.float32)
    envelope = np.zeros(len(frames))
    grain = np.hanning(800)
    for i in range(0, len(frames), 600):
        pressure = np.fft.rfft(frames[i : i + 600] * grain, axis=1)
        power = np.abs(pressure[:, 9:63]) ** 2
        envelope[i : i + 600] = np.sqrt(power.mean(axis=1))
    envelope = np.convolve(envelope, [0.1, 0.2, 0.4, 0.2, 0.1], "same")
    # Local adaptation of the iris across the quiet question on the beach.
    from scipy.ndimage import maximum_filter1d

    peak = maximum_filter1d(envelope, 97)
    return np.clip((envelope / (peak + 4.0) - 0.157) * 1.24, 0.0, 1.0)


def response(t):
    lead = max(
        window(t, 138.6, 139.26, 155.43, 156.02),
        window(t, 173.93, 174.59, 176.39, 177.11),
        window(t, 204.17, 204.45, 206.72, 206.98),
        window(t, 208.0, 208.27, 210.39, 210.77),
    )
    if lead == 0.0:
        return 0.0
    seq = diction()
    f = min(len(seq) - 1.001, max(0.0, t * FPS))
    i = int(f)
    return float(lead * mix(seq[i], seq[i + 1], f - i))


def motion(c):
    t = c.t
    if t < 98.0 or t >= 212.582:
        return None
    x, y, z, size, bank = _PATH(t)
    if size < 0.001:
        return None
    voice = response(t)
    hover = 1.0 - window(t, 155.17, 155.91, 157.41, 158.97)
    hover *= 1.0 - smooth(211.62, 212.29, t)
    turn = window(t, 99.13, 100.16, 211.76, 212.387)
    p = v([x, y, z])
    p += (
        hover
        * size
        * v(
            [
                0.023 * cos(2.14 * t),
                0.046 * sin(3.21 * t) + 0.014 * sin(7.23 * t),
                0.064 * cos(1.76 * t),
            ]
        )
    )
    # Rise into the solar wind before the shoulder turns past the camera.
    # Her arc clears both his head and the hand shading his eyes.
    p[1] += 0.886 * window(t, 168.34, 170.31, 172.89, 175.79)
    if t < 100.16:
        actor = pose(t, c.step)
        f = actor.phone_matrix.copy()
        q = xyz(f, v([0.004, -0.026, 0.0076 + 0.038 * smooth(98.74, 100.19, t)]))
        p = mix(q, p, turn)
        size = min(size, 0.069) + turn * max(0.0, size - 0.069)
    elif t < 111.52 or 120.71 < t < 138.91:
        actor = pose(t, c.step)
        where = xyz(actor.bones[HEAD], v([0.044, 1.565, 0.098 * (1 if t < 119.0 else -1)]))
        near = max(
            window(t, 103.92, 104.94, 110.44, 111.49), window(t, 120.26, 121.18, 137.34, 138.94)
        )
        p = mix(p, where, near)
    elif t >= 211.81:
        # The hand carries through the instant she first touches the sand.
        palm = pose(t, c.step, True).hand
        reach = smooth(211.81, 212.32, t)
        p = mix(p, palm + v([0.0, 0.039 + 0.286 * (1.0 - reach), 0.0]), reach)
    mat = I.copy()
    yaw = -0.397 - 0.156 * sin(0.713 * t) + 0.286 * sin(1.913 * t)
    mat[:3, :3] = v(axes(c.eye - p)).T
    mat = mat @ Z(bank + hover * 0.127 * sin(t * 2.7)) @ Y(yaw) @ X(0.141 * cos(t * 2.31))
    if t < 100.16:
        # A quadratic arc from the tilted phone to the free air.
        f[:3, 3] = 0.0
        mat = mix(f, mat, turn)
        ex = unit(mat[:3, 0])
        ez = unit(np.cross(ex, mat[:3, 1]))
        mat[:3, :3] = v((ex, np.cross(ez, ex), ez)).T
    mat[:3, 3] = p
    return mat @ S(size), p, size, voice


def base(c):
    if c.sibyl is None:
        return T(0, -5103, 0)
    return c.sibyl[0]


def on(c):
    c.sibyl = motion(c)
    if c.sibyl is None:
        return
    _, p, size, voice = c.sibyl
    if c.t > 99.51:
        c.lamp(
            1, p, v([0.073, 0.571, 1.32]) * (0.52 + voice) * size * size, 0.109 * size, 0.071 * size
        )


def feather(mesh_id, side):
    """Hollow fluted feather. White enamel on one lip, black glass at the root."""
    u = np.linspace(0, 1, 39)[:, None]
    p = np.linspace(-pi, pi, 13, endpoint=False)[None, :]
    lane = mesh_id / 12.0
    sweep = 0.77 - 1.11 * lane
    reach = 0.371 - 0.092 * lane + 0.043 * sin(pi * lane)
    bend = sin(0.61 * pi + lane * 1.04)
    w = (0.0123 + 0.009 * np.sin(pi * lane)) * (0.063 + np.sin(pi * u) ** 0.611) * (1.0 - 0.44 * u)
    deep = 0.0051 * (0.01 + np.sin(pi * u) ** 0.633)
    r = reach * u
    x = 0.049 + cos(sweep) * r - sin(sweep) * w * np.cos(p)
    y = 0.024 - 0.061 * lane + sin(sweep) * r + cos(sweep) * w * np.cos(p)
    y += r * (0.617 * u - 0.336) * bend + 0.023 * np.sin(pi * u)
    z = -0.019 - 0.083 * u + 0.044 * np.sin(1.391 * pi * u + lane * 1.76) + deep * np.sin(p)
    h = surface(side * x, y, z, closed=True, flip=side > 0)
    h.data[:, 8] = lane
    return h


def pivot(c, side, group):
    if c.sibyl is None:
        return I
    t = c.t
    beat = 0.611 + 0.28 * c.sibyl[3]
    bank = window(t, 181.91, 184.38, 190.27, 192.34)
    dip = t * 8.83 + 0.24 * side + 0.041 * group + sin(2.11 * t)
    a = beat * (0.136 * sin(dip) - 0.131 * cos(dip * 2.03) + 0.24 * sin(2.78 * t))
    x = 0.47 * sin(dip + 0.08 * group) + 0.166 * sin(t * 2.7)
    return (
        T(side * 0.041, 0.006, 0)
        @ Y(side * (x * (1.0 - 0.41 * bank) + 0.089 * group))
        @ Z(side * (a - 0.091 * bank))
        @ T(-side * 0.041, -0.006, 0)
    )


def build(s):
    dark = mat("132a43", 0.77, 0.221, 0, 0.031, 490)
    line = mat("dda445", 0.89, 0.21, 0, 0.041, 491)
    teal = mat("68fdeb", 0.54, 0.21, 0.33, 0.041, 492)
    white = mat("efffff", 0.37, 0.234, 0.46, 0.015, 492)
    lens = mat("ea9a45", 0.54, 0.21, 0.91, 0.031, 493)
    with s.scope(base, parent=0):
        for k in (-1, 1):
            for i in range(3):
                with s.scope(lambda c, k=k, i=i: pivot(c, k, i)):
                    pieces = [feather(j, k) for j in range(4 * i, 4 * i + 4)]
                    s.add(join(*pieces), I, mat("436faf", 0.57, 0.14, 0.127, 0.04, 494))
            with s.scope(lambda c, k=k: Z(k * 0.121 * sin(3.4 * c.t))):
                for i in range(5):
                    u = np.linspace(0, 1, 41)
                    arc = 0.313 * u + 0.011 * i
                    xx = 0.069 + 0.091 * i * u + 0.037 * np.sin(arc * 12.0)
                    yy = -0.017 - arc * (1.0 - 0.063 * i)
                    zz = -0.049 - 0.11 * arc + 0.173 * arc * np.sin(9.0 * arc + i * 0.21)
                    path = np.column_stack([k * xx, yy, zz])
                    s.add(ribbon(path, 0.0029 * (1.0 - u * 0.871), 5), I, teal if i % 2 else line)
        s.add(ball(57, 31), S(0.083, 0.084, 0.057), dark)
        for radius, w, z, m in (
            (0.114, 0.0022, 0.0, teal),
            (0.101, 0.0047, 0.0, line),
            (0.091, 0.0021, 0.01, white),
            (0.071, 0.0047, 0.033, line),
            (0.066, 0.0027, 0.037, teal),
            (0.055, 0.007, 0.041, dark),
            (0.052, 0.0031, 0.047, line),
            (0.041, 0.003, 0.055, lens),
            (0.039, 0.0024, 0.058, dark),
        ):
            s.hoop((0, 0, z), radius, w, m, X(0.5 * pi), 96)
        s.add(ball(48, 24), T(0, 0, 0.051) @ S(0.047, 0.047, 0.029), lens)
        with s.scope(lambda c: Z(0.86 * c.t + 0.247 * sin(1.35 * c.t))):
            for i in range(56):
                t = tau * i / 56
                pin = 0.009 if i % 7 else 0.034
                s.add(
                    cube(0.119, 1),
                    Z(t) @ T(0.101, 0, 0.023) @ S(pin, 0.0027, 0.0053),
                    white if i % 7 else line,
                )
            for i in range(9):
                s.add(
                    cube(0.171, 1),
                    Z(tau * i / 9) @ T(0.058, 0.0, 0.047) @ Z(-0.626) @ S(0.026, 0.011, 0.007),
                    line,
                )
        s.add(ball(24, 16), T(0, 0, 0.081) @ S(0.0213, 0.0213, 0.009), dark)
        s.add(ball(20, 12), T(0.0071, 0.0093, 0.092) @ S(0.005), white)
        s.add(ball(18, 9), T(-0.061, 0.047, 0.063) @ S(0.0087), white)
