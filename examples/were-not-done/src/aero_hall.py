"""Long-span steel structure, servicing galleries, cranes and air handlers."""

from aero_bay import *


def sidewall(s, k):
    total = FRONT - BACK
    zc = (BACK + FRONT) * 0.5
    x = k * WIDTH
    ribs = series(np.stack((RIBS * 0.0 + x, RIBS * 0.0, RIBS), axis=-1))
    # Web, flanges, footplates, stiffeners and connections at every bay.
    s.box((k * (WIDTH + 0.841), 6.727, zc), (0.334, 19.914, total + 0.67), soffit, 0.0)
    girder(s, ribs @ T(0.0, 6.634) @ Z(pi / 2), 19.63, 0.93, 0.613, beams)
    s.add(cube(0.0), ribs @ T(0.0, DECK + 0.223) @ S(1.247, 0.446, 0.924), oxide)
    s.add(cube(0.0), ribs @ T(0.0, DECK + 0.474) @ S(1.19, 0.074, 0.831), decking)
    for h in (-2.569, 0.0, 2.434, 5.61, 8.17, 11.346, 14.61, 16.17):
        s.add(cube(0.0), ribs @ T(0.0, h) @ S(0.841, 0.049, 0.551), decking)
        for side in (-1, 1):
            m = ribs @ T(-k * 0.483, h + 0.091, side * 0.174) @ Y(-k * pi * 0.5)
            screw(s, m, 0.043, decking, 10)
    z = (RIBS[1:] + RIBS[:-1]) * 0.5
    panels = series(np.stack((z * 0.0 + x, z * 0.0, z), axis=-1))
    # Ground-floor electrical rooms. Above are two levels of servicing
    # corridors facing the airframe through framed observation glazing.
    s.add(cube(0.034, 1), panels @ T(-k * 0.971, -0.879, 0.0) @ S(3.47, 4.61, 0.91 * PITCH), sheet)
    m = panels @ T(-k * 2.761, -0.897, 0.0) @ Y(-k * pi * 0.5)
    chromatic_panels(s, m, 4.44, 4.17, 0.146, panel_blue)
    for a in range(4):
        t = m @ T((a - 1.5) * 1.01, -0.24, 0.098)
        chromatic_panels(s, t, 0.977, 3.271, 0.071, sheet)
        louvre(s, t @ T(0.0, 0.927, 0.079), 0.789, 0.531, 9)
        s.add(cube(0.057, 1), t @ T(0.179, -0.361, 0.137) @ S(0.069, 0.391, 0.113), graphite)
        s.add(cube(0.0), t @ T(0.047, 0.441, 0.093) @ S(0.29, 0.094, 0.011), enamel)
        s.add(
            cube(0.0),
            t @ T(-0.257, 0.454, 0.136) @ S(0.063, 0.023, 0.013),
            status if a % 2 else honey,
        )
    for h in (4.573, 9.667):
        s.add(cube(0.0), panels @ T(k * 0.527, h) @ S(0.131, 4.93, 0.941 * PITCH), soffit)
        s.add(
            cube(0.0), panels @ T(k * 0.273, h + 0.611) @ S(0.163, 2.341, 0.933 * PITCH), membrane
        )
        s.add(cube(0.0), panels @ T(k * 0.163, h + 0.121) @ S(0.071, 0.109, 0.917 * PITCH), beams)
        for j in range(5):
            s.add(
                cube(0.0),
                panels @ T(k * 0.167, h + 0.611, (j - 2.0) * 0.901) @ S(0.084, 2.371, 0.077),
                stainless,
            )
        s.add(cube(0.0), panels @ T(k * 0.193, h + 1.814) @ S(0.079, 0.111, 0.914 * PITCH), soffit)
        for side in (-1, 1):
            brace(
                s,
                panels,
                (-k * 0.099, h - 2.117, -2.083 * side),
                (-k * 0.099, h + 2.037, 2.083 * side),
                0.073,
                0.083,
                decking,
            )
    # Fire-piping, upper eaves duct and acoustic sheets below the roof.
    for j in range(3):
        y = 12.83 + j * 0.363
        s.cyl(
            (x - k * 0.643, y, zc),
            0.137,
            total,
            close_red if j == 0 else stainless,
            X(pi * 0.5),
            n=20,
        )
        s.add(
            drum(20, 0.0), ribs @ T(-k * 0.643, y) @ X(pi * 0.5) @ S(0.167, 0.081, 0.167), graphite
        )
    s.box((x - k * 1.631, 14.493, zc), (1.747, 1.176, total), cool, 0.011)
    s.add(cube(0.021, 1), ribs @ T(-k * 1.631, 14.493) @ S(1.837, 1.271, 0.089), soffit)
    louvre(s, panels @ T(-k * 2.536, 14.493, 0.0) @ Y(-k * pi * 0.5), 3.397, 0.786, 11)
    # Uneven upper bays of high-bay lighting.
    m = ribs[1:-1] @ T(-k * 0.562, 7.63)
    s.add(cube(0.0), m @ S(0.229, 6.683, 0.277), soffit)
    for j in range(3):
        t = m @ T(-k * 0.143, (j - 1) * 2.171)
        s.add(cube(0.0), t @ S(0.117, 1.827, 0.164), decking)
        s.add(cube(0.0), t @ T(-k * 0.081) @ S(0.071, 1.677, 0.093), work_light)


