"""Shoulder bearings, pressure sleeves, wrist bayonets and elbow relief."""

from evasuit_patch import ROOT_L, R, sleeve
from evasuit_cut import *

AXIS_Y = -0.634
AXIS_Z = 0.389
RAIL_R = 0.016
ELBOW = v([0.354, -0.498, 0.021])
WRIST = v([0.314, -0.584, 0.282])
GRIP = 0.291
FORE = unit(WRIST - ELBOW)
REACH = float(norm(WRIST - ELBOW)[0])
BELL = along(WRIST, FORE, (0, 1, 0))
FOREARM = along(ELBOW, -FORE, (0, 1, 0))


def mirror(side):
    return S(side, 1.0, 1.0)


def arcstrap(d, cloth, t, delta, depth, tint, axis, limits=(-pi, pi), samples=151, bound=False):
    """Circumferential lock band, relieved on both edges."""
    edge = np.linspace(*limits, samples)[None, :]
    u = edge / tau + 0.5
    k = v([-0.501, -0.481, -0.383, 0.0, 0.411, 0.482, 0.501])[:, None]
    h = v([-0.2, 0.59, 0.93, 1.0, 0.91, 0.73, -0.17])[:, None] * depth
    if bound:
        h = v([0.47, 0.73, 0.941, 1.0, 0.97, 0.78, 0.48])[:, None] * depth
    centre = t(edge) if callable(t) else t
    row = axis(centre + delta * k)
    cloth.facing(d, u, row, h, tint, uv=pair(edge * 0.0991, delta * k))
    for sign in (-1.0, 1.0):
        if bound:
            welt_line(
                d,
                cloth,
                u[0],
                np.ravel(axis(centre + delta * sign * 0.49)),
                tint,
                depth * 0.34,
                0.00107,
            )
        stitch(
            d,
            cloth,
            u[0],
            np.ravel(axis(centre + delta * sign * 0.354)),
            REEF if tint in (INK, AZURE, BALLISTIC) else PIPING,
            depth + 0.000061,
            0.000215,
            0.00297,
        )


def seam_track(d, cloth, curve, axis, coords, spacing=0.026):
    u = curve / tau + 0.5
    v0 = axis(coords)
    welt_line(d, cloth, u, v0, FLEX, 0.00019, 0.001182)
    for k in (-1.0, 1.0):
        stitch(d, cloth, u + spacing * k / tau, v0, PIPING, 0.000299, 0.000271)
        stitch(d, cloth, u + spacing * k * 1.72 / tau, v0, HEMP, 0.000137, 0.000172)


def upper(s, side):
    m = mirror(side) @ ROOT_L
    start = -0.184
    end = 0.168
    axis = lambda t: (t - start) / (end - start)
    a = np.linspace(-pi, pi, 213)[None, :]
    t = np.linspace(start, end, 201)[:, None]
    p = sleeve(a, t, side)
    ao = 1.0 - 0.219 * f(-t, 0.107, 0.166) - 0.214 * f(t, 0.131, 0.171)
    ao = ao - 0.116 * f(np.cos(a + 1.037), 0.55, 0.97) * f(t, 0.019, 0.106)
    cloth = Cloth(p, pair(a * R, t), ao + 0.0 * a)
    s.add(cloth.mesh, m, THERMAL)
    d = Dress()
    cap(d, cloth, THERMAL)
    rib = np.linspace(-0.138, 0.137, 175)
    q = side * 0.561
    seam_track(d, cloth, 0.928 + 0.066 * np.sin(rib * 34.0 + q), axis, rib)
    seam_track(d, cloth, -0.97 + 0.067 * np.cos(rib * 48.0 + q), axis, rib)
    seam_track(d, cloth, 2.117 + 0.103 * np.sin(rib * 26.0 + q), axis, rib, 0.041)
    arcstrap(d, cloth, lambda a: 0.106 + 0.008 * np.cos(2.0 * a + q), 0.018, 0.00178, CORDURA, axis)
    arcstrap(
        d, cloth, lambda a: -0.106 + 0.007 * np.cos(2.0 * a + q), 0.024, 0.00171, CORDURA, axis
    )
    # Braided compression crossover at the inner elbow.
    fraction = np.linspace(0.0, 1.0, 59)[None, :]
    t = np.linspace(-0.137, 0.128, 167)[:, None]
    inside = -2.173 + 0.163 * np.sin(21.0 * t)
    outside_seam = -0.97 + 0.067 * np.cos(t * 48.0 + q) - 0.053 - 0.237 * f(t, 0.044, 0.107)
    shifted = mix(inside, outside_seam, fraction)
    envelope = np.sin(fraction * pi)
    h = (0.00134 + 0.000319 * np.sin(397.0 * t)) * envelope + 0.000317
    cloth.facing(d, shifted / tau + 0.5, axis(t), h, BALLISTIC, uv=pair(shifted * R, t))
    for j in (0, -1):
        welt_line(d, cloth, shifted[:, j] / tau + 0.5, axis(t[:, 0]), REEF, 0.00037, 0.000751)
    for j in (3, -4):
        stitch(
            d,
            cloth,
            shifted[:, j] / tau + 0.5,
            axis(t[:, 0]),
            HEMP,
            h[:, j] + 0.00021,
            0.000217,
            0.002913,
        )
    if side < 0:
        arcstrap(d, cloth, 0.026, 0.057, 0.00311, AZURE, axis)
        arcstrap(d, cloth, -0.014, 0.009, 0.00211, INK, axis)
        arcstrap(d, cloth, 0.07, 0.011, 0.00231, AZURE, axis)
        arcstrap(d, cloth, 0.008, 0.0037, 0.00386, GILT, axis)
        for t in (0.013, 0.039):
            cloth.stud(d, 0.611, axis(t), 0.0063, PLUG, CLOSED, 0.00581)
    else:
        arcstrap(d, cloth, 0.077, 0.011, 0.00166, SNOW, axis)
        arcstrap(d, cloth, -0.083, 0.011, 0.00231, AZURE, axis, samples=239, bound=True)
    give(s, d, m)


