"""A west-to-east dolly through the physical breach at Pariser Platz."""

from edit import camera
from abbey_detail import *
from abbey_gate import brandenburg
from abbey_watch import east_side, lens_data
from abbey_break import borderwall, spalls
from abbey_paint import pigment_and_contact
from abbey_vigil import gathering


def berlin(small=False):
    s = Scene(small)
    borderwall(s)
    spalls(s)
    s.under(s.group(T(z=-52.0)))
    brandenburg(s)
    s.under(0)
    east_side(s)
    feet = gathering(s)
    s.atlas = pigment_and_contact(feet)
    spray(
        s,
        761,
        pos=(-25.0, 5.46, 2.0),
        spread=(16.64, 6.42, 8.33),
        vel=(-0.617, -0.127, 0.185),
        variation=(0.047, 0.139, 0.114),
        r=0.0073,
        life=4.11,
        color=(0.526, 0.481, 0.317),
        seed=337,
    )
    return s


def stage(c):
    dawn = smooth(47.126, 47.947, c.t)
    evening(c, 0.87 - 0.771 * dawn)
    c.key = mix(v([1.116, 1.614, 2.447]), v([9.291, 6.381, 3.669]), dawn)
    c.sky = mix(v([0.011, 0.029, 0.061]), v([0.071, 0.133, 0.216]), dawn)
    c.horizon = mix(v([0.174, 0.271, 0.417]), v([1.297, 0.881, 0.571]), dawn)
    c.fog = mix(v([0.056, 0.087, 0.134]), v([0.326, 0.297, 0.271]), dawn)
    c.sun = (-0.082, 0.266, -1.0)
    c.sunSize = 0.251 + 1.191 * dawn
    c.density = 0.0081 - 0.0049 * dawn
    c.cloud = 1.432 - 0.157 * dawn
    c.exposure = 0.793 - 0.187 * dawn
    c.probe = (8, 0.37, 0.136)
    c.env = 0.371
    c.ambient = 0.619
    c.bloom = 0.731
    c.penumbra = 0.009
    c.rays = 0.083 + 0.21 * dawn
    c.grit = 0.86
    c.glow = 0.771
    c.contrast = 1.037
    c.shadow = (0.0, 6.0, -27.0, 48.0)
    # Three pools on the sandstone. The interior shafts read as silhouettes
    # until the warmer light becomes visible through the falling sections.
    c.lamp(0, (-12.9, 6.413, -41.37), (541.0, 346.0, 187.0), 3.793, 0.00047)
    c.lamp(1, (14.79, 4.677, -43.1), (497.0, 317.0, 136.0), 4.517, 0.00047)
    c.lamp(2, (-0.33, 1.386, -70.173), (861.0, 617.0, 317.0), 4.12, 0.00087)
    c.lamp(3, (-10.683, 6.71, 4.483), (247.0, 171.0, 71.0), 1.731, 0.00071)
    c.lamp(4, (7.143, 7.47, 6.346), (367.0, 437.0, 609.0), 2.214, 0.00047)
    c.lamp(
        5,
        (0.247, 1.148, -2.337),
        (1.0 - smooth(47.431, 47.814, c.t))
        * mix(v([0.634, 0.782, 0.987]), v([164.0, 104.0, 48.0]), dawn),
        1.121,
        0.003,
    )
    return dawn


