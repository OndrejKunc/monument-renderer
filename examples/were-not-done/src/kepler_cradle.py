"""Manipulator, movable EVA work fixture and the ends of the safety rail.
The grab rail itself belongs to the suit department. The fixture accepts
its 32 mm outside diameter at x = ±751 mm.
"""

from kepler_shop import *
from aero_skin import hinge


def fitting(s, k):
    x = k * HAND_ATTACH
    head = T(x, HAND_HEIGHT, HAND_DEPTH)
    # Captive collet with a closed outside cap. Keep the graspable tube
    # free of clamps everywhere inboard of the prescribed 730 mm line.
    axle = head @ Y(k * pi * 0.5)
    ring(s, axle @ T(0.0, 0.0, -0.013), 0.0157, 0.023, 0.013, indium, 36)
    ring(s, axle @ T(0.0, 0.0, 0.004), 0.0159, 0.029, 0.026, iron, 36)
    ring(s, axle @ T(0.0, 0.0, 0.011), 0.0157, 0.031, 0.011, alloy, 36)
    disk(s, axle @ T(0.0, 0.0, 0.021), 0.027, 0.007, indium, 32)
    screws(s, axle @ T(0.0, 0.0, 0.026), 0.0093, graphite, True)
    # Outboard post with a side gusset and a short triangulating strut.
    box(s, head @ T(0.0, -0.041, -0.004), 0.039, 0.061, 0.041, alloy, 0.137)
    rod(s, head, [0.0, -0.057, 0.0], [0.0, -0.284, 0.0], 0.021, iron, 20)
    rod(s, head, [0.0, -0.097, 0.0], [0.0, -0.224, 0.0], 0.023, dural, 20)
    for y in (-0.091, -0.233):
        rod(s, head, [0.0, y - 0.0071, 0.0], [0.0, y + 0.0071, 0.0], 0.0241, indium, 20)
    # A two-piece lock over the outside of the collet. The pivot for the
    # diagonal stay below it sits just behind the round vertical post.
    cap = head @ T(0.0, -0.041, 0.014)
    box(s, cap, 0.039, 0.037, 0.019, iron, 0.123)
    box(s, cap @ T(0.0, 0.0, 0.009), 0.033, 0.031, 0.009, dural, 0.043)
    screws(s, cap @ T(0.0, 0.0, 0.014) @ line(2, 0.019), 0.0051, graphite, True)
    box(s, cap @ T(0.0, -0.009, 0.013), 0.011, 0.0037, 0.003, amber, 0.117)
    cheek = axle @ T(k * 0.019, -0.043, 0.019)
    box(s, cheek, 0.057, 0.029, 0.017, alloy, 0.197)
    disk(s, cheek @ T(k * 0.013, 0.0, 0.013), 0.014, 0.011, iron, 24, 0.073)
    disk(s, cheek @ T(k * 0.013, 0.0, 0.019), 0.011, 0.007, indium, 24, 0.076)
    screws(s, cheek @ T(k * 0.013, 0.0, 0.024), 0.0063, graphite, True)
    # The axial thrust nut and its spring retainer.
    ring(s, axle @ T(0.0, 0.0, 0.024), 0.016, 0.023, 0.007, iron, 32)
    rolled(s, axle @ T(0.0, 0.0, 0.026), 0.019, 0.0017, gilt, 32)
    mount = head @ T(0.0, -0.071, 0.0) @ X(-pi * 0.5)
    disk(s, mount, 0.023, 0.011, indigo, 28)
    ring(s, mount @ T(0.0, 0.0, -0.007), 0.021, 0.023, 0.004, bronze, 28)
    shoe = head @ T(0.0, -0.284)
    box(s, shoe, 0.077, 0.113, 0.093, graphite, 0.057)
    box(s, shoe @ T(0.0, 0.0, 0.029), 0.073, 0.106, 0.064, grey, 0.031)
    screws(s, shoe @ T(0.0, 0.0, 0.063) @ Z(pi * 0.5) @ line(2, 0.051), 0.011, alloy, True)
    a = v([0.0, -0.041, -0.017])
    b = v([k * 0.013, -0.407, -0.717])
    rod(s, head, a, b, 0.0181, satin, 14)
    for u in (0.109, 0.881):
        rod(s, head, mix(a, b, u), mix(a, b, u + 0.061), 0.024, iron, 14)


def deck(s):
    from kepler_platform import cradle

    cradle(s)
    for k in (-1, 1):
        fitting(s, k)


