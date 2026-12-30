"""Linen sleeves on the shore. Follow the bent arm all the way into the shirt.

A linear blend from upper arm to collar loses most of the deltoid at the
salute. Here the grain of the cloth turns along a short curve from the
biceps to a point inside the ribs. Cross sections are transported along
the *posed* curve before the weave, topstitching and cuffs are skinned.
"""

from copy import copy
from functools import lru_cache
from math import pi, tau

import numpy as np
from monument.geometry import Shape, ball, ribbon
from monument.space import I, S, T, unit

from walker_cloth import loop
from walker_form import (
    ARM,
    CHEST,
    COLLAR,
    COUNT,
    FOREARM,
    OTHER,
    PELVIS,
    SPINE,
    ramp,
    side,
)
from walker_mesh import rings, strands

# Preserve the regular shader's arm/elbow pairs. The remaining helpers
# occupy a private contiguous palette and are invisible to the hand rig.
SECTIONS = np.r_[0:2, 5:10, 12:21, 23:32]
STATIONS = np.linspace(0.0, 1.0, len(SECTIONS))[:, None]
BODY_ROWS = 106
CAP_ROWS = (len(SECTIONS) - 1) * 4
CUT = 0.657
AROUND = 144


class Armscye:
    """Transport a round column of cloth across a moving shoulder."""

    def __init__(self, form, sign):
        self.sign = sign
        self.j = 0 if sign > 0 else OTHER
        self.woman = form.woman
        self.wrist, self.elbow, self.socket = (
            side(pt, sign).astype(float) for pt in (form.wrist, form.elbow, form.shoulder)
        )
        self.bend = np.linalg.norm(self.elbow - self.wrist) / np.linalg.norm(
            self.socket - self.wrist
        )
        self.tangent = unit(self.socket - self.elbow)
        self.forward = unit(np.cross(self.tangent, [0.0, 0.0, 1.0]))
        # Curve starts well clear of the pole of the deltoid. The final
        # row stays deep in the shirt, even during the reach over the sea.
        self.length = (1.0 - CUT) / (1.0 - self.bend) * np.linalg.norm(self.socket - self.elbow)
        self.stop = np.array(
            [0.011, self.socket[1] - 0.041, sign * (0.037 if self.woman else 0.043)]
        )
        self.bind = np.linalg.inv(self.frames(I, STATIONS))

    def frames(self, arm, t):
        """Frames in rib coordinates, from the end of the upper arm inwards.

        Drop the sleeve on a quadratic cut. Parallel transport across
        adjacent stations preserves the width of the gusset. Return a
        portion of the twist at the top to the grain of the chest panel.
        """
        axis = arm[:3, :3] @ self.tangent
        front = arm[:3, :3] @ self.forward
        joint = arm[:3, :3] @ self.socket + arm[:3, 3]
        # Raising the upper arm unlocks spare length down the side seam.
        # Cross-body reaches take less length and turn further forwards.
        lift = ramp(0.896, -0.094, axis[1]) * ramp(0.041, 0.413, -self.sign * axis[2])
        reach = ramp(0.691, 0.931, -axis[0]) * (1.0 - lift)
        raised = ramp(0.191, -0.626, axis[1]) * lift
        end = self.stop - joint
        end[0] -= 0.053 * reach
        end[1] += 0.024 * reach - 0.033 * lift - 0.022 * raised
        end[2] -= 0.011 * self.sign * lift
        start = self.length * axis
        # Let the sleeve travel behind the clasp rather than cutting
        # through it halfway up. The shoulder itself stays rounded.
        bow = np.array([-0.021 * lift, 0.0, 0.003 * lift * self.sign])
        path = joint - (1.0 - t) ** 2 * start + t * t * end + bow * np.sin(pi * t) ** 2
        derivative = start * (1.0 - t) + end * t + 0.5 * pi * bow * np.sin(2.0 * pi * t)
        length = np.linalg.norm(derivative, axis=1, keepdims=True)
        tangent = derivative / length

        # Rodrigues rotation taking the arm tangent to each section.
        # The curve has a fixed bend plane, so this is parallel transport.
        v = np.cross(axis, tangent)
        cross = np.cross(v, front)
        f = front + cross + np.cross(v, cross) / (1.0 + tangent @ axis[:, None])
        z = np.cross(f, tangent)

        roll = np.arctan2(z[-1, 0], f[-1, 0]) * ramp(-0.993, -0.913, f[-1, 0])
        angle = roll * ramp(0.251, 1.0, t)
        x_axis = np.cos(angle) * f + np.sin(angle) * z
        z_axis = np.cross(x_axis, tangent)
        # The gusset draws taut when the arm rises. Its bias across the
        # upper chest takes the strain without rolling the armpit shut.
        ease = ramp(0.083, 0.493, t) * ramp(0.976, 0.706, t)
        pull = lift * ease
        # When she braces a palm on the ground the inner bend can be
        # tighter than a circular cross section. Flatten only along the
        # curvature normal, preserving the width across the shoulder.
        acceleration = end - start + pi * pi * bow * np.cos(2.0 * pi * t)
        normal = acceleration - tangent * (acceleration * tangent).sum(1, keepdims=True)
        bend = np.linalg.norm(normal, axis=1, keepdims=True)
        normal /= np.maximum(1.0e-8, bend)
        radius = 2.0 * length * length / np.maximum(1.0e-8, bend)
        rest = 0.109 if self.woman else 0.127
        compression = 1.94 * np.maximum(0.0, 1.0 - radius / rest) ** 2
        # The forward edge sits below the shawl, with the deepest part
        # of the gusset on the opposite bias.
        for basis in (x_axis, z_axis):
            basis -= normal * (basis * normal).sum(1, keepdims=True) * compression
            bias = pull[:, 0] * basis[:, 0]
            basis[:, 0] -= 0.133 * bias
            basis[:, 1] -= 0.179 * bias
            basis[:, 2] += 0.241 * bias * self.sign
            # The bias binding at the pit pulls in towards the side
            # panel. Let the allowance roll under the seam, not outside it.
            draw = basis[:, 2] * self.sign * pull[:, 0]
            basis[:, 2] -= 0.149 * draw * self.sign
            basis[:, 1] += 0.079 * draw
        breadth = 1.0 - 0.051 * pull
        out = np.broadcast_to(np.eye(4), (len(t), 4, 4)).copy()
        out[:, :3, 0] = x_axis * breadth
        out[:, :3, 1] = tangent * length
        out[:, :3, 2] = z_axis * (1.0 - 0.057 * pull)
        out[:, :3, 3] = path
        return out

    def palette(self, pose):
        """One matrix per helper shared by the shell, binding and stitches."""
        result = pose.bones.copy()
        chest = result[CHEST]
        arm = result[ARM + self.j]
        local = np.linalg.solve(chest, arm)
        posed = self.frames(local, STATIONS)
        result[SECTIONS] = chest @ posed @ self.bind
        # Bracing on a palm can slightly extend the IK segment. The two
        # pieces meet at the exact same transform, even under that load.
        result[SECTIONS[0]] = arm
        return result

    def weights(self, station):
        """A negative station lies between wrist and start of the cap."""
        t = np.asarray(station).ravel()
        w = np.zeros((len(t), COUNT), np.float32)
        arm = t < 0.0
        b = ramp(self.bend - 0.084, self.bend + 0.093, CUT + t[arm])
        w[arm, ARM + self.j] = b
        w[arm, FOREARM + self.j] = 1.0 - b
        i = np.flatnonzero(~arm)
        p = np.minimum(1.0, t[i]) * (len(SECTIONS) - 1)
        n = np.minimum(len(SECTIONS) - 2, p.astype(int))
        fraction = p - n
        w[i, SECTIONS[n]] = 1.0 - fraction
        w[i, SECTIONS[n + 1]] = fraction
        return w


