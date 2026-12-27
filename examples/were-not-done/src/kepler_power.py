"""Orbital lattice, bus switching equipment and roll-out photovoltaic blankets."""

from kepler_shop import *


LENGTH = 20.391
BOOMS = (-17.317, -8.713, 19.37)
CELL_COLS = 19
CELL_ROWS = 11
CELL_PAINT = paint("133269", 0.517, 0.221, 543, CELL_COLS, CELL_ROWS)


def junction(s):
    # The truss enters two sockets either side of the pressurised node.
    p = STATION
    disk(s, p, 1.719, 3.719, grey, 16)
    for k in (-1, 1):
        m = p @ T(k * 1.697, 0.0, 0.0) @ Y(k * pi * 0.5)
        disk(s, m, 1.411, 0.434, graphite, 8)
        disk(s, m @ T(0.0, 0.0, 0.117), 1.389, 0.29, alloy, 8)
        box(s, m @ T(0.0, 0.0, 0.167), 1.847, 1.847, 0.217, iron, 0.047)
        box(s, m @ T(0.0, 0.0, 0.317), 1.783, 1.783, 0.091, dural, 0.043)
        root = p @ T(0.0, 0.0, k * 1.771) @ Y(pi * 0.5 * (1.0 - k))
        if k > 0:
            root = root @ S(0.757, 0.757, 1.0)
        disk(s, root, 1.931, 0.211, alloy, 48)
        ring(s, root @ T(0.0, 0.0, 0.127), 1.687, 2.073, 0.161, indium)
        bolts(s, root @ T(0.0, 0.0, 0.221), 1.937, 28, 0.041, iron)
    upper = p @ T(0.0, 1.57) @ X(-pi * 0.5)
    disk(s, upper, 1.071, 0.613, iron)
    disk(s, upper @ T(0.0, 0.0, 0.347), 1.131, 0.219, porcelain)
    disk(s, upper @ T(0.0, 0.0, 0.489), 0.951, 0.174, dural)
    ring(s, upper @ T(0.0, 0.0, 0.619), 0.779, 0.891, 0.187, satin)
    bolts(s, upper @ T(0.0, 0.0, 0.553), 0.927, 20, 0.037, iron)


