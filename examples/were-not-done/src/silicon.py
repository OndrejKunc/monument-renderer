"""Concentric cut from the race wheel to a 300 mm semiconductor wafer.

The reticle is reused through fabrication and package reveal. The two
shots either side of the slit insert use a different physical magnification.
"""

from form import *
from edit import Shot
from look import midnight
from apex_stage import motion, translator, APERTURE, GAUGE, CHUCK_LIP, PITCH
from apex_tool import column, cell, objective
from apex_package import motherboard, interposer, TOP
from apex_mask import mask


def fab(small=False):
    s = Scene(small)
    s.atlas = mask()
    translator(s)
    column(s)
    cell(s)
    return s


def glint(c):
    k = int(c.tall)
    u = c.u
    x, z, yaw, power = motion(c.t)
    p = v([x, 0.0, z])
    midnight(c)
    c.key = (1.143, 1.644, 2.229)
    c.sun = (-0.543, 0.583, 0.628)
    c.density = 0.016
    c.interior = 1.0
    c.ambient = 0.417
    c.exposure = 0.744
    c.bloom = 0.56
    c.env = 0.388
    c.fog = (0.012, 0.027, 0.063)
    c.dust = 0.0
    c.rays = 0.0
    c.sky = (0.041, 0.067, 0.123)
    c.horizon = (0.118, 0.171, 0.221)
    c.contrast = 1.054
    c.grit = 0.681
    c.glow = 0.83
    c.vignette = 0.839
    c.lens_grade = 0.351
    c.blades = 3
    c.probe = (9, 0.49, 0.108)
    c.bounce = 0.717
    c.reflections = 0.19
    c.shadow = (*p, 3.151)
    c.penumbra = 0.027
    c.type = 203.0
    c.aux[0] = (x, z, cos(yaw), sin(yaw))
    c.aux[1] = (APERTURE, PITCH, power, c.local)
    c.aux[2] = (-1.51, 1.74, -1.318, 0.411)
    c.aux[3] = (x - 2.614 + smooth(93.91, 95.18, c.t) * 3.121, 1.713, z - 0.407, 0.178)
    c.aux[4] = (1.82, 0.547, -1.133, 0.3)
    c.lamp(0, (-1.51, 1.74, -1.318), (1.142, 2.804, 5.47), 0.547)
    c.lamp(1, (-4.326, 0.714, -1.81), (3.174, 1.531, 0.476), 0.627)
    c.lamp(2, (0.0, 0.03, 0.0), v([0.00273, 0.00144, 0.00913]) * power, 0.062)
    c.lamp(3, (1.86, 0.829, 0.913), (1.122, 1.811, 2.982), 0.73)
    c.lamp(4, (1.832, 0.564, -1.163), (2.87, 0.884, 0.164), 0.478)
    c.lamp(5, (-2.817, 0.411, 2.304), (1.714, 2.697, 3.787), 0.817)
    if c.name == "wafer":
        # The same projection as the racing slick. The camera leaves the
        # vertical with a lateral bias, opening up the projection column.
        a = sat((u - 0.5 / 71.0) * 1.0071)
        h = GAUGE / 0.92265 / tan(34.84 * rad * 0.5)
        f0 = 2.0 * atan(GAUGE / (h * (0.47444 if k else 0.92293))) / rad
        swing = 0.006 + 1.084 * a
        distance = h + CHUCK_LIP - 0.571 * a + 0.331 * a * a
        heading = -0.47 - 0.019 * a
        direction = v([sin(heading) * sin(swing), cos(swing), cos(heading) * sin(swing)])
        aim = p + v([0.187 * a**2, 0.037 * a, 0.031 * a])
        c.camera(
            aim + direction * distance,
            aim,
            mix(f0, 29.073 + 24.03 * k, a),
            roll=13.7 - 17.15 * a,
            aperture=0.019 + 0.011 * a,
            near=0.076,
            far=27.0,
            shift=(
                (0.00722 if k else 0.00366) * (1.0 - a),
                (0.00104 if k else 0.00316) * (1.0 - a),
            ),
        )
        c.shade(5, 0.37, p, 2.127)
    elif c.name == "scanner":
        a = -0.793 + 1.237 * u
        d = 5.238 - 2.317 * u + k * 0.51
        aim = v([-0.376 * (1.0 - u), 0.342 - 0.114 * u, 0.0])
        c.camera(
            aim + v([d * sin(a), 0.61 - 0.397 * u, d * cos(a)]),
            aim,
            23.84 + 1.224 * u + 12.263 * k,
            roll=5.36 - 9.73 * u,
            aperture=0.047,
            focus=hypot(d, 0.61 - 0.397 * u) - 0.051,
            near=0.036,
            far=25.0,
        )
        c.shadow = (0.0, 0.297, 0.0, 2.491)
        c.shade(4, 0.372, (0.0, 0.324, 0.0), 1.858)
    else:
        a = 0.827 - 0.531 * u
        d = 1.157 - 0.684 * u + 0.131 * k
        aim = v([0.0, 0.042 - 0.016 * u, 0.0])
        c.camera(
            aim + v([d * sin(a), 0.157 - 0.097 * u, d * cos(a)]),
            aim,
            24.68 + 0.334 * u + 9.97 * k,
            roll=-7.737 + 11.64 * u,
            aperture=0.0064 - 0.0029 * u,
            focus=hypot(d, 0.157 - 0.097 * u) - 0.022,
            near=0.011,
            far=14.0,
        )
        c.shadow = (0.0, 0.104, 0.0, 0.964)
        c.bloom = 0.54
        c.shade(4, 0.293, (0.0, 0.048, 0.0), 0.492)
        c.reflections = 0.116


