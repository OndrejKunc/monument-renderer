"""Hermes II fuselage loft, windscreen, orbital doors and crew rescue hatch."""

from aero_skin import *


# Downrange station, beam radius, sill, crown, keel, superellipse exponent.
# The pressure cabin and the cargo bay share a continuous nose shoulder.
SECTIONS = v(
    [
        (-8.184, 1.848, 0.027, 1.817, -1.358, 0.814),
        (-7.765, 1.984, 0.061, 1.993, -1.472, 0.813),
        (-6.623, 2.053, 0.104, 2.119, -1.531, 0.827),
        (-4.642, 2.082, 0.139, 2.153, -1.572, 0.836),
        (-1.134, 2.091, 0.144, 2.161, -1.574, 0.837),
        (1.746, 2.071, 0.153, 2.162, -1.574, 0.827),
        (2.628, 2.033, 0.183, 2.21, -1.556, 0.814),
        (3.573, 1.946, 0.22, 2.422, -1.531, 0.799),
        (4.454, 1.839, 0.223, 2.491, -1.493, 0.789),
        (5.316, 1.703, 0.194, 2.414, -1.441, 0.774),
        (5.963, 1.589, 0.173, 2.193, -1.403, 0.771),
        (6.572, 1.491, 0.15, 1.763, -1.322, 0.781),
        (7.216, 1.389, 0.127, 1.283, -1.222, 0.809),
        (7.841, 1.274, 0.077, 1.026, -1.148, 0.833),
        (8.672, 1.083, -0.028, 0.718, -1.017, 0.886),
        (9.314, 0.886, -0.144, 0.49, -0.91, 0.944),
        (9.814, 0.623, -0.245, 0.234, -0.773, 0.976),
        (10.107, 0.388, -0.304, -0.009, -0.612, 0.992),
        (10.231, 0.222, -0.321, -0.162, -0.503, 0.998),
        (10.299, 0.063, -0.329, -0.279, -0.388, 1.0),
        (10.303, 0.003, -0.329, -0.327, -0.331, 1.0),
    ]
)
LOFT = PchipInterpolator(SECTIONS[:, 0], SECTIONS[:, 1:], axis=0)
Z0 = float(SECTIONS[0, 0])
Z1 = float(SECTIONS[-1, 0])


def spow(x, e):
    return np.sign(x) * np.abs(x) ** e


def point(z, a, off=0.0):
    width, sill, hi, lo, p = np.moveaxis(LOFT(z), -1, 0)
    co = np.cos(a)
    x = (width + off) * spow(np.sin(a), p)
    y = sill + spow(co, p) * np.where(co >= 0, hi - sill + off, sill - lo + off)
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def side(z, y, k, off=0.0):
    width, sill, hi, lo, p = np.moveaxis(LOFT(z), -1, 0)
    dy = (y - sill) / np.where(y >= sill, hi - sill, sill - lo)
    x = (width + off) * np.maximum(1.0e-10, 1.0 - np.minimum(1.0, np.abs(dy)) ** (2.0 / p)) ** (
        0.5 * p
    )
    return np.stack(np.broadcast_arrays(k * x, y, z), axis=-1)


def armature(z, a):
    h = 0.00027
    ds = point(z, a + h) - point(z, a - h)
    dt = point(np.minimum(z + h, Z1), a) - point(np.maximum(z - h, Z0), a)
    return unit(np.cross(dt, ds))


def axes_skin(z, a):
    normal = armature(z, a)
    along = unit(point(z + 0.0001, a) - point(z - 0.0001, a))
    return frame3(point(z, a), normal, along)


def contour(z):
    # The carbon nose protection wraps beneath the windscreen. It follows
    # the chine forward instead of cutting off the nose with a circular cap.
    a = np.clip((z - 7.889) / 2.31, 0.0, 1.0)
    return (
        1.829 - 0.084 * np.exp(-(((z - 6.841) / 1.143) ** 2)) - 1.8287 * a * a * (2.34 - 1.34 * a)
    )


