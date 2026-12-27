"""Communications reflector, optical payload and navigation instruments."""

from satcom_fabrication import *


def boresight(t):
    # The dish pivots on the machined transverse spindle to acquire the
    # next line of sight. Only the moving assembly rotates.
    return -0.197 + 0.284 * smooth(156.647, 159.637, t)


def reflector(s, m):
    root = s.parent
    pivot = m @ T(0.0, 0.0, -0.339)
    inverse = np.linalg.inv(pivot)
    drive = s.group(lambda c: pivot @ X(boresight(c.t)) @ inverse)
    s.under(drive)
    r = 0.913
    f = 0.623

    # True paraboloid and stiffening skin. The focus is shared by the
    # three struts and the machined concentric rings on the feed horn.
    def depth(x):
        return x * x / (4.0 * f)

    q = np.linspace(0.00013, r, 57)
    t = m @ X(pi * 0.5)
    face = lathe(np.stack((q, depth(q)), axis=-1), 172, smoothness=True)
    s.add(face, t, plate)
    backing = lathe(np.stack((q, depth(q) - 0.027), axis=-1), 172, smoothness=True)
    s.add(backing, t, composite)
    for i, rr in enumerate((0.161, 0.517, 0.867, r)):
        h = depth(rr)
        s.add(rim(0.009 / rr, 137, 6), t @ T(0.0, h - 0.028) @ S(rr), brushed)
        if i == 3:
            s.add(
                wheel(0.986, 164), t @ T(0.0, h - 0.009) @ S(rr + 0.001, 0.036, rr + 0.001), iridium
            )
            s.add(rim(0.0113, 164, 13), t @ T(0.0, h + 0.009) @ S(rr), spectrum)
            # Polished witness ring, retaining rivets and seam tape.
            t0 = t @ T(0.0, h - 0.031) @ polar(57, rr + 0.001)
            s.add(drum(10, 0.071), t0 @ X(pi / 2.0) @ S(0.012, 0.009, 0.012), liner)
            s.add(rim(0.007, 164, 9), t @ T(0.0, h - 0.033) @ S(rr), gilding)
    a = polar(16, 0.0)
    z = np.stack((q * 0.0, depth(q) - 0.038, q), axis=-1)
    s.add(ribbon(z, 0.013, 6), t @ a, liner)
    # Gimbal yoke and gold thermal boot behind the dish.
    for y, radial, length, coat in [
        (-0.011, 0.141, 0.033, liner),
        (-0.053, 0.221, 0.067, silver),
        (-0.127, 0.183, 0.081, coating),
        (-0.176, 0.181, 0.113, gold_foil),
        (-0.247, 0.169, 0.034, iridium),
    ]:
        s.add(drum(46, 0.023), t @ T(0.0, y) @ S(radial, length, radial), coat)
    s.under(root)
    m1 = pivot
    s.add(drum(31, 0.056), m1 @ Z(pi * 0.5) @ S(0.11, 0.579, 0.111), silver)
    for k in (-1, 1):
        m2 = m1 @ T(k * 0.221)
        s.add(cube(0.119, 1), m2 @ T(0.0, 0.0, -0.059) @ S(0.089, 0.346, 0.379), liner)
        s.add(drum(28, 0.041), m2 @ T(0.044 * k) @ Z(pi * 0.5) @ S(0.133, 0.067, 0.133), brass)
    s.under(drive)
    # Three support arms end at the actual feed ring.
    m2 = t @ polar(3, 0.0, start=0.137)
    a = v([0.0, depth(0.822), 0.822])
    b = v([0.0, f + 0.094, 0.093])
    for u, w, radius, surf in [
        (0.0, 0.093, 0.027, iridium),
        (0.087, 0.117, 0.021, brass),
        (0.111, 0.886, 0.017, composite),
        (0.87, 0.914, 0.019, brass),
        (0.91, 1.049, 0.021, silver),
    ]:
        strut(s, m2, mix(a, b, u), mix(a, b, w), radius, surf)
    s.add(drum(19, 0.013), m2 @ T(a) @ X(-0.491) @ S(0.041, 0.043, 0.041), brushed)
    # Central cone points into the dish. Its feed is a metal waveguide.
    s.add(drum(54, 0.023), t @ T(0.0, 0.007) @ S(0.067, 0.029, 0.067), gilding)
    core = m @ T(0.0, 0.0, f) @ X(pi * 0.5)
    profile = [(0.117, 0.0), (0.126, 0.017), (0.11, 0.051), (0.082, 0.111), (0.081, 0.177)]
    s.add(lathe(profile, 63, smoothness=True), core, brass)
    for h in np.linspace(0.0, 0.101, 11):
        width = 0.134 - 0.393 * h
        s.add(wheel(0.871, 49), core @ T(0.0, h) @ S(width, 0.0051, width), gilding)
    for h, radius, dy, coat in [
        (0.096, 0.117, 0.029, silver),
        (0.141, 0.087, 0.033, liner),
        (0.176, 0.091, 0.071, brushed),
        (0.227, 0.074, 0.057, brass),
        (0.263, 0.067, 0.044, coating),
    ]:
        s.add(drum(38, 0.019), core @ T(0.0, h) @ S(radius, dy, radius), coat)
    circle(s, m @ T(0.0, 0.0, f + 0.281), 0.047, 8, 0.008, brushed)
    # Strain-relieved coax routed down one arm.
    p = v(
        [
            b + v([0.0, 0.151, -0.061]),
            b + v([-0.027, 0.104, 0.037]),
            b + v([-0.019, 0.033, 0.039]),
            mix(a, b, 0.71) + v([-0.019, 0.013, 0.017]),
            mix(a, b, 0.23) + v([-0.019, 0.017, 0.024]),
            a + v([-0.013, 0.051, 0.041]),
            a + v([-0.019, -0.011, 0.044]),
        ]
    )
    harness(s, m2[0], p, 0.0073, coating, 4)
    s.under(root)


