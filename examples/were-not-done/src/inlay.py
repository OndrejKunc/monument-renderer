"""Fitted eye inlays. Recover both eyelid boundaries directly from the original scan.
The lid margins, not an eyeball primitive, determine the two convex surfaces.
"""

from form import *
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_array

FRONT = unit(v([-0.577, 0.06, 0.815]))
RIGHT = unit(np.cross(v([0.0, 1.0, 0.0]), FRONT))
BASIS = np.stack([RIGHT, np.cross(FRONT, RIGHT), FRONT], axis=1)
EYES = v([[-0.312, 0.341, 1.306], [-0.998, 0.316, 0.826]])
ATHENA = S(22) @ T(0.033, -0.423, -0.036) @ Z(0.084) @ X(pi - 0.46)


def margins():
    asset = sculpture(10100)
    p = asset.data[:, :3] @ ATHENA[:3, :3].T + ATHENA[:3, 3]
    # The boundary of a triangular manifold consists of edges used just once.
    edges = np.sort(asset.indices[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
    ids = edges[:, 0].astype("int64") * len(p) + edges[:, 1]
    _, first, cnt = np.unique(ids, return_counts=True, return_index=True)
    boundary = edges[first[cnt == 1]]
    graph = coo_array((np.ones(len(boundary)), boundary.T), shape=(len(p), len(p)))
    n, labels = connected_components(graph, directed=False)
    for center in EYES:
        near = set(
            np.nonzero((abs((p - center) @ BASIS) < v([0.227, 0.137, 0.116])).all(axis=1))[
                0
            ].tolist()
        )
        es = [(i, j) for i, j in boundary if i in near and j in near]
        code, maxcount = np.unique(labels[np.array(es).ravel()], return_counts=True)
        ix = code[maxcount.argmax()]
        adjacency = {}
        for i, j in es:
            if labels[i] == ix:
                adjacency.setdefault(i, []).append(j)
                adjacency.setdefault(j, []).append(i)
        current = next(iter(adjacency))
        ids = [current]
        while True:
            nxt = next(k for k in adjacency[current] if len(ids) < 2 or k != ids[-2])
            if nxt == ids[0]:
                break
            ids.append(nxt)
            current = nxt
        assert len(ids) == len(adjacency)
        path = (p[ids] - center) @ BASIS
        if np.sum(path[:, 0] * np.roll(path[:, 1], -1) - path[:, 1] * np.roll(path[:, 0], -1)) < 0:
            path = path[::-1]
        yield center, path


def embed(center, border, j):
    a = border[:, 0]
    b = border[:, 1]
    y = np.c_[np.ones(len(a)), a, b, a * a + b * b]
    coeff = np.linalg.lstsq(y, border[:, 2], rcond=None)[0]
    u = np.linspace(0.00001, 1.0, 53)[:, None]
    x = mix(0.003 if j == 0 else 0.004, a, u)
    h = mix(0.007 if j == 0 else 0.003, b, u)
    r = np.hypot(x - 0.003, h - 0.008)
    out = coeff[0] + coeff[1] * x + coeff[2] * h + coeff[3] * (x * x + h * h)
    residual = border[:, 2] - y @ coeff
    z = out + residual * smooth2(0.47, 0.99, u) - 0.0047 * (1.0 - u**6)
    # A shallow incised groove, a convex iris and a recessed, rounded pupil.
    z -= 0.0041 * np.exp(-(((r - 0.0677) / 0.00463) ** 2))
    z -= 0.012 * (1.0 - smooth2(0.011, 0.027, r))
    z += 0.0017 * np.exp(-(((r - 0.043) / 0.013) ** 2))
    z -= 0.0034 * np.exp(-(((u - 0.933) / 0.036) ** 2))
    q = surface(x, h, z, closed=True, flip=True)
    q.data[:, 8] = (0.856 - 0.41 * u**3 + 0.0 * x).ravel()
    m = T(center)
    m[:3, :3] = BASIS
    return q, m


def smooth2(a, b, t):
    g = np.clip((t - a) / (b - a), 0.0, 1.0)
    return g * g * (3.0 - 2.0 * g)


@lru_cache(1)
def eyes():
    return [embed(center, border, j) for j, (center, border) in enumerate(margins())]


def portrait(s, version=0):
    s.add(sculpture(10100), ATHENA, mat("9d7751", 0.77, 0.361, 0.0, 0.73, 62, float(version)))
    for q, m in eyes():
        s.add(q, m, mat("c8aa77", 0.526, 0.297, 0.0, 0.33, 63, float(version)))
