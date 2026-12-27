"""West side of the Brandenburg Gate in the late 1980s."""

from abbey_order import *
from abbey_victory import victory

ashlar = mat("ac9a7f", 0.019, 0.764, 0.0, 0.117, 174, 0.0, 0.0)
lintel = mat("c9b797", 0.023, 0.759, 0.0, 0.129, 174, 0.0, 0.0)
joint = mat("786b5d", 0.014, 0.811, 0.0, 0.164, 174, 0.0, 0.0)
metope = mat("a69685", 0.017, 0.749, 0.0, 0.091, 174, 0.0, 1.0)
putty = mat("98876a", 0.038, 0.718, 0.0, 0.107, 174, 0.0, 1.0)
dark = mat("695942", 0.039, 0.773, 0.0, 0.097, 174, 0.0, 0.0)
roof = mat("324644", 0.52, 0.577, 0.0, 0.134, 175)
goldstone = mat("bfa680", 0.024, 0.667, 0.0, 0.121, 174, 0.0, 1.0)


def doric_gate(s, m, wing=False):
    # A true scalloped Doric profile with fillets and entasis. The rings
    # at each drum do not turn the shaft into a stack of loose cylinders.
    n = 160 if not wing else 80
    profile = v(
        [
            (0.926, 0.061),
            (0.922, 0.327),
            (0.911, 1.77),
            (0.889, 4.319),
            (0.871, 6.63),
            (0.843, 8.536),
            (0.807, 10.673),
            (0.767, 12.193),
            (0.74, 12.97),
            (0.736, 13.218),
        ]
    )
    a = np.arange(n) * tau / n
    curve = np.maximum(0.0, np.cos(a * 20) * 0.482 + 0.517) ** 0.671
    xy = profile[:, 0, None] * (1.0 - 0.048 * curve)
    rib = surface(xy * np.cos(a), profile[:, 1, None], -xy * np.sin(a), closed=True)
    s.add(rib, m, ashlar)
    s.add(drum(48, 0.0), m @ T(y=0.101) @ S(0.937, 0.194, 0.937), joint)
    for h in np.arange(1.46, 12.387, 1.329):
        r = np.interp(h, profile[:, 1], profile[:, 0])
        x = r * (1.0 - 0.048 * curve)
        s.add(
            surface(
                (x + 0.005) * np.cos(a),
                v([[h - 0.008], [h + 0.008]]),
                -(x + 0.005) * np.sin(a),
                closed=True,
            ),
            m,
            joint,
        )
    course(
        s,
        m,
        13.196,
        0.779,
        [
            (-0.142, -0.071),
            (-0.079, -0.027),
            (-0.027, 0.073),
            (0.021, 0.071),
            (0.062, -0.023),
            (0.136, 0.068),
            (0.188, 0.076),
            (0.216, -0.013),
            (0.244, 0.081),
            (0.267, 0.096),
            (0.306, 0.074),
            (0.373, 0.116),
            (0.438, 0.177),
            (0.544, 0.221),
            (0.621, 0.243),
            (0.663, 0.229),
        ],
        lintel,
        48,
    )
    dress(s, m, (0.0, 13.986, 0.0), (2.179, 0.313, 2.127), lintel, 0.014)
    dress(s, m, (0.0, 14.206, 0.0), (2.266, 0.151, 2.271), ashlar, 0.014)
    dress(s, m, (0.0, 14.277, 0.0), (2.119, 0.057, 2.127), joint)