def optics(s, m):
    # Recessed navigation telescope with nested black baffles. The lens
    # has its own layer of sapphire and a separately hooded star tracker.
    t = m @ X(pi * 0.5)
    for y, r, h, coat in [
        (0.018, 0.54, 0.057, liner),
        (0.074, 0.529, 0.061, brushed),
        (0.171, 0.479, 0.173, black_foil),
        (0.257, 0.484, 0.087, liner),
        (0.329, 0.447, 0.113, silver),
        (0.401, 0.431, 0.091, coating),
    ]:
        s.add(drum(69, 0.046), t @ T(0.0, y) @ S(r, h, r), coat)
    circle(s, m @ T(0.0, 0.0, 0.103), 0.504, 21, 0.012, liner)
    stand = t @ polar(15, 0.479, 0.117)
    s.add(cube(0.047, 1), stand @ T(0.0, 0.043) @ S(0.034, 0.144, 0.037), brushed)
    for h, r, w, coat in [
        (0.416, 0.444, 0.087, brass),
        (0.479, 0.447, 0.117, liner),
        (0.537, 0.44, 0.071, brushed),
        (0.589, 0.434, 0.093, composite),
        (0.659, 0.446, 0.044, iridium),
        (0.697, 0.457, 0.047, liner),
    ]:
        s.add(wheel(0.791, 89), t @ T(0.0, h) @ S(r, w, r), coat)
    for j in range(10):
        y = 0.444 + 0.0247 * j
        r = 0.343 + 0.002 * j
        s.add(rim(0.029, 69, 7), t @ T(0.0, y) @ S(r), dark)
    q = np.linspace(0.001, 0.347, 34)
    s.add(lathe(np.stack([q, 0.519 - 0.391 * q * q], axis=-1), 91, smoothness=True), t, quartz)
    s.add(wheel(0.739, 82), t @ T(0.0, 0.718) @ S(0.456, 0.011, 0.456), silver)
    circle(s, m @ T(0.0, 0.0, 0.724), 0.424, 37, 0.0091, coating)
    for k in (-1, 1):
        p = m @ T(k * 0.461, -0.041, 0.411)
        s.add(cube(0.117), p @ S(0.141, 0.193, 0.294), liner)
        s.add(drum(22, 0.033), p @ X(pi / 2) @ T(0.0, 0.171) @ S(0.067, 0.087, 0.067), brass)
        s.add(drum(22, 0.037), p @ X(pi / 2) @ T(0.0, 0.234) @ S(0.053, 0.081, 0.053), coating)
        s.add(drum(27, 0.033), p @ X(pi / 2) @ T(0.0, 0.279) @ S(0.037, 0.013, 0.037), quartz)