def backbone(s, k):
    # Open, double-Warren structural frame. The camera can see right through
    # to the inner wiring decks and the diagonal bracing on the opposite web.
    tr = STATION @ Y((1.0 - k) * pi * 0.5)
    r = 0.833
    n = 10
    size = LENGTH - 1.837
    span = size / n
    x0 = 1.837
    front = tr @ T((x0 + LENGTH) * 0.5)
    joints = front @ line(n + 1, span)
    for i in range(4):
        side = tr @ X(i * pi * 0.5)
        post = joints @ X(i * pi * 0.5)
        edge = front @ X(i * pi * 0.5) @ T(0.0, r, r)
        rod(s, edge, [-size * 0.5, 0.0, 0.0], [size * 0.5, 0.0, 0.0], 0.084, alloy, 12)
        box(s, edge @ T(0.0, 0.069), size, 0.047, 0.117, dural)
        box(s, edge @ T(0.0, 0.076), size, 0.019, 0.131, porcelain)
        box(s, post @ T(0.0, r, r), 0.226, 0.229, 0.207, iron, 0.057)
        box(s, post @ T(0.0, r, r + 0.061), 0.171, 0.177, 0.129, dural, 0.037)
        rod(s, post, [0.0, r, r], [0.0, -r, r], 0.043, alloy, 8)
        face = post @ T(0.0, r, r + 0.129)
        screws(s, chain_m(face, line(2, 0.097)), 0.026, graphite)
        # Separate diagonal knuckles in each frame bay.
        for phase in (0, 1):
            t = (
                side
                @ T(x0 + (0.5 + phase) * span)
                @ T((n * 0.5 - 1) * span)
                @ line(n // 2, span * 2.0)
            )
            y = r if (i + phase) % 2 else -r
            a = v([-span * 0.5, y, r])
            b = v([span * 0.5, -y, r])
            rod(s, t, a, b, 0.056, porcelain if i == 0 else dural, 9)
            for x1, x2 in ((0.043, 0.121), (0.879, 0.957)):
                rod(s, t, mix(a, b, x1), mix(a, b, x2), 0.069, iron, 9)
    # Continuous aft data tray. Two narrower service rails span the front.
    box(s, front @ T(0.0, -0.619, -0.433), size, 0.117, 0.591, graphite)
    box(s, front @ T(0.0, -0.539, -0.427), size, 0.061, 0.551, alloy)
    for index, col in enumerate((iron, dural, bronze, gilt)):
        z = -0.63 + 0.123 * index
        rod(s, tr, [x0, -0.488, z], [LENGTH, -0.488, z], 0.053, col, 9)
    for j in (-1, 1):
        face = front @ T(0.0, j * 0.611, 0.91)
        box(s, face, size, 0.077, 0.089, satin)
        rod(
            s,
            face,
            [-0.5 * size, -0.074 * j, 0.0],
            [0.5 * size, -0.074 * j, 0.0],
            0.031,
            bronze if j > 0 else graphite,
            9,
        )
        clamps = joints @ T(0.0, j * 0.639, 0.913)
        box(s, clamps, 0.091, 0.441, 0.093, alloy)
        screws(s, clamps @ T(0.0, -0.103 * j, 0.051), 0.021, dural)
    # External switching and thermal packs seat against the structural web.
    for i in (1, 4, 8) if k > 0 else (3, 6):
        p = tr @ T(x0 + span * (i + 0.5), -0.11, 1.016)
        box(s, p, span - 0.113, 0.919, 0.389, iron, 0.079)
        box(s, p @ T(0.0, 0.0, 0.127), span - 0.143, 0.916, 0.271, dural, 0.053)
        wrap(s, p @ T(-0.391, 0.0, 0.293), 0.81, 0.863, kapton, 13 + i)
        t = p @ T(0.417, 0.0, 0.297)
        box(s, t, 0.687, 0.834, 0.137, graphite, 0.057)
        box(s, t @ T(0.0, 0.0, 0.031) @ line(7, 0.081), 0.043, 0.784, 0.129, grey)
    # Fold-over grab handles clear the array hinges and transfer bearings.
    for i in range(10):
        x = x0 + (i + 0.5) * span
        if min(abs(x * k - b) for b in BOOMS) < 0.94:
            continue
        m = tr @ T(x, r + 0.103, 0.811) @ X(-pi * 0.5)
        gait(s, m, 0.94, 0.181, 0.027, alloy)
    t = tr @ T(LENGTH)
    box(s, t, 0.271, 1.81, 1.813, dural, 0.047)
    box(s, t @ T(0.151), 0.234, 1.637, 1.634, iron, 0.037)
    for j in (-1, 1):
        wrap(s, t @ T(0.291, j * 0.411, 0.0) @ Y(pi * 0.5), 1.539, 0.719, mirrored, 17 + j)


@lru_cache(1)
def film():
    u, vv = np.meshgrid(np.linspace(0.0, 1.0, 27), np.linspace(0.0, 1.0, 17))
    warp = np.sin(u * pi) * np.sin(vv * pi)
    p = 0.034 + (0.041 + 0.013 * np.cos(u * 4.0 * pi) + 0.011 * np.sin(vv * pi * 3.0)) * warp
    return surface((u - 0.5) * 3.081, (vv - 0.5) * 1.739, p, uv=np.stack((u, vv), axis=-1))


def wing(s, index, x):
    # A two-sided roll-out array on a driven azimuth spindle. The long
    # central beam carries the tension drums, electrical feeders and pivots.
    handed = -1 if x > 0.0 else 1
    base = STATION @ T(x, 0.0, 0.0) @ Z(pi if handed < 0 else 0.0)
    box(s, base, 1.483, 1.937, 1.887, iron, 0.069)
    box(s, base @ T(0.0, 0.021, 0.0), 1.394, 1.827, 1.941, grey, 0.031)
    wrap(s, base @ T(0.0, 0.109, 0.987), 1.137, 1.127, kapton, 23 + index)
    dial = base @ T(0.0, 1.137) @ X(-pi * 0.5)
    for r, z, d, coat in [
        (0.759, -0.191, 0.177, dural),
        (0.634, 0.011, 0.217, graphite),
        (0.797, 0.091, 0.081, indium),
        (0.617, 0.223, 0.171, alloy),
        (0.647, 0.334, 0.11, gilt),
        (0.444, 0.493, 0.287, iron),
    ]:
        disk(s, dial @ T(0.0, 0.0, z), r, d, coat, 32)
    bolts(s, dial @ T(0.0, 0.0, 0.137), 0.717, 19, 0.031, satin)
    deploy = (
        base
        @ T(0.0, 1.623)
        @ Y(handed * (2.61 + 0.717 * (index - 1)) * rad)
        @ X(-handed * 2.51 * rad)
    )
    box(s, deploy @ T(0.0, 0.317), 0.791, 0.637, 0.817, grey, 0.067)
    box(s, deploy @ T(0.0, 0.47), 7.017, 0.429, 0.437, graphite, 0.047)
    head = deploy @ T(0.0, 0.59) @ line(2, 3.519)
    rod(s, head, [-1.714, 0.0, 0.0], [1.714, 0.0, 0.0], 0.186, dural, 28)
    rod(s, head, [-1.591, 0.0, 0.0], [1.591, 0.0, 0.0], 0.197, iron, 28)
    n = 11
    pitch = 1.821
    size = pitch * n
    root = deploy @ T(0.0, 0.793 + 0.5 * size)
    box(s, root, 0.189, size + 0.311, 0.236, alloy)
    box(s, root @ T(0.0, 0.0, 0.123), 0.088, size, 0.047, iron)
    box(s, root @ T(0.0, 0.0, 0.139) @ line(2, 0.057), 0.027, size, 0.027, gilt)
    # Integrated flexspline hinges. There is real space between segments.
    panels = chain_m(root @ line(2, 3.467), Z(pi * 0.5) @ line(n, pitch) @ Z(-pi * 0.5))
    s.add(film(), panels, CELL_PAINT)
    box(s, panels, 3.129, 1.787, 0.036, carbon)
    for side in (-1, 1):
        t = panels @ T(1.551 * side, 0.0, 0.017)
        box(s, t, 0.033, 1.787, 0.077, gilt)
        box(s, panels @ T(0.0, side * 0.886, 0.023), 3.079, 0.023, 0.049, bronze)
        cr = panels @ T(1.611 * side, 0.0)
        box(s, cr, 0.031, pitch, 0.093, dural)
        box(s, cr @ T(0.0, 0.0, 0.057), 0.019, pitch, 0.037, iron)
        box(s, cr @ T(0.0, pitch * 0.5, 0.014), 0.141, 0.089, 0.079, satin)
    # The electrical joint is distinct from the deployment hinge. Two
    # braided current links cross the joint under the blanket spar.
    for side in (-1, 1):
        p = panels @ T(side * 0.997, -0.897, 0.063)
        box(s, p, 0.293, 0.074, 0.027, bronze)
        box(s, p @ T(0.0, 0.0, 0.017), 0.183, 0.041, 0.019, gilt)
        box(s, p @ T(0.0, 0.039, -0.049), 0.361, 0.137, 0.073, iron)
        box(s, chain_m(p @ T(0.0, 0.073, 0.014), line(4, 0.057)), 0.029, 0.073, 0.017, satin)
    # A thin running rail, glinting at grazing angles, spans each pair.
    links = root @ Z(pi * 0.5) @ line(n + 1, pitch) @ Z(-pi * 0.5)
    box(s, links, 0.543, 0.079, 0.173, graphite)
    box(s, links @ T(0.0, 0.0, 0.103), 0.429, 0.043, 0.041, dural)
    box(s, chain_m(links @ T(0.0, 0.0, 0.121), line(2, 0.297)), 0.061, 0.059, 0.071, bronze)
    for side in (-1, 1):
        end = root @ T(side * 1.744, size * 0.5)
        box(s, end, 3.483, 0.219, 0.213, iron)
        box(s, end @ T(0.0, 0.003, 0.073), 3.437, 0.169, 0.149, dural)


def cradle(s):
    # The suspended laboratory has a physical load path back to the truss.
    for i in range(5):
        x = 2.173 + i * 1.824
        p = STATION @ T(x)
        for k in (-1, 1):
            x0 = k * 0.119
            a = v([x0, -0.731, k * 0.714])
            b = v([0.0, -0.737, k * 0.691])
            b1 = v([0.0, -2.222, 1.67 + 0.94 * k])
            b2 = v([k * 0.584, -2.059, 1.67 + 0.70 * k])
            rod(s, p, a, b1, 0.117, alloy, 11)
            rod(s, p, b, b2, 0.074, dural, 9)
        box(s, p @ T(0.0, -1.861, 1.517), 0.693, 0.319, 1.261, iron, 0.031)
        box(s, p @ T(0.0, -1.704, 1.519), 0.617, 0.137, 1.067, satin)
        pipe(
            s,
            p,
            [(0.0, -0.71, 0.89), (0.0, -1.243, 1.391), (0.0, -1.367, 1.97), (0.0, -1.829, 2.21)],
            0.051,
            bronze,
            9,
            3,
        )


def platform(s):
    junction(s)
    for k in (-1, 1):
        backbone(s, k)
    cradle(s)
    for j, x in enumerate(BOOMS):
        wing(s, j, x)
