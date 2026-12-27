"""A river-cut valley seen at rail height and from the bridge's lee side."""

from form import *
from alps_land import relief_noise, grad, horizon, normal_map, cached_terrain
from alps_bridge import radius
import cv2

valley_sun = (-0.703, 0.399, -0.368)
terrain_source = ASSETS / "montblanc.npz"
# Dense, sub-metre cells around the roadbed and river, with a continuous
# transition through the foothills into the measured Alpine skyline.
nx = 678
ex = 348
nz = 663
ez = 432


def domain(lo, hi, centre, rim, inner, first):
    a = np.r_[np.linspace(-1.0, 0.0, lo, endpoint=False), np.linspace(0.0, 1.0, hi + 1)]
    count = np.where(a < 0.0, lo, hi)
    length = np.where(a < 0.0, centre, rim)
    return v(count * first * a + inner * a**3 + (length - count * first - inner) * a**11)


xaxis = domain(nx, ex, 5981.0, 1691.0, 497.0, 0.63)
zaxis = domain(nz, ez, 6186.0, 2709.0, 476.0, 0.79)


def river(x):
    height = -143.47 - 0.0193 * x + 0.329 * np.sin(0.0481 * x)
    centre = (
        -2.4
        + 22.0 * np.sin(x / 79.0)
        + 29.0 * np.sin(x / 153.0)
        + 0.133 * x
        + 22.0 * (1.0 - np.cos(x / 181.0))
    )
    width = 13.46 + 3.06 * np.sin(x / 49.0) + 4.17 * np.sin(x / 119.0 + 0.46)
    return height, centre, width