def portals(s):
    x = (-14.282, -9.061, -3.84, 3.84, 9.061, 14.282)
    ms = v([T(a, 0, z) for a in x for z in (-4.362, 4.362)])
    doric_gate(s, ms)
    ribs = v([T(a, 0.0, 0.0) for a in x])
    dress(s, ribs, (0.0, 7.127, 0.0), (0.911, 14.273, 8.533), ashlar)
    dress(s, ribs, (0.0, 1.032, 0.0), (1.386, 2.063, 8.571), joint)
    dress(s, ribs, (0.0, 2.139, 0.0), (1.237, 0.174, 8.344), lintel)
    dress(s, ribs, (0.0, 2.239, 0.0), (1.052, 0.067, 8.217), goldstone)
    dress(s, ribs, (0.0, 12.773, 0.0), (1.093, 0.261, 8.419), joint)
    dress(s, ribs, (0.0, 13.024, 0.0), (1.296, 0.271, 8.637), lintel)
    dress(s, ribs, (0.0, 13.867, 0.0), (1.343, 0.587, 8.688), ashlar)
    # Framed carved panels down the sides of each passage.
    sides = place(ribs, [T(x=k * 0.46) @ Y(k * pi * 0.5) for k in (-1, 1)])
    relief = place(sides, [T(0.0, y, 0.0) for y in (4.829, 9.94)])
    dress(s, relief, (0.0, 0.0, 0.023), (4.957, 3.461, 0.151), joint)
    dress(s, relief, (0.0, 0.0, 0.097), (4.674, 3.319, 0.144), metope)
    for k in (-1, 1):
        dress(s, relief, (0.0, k * 1.711, 0.116), (5.171, 0.119, 0.237), lintel)
        dress(s, relief, (2.43 * k, 0.0, 0.127), (0.091, 3.31, 0.247), lintel)
        s.add(
            relief_figure(k, False, 0 if k < 0 else 4),
            relief
            @ T(0.913 * k, -1.43, 0.166)
            @ Z(-k * 0.197)
            @ Y(-k * 0.481)
            @ S(2.093, 2.86, 0.413),
            goldstone,
        )
        disc(s, relief @ T(0.814 * k, 0.147, 0.117), 0.417, 0.356, putty, 14)
    # Deep square coffers in the soffit of each opening.
    for a, b in zip(x, x[1:]):
        w = b - a - 1.189
        ctr = T(0.5 * (a + b), 14.342, 0.0)
        dress(s, ctr, (0.0, -0.041, 0.0), (w + 0.391, 0.21, 9.021), joint)
        bars = place(ctr, [T(z=z) for z in np.linspace(-4.061, 4.061, 9)])
        dress(s, bars, (0.0, -0.241, 0.0), (w + 0.223, 0.261, 0.183), lintel)
        longitudinal = place(ctr, [T(x=x0) for x0 in np.linspace(-w * 0.479, w * 0.479, 5)])
        dress(s, longitudinal, (0.0, -0.242, 0.0), (0.201, 0.263, 8.391), ashlar)
        coffers = place(
            ctr,
            [
                T(x0, -0.144, z0)
                for x0 in np.linspace(-w * 0.364, w * 0.364, 4)
                for z0 in np.linspace(-3.566, 3.566, 8)
            ],
        )
        dress(s, coffers, (0.0, 0.0, 0.0), (0.197 * w, 0.163, 0.761), metope)
        s.add(drum(10, 0), coffers @ T(y=-0.126) @ S(0.127, 0.12, 0.127), lintel)


def attic(s):
    # Triglyphs, relief and mutules under the projecting ledge.
    bands = [
        (14.316, 14.929, 30.684, 10.723, ashlar),
        (14.923, 15.049, 30.969, 10.969, lintel),
        (15.048, 15.114, 31.044, 11.132, metope),
        (15.106, 16.259, 30.483, 10.81, ashlar),
        (16.248, 16.371, 31.217, 11.191, lintel),
        (16.361, 16.436, 31.368, 11.25, joint),
        (16.423, 16.709, 31.851, 11.83, ashlar),
        (16.696, 16.844, 32.083, 12.068, lintel),
        (16.833, 16.942, 32.272, 12.291, putty),
        (16.931, 18.617, 30.264, 10.551, joint),
        (18.612, 18.856, 30.584, 10.712, ashlar),
        (18.844, 18.963, 30.612, 10.921, lintel),
        (18.951, 19.127, 30.877, 11.191, ashlar),
        (19.114, 19.294, 29.014, 10.318, joint),
        (19.273, 19.605, 17.921, 10.211, ashlar),
        (19.576, 19.738, 18.321, 10.273, lintel),
        (19.724, 20.121, 10.263, 9.956, ashlar),
        (20.101, 20.287, 10.741, 10.121, lintel),
        (20.271, 20.399, 10.921, 10.383, joint),
    ]
    for a, b, w, d, color in bands:
        dress(s, I, (0.0, (a + b) * 0.5, 0.0), (w, b - a, d), color, 0.003)
    sides = place(I, [I, Y(pi)])
    grid = place(sides, [T(x, 15.684, 5.429) for x in np.linspace(-14.297, 14.297, 17)])
    filler = place(sides, [T(x, 15.684, 5.416) for x in np.linspace(-13.411, 13.411, 16)])
    dress(s, grid, (0.0, 0.0, 0.0), (0.629, 1.103, 0.297), joint)
    for j in range(3):
        dress(s, grid, ((j - 1) * 0.201, 0.0, 0.161), (0.127, 1.116, 0.074), metope)
    dress(s, grid, (0.0, 0.551, 0.024), (0.721, 0.094, 0.343), lintel)
    dress(s, grid, (0.0, -0.666, 0.171), (0.764, 0.114, 0.219), lintel)
    drops = place(grid, [T(x, -0.779, 0.157) for x in np.linspace(-0.317, 0.317, 6)])
    s.add(drum(7, 0.0), drops @ S(0.043, 0.144, 0.043), goldstone)
    dress(s, filler, (0.0, 0.0, 0.0), (1.071, 0.933, 0.084), metope)
    florette(s, filler @ T(z=0.084) @ S(0.409), goldstone, joint, 7)
    cubes = place(sides, [T(x, 16.469, 5.816) for x in np.linspace(-15.502, 15.502, 51)])
    dress(s, cubes, (0.0, 0.0, 0.0), (0.384, 0.216, 0.617), lintel)
    beads0 = place(cubes, [T(x, -0.157, 0.041) for x in (-0.139, 0.0, 0.139)])
    s.add(drum(6, 0.0), beads0 @ S(0.049, 0.114, 0.057), metope)
    # Attic panels and a central blank field on the west elevation.
    panels = place(sides, [T(k * 9.471, 17.799, 5.293) for k in (-1, 1)])
    dress(s, panels, (0.0, 0.0, 0.0), (10.71, 1.379, 0.163), dark)
    dress(s, panels, (0.0, 0.0, 0.073), (10.47, 1.171, 0.161), metope)
    for y in (-0.611, 0.611):
        dress(s, panels, (0.0, y, 0.157), (10.496, 0.153, 0.177), ashlar)
    roots = place(panels, [T(x, 0.0, 0.167) for x in np.linspace(-4.823, 4.823, 12)])
    florette(s, roots @ S(0.359, 0.441, 0.151), putty, dark, 5)
    frame = sides @ T(0.0, 17.989, 5.347)
    dress(s, frame, (0.0, 0.0, 0.0), (8.291, 2.116, 0.277), joint)
    dress(s, frame, (0.0, 0.0, 0.167), (7.633, 1.876, 0.189), ashlar)
    dress(s, frame, (0.0, 0.0, 0.267), (7.357, 1.609, 0.143), putty)
    dress(s, frame, (0.0, 1.147, 0.174), (8.647, 0.231, 0.381), lintel)
    dress(s, frame, (0.0, 0.0, 0.333), (3.274, 1.324, 0.103), goldstone)
    endcaps = place(frame, [T(x, 0.0, 0.311) for x in (-3.877, 3.877)])
    dress(s, endcaps, (0.0, 0.0, 0.0), (0.33, 2.267, 0.186), metope)
    mill = place(sides, [T(x, 19.321, 5.137) for x in np.linspace(-7.811, 7.811, 31)])
    dress(s, mill, (0.0, 0.0, 0.0), (0.199, 0.391, 0.181), metope)
    s.add(ball(10, 5), mill @ T(y=0.147, z=0.088) @ S(0.123, 0.127, 0.144), putty)


