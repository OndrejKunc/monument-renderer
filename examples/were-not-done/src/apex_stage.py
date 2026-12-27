"""Kinematics of the long stroke stage, alignment spindle and exposure chuck.

A pre-alignment spin ends before insertion under the fixed projection optics.
The stage traverses alternate reticles in a serpentine pattern. The insert
is a time dilation at the transition into the last illuminated field.
"""

from apex_fab import *


PITCH = 0.184
GAUGE = 1.537
CHUCK_LIP = -0.015
APERTURE = 0.055
LOAD = -3.817
SCAN = 95.32
CLOSE = 96.275
FINISH = 96.86


def stop(q):
    t = sat(q)
    return t * t * t * (10.0 + t * (-15.0 + 6.0 * t))


def motion(sec):
    """X/Z at the optical axis, alignment angle and normalised beam power."""
    yaw = -0.571 * (1.0 - sat((sec - 93.932) / 0.817)) ** 3
    # Stage at X<0 presents the positive X die under the objective.
    first_x = (-3.5) * PITCH
    if sec < SCAN:
        u = stop((sec - 94.379) / 0.941)
        z = -PITCH * (1.0 - stop((sec - 94.461) / 0.399))
        return mix(LOAD, first_x, u), z, yaw, 0.0
    if sec < CLOSE:
        # Four field-widths in X, index one field in Z, four back.
        # Constant velocity through the lit section of each stroke.
        a = (sec - SCAN) / (CLOSE - SCAN)
        n = a * 2.0
        d = 1.0 if n < 1.0 else -1.0
        t = n % 1.0
        ramp = 0.111
        u = min(t, 1.0 - t)
        travel = (u - 0.5 * ramp if u >= ramp else 0.5 * u * u / ramp) / (1.0 - ramp)
        g = travel if t <= 0.5 else 1.0 - travel
        x = (-1.5 + 4.0 * d * (g - 0.5)) * PITCH
        z = PITCH * (smooth(0.82, 1.0, n) - smooth(1.84, 2.0, n))
        power = smooth(0.008, 0.113, u) * (
            0.87 + 0.083 * sin(173.0 * sec) + 0.051 * cos(136.0 * sec)
        )
        return x, z, yaw, power
    d = (sec - CLOSE) / (FINISH - CLOSE)
    x = PITCH * (-3.5 + d * d * (1.0 - 0.5 * d))
    power = (0.93 + 0.047 * cos(90.0 * sec) + 0.021 * sin(117.0 * sec)) * smooth(0.0, 0.117, d)
    return x, 0.0, yaw, power


def silicon_disc():
    # 300 mm, 775 micrometres thick, polished bevel and a V-notch. The
    # analytic thickness and the shader share the same local datum Y=0.
    rr = 1.5
    obj = lathe(
        [
            (0.0, -0.00775),
            (rr - 0.00215, -0.00775),
            (rr - 0.00031, -0.00683),
            (rr, -0.0052),
            (rr, -0.00187),
            (rr - 0.00069, -0.00089),
            (rr - 0.00251, 0.0),
            (0.0, 0.0),
        ],
        2048,
    )
    x, y, z = obj.data[:, :3].T
    z -= np.maximum(0.0, 0.01263 - np.abs(x) * 1.163) * (z > 1.46)
    return obj