def wrist(s, m, r):
    # Axis of the actuator is +Z. End covers on both cheeks, nested races,
    # harness loop and clamps sized in proportion to the pin diameter.
    t = m @ S(r)
    disk(s, t, 1.0, 1.16, grey, 44, 0.093)
    disk(s, t, 0.986, 1.261, porcelain, 44, 0.047)
    disk(s, t, 1.019, 0.361, graphite, 48, 0.017)
    disk(s, t, 1.031, 0.137, indigo, 48, 0.031)
    for k in (-1, 1):
        z = t @ T(0.0, 0.0, k * 0.604) @ Y((1.0 - k) * pi * 0.5)
        disk(s, z, 0.941, 0.137, iron, 44, 0.027)
        disk(s, z @ T(0.0, 0.0, 0.101), 0.811, 0.097, graphite, 40)
        ring(s, z @ T(0.0, 0.0, 0.116), 0.679, 0.871, 0.119, dural, 40)
        ring(s, z @ T(0.0, 0.0, -0.169), 0.944, 1.017, 0.224, iron, 40)
        ring(s, z @ T(0.0, 0.0, -0.113), 1.009, 1.031, 0.071, gilt, 40)
        disk(s, z @ T(0.0, 0.0, 0.147), 0.617, 0.131, indigo, 36, 0.047)
        disk(s, z @ T(0.0, 0.0, 0.211), 0.466, 0.14, iron, 36, 0.041)
        disk(s, z @ T(0.0, 0.0, 0.279), 0.373, 0.071, porcelain, 32)
        bolts(s, z @ T(0.0, 0.0, 0.183), 0.763, 13, 0.047, graphite)
        bolts(s, z @ T(0.0, 0.0, 0.321), 0.271, 6, 0.037, alloy)
        box(s, t @ T(k * 0.871, 0.0, 0.0), 0.34, 0.71, 0.731, grey, 0.091)
    theta = np.linspace(-0.377, pi + 0.737, 23)
    pts = np.stack(
        (1.093 * np.cos(theta), 1.089 * np.sin(theta), 0.087 + 0.221 * np.cos(theta)), axis=-1
    )
    pipe(s, t, pts, 0.063, umbilical, 10, 7)
    for i in [3, 9, 16, 21]:
        x, y, z = pts[i]
        clip = t @ T(0.921 * x, 0.921 * y, z) @ Z(theta[i])
        box(s, clip, 0.249, 0.127, 0.211, alloy, 0.09)
        screws(s, clip @ T(0.141, 0.0, 0.0) @ Y(pi * 0.5), 0.057, iron)


def boresight(s, m, r):
    # Inspection head on the outer link, aimed at the worksite. This is a
    # rigid saddle around the tube. The twin harnesses continue underneath.
    disk(s, m, r * 1.327, 0.317, iron, 32, 0.041)
    collars = m @ Y(pi * 0.5) @ line(2, 0.299) @ Y(-pi * 0.5)
    ring(s, collars, 1.193 * r, 1.414 * r, 0.046, dural, 32)
    box(s, m @ T(r * 1.343, 0.0, 0.0), 0.173, 0.307, 0.307, alloy, 0.049)
    h = m @ T(r * 2.114, 0.0, -0.013)
    box(s, h, 0.189, 0.293, 0.407, graphite, 0.057)
    box(s, h @ T(0.007, 0.0, -0.009), 0.177, 0.301, 0.359, dural, 0.043)
    box(s, h @ T(0.013, 0.0, -0.037), 0.181, 0.312, 0.219, indigo, 0.017)
    box(s, h @ T(0.019, 0.0, 0.157), 0.167, 0.271, 0.119, iron, 0.043)
    wrap(s, h @ T(0.101, 0.0, -0.037) @ Y(pi * 0.5), 0.193, 0.271, kapton, 13)
    # Long lens with a raised sun hood, shorter finder off its axis.
    for sign, diameter in ((1, 0.131), (-1, 0.091)):
        q = h @ T(0.011, 0.061 * sign, 0.211) @ S(diameter * 0.5)
        disk(s, q, 1.019, 0.573, graphite, 16)
        disk(s, q @ T(0.0, 0.0, 0.381), 0.949, 0.517, alloy, 24, 0.057)
        ring(s, q @ T(0.0, 0.0, 0.557), 0.617, 0.831, 0.393, indium, 26)
        ring(s, q @ T(0.0, 0.0, 0.797), 0.614, 0.747, 0.391, black, 26)
        disk(s, q @ T(0.0, 0.0, 0.741), 0.689, 0.039, optic, 26)
        d = h @ T(0.013, sign * 0.161, -0.031) @ X(-sign * pi * 0.5)
        screws(s, d @ Z(0.5 * pi) @ line(2, 0.137), 0.013, iron)
    pipe(
        s,
        h,
        [
            (0.0, 0.047, -0.163),
            (0.0, 0.037, -0.249),
            (-0.029, 0.041, -0.304),
            (-0.109, 0.043, -0.313),
            (-0.139, 0.043, -0.271),
        ],
        0.011,
        umbilical,
        8,
        2,
    )


