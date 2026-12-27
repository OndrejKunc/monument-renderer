"""Parameterized fillets for windows, hatches and maintenance panels."""

from form import *


@lru_cache(140)
def rounded_uv(rx, ry, nx=5, ny=5, steps=4):
    def axis(radius, count):
        radius = min(0.499, max(0.0001, radius))
        return np.r_[
            np.linspace(0, radius, steps, endpoint=False),
            np.linspace(radius, 1.0 - radius, count + 1),
            np.linspace(1.0 - radius, 1.0, steps + 1)[1:],
        ]

    p, h = np.meshgrid(axis(rx, nx), axis(ry, ny))
    # Map the corner squares to quarter disks, keeping the edges tangent
    # to the straight sections and avoiding coincident clipped vertices.
    x = np.clip(p, rx, 1.0 - rx)
    y = np.clip(h, ry, 1.0 - ry)
    dx, dy = (p - x) / rx, (h - y) / ry
    length = np.maximum(0.00001, np.hypot(dx, dy))
    k = np.maximum(np.abs(dx), np.abs(dy)) / length
    return (x + (p - x) * k, y + (h - y) * k)


def patch(points, u=None, w=None, normal=None):
    uv = None if u is None else np.stack(np.broadcast_arrays(u, w), axis=2)
    return surface(*points.transpose(2, 0, 1), nn=normal, uv=uv)


def pane(points, h, v):
    # A windshield follows the skin very closely, but its polished surface
    # is optically flatter between the glazing bars than the fuselage.
    normal = np.cross(points[-1, -1] - points[0, 0], points[-1, 0] - points[0, -1])
    normal = unit(normal)
    n = unit(np.cross(np.gradient(points, axis=1), np.gradient(points, axis=0)))
    if np.sum(n * normal) < 0:
        normal = -normal
    return patch(points, h, v, unit(n * 0.29 + normal * 0.71))


def combine(s, parts, surf):
    if parts:
        s.add(join(*parts), I, surf)