def chuck(s):
    s.add(silicon_disc(), I, mat("273450", 0.763, 0.128, 0.0, 0.0, 203, PITCH))
    # Optically isolated retaining rim. The amber gauge lies on precisely
    # the projection of the concentric sidewall stripe from the preceding cut.
    for y, ri, ro, h, coat in [
        (-0.02775, 0.0, 1.489, 0.04, ebony),
        (-0.045, 1.482, 1.5043, 0.031, gunmetal),
        (-0.038, 1.508, 1.521, 0.032, bright),
        (-0.032, 1.521, 1.554, 0.027, goldplate),
        (-0.034, 1.554, 1.561, 0.028, tungsten),
        (-0.044, 1.561, 1.628, 0.026, gunmetal),
        (-0.042, 1.628, 1.636, 0.017, bright),
        (-0.076, 0.0, 1.649, 0.049, slate),
        (-0.128, 0.0, 1.681, 0.081, ebony),
        (-0.171, 0.0, 1.682, 0.024, gunmetal),
    ]:
        trim(s, y, ri, ro, h, coat, edge=0.00243, n=456)
    trim(s, CHUCK_LIP - 0.0009, GAUGE - 0.0063, GAUGE + 0.0063, 0.0049, amber_pin, 0.00075, 520)
    # Fine angular fiducials set into the tungsten angle encoder, with a
    # longer graduation every fifth mark and paired strokes at 30 degrees.
    for every, width, h, paint in [
        (720, 0.002, 0.013, argent),
        (72, 0.005, 0.028, bright),
        (12, 0.009, 0.038, goldplate),
    ]:
        s.add(cube(0.0), polar(every, 1.566 + h * 0.5, -0.0303) @ S(width, 0.00197, h), paint)
    s.add(cube(0.038), polar(12, 1.616, -0.029) @ S(0.059, 0.0041, 0.0097), amber_pin)
    s.add(cube(0.0), polar(12, 1.601, -0.0299, pi / 12.0) @ S(0.048, 0.0041, 0.0039), enamel)
    screws(s, polar(36, 1.611, -0.0304, pi / 36.0), 0.0082, paint=tin, n=14)
    # The laser-etched lot code lies on the inactive perimeter. Dicing
    # references identify the crystallographic notch from either side.
    textplate(
        s,
        "S   2 7 0 1   4 5   3 0 0",
        (0.0, 0.000025, -1.477),
        0.231,
        0.00883,
        bright,
        X(-pi / 2),
        0.000017,
    )
    for k in (-1, 1):
        s.box((k * 0.038, 0.000096, 1.483), (0.021, 0.000081, 0.0041), bright, 0.0)
        s.box((k * 0.038, 0.000096, 1.483), (0.0041, 0.000081, 0.021), bright, 0.0)


def bearings(s):
    # Stationary encoder readers, vacuum feedthroughs and hold-down studs.
    trim(s, -0.181, 0.0, 1.836, 0.068, rail, n=312)
    trim(s, -0.147, 1.707, 1.829, 0.054, ebony, n=312)
    trim(s, -0.123, 1.734, 1.815, 0.013, tin, n=312)
    trim(s, -0.117, 1.819, 1.83, 0.012, bright, n=312)
    trim(s, -0.118, 1.719, 1.73, 0.019, bright, n=312)
    screws(s, polar(36, 1.777, -0.115, pi / 36.0), 0.0187, gunmetal)
    s.add(cube(0.044), polar(72, 1.777, -0.116) @ S(0.024, 0.0021, 0.038), ebony)
    s.add(cube(0.044), polar(12, 1.777, -0.113) @ S(0.013, 0.0031, 0.027), blue_pin)
    for i, angle in enumerate([pi * 0.166, pi * 0.834, -pi * 0.234, -pi * 0.771]):
        m = Y(angle)
        arc(s, m, -0.101, 1.688, 1.829, -0.084, 0.084, 0.061, slate)
        arc(s, m, -0.071, 1.733, 1.819, -0.064, 0.064, 0.007, hardcoat)
        arc(s, m, -0.068, 1.711, 1.721, -0.066, 0.066, 0.007, goldplate if i % 2 else copperplate)
        screws(s, m @ polar(2, 1.782, -0.062, -0.045, 0.18), 0.0131, bright, n=16)
        arc(s, m, -0.065, 1.766, 1.787, -0.019, 0.019, 0.013, white_strip if i % 2 else blue_pin)
    # Octagonal granite platen with ceramic thrust pads at all four corners.
    loop = [
        (-1.541, 1.851),
        (1.541, 1.851),
        (1.86, 1.532),
        (1.86, -1.532),
        (1.541, -1.851),
        (-1.541, -1.851),
        (-1.86, -1.532),
        (-1.86, 1.532),
    ]
    sled = solid(loop, 0.118)
    s.add(sled, T(0.0, -0.259) @ X(-pi / 2), slate)
    s.add(sled, T(0.0, -0.204) @ S(0.996, 0.096, 0.996) @ X(-pi / 2), hardcoat)
    for angle in np.linspace(0, tau, 4, endpoint=False):
        for x in (-1, 1):
            m = Y(angle) @ T(x * 1.298, -0.196, 1.585)
            s.add(cube(0.077), m @ S(0.189, 0.054, 0.381), ebony)
            s.add(cube(0.053), m @ T(0.0, 0.028) @ S(0.151, 0.016, 0.346), argent)
            screws(s, [m @ T(0.0, 0.037, z) for z in (-0.112, 0.112)], 0.027, tungsten)
            s.add(cube(0.021), m @ T(0.0, 0.0371) @ S(0.069, 0.0031, 0.132), nitrile)
            s.add(cube(0.021), m @ T(0.0, 0.0398) @ S(0.031, 0.0041, 0.091), blue_pin)
        m = Y(angle) @ T(0.0, -0.261, 1.857)
        s.add(cube(0.134), m @ S(2.633, 0.072, 0.036), gunmetal)
        s.add(cube(0.104), m @ T(0.0, 0.0, 0.022) @ S(2.026, 0.018, 0.012), tungsten)
        s.add(cube(0.034), m @ T(0.0, 0.0, 0.029) @ S(0.937, 0.013, 0.009), blue_pin)


