"""Shorebirds. A glide is interrupted by short beats of the inner and outer wing."""

from form import *

cream = mat("efece8", 0.052, 0.776, 0, 0.191)
wing = mat("a9bbc6", 0.031, 0.714, 0, 0.19)
tips = mat("273036", 0.03, 0.638, 0, 0.17)


@lru_cache(None)
def gull_wing(section):
    spans = [
        [
            (0.0, 0.079, 0.012, 0.162),
            (0.11, 0.112, 0.006, 0.173),
            (0.262, 0.138, -0.036, 0.15),
            (0.429, 0.091, -0.019, 0.129),
        ],
        [
            (0.0, 0.0, 0.0, 0.129),
            (0.083, -0.068, 0.022, 0.132),
            (0.18, -0.099, -0.003, 0.115),
            (0.25, -0.11, -0.06, 0.091),
        ],
        [(0.0, 0.0, 0.0, 0.091), (0.082, -0.007, -0.082, 0.054), (0.138, -0.004, -0.21, 0.002)],
    ]
    x, y, z, d = v(spans[section]).T[:, :, None]
    u = v([-0.58, -0.314, 0.067, 0.441, 0.575])[None, :]
    return surface(x, y + d * (0.047 - 0.15 * u * u), z + u * d, flip=False)


def airborne(s, position, heading=0.0, scale=1.0, seed=1):
    # Local +Z points toward the bill.
    parent = s.parent
    rng = np.random.default_rng(seed)
    bank, phase, rate, choice = (
        rng.uniform(-0.272, 0.271),
        rng.uniform(0.0, tau),
        rng.uniform(2.389, 3.911),
        rng.uniform(0.0, tau),
    )

    def flight(c):
        return (
            T(position(c))
            @ Y(heading + 0.113 * sin(c.t + phase))
            @ Z(bank + 0.153 * cos(c.t * 0.91 + phase))
            @ X(-0.052)
            @ S(scale)
        )

    s.under(s.group(flight))
    base = s.parent
    s.add(ball(9, 5), T(0.0, 0.037, 0.021) @ S(0.059, 0.069, 0.286), cream)
    s.add(ball(8, 5), T(0.0, 0.079, 0.253) @ S(0.053, 0.056, 0.071), cream)
    s.add(ball(8, 5), T(0.0, 0.072, 0.336) @ S(0.024, 0.014, 0.061), bronze)
    s.add(cube(0), T(0.0, 0.051, -0.257) @ S(0.194, 0.018, 0.167), cream)

    def sweep(c):
        t = c.t
        flap = phase + t * rate * tau
        weight = smooth(0.08, 0.711, cos(1.823 * t + choice))
        return 0.01 + 0.041 * sin(t * 3.1 + phase) + 0.711 * weight * cos(flap)

    for k in (-1, 1):
        m = T(k * 0.035, 0.0, 0.0) @ S(k, 1.0, 1.0)
        s.under(s.group(lambda c, m=m: m @ Z(sweep(c)), base))
        s.add(gull_wing(0), I, wing)
        s.under(s.group(lambda c: T(0.429, 0.091, -0.019) @ Z(0.034 - 0.61 * sweep(c))))
        s.add(gull_wing(1), I, wing)
        s.add(gull_wing(2), T(0.25, -0.11, -0.06), tips)
    s.under(parent)


def gulls(s):
    rng = np.random.default_rng(4332)
    for j in range(48):
        x0, y0, z0 = rng.normal(size=3)
        v0 = rng.uniform(8.13, 15.46)
        if j < 17:

            def trajectory(c, x=x0, y=y0, z=z0, v0=v0):
                return (
                    -2.47 + x * 11.45 + v0 * (c.t - 71.34),
                    8.461 + y * 2.636 + 1.6 * (c.t - 71.34),
                    53.0 + z * 8.92 + 0.84 * (c.t - 71.34),
                )
        else:

            def trajectory(c, x=x0, y=y0, z=z0, v0=v0):
                return (
                    -59.0 + x * 14.313 - v0 * (c.t - 72.481),
                    73.04 + y * 6.324 + 1.54 * (c.t - 72.41),
                    -51.0 + z * 17.72 - 1.6 * (c.t - 72.37),
                )

        airborne(s, trajectory, pi / 2 if j < 17 else -pi / 2, rng.uniform(0.813, 1.171), j)