def shell(s):
    z = np.r_[
        np.linspace(Z0, -6.299, 38),
        np.linspace(-6.279, 3.051, 181),
        np.linspace(3.069, 8.448, 187),
        np.linspace(8.463, 10.197, 85),
        np.linspace(10.199, Z1, 43),
    ]
    limit = contour(z)
    for k in (-1, 1):
        for first, last, coat, sub in [(0.0, limit, blanket, 94), (limit, pi, belly, 74)]:
            q = np.linspace(0.0, 1.0, sub)[:, None]
            a = k * mix(first, last, q)
            p = point(z, a)
            # Carrier coordinates use the actual stations. Beyond the full
            # pressure cabin the transverse scale follows the taper softly.
            v0 = a * (1.943 - 0.224 * np.clip((z - 5.864) / 3.741, 0.0, 1.0))
            s.add(patch(p, z[None, :] + 0.043, v0, armature(z, a)), I, coat)
        for t in (0.0, 0.061):
            h = np.linspace(0.0, 1.0, 8)[:, None]
            low = limit - (0.003 if t == 0.0 else 0.0)
            a = k * (low + t + h * (0.061 if t == 0.0 else 0.014))
            p = point(z, a, 0.0064)
            s.add(patch(p, z[None, :], a * 1.93, armature(z, a)), I, edgecap)
        # One continuous soot-resistant nose glove. The white crown flows
        # into a taper above the dark chin at both viewing angles.
        zf = np.r_[np.linspace(8.279, 10.197, 91), np.linspace(10.199, Z1, 45)]
        af = k * mix(contour(zf), pi, np.linspace(0.0, 1.0, 68)[:, None])
        nose = point(zf, af, 0.0057)
        s.add(patch(nose, zf[None, :], af * 1.177, armature(zf, af)), I, carbon)
    # Aft closing frame at the rocket interface.
    xy = point(Z0, np.linspace(0.0, tau, 184, endpoint=False))[:, :2]
    s.add(solid(xy, 0.074), T(0.0, 0.0, Z0 + 0.013), graphite)


def glazing(s, flight):
    # Every pane is bounded by an upper and a lower station line. A recessed
    # reveal steps through the weather seal, the aluminium doubler and the
    # pressure gasket before reaching the anti-reflective coated glass.
    intervals = np.array([0.0, 0.353, 0.651, 1.0])
    ribs = v(
        [
            [0.0, 7.187, 0.0, 5.938],
            [0.573, 6.939, 0.487, 5.827],
            [1.055, 6.146, 0.85, 5.297],
            [1.307, 4.317, 1.071, 4.264],
        ]
    )
    edge = PchipInterpolator(intervals, ribs)

    def wind(u, w, k, off=0.0):
        lo, z0, hi, z1 = np.moveaxis(edge(u), -1, 0)
        return point(mix(z0, z1, w), k * mix(lo, hi, w), off)

    for k in (-1, 1):
        u, w = rounded_uv(0.051, 0.197, 89, 35, 7)
        p = wind(u * 1.012, -0.051 + w * 1.11, k, 0.0121)
        s.add(patch(p, u, w), I, edgecap)
        rail = wind(u * 1.007, -0.021 + w * 1.054, k, 0.0153)
        s.add(patch(rail, u, w), I, seal)
        for i, (l, r) in enumerate(zip(intervals, intervals[1:])):
            u, w = rounded_uv((0.077, 0.094, 0.111)[i], 0.117, 42, 19, 6)
            for margin, depth, surf in [
                (0.0057, 0.0191, steelblue),
                (0.0087, 0.0241, graphite),
                (0.0141, 0.0263, nickel),
                (0.0153, 0.0277, seal),
                (0.0181, 0.0294, outer if flight else window),
            ]:
                x = mix(l + margin, r - margin, u)
                h = mix(0.021 + margin * 4.06, 0.977 - margin * 4.06, w)
                pts = wind(x, h, k, depth)
                if margin > 0.017:
                    s.add(pane(pts, u, w), I, surf, extra=(i, k, 0.0, 0.0))
                    s.pipe(trace(pts), 0.00657, seal, n=7)
                else:
                    s.add(patch(pts, u, w), I, surf)
            bolts = []
            for j in np.linspace(0.043, 0.959, 11):
                for w0 in (0.054, 0.946):
                    x = mix(l + 0.01, r - 0.01, j)
                    pos = wind(x, w0, k, 0.026)
                    n = unit(wind(x, w0, k, 0.036) - pos)
                    bolts.append(frame3(pos, n, (0.0, 1.0, 0.0)))
            if i == 0:
                for j in np.linspace(0.123, 0.877, 13):
                    x = l + 0.0093
                    pos = wind(x, j, k, 0.026)
                    n = unit(wind(x, j, k, 0.036) - pos)
                    bolts.append(frame3(pos, n, (0.0, 1.0, 0.0)))
            screw(s, bolts, 0.0081, nickel, 10)
        # Instrument service panels above the crew station.
        for j in range(2):
            h0 = 0.291 + j * 0.341
            u, w = oval(0.114, 0.129, 11, 11)
            for scale, depth, coat in [(1.0, 0.0057, graphite), (0.947, 0.0083, cowl)]:
                z = 4.819 + u * 1.117 * scale
                a = k * (h0 + w * 0.247 * scale)
                s.add(patch(point(z, a, depth), z, a * 1.791), I, coat)
        s.pipe(wind(np.linspace(0.047, 0.339, 43), 0.013, k, 0.031), 0.0051, brushed, 8)