def alpine_relief():
    # The cut line and bank lock down the springing points. The irregular
    # outer shoulders are folded, broken into talus and carved independently.
    x, z = np.meshgrid(xaxis, zaxis)
    y0, c, w = river(x)
    slope = relief_noise(783, x, z)
    plan = relief_noise(135, x + z * 0.138, z - 0.327 * x)
    broad = plan(187.0, 1.24, 2.77)
    ridge = slope(81.0, 0.71, 0.31)
    rock = slope(17.3, 0.81, 4.76)
    grit = plan(5.31, 1.321, 1.76)
    lip = 0.119 * ridge + 0.086 * rock + 0.064 * grit
    # A shallow secondary channel wraps around intermittent shingle bars.
    bend = 0.781 * np.sin(x * 0.027) + 0.321 * np.sin(x * 0.069)
    bars = grad(0.253, 0.941, np.abs(bend))
    bed = z - c
    braid = bed - 1.383 * w * bend
    split = np.abs(braid) - w * (0.213 + 0.197 * bars + 0.053 * rock)
    primary = np.abs(bed + 0.216 * w * bend) - w * (1.0 + lip - 0.217 * bars)
    course = mix(primary, np.minimum(primary, split), bars)
    spread = grad(9.0, 68.0, np.abs(x))
    d = course / (1.0 + np.clip(0.114 * broad + 0.063 * ridge, -0.339, 0.48) * spread)
    reach = np.maximum(d, 0.0)
    drop = 0.178 * reach + 14.2 * grad(11.0, 83.0, d) + 114.0 * grad(119.0, 168.0, d)
    cut = (
        0.074 * reach
        + 36.0 * grad(0.0, 173.0, d)
        + 71.0 * grad(43.0, 293.0, d)
        + 0.083 * np.maximum(0.0, reach - 136.0)
    )
    bank = mix(drop, cut, spread)
    relief = (
        0.167 * np.abs(x) * grad(46.0, 233.0, d)
        + 21.0 * broad
        + 8.1 * ridge
        + 1.54 * rock
        + 0.32 * grit
    )
    bank += relief * grad(4.0, 59.0, course) * spread
    # A rock shoulder behind the first line of pines, where the rails
    # break clear of the forest and cross the gorge.
    spur = np.exp(-(((x + 38.0) / 34.0) ** 2) - ((z + 153.0) / 75.0) ** 2)
    bank += 38.3 * spur * grad(8.0, 31.0, np.abs(x))
    teeth = grad(0.163, 0.714, plan(167.0, 1.271, 17.1)) * grad(34.0, 86.0, course)
    bank += (1.27 + 3.461 * teeth) * rock * grad(4.0, 76.0, course)
    bank += (0.171 + 0.61 * teeth) * grit * grad(0.0, 21.0, course)
    bank += np.minimum(0.0, 0.318 * course)
    bank += 0.081 * grit + 0.067 * plan(2.237, 1.04, 1.81)
    y = y0 + bank
    cliff = grad(0.47, 1.4, 1.0 - normal_map(y, zaxis, xaxis)[:, :, 1])
    rough = relief_noise(937, x + 0.652 * y - 0.157 * z, z - 0.734 * y)
    cracks = 3.12 * (0.58 - np.abs(rough(7.14, 0.67, 6.51))) + 1.461 * rough(3.43, 0.93, 21.0)
    ledges = cracks + 0.61 * rough(1.47, 0.84, 7.21) + 0.173 * rough(0.781, 1.19, 7.31)
    y += ledges * (0.081 + 0.64 * cliff + 0.217 * teeth) * grad(4.0, 37.0, course)
    # The course, including its braided bars, is the local drainage
    # minimum. Keep the bed below both banks even when a large-scale
    # terrain octave dips below the current. Bury all river mesh edges.
    shoulder = np.maximum(abs(z - c) - 2.13 * w, 0.0)
    margin = np.maximum(course - 0.4, shoulder)
    gravel = 0.131 + 0.063 * margin + 0.587 * np.abs(grit) + 0.761 * np.abs(rock)
    shore = grad(0.73, 3.8, course)
    bank_floor = y0 + gravel - 13.7 * (1.0 - shore)
    buried = y0 + 1.79 + 0.1 * shoulder - 16.0 * (1.0 - grad(1.84, 2.211, abs(z - c) / w))
    y = np.maximum(y, np.maximum(bank_floor, buried))
    # Cut the approach bench, avoiding trees or ground in either rail.
    approach = grad(161.0, 194.0, np.abs(z)) * (1.0 - grad(21.0, 71.0, np.abs(x)))
    y = np.maximum(y, mix(y, -1.47 + 1.761 * ridge + 0.36 * grit, approach))
    clearance = np.maximum(0.0, np.abs(x) - 4.21)
    cap = (
        -2.49
        + 0.431 * clearance
        + 0.163 * np.maximum(0.0, clearance - 4.0)
        + grad(5.0, 33.0, clearance) * (5.831 * ridge + 1.174 * grit)
    )
    keep = 1.0 - grad(532.0, 603.0, np.abs(z))
    y = mix(y, np.minimum(y, cap), keep)
    # Distant mountains use a separate sample of the project's elevation
    # asset; long views never end at a row of repeated procedural cones.
    arr = np.load(terrain_source)
    h = arr["h"].astype("f")
    px = arr["center"][0] + (0.76 * (x + 3428.0) + 0.68 * (z + 2896.0)) / 11.94
    pz = arr["center"][1] + (0.76 * (z + 2896.0) - 0.68 * (x + 3428.0)) / 11.94
    far = cv2.remap(h, v(px), v(pz), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    distant = 93.0 + np.maximum(1.0, 0.616 * (far - 2204.0)) + 41.0 * broad
    reach = np.hypot(x, z)
    y = mix(y, distant, grad(847.0, 2381.0, reach))
    y = v(y)
    normals = normal_map(y, zaxis, xaxis)
    shade = horizon(xaxis, zaxis, y, valley_sun, 1.87, 2181.0, 45, 0.024)
    relief = y - cv2.GaussianBlur(y, (15, 15), 2.61)
    cavities = y - cv2.GaussianBlur(y, (47, 47), 7.37)
    ao = np.clip(0.837 + 0.0121 * cavities + 0.0364 * relief, 0.364, 1.0)
    grass = slope(28.1, 0.704, 8.15)
    meadows = (
        1.071 * normals[:, :, 1] + 0.087 * grass + 0.051 * broad - 0.061 * ridge - 0.151 * teeth
    )
    wet = grad(4.0, 33.0, course)
    meadows = mix(meadows * 0.537, meadows, wet)
    points = np.stack([x, y, z], axis=2)
    return v(
        np.concatenate(
            [points, normals, shade[..., None], meadows[..., None], ao[..., None]], axis=2
        )
    )


@lru_cache(1)
def land():
    return cached_terrain("canyon", alpine_relief, __file__, terrain_source)


def project(x, z):
    # Bilinear sampling uses the identical nonuniform grid as the mesh.
    x, z = np.broadcast_arrays(x, z)
    image = land().data.reshape(len(zaxis), len(xaxis), 9)
    i = np.interp(x, xaxis, np.arange(len(xaxis)))
    j = np.interp(z, zaxis, np.arange(len(zaxis)))
    col = np.minimum(i.astype("i"), len(xaxis) - 2)
    row = np.minimum(j.astype("i"), len(zaxis) - 2)
    u = (i - col)[..., None]
    w = (j - row)[..., None]
    a = mix(image[row, col], image[row, col + 1], u)
    b = mix(image[row + 1, col], image[row + 1, col + 1], u)
    return mix(a, b, w)


@lru_cache(8)
def boulder(seed):
    rng = np.random.default_rng(seed + 451)
    rock = ball(8, 5)
    p = rock.data[:, :3].copy()
    drift = rng.normal(size=(4, 3))
    r = np.tanh(p @ drift.T * 2) @ rng.uniform(-0.137, 0.137, (4, 3))
    p += r
    p += 0.076 * np.sin(p[:, [1, 2, 0]] * 7.37)
    p[:, 1] = np.minimum(p[:, 1], 0.776 + 0.217 * p[:, 0] - 0.113 * p[:, 2])
    return Shape(p, rock.indices, ambient=np.clip(0.817 + 0.346 * p[:, 1], 0.351, 1.0))


def rapids(s):
    # Riverbed rocks sit on the bed mesh, including the partly submerged
    # edges of the gravel bars. The glacial current runs towards +X.
    rng = np.random.default_rng(133)
    x = np.linspace(-1134.0, 494.0, 1081, dtype="f")[:, None]
    t = np.linspace(-2.741, 2.741, 97, dtype="f")[None, :]
    level, centre, width = river(x)
    z = centre + width * t
    flow = np.stack(np.broadcast_arrays(t, project(x, z)[:, :, 6]), axis=2)
    stream = surface(x, level, z, uv=flow)
    s.add(stream, I, mat("287573", 0.14, 0.241, 0.0, 0.0, 154))
    for j in range(5):
        x = rng.uniform(-526.0, 167.0, 673)
        y, c, w = river(x)
        z = c + rng.choice([-1.0, 1.0], size=len(x)) * (w + rng.uniform(-5.0, 21.0, len(x)))
        mask = project(x, z)
        p = mask[:, :3].copy()
        size = rng.lognormal(-0.454, 0.893, len(x))
        size = np.clip(size, 0.126, 3.951)
        p[:, 1] -= 0.081 * size
        scaling = np.c_[size * rng.uniform(0.917, 1.541, len(x)), size * 0.731, size]
        mount = series(p, scaling, rng.uniform(0.0, tau, len(x)))
        s.add(
            boulder(j),
            mount,
            mat("786f63", 0.071, 0.681, 0.0, 0.0, 152, 1.0),
            extra=np.c_[mask[:, 6], p],
        )
    # Small promontories under the arch springings cast actual shadows.
    n = 1217
    x = rng.uniform(-216.0, 63.0, n)
    z = rng.uniform(56.0, 184.0, n) * rng.choice([-1.0, 1.0], size=n)
    q = project(x, z)
    ok = (q[:, 4] < 0.671) & (np.abs(x) > 8.7)
    size = np.clip(rng.lognormal(0.519, 0.694, np.sum(ok)), 0.37, 4.811)
    size = np.minimum(size, (np.abs(q[ok, 0]) - 7.21) * 0.439)
    radii = np.c_[size * 1.214, size * 0.768, size]
    mark = series(q[ok, :3], radii, rng.uniform(0.0, tau, len(size)))
    s.add(
        boulder(5),
        mark,
        mat("73675e", 0.019, 0.739, 0.0, 0.0, 152, 1.0),
        extra=np.c_[q[ok, 6], q[ok, :3]],
    )


def trench(s):
    s.add(land(), I, mat("786d5a", 0.017, 0.663, 0.0, 0.0, 152))
    rapids(s)