def railbed(s):
    # Linear induction bed, clamp blocks and datum rails fixed in space.
    s.box((-1.4, -1.14, 0.0), (16.0, 0.574, 8.0), ebony, 0.067)
    for z in (-2.43, -1.57, -1.16, -0.774, 0.774, 1.16, 1.57, 2.43):
        s.box((-1.4, -0.792, z), (16.0, 0.137, 0.287), hardcoat, 0.012)
        s.box((-1.4, -0.687, z), (16.0, 0.14, 0.163), rail, 0.016)
        s.box((-1.4, -0.612, z), (16.0, 0.0131, 0.091), bright, 0.0043)
        xs = v(np.arange(-8, 6, 0.337))
        pins = np.stack((xs, xs * 0.0 - 0.606, xs * 0.0 + z), axis=-1)
        screws(s, series(pins), 0.0188, gunmetal, n=12)
        for k in (-1, 1):
            s.box((-1.4, -0.64, z + k * 0.076), (16.0, 0.017, 0.022), bright, 0.0048)
    pitch = 0.041
    for z in (-2.151, -0.377, 0.377, 2.151):
        s.box((-1.4, -0.756, z), (15.452, 0.161, 0.412), ebony, 0.021)
        x = np.arange(-8.0, 6.0, pitch)
        pins = np.stack((x, x * 0.0 - 0.656, x * 0.0 + z), axis=-1)
        s.add(cube(0.0), series(pins) @ S(0.016, 0.039, 0.398), extruded if z > 0.0 else gunmetal)
        for k in (-1, 1):
            s.box((-1.4, -0.614, z + k * 0.217), (15.376, 0.043, 0.039), hardcoat, 0.019)
    for z in (-2.692, 2.692):
        s.box((-1.4, -0.653, z), (15.773, 0.336, 0.196), slate, 0.027)
        s.box((-1.4, -0.467, z), (15.748, 0.034, 0.033), white_strip, 0.042)
        x = np.arange(-8.0, 6.0, 0.052)
        grad = series(np.stack((x, x * 0.0 - 0.486, x * 0.0 + z + 0.059), axis=-1))
        s.add(cube(0.0), grad @ S(0.008, 0.005, 0.049), enamel)


def translator(s):
    railbed(s)
    slide = s.group(lambda c: T(motion(c.t)[0], 0.0, 0.0))
    s.under(slide)
    # Low-profile cross-slide. Both runners translate along X. The platen
    # translates independently in Z while the optical head remains fixed.
    s.box((0.0, -0.527, 0.0), (3.44, 0.151, 4.36), hardcoat, 0.021)
    for z in (-1.57, -1.16, 0.0, 1.16, 1.57):
        s.box((0.0, -0.563, z), (3.156, 0.128, 0.241), gunmetal, 0.083)
    for x in (-1.419, -0.853, 0.853, 1.419):
        s.box((x, -0.388, 0.0), (0.19, 0.132, 4.239), bright, 0.031)
        s.box((x, -0.391, 0.0), (0.216, 0.11, 4.078), ebony, 0.022)
    plate = s.group(lambda c: T(0.0, 0.0, motion(c.t)[1]))
    s.under(plate)
    s.box((0.0, -0.347, 0.0), (3.469, 0.076, 3.349), tungsten, 0.036)
    bearings(s)
    spindle = s.group(lambda c: Y(motion(c.t)[2]))
    s.under(spindle)
    chuck(s)
    s.under(0)