def dorsal(s):
    angles = np.linspace(0.0, tau, 241)
    for z, b, skin in [
        (-8.141, 0.041, graphite),
        (-8.039, 0.028, titanium),
        (-7.811, 0.013, seal),
        (-6.643, 0.017, graphite),
        (-6.591, 0.0057, brushed),
        (1.997, 0.013, graphite),
        (2.03, 0.0057, nickel),
        (7.627, 0.0089, capsule),
    ]:
        s.pipe(point(z, angles, 0.004), b, skin, 7)
    zz = np.linspace(-6.637, 1.982, 193)
    for k in (-1, 1):
        # Split clamshell payload doors with a continuous thermal gap filler,
        # dual hinges and the staggered starboard latch row.
        for a, b, coat in [
            (0.003, 0.0113, seal),
            (0.017, 0.0067, ceramic),
            (0.819, 0.0181, graphite),
            (0.847, 0.0061, brushed),
        ]:
            s.pipe(point(zz, k * a, 0.0053), b, coat, 8)
        for t in np.linspace(-6.373, 1.736, 15):
            m = axes_skin(t, k * 0.816)
            s.add(cube(0.074, 1), m @ S(0.296, 0.087, 0.033), seal)
            s.add(cube(0.081, 1), m @ T(0.0, 0.0, 0.014) @ S(0.278, 0.069, 0.021), ceramic)
            s.add(
                drum(16, 0.021),
                m @ T(0.0, 0.0, 0.029) @ Z(pi * 0.5) @ S(0.022, 0.291, 0.022),
                graphite,
            )
            s.add(
                drum(16, 0.021),
                m @ T(0.0, 0.0, 0.029) @ Z(pi * 0.5) @ S(0.024, 0.167, 0.024),
                titanium,
            )
            for x in (-0.11, 0.11):
                screw(s, m @ T(x, 0.0, 0.05), 0.0083, steelblue, 10)
        # Antenna cover, latches and hatch pressure equalisation ducts.
        for j in range(2):
            z = -5.883 + j * 6.428
            m = axes_skin(z, k * 0.329)
            s.add(ball(36, 16), m @ S(0.264, 0.141, 0.032), graphite)
            s.add(ball(36, 16), m @ T(0.0, 0.0, 0.023) @ S(0.239, 0.124, 0.026), ceramic)
        for z in np.linspace(-6.067, 1.43, 9):
            m = axes_skin(z, k * 0.059)
            s.add(cube(0.073, 1), m @ S(0.14, 0.036, 0.023), ceramic)
            screw(s, m @ T(0.0, 0.0, 0.013), 0.013, steelblue, 12)
    # Vehicle and mission identifiers painted across the two payload doors.
    for k in (-1, 1):
        z = np.linspace(-6.542, 1.943, 111)[None, :]
        for lo, hi, coat in [(0.681, 0.704, naval), (0.707, 0.714, dorado)]:
            a = k * np.linspace(lo, hi, 6)[:, None]
            s.add(patch(point(z, a, 0.0067), z, a * 1.91), I, coat)