def guardhouses(s):
    side = place(I, [T(x=-24.27), T(x=24.27)])
    dress(s, side, (0.0, 0.174, 0.0), (17.116, 0.359, 10.977), joint)
    dress(s, side, (0.0, 0.393, 0.0), (16.967, 0.106, 10.683), ashlar)
    dress(s, side, (0.0, 4.379, -1.092), (15.629, 7.991, 6.194), ashlar)
    faces = place(side, [T(z=2.013), Y(pi) @ T(z=4.177)])
    rooms = place(faces, [T(x=x) for x in np.linspace(-6.436, 6.436, 5)])
    dress(s, rooms, (0.0, 3.218, 0.041), (1.91, 5.261, 0.137), dark)
    dress(s, rooms, (0.0, 3.144, 0.159), (1.553, 4.957, 0.164), deep)
    dress(s, rooms, (0.0, 5.992, 0.126), (2.163, 0.347, 0.519), lintel)
    dress(s, rooms, (0.0, 6.294, 0.096), (2.391, 0.272, 0.66), ashlar)
    columns = place(side, [T(x, 0.421, 4.409) for x in np.linspace(-7.361, 7.361, 7)])
    doric_gate(s, columns @ S(0.524, 0.551, 0.524), True)
    dress(s, side, (0.0, 8.443, 0.0), (16.879, 0.469, 10.478), ashlar)
    dress(s, side, (0.0, 8.734, 0.0), (16.981, 0.149, 10.768), lintel)
    dress(s, side, (0.0, 9.09, 0.0), (16.771, 0.59, 10.572), joint)
    trig = place(side, [T(x, 9.082, 5.303) for x in np.linspace(-7.871, 7.871, 14)])
    dress(s, trig, (0.0, 0.0, 0.0), (0.391, 0.594, 0.149), ashlar)
    for x in (-0.11, 0.0, 0.11):
        dress(s, trig, (x, 0.0, 0.091), (0.061, 0.517, 0.046), metope)
    dress(s, side, (0.0, 9.489, 0.0), (17.237, 0.234, 11.013), ashlar)
    dress(s, side, (0.0, 9.694, 0.0), (17.496, 0.157, 11.174), lintel)
    # The long low weathered roof, standing seams and stepped gable ends.
    gable = solid([(-8.67, 0.0), (8.67, 0.0), (0.0, 1.483)], 10.967)
    s.add(gable, side @ T(y=9.769), roof)
    ribs = place(side, [T(z=z) for z in np.linspace(-5.347, 5.347, 32)])
    for k in (-1, 1):
        rods(s, ribs, [0.0, 11.296, 0.0], [8.741 * k, 9.808, 0.0], 0.047, seam, 5)
        edge = side @ T(4.316 * k, 10.472, 5.492) @ Z(-0.1713 * k)
        dress(s, edge, (0.0, 0.0, 0.0), (8.846, 0.144, 0.21), roof)
    rods(s, side, [0.0, 11.296, -5.631], [0.0, 11.296, 5.656], 0.141, roof)


def brandenburg(s):
    portals(s)
    attic(s)
    guardhouses(s)
    victory(s)
