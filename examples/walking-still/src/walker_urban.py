"""Walking Still • commuter layers and the first, almost weightless interface."""

from math import pi

import numpy as np

from monument.geometry import Shape, ball, cube, drum, gridcols, join, ribbon, rim
from monument.space import I, T, S, X, Y, Z, smooth, unit, v
from walker_boots import boots
from walker_bionic_fit import tailoring
from walker_face import face
from walker_form import ARM, FOREARM, OTHER, HEAD, CHEST, SPINE, ramp
from walker_gear import Fittings, Finish, bearing
from walker_mesh import rings
from walker_pose import xyz
from walker_props import handset


def frames(actor):
    """A copper lens carrier grows out from both hinges, then folds away."""
    finish = Finish(actor)
    eye = actor.form.eye
    for k in (-1, 1):
        pivot = v([0.046, 1.58, 0.086 * k])
        frame = Fittings(actor, HEAD)
        theta = np.linspace(0, 2 * pi, 75)
        co, si = np.cos(theta), np.sin(theta)
        z = 0.041 + 0.033 * np.sign(co) * abs(co) ** 0.673
        y = eye[1] + 0.022 * np.sign(si) * abs(si) ** 0.705 + 0.0016 * co
        x = 0.159 - 0.022 * (z / 0.073) ** 2 + 0.002 * si
        rim0 = np.stack((x, y, k * z), axis=1)
        frame.cable(rim0, 0.00264, finish.denim, 9)
        frame.cable(rim0[:36] + v([0.0013, 0.0012, 0]), 0.00123, finish.copper, 7)
        frame.cable(rim0[41:72] + v([0.001, 0.0006, 0]), 0.00076, finish.blue, 6)
        # Pin the hinge to the actual curve of the frame. A tiny air
        # gap between a flat tube end and the rim can read as a break
        # when the camera sweeps through the opposite three-quarter.
        joint = v([0.134, 1.589, 0.075 * k])
        elbow = v(
            [
                rim0[5],
                joint,
                [0.119, 1.59, 0.083 * k],
                [0.07, 1.585, 0.089 * k],
                [0.032, 1.586, 0.088 * k],
                [0.017, 1.562, 0.083 * k],
            ]
        )
        frame.cable(elbow, 0.0041, finish.black, 9)
        frame.cable(elbow[1:5] + [0, 0.001, 0.004 * k], 0.00141, finish.gold)
        frame.disk(joint, 0.00486, 0.0096, finish.steel, n=16)
        frame.disk(joint, 0.00508, 0.00246, finish.copper, n=16)
        frame.disk(joint + [0, 0.0049, 0], 0.00387, 0.00137, finish.denim, n=16)
        frame.disk(joint + [0, 0.0056, 0], 0.00168, 0.00081, finish.gold, n=8)
        frame.box((0.093, 1.587, 0.087 * k), (0.037, 0.013, 0.008), finish.steel, Y(0.073 * k))
        frame.box((0.101, 1.587, 0.091 * k), (0.012, 0.004, 0.001), finish.blue)
        # The two halves of the nose bridge travel with their own lens.
        # The smaller catch slips into the opposite copper ferrule.
        frame.cable(
            [[0.158, 1.581, 0.01 * k], [0.162, 1.585, 0.004 * k], [0.164, 1.586, 0.0]],
            0.0022,
            finish.denim,
        )
        frame.stud([0.164, 1.586, 0.0], 0.00261 if k > 0 else 0.00244, finish.copper)
        # Clear lenses with a narrow edge reflection and fine reticles.
        lens = actor.material(121, "75bac9", 0.22, 0.144, wear=0, arg=k)
        q = rim0[None, :-1, :]
        centre = v([0.151, eye[1], 0.04 * k])
        radius = np.linspace(0.001, 1, 10)[:, None, None]
        glass = centre + radius * (q - centre)
        glass[:, :, 0] += 0.0031 * np.sin(np.pi * radius[:, :, 0])
        frame.mesh(rings(glass), lens)
        with actor.changing(106.05, 0.98, pivot):
            frame.send()


