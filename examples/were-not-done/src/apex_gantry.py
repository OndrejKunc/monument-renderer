"""The warm-up bridge and its five independently sequenced lamp pairs."""

from apex_park import *


def lights(s):
    nodes = series(np.stack(((np.arange(5) - 2.0) * 0.883, np.zeros(5), np.zeros(5)), axis=1))
    s.add(cube(0.074, 3), nodes @ T(0.0, 5.6235, -0.294) @ S(0.806, 1.357, 0.621), iron)
    s.add(cube(0.071, 3), nodes @ T(0.0, 5.6235, -0.58) @ S(0.761, 1.324, 0.169), carbon)
    s.add(cube(0.031, 2), nodes @ T(0.0, 5.6235, -0.653) @ S(0.691, 1.271, 0.031), inlet)
    face = X(-pi / 2)
    for y in (5.316, 5.931):
        root = nodes @ T(y=y, z=-0.681) @ face
        for radius, z, length, tone in (
            (0.297, 0.0, 0.079, iron),
            (0.284, 0.047, 0.03, alloy),
            (0.277, 0.09, 0.127, gasket),
            (0.258, 0.131, 0.071, carbon),
        ):
            s.add(drum(73, 0.037), root @ T(y=z) @ S(radius, length, radius), tone)
        glass = v([mat("2b0607", 0.41, 0.163, 0.0, 0.017, 198, 4 - i) for i in range(5)])
        s.add(drum(97, 0.041), root @ T(y=0.18) @ S(0.244, 0.047, 0.244), glass)
        s.add(rim(0.042, 97, 8), root @ T(y=0.207) @ S(0.252), inlet)
        s.add(rim(0.013, 97, 7), root @ T(y=0.141) @ S(0.278), metal)
        # Angled rain hoods and visible through-bolts.
        hood = arch(0.288, 0.299, 0.364, 0.057, pi - 0.057, 64)
        s.add(hood, nodes @ T(y=y, z=-0.852), iron)
        s.add(arch(0.288, 0.298, 0.017, 0.058, pi - 0.058, 64), nodes @ T(y=y, z=-1.034), metal)
        for k in (-1.0, 1.0):
            for j in (-1.0, 1.0):
                x = 0.297 * k
                s.add(
                    drum(6, 0.031),
                    nodes @ T(x, y + j * 0.273, -0.671) @ face @ S(0.016, 0.017, 0.016),
                    alloy,
                )
                s.add(
                    drum(8, 0),
                    nodes @ T(x, y + j * 0.273, -0.681) @ face @ S(0.006, 0.006, 0.006),
                    iron,
                )
    for sign in (-1.0, 1.0):
        s.add(cube(0.031, 1), nodes @ T(0.334 * sign, 5.63, -0.677) @ S(0.018, 1.123, 0.013), alloy)
        s.add(drum(24, 0), nodes @ T(0.183 * sign, 6.338, -0.31) @ S(0.043, 0.487, 0.043), alloy)
        s.add(drum(8, 0.037), nodes @ T(0.183 * sign, 6.325, -0.31) @ S(0.071, 0.061, 0.071), iron)
        s.add(drum(14, 0), nodes @ T(0.183 * sign, 6.417, -0.31) @ S(0.061, 0.047, 0.061), metal)
        for z in (-0.523, -0.194):
            s.add(cube(0.041, 2), nodes @ T(0.233 * sign, 6.289, z) @ S(0.066, 0.162, 0.061), iron)
    for j in range(5):
        x = (j - 2.0) * 0.883
        trace(
            s,
            [
                (x, 6.28, -0.109),
                (x + 0.267, 6.319, -0.013),
                (x + 0.301, 6.238, -0.063),
                (x + 0.382, 6.19, -0.187),
                (x + 0.433, 6.313, -0.211),
                (x + 0.493, 6.406, -0.141),
            ],
            0.023,
            rubber,
            23,
            9,
        )
    s.box((0.0, 6.416, -0.227), (4.617, 0.107, 0.764), iron, 0.037)
    s.box((0.0, 6.372, -0.614), (4.631, 0.071, 0.061), alloy, 0.013)


