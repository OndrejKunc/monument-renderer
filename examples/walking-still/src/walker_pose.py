"""Walking Still • a single contact-constrained performance across the twenty-four sets.

Contact and arm swing use distance. Reaches and breath are timed in seconds.
The landing and departure halves of each plantar roll pivot on different joints.
Matrices map vertices from a common bind space directly into the shot.
"""

from functools import lru_cache
from math import cos, sin, sqrt, pi

import numpy as np

from monument.space import I, T, X, Y, Z, smooth
from walker_stride import gait
import coda
from walker_reach import canopy
from walker_form import (
    Form,
    PELVIS,
    SPINE,
    CHEST,
    NECK,
    HEAD,
    THIGH,
    SHIN,
    FOOT,
    TOE,
    COLLAR,
    ARM,
    FOREARM,
    PALM,
    FIRST,
    SECOND,
    THUMB,
    OTHER,
    COUNT,
    along,
    vec,
    side,
    normalized,
    FINGERTIPS,
    OPPOSITION,
)


def xyz(m, p):
    return m[:3, :3] @ p + m[:3, 3]


def place(at, target, rotation, scale=1):
    m = I.copy()
    m[:3, :3] = rotation[:3, :3] * scale
    m[:3, 3] = target - m[:3, :3] @ at
    return m