def gallery(s, k):
    length = FRONT - BACK - 2.731
    mid = (BACK + FRONT) * 0.5 - 0.471
    x = k * 19.783
    z = RIBS[1:-1]
    braces = series(np.stack([z * 0.0 + x, z * 0.0, z], axis=-1))
    for j, y in enumerate((2.161, 7.284)):
        s.box((k * 21.807, y, mid), (4.062, 0.193, length), decking, 0.0)
        base = T(x, y, mid) @ Y(pi * 0.5)
        girder(s, base, length, 0.414, 0.277, panel_blue)
        guard(s, base @ T(0.0, 0.11), length, height=1.109, pitch=1.46, radius=0.026, coat=warning)
        s.add(cube(0.0), braces @ T(k * 2.03, y - 0.184) @ S(4.211, 0.361, 0.271), beams)
        brace(s, braces, (0.0, y - 0.131, 0.0), (k * 3.513, y - 2.071, 0.0), 0.161, 0.196, sheet)
        brace(
            s,
            braces,
            (k * 2.619, y - 0.316, 0.0),
            (k * 2.619, y - 1.684, 0.0),
            0.071,
            0.083,
            decking,
        )
        s.add(cube(0.0), braces @ T(0.0, y - 0.317, 2.187) @ S(0.287, 0.156, 3.983), graphite)
        s.add(
            cube(0.0), braces @ T(-k * 0.091, y - 0.341, 2.187) @ S(0.131, 0.089, 3.734), cool_light
        )
        for yy in (0.0, 0.241):
            s.cyl(
                (k * 20.633, y - 0.384 - yy, mid),
                0.063,
                length,
                stainless if yy else close_red,
                X(pi / 2.0),
                n=16,
            )
    # Ladder pairs with a safety hoop cage and a crew landing.
    for z0 in (-27.49, -8.781, 9.966):
        m = T(k * 19.347, 0.0, z0)
        for side in (-1, 1):
            pipes(s, m, (0.0, -3.17, 0.344 * side), (0.0, 8.61, 0.344 * side), 0.034, warning, 11)
        h = np.arange(-2.913, 7.967, 0.291)
        steps = m @ series(np.stack([h * 0.0, h, h * 0.0], axis=-1))
        pipes(s, steps, (0.0, 0.0, -0.343), (0.0, 0.0, 0.343), 0.023, stainless, 9)
        y = np.arange(-0.91, 8.377, 0.913)
        m1 = m @ series(np.stack([y * 0.0 - k * 0.214, y, y * 0.0], axis=-1))
        s.add(rim(0.042, 28, 5), m1 @ S(0.489, 0.471, 0.489), beams)
        for i in range(4):
            a = (i - 1.5) * 0.823
            x0 = -k * (0.214 + 0.489 * cos(a))
            z1 = 0.489 * sin(a)
            pipes(s, m, (x0, -0.917, z1), (x0, 8.317, z1), 0.016, decking, 8)
    # Front cabinets and air handling plant scaled to a person-sized door.
    for pos0 in (-26.376, -17.073, -1.726, 6.973, 14.374):
        b = T(k * 19.311, -1.444, pos0) @ Y(-k * pi * 0.5)
        chromatic_panels(s, b, 3.131, 3.474, 1.317, work)
        t = b @ T(0.0, -0.174, 0.841)
        louvre(s, t @ T(-0.731, 0.0), 1.121, 2.13, 23)
        chromatic_panels(s, t @ T(0.637, 0.0), 1.271, 2.943, 0.071, oxide)
        s.add(cube(0.0), t @ T(0.657, 0.691, 0.081) @ S(0.83, 0.461, 0.057), black)
        s.add(cube(0.0), t @ T(0.684, 0.747, 0.119) @ S(0.653, 0.156, 0.033), membrane)
        s.add(cube(0.0), t @ T(0.663, 0.813, 0.143) @ S(0.239, 0.037, 0.026), status)
        s.add(cube(0.0), t @ T(0.637, -0.31, 0.114) @ S(0.063, 0.377, 0.097), stainless)
        s.add(cube(0.0), b @ T(0.0, 1.716, 0.867) @ S(2.879, 0.044, 0.127), honey)


