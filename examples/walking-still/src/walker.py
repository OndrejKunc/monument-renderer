"""Walking Still • the same step from the first footprint to her first one."""

from math import sin

from monument.space import v, smooth
from walker_mesh import Actor
from walker_pose import pose, window


MASKED_TAGS = (121,)


def blink(t, beats):
    return max(
        0.0,
        max(
            (
                window(t, t0 - 0.089, t0, t0 + 0.019, t0 + 0.156)
                for t0 in beats
                if abs(t - t0) < 0.24
            ),
            default=0.0,
        ),
    )


def rig(c):
    if 157.34 <= c.t <= 194.55:
        from airborne import voyager

        acting = voyager(c.t, c.step)
    else:
        acting = pose(c.t, c.step)
    c.head, c.hand, c.foot = acting.head, acting.hand, acting.foot
    c.left_foot, c.left_hand = acting.left_foot, acting.other_hand
    c.heel, c.left_heel = acting.heel, acting.left_heel
    c.torch, c.phone = acting.torch, acting.phone
    c.hip, c.gaze = acting.hip, acting.look
    c.other_head, c.other_hand = acting.head, acting.hand
    if c.t > 210.0:
        duet = pose(c.t, c.step, True)
        c.other_head, c.other_hand, c.other_foot = duet.head, duet.hand, duet.foot
    c.aux[2] = (*c.head, acting.shade)
    c.aux[3] = (*c.hand, float(acting.phone_up))
    # Close-ups share the same eye and mouth performance as the distant figure.
    his = blink(
        c.t,
        (
            3.12,
            8.52,
            10.43,
            15.46,
            24.0,
            29.29,
            32.85,
            36.3,
            44.42,
            52.74,
            69.48,
            78.03,
            91.74,
            94.08,
            96.28,
            100.63,
            104.51,
            112.93,
            116.8,
            124.29,
            131.83,
            137.63,
            157.9,
            204.12,
            206.51,
            210.47,
            214.2,
            216.716,
            220.542,
            223.62,
        ),
    )
    hers = blink(c.t, (213.71, 214.618, 217.49, 218.716, 222.207, 224.318))
    close = window(c.t, 139.91, 140.77, 143.16, 144.01)
    if c.t > 211.97:
        from walker_exchange import eyes

        c.aux[2, :2], c.aux[3, :2] = eyes(c.t, acting, duet)
        # Sun in her eyes. The hand cuts the glare for a beat, then
        # her lids settle softly over the top of the irises.
        shade = 0.073 * window(c.t, 218.97, 219.68, 219.94, 220.61)
        ease = 0.121 * smooth(220.63, 221.28, c.t) - 0.027 * smooth(221.39, 221.96, c.t)
        hers = max(hers, shade + ease)
        his = max(his, 0.047 * smooth(221.16, 221.97, c.t))
    c.aux[4] = (max(his, close), hers, duet.shade if c.t > 210.0 else 0.0, 0.0)
    if 105.26 < c.t < 106.91:
        from walker_urban import signal, sin_arc

        c.lamp(1, signal(acting, c), v([0.028, 0.013, 0.004]) * sin_arc(c.t), 0.042, 0.41)
    if 29.0 < c.t < 42.0:
        glow = window(c.t, 29.3, 31.0, 39.2, 42.0) * (
            1.0 + 0.117 * sin(21 * c.t) + 0.073 * sin(39.1 * c.t)
        )
        c.lamp(0, acting.torch, v([0.42, 0.151, 0.044]) * glow, 0.144, 2.1)
    if 90.0 < c.t < 107.0:
        glow = window(c.t, 90.01, 91.84, 105.3, 106.98)
        c.lamp(0, acting.phone, v([0.052, 0.032, 0.025]) * glow, 0.089, 0.833)


def costume(actor):
    if actor.name in {"fields", "nile", "silk", "palms"}:
        from walker_history import outfit

        outfit(actor)
        return
    if actor.name in {"marble", "empire", "voyage", "flight"}:
        from walker_coats import outfit

        outfit(actor)
        return
    if actor.name == "moon":
        from walker_eva import outfit

        outfit(actor)
        return
    if actor.name in {"street", "city", "bridge", "ring", "meadow", "ascent"}:
        from walker_urban import outfit

        outfit(actor)
        return
    if actor.name in {"pond", "savanna", "fire", "ice", "summit"}:
        from walker_pelts import outfit

        outfit(actor)
        return
    if actor.name in {"threshold", "galaxies"}:
        # A digital cast of his actual face. His field clothes only return
        # once his feet touch sand on the far side of the galaxy.
        from walker_face import face

        face(actor, "return")
        return
    from walker_linen import outfit

    outfit(actor)


def build(s, name, era=None):
    actor = Actor(s, name, shell=name == "ascent")
    if era is not None:
        # These period costumes leave both appearance time channels free.
        original = actor.material

        def period(*args, **kwargs):
            material = original(*args, **kwargs)
            return (*material[:10], era, 0.0)

        actor.material = period
    costume(actor)
    if name in {"threshold", "galaxies", "strand"}:
        from airborne import voyager
        from walker_spirit import contours

        actor.frame = lambda c: voyager(c.t, c.step)
        contours(actor)
    actor.finish()
    if name in {"ascent", "threshold"}:
        from transfer import instrument

        instrument(s)
    if name == "threshold":
        from walker_urban import outfit

        shell = Actor(s, name, shell=True)
        outfit(shell)
        shell.finish()
        from walker_release import loom

        loom(s)
    if name == "answer":
        other = Actor(s, name, woman=True)
        costume(other)
        other.finish()