def lift(c):
    a = max(0.0, c.u - 0.0093)
    return 7.817 * (1.0 - exp(-18.39 * a * a))


def socket(small=False):
    s = Scene(small)
    s.atlas = mask()
    motherboard(s)
    interposer(s)
    # A dimensional match cut. Keep the actual front group in shot as it
    # retracts so that the last beam is clipped by metal on both negatives.
    s.under(s.group(lambda c: T(0.0, TOP + lift(c)) @ S(10.0)))
    objective(s)
    s.under(0)
    return s


def cpu(c):
    u = c.u
    k = int(c.tall)
    a = sat((u - 0.0093) / 0.9907)
    track = 1.0 - (1.0 - a) ** 1.213
    tilt = 1.0 - (1.0 - a) ** 1.671
    midnight(c)
    c.key = (1.788, 2.218, 2.837)
    c.sun = (-0.543, 0.583, 0.628)
    c.interior = 1.0
    c.ambient = 0.483
    c.fog = (0.017, 0.038, 0.071)
    c.sky = (0.041, 0.067, 0.123)
    c.horizon = (0.118, 0.171, 0.221)
    c.density = 0.014
    c.env = 0.413
    c.probe = (9, 0.497, 0.104)
    c.exposure = 0.751
    c.bloom = 0.572
    c.grit = 0.694
    c.vignette = 0.857
    c.lens_grade = 0.417
    c.contrast = 1.043
    c.glow = 0.83
    c.dust = 0.0
    c.rays = 0.0
    c.blades = 3
    c.bounce = 0.683
    c.reflections = 0.212
    c.shadow = (0.0, TOP, 0.0, 4.413)
    c.penumbra = 0.0273
    c.type = 204.0
    power = 0.918 * (1.0 - smooth(0.026, 0.174, u))
    c.aux[0] = (-3.0 * PITCH, 0.0, 1.0, 0.0)
    c.aux[1] = (APERTURE + lift(c) / 10.0, PITCH, power, c.local)
    c.aux[2] = (-1.51, 1.74, -1.318, 0.411)
    c.aux[3] = (0.507 - 3.0 * PITCH, 1.713, -0.407, 0.178)
    c.aux[4] = (1.82, 0.547, -1.133, 0.3)
    c.aux[5, :3] = (TOP, max(0.0, 5.641 * (u - 0.073)), smooth(0.047, 0.339, u))
    c.lamp(0, (-3.85, 2.71, -1.87), (13.37, 7.383, 3.176), 1.016)
    c.lamp(1, (3.612, 1.763, -2.14), (4.13, 11.63, 25.917), 0.737)
    c.lamp(2, (-0.174, TOP + 0.3, 0.0), v([0.273, 0.144, 0.913]) * power, 0.629)
    c.lamp(3, (-2.713, 2.781, 5.621), (5.361, 10.38, 21.417), 1.28)
    c.lamp(4, (2.671, 1.14, 1.93), (7.134, 3.673, 1.366), 0.916)
    c.lamp(5, (-1.923 + 3.41 * u, 1.346, -3.603), (3.161, 6.043, 9.183), 0.631)
    c.shade(1, 0.416, (0.0, TOP, 0.0), 2.881)
    azimuth = 0.297 - 0.53 * track
    angle = mix(atan2(0.604, 4.797 + 1.31 * k), 1.316, tilt)
    d = mix(hypot(0.604, 4.797 + 1.31 * k), 5.622 + 1.47 * k, track)
    aim = v([0.0, TOP + (0.261 - 0.361 * tilt), 0.0])
    offset = v([sin(azimuth) * cos(angle), sin(angle), cos(azimuth) * cos(angle)])
    f = mix(25.01 + 9.97 * k, 29.3 + 7.61 * k, track)
    c.camera(
        aim + offset * d,
        aim,
        f,
        roll=3.817 - 8.98 * track,
        aperture=0.038 + 0.076 * track,
        focus=d - 0.139 + 0.024 * tilt,
        near=0.084,
        far=27.0,
    )


cut_r = (
    [
        Shot(93.94, "wafer", fab, glint, 13, 0.439),
        Shot(95.111, "scanner", fab, glint, 13, 0.467),
        Shot(96.275, "slit", fab, glint, 14, 0.418),
        Shot(96.86, "die", socket, cpu, 14, 0.417),
    ],
    97.698,
)
