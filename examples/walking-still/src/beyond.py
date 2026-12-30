"""Two voices. One casts a shadow a few seconds before she has a body."""

from math import sin, cos, pi
import numpy as np
from monument.space import T, S, v, smooth, mix
from monument.geometry import mat, ball
from monument.particles import spray
from score import BY_NAME, travel, step
from coda import REST
from landfall import knoll, surfline, track_window
from matter import steps, harp

MASKED_TAGS = (463, 464, 465, 466)
CLIFF = travel(144.0) - travel(133.25)


def landfall(t):
    """Last descent, in metres above the sand. Keep a long approach and
    bring the vertical velocity to zero on the last centimetre."""
    dt = max(0.0, 194.64 - t)
    return 0.16 * dt**2 + (0.0107 + 0.0057 * smooth(191.97, 191.5, t)) * dt**9


def build(s, name):
    if name in {"meadow", "ascent", "threshold"}:
        from transfer import causeway

        causeway(s, name)
    if name == "meadow":
        knoll(s)
        return
    if name in {"ascent", "threshold", "galaxies"}:
        # Keep a geometric anchor outside the gate even on a bare sky test.
        s.add(ball(4, 2), T(-11, -3214, 0), mat("000000", wear=0))
    if name == "ascent":
        # Exit the cliff on the same step. It continues behind the traveller
        # while Earth itself falls away in the atmospheric pass.
        with s.scope(
            lambda c: T(
                -CLIFF,
                -0.961 * max(0.0, c.t - 144.28) ** 2 - 2600.0 * smooth(147.01, 150.72, c.t),
                0,
            )
        ):
            knoll(s)
    if name in {"threshold", "galaxies", "strand"}:
        steps(s, name)
    if name == "galaxies":
        harp(s)
        from sidereal_texture import atlas

        s.atlas = atlas()
    if name in {"strand", "answer"}:
        offset = travel(BY_NAME[name].time) - travel(191.50)
        # A continuous approach to the terrain. Launching the entire shore
        # in one transform keeps the waterline in contact with the stacks.
        with s.scope(lambda c: T(0, -min(3500.0, landfall(c.t)), 0)):
            floor = surfline(s, offset, name == "answer")
        if name == "answer":
            from coda import mountains
            from hinterland import horizon
            from firstlight import last_ledge

            with s.scope(mountains):
                horizon(s)
            # The plants at the rim are already on the beach as they approach.
            with s.scope(T(travel(REST) - travel(BY_NAME[name].time))):
                last_ledge(s, floor)
    # The hollow traveller casts his own silhouette against the sky.