def roof(s):
    # Two shallow-pitched roof planes on repeated Warren trusses. The web
    # members land on the two chords rather than terminating in empty space.
    zc = 0.5 * (BACK + FRONT)
    length = FRONT - BACK + 1.911
    ribs = series(np.stack([RIBS * 0.0, RIBS * 0.0, RIBS], axis=-1))
    for k in (-1, 1):
        a, b = v([0.0, CROWN, 0.0]), v([k * WIDTH, 16.317, 0.0])
        distance = float(norm(b - a)[0])
        mt = station(a, b, 0.5)
        s.add(cube(0.0), T(0.0, 0.24, zc) @ mt @ S(distance, 0.461, length), soffit)
        girder(s, ribs @ mt, distance, 0.487, 0.611, beams)
        mt2 = T(k * WIDTH * 0.5, 14.181, 0.0)
        girder(s, ribs @ mt2, WIDTH, 0.721, 0.693, beams)
        for i in range(12):
            px = mix(a, b, i / 12.0) + v([0.0, -0.161, 0.0])
            py = mix(a, b, (i + 1) / 12.0) + v([0.0, -0.161, 0.0])
            pa = v([px[0], 14.371, 0.0])
            pb = v([py[0], 14.371, 0.0])
            brace(s, ribs, px, pa, 0.133, 0.154, sheet)
            brace(s, ribs, px if i % 2 else pa, pb if i % 2 else py, 0.174, 0.149, cool)
            s.add(cube(0.0), ribs @ T(pa) @ S(0.433, 0.471, 0.22), decking)
            p = mix(a, b, (i + 0.57) / 12.0) + v([0.0, -0.136, zc])
            s.box(p, (0.174, 0.173, length), sheet, 0.0)
        # Structured overhead lights, two banks per aisle.
        for x in (4.71, 12.36, 17.41):
            m = ribs[:-1] @ T(k * x, 12.236, 0.5 * PITCH)
            for x1 in (-1.491, 1.491):
                pipes(s, m, (0.0, 0.0, x1), (0.0, 1.971, x1), 0.029, decking, 8)
            s.add(cube(0.022, 1), m @ S(0.681, 0.167, 3.643), graphite)
            s.add(cube(0.021, 1), m @ T(0.0, -0.093) @ S(0.613, 0.093, 3.56), stainless)
            for j in (-1, 1):
                s.add(cube(0.0), m @ T(j * 0.141, -0.144) @ S(0.194, 0.041, 3.316), work_light)
            s.add(cube(0.0), m @ T(0.0, -0.117, 1.994) @ S(0.674, 0.04, 0.113), honey)
        # Longitudinal crane rails and service cabin.
        for x in (18.141, 18.818):
            girder(s, T(k * x, 9.943, zc) @ Y(pi / 2), length - 0.884, 0.769, 0.43, decking)
        p0 = ribs @ T(k * 18.341, 9.441, 0.0)
        brace(s, p0, (0.0, 0.0, 0.0), (k * 4.987, 3.873, 0.0), 0.316, 0.381, panel_blue)
        brace(s, p0, (0.0, 0.0, 0.0), (k * 4.988, 0.0, 0.0), 0.414, 0.341, soffit)