def access(s, flight):
    for k in (-1, 1):
        # Frangible crew egress hatch. All layers share a perimeter chart
        # and a local normal. The window does not float above the pressure seal.
        def skin(x, y, off=0.0):
            return side(2.954 - k * x, 0.697 + y, k, off)

        u, w = oval(0.394, 0.352, 12, 16)
        for width, height, depth, coat in [
            (1.231, 1.346, 0.008, steelblue),
            (1.2, 1.317, 0.0127, titanium),
            (1.181, 1.297, 0.0173, seal),
            (1.119, 1.237, 0.0232, cowl),
        ]:
            pts = skin(width * u, height * w, depth)
            s.add(patch(pts, width * u, height * w), I, coat)
        outline0 = trace(pts)
        stations = chain(outline0)
        n = 29
        ring = []
        for t in np.linspace(0.0, stations[-1], n, endpoint=False):
            p = outline0[np.argmin(np.abs(stations - t))]
            ring.append(tangent(skin, -k * (p[2] - 2.954), p[1] - 0.697, 0.028))
        screw(s, ring, 0.0131, graphite, 12)
        for radius, depth, coat in [
            (0.193, 0.028, graphite),
            (0.179, 0.038, nickel),
            (0.161, 0.0437, seal),
            (0.136, 0.0476, outer if flight else window),
        ]:
            u, w = rounded_uv(0.499, 0.499, 3, 3, 17)
            pts = skin(0.043 + (u - 0.5) * radius * 2.0, 0.169 + (w - 0.5) * radius * 2.0, depth)
            s.add(pane(pts, u, w), I, coat, extra=(4.0, k, 0.0, 0.0))
        centre = tangent(skin, 0.043, 0.169, 0.069)
        ringbolts(s, centre, 0.169, 14, 0.006, steelblue)
        for j in (-1, 1):
            m = tangent(skin, -0.568 * k, j * 0.247, 0.029)
            s.add(cube(0.047, 1), m @ S(0.079, 0.167, 0.039), steelblue)
            s.add(drum(20, 0.017), m @ T(0.0, 0.0, 0.017) @ S(0.031, 0.173, 0.031), titanium)
            s.add(drum(20, 0.019), m @ T(0.0, 0.0, 0.017) @ S(0.034, 0.083, 0.034), brushed)
        m = tangent(skin, 0.31 * k, -0.187, 0.041)
        s.add(cube(0.146), m @ S(0.169, 0.117, 0.037), graphite)
        s.add(cube(0.146), m @ T(0.0, 0.0, 0.017) @ S(0.123, 0.087, 0.009), seal)
        s.add(cube(0.171), m @ T(0.0, -0.016, 0.028) @ S(0.099, 0.018, 0.016), orange)
        p = tangent(skin, -0.837 * k, 0.116, 0.016)
        s.add(cube(0.017), p @ S(0.416, 0.103, 0.008), yellow)
        mark(s, "RESCUE", p @ T(0.0, 0.0, 0.0047), 0.327, 0.071, lettering, 0.121)
        arrow = solid([(-0.036, -0.104), (0.101, 0.0), (-0.036, 0.104)], 0.003)
        s.add(arrow, p @ T(0.261 * k, 0.0, 0.0036) @ S(k, 1.0, 1.0), yellow)
        # Four datum ports and the red cutaway locator.
        m = tangent(skin, -0.317 * k, 0.212, 0.031)
        s.add(drum(24, 0.03), m @ X(pi * 0.5) @ S(0.044, 0.014, 0.044), redmark)
        s.add(
            drum(24, 0.03), m @ T(0.0, 0.0, 0.008) @ X(pi * 0.5) @ S(0.034, 0.007, 0.034), paleprint
        )
        for y in (-0.219, -0.146, -0.073):
            m = tangent(skin, 0.916 * k, y, 0.015)
            s.add(cube(0.133), m @ S(0.197, 0.035, 0.038), brushed)
            s.add(cube(0.083), m @ T(0.0, 0.0, 0.017) @ S(0.183, 0.016, 0.026), graphite)


def manoeuvring(s):
    # Recessed reaction-control ports on both sides of the nose, with
    # individual thermal intrusions into the adjacent insulation blankets.
    for k in (-1, 1):
        for centre, angle, du, dv in [(8.058, 0.417, 0.47, 0.273), (8.291, 1.238, 0.571, 0.214)]:
            u, w = oval(0.282, 0.299, 21, 11)
            for ratio, d, coat in [(1.0, 0.017, graphite), (0.947, 0.0216, cowl)]:
                z = centre + du * u * 2.0 * ratio
                a = k * (angle + dv * w * 2.0 * ratio)
                s.add(patch(point(z, a, d), z, a * 1.12), I, coat)
            for x0, y0, r in [
                (-0.167, -0.06, 0.063),
                (0.038, 0.076, 0.084),
                (0.237, -0.053, 0.066),
            ]:
                m = axes_skin(centre + x0, k * (angle + y0))
                p = m @ T(0.0, 0.0, 0.024) @ X(pi / 2.0)
                s.add(drum(28, 0.057), p @ S(r, 0.03, r), edgecap)
                s.add(
                    wheel(0.819, 32), p @ T(0.0, 0.017) @ S(r * 0.981, 0.014, r * 0.981), heatsteel
                )
                s.add(drum(30, 0.041), p @ T(0.0, 0.017) @ S(r * 0.817, 0.006, r * 0.817), shadow)
                s.add(drum(28, 0.021), p @ T(0.0, 0.021) @ S(r * 0.439, 0.0031, r * 0.439), seal)
        for j in range(3):
            m = axes_skin(7.337 + j * 0.169, k * 1.354)
            s.add(ball(18, 9), m @ S(0.059, 0.046, 0.023), brushed)
            s.add(ball(14, 8), m @ T(0.0, 0.0, 0.021) @ S(0.031, 0.024, 0.016), edgecap)
        # Star tracker ports and paired pressure probes sit aft of the chines.
        for z, y in ((4.917, 0.414), (5.313, 0.417)):
            m = tangent(lambda x, h: side(z - k * x, y + h, k), 0.0, 0.0, 0.0093)
            s.add(ball(22, 9), m @ S(0.136, 0.071, 0.047), graphite)
            s.add(ball(22, 9), m @ T(0.0, 0.0, 0.021) @ S(0.121, 0.061, 0.039), ceramic)
            s.add(
                drum(14, 0.03),
                m
                @ T(-k * 0.069, 0.0, 0.059)
                @ Y(-k * pi * 0.5)
                @ X(pi * 0.5)
                @ S(0.017, 0.167, 0.017),
                brushed,
            )