def rx(a):
    s, c = sin(a), cos(a)
    return vec([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    s, c = sin(a), cos(a)
    return vec([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    s, c = sin(a), cos(a)
    return vec([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def mix(a, b, u):
    return a + (b - a) * u


def window(t, a, b, c, d):
    return smooth(a, b, t) * (1 - smooth(c, d, t))


def curve(t, nodes):
    """Cubic Hermite interpolation with position and slope keys."""
    for (a, x, dx), (b, y, dy) in zip(nodes, nodes[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            return (
                x + (y - x) * u * u * (3 - 2 * u) + (b - a) * u * (1 - u) * ((1 - u) * dx - u * dy)
            )
    return nodes[-1][1]


def linked(base, bend, end, a, c, b, lateral, scale):
    """Orient the two bind segments about the same measured knee or elbow."""

    def axis(p, q, j, k):
        basis = along(q - p, (0, 0, 1))
        frame = along(k - j, lateral)
        frame[:, 1] = (k - j) / (scale * np.linalg.norm(q - p))
        return place(p, j, frame @ basis.T, scale)

    return axis(base, bend, a, c), axis(bend, end, c, b)


def limb(base, bend, end, a, b, pole, lateral, scale):
    """Two-link IK only for reaching, rising and the last recovery step."""
    u, v = bend - base, end - bend
    len1, len2 = np.linalg.norm(u) * scale, np.linalg.norm(v) * scale
    d = max(0.001, float(np.linalg.norm(b - a)))
    w = (b - a) / d
    lead = d - 0.0048 * np.logaddexp(0.0, (d - len1 - len2 + 0.0013) / 0.0048)
    advance = (lead * lead + len1 * len1 - len2 * len2) / (0.000001 + 2 * lead)
    flex = sqrt(max(1.0e-6, len1 * len1 - advance * advance))
    tangent = normalized(pole - w * (w @ pole))
    c = a + w * (advance * d / lead) + tangent * flex
    return linked(base, bend, end, a, c, b, lateral, scale)


def landing(a, sample, k, shift, t, brace, rest, phase):
    """Two transitions out of the measured gait, kneel and settle."""
    sc = a.scale
    h = a.ankle[1] * sc
    x, y, z = sample[8:11]
    ankle, toe, spl = sample[11:14]
    if brace > 0.0:
        # The entering traveller puts one complete sole and the ball of the
        # trailing foot down. Each hand leaves the sand before the hip rises.
        tuck = 0.0 if k > 0 else -0.693
        lead = np.linalg.norm((a.toe - a.ankle) * [1, 0, 1]) * sc
        held = 0.092 * (1.0 - smooth(212.39, 212.78 if k > 0 else 212.92, t))
        # A leading foot is planted in sand, then the back one swings
        # through. Use the same world anchor as the fitted stance. Mixing
        # local foot positions alone makes the crouching actor skate.
        hold = 1.0 - smooth(213.46 if k < 0 else 213.72, 214.49 if k < 0 else 214.11, t)
        landing_x = 0.336 if k > 0 else -0.306
        x = mix(x, landing_x - 0.68 * (phase - 400.0), hold) + 0.125 * brace
        y = mix(y, h * cos(tuck) - lead * sin(tuck) + held, hold)
        z = mix(z, 0.061 if k > 0 else 0.129, hold)
        ankle = mix(ankle, tuck, hold)
        toe = mix(toe, -0.045 if k < 0 else 0.0, hold)
        spl = mix(spl, 0.068, hold)
    # Shorten the last leading step *during the swing*. Leaving the
    # heel at its steady-stride distance as the pelvis stops would ask
    # both long bones to telescope before the pair turn into the light.
    trailing = (k > 0) != a.woman
    offset = coda.pickup(t, a.woman)
    advancing = max(0.0, phase - offset - (408.08 if a.woman else 407.08))
    if not trailing and t > 218.4:
        x -= (0.18 if a.woman else 0.157) * smooth(218.4, 219.011, t) - 0.68 * offset
    if rest > 0.0:
        if trailing:
            fixed = smooth(0.0, 0.812, rest)
            x = mix(x, -0.139 - 0.68 * advancing, fixed)
            y = mix(y, h, rest) + 0.049 * sin(pi * rest) ** 2
            z = mix(z, 0.096 if not a.woman else 0.081, fixed)
            spl = mix(spl, 0.139, rest)
        else:
            if offset > 0.0:
                # Lock the lateral pressure point through the phase change.
                parked = gait(408.08 if a.woman else 407.08, a.woman)
                z = mix(z, parked[0 if a.woman else 1][10], rest)
            pitch = ankle * (1.0 - rest)
            x += 0.056 * (cos(pitch) - cos(ankle)) + h * (sin(ankle) - sin(pitch))
            y = h * cos(pitch) + 0.056 * sin(pitch)
        ankle *= 1.0 - rest
        toe *= 1.0 - rest
    if a.woman and k > 0:
        # A three-point landing. Put the planted foot outside the palm.
        # Close back to the walking line only while the whole foot is up.
        z += 0.133 * (1.0 - smooth(214.68, 215.076, t))
    anchor = shift + vec([x, y, z * k])
    rotation = ry(-spl * k) @ rz(ankle) @ ry(a.foot_angle * k)
    m = place(side(a.ankle, k), anchor, rotation, sc)
    at = side(a.toe, k)
    tip = place(at, xyz(m, at), ry(-spl * k) @ rz(toe) @ ry(a.foot_angle * k), sc)
    return anchor, m, tip


def phone_touch(phase):
    """Metacarpal and distal angles measured on the curved phone bezel.

    Traverse the rounded edge in two parts. The thumb pad lifts first, then
    descends at the wave on the screen. The arch keeps its heel clear of glass.
    """
    base = vec([0.06676, -0.05041, 0.20570, 0.25842, 0.03205, 0.04036])
    lifted = vec([0.11892, -0.32266, 0.17913, 0.15288, 0.06830, 0.14453])
    pressed = vec([0.42184, -0.71428, -0.33556, -0.76122, -0.01352, 0.42938])
    arch = vec([-0.0332, -0.0449, -0.0788, -0.0247, 0.0224, 0.0928])
    q = base + (lifted - base) * min(1.0, 3.0 * phase)
    q += (pressed - lifted) * max(0.0, (phase - 0.24) / 0.76) + sin(pi * phase) * arch
    return q


class Performance:
    """One shutter instant. Common sockets double as camera tracking marks."""

    def __init__(self, t, step, woman=False, shell=False, echo=False):
        a = self.form = Form(woman)
        b = self.bones = np.repeat(I[None], COUNT, axis=0)
        sc = a.scale
        s = step
        shift = vec([0, 0, 0])
        shutdown = smooth(158.74, 160.41, t) if shell else 0.0
        if shell:
            # Complete a transfer of weight before the shell stops. Easing
            # in distance leaves the planted heel fixed on the world clock.
            over = step - 296.083
            half = 0.284
            freeze = max(0.0, over) if abs(over) >= half else (over + half) ** 2 / (4.0 * half)
            shift[0] = -0.68 * freeze
            s -= freeze
            # The last measured stride runs at 1.882 steps per second.
            # Lock the idle channels with it, leaving only the nod.
            t = 157.42978043 if over >= half else t - freeze / 1.882
        if woman:
            self.rise = rise = smooth(212.81, 215.95, t)
            lurch = window(t, 215.29, 215.93, 216.27, 217.2)
            # On the shore she closes exactly one extra 68 cm step.
            # Advance the gait by that same distance to plant the stance
            # foot on the moving sand. The shadow has its own earlier gait.
            gain = 0.49 * smooth(215.0, 220.85, t) if echo else coda.distance(t)
            if echo:
                s += (
                    0.39 * smooth(214.0, 217.0, t)
                    - 0.53 * smooth(217.0, 220.6, t)
                    + 0.14 * smooth(221.35, 222.08, t)
                )
            else:
                s += gain / 0.68
            shift = vec(
                [-0.62 + gain, 0, -0.692 - 0.089 * smooth(214.66, 215.94, t) - 0.046 * lurch]
            )
            self.fall = curve(
                max(212.06, t),
                (
                    (212.06, 0.394, -0.084),
                    (212.21, 0.324, -0.86),
                    (212.459, 0.056, -1.114),
                    (212.55, 0.0, 0.0),
                ),
            )
            shift[1] += self.fall
        else:
            rise = 1.0
            lurch = 0.0
        # Lift the figure from a forward lean into a broad-chested stride.
        # The weight stays on the legs right from the opening splash.
        watch = window(t, 11.595, 13.065, 14.55, 16.18)
        climb = 1.0 - smooth(21.37, 26.06, t)
        pick = window(t, 29.03, 29.94, 30.23, 31.43)
        # Keep the original measured walk through the lightning strike.
        departure = coda.release(t, woman)
        stand = smooth(217.97, 219.88, t) * (1.0 - departure)
        stroll = (1 - stand) * (0.082 + 0.918 * rise)
        shade = max(
            watch,
            window(t, 130.3, 132.16, 133.81, 135.37),
            window(t, 168.25, 169.91, 172.83, 174.43),
        )
        if woman:
            shade = max(shade, window(t, 218.781, 220.223, 221.588, 222.941))
        else:
            shade = max(shade, window(t, 217.543, 218.974, 220.565, 221.933))
        self.shade = shade
        self.phone_up = phone = window(t, 89.79, 92.63, 101.69, 104.66)
        # The fire becomes a spear while the shaft is still in the hand.
        # Keep the arm engaged through the exchange instead of briefly
        # dropping into the empty-handed gait and catching it a second time.
        take = window(t, 29.11, 29.98, 43.04, 43.18)
        torch = window(t, 30.03, 31.83, 37.68, 41.37)
        staff = window(t, 41.44, 43.04, 59.86, 60.89)
        chisel = window(t, 73.27, 74.25, 77.61, 78.62)
        squall = window(t, 79.677, 80.987, 81.064, 82.436)
        admiration = window(t, 74.49, 75.61, 76.4, 77.59)
        reach = window(t, 206.39, 207.14, 207.47, 208.43)
        rail = window(t, 120.23, 121.47, 122.46, 123.67)
        self.clock, self.rail, self.palms = t, rail, {}
        turn = window(t, 210.28, 211.45, 216.69, 218.42) + window(
            t, 220.615, 221.887, 222.041, 223.13
        )
        if woman:
            turn = -window(t, 216.88, 217.888, 218.637, 219.702)
        lookback = window(t, 157.68, 159.11, 161.98, 163.77) if not shell else 0
        first = 1 - rise
        # The wet path threads under a low rock lip. Unfold through the
        # knees and only then the rib cage. The heels keep the sampled
        # gait in world space so the wake and mechanical echo still fit.
        low = (0.186 + 0.814 * smooth(0.87, 2.38, t)) * (1.0 - smooth(2.42, 4.52, t))
        bow = (0.24 + 0.76 * smooth(0.59, 2.15, t)) * (1.0 - smooth(2.71, 4.82, t))
        bend = max(pick * 0.49, first, 0.73 * low)
        offset = coda.pickup(t, woman)
        s += offset
        theta = pi * s
        wave = cos(theta - 0.24)
        samples = gait(s, woman)
        q = samples[0]
        contact = max(
            1.0 - smooth(37.31, 38.18, t),
            window(t, 51.2, 51.85, 64.4, 64.95),
            window(t, 68.58, 68.99, 73.6, 74.11),
            smooth(194.55, 197.29, t),
        )
        # Shoe thickness belongs to the whole frame of reference. Changing
        # ankle height alone would overextend the knee on the last push.
        shift[1] -= 0.0015 + 0.0052 * contact
        shift[0] -= 0.125 * first
        pelvis = shift + mix(vec([0.0, 0.929 * sc / 1.068, 0.0]), q[:3], stroll)
        # Keep the trailing kneecap above the sand. Fold at the pelvis
        # and ribs to reach the ground instead of lowering the skeleton.
        sink = 0.424 * first + 0.056 * stand * window(t, 218.71, 219.69, 219.81, 220.68) * woman
        if t > 218.39:
            sink += (0.021 if woman else 0.008) * smooth(218.39, 219.69, t) * (1.0 - departure)
        pelvis += vec([0.017 * pick, -0.105 * pick - sink - 0.031 * lurch, 0.04 * pick])
        pelvis += vec([-0.044 * low, -0.129 * low, 0.0])
        roll = q[4] * stroll
        pelvis_turn = q[3] * stroll + 0.084 * turn * stand - 0.117 * lookback
        b[PELVIS] = place(
            a.hip * [1, 1, 0],
            pelvis,
            ry(pelvis_turn) @ rx(roll) @ rz(-(0.49 + 0.24 * first) * bend - 0.018),
            sc,
        )

        for sample, (k, j) in zip(samples, [(1, 0), (-1, OTHER)]):
            rest = smooth(219.36, 219.97, t) if (k > 0) != woman else smooth(219.29, 219.71, t)
            advance = s - offset - (408.08 if woman else 407.08)
            if (k > 0) != woman:
                rest *= 1.0 - smooth(0.014, 0.444, advance)
            else:
                rest *= 1.0 - smooth(0.001, 0.173, advance)
            at, foot, toe = landing(a, sample, k, shift, t, first, rest, s)
            hip, knee, ankle = (side(pt, k) for pt in (a.hip, a.knee, a.ankle))
            up = xyz(b[PELVIS], hip)
            axis = vec([-0.081 * k, 0.0, 1.0])
            measured = shift + side(sample[5:8], k)
            correction = max(bend, lurch, stand, rest, lookback)
            if correction > 0:
                pole = vec([1.0, -0.12, k * 0.13 + 0.672 * first * (k > 0)])
                # Preserve the measured plane of flexion on the way into a
                # performed action. The correction fades to zero C1 at exit.
                span = normalized(at - up)
                trial = measured - up
                guide = normalized(trial - span * (span @ trial))
                guide = mix(guide, pole, smooth(0.0, 0.094, correction))
                m, _ = limb(hip, knee, ankle, up, at, guide, axis, sc)
                measured = mix(measured, xyz(m, knee), smooth(0.0, 0.076, correction))
            b[THIGH + j], b[SHIN + j] = linked(hip, knee, ankle, up, measured, at, axis, sc)
            b[FOOT + j], b[TOE + j] = foot, toe

        poise = (1.0 - climb) * (1.0 - max(phone * 0.44, pick, first))
        breath = 0.48 + 0.38 * sin(1.715 * t - 0.746) + 0.14 * sin(2.84 * t + 0.063)
        breath = mix(breath, 1.0, window(t, 136.57, 139.76, 140.22, 142.67))
        breath = mix(breath, 0.09, window(t, 141.12, 142.8, 143.76, 145.21))
        expansion = breath * poise
        chest_bend = (
            -0.088
            + 0.112 * poise
            + 0.024 * expansion
            - 0.018 * sin(2 * theta + 0.1) * stroll
            - 0.012 * sin(t * 2.7)
        )
        chest_bend -= 0.106 * climb + 0.871 * pick + 1.938 * first + 0.166 * phone
        chest_bend += 0.055 * shade - 0.566 * bow
        twist = (
            1.11 * q[14] * stroll + 0.354 * turn - 0.94 * lookback - 0.235 * pick + 0.208 * first
        )
        lean = 0.91 * q[15] * stroll + 0.138 * lurch + 0.018 * sin(2.03 * t)
        spine = ry(0.22 * pelvis_turn + 0.52 * twist) @ rx(lean * 0.53) @ rz(0.73 * chest_bend)
        chest = ry(twist) @ rx(lean) @ rz(chest_bend)
        b[SPINE] = place(a.waist, xyz(b[PELVIS], a.waist), spine, sc)
        sternum = chest @ vec([0.0061, 0.0093, 0.0]) * expansion
        b[CHEST] = place(a.rib, xyz(b[SPINE], a.rib) + sternum, chest, sc)

        # The gaze leads the arm, shoulders lag, the eyes stay comparatively
        # level. Counter rotation through the neck takes out the walking roll.
        yaw = -0.055 + 0.042 * sin(1.417 * t) + 0.019 * sin(2.118 * t) + 0.026 * sin(theta - 0.38)
        address = window(t, 99.21, 100.68, 102.91, 104.64)
        yaw -= 0.336 * phone + 0.278 * torch + 0.214 * pick
        yaw += (0.291 - 0.297 * smooth(100.86, 102.186, t)) * address
        yaw += 0.39 * admiration - 0.258 * squall - 0.133 * watch
        yaw += 1.043 * turn - 2.283 * lookback + 0.39 * rail
        pitch = (
            -0.062
            + 0.108 * poise
            + 0.095 * shade
            + 0.017 * expansion
            - 0.069 * climb
            - 0.63 * pick
            - 0.411 * phone
        )
        pitch += 0.026 * sin(t * 1.58) + 0.017 * sin(2 * theta - 0.66) * stroll
        pitch += (
            0.295 * admiration
            + 0.179 * squall
            + (0.573 - 0.214 * smooth(101.39, 104.07, t)) * address
        )
        pitch += 0.092 * torch + 0.157 * window(t, 41.97, 44.82, 46.21, 48.15)
        pitch += 0.162 * window(t, 130.09, 132.59, 141.59, 145.0)
        pitch -= 0.42 * window(t, 152.63, 154.39, 156.24, 157.62)
        pitch -= 0.31 * window(t, 210.61, 211.65, 214.82, 216.13) * (not woman)
        if not woman:
            # Keep looking back until she has found his eyes. The pitch
            # straightens before the yaw as she reaches her full height.
            notice = window(t, 211.88, 212.61, 213.81, 215.18)
            pitch -= 0.37 * notice + 0.161 * window(t, 215.14, 216.14, 216.69, 217.91)
            yaw += 0.396 * window(t, 211.88, 212.61, 216.58, 217.81)
            yaw += 0.359 * window(t, 214.16, 215.17, 216.52, 217.58)
        elif t > 213.0:
            found = window(t, 214.46, 215.86, 216.94, 218.2)
            waiting = window(t, 217.76, 218.418, 218.522, 219.163)
            yaw -= 0.633 * found + 0.203 * waiting
            pitch += 0.091 * found + 0.048 * waiting
        pitch -= 0.4 * first - 0.04 * stand
        pitch -= 0.335 * (1.0 - smooth(2.33, 3.98, t)) - 0.129 * window(t, 3.36, 4.6, 4.82, 6.51)
        pitch -= 0.313 * shutdown
        if not woman and t > 220.79:
            pitch -= 0.116 * window(t, 220.79, 221.887, 222.041, 223.13)
            yaw += 0.226 * window(t, 220.977, 221.887, 222.041, 222.88)
        pitch += 0.091 * smooth(222.07, 224.43, t)
        neck = ry(0.4 * twist + 0.6 * yaw) @ rx(lean * 0.46) @ rz(0.42 * chest_bend + 0.58 * pitch)
        head = ry(yaw) @ rx(0.014 * sin(1.67 * t) + 0.11 * lurch + 0.015 * turn) @ rz(pitch)
        b[NECK] = place(a.throat, xyz(b[CHEST], a.throat), neck, sc)
        b[HEAD] = place(a.atlas, xyz(b[NECK], a.atlas), head, sc)
        self.head = xyz(b[HEAD], a.eye * [1, 1, 0])
        self.look = head[:, 0]
        self.hip = pelvis
        self.foot = xyz(b[FOOT], a.toe)
        self.left_foot = xyz(b[FOOT + OTHER], side(a.toe, -1))
        heel = a.ankle - vec([0.03, a.ankle[1] - 0.001, 0.007])
        self.heel = xyz(b[FOOT], heel)
        self.left_heel = xyz(b[FOOT + OTHER], side(heel, -1))

        screen = ry(-0.266) @ rz(-0.115) @ along([0.47, 0.842, -0.22], [-0.745, 0.553, 0.379])
        cradle = vec([[0.815, 0.58, 0], [0.58, -0.815, 0], [0.0, 0.0, -1.0]])
        cradle = rx(-0.0523) @ ry(-0.0098) @ rz(-0.003) @ cradle
        grasp = screen @ cradle
        phone_wrist = vec([0.06087, -0.10579, -0.04338])
        for k, j in [(1, 0), (-1, OTHER)]:
            right = k > 0
            show = shade if right != woman else 0.0
            sh = side(a.shoulder, k)
            handwork = (
                max(show, phone, take, staff, reach, chisel, squall) if right else max(rail, show)
            )
            collar = chest @ ry(k * (0.154 * handwork + 0.123 * first - 0.073 * poise))
            collar = collar @ rx(-k * (0.197 * show + 0.054 * handwork))
            root = a.rib + vec([0, 0.146, 0.039 * k])
            b[COLLAR + j] = place(root, xyz(b[CHEST], root), collar, sc)
            b[COLLAR + j, :3, 3] += collar @ vec([-0.009, 0.003, 0.005 * k]) * expansion
            if show or (right and squall):
                b[COLLAR + j, :3, 3] += (
                    chest @ vec([0.023, 0.024, 0.021 * k]) * (show + 0.61 * squall * right)
                )
            if right:
                b[COLLAR + j, :3, 3] += chest @ vec([0.024, -0.008, 0.014]) * phone
            if not right:
                b[COLLAR + j, :3, 3] += vec([0.0, -0.013, -0.012]) * rail
            joint = xyz(b[COLLAR + j], sh)

            sample = samples[0 if right else 1]
            angle = mix(-0.067, sample[16], stroll)
            angle2 = mix(0.136, sample[17], stroll)
            drape = max(window(t, 51.42, 52.06, 78.03, 78.68), smooth(196.3, 201.8, t))
            # Clear the hide as the wrist passes the pelvis, then let the
            # hand come inward again ahead of the stride. Redirect the two
            # segments without lengthening either. During the stoop the
            # free arm has to arc farther out over the longer hem.
            flare = 0.0
            if t < 38.69 and not woman:
                free_arm = 1.0 - (smooth(29.24, 29.52, t) if right else smooth(37.96, 38.69, t))
                hide = free_arm * (1.0 - smooth(0.0, 0.343, show))
                flare = hide * (1.0 - 0.49 * smooth(0.278, 0.718, angle2))
                flare = float(
                    flare
                    * (
                        1.074
                        + 0.157 * bow
                        + 0.089 * smooth(27.0, 27.87, t)
                        + 0.261 * pick * (not right)
                    )
                )

            def facing(alpha, z):
                q = sqrt(1.0 - z * z)
                return vec([q * sin(alpha), -q * cos(alpha), k * z])

            upper = facing(angle, mix(0.156, sample[18], stroll) + 0.104 * drape + 0.139 * flare)
            lower = facing(angle2, mix(-0.087, sample[19], stroll) + 0.123 * drape + 0.171 * flare)
            elbow = joint + sc * upper * np.linalg.norm(a.shoulder - a.elbow)
            goal = elbow + sc * lower * np.linalg.norm(a.wrist - a.elbow)
            distal = normalized(lower + vec([0.013, -0.092, 0.035 * k * flare]))
            dorsal = vec([-0.17, 0.04, float(k)])
            pole = normalized(upper - lower)
            free = goal
            performing = 0.0
            curl = 0.318 + 0.059 * sin(theta * k - 0.5) - 0.082 * flare
            opposition = 0.2

            def action(amount, target, direction, normal, flex, grasp=0.05, thumb=0.03, lift=False):
                nonlocal goal, distal, dorsal, pole, curl, opposition, performing
                if amount <= 0:
                    return
                performing = max(performing, amount)
                goal = mix(goal, vec(target), amount)
                distal = mix(distal, vec(direction), amount)
                dorsal = mix(dorsal, vec(normal), amount)
                if lift:
                    # Turn the palm through a forward-facing intermediate. A
                    # straight blend of the raised and lowered tangents can
                    # go through zero, snapping the wrist halfway to the brow.
                    arc = 4.0 * amount * (1.0 - amount)
                    distal += vec([0.75, -0.056, -0.12 * k]) * arc
                    dorsal += vec([0.0, 0.172, 0.31 * k]) * arc
                pole = mix(pole, vec(flex), amount)
                curl = mix(curl, grasp, amount)
                opposition = mix(opposition, thumb, amount)

            if woman:
                settle = 0.043 * (1.0 - smooth(212.43, 212.73, t)) * (not right)
                palm = shift + vec(
                    [0.418 if right else 0.288, 0.0287 + settle, 0.051 if right else -0.292]
                )
                palm[0] -= (0.125 * rise + 0.68 * (step - 400.106)) * window(
                    t, 212.24, 212.54, 213.16, 213.66
                )
                action(
                    1 - smooth(212.957, 214.32, t),
                    palm,
                    (1.0, -0.081, 0.1 * k),
                    (0.0, 1, 0.183 * k),
                    (-0.68, 0.17, k * (-0.52 if right else 0.69)),
                    0.043,
                    -0.13,
                )
                # She balances in two beats. The outside hand floats out
                # first. Keep the arm beside him closer to her own body.
                balance = (
                    window(t, 215.343, 216.114, 216.18, 217.19)
                    if right
                    else window(t, 215.182, 215.897, 216.054, 217.282)
                )
                if balance:
                    away = vec([-0.187, -0.718, 0.671] if right else [-0.217, -0.514, -0.823])
                    palm_out = vec([0.449, -0.557, 0.691] if right else [0.226, -0.205, -0.952])
                    humerus = normalized(mix(upper, away, balance))
                    forearm = normalized(mix(lower, palm_out, balance))
                    elbow = joint + sc * np.linalg.norm(sh - side(a.elbow, k)) * humerus
                    goal = elbow + sc * np.linalg.norm(a.wrist - a.elbow) * forearm
                    distal = normalized(forearm + vec([0.013, -0.092, 0]))
                    dorsal = mix(dorsal, vec([-0.121, 0.939, 0.067 * k]), balance)
                    curl = mix(curl, 0.112, balance)
                    opposition = mix(opposition, 0.036, balance)
            if right:
                action(
                    reach,
                    self.head + vec([0.314, -0.178, 0.099]) + (1 - reach) * vec([0.45, 0.0, 0.13]),
                    (0.144, 0.969, -0.13),
                    (-0.94, 0.165, 0.31),
                    (0.039, -1.0, 0.32),
                    lift=True,
                )
                grip = joint + vec([0.294 + 0.077 * torch, -0.331 + 0.194 * torch, 0.098])
                grip += vec([0.009 * sin(theta), 0.01 * sin(theta * 2), 0])
                action(
                    take,
                    grip,
                    (1.0, -0.16, 0.0),
                    (0.043, 0.027, 1.0),
                    (-0.4, -1.0, 0.286),
                    1.005,
                    0.727,
                )
                action(
                    staff,
                    joint + vec([0.341, -0.223 + 0.021 * wave, 0.075]),
                    (1.0, -0.17, 0),
                    (0.0, 0.11, 1.0),
                    (-0.45, -1.0, 0.32),
                    0.969,
                    0.73,
                )
                # The tool is carried edge out. Raise the eyes to the
                # sculpture without lifting the edge towards the throat.
                action(
                    chisel,
                    joint + vec([0.269 + 0.016 * wave, -0.37 + 0.027 * admiration, 0.089]),
                    (0.64, -0.763, 0.097),
                    (-0.082, -0.113, 1.0),
                    (-0.53, -1.0, 0.226),
                    0.939,
                    0.747,
                )
                thumb = window(t, 89.05, 90.68, 105.97, 107.06)
                reading = (
                    self.head
                    + vec([0.151, -0.196 + 0.013 * sin(t * 2.5), 0.103])
                    + screen @ phone_wrist
                )
                action(
                    thumb,
                    mix(goal, reading, phone),
                    mix(vec([0.134, -0.98, 0]), -grasp[:, 1], phone),
                    mix(vec([0.0, 0.0, 1.0]), grasp[:, 2], phone),
                    (-0.212, -0.885, 1.11),
                    0.2522,
                    0.036,
                )
            else:
                palm_over = window(t, 120.21, 121.06, 122.91, 123.71)
                if palm_over:
                    reach_rail = window(t, 120.928, 121.357, 122.767, 123.031)
                    hover = 0.144 * (1.0 - window(t, 121.113, 121.383, 122.556, 122.833))
                    # Let the elbow fall under the shoulder during the reach.
                    # Draw it back before the wrist clears the rail.
                    down = window(t, 120.66, 121.11, 122.03, 122.75)
                    flex = mix(vec([-1.0, -0.31, -0.27]), vec([-0.131, -0.91, 0.102]), down)
                    slide_x = 0.107 - 0.267 * (t - 121.46)
                    slide_x -= 0.015 * np.logaddexp(0.0, (slide_x - 0.128) / 0.015)
                    slide_x += 0.015 * np.logaddexp(0.0, (-slide_x - 0.167) / 0.015)
                    action(
                        palm_over,
                        vec(
                            [slide_x, 0.981 + hover, -0.407 + (0.407 - 0.292) * (1.0 - reach_rail)]
                        ),
                        (0.0, -0.309, -0.951),
                        (0.0, 0.951, -0.309),
                        flex,
                        0.761,
                        0.67,
                    )
            # Free arms use the two measured rotations directly. Only the
            # hand in contact with a prop needs an inverse solve.
            target = side(a.wrist, k)
            elbow_bind = side(a.elbow, k)
            if performing:
                direction = goal - joint
                maximum = sc * (
                    np.linalg.norm(a.shoulder - a.elbow) + np.linalg.norm(a.elbow - a.wrist)
                )
                maximum *= 1.0 + 0.054 * rail * (not right)
                length = np.linalg.norm(direction)
                limit = length - 0.004 * np.logaddexp(0.0, (length - maximum) / 0.004)
                engage = smooth(0.0, 0.183 if woman else 0.113, performing)
                goal = mix(free, joint + direction * (limit / max(length, 1.0e-6)), engage)
                _, towards = limb(sh, elbow_bind, target, joint, goal, pole, vec([0, 0, 1]), sc)
                elbow = mix(elbow, xyz(towards, elbow_bind), engage)
                if right and reach:
                    # The free hand has no target contact. Interpolate the
                    # two directions and restore segment lengths, so a
                    # lifted forearm never contracts through the blend.
                    upper_link = normalized(elbow - joint) * (sc * np.linalg.norm(sh - elbow_bind))
                    lower_link = normalized(goal - elbow) * (
                        sc * np.linalg.norm(target - elbow_bind)
                    )
                    elbow = joint + upper_link
                    goal = elbow + lower_link
                # The wrist takes most of its tangent from the forearm.
                # Clenched fingers wrap the prop without a broken wrist.
                if right:
                    blend = max(
                        0.89 * take * (1.0 - staff),
                        0.81 * staff,
                        0.512 * chisel,
                        0.392 * reach,
                        thumb * (0.92 - 0.301 * phone),
                    )
                    distal = mix(distal, normalized(goal - elbow), blend)
                elif palm_over:
                    # Follow the forearm while reaching. Turn the palm
                    # toward the cylinder before the first finger closes.
                    loaded = window(t, 120.90, 121.352, 122.64, 123.13)
                    distal = mix(
                        distal, normalized(goal - elbow), 0.86 * palm_over * (1.0 - loaded)
                    )
            hinge = vec([0, 0, 1])
            lift = show + squall * right
            if lift:
                elbow, goal, distal, dorsal, hinge = canopy(
                    t,
                    lift,
                    k,
                    self.head,
                    head,
                    joint,
                    upper,
                    lower,
                    sc * np.linalg.norm(sh - elbow_bind),
                    sc * np.linalg.norm(target - elbow_bind),
                    gust=squall > 0.0,
                )
                curl = mix(curl, 0.083 + 0.077 * squall, smooth(0.0, 0.663, lift))
                opposition = mix(opposition, 0.158 - 0.044 * squall, lift)
            b[ARM + j], b[FOREARM + j] = linked(
                sh, elbow_bind, target, joint, elbow, goal, hinge, sc
            )
            hand = along(-distal, dorsal * k)
            self.palms[k] = (goal, hand, curl, opposition)
            bind = a.hand if right else np.diag([1, 1, -1]) @ a.hand @ np.diag([1, 1, -1])
            b[PALM + j] = place(side(a.wrist, k), goal, hand @ bind.T, sc)
            curl1 = hand @ rx(curl * k)
            if right and thumb:
                # The four proximal segments fan along the back of the
                # handset. Each distal segment then catches its own edge.
                cradle_turn = hand @ rz(-0.079541) @ rx(0.096) @ ry(-0.120366)
                curl1 = mix(curl1, cradle_turn, thumb)
            curl2 = curl1 @ rx(curl * k * 1.13)
            for i, base, parent, R in [
                (FIRST, a.knuckle, PALM, curl1),
                (SECOND, a.fingers, FIRST, curl2),
                (THUMB, a.thumb, PALM, hand @ rz(-opposition * 0.6) @ ry(opposition * k)),
            ]:
                loc = side(base, k)
                b[i + j] = place(loc, xyz(b[parent + j], loc), R @ bind.T, sc)
            if right:
                # The leading fingers touch first. The ring and little finger
                # close later, then release in reverse. Each glass contact
                # is specified in the device frame so it survives arm swing.
                hold = window(t, 89.75, 90.68, 105.97, 107.06)
                for digit, at in enumerate(a.pip):
                    loose = (0.879 + 0.138 * digit) * curl + 0.043 * sin(3.393 * t - 0.52 * digit)
                    yaw0 = (0.012, 0.001, -0.012, -0.037)[digit]
                    angle0 = mix(loose, (-0.041, -0.028, 0.002, 0.088)[digit], show)
                    angle0 = mix(angle0, (-0.016, 0.134, 0.286, 0.32)[digit], reach)
                    angle0 = mix(angle0, curl * 1.07, max(first, take, chisel, staff))
                    angle0 = mix(angle0, (0.517917, 0.435524, 0.671284, 1.183062)[digit], hold)
                    yaw0 = mix(yaw0, (0.130904, -0.229834, -0.094466, 0.16591)[digit], hold)
                    rot = curl1 @ rz(yaw0) @ rx(angle0)
                    b[FINGERTIPS + digit] = place(at, xyz(b[FIRST], at), rot @ bind.T, sc)
                tap = window(t, 97.21, 97.858, 98.055, 98.79)
                yaw, turn0, bend0, roll0, tilt, flex = phone_touch(tap)
                rot = hand @ rz(mix(-0.6 * opposition, tilt, hold))
                rot = rot @ ry(mix(opposition, yaw, hold)) @ rx(hold * flex)
                b[THUMB] = place(a.thumb, xyz(b[PALM], a.thumb), rot @ bind.T, sc)
                rot = rot @ rz(hold * turn0) @ rx(hold * bend0) @ ry(hold * roll0)
                b[OPPOSITION] = place(a.fold, xyz(b[THUMB], a.fold), rot @ bind.T, sc)
            palm = goal + hand @ vec([0, -0.066, -0.017 * k])
            if right:
                self.palm = hand
                self.wrist = goal
                self.hand = palm
                close = max(
                    window(t, 29.54, 29.97, 60.09, 60.68), window(t, 73.55, 74.18, 77.79, 78.4)
                )
                if close:
                    # Loaded cylinder grip fitted to the measured male hand.
                    # The crease at the base of the four fingers is oblique.
                    # A separate curl at each PIP takes up the difference in
                    # reach. The thumb pad locks over index and middle fingers.
                    roll = -0.2539
                    # The relaxed fan narrows as the knuckles draw together.
                    proximal = hand @ rz(roll) @ rx(1.25023) @ rz(-roll)
                    proximal[:, 0] *= 0.917

                    def engage_grip(index, base, position, rotation):
                        target = place(base, position, rotation @ bind.T, sc)
                        b[index] = mix(b[index], target, close)
                        return target

                    knuckle = engage_grip(FIRST, a.knuckle, xyz(b[PALM], a.knuckle), proximal)
                    for d, hinge in enumerate(a.pip):
                        spread = (-0.01457, -0.00725, 0.00659, 0.14847)[d]
                        bend = (1.84808, 2.44527, 2.51999, 2.34161)[d]
                        folded = proximal @ rz(spread) @ rx(bend - 1.25023)
                        engage_grip(FINGERTIPS + d, hinge, xyz(knuckle, hinge), folded)
                    across = hand @ rz(-0.15961) @ ry(0.54478) @ rx(0.44836)
                    thumb_base = engage_grip(THUMB, a.thumb, xyz(b[PALM], a.thumb), across)
                    lock = across @ rz(0.00761) @ rx(-0.16027) @ ry(-0.02764)
                    engage_grip(OPPOSITION, a.fold, xyz(thumb_base, a.fold), lock)
            else:
                self.other_hand = palm

        if woman or shade:
            from walker_digit import shade_fingers

            shade_fingers(b, a, shade, t)

        self.grip = self.wrist + self.palm @ vec([0.0, -0.083, -0.029])
        self.torch_matrix = T(self.grip) @ X(-0.071) @ Z(-0.224 + 0.034 * sin(t * 2.1))
        self.shaft = self.torch_matrix
        if close:
            self.grip = mix(
                self.grip, self.wrist + self.palm @ vec([0.0, -0.0898, -0.03447]), close
            )
            # Local Y follows the line between the two openings of the
            # clenched fist. The branch bends just beyond the thumb.
            shaft = T(self.grip)
            shaft[:3, :3] = self.palm @ rz(-pi / 2 - 0.09032) @ rx(-0.03791)
            self.shaft = shaft
            self.torch_matrix = shaft @ Z(-0.34)
        if t < 29.94:
            from score import travel

            delta = travel(t) - travel(27.8)
            start = vec([3.97 - delta, 3.47, -1.39])
            catch = self.grip
            u = min(1.0, max(0.0, (t - 28.99) / 0.95))
            offset = window(t, 28.44, 28.99, 29.24, 29.94)
            start += vec([-0.031, 0.043, 0.188]) * offset
            pivot = mix(start, catch, u * (2.0 - u))
            pivot[1] = mix(start[1], catch[1], u * u * (2.0 - u))
            flight = T(pivot) @ X(-0.071 + 0.94 * (1.0 - u)) @ Z(-0.224 + 2.01 * (1.0 - u))
            if t > 29.72:
                # The catch absorbs the spin of a rigid branch. A direct
                # matrix blend used to compress the burning end by 8%.
                from scipy.spatial.transform import Rotation

                start_rot = Rotation.from_matrix(flight[:3, :3])
                stop_rot = Rotation.from_matrix(self.torch_matrix[:3, :3])
                delta_rot = start_rot.inv() * stop_rot
                swing = start_rot * Rotation.from_rotvec(
                    delta_rot.as_rotvec() * smooth(29.72, 29.94, t)
                )
                flight[:3, :3] = swing.as_matrix()
            self.torch_matrix = flight
        self.torch = xyz(self.torch_matrix, vec([0, 0.316, 0]))
        device = self.palm @ cradle.T
        self.phone = self.wrist - device @ phone_wrist
        self.phone_matrix = place(vec([0, 0, 0]), self.phone, device)


@lru_cache(maxsize=12)
def pose(t, step, woman=False, shell=False, *, echo=False):
    return Performance(t, step, woman, shell, echo)