def crown(actor):
    """Split titanium filaments run from the ear to the temple and occiput.

    The three guides and their appearance times are paired with groomRail
    in walker_geo. Each copper stop travels from a hinge to the parting.
    """
    finish = Finish(actor)
    u = np.linspace(0.0, 1.0, 41)
    phi = u * pi * 0.5
    for k in (-1, 1):
        hinge = v([0.044, 1.565, 0.084 * k])
        plate = Fittings(actor, HEAD)
        shell = actor.material(132, "45433e", 0.812, 0.34, wear=0.118)
        alloy = actor.material(132, "bbab88", 0.836, 0.312, wear=0.122)
        signal = actor.material(134, "beedfd", 0.163, 0.28, 1.617, wear=0.036)
        axis = X(k * pi / 2)
        for depth, r, h, mat in [
            (0, 0.019, 0.008, shell),
            (0.004, 0.016, 0.004, alloy),
            (0.007, 0.014, 0.003, finish.black),
            (0.009, 0.011, 0.002, finish.steel),
        ]:
            plate.disk(hinge + [0, 0, k * depth], r, h, mat, axis)
        plate.hoop(hinge + [0, 0, k * 0.011], 0.008, 0.00072, finish.copper, axis)
        plate.disk(hinge + [0, 0, k * 0.011], 0.0021, 0.001, signal, axis)
        with actor.changing(109.53, 0.81, hinge):
            plate.send()
        rails = Fittings(actor, HEAD)
        for tier in range(2):
            angle = u * 1.564
            x = 0.044 - (0.113 + 0.002 * tier) * np.sin(angle)
            y = 1.567 + 0.052 * np.sin(1.61 * angle) - (0.018 * tier) * np.sin(angle)
            # Rise gently over the upper helix, keeping the connector
            # seated behind the visible concentric rings of the earpiece.
            rise = np.clip(np.minimum(angle / 0.106, (0.305 - angle) / 0.17), 0.0, 1.0)
            outer = 0.0099 * rise**2 * (3.0 - 2.0 * rise)
            z = k * ((0.088 + 0.002 * tier) * np.cos(angle) + outer)
            path = np.stack((x, y, z), axis=1)
            rails.cable(path, 0.0041, shell, 9)
            rails.cable(path + [0.001, 0.002, 0.003 * k], 0.00116, alloy, 7)
            for i in [3, 11, 18, 24, 31]:
                rails.stud(path[i] + [0.002, 0.003, 0.003 * k], 0.0017, finish.copper)
        with actor.changing(110.06, 0.99, hinge):
            rails.send()
        band = Fittings(actor, HEAD)
        fork = np.stack(
            [
                0.046 + 0.061 * np.sin(phi),
                1.565 + 0.042 * np.sin(phi) + 0.013 * u,
                k * (0.087 - 0.023 * u**2),
            ],
            axis=1,
        )
        band.cable(fork, 0.0041, finish.silver, 10)
        band.cable(fork + [0.002, -0.002, 0.003 * k], 0.0012, shell)
        band.cable(fork[21:37] + [0.003, -0.002, 0.003 * k], 0.00062, signal)
        band.box(fork[-1], (0.013, 0.006, 0.0031), alloy, Z(0.602) @ Y(0.52 * k))
        with actor.changing(111.38, 0.9, hinge):
            band.send()
        # Clear both the helix and the curved parietal ridge. Leave room
        # for a pressed layer of hair, even under the travelling stop.
        ridge = np.maximum(0.0, 1.0 - ((phi - 0.679) / 0.484) ** 2)
        ear = np.maximum(0.0, 1.0 - ((phi - 0.135) / 0.15) ** 2)
        span = 1.0 + 0.097 * ridge**2 + 0.018 * ear**2
        arc = np.stack(
            [
                0.045 - 0.043 * np.sin(phi),
                1.565 + 0.131 * span * np.sin(phi),
                k * 0.092 * span * np.cos(phi),
            ],
            axis=1,
        )
        crown = Fittings(actor, HEAD)
        crown.cable(arc, 0.0035, alloy, 8)
        crown.cable(arc + [0.004, 0.003, 0.003 * k], 0.0021, shell)
        crown.cable(arc[:17] + [0.002, 0.003, 0.003 * k], 0.00065, signal)
        crown.stud(arc[-1], 0.00493 if k > 0 else 0.00471, finish.copper, 18)
        with actor.changing(112.39, 1.13, hinge):
            crown.send()


def signal(p, c):
    """Cubic bridge between the phone's display and the first lens."""
    t = smooth(105.26, 106.91, c.t)
    a = p.phone + p.phone_matrix[:3, 2] * 0.011
    b = xyz(p.bones[HEAD], v([0.142, 1.58, 0.074]))
    q = (1 - t) * a + t * b + v([0.142, 0.023, 0.174]) * (4 * t * (1 - t))
    return q


def outfit(actor):
    m = actor.material
    advancing = actor.name in {"bridge", "ring", "meadow", "ascent", "threshold"}
    finished = advancing and actor.name != "bridge"
    tailoring(actor, finished)
    face(actor, "city")
    if not finished:
        boots(actor, "street")
    if actor.name in {"street", "city"}:
        handset(actor)
        spark = ball(20, 13)

        def travel(p, c):
            amp = 0.00001 + 0.013 * sin_arc(c.t)
            return T(signal(p, c)) @ S(amp)

        actor.rigid(spark, m(118, "ffb65f", 0.24, 0.255, 6.1), travel)
    if actor.name != "street":
        if not advancing:
            frames(actor)
        crown(actor)
    if advancing:
        from walker_machine import assemble

        assemble(actor)


def sin_arc(t):
    return float(np.sin(np.pi * smooth(105.26, 106.91, t)))