def shoulder(s, side):
    """Restrained gimbal and the quarter-turn locks of the shoulder seal."""
    base = mirror(side) @ along((0.222, -0.265, -0.005), (0.944, -0.304, 0.087), (0.0, 0.0, 1.0))
    for r0, r1, h0, h1, col in [
        (0.052, 0.107, -0.048, -0.006, SEAL),
        (0.085, 0.112, -0.043, -0.027, PEARL),
        (0.103, 0.111, -0.027, -0.023, POLISHED),
        (0.069, 0.116, -0.023, -0.013, NIGHT),
        (0.069, 0.114, -0.013, -0.009, CHAMPAGNE),
        (0.067, 0.117, -0.009, 0.014, ENAMEL),
        (0.069, 0.114, 0.014, 0.017, BRUSHED),
        (0.039, 0.111, 0.017, 0.024, SEAL),
        (0.041, 0.108, 0.024, 0.038, CERULEAN),
        (0.049, 0.109, 0.038, 0.043, PLUG),
    ]:
        bezel(s, base, col, r0, r1, h0, h1, 0.00107, 112)
    for i in range(16):
        m = base @ Y((i + 0.33) * tau / 16)
        stud(s, m @ T(y=0.002, z=0.117), 0.00317, BRUSHED)
        if i % 4 == 0:
            mount = m @ T(y=-0.009, z=0.1131)
            tile(s, mount, NIGHT, 0.031, 0.034, 0.007)
            tile(s, mount @ T(z=0.0067), BRUSHED, 0.021, 0.029, 0.006)
            tile(s, mount @ T(y=0.003, z=0.0127), CHAMPAGNE, 0.018, 0.016, 0.00184)
            for x in (-0.006, 0.006):
                stud(s, mount @ T(x, -0.009, 0.0127), 0.00169)