def mount(actor, rig):
    """Keep the original skeletal palette contiguous, including reflections.

    Called by Actor.finish after the other clothing has been submitted. A
    separate zero-area instance bank shares Actor.sew's normal packing and
    the existing depth, shadow, motion and portrait passes without altering
    the actor's public bones or their offsets.
    """
    palette = Shape([[0.0, 0.0, 0.0]], [[0, 0, 0]], [[0.0, 1.0, 0.0]])
    fitted = copy(actor)
    fitted.palette = palette
    fitted.offset = COUNT
    update = lru_cache(maxsize=1)(rig.palette)
    for index in range(COUNT):
        actor.scene.add(palette, lambda c, i=index: update(actor.frame(c))[i], parent=0)
    return fitted


def piping_position(theta):
    # The set-in seam turns up to the shoulder point and reaches lower at
    # the pit of the arm. It sits on the bias rather than across the grain.
    return (
        0.469 - 0.071 * np.cos(theta + 0.603) + 0.053 * np.exp(-4.0 * (1.0 - np.cos(theta + 2.16)))
    )


def tuck(x):
    """The upper ridge of a pressed fold casts a soft shadow in the valley."""
    return np.exp(-x * x) - 0.711 * np.exp(-(((x - 1.397) * 0.891) ** 2))


