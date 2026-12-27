"""Curved workstation lip and service cartridge rails, in the EVA bay."""

from kepler_shop import *


RADIUS = 1.963
DEPTH = 0.164
END = asin(0.867 / RADIUS)


def seat(x, y, z):
    a = asin(x / RADIUS)
    return T((RADIUS - z) * sin(a), y, DEPTH + RADIUS - (RADIUS - z) * cos(a)) @ Y(-a)


def profile(shelf, y0, y1, inner, outer, fillet):
    # A bent extrusion with planar shoulders and explicit returns at both ends.
    duration, angle = shelf
    r = min(fillet, (y1 - y0) * 0.473, (outer - inner) * 0.473)
    azimuth = np.linspace(
        angle - duration * 0.5, angle + duration * 0.5, max(8, ceil(duration * 73))
    )
    pts = [
        (inner, y0 + r),
        (inner + r, y0),
        (outer - r, y0),
        (outer, y0 + r),
        (outer, y1 - r),
        (outer - r, y1),
        (inner + r, y1),
        (inner, y1 - r),
    ]
    pieces = []
    for i, (z, y) in enumerate(pts):
        z1, y2 = pts[(i + 1) % len(pts)]
        a = np.array([RADIUS - z, RADIUS - z1])[:, None]
        b = np.array([y, y2])[:, None]
        p = a * np.sin(azimuth)
        q = DEPTH + RADIUS - a * np.cos(azimuth)
        pieces.append(
            surface(p, b, q, uv=np.stack(np.broadcast_arrays(azimuth * RADIUS, b), axis=-1))
        )
    for aim in (azimuth[0], azimuth[-1]):
        p = v(
            [[(RADIUS - z) * sin(aim), y, DEPTH + RADIUS - (RADIUS - z) * cos(aim)] for z, y in pts]
        )
        faces = np.array([[0, j, j + 1] for j in range(1, len(pts) - 1)])
        pieces.append(Shape(p, faces))
    return join(*pieces)


def arc(s, coat, y, base, h, d, bevel=0.004, width=None, x=0.0):
    width = width or END * 2 * RADIUS
    bounds = (width / RADIUS, asin(x / RADIUS))
    q = profile(bounds, y - 0.5 * h, y + 0.5 * h, base - 0.5 * d, base + 0.5 * d, bevel)
    s.add(q, I, coat)


def arcfoil(s, center, width, height, y, depth, seed):
    # A removable, pinned quilt wraps the curve underneath the levers.
    x, z, t = pleats(width, height, seed)
    a = asin(center / RADIUS) + x / RADIUS
    r = RADIUS - depth - 0.54 * t
    q = surface(r * np.sin(a), z + y, DEPTH + RADIUS - r * np.cos(a), uv=np.stack((x, z), axis=-1))
    s.add(q, I, mirrored)


def latch(s, m, k):
    # Over-centre captive latch. The link sits proud of the curved enclosure.
    body = [
        (-0.059, -0.091),
        (-0.046, -0.104),
        (0.046, -0.104),
        (0.059, -0.091),
        (0.059, 0.071),
        (0.037, 0.101),
        (-0.037, 0.101),
        (-0.059, 0.071),
    ]
    s.add(solid(body, 0.019), m, iron)
    box(s, m @ T(0.0, 0.017, 0.007), 0.091, 0.161, 0.027, dural, 0.079)
    t = m @ T(0.0, -0.013, 0.023)
    box(s, t, 0.071, 0.091, 0.029, graphite, 0.057)
    rod(s, t, [-0.061, 0.043, 0.039], [0.061, 0.043, 0.039], 0.017, alloy, 24)
    rod(s, t, [-0.047, 0.043, 0.039], [0.047, 0.043, 0.039], 0.021, iron, 24)
    top = t @ T(0.0, 0.011, 0.049) @ X(-0.091)
    box(s, top, 0.061, 0.099, 0.026, satin, 0.093)
    box(s, top @ T(0.0, 0.009, 0.013), 0.041, 0.039, 0.009, iron, 0.041)
    box(s, top @ T(0.0, 0.009, 0.017), 0.031, 0.033, 0.007, rust if k < 0 else amber, 0.037)
    for sign in (-1, 1):
        screws(s, m @ T(0.037 * sign, -0.077, 0.013), 0.0083, satin, True)
        rod(s, m, [0.036 * sign, -0.069, 0.026], [0.036 * sign, -0.109, 0.066], 0.0079, indium, 10)
    rod(s, m, [-0.036, -0.109, 0.066], [0.036, -0.109, 0.066], 0.0083, satin, 12)