def rig(c):
    t = c.t
    c.sun = (0.86, 0.31, -0.39)
    c.key = (3.91, 2.52, 1.14)
    c.sky = (0.091, 0.163, 0.331)
    c.horizon = (0.943, 0.735, 0.517)
    c.fog = (0.341, 0.423, 0.57)
    c.exposure = 0.77
    c.sunSize = 2.3
    c.shadow = (0.1, 0.71, 0.0, 5.73)
    c.probe = (6, 0.29, 0.12)
    c.penumbra = 0.0057
    c.grit = 0.62
    c.bloom = 0.957
    c.glow = 0.96
    c.contrast = 1.074
    if c.name in {"meadow", "ascent"}:
        twilight = smooth(135.74, 143.61, t)
        stars = smooth(138.71, 145.21, t)
        c.sun = (0.23 + 0.517 * twilight, 0.641 - 0.484 * twilight, -0.82 + 0.109 * twilight)
        c.key = mix(v([6.43, 3.83, 1.62]), v([1.54, 0.493, 0.276]), twilight)
        c.horizon = mix(v([0.963, 0.674, 0.417]), v([0.396, 0.123, 0.085]), twilight)
        c.sky = mix(v([0.124, 0.317, 0.52]), v([0.016, 0.031, 0.087]), twilight)
        c.fog = mix(v([0.477, 0.533, 0.583]), v([0.268, 0.079, 0.114]), twilight)
        c.density = 0.0073
        c.cloud = 0.67
        c.ambient = 0.48
        c.env = 0.53
        c.stars = stars * 1.72
        c.rays = 0.265
        c.shadow = (-0.43, 0.64, 0.98, 5.17)
        c.lamp(2, (-0.84, 2.23, -0.88), (0.207, 0.577, 0.86), 0.517)
        portrait = smooth(137.65, 139.26, t) * smooth(144.56, 142.26, t)
        c.lamp(3, (0.81, 2.13, 0.732), portrait * v([1.37, 1.19, 1.08]), 0.47)
        c.lamp(4, (-0.233, 2.12, -0.463), portrait * v([1.93, 0.68, 0.193]), 0.241)
        c.lamp(5, (0.296, 1.146, 0.453), portrait * v([0.114, 0.137, 0.184]), 0.319)
        if portrait > 0.03:
            c.shade(3, 0.51, c.head, 0.39)
        # Reflected sky in the shoulder plates as the camera cranes over
        # his head. A lower warm return catches the flexion of the ankle.
        walk = smooth(133.38, 134.24, t) * smooth(138.69, 137.51, t)
        if walk > 0.0:
            c.env += 0.117 * walk
            c.lamp(3, (1.13, 2.21, 0.39), walk * v([1.93, 1.21, 0.67]), 0.511)
            c.lamp(4, (-1.0, 1.62, -0.671), walk * v([1.63, 3.74, 5.86]), 0.43)
            c.lamp(5, (0.63, 0.37, 0.584), walk * v([1.19, 0.67, 0.193]), 0.31)
        if c.name == "ascent":
            c.aux[0, 0] = c.distance + CLIFF
            up = smooth(144.01, 156.8, t)
            c.aux[1] = (up, stars, twilight, 0)
            c.density = 0.0073 * (1.0 - up)
            c.slope = up
            c.key = mix(c.key, v([3.11, 4.24, 6.58]), up)
            c.sun = mix(v(c.sun), v([0.84, 0.63, -0.31]), up)
            c.sky = mix(c.sky, v([0.003, 0.009, 0.028]), up)
            c.horizon = mix(c.horizon, v([0.251, 0.394, 0.57]), up)
            c.env = 0.53 - 0.09 * smooth(144.12, 146.15, t)
            # The low sun comes clear of the distant thunderheads while
            # the point of view drops below the boots. Turn to follow the
            # cold upper light before the two shadows enter the frame.
            sunset = smooth(144.45, 146.13, t) * (1.0 - smooth(147.87, 151.48, t))
            c.sun = mix(c.sun, v([0.371 if c.tall else 0.541, 0.136, -0.937]), sunset)
            c.key = mix(c.key, v([5.7, 2.764, 0.846]), sunset)
            rim = smooth(144.77, 146.2, t) * (1.0 - smooth(150.57, 152.17, t))
            if rim > 0.0:
                c.lamp(3, (0.74, 2.26, 1.3), v([0.47, 0.343, 0.433]) * rim, 0.634)
                c.lamp(4, (-0.83, 1.393, 0.67), v([0.264, 0.531, 0.824]) * rim, 0.614)
                c.lamp(5, (0.247, 0.173, 0.789), v([0.216, 0.123, 0.093]) * rim, 0.713)
    if c.name == "ascent" and t > 154.81:
        # Arrive in the same Earth light and upper sky before either
        # spacecraft or traveller separates. Keep all cues continuous.
        blend = smooth(154.81, 156.835, t)
        c.sun = mix(v(c.sun), v([0.586, 0.285, -0.739]), blend)
        c.key = mix(v(c.key), v([2.31, 3.69, 5.11]), blend)
        c.sky = mix(v(c.sky), v([0.0023, 0.0046, 0.0141]), blend)
        c.horizon = mix(v(c.horizon), v([0.057, 0.106, 0.23]), blend)
        c.fog = mix(v(c.fog), v([0.003, 0.009, 0.017]), blend)
        c.shadow = mix(v(c.shadow), v([-1.71, 0.89, 0.0, 7.14]), blend)
        c.density *= 1.0 - blend
        c.cloud *= 1.0 - blend
        c.stars *= 1.0 - blend
        c.rays *= 1.0 - blend
        c.env = mix(c.env, 0.287, blend)
        c.exposure = mix(c.exposure, 0.847, blend)
        c.bloom = mix(c.bloom, 1.037, blend)
        c.lamp(2, (-0.83, 2.0, -1.11), v([0.394, 1.46, 3.197]) * blend, 0.53, 0.036 * blend)
        c.lamp(3, (1.13, 0.53, 0.74), v([1.38, 0.49, 0.21]) * blend, 0.47, 0.014 * blend)
    if c.name in {"threshold", "galaxies"}:
        corona = smooth(164.06, 170.81, t) * smooth(177.13, 174.59, t)
        c.sun = (0.586, 0.285, -0.739)
        c.key = mix(v([2.31, 3.69, 5.11]), v([8.14, 3.58, 0.837]), corona)
        c.sky = (0.0023, 0.0046, 0.0141)
        c.horizon = (0.057, 0.106, 0.23)
        c.fog = (0.003, 0.009, 0.017)
        c.density = 0.0
        c.cloud = 0.0
        c.stars = 0.0
        c.exposure = 0.847
        c.env = 0.287
        c.rays = 0.0
        c.shadow = (-1.71, 0.89, 0.0, 7.14)
        c.bloom = 1.037
        c.lamp(2, (-0.83, 2.0, -1.11), (0.394, 1.46, 3.197), 0.53, 0.036)
        c.lamp(3, (1.13, 0.53, 0.74), (1.38, 0.49, 0.21), 0.47, 0.014)
        if c.name == "threshold":
            c.aux[1] = (smooth(159.7, 166.4, t), corona, smooth(165.1, 172.3, t), 0.0)
            # The ring keeps shining on the empty shell after the transfer.
            gate = 0.378 + 0.68 * (296.083 - c.step)
            spill = smooth(158.11, 159.87, t) * smooth(164.06, 163.33, t)
            if spill > 0.0:
                c.lamp(4, (gate - 0.13, 1.58, -0.54), spill * v([0.51, 1.711, 3.54]), 0.27)
                c.lamp(5, (gate + 0.19, 1.03, 0.73), spill * v([1.37, 0.831, 0.416]), 0.46)
        else:
            c.aux[1] = (
                smooth(177.11, 180.17, t),
                smooth(181.2, 183.78, t),
                smooth(185.61, 191.83, t),
                1.293,
            )
    if c.name in {"strand", "answer"}:
        splash = smooth(212.41, 212.66, t) * smooth(216.71, 213.0, t)
        warm = smooth(212.55, 225.71, t)
        c.sun = (0.751, 0.149, -0.697)
        c.key = mix(v([4.91, 2.41, 1.281]), v([3.76, 2.99, 2.56]), warm)
        c.sky = mix(v([0.024, 0.049, 0.153]), v([0.064, 0.193, 0.461]), warm)
        c.horizon = mix(v([1.34, 0.53, 0.237]), v([1.47, 0.859, 0.47]), warm)
        c.fog = mix(v([0.557, 0.383, 0.369]), v([0.657, 0.521, 0.431]), warm)
        c.density = 0.0071
        c.sunSize = 2.96
        c.shadow = (0.12, 0.716, 0.01, 4.42)
        c.stars = 0.0
        c.bloom = 1.047
        c.env = 0.61
        c.glow = 0.916
        c.ambient = 0.643
        c.exposure = 0.733 - 0.047 * warm
        c.probe = (5, 0.41, 0.145)
        c.rays = 0.227
        c.penumbra = 0.012
        c.lens_grade = 0.066
        c.vignette = 0.91
        c.aux[1] = (travel(t) - travel(191.5), travel(t) - travel(REST), splash, 0.0)
        if c.name == "answer":
            # The sea and the mountains form a single promontory. Put
            # the light in its pass before the first glimpse of the rim.
            opening = smooth(213.61, 215.57, t)
            c.sun = mix(v(c.sun), v([1.0, 0.073, -0.16]), opening)
            veil = opening * smooth(218.21, 216.47, t)
            c.density = mix(c.density, 0.00213, veil)
            c.fog = mix(v(c.fog), v([0.28, 0.21, 0.31]), veil)
        c.tracks = track_window(t)
        # Remember the impact in shore space as both travellers rise away.
        from walker_pose import pose

        hit = pose(212.55, step(212.55), True).hand.copy()
        hit[0] += travel(212.55) - travel(t)
        c.aux[5, :3] = hit
        c.lamp(2, (-1.04, 2.21, -0.46), (0.57, 1.19, 2.57), 0.47)
        c.lamp(3, (0.96, 2.16, 0.819), (0.83, 0.57, 0.417), 0.61)
        c.lamp(4, hit + v([0.0, 0.121, 0.0]), splash * v([0.103, 0.73, 1.11]), 0.157, 0.13)
        c.lamp(
            5,
            (0.63, 1.76, -0.28),
            v([0.086, 0.57, 1.31]) * smooth(204.38, 206.13, t) * smooth(207.57, 207.12, t),
            0.167,
            0.04,
        )
        if t < 193.94:
            # The dawn warms the traveller as the coast comes into view.
            amount = smooth(191.50, 193.94, t)
            c.key = mix(v([2.31, 3.69, 5.11]), c.key, amount)
            c.sun = mix(v([0.586, 0.285, -0.739]), v(c.sun), amount)
            c.sky = mix(v([0.0023, 0.0046, 0.0141]), c.sky, amount)
            c.horizon = mix(v([0.057, 0.106, 0.23]), c.horizon, amount)
            c.fog = mix(v([0.384, 0.247, 0.291]), c.fog, amount)
            c.env = mix(0.287, c.env, amount)
            c.exposure = mix(0.847, c.exposure, amount)
            c.lens_grade = mix(-0.21, c.lens_grade, amount)
            c.bloom = mix(1.037, c.bloom, amount)
            c.glow = mix(0.96, c.glow, amount)
            c.vignette = mix(1.0, c.vignette, amount)
            c.ambient = mix(0.68, c.ambient, amount)
            c.cloud *= amount
            c.rays *= amount
            # The atmosphere already lies between us and the most distant
            # peaks, even when the travellers are far above the waterline.
            c.density *= smooth(191.5, 191.84, t)
            c.lamp(
                2,
                mix(v([-0.83, 2.0, -1.11]), v([-1.04, 2.21, -0.46]), amount),
                mix(v([0.394, 1.46, 3.197]), v([0.57, 1.19, 2.57]), amount),
                0.53 - 0.06 * amount,
                0.036 * (1.0 - amount),
            )
            c.lamp(
                3,
                mix(v([1.13, 0.53, 0.74]), v([0.96, 2.16, 0.819]), amount),
                mix(v([1.38, 0.49, 0.21]), v([0.83, 0.57, 0.417]), amount),
                0.47 + 0.14 * amount,
                0.014 * (1.0 - amount),
            )
        if t > 216.0:
            # The crane comes round the seaward side of their shoulders.
            # Let the headlands fall into blue shadow. A last thread of
            # evening light stays on the hair, cheek and folded sleeve.
            turn = smooth(216.0, 219.64, t)
            c.fog = mix(v(c.fog), v([0.156, 0.231, 0.394]), smooth(216.0, 219.27, t))
            c.key = mix(v(c.key), v([1.37, 0.96, 0.871]), turn)
            c.ambient -= 0.457 * turn
            c.env -= 0.296 * turn
            c.contrast += 0.087 * turn
            c.exposure -= 0.163 * turn
            catch = smooth(217.41, 219.36, t) * smooth(223.36, 221.85, t)
            c.contrast += 0.041 * catch
            c.bloom += 0.126 * catch
            c.glow += 0.187 * catch
            edge = mix(v([-1.04, 2.21, -0.46]), v([-0.76, 1.96, 0.513]), turn)
            fill = mix(v([0.96, 2.16, 0.819]), v([0.763, 2.41, 0.481]), turn)
            c.lamp(
                2,
                edge,
                mix(v([0.57, 1.19, 2.57]), v([14.82, 7.357, 3.54]), catch),
                0.47 - 0.253 * catch,
                0.0002 * catch,
            )
            c.lamp(
                3,
                fill,
                mix(v([0.83, 0.57, 0.417]), v([0.523, 0.757, 1.52]), catch),
                0.61 - 0.29 * catch,
            )
            c.lamp(1, (-0.945, 2.01, -1.34), v([0.653, 1.472, 2.06]) * catch, 0.216)
            c.lamp(5, (0.293, 2.51, -1.71), v([7.47, 5.46, 3.27]) * catch, 0.253)
            if catch > 0.01:
                c.shade(5, 0.267, (0.05, 1.539, -0.27), 0.84)
                c.shade(3, 0.336, (0.124, 1.59, -0.34), 0.75)
        if t >= 221.87:
            from firstlight import light

            light(c)