def harness(s, t, length, r):
    # Pair of flexible lines in bolted saddles. Each end sweeps down to a
    # strain-relief gland just ahead of the pin. The centre run is straight.
    z0 = length * 0.5 - 0.473
    x = r * 1.281 + 0.031
    for j in (-1, 1):
        y = 0.047 * j
        p = [
            (0.0, y, -z0 - 0.327),
            (0.143, y, -z0 - 0.291),
            (x, y, -z0 - 0.219),
            (x + 0.023, y, -z0 - 0.141),
            (x + 0.013, y, -z0 - 0.061),
            (x, y, -z0 + 0.077),
            (x, y, -z0 + 0.193),
            (x, y, -z0 + 0.367),
        ]
        for k in (-1, 1):
            # Two mirrored runs, each fully seated in the same gland.
            pts = v(p) * v([1.0, 1.0, -k])
            pipe(s, t, pts, 0.019, umbilical if j < 0 else bronze, 10, 3)
            socket = t @ T(x, y, k * (z0 - 0.227))
            disk(s, socket, 0.031, 0.104, alloy, 12)
            disk(s, socket, 0.033, 0.039, indigo, 6)
            disk(s, socket @ T(0.0, 0.0, k * 0.041), 0.029, 0.053, gilt, 12)
        rod(s, t, [x, y, -z0 + 0.364], [x, y, z0 - 0.364], 0.019, carbon if j < 0 else bronze, 10)
    n = ceil((length - 2.057) / 0.777)
    hoops = t @ Y(pi * 0.5) @ line(n + 1, (length - 2.057) / n) @ Y(-pi * 0.5)
    box(s, hoops @ T(x - 0.039, 0.0, 0.0), 0.063, 0.139, 0.043, iron)
    box(s, hoops @ T(x + 0.003, 0.0, 0.0), 0.043, 0.161, 0.041, alloy, 0.093)
    box(s, hoops @ T(x + 0.021, 0.0, 0.0), 0.017, 0.177, 0.034, grey, 0.047)
    screws(s, hoops @ T(x + 0.031, 0.0, 0.0) @ Y(pi * 0.5), 0.013, satin)
    for k in (-1, 1):
        pos = t @ T(0.0, 0.0, k * (z0 - 0.221))
        box(s, pos @ T(x - 0.047, 0.0, 0.0), 0.041, 0.167, 0.089, iron, 0.071)