def heraldry(s):
    for k in (-1, 1):
        # Name and flag have their own conformal charts. The first shot
        # can move almost tangent to the hull without exposing a flat card.
        flagshape(s, lambda x, y: side(-3.522 - k * x, 0.873 + y, k, 0.009), 1.604, 1.069, 0.023)
        decal(
            s,
            "HERMES II",
            lambda x, y: side(-0.224 - k * x, 0.911 + y, k, 0.0113),
            3.893,
            0.46,
            lettering,
            0.103,
        )
        for j, (w, paint) in enumerate(((0.337, naval), (0.056, dorado), (0.037, naval))):
            z = -1.947 - (0.0, 0.211, 0.271)[j]
            x0, y0 = oval(0.094, 0.243, 8, 2)
            plt = side(z - k * x0 * w, 0.519 - y0 * 0.023, k, 0.0116)
            s.add(patch(plt, x0, y0), I, paint)
        # A double trim follows the shoulder contour and fades into the
        # front chine. Its tip terminates before the RCS cluster.
        z = np.linspace(-6.813, 7.757, 139)[None, :]
        h = np.linspace(0.0, 1.0, 9)[:, None]
        factor = np.clip((7.76 - z) * 0.647, 0.025, 1.0)
        yc = 0.071 + 0.037 * np.sin(0.39 * z) + 0.174 * (1.0 - factor)
        for lo, hi, paint in [(-0.106, 0.084, naval), (-0.137, -0.111, dorado)]:
            ay = yc + factor * mix(lo, hi, h)
            s.add(patch(side(z, ay, k, 0.0091), z, ay), I, paint)
        # The flush vent doors below the mission markings are protected
        # by a carbon throat and eight louvres per manifold.
        for i, z0 in enumerate((-5.62, -4.699, 1.237)):
            x, y = oval(0.106, 0.29, 14, 7)
            w, h = (0.527, 0.137) if i < 2 else (0.473, 0.119)
            for scale, depth, coat in [(1.0, 0.0093, titanium), (0.91, 0.0113, seal)]:
                z = z0 + x * w * scale
                ay = 0.442 + y * h * scale
                s.add(patch(side(z, ay, k, depth), z, ay), I, coat)
            for xx in np.linspace(-0.411, 0.411, 9):

                def spot(u, w0):
                    return side(z0 + xx * w - k * u, 0.442 + w0, k)

                p = tangent(spot, 0.0, 0.0, 0.017)
                s.add(cube(0.024, 1), p @ Y(-k * 0.417) @ S(0.017, 0.81 * h, 0.009), brushed)
        for x in (-5.987, -4.357, -2.433, 1.816):

            def wall(z, y):
                return side(x - k * z, 0.494 + y, k)

            m = tangent(wall, 0.0, 0.0, 0.0063)
            s.add(drum(24, 0.09), m @ X(pi / 2.0) @ S(0.042, 0.013, 0.042), graphite)
            s.add(
                drum(24, 0.04),
                m @ T(0.0, 0.0, 0.0091) @ X(pi / 2.0) @ S(0.033, 0.007, 0.033),
                nickel,
            )
            screw(s, m @ T(0.0, 0.0, 0.013), 0.018, steelblue, 14)
        # Co-planar paint with thermal and pressure panel witness marks.
        m = tangent(lambda x, y: side(-4.693 - k * x, 1.104 + y, k), 0.0, 0.0, 0.014)
        mark(s, "OV 02", m, 0.287, 0.081, lettering, 0.131)
        for j in range(4):
            s.add(
                cube(0.0),
                m @ T(0.0, -0.076 - j * 0.019, 0.0) @ S(0.207 - 0.023 * j, 0.0083, 0.0017),
                steelblue,
            )


def body(s, flight):
    shell(s)
    glazing(s, flight)
    dorsal(s)
    heraldry(s)
    access(s, flight)
    manoeuvring(s)