def bridge(s, u, start=False):
    parent = s.parent
    s.under(s.group(basis(u)))
    for k in (-1.0, 1.0):
        s.box((k * 13.264, 0.561, 0.0), (1.144, 1.369, 2.1), concrete, 0.097)
        for z in (-0.676, 0.676):
            s.box((k * 13.268, 3.911, z), (0.517, 6.467, 0.457), iron, 0.037)
        for j in range(5):
            s.beam(
                (k * 13.283, 1.0 + j * 1.173, (-1) ** j * 0.611),
                (k * 13.283, 2.173 + j * 1.173, (-1) ** (j + 1) * 0.611),
                0.156,
                0.156,
                alloy,
            )
        s.box((k * 12.98, 3.691, 0.0), (0.18, 5.753, 1.79), navy, 0.029)
        s.box((k * 12.871, 3.681, -0.711), (0.059, 5.747, 0.139), amber, 0.017)
        for j in (-1.0, 1.0):
            s.box((k * 13.227, 3.677, 0.961 * j), (0.861, 5.811, 0.241), navy, 0.031)
            s.box((k * 13.204, 3.721, 1.073 * j), (0.168, 5.729, 0.017), amber, 0.017)
    # Open underside, maintenance rails, cross-braced service deck and lamps.
    s.box((0.0, 7.452, 0.0), (27.294, 1.896, 1.298), iron, 0.031)
    s.box((0.0, 6.491, 0.0), (27.466, 0.131, 1.491), alloy, 0.023)
    s.box((0.0, 8.483, 0.0), (27.577, 0.111, 1.546), alloy, 0.03)
    top = series(
        np.stack([np.linspace(-13.43, 13.43, 21), np.full(21, 8.711), np.zeros(21)], axis=1)
    )
    s.add(drum(7, 0), top @ T(y=0.31, z=0.673) @ S(0.034, 1.131, 0.034), fence)
    for y in (8.967, 9.491):
        s.link((-13.479, y, 0.673), (13.479, y, 0.673), 0.0371, fence, 9)
    for z in (-0.711, 0.711):
        s.link((-13.479, 6.398, z), (13.479, 6.398, z), 0.0471, iron, 9)
    for j in range(20):
        x = -13.41 + 1.341 * j
        p = (-1) ** j
        s.beam((x, 6.373, p * 0.711), (x + 1.341, 6.373, -p * 0.711), 0.041, 0.051, alloy)
    for k in (-1.0, 1.0):
        m = Y(0.0 if k > 0.0 else pi)
        s.add(
            cube(0.021, 1),
            m @ T(y=7.447, z=0.691) @ S(27.649, 1.879, 0.14),
            mat("0a2462", 0.071, 0.526, 0.0, 0.059, 197),
        )
        for y in (6.59, 8.311):
            s.add(cube(0.011, 1), m @ T(y=y, z=0.769) @ S(27.677, 0.051, 0.035), amber)
        for sign in (-1.0, 1.0):
            for j in range(6):
                a = T(sign * (8.376 + j * 0.718), 7.461, 0.776)
                s.add(cube(0), m @ a @ Z(-sign * 0.416) @ S(0.237, 1.411, 0.026), amber)
            s.add(cube(0.08, 2), T(sign * 8.01, 6.231, 0.0) @ S(3.43, 0.197, 0.643), iron)
            s.add(cube(0.039, 2), T(sign * 8.01, 6.112, 0.0) @ S(3.13, 0.061, 0.483), ice)
        if start:
            obj, w = legend("EUROPE", 0.143, 809, font)
            s.add(
                obj,
                m @ T(y=7.453, z=0.782) @ S(3.736 / w, 0.791 / np.ptp(obj.data[:, 1]), 0.033),
                white_shell,
            )
            for d in (-1.0, 1.0):
                rings(s, m @ T(d * 2.716, 7.431, 0.781), 0.571, amber)
        else:
            rings(s, m @ T(0.0, 7.434, 0.781), 0.667, amber)
            for d in (-1.0, 1.0):
                for i in range(4):
                    width = 5.26 - 0.691 * i
                    s.add(
                        cube(0),
                        m
                        @ T(x=d * (2.013 + width * 0.5), y=7.037 + i * 0.257, z=0.781)
                        @ Z(d * 0.031)
                        @ S(width, 0.079, 0.014),
                        white_shell if i < 2 else amber,
                    )
    if start:
        lights(s)
    s.under(parent)


gasket = mat("12161a", 0.431, 0.521, 0.0, 0.146)