def collet(s, m, k):
    # Flanged high-pressure connection with a dust cap and retainer braid.
    disk(s, m, 0.069, 0.023, graphite, 36)
    disk(s, m @ T(0.0, 0.0, 0.013), 0.064, 0.023, dural, 32, 0.041)
    bolts(s, m @ T(0.0, 0.0, 0.026), 0.051, 8, 0.0063, iron)
    disk(s, m @ T(0.0, 0.0, 0.037), 0.039, 0.044, iron, 24, 0.067)
    ring(s, m @ T(0.0, 0.0, 0.061), 0.031, 0.043, 0.017, gilt, 32)
    rolled(s, m @ T(0.0, 0.0, 0.071), 0.037, 0.0047, indium, 32)
    disk(s, m @ T(0.0, 0.0, 0.079), 0.031, 0.017, indigo if k < 0 else graphite, 32, 0.061)
    box(s, m @ T(0.0, 0.0, 0.089), 0.039, 0.013, 0.013, alloy, 0.137)
    pipe(
        s,
        m,
        [
            (0.0, -0.031, 0.039),
            (0.007 * k, -0.079, 0.066),
            (0.031 * k, -0.073, 0.099),
            (0.019 * k, -0.041, 0.106),
            (0.011 * k, -0.017, 0.087),
        ],
        0.0021,
        bronze,
        7,
    )


def coaming(s):
    # The inward return extends above the cut line, even from the portrait
    # camera. Between the inner seal and the hero's legs is a clear gap.
    arc(s, carbon, -1.117, 0.034, 0.439, 0.061, 0.011)
    arc(s, iron, -0.949, 0.044, 0.131, 0.083, 0.012)
    arc(s, seal, -0.899, 0.027, 0.039, 0.059, 0.011)
    arc(s, dural, -0.906, 0.053, 0.041, 0.107, 0.009)
    arc(s, alloy, -0.882, 0.021, 0.027, 0.041, 0.0041)
    arc(s, graphite, -0.881, 0.053, 0.021, 0.027, 0.0037)
    arc(s, satin, -0.887, 0.089, 0.023, 0.041, 0.0041)
    arc(s, indigo, -0.912, 0.107, 0.021, 0.009, 0.0023)
    arc(s, satin, -0.941, 0.091, 0.019, 0.016, 0.0047)
    arc(s, graphite, -0.953, 0.083, 0.014, 0.017, 0.0031)
    arc(s, bronze, -0.965, 0.083, 0.011, 0.017, 0.0021)
    arc(s, iron, -1.271, 0.071, 0.087, 0.071, 0.009)
    arc(s, alloy, -1.293, 0.106, 0.019, 0.021, 0.0047)
    for x in np.linspace(-0.793, 0.793, 21):
        screws(s, seat(x, -0.875, 0.043) @ X(-pi * 0.5), 0.0043, iron, True)
        screws(s, seat(x, -0.91, 0.113), 0.0051, alloy, True)
    # A centre cartridge and a pair of quieter insulated lockers. All three
    # keep the circular pressure-wall profile and have captive fastening.
    arc(s, alloy, -1.116, 0.077, 0.291, 0.033, 0.007, 0.629)
    arc(s, seal, -1.116, 0.097, 0.261, 0.017, 0.004, 0.597)
    arc(s, grey, -1.116, 0.111, 0.243, 0.021, 0.004, 0.571)
    for k in (-1, 1):
        x = 0.603 * k
        arcfoil(s, x, 0.531, 0.269, -1.113, 0.081, 71 + k)
        for z in (0.401, 0.831):
            t = seat(k * z, -1.113, 0.092)
            box(s, t, 0.071, 0.293, 0.051, alloy, 0.107)
            box(s, t @ T(0.0, 0.0, 0.033), 0.044, 0.263, 0.031, iron, 0.087)
            screws(s, t @ T(0.0, 0.0, 0.051) @ Z(pi * 0.5) @ line(3, 0.106), 0.0079, satin, True)
        latch(s, seat(k * 0.58, -1.087, 0.136), k)
        collet(s, seat(k * 0.174, -1.099, 0.129), k)
        for h in (-1.213, -1.021):
            screws(s, seat(k * 0.249, h, 0.127), 0.0081, iron, True)
        # Strap anchors, set clear of the service hose couplings.
        t = seat(k * 0.317, -1.03, 0.099)
        box(s, t, 0.039, 0.151, 0.034, alloy, 0.091)
        box(s, t @ T(0.0, 0.019, 0.021), 0.041, 0.063, 0.029, indigo, 0.071)
        rolled(s, t @ T(0.0, -0.011, 0.033) @ X(0.261), 0.029, 0.0063, satin, 32)
    t = seat(0.0, -1.127, 0.131)
    box(s, t, 0.141, 0.174, 0.017, iron, 0.083)
    box(s, t @ T(0.0, 0.0, 0.009), 0.129, 0.161, 0.019, black, 0.091)
    vent = t @ Z(pi * 0.5) @ line(9, 0.0167) @ Z(-pi * 0.5)
    box(s, vent @ T(0.0, 0.0, 0.019) @ X(0.419), 0.111, 0.007, 0.014, alloy, 0.071)
    # Four exposed pressure lugs and the pair of retaining pins.
    for sign in (-1, 1):
        t = seat(0.474 * sign, -0.917, 0.077)
        box(s, t, 0.103, 0.071, 0.089, graphite, 0.047)
        box(s, t @ T(0.0, 0.017, 0.039), 0.091, 0.053, 0.037, alloy, 0.071)
        box(s, t @ T(0.0, 0.019, 0.067), 0.073, 0.027, 0.029, satin, 0.079)
        screws(s, t @ T(0.0, 0.019, 0.081) @ line(2, 0.053), 0.0051, iron)
        t = seat(sign * 0.197, -0.907, 0.096)
        box(s, t, 0.093, 0.049, 0.043, dural, 0.057)
        rod(s, t, [-0.034, 0.0, 0.017], [0.034, 0.0, 0.017], 0.013, graphite, 20)
        rod(s, t, [-0.021, 0.0, 0.017], [0.021, 0.0, 0.017], 0.0145, satin, 20)