def cut(rig):
    k = rig.sign
    u0 = np.linspace(0.0, CUT, BODY_ROWS)[:, None]
    t = np.linspace(0.0, 1.0, CAP_ROWS + 1)[1:, None]
    # The cap and forearm share one continuous grid. Store the length
    # station for the two seam allowances that run over the same ripples.
    station = np.concatenate([u0 - CUT, t])
    angle = np.linspace(0.0, tau, AROUND, endpoint=False)[None, :]
    theta = k * angle
    w0, e0, h0 = rig.wrist, rig.elbow, rig.socket
    bend = rig.bend
    b = ramp(bend - 0.173, bend + 0.176, u0)
    lo = w0 + (e0 - w0) * (u0 / bend)
    hi = e0 + (h0 - e0) * ((u0 - bend) / (1.0 - bend))
    center = lo + (hi - lo) * b
    axis = unit(np.gradient(center, axis=0))
    forward = unit(np.cross(axis, [0.0, 0.0, 1.0]))
    out = unit(np.cross(forward, axis))
    cap = rig.frames(I, t)
    c = np.vstack((center, cap[:, :3, 3]))
    f = np.vstack((forward, cap[:, :3, 0]))
    side_axis = np.vstack((out, cap[:, :3, 2]))
    local = np.maximum(station, 0.0)
    u = np.concatenate((u0, CUT + 0.686 * t - 0.239 * t * t + 0.123 * t * t * t))
    girth = np.interp(
        u,
        [0.0, 0.067, 0.199, 0.333, 0.468, 0.62, 0.71, 0.813, 0.889, 1.016, 1.094, 1.23],
        [0.04, 0.05, 0.058, 0.064, 0.071, 0.079, 0.081, 0.083, 0.086, 0.091, 0.069, 0.033],
    )
    elbow = np.exp(-(((u - bend) / 0.159) ** 2))
    phase = (
        73.0 * u
        + 4.41 * np.cos(angle * 2)
        + 1.32 * np.sin(angle)
        + 2.71 * np.sin(10.21 * u + 1.6 * angle)
    )
    pleat = np.sin(7.0 * angle + 7.61 * u + 0.31 * k) + 0.47 * np.sin(13.0 * angle - 7.37 * u)
    ripple = 0.0025 * np.sin(phase) + 0.00154 * np.cos(57 * u + 3.0 * angle - 0.78 * pleat)
    fall = ripple * (0.287 + 0.77 * elbow + 0.577 * ramp(0.213, 0.02, u)) + 0.00313 * pleat
    # Fold families break at the elbow and fan out under the shoulder.
    # Their ends die away at unequal distances along the fabric.
    fan = theta + 0.38 * np.sin(u * 6.41 + 0.48) + 0.113 * k
    support = np.sin(fan)
    pin = local - piping_position(theta)
    rolls = 0.00311 * tuck((pin + 0.019) / 0.022) - 0.00139 * tuck((pin - 0.013) / 0.029)
    bias = np.cos(2.0 * theta + 0.573) + 0.594 * np.sin(3.0 * theta - 0.14)
    d = u + 0.058 * np.cos(fan - 0.24) + 0.013 * bias
    fold = (
        0.00313
        * tuck((d - 0.519 - 0.042 * np.sin(fan * 3.0 + 0.3)) / 0.026)
        * (0.5 + 0.5 * np.cos(fan - 0.6)) ** 1.7
    )
    fold += (
        0.00413
        * tuck((d - 0.447 + 0.021 * bias) / 0.024)
        * (0.5 + 0.5 * np.cos(fan + 0.69)) ** 1.53
    )
    fold += 0.00294 * tuck((d - 0.397 + 0.058 * np.cos(fan + 0.9)) / 0.026)
    fall *= 1.0 - 0.41 * ramp(0.524, 0.942, u)
    fall += fold + 0.00274 * np.sin(4.0 * theta - 0.16 + u * 5.49 + 0.58 * bias) * ramp(
        0.42, 0.64, u
    )
    case = tuck((u - 0.797 - 0.093 * np.cos(fan + 0.61) - 0.014 * bias) / 0.035)
    case += 0.713 * tuck((u - 0.853 - 0.091 * np.cos(fan + 0.524) - 0.014 * bias) / 0.021)
    case += 0.471 * tuck((u - 0.941 - 0.137 * np.cos(fan + 0.79) - 0.013 * bias) / 0.024)
    case *= 0.64 - 0.42 * support
    fall += 0.0061 * case + rolls
    # The long diagonal gathers terminate at the underside of the seam.
    # Shorter folds ride over them and die out before the elbow.
    dart = pin + 0.164 - 0.117 * np.sin(theta + 1.783) - 0.022 * np.cos(theta * 3.0)
    opening = (0.5 + 0.5 * np.cos(theta + 2.231)) ** 1.713
    bias_cut = 0.00593 * tuck(dart / 0.042) + 0.00463 * tuck(
        (dart + 0.116 + 0.039 * np.cos(theta)) / 0.031
    )
    fall += bias_cut * opening * ramp(0.577, 0.784, u) * ramp(0.036, -0.074, pin)
    # A tailor's tuck along the length of the sleeve.
    offset = theta - 1.04719755
    edge = 1.0 - np.cos(offset)
    turn = np.exp(-edge / 0.0034) - 0.613 * np.exp(-edge / 0.012)
    fall += 0.0052 * turn * ramp(0.076, 0.166, u)
    girth *= 0.859 if rig.woman else 1.0
    r = girth + fall * ramp(0.968, 0.691, local)
    # The chest end opens out to wrap the front and back panel.
    front = r * (1.0 + 0.139 * ramp(0.197, 0.789, local))
    coords = c[:, None] + f[:, None] * (front * np.cos(angle))[:, :, None]
    coords += side_axis[:, None] * (r * np.sin(angle))[:, :, None]
    ambient = np.clip(
        0.965 + 7.43 * fall - 0.16 * np.exp(-(((pin + 0.05) / 0.016) ** 2)), 0.722, 1.0
    )
    ambient *= 1.0 - 0.11 * ramp(0.47, 0.86, local) - 0.31 * ramp(0.791, 1.0, local)
    return coords, station[:, 0], ambient, center, axis


