"""One score and two camera negatives. Hard cuts are frame-accurate at 60 fps."""

from space import *
from dataclasses import dataclass
from monument.sequence import sample_state


@dataclass(frozen=True)
class Shot:
    start: float
    name: str
    builder: object
    rig: object
    samples: int = 8
    shutter: float = 0.50
    key: object = None

    @property
    def first(self):
        return round(self.start * FPS)

    def frame(self, idx, last, ar, tau=0.0):
        return sample_state(
            self.first,
            last,
            idx,
            tau,
            ar,
            fps=FPS,
            shutter=self.shutter,
            name=self.name,
            rig=self.rig,
            factory=Frame,
            pulse=pulse,
        )


@lru_cache(None)
def energy():
    from scipy.ndimage import gaussian_filter1d

    data = np.load(SCORE / "meter.npz")
    return gaussian_filter1d(0.23 * data["env"][:, 0] + 0.93 * data["onset"], 2)


def pulse(t):
    env = energy()
    i, j = divmod(t * 200, 1)
    return sat(
        mix(float(env[min(len(env) - 1, int(i))]), float(env[min(len(env) - 1, int(i) + 1)]), j)
        * 2.0
    )


def interpolate(knots, phase):
    return float(np.interp(phase, [a for a, b in knots], [b for a, b in knots]))


def orbit(c, p, q, angles, distance, y, fov, roll=(0.0, 0.0), u=None, **kw):
    u = c.u if u is None else u
    aim = mix(v(p), v(q), u)
    a = mix(*angles, u) * rad
    d = mix(*distance, u)
    yy = mix(*y, u)
    eye = v([sin(a) * d, yy, cos(a) * d])
    c.camera(eye, aim, mix(*fov, u), mix(*roll, u), **kw)


def camera(c, start, end, u=None, **kw):
    u = c.u if u is None else u
    a, b, f, rot = start
    e, g, h, r = end
    c.camera(mix(v(a), v(e), u), mix(v(b), v(g), u), mix(f, h, u), mix(rot, r, u), **kw)


def timeline():
    from opening import cut_a

    episodes = [cut_a]
    from firstverse import cut_b

    episodes.append(cut_b)
    from ascent import cut_c

    episodes.append(cut_c)
    from ascent import cut_d

    episodes.append(cut_d)
    from history import cut_e

    episodes.append(cut_e)
    from border import cut_f

    episodes.append(cut_f)
    from rose import cut_g

    episodes.append(cut_g)
    from meridian import cut_h

    episodes.append(cut_h)
    from boiler import cut_i

    episodes.append(cut_i)
    from crank import cut_j

    episodes.append(cut_j)
    from highland import cut_k

    episodes.append(cut_k)
    from permit import cut_l

    episodes.append(cut_l)
    from redtape import cut_m

    episodes.append(cut_m)
    from venezia import cut_n

    episodes.append(cut_n)
    from redtape import cut_o

    episodes.append(cut_o)
    from union import cut_p

    episodes.append(cut_p)
    from circuit import cut_q

    episodes.append(cut_q)
    from silicon import cut_r

    episodes.append(cut_r)
    from offices import cut_s

    episodes.append(cut_s)
    from channel import cut_t

    episodes.append(cut_t)
    from hangar import cut_u

    episodes.append(cut_u)
    from robots import cut_v

    episodes.append(cut_v)
    from archive import cut_w

    episodes.append(cut_w)
    from choral import cut_x

    episodes.append(cut_x)
    from fusion import cut_y

    episodes.append(cut_y)
    from dawn import cut_z

    episodes.append(cut_z)
    from launch import cut_za

    episodes.append(cut_za)
    from orbit_raise import cut_zb

    episodes.append(cut_zb)
    from satellite import cut_aa

    episodes.append(cut_aa)
    from orbiter import cut_ab

    episodes.append(cut_ab)
    from homeward import cut_ac

    episodes.append(cut_ac)
    from spacewalk import cut_ad

    episodes.append(cut_ad)
    from coda import cut_ae

    episodes.append(cut_ae)
    # INCLUDE_NEXT
    return splice(episodes)


def reels(names):
    """Select a contiguous sequence of independently developed episodes."""
    import importlib

    episodes = []
    for name in names.split(","):
        module, _, target = name.strip().partition(".")
        if not (module.isidentifier() and target.isidentifier() and target.startswith("cut_")):
            raise ValueError("Use module.cut_letter for each named reel")
        episodes.append(getattr(importlib.import_module(module), target))
    return splice(episodes)


def splice(episodes):
    out = []
    for shots, end in episodes:
        if out:
            assert out[-1][1] == shots[0].first, (out[-1], shots[0])
        for i, k in enumerate(shots):
            last = shots[i + 1].first if i + 1 < len(shots) else round(end * FPS)
            assert last > k.first and last <= N
            out.append((k, last))
    seen = {}
    for q, _ in out:
        if q.name in seen:
            raise ValueError(f"Duplicate shot {q.name!r} starts at {seen[q.name]} and {q.first}")
        seen[q.name] = q.first
    return out