def radio(s):
    # Patch antennas on the Earth-facing side of the service module.
    m = T(0.0, -1.401, 0.0) @ X(pi)
    s.add(drum(67, 0.017), m @ S(0.906, 0.173, 0.906), silver)
    s.add(drum(65, 0.037), m @ T(0.0, 0.113) @ S(0.863, 0.071, 0.863), liner)
    s.add(drum(65, 0.027), m @ T(0.0, 0.157) @ S(0.821, 0.024, 0.821), gold_foil)
    boxes = m @ np.concatenate((polar(11, 0.647), polar(5, 0.3), polar(1, 0.0)))
    for y, r, h, coat in [
        (0.181, 0.157, 0.051, liner),
        (0.237, 0.144, 0.079, silver),
        (0.306, 0.123, 0.142, ceramic),
        (0.394, 0.129, 0.033, brushed),
        (0.417, 0.119, 0.021, ceramic),
    ]:
        s.add(drum(31, 0.043), boxes @ T(0.0, y) @ S(r, h, r), coat)
    for k in (-1, 1):
        s.add(drum(13, 0.0), boxes @ T(k * 0.096, 0.281, 0.091) @ S(0.013, 0.161, 0.013), brass)
    # A telecommand mast and two resilient, opposite quarter-wave whips.
    m = T(0.677, 1.321, -0.491)
    s.add(cube(0.061), m @ S(0.441, 0.114, 0.537), liner)
    for y, r, h, coat in [
        (0.113, 0.184, 0.131, silver),
        (0.237, 0.173, 0.136, gold_foil),
        (0.311, 0.123, 0.057, brass),
        (0.536, 0.077, 0.449, composite),
        (0.741, 0.109, 0.063, brushed),
        (0.787, 0.099, 0.081, liner),
        (0.824, 0.081, 0.081, ceramic),
    ]:
        s.add(drum(28, 0.033), m @ T(0.0, y) @ S(r, h, r), coat)
    for k in (-1, 1):
        a = v([0.0, 0.786, 0.0])
        b = v([0.417 * k, 1.073, 0.143 * k])
        strut(s, m, a, b, 0.0117, iridium, 10)
        strut(s, m, a, mix(a, b, 0.291), 0.027, brass, 12)
        s.add(ball(11, 7), m @ T(b) @ S(0.021), ceramic)
    for j in range(2):
        a = np.linspace(0.0, 8.0 * tau, 171)
        q = np.stack(
            [0.087 * np.sin(a + pi * j), 0.34 + 0.42 * a / (8.0 * tau), 0.087 * np.cos(a + pi * j)],
            axis=-1,
        )
        s.add(ribbon(q, 0.0067, 6), m, gilding)


def tools(s):
    radio(s)
    tube = T(-0.381, -0.511, 1.191)
    s.add(cube(0.089, 1), tube @ T(0.0, 0.0, 0.017) @ S(1.086, 1.064, 0.134), liner)
    optics(s, tube)
    center = frame3((-0.647, 1.194, 1.757), (-0.211, 0.159, 1.0))
    for k in (-1, 1):
        for j in (-1, 1):
            a = v([-0.627 + 0.341 * k, 1.123, 0.684 + 0.361 * j])
            b = center[:3, :3] @ v([0.223 * k, 0.0, -0.421]) + center[:3, 3]
            s.link(a, b, 0.044, liner, n=16)
            s.link(mix(a, b, 0.714), b, 0.059, iridium, n=13)
            s.link(a, mix(a, b, 0.313), 0.063, brass, n=13)
    reflector(s, center)
    # A thermal shaft to the power deck follows the strut to the gimbal.
    harness(
        s,
        I,
        [
            (-0.527, 1.311, 0.41),
            (-0.567, 1.476, 0.567),
            (-0.571, 1.454, 0.926),
            (-0.621, 1.437, 1.237),
            (-0.624, 1.294, 1.411),
        ],
        0.037,
        coating,
        5,
    )