def piecewise(grid, s, azimuth):
    # Hit the triangles of the actual sleeve, including the wrap across
    # angle zero. A stitch on a steep gather must still sit on the fold.
    station = BODY_ROWS - 1 + CAP_ROWS * s
    theta = (azimuth * (AROUND / tau)) % AROUND
    i, j = np.floor(station).astype(int), np.floor(theta).astype(int)
    a, b = station - i, theta - j
    n = (j + 1) % AROUND
    p = grid[i, j]
    q = np.where((a > b)[..., None], grid[i + 1, j], grid[i, n])
    lo = np.minimum(a, b)[..., None]
    hi = np.maximum(a, b)[..., None]
    return (1.0 - hi) * p + (hi - lo) * q + lo * grid[i + 1, n]


def seam(actor, rig, coords, normal, station, edge_tint):
    k = rig.sign
    col = k * (AROUND // 6)
    thread = actor.material(105, edge_tint, rough=0.646, wear=0.161, arg=1, opt=1)
    first = int(0.125 * BODY_ROWS / CUT)
    end = BODY_ROWS + int(0.441 * CAP_ROWS)
    path = coords[first:end, col]
    actor.sew(ribbon(path, 0.00161, 7), thread, rig.weights(np.repeat(station[first:end], 7)))

    def trace(angle, s, height):
        pos = piecewise(coords, s, angle)
        norm = piecewise(normal, s, angle)
        return pos + norm * np.asarray(height)[..., None]

    # Raised welt, rolled selvage and a row of staggered slant stitches
    # in the small space between. Keep the two travellers' thread colours
    # close to the linen except at the narrow contrasting return.
    binding = actor.material(
        105, "cee1d6" if rig.woman else "b5a180", rough=0.739, wear=0.137, arg=1, opt=1
    )
    line = actor.material(
        105, "608582" if rig.woman else "86725a", rough=0.698, wear=0.127, arg=1, opt=1
    )
    tack = actor.material(108, "d7bc79" if rig.woman else "cba068", 0.159, 0.563, wear=0.124)
    t = np.arange(AROUND * 2) * tau / (AROUND * 2)
    for offset, material, r in ((-0.012, binding, 0.00154), (-0.057, line, 0.00113)):
        s = piping_position(k * t) + offset
        path = trace(t, s, 0.000561)
        actor.sew(loop(path, r), material, rig.weights(np.repeat(np.r_[s, s[:1]], 7)))

    n = 80
    along = np.linspace(0.0, 1.0, 7)[None, :]
    i = np.arange(n)[:, None]
    t = tau * (i + 0.54 * along) / n
    s = piping_position(k * t) - 0.021 - 0.027 * along + 0.0023 * np.sin(i * 3.114)
    rise = 0.000717 * np.sin(pi * along) - 0.000111
    embroider = trace(t, s, rise)
    radii = np.broadcast_to(0.000689 * (0.44 + 0.56 * np.sin(pi * along)), t.shape)
    actor.sew(strands(embroider, radii, 5, 0.741), tack, rig.weights(np.repeat(s, 5)))


def cuff(actor, rig, coords, center, axis, tint, edge_tint):
    # Preserve the signature double turn at the wrist, clear of the hand.
    k, j = rig.sign, rig.j
    col = k * (AROUND // 6)
    n = 21
    c = center[:n, None]
    band = coords[:n] - c
    w = np.linspace(0.0, 1.0, n)[:, None, None]
    theta = np.arange(AROUND)[None, :, None] * tau / AROUND
    top = c + band * (1.105 + 0.029 * np.sin(w * 5.79 + 1.4 * np.sin(theta * 3)))
    top += axis[:n, None] * (0.004 * w - 0.0057 + 0.0019 * np.sin(theta * 3 + 0.43 * k))
    lower = c[:1] + band[:1] * 0.521
    upper = c[-1:] + band[-1:] * 0.64
    cloth = actor.material(105, tint, rough=0.694, wear=0.147, arg=1, opt=1)
    thread = actor.material(105, edge_tint, rough=0.646, wear=0.161, arg=1, opt=1)
    actor.sew(rings(np.concatenate((lower, top, upper))), cloth, FOREARM + j)
    for i, width in [(0, 0.00197), (14, 0.00111), (20, 0.00182)]:
        actor.sew(loop(top[i], width), thread, FOREARM + j)
    if rig.woman:
        lapis = actor.material(160, "075569", 0.693, 0.331, wear=0.13)
        actor.sew(rings(c[3:15] + 1.032 * (top[3:15] - c[3:15])), lapis, FOREARM + j)
        for i, tag, color in ((3, 161, "ffbd5e"), (8, 162, "84f9fb"), (14, 161, "ffbd5e")):
            rail = c[i] + 1.036 * (top[i] - c[i])
            actor.sew(loop(rail, 0.00144), actor.material(tag, color, 0.64, 0.26), FOREARM + j)
    normal = unit(band[11, col])
    pt = top[11, col] + 0.0016 * normal
    stud = actor.material(108, "e0b46e", 0.38, 0.431, wear=0.118)
    actor.sew(ball(11, 8).place(T(pt) @ S(0.00391)), stud, FOREARM + j)


def fit(actor, tint, edge_tint):
    for k in (1, -1):
        rig = Armscye(actor.form, k)
        fitted = mount(actor, rig)
        coords, station, ao, center, axis = cut(rig)
        cloth = fitted.material(105, tint, rough=0.694, wear=0.147, arg=1, opt=1)
        mesh = rings(coords, ao)
        fitted.sew(mesh, cloth, rig.weights(np.repeat(station, AROUND)))
        normals = mesh.data[:, 3:6].reshape(coords.shape)
        seam(fitted, rig, coords, normals, station, edge_tint)
        cuff(fitted, rig, coords, center, axis, tint, edge_tint)


def yoke(actor, panel, angle, cloth):
    """Bias folds spread from each high side seam into the rib panel."""
    a = actor.form
    x, y, z = panel.transpose(2, 0, 1)
    co, si = np.cos(angle), np.sin(angle)
    flank = ramp(0.599, 0.921, abs(si))
    h = a.throat[1]
    pit = ramp(h - 0.176, h - 0.069, y) * ramp(h + 0.017, h - 0.046, y)
    ease = flank * pit
    # Longer buckles in the front piece turn into short, half-pressed
    # tucks where the cut curves around the opening for the sleeve.
    tension = ramp(h - 0.309, h - 0.178, y) * ramp(h + 0.01, h - 0.076, y)
    bias = 0.699 - 0.361 * co - 0.392 * si * si
    fall = (
        h
        - y
        - 0.081
        - 0.201 * co
        - 0.034 * np.sin(angle * 5.0 + 0.14)
        - 0.016 * np.cos(angle * 3.0)
    )
    fold = 0.0062 * tuck(fall / 0.018) + 0.0041 * tuck((fall - 0.043 - 0.012 * si) / 0.024)
    fold += 0.0023 * np.cos(62.0 * y + 4.41 * si + 3.16 * co)
    gather = tension * ramp(0.36, 0.848, abs(si)) * (fold - 0.0041 * bias)
    x += (gather + 0.007 * ease) * co
    z += (gather + 0.013 * ease) * si
    # Give a little at the collar while the rest of the front panel,
    # including the laced and hemmed edges, stays with the breastbone.
    lift = 0.476 * ease
    y += 0.0081 * ease
    ao = np.clip(1.0 - 0.139 * ease + 6.11 * gather, 0.697, 1.0)
    mesh = rings(panel, ao)
    chest = ramp(a.rib[1] - 0.116, a.rib[1] + 0.093, y)
    belt = ramp(0.848, 1.055, y)
    weights = np.zeros((*x.shape, COUNT), np.float32)
    weights[:, :, PELVIS] = 1.0 - belt
    weights[:, :, SPINE] = belt * (1.0 - chest)
    weights[:, :, CHEST] = belt * chest * (1.0 - lift)
    weights[:, :, COLLAR] = belt * chest * lift * (si > 0.0)
    weights[:, :, COLLAR + OTHER] = belt * chest * lift * (si < 0.0)
    actor.sew(mesh, cloth, weights.reshape(-1, COUNT))