def breakwater(c):
    k = int(c.tall)
    dawn = stage(c)
    breach = v((0.261, 1.93, 1.777 + k))
    center = v((0.0, 10.57, -52.0))
    if c.name == "divide":
        c.type = 170.0
        # Race the line of the cap into the inspection light. Bias the
        # vertical camera toward the tower so the stack remains in silhouette.
        camera(
            c,
            ((-8.46, 1.09, 2.32 + 1.45 * k), (-25.0, 5.861, -0.8 - 4.1 * k), 52.0 + 4 * k, -5.7),
            (
                (-19.85, 2.71, 4.57 + 1.33 * k),
                (-28.19, 7.543, -3.762 - 4.714 * k),
                51.0 + 6 * k,
                -1.47,
            ),
            aperture=0.052,
            near=0.16,
            far=2800.0,
        )
        c.shadow = (-24.0, 4.0, -0.61, 23.41)
        c.focus = mix(13.71, 15.77, c.u)
        c.fog = (0.027, 0.049, 0.093)
        c.cloud = 1.419
        c.density = 0.0197
        c.key = (0.431, 0.631, 1.116)
        c.horizon = (0.116, 0.174, 0.329)
        c.sun = (-0.961, 0.187, -0.213)
        c.exposure = 0.589
        c.ambient = 0.43
        c.bloom = 0.717
        c.lamp(0, (-19.11, 8.17, 5.367), (433.0, 316.0, 167.0), 2.419, 0.0)
        c.lamp(1, (-31.64, 12.41, -2.333), (163.0, 247.0, 416.0), 3.16, 0.0)
        c.lamp(2, (-41.93, 6.46, 7.143), (374.0, 197.0, 67.0), 0.794, 0.00291)
        c.lamp(3, (-12.216, 6.23, 1.419), (169.0, 177.0, 239.0), 1.117, 0.0)
        c.lamp(4, (-54.91, 6.46, 7.112), (327.0, 171.0, 43.0), 0.716, 0.00147)
        eye, normal = lens_data(c)
        c.lamp(5, eye + normal * 0.241, (91.0, 87.0, 67.0), 0.391, 0.00061)
        c.shade(0, 0.307, (-23.0, 4.343, -1.997), 17.0)
    elif c.name == "berlin":
        c.type = 171.0
        camera(
            c,
            (
                (17.51, 2.351 - 0.911 * k, 16.0 + 19 * k),
                (2.87 - 2.37 * k, 11.884, -49.0),
                28.0 + 6 * k,
                2.31,
            ),
            ((-2.27, 1.392, 12.0 + 19 * k), (0.0, 12.379, -52.0), 29.71 + 7 * k, 0.0),
            aperture=0.098,
            near=0.141,
            far=3100.0,
        )
        c.focus = mix(67.0, 58.0, c.u) + 18 * k
        c.shadow = (0.0, 9.0, -43.0, 39.0)
        c.shade(0, 0.491, (-6.0, 9.0, -52.0), 17.0)
        c.shade(1, 0.633, (9.0, 9.0, -52.0), 17.0)
    elif c.name == "cement":
        c.type = 172.0
        camera(
            c,
            (
                (1.517 - 1.943 * k, 1.9, 3.7 + 0.996 * k),
                (-0.231 - 2.067 * k, 1.772 + 0.144 * k, 0.0),
                49.0 + 4 * k,
                3.7,
            ),
            ((-0.122, 1.476, 2.524 + k), (0.052, 1.562, 0.0), 52.0, 0.0),
            u=mix(c.u, c.u**1.36, k),
            aperture=0.042,
            near=0.119,
        )
        c.shadow = (0.0, 1.67, 0.0, 5.43)
    elif c.name == "fracture":
        c.type = 173.0
        # Continue across the accent without a one-frame jump in the size
        # of the gate. Widen for the falling debris, then bring the frame
        # and focal plane onto the same dolly as the first clear view.
        advance = c.u**1.54
        change = smooth(0.513, 1.0, c.u)
        end = breach + 0.0837 * (center - breach)
        camera(
            c,
            ((-0.77, 1.491, 5.56 + 2.42 * k), (-0.141, 1.987, 0.0), 47.0, -1.45),
            (breach, end, 48.0 + 13 * k, -1.533),
            u=advance,
            aperture=0.023 + 0.008 * change,
            near=0.071,
        )
        c.fov += (6.17 - 2.37 * k) * sin(pi * c.u) ** 2
        c.roll += 1.373 * rad * sin(pi * c.u)
        rack = smooth(0.567, 0.977, c.u)
        c.focus = 1.0 / mix(1.0 / c.focus, 1.0 / float(norm(center - breach)[0]), rack)
        c.shadow = mix(
            v([0.0, 1.63, 0.0, 7.43]), v([0.0, 6.0, -36.0, 47.0]), smooth(0.339, 0.939, c.u)
        )
    else:
        c.type = 174.0
        camera(
            c,
            (breach, center, 48.0 + 13 * k, -1.533),
            ((-2.029, 2.617, -10.65 + 3 * k), (0.0, 9.86, -52.0), 48.51 + 12 * k, 0.3),
            aperture=0.031,
            near=0.153,
        )
        c.shadow = (0.0, 6.0, -36.0, 47.0)
        c.shade(0, 0.631, (-6.0, 9.0, -52.0), 17.0)
    if c.name in ("cement", "fracture"):
        change = smooth(0.331, 0.977, c.u) if c.name == "fracture" else 0.0
        if c.name == "fracture":
            c.shade(0, 0.631, (-6.0, 9.0, -52.0), 17.0)
        else:
            c.shade(4, 0.357, (0.0, 1.63, 0.0), 6.57)
        c.shade(5, 0.183, (0.0, 1.63, 0.0), 6.57)
        c.probe = (8, 0.43 - 0.06 * change, 0.137 - 0.001 * change)
        c.rays = 0.077 + 0.17 * dawn + change * (0.006 + 0.04 * dawn)
        front = mix(
            v([-6.19, 3.74, 2.731, 1.617, 174.0, 104.0, 53.0, 0.00061]), v(c.light[3]), change
        )
        c.light[3] = tuple(front)
        side = mix(
            v([5.213, 4.36, 2.189, 1.317, 97.0, 151.0, 223.0, 0.00037]), v(c.light[4]), change
        )
        c.light[4] = tuple(side)