def cradle(s):
    box(s, T(0.0, -1.339, 0.0), 1.759, 0.119, 0.871, iron, 0.047)
    box(s, T(0.0, -1.307, 0.0), 1.641, 0.137, 0.829, dural, 0.027)
    # The spine below the backpack carries the forearm pivot and pipes.
    box(s, T(0.0, -1.147, -0.429), 1.714, 0.347, 0.091, iron, 0.037)
    box(s, T(0.0, -1.112, -0.399), 1.657, 0.279, 0.079, carbon, 0.041)
    rod(s, I, [-0.839, -0.967, -0.387], [0.839, -0.967, -0.387], 0.029, satin, 20)
    rod(s, I, [-0.841, -1.046, -0.347], [0.841, -1.046, -0.347], 0.031, graphite, 20)
    for k in (-1, 1):
        for x in (0.349, 0.591, 0.801):
            t = T(k * x, -1.107, -0.327)
            box(s, t, 0.051, 0.267, 0.089, alloy, 0.071)
            screws(s, t @ T(0.0, 0.0, 0.046) @ Z(pi * 0.5) @ line(2, 0.191), 0.011, iron)
        box(s, T(0.817 * k, -1.113, -0.043), 0.117, 0.419, 0.803, iron, 0.067)
        box(s, T(0.831 * k, -0.917, -0.021), 0.091, 0.077, 0.739, alloy, 0.057)
        box(s, T(0.831 * k, -1.013, -0.079), 0.099, 0.157, 0.632, grey, 0.031)
        box(s, T(0.777 * k, -0.959, 0.336), 0.169, 0.167, 0.138, iron, 0.037)
        # Recessed load strut. A bolted clevis carries the stay into the
        # side panel, with the upper pin tied into the backpack spine.
        a = v([k * 0.741, -1.197, 0.371])
        b = v([k * 0.749, -0.961, -0.319])
        rod(s, I, a, b, 0.023, iron, 14)
        rod(s, I, mix(a, b, 0.766), mix(a, b, 0.917), 0.024, alloy, 14)
        for t in (0.739, 0.931):
            rod(s, I, mix(a, b, t), mix(a, b, t + 0.021), 0.029, dural, 16)
        p = T(mix(a, b, 0.683)) @ Y(-k * pi * 0.5)
        box(s, p, 0.117, 0.093, 0.069, grey, 0.087)
        box(s, p @ T(0.0, 0.0, 0.031), 0.103, 0.091, 0.029, iron, 0.117)
        disk(s, p @ T(0.0, 0.0, 0.047), 0.033, 0.019, alloy, 28, 0.067)
        screws(s, p @ T(0.0, 0.0, 0.059), 0.017, graphite, True)
        p = T(k * 0.771, -0.971, -0.323)
        box(s, p, 0.137, 0.127, 0.097, iron, 0.073)
        box(s, p @ T(0.0, 0.0, 0.049), 0.131, 0.073, 0.029, alloy, 0.093)
        screws(s, p @ T(0.0, 0.0, 0.067) @ line(2, 0.081), 0.011, graphite, True)
        surface_plate = T(k * 0.831, -0.871, -0.017)
        box(s, surface_plate, 0.079, 0.019, 0.669, dural, 0.071)
        box(s, surface_plate @ T(0.0, 0.007, 0.0), 0.071, 0.011, 0.634, iron, 0.043)
        plugs = surface_plate @ T(0.0, 0.013, 0.0) @ X(-pi * 0.5) @ Z(pi * 0.5) @ line(6, 0.103)
        screws(s, plugs, 0.0091, alloy, True)
        box(s, T(k * 0.744, -1.163, -0.071), 0.093, 0.261, 0.591, graphite, 0.071)
        for x in (0.404, 0.647):
            rod(s, I, [x * k, -1.17, 0.23], [x * k, -1.177, -0.429], 0.039, alloy)
    coaming(s)