def bridge(s, z, x):
    deck = T(0.0, GANTRY, z)
    for k in (-1, 1):
        m = deck @ T(0.0, 0.547, k * 0.843)
        girder(s, m, 37.363, 0.986, 0.641, warning)
        s.add(cube(0.0), m @ T(0.0, 0.0, k * 0.133) @ S(35.433, 0.061, 0.063), soffit)
        for q in (-1, 1):
            p = m @ T(q * 18.339, -0.023)
            s.add(cube(0.069), p @ S(0.773, 0.841, 1.066), panel_blue)
            s.add(
                drum(32, 0.049),
                p @ T(0.0, -0.236, 0.0) @ Z(pi / 2) @ S(0.241, 0.784, 0.241),
                decking,
            )
            s.add(cube(0.033), p @ T(0.0, -0.44, 0.0) @ S(0.661, 0.123, 0.14), honey)
        t = np.linspace(-17.0, 17.0, 34)
        mm = m @ series(np.stack((t, t * 0.0, t * 0.0), axis=-1))
        s.add(cube(0.0), mm @ S(0.053, 0.897, 0.579), livery)
    guard(
        s,
        deck @ T(0.0, 1.037, 1.109),
        34.687,
        height=1.064,
        pitch=1.387,
        radius=0.019,
        coat=warning,
    )
    trolley = deck @ T(x, 1.113)
    s.add(cube(0.017), trolley @ S(3.467, 0.407, 2.643), work)
    s.add(drum(46, 0.036), trolley @ T(0.0, 0.441) @ Z(pi / 2) @ S(0.441, 2.84, 0.441), graphite)
    for k in (-1, 1):
        s.add(
            drum(32, 0.013),
            trolley @ T(k * 1.277, 0.441) @ Z(pi / 2) @ S(0.613, 0.087, 0.613),
            stainless,
        )
        s.add(cube(0.113), trolley @ T(k * 1.588, 0.394) @ S(0.251, 1.094, 1.33), work)
    # Reeved cable and recognisable safety-latch hook at rest.
    for x0 in (-0.39, -0.277, 0.277, 0.39):
        pipes(s, trolley, (x0, 0.5, -0.317), (x0, -2.741, -0.317), 0.021, graphite, 9)
    s.add(cube(0.119), trolley @ T(0.0, -2.839, -0.317) @ S(1.01, 0.739, 0.423), warning)
    s.add(drum(18, 0.027), trolley @ T(0.0, -3.231, -0.317) @ S(0.101, 0.337, 0.101), titanium)
    t = tube_curve(
        [
            (0.0, -3.34, -0.317),
            (-0.193, -3.561, -0.317),
            (-0.167, -3.73, -0.317),
            (0.0, -3.799, -0.317),
            (0.196, -3.687, -0.317),
            (0.186, -3.537, -0.317),
        ]
    )
    s.add(ribbon(t, 0.059, 10), trolley, graphite)
    pipes(s, trolley, (0.193, -3.59, -0.317), (-0.047, -3.441, -0.317), 0.017, brushed, 8)


def rearwall(s):
    z = BACK - 0.421
    s.box((0.0, 6.661, z), (49.99, 19.843, 0.487), soffit, 0.0)
    s.box((0.0, 17.281, z), (49.99, 7.637, 0.471), panel_blue, 0.0)
    x = np.arange(-22.0, 22.1, 4.4)
    m = series(np.stack((x, x * 0.0, x * 0.0 + BACK), axis=-1))
    girder(s, m @ T(0.0, 7.823) @ Z(pi * 0.5), 21.98, 0.523, 0.531, beams)
    t = m[:-1] @ T(2.2, 6.18, 0.174)
    for hi in (0.0, 5.317):
        chromatic_panels(s, t @ T(0.0, hi), 4.013, 3.876, 0.143, membrane)
        for h in (-0.89, 0.0, 0.89):
            s.add(cube(0.0), t @ T(0.0, hi + h, 0.081) @ S(4.121, 0.067, 0.117), decking)
        for xx in (-0.981, 0.0, 0.981):
            s.add(cube(0.0), t @ T(xx, hi, 0.083) @ S(0.081, 3.71, 0.123), decking)
        s.add(cube(0.0), t @ T(0.0, hi + 1.94, 0.317) @ S(2.311, 0.121, 0.133), cool_light)
    s.add(cube(0.0), t @ T(0.0, -6.147, 0.17) @ S(4.23, 6.173, 0.37), panel_blue)
    s.add(cube(0.0), t @ T(0.0, -4.513, 0.407) @ S(4.23, 0.131, 0.217), honey)
    for j in range(4):
        s.add(cube(0.0), t @ T(0.0, -8.491 + j * 0.806, 0.397) @ S(3.76, 0.123, 0.236), beams)


def hall(s):
    for k in (-1, 1):
        sidewall(s, k)
        gallery(s, k)
    roof(s)
    bridge(s, -22.971, -12.63)
    bridge(s, 9.373, 13.491)
    rearwall(s)