def segment(s, a, b, r):
    diff = b - a
    m = frame3(a, diff, (0.0, 1.0, 0.0))
    length = float(np.linalg.norm(diff))
    t = m @ T(0.0, 0.0, 0.5 * length)
    disk(s, t, r, length - 0.169, dural, 28)
    disk(s, t, r * 1.173, length - 0.918, porcelain, 32)
    disk(s, t, r * 1.19, length - 1.159, canvas, 32)
    for k in (-1, 1):
        tip = t @ T(0.0, 0.0, k * (0.5 * length - 0.171)) @ Y((1.0 - k) * 0.5 * pi)
        for width, z, depth, coat in [
            (1.31, -0.051, 0.193, iron),
            (1.39, -0.141, 0.051, alloy),
            (1.281, -0.234, 0.137, indigo),
            (1.357, -0.319, 0.043, satin),
            (1.243, -0.369, 0.066, grey),
            (1.219, -0.551, 0.077, iron),
        ]:
            disk(s, tip @ T(0.0, 0.0, z), r * width, depth, coat, 24, 0.023)
    for k in (-1, 1):
        y = k * r * 1.267
        box(s, t @ T(0.0, y, 0.0), 0.091, 0.057, length - 1.131, alloy)
        box(s, t @ T(0.0, y + k * 0.031, 0.0), 0.069, 0.031, length - 1.137, iron)
        tie = t @ T(0.0, y) @ Y(pi * 0.5) @ line(6, (length - 1.471) * 0.2)
        box(s, tie, 0.037, 0.137, 0.127, satin)
    # Inverted cones take shear at the end of the tubular spar. Raised
    # bands and bellows break the reflection over the final half-metre.
    cuff = lathe(
        [
            (1.17, -0.521),
            (1.239, -0.499),
            (1.269, -0.347),
            (1.349, -0.277),
            (1.349, -0.211),
            (1.293, -0.191),
            (1.249, -0.137),
        ],
        28,
    )
    for k in (-1, 1):
        tip = t @ T(0.0, 0.0, k * (0.5 * length - 0.171)) @ Y((1.0 - k) * 0.5 * pi)
        s.add(cuff, tip @ X(pi * 0.5) @ S(r, 1.0, r), carbon)
        disk(s, tip @ T(0.0, 0.0, -0.423), r * 1.297, 0.113, kapton if k < 0 else mirrored, 32)
        band = tip @ T(0.0, 0.0, -0.745)
        ring(s, band, 1.177 * r, 1.249 * r, 0.129, indigo, 32)
        for side in (-1, 1):
            ring(s, band @ T(0.0, 0.0, 0.069 * side), 1.179 * r, 1.271 * r, 0.027, satin, 32)
    harness(s, t, length, r)
    if r < 0.17:
        boresight(s, t @ T(0.0, 0.0, -0.211 * length) @ Z(-0.713), r)
    else:
        # Distinguish the longer inner arm by its two load sensors.
        for sign in (-1, 1):
            p = t @ T(0.0, 0.0, sign * 1.017)
            disk(s, p, 1.257 * r, 0.341, indigo, 26)
            ring(s, p, 1.187 * r, 1.311 * r, 0.131, alloy, 28)
            for k in (-1, 1):
                ring(s, p @ T(0.0, 0.0, 0.151 * k), 1.201 * r, 1.299 * r, 0.043, dural, 28)
                box(s, p @ T(0.0, k * 0.211, 0.0), 0.183, 0.141, 0.247, grey, 0.097)


# The pin centres also define the swept sun shadow in kepler_surface.wgsl.
PROFILE = (2.61, -8.97, 168.771, 171.291)
BASE = datum(SERVICE_X, -3.413, 1.67 + AIR_RADIUS)
SHOULDER = datum(SERVICE_X, -3.413, 4.52)
ELBOW = v([1.704, -0.314, -7.317])
HAND = v([0.221, -1.537, -1.641])
ANCHOR = v([0.0, -1.127, -0.483])


def arm_roll(c):
    # The redundancy of a seven-axis arm allows the elbow to move without
    # disturbing the crew. A shared axis preserves both pin centres and the
    # lengths of the two rigid links throughout this slow reconfiguration.
    offset, span, begin, end = PROFILE
    angle = offset + span * smooth(begin, end, c.t)
    return hinge(SHOULDER, HAND, rad * angle)


def supports(s):
    shoe = STATION @ T(SERVICE_X, -3.413, 1.67 + AIR_RADIUS)
    disk(s, shoe, 0.657, 0.214, alloy, 48)
    disk(s, shoe @ T(0.0, 0.0, 0.133), 0.607, 0.193, iron, 48)
    disk(s, shoe @ T(0.0, 0.0, 0.294), 0.461, 0.227, porcelain, 36)
    bolts(s, shoe @ T(0.0, 0.0, 0.241), 0.531, 16, 0.037, satin)
    rod(s, I, BASE, SHOULDER, 0.264, alloy, 22)
    rod(s, I, HAND, ANCHOR, 0.177, satin, 24)
    rod(s, I, mix(HAND, ANCHOR, 0.381), mix(HAND, ANCHOR, 0.71), 0.229, iron, 24)
    box(s, T(ANCHOR), 0.739, 0.331, 0.174, alloy, 0.053)
    disk(s, T(ANCHOR) @ Y(pi), 0.231, 0.131, grey, 32, 0.047)


def links(s):
    segment(s, SHOULDER, ELBOW, 0.179)
    segment(s, ELBOW, HAND, 0.149)
    for a, b, c, size in [
        (BASE, SHOULDER, ELBOW, 0.443),
        (SHOULDER, ELBOW, HAND, 0.343),
        (ELBOW, HAND, ANCHOR, 0.274),
    ]:
        axis = unit(np.cross(b - a, c - b))
        wrist(s, frame3(b, axis, b - a), size)