def lower(s, side):
    m = mirror(side) @ FOREARM
    start = -REACH + 0.021
    end = 0.087
    axis = lambda t: (t - start) / (end - start)
    a = np.linspace(-pi, pi, 176)[None, :]
    t = np.linspace(start, end, 191)[:, None]
    d = field(
        t,
        [
            (start, 0.058),
            (-0.224, 0.073),
            (-0.202, 0.078),
            (-0.184, 0.079),
            (-0.142, 0.084),
            (-0.086, 0.092),
            (-0.033, 0.095),
            (0.0, 0.092),
            (0.042, 0.083),
            (0.067, 0.064),
            (0.086, 0.023),
            (0.087, 0.007),
        ],
    )
    phase = side * 0.551
    k = np.cos(a)
    inside = 0.5 + 0.5 * k
    bunch = 0.816 * roll((t + 0.199 + 0.0047 * np.cos(3.0 * a + phase) + 0.0067 * k) / 0.00471)
    bunch += 0.421 * roll(
        (t + 0.184 - 0.009 * np.cos(2.0 * a) + 0.0041 * np.cos(7.0 * a + phase)) / 0.0041
    )
    bunch += 0.493 * roll((t + 0.158 - 0.011 * np.cos(3.0 * a + phase) + 0.0036 * k) / 0.00481)
    bunch += 0.281 * roll(
        (t + 0.129 - 0.023 * np.cos(2.0 * a - phase) - 0.0037 * np.cos(5.0 * a)) / 0.00813
    )
    bunch += 1.36 * roll(
        (t + 0.096 - 0.023 * np.sin(a + phase) - 0.0047 * np.cos(3.0 * a)) / 0.00641
    )
    bunch += 1.24 * roll(
        (t + 0.076 - 0.019 * np.cos(2.0 * a + phase) - 0.0077 * np.sin(a)) / 0.0071
    )
    bunch += 1.43 * roll(
        (t + 0.05 - 0.011 * np.cos(2.0 * a - phase) + 0.0074 * np.cos(a * 4.0)) / 0.00641
    )
    bunch += 0.871 * roll((t + 0.041 + 0.018 * np.cos(3.0 * a + phase)) / 0.00521)
    bunch += 0.291 * np.cos(3.0 * a + 31.0 * t) * np.sin(9.0 * a - 79.0 * t + 2.0 * k)
    bunch += 0.163 * np.cos(22.0 * a + 39.0 * t + phase) * np.cos(8.0 * a + 81.0 * t)
    seam = 0.844 + 0.161 * np.cos(24.0 * t + phase)
    d = d + (0.00391 + 0.00173 * inside) * bunch * f(t, start, -0.211) * f(t, 0.031, -0.04)
    d += 0.00211 * welt((np.abs(a) - seam) / 0.031)
    d += 0.00121 * welt((t + 0.122 + 0.023 * np.cos(a)) / 0.00247)
    p = grid(d * np.sin(a), t, d * k * (1.0 - 0.096 * f(t, -0.14, -0.018) * inside))
    ao = 1.0 - 0.169 * f(t, -0.071, 0.046) * inside - 0.203 * f(t, -0.218, start)
    cloth = Cloth(p, pair(a * 0.086, t), ao)
    s.add(cloth.mesh, m, PARCHMENT)
    d = Dress()
    cap(d, cloth, PARCHMENT)
    rib = np.linspace(-0.218, 0.019, 163)
    curve = 0.844 + 0.161 * np.cos(24.0 * rib + phase)
    seam_track(d, cloth, curve, axis, rib, 0.033)
    seam_track(d, cloth, -curve, axis, rib, 0.033)
    arcstrap(d, cloth, lambda a: -0.122 - 0.023 * np.cos(a), 0.019, 0.00173, CORDURA, axis)
    arcstrap(d, cloth, -0.197, 0.016, 0.00217, BALLISTIC, axis)
    arcstrap(d, cloth, -0.174, 0.014, 0.00211, AZURE, axis)
    arcstrap(d, cloth, -0.162, 0.004, 0.00187, INK, axis)
    # Inset elbow guards follow the underside of the elbow, not the camera.
    for sign in (-1.0, 1.0):
        row = np.linspace(-0.142, 0.06, 103)[:, None]
        angle = (
            sign * np.linspace(pi, 1.71, 45)[None, :]
            + 0.044 * np.cos(81.0 * row) * np.linspace(0.0, 1.0, 45)[None, :]
        )
        env = f(row, -0.142, -0.131) * f(row, 0.061, 0.049)
        z = 0.00139 * env + 0.00071 * np.cos(331.0 * row) * env * f(row, -0.073, -0.032)
        if sign > 0:
            angle = angle[:, ::-1]
            angle[:, -1] = pi
        else:
            angle[:, 0] = -pi
        cloth.facing(d, angle / tau + 0.5, axis(row), z, KEVLAR, uv=pair(angle * 0.083, row))
        welt_line(
            d,
            cloth,
            (angle[:, 0 if sign > 0 else -1]) / tau + 0.5,
            axis(row[:, 0]),
            HEMP,
            0.0007,
            0.001171,
        )
    give(s, d, m)


def wrist(s, side):
    base = mirror(side) @ BELL
    for inner, outer, start, end, col in [
        (0.044, 0.079, -0.067, -0.058, NIGHT),
        (0.064, 0.078, -0.059, -0.049, BRUSHED),
        (0.051, 0.077, -0.051, -0.041, SEAL),
        (0.047, 0.079, -0.042, -0.030, ENAMEL),
        (0.066, 0.078, -0.030, -0.027, DARK),
        (0.064, 0.079, -0.027, -0.023, CHAMPAGNE),
        (0.057, 0.08, -0.023, -0.009, CERULEAN),
        (0.052, 0.076, -0.009, -0.005, POLISHED),
        (0.044, 0.072, -0.005, 0.0, SILICONE),
        (0.047, 0.073, 0.0, 0.009, PEARL),
        (0.037, 0.068, 0.009, 0.015, PLUG),
        (0.033, 0.065, 0.015, 0.022, NIGHT),
    ]:
        bezel(s, base, col, inner, outer, start, end, 0.00091, 92)
    for i in range(24):
        m = base @ Y((i + 0.622) * tau / 24.0)
        stud(s, m @ T(y=-0.036, z=0.07903), 0.00261, PLUG)
        if i % 6:
            tile(s, m @ T(y=-0.016, z=0.0799), PEARL, 0.00233, 0.006, 0.00099, 0.000661, 0.00017, 3)
        else:
            tile(s, m @ T(y=-0.014, z=0.078), CLOSED, 0.033, 0.026, 0.006)
            tile(s, m @ T(y=-0.009, z=0.082), DARK, 0.027, 0.039, 0.008)
            tile(s, m @ T(y=-0.011, z=0.089), CHAMPAGNE, 0.018, 0.032, 0.004)
            for k in (-1.0, 1.0):
                stud(s, m @ T(x=k * 0.005, y=-0.016, z=0.093), 0.00229)
            for q in range(3):
                tile(
                    s,
                    m @ T(y=-0.005 + q * 0.003, z=0.093),
                    BRASS,
                    0.014,
                    0.0014,
                    0.00081,
                    0.00063,
                    0.00019,
                )


def sleeves(s):
    for side in (-1, 1):
        upper(s, side)
        shoulder(s, side)
        lower(s, side)
        wrist(s, side)
