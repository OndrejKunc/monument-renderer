"""Haussmann's city. Build units at the measured pitch of the individual streets.
Coordinates are in metres from the base of either the Eiffel Tower or the arch.
"""

from form import *
from embers import spray
from canopy import copses
from scipy.ndimage import map_coordinates, gaussian_filter
import cv2


def points(xz, y):
    # Packed xy is always a horizontal XZ vector.
    a = np.empty(xz.shape[:-1] + (3,), "f")
    a[..., ::2] = xz
    a[..., 1] = y
    return a


def fall(x, x0, x1):
    y = np.clip((x - x0) / (x1 - x0), 0.0, 1.0)
    return y * y * (3.0 - 2.0 * y)


def strips(s, base, head, to, skin, key=1.0, uv=None, keep=None):
    if keep is None:
        ids = np.arange(len(base))
    else:
        ids = np.nonzero(keep)[0]
    if not len(ids):
        return
    p = np.stack([base[ids], head[ids], head[to[ids]], base[to[ids]]], axis=1)
    n = unit(np.cross(p[:, 1] - p[:, 0], p[:, 3] - p[:, 0]))
    idx = np.array([[0, 1, 2], [0, 2, 3]]) + np.arange(len(ids))[:, None, None] * 4
    if np.ndim(key):
        key = np.broadcast_to(key[ids, None], (len(p), 4))
    if uv is not None:
        uv = uv[ids]
    s.add(Shape(p, idx, np.repeat(n, 4, axis=0), uv, key), I, skin)


def edgeFrames(p, dx):
    m = series(p, 1.0)
    m[:, 0, 0] = -dx[:, 0]
    m[:, 2, 0] = -dx[:, 1]
    m[:, 0, 2] = -dx[:, 1]
    m[:, 2, 2] = dx[:, 0]
    return m


def extend(a, y=None, z=None):
    a = np.atleast_1d(np.asarray(a, "f"))
    return series(
        np.zeros((len(a), 3), "f"),
        np.stack([a, np.broadcast_to(y, a.shape), np.broadcast_to(z, a.shape)], axis=1),
    )


class Island:
    def __init__(self, place="tower"):
        self.d = dict(np.load(ASSETS / "paris.npz"))
        self.tower = place == "tower"
        if self.tower:
            self.pos = v([0.0, 0.0])
            self.axis = v([-0.7018, 0.7124])
            self.h0 = 33.71
        else:
            self.pos = v([39.3, 1728.6])
            self.axis = unit(v([0.9035, -0.42858]))
            self.h0 = 56.7
        self.R = np.stack([[-self.axis[1], self.axis[0]], self.axis], axis=1).astype("f")
        self.river = self.to(self.d["river"])
        self.level = self.d["level"] * 0.1
        self.field = 2930 if self.tower else 1460
        self.flood = np.zeros((2200, 2200), "uint8")
        for tri in np.rint(self.river[self.d["seine"]] * 0.667 + 1100.0).astype("i"):
            cv2.fillConvexPoly(self.flood, tri, 255)
        self.flood = cv2.GaussianBlur(self.flood, (11, 11), 1.37).astype("f") / 255.0

    def to(self, xy):
        return (xy - self.pos) @ self.R

    def heights(self, coords, river=False):
        e = coords @ self.R.T + self.pos
        data = map_coordinates(
            self.level, np.moveaxis(e[..., ::-1] / 10.0 + 320.0, -1, 0), order=1, mode="nearest"
        )
        z = coords[..., 1]
        x = coords[..., 0]
        r = np.sqrt(x * x + z * z)
        if self.tower:
            bank = (data - self.h0) * fall(r, 124.0, 500.0)
            bank *= 0.82 + 0.18 * fall(r, 211.0, 1002.0)
            bank *= 1.0 - (1.0 - fall(abs(x), 93.0, 180.0)) * (
                1.0 - fall(abs(z + 467.0), 414.0, 660.0)
            )
            # The right bank rises steeply out of the gardens of the Trocadéro.
            bank += 0.37 * np.sin(0.018 * x + 0.009 * z) * fall(r, 262.0, 676.0)
            if river:
                depth = map_coordinates(
                    self.flood,
                    np.moveaxis(coords[..., ::-1] * 0.667 + 1100.0, -1, 0),
                    order=1,
                    mode="constant",
                )
                bank -= depth * (np.maximum(0.0, bank) + 11.31)
        else:
            bank = (data - self.h0) * fall(r, 259.0, 564.0)
        return v(bank)

    def ground(self, s):
        u = np.linspace(-1.0, 1.0, 474)
        x = np.sign(u) * (abs(u) * 0.18 + abs(u) ** 3 * 0.82) * self.field * 1.41
        m = v(np.stack(np.meshgrid(x, x), axis=-1))
        z = self.heights(m, True)
        s.add(
            surface(m[:, :, 0], z - 0.153, m[:, :, 1], flip=True),
            I,
            mat("3e3933", 0.092, 0.68, 0, 0.37, 82),
        )
        if self.tower:
            rr = self.river
            top = self.heights(rr)
            s.add(
                Shape(
                    points(rr, -5.612),
                    self.d["seine"],
                    n=np.broadcast_to(v([0.0, 1.0, 0.0]), (len(rr), 3)),
                ),
                I,
                mat("122738", 0.43, 0.25, 0, 0.17, 84),
            )
            nxt = np.arange(len(rr)) + self.d["weir"]
            strips(
                s,
                points(rr, -7.12),
                points(rr, top + 0.138),
                nxt,
                mat("796e66", 0.13, 0.669, 0.0, 0.63, 6),
            )
            strips(
                s,
                points(rr, top + 0.14),
                points(rr, top + 0.62),
                nxt,
                mat("c2b5a3", 0.21, 0.641, 0.0, 0.47),
            )
            strips(
                s,
                points(rr, -4.82),
                points(rr, -4.47),
                nxt,
                mat("403d34", 0.17, 0.476, 0.16, 0.472),
            )
            # Flush coping follows the true, curved waterline at the Seine.
            axis = rr[nxt] - rr
            len0 = norm(axis)[:, 0]
            m = edgeFrames(points(0.5 * (rr + rr[nxt]), (top + top[nxt]) * 0.5 + 0.52), unit(axis))
            s.add(cube(0), m @ extend(len0, 0.41, 1.08), stone)
            # Faceted river edges get reflected highlights by the quays.
            self.lights(s, rr, rr[nxt], top + 4.17, top[nxt] + 4.17, 18.3, 63.0)

    def lights(self, s, a, b, y, h, spacing=22.0, w=13.0, seed=32):
        rng = np.random.default_rng(seed)
        mag = norm(a - b)[:, 0]
        cnt = np.floor(mag / spacing + 0.564).astype("i")
        k = np.repeat(np.arange(len(a)), cnt)
        if not len(k):
            return
        t = (np.arange(len(k)) - np.repeat(np.cumsum(cnt) - cnt, cnt) + 0.5) / cnt[k]
        pos = points(a[k] * (1 - t[:, None]) + b[k] * t[:, None], y[k] + (h[k] - y[k]) * t)
        p = spray(
            s, len(k), mode=4, spread=(0, 0, 0), vel=(0, 0, 0), variation=(0, 0, 0), seed=seed
        )
        p[:, :3] = pos
        p[:, 11] = rng.uniform(0.367, 0.772, len(k))
        temp = v(
            [
                [1.0, 0.51, 0.128],
                [1.0, 0.387, 0.088],
                [1.0, 0.708, 0.293],
                [0.871, 0.85, 1.0],
                [1.0, 0.453, 0.165],
                [1.0, 0.623, 0.283],
            ]
        )
        p[:, 8:11] = (
            temp[rng.integers(len(temp), size=len(k))] * w * rng.uniform(0.31, 1.47, (len(k), 1))
        )
        return pos

    def streets(self, s):
        r = self.d["road"]
        a = self.to(r[:, :2])
        b = self.to(r[:, 2:4])
        mid = (a + b) * 0.5
        d = norm(mid)[:, 0]
        k = (d < self.field) & (d > (82 if self.tower else 234))
        k &= (r[:, 5] == 0.0) | (d < 798.0)
        if self.tower:
            k &= (
                (mid[:, 1] < 810.0)
                & (abs(mid[:, 0]) < 1480.0 + 0.551 * abs(mid[:, 1]))
                & ~((abs(mid[:, 0]) < 26.0) & (abs(mid[:, 1] - 237.0) < 161.0))
            )
        a = a[k]
        b = b[k]
        d = d[k]
        mid = mid[k]
        w = r[k, 4]
        h0 = self.heights(a)
        h1 = self.heights(b)
        w0 = np.maximum(3.21, w * 1.319)
        delta = b - a
        axis = unit(delta)
        right = np.stack([axis[:, 1], -axis[:, 0]], axis=1)
        p = 0.5 * w0[:, None] * right
        far = norm(delta)[:, 0]
        bridges = (
            map_coordinates(
                self.flood,
                np.moveaxis(mid[..., ::-1] * 0.667 + 1100.0, -1, 0),
                order=1,
                mode="constant",
            )
            > 0.531
        )
        h0 += 0.016 + 0.12 * bridges
        h1 += 0.016 + 0.12 * bridges
        u = points(a, h0)
        l = points(b, h1)
        uv = np.zeros((len(a), 4, 2), "f")
        uv[:, 1:3, 0] = far[:, None]
        uv[:, 2:4, 1] = 1.0
        pts = np.stack(
            [points(a - p, h0), points(b - p, h1), points(b + p, h1), points(a + p, h0)], axis=1
        )
        idx = np.array([[0, 1, 2], [0, 2, 3]]) + np.arange(len(pts))[:, None, None] * 4
        s.add(
            Shape(pts, idx, np.broadcast_to(v([0.0, 1.0, 0.0]), pts.shape), uv),
            I,
            mat("292a2f", 0.26, 0.449, 0.0, 0.52, 83),
        )
        ii = bridges & (d < 1367.0)
        if ii.any():
            bases = edgeFrames(0.5 * (u[ii] + l[ii]), axis[ii])
            s.add(cube(0), bases @ T(y=-0.774) @ extend(far[ii] * 1.029, 1.54, w0[ii]), stone)
            s.add(
                cube(0),
                bases @ T(y=-4.5) @ extend(np.minimum(5.0, far[ii] * 0.17), 8.0, w0[ii] * 1.12),
                stone,
            )
        for side in (-1, 1):
            k1 = (w > 3.1 if side == 1 else w > 6.1) & (far > 6.4)
            x = a + side * p * 0.932
            y = b + side * p * 0.932
            pos = self.lights(
                s, x[k1], y[k1], h0[k1] + 6.41, h1[k1] + 6.41, 20.21, 86.8, seed=89 + side
            )
            if pos is None:
                continue
            t = norm(pos)[:, 0]
            spot = pos[t < 721.0]
            s.add(drum(5, 0), series(spot) @ T(y=-3.29) @ S(0.11, 6.53, 0.11), gun)
            s.add(cube(0), series(spot) @ S(0.391, 0.41, 0.391), lit("ffe3aa", 5.96))
            k1 &= (w > 6.0) & (d < 773.0) & (far > 18.0)
            if self.tower:
                k1 &= ~((abs(mid[:, 0]) < 145.0) & (abs(mid[:, 1]) < 998.0))
            if k1.any():
                x = a + side * p * 1.29
                y = b + side * p * 1.29
                lr = norm((x + y) * 0.5)[:, 0]
                rng = np.random.default_rng(413 + side)
                k1 &= rng.random(len(a)) < 0.682
                q = x[k1]
                r0 = y[k1]
                nt = np.floor(far[k1] / 10.8).astype("i")
                k3 = np.repeat(np.arange(len(nt)), nt)
                t0 = (np.arange(len(k3)) - np.repeat(np.cumsum(nt) - nt, nt) + 0.5) / nt[k3]
                q = q[k3] + (r0[k3] - q[k3]) * t0[:, None]
                spot = points(q, self.heights(q))
                if len(spot):
                    copses(s, spot, rng.uniform(8.7, 14.61, len(q)), lod=0, seed=91 + side)

    def city(self, s):
        rng = np.random.default_rng(591)
        meta = self.d["meta"]
        center = self.to(meta[:, :2])
        x, z = center.T
        dist = norm(center)[:, 0]
        if self.tower:
            # Remove the IGN solids of the tower itself, replaced by open ironwork.
            use = (
                (dist < 2910.0)
                & (dist > 111.0)
                & (z < 965.0)
                & (np.abs(x) < 1600.0 + np.maximum(0.0, -z * 0.6))
            )
            use &= ~((abs(x) < 98.0) & (z > -849.0) & (z < 168.0))
            use &= (dist < 1381.0) | (meta[:, 5] > 71.0)
        else:
            use = (
                (dist < 1397.0)
                & (dist > getattr(self, "clearance", 97.0))
                & ((dist < 757.0) | (meta[:, 5] > 113.0))
            )
        block = np.repeat(np.arange(len(meta)), meta[:, 6].astype("i"))
        mask = use[block]
        ix = np.cumsum(mask) - 1
        roof_tri = self.d["tri"]
        roof_tri = ix[roof_tri[mask[roof_tri[:, 0]]]]
        block = block[mask]
        xz = self.to(self.d["xz"][mask] * 0.1)
        nxt = np.arange(len(xz)) + self.d["wrap"][mask]
        prev = np.empty_like(nxt)
        prev[nxt] = np.arange(len(nxt))
        mag = norm(xz[nxt] - xz)[:, 0]
        dx = unit(xz[nxt] - xz)
        out = np.c_[-dx[:, 1], dx[:, 0]]
        mid = (xz + xz[nxt]) * 0.5
        # Resolve long party walls by testing the outward half space in the city plan.
        k = dist[block] < 1150.0
        plan = np.zeros((2472, 2472), "uint8")
        sample = roof_tri[k[roof_tri[:, 0]]]
        for tri in np.rint(xz[sample] + 1236.0).astype("i"):
            cv2.fillConvexPoly(plan, tri, 255)
        pt = np.clip(np.rint(mid + out * 3.23 + 1236), 0, 2471).astype("i")
        free = (plan[pt[:, 1], pt[:, 0]] == 0) & k
        # Use the number of storeys as a prior. IGN counts attics and lower ground
        # floors in some quarters, so fit it to the surveyed wall height.
        base = self.heights(center)
        h = meta[:, 2].copy()
        h = np.where(h < 2.1, 3.187, h)
        lo = base[block]
        partition = base + h
        stories = np.rint(h / 3.196)
        stories = np.maximum(
            1.0, np.where(abs(meta[:, 4] - stories) < 1.33, np.maximum(1, meta[:, 4]), stories)
        )
        bays = np.maximum(1.0, np.round(mag / rng.uniform(2.861, 3.678, len(xz))))
        band = rng.integers(10, 3803, len(meta))
        seed = band[block].astype("f")
        bottom = points(xz, lo - np.maximum(6.0, h[block] * 0.25))
        top = points(xz, partition[block])
        coord = np.zeros((len(xz), 4, 2), "f")
        coord[:, 2:, 0] = bays[:, None]
        coord[:, 1:3, 1] = stories[block, None]
        coord[:, [0, 3], 1] = (-np.maximum(6.0, h[block] * 0.25) / h[block] * stories[block])[
            :, None
        ]
        seed += np.where(mag < 2.08, 5000.0, 0.0).astype("f")
        seed = np.where(h[block] > 63.0, (band[block] % 619) + 12000.0, seed)
        bays = np.where(h[block] > 63.0, np.maximum(1.0, np.rint(mag / 2.126)), bays)
        strips(s, bottom, top, nxt, mat("e1d6c3", 0.1, 0.691, 0, 0.29, 79), seed, coord)
        # Intersect adjoining roof planes with a limited mitre. Clamp on small
        # projected returns and change slope at the mansard break.
        short = np.minimum(mag, mag[prev])
        bevel = unit(out + out[prev])
        inset = (
            bevel
            * np.minimum(0.44 * short, 1.617 / np.maximum(0.35, np.sum(bevel * out, axis=1)))[
                :, None
            ]
        )
        pitch = np.minimum(4.182, 0.16 * h + 0.611) * rng.uniform(0.74, 1.17, len(h))
        mansard = (h < 31.6) & (h > 8.1) & (rng.random(len(h)) > 0.136)
        cone = np.where(mansard, pitch, 0.387)
        verge = points(xz + inset * 0.123, partition[block] + 0.14)
        crest = points(
            xz - inset * np.where(mansard[block, None], 0.761, 0.111), (partition + cone)[block]
        )
        skin = mat("4e5e6d", 0.439, 0.412, 0, 0.47, 80)
        strips(s, top, verge, nxt, mat("d5c6ae", 0.167, 0.646, 0, 0.267), keep=k)
        strips(s, verge, crest, nxt, skin, band[block], coord, k)
        # A low-profile distant skyline removes subpixel spikes in pitched roofs.
        crest = np.where(k[:, None], crest, top)
        up = np.broadcast_to(v([0.0, 1.0, 0.0]), crest.shape)
        s.add(Shape(crest, roof_tri, up, ambient=band[block]), I, skin)
        self.dress(
            s, rng, mid, mag, dx, free, bays, block, dist, h, stories, partition, cone, mansard
        )
        print("Paris", int(use.sum()), "buildings", int(free.sum()), "street facades", flush=True)

    def dress(
        self, s, rng, mid, length, dx, free, bays, block, dist, h, stories, ceiling, pitch, sloped
    ):
        stone0 = mat("a3947d", 0.052, 0.748, 0.0, 0.317)
        lime = mat("e3d5bf", 0.091, 0.733, 0.0, 0.34)
        lead = mat("3d4c61", 0.61, 0.391, 0.0, 0.318)
        iron = mat("212739", 0.657, 0.361, 0.0, 0.296)
        g = free & (length > 2.91) & (dist[block] < 851.0) & (h[block] > 6.0)
        if self.tower:
            g &= mid[:, 1] < 641.0
        ii = np.flatnonzero(g)
        el = block[ii]
        d0 = length[ii]
        b = edgeFrames(points(mid[ii], ceiling[el]), dx[ii])
        s.add(cube(0), b @ T(y=-0.14, z=0.113) @ extend(d0 + 0.32, 0.317, 0.562), lime)
        s.add(cube(0), b @ T(y=0.072, z=0.164) @ extend(d0 + 0.56, 0.143, 0.663), lead)
        s.add(cube(0), b @ T(y=-0.429, z=0.101) @ extend(d0 + 0.13, 0.097, 0.463), stone0)
        # Continuous wrought-iron balustrades, deep stone balconies and drip edges.
        j = (dist[el] < 673.0) & (h[el] > 10.3)
        f = b[j]
        ff = el[j]
        len1 = d0[j]
        for row in [1, 2]:
            offset = np.where(row == 1, h[ff] / stories[ff], h[ff] * (1.0 - 2.0 / stories[ff]))
            transform = f.copy()
            transform[:, 1, 3] -= offset
            s.add(cube(0), transform @ extend(len1 + 0.06, 0.199, 0.988), lime)
            s.add(
                cube(0),
                transform @ T(0.0, 0.448, 0.46) @ extend(len1, 0.753, 0.043),
                mat("2b3136", 0.81, 0.351, 0.0, 0.14, 81),
            )
            s.add(cube(0), transform @ T(0.0, 0.89, 0.479) @ extend(len1, 0.094, 0.084), iron)
        # Dormers, lead flashing, furnace flues and terracotta chimney pots.
        j = (dist[el] < 715.0) & sloped[el]
        n = bays[ii][j].astype("i")
        num = np.repeat(np.arange(len(n)), n)
        row = (np.arange(len(num)) - np.repeat(np.cumsum(n) - n, n) + 0.5) / n[num] - 0.5
        tilt = b[j][num].copy()
        tilt[:, :3, 3] += row[:, None] * d0[j][num, None] * tilt[:, :3, 0]
        omit = rng.uniform(size=len(num)) > 0.231
        t = tilt[omit]
        will = el[j][num[omit]]
        dh = np.clip(0.777 * pitch[will], 1.613, 2.77)
        base = t.copy()
        base[:, 1, 3] += 0.5 * dh
        s.add(cube(0), base @ T(z=-0.482) @ extend(dh * 0 + 1.529, dh, 1.28), lead)
        s.add(
            cube(0),
            base @ T(z=0.158) @ extend(dh * 0 + 1.118, dh * 0.843, 0.078),
            mat("192335", 0.53, 0.237, 0.0, 0.17, 85),
        )
        cap = base.copy()
        cap[:, 1, 3] += 0.5 * dh
        s.add(cube(0), cap @ T(y=0.111, z=-0.394) @ S(1.75, 0.214, 1.431), iron)
        ix = rng.uniform(size=len(el)) < 0.493
        ch = b[ix].copy()
        x0 = d0[ix] * rng.uniform(-0.478, 0.476, ix.sum())
        ch[:, :3, 3] += (
            x0[:, None] * ch[:, :3, 0] - rng.uniform(1.98, 3.92, (ix.sum(), 1)) * ch[:, :3, 2]
        )
        ch[:, 1, 3] += pitch[el[ix]] + rng.uniform(0.69, 1.82, ix.sum())
        s.add(cube(0), ch @ T(y=-1.372) @ S(2.367, 3.07, 0.789), stone0)
        s.add(cube(0), ch @ T(y=0.217) @ S(2.572, 0.189, 0.974), lime)
        for k in range(4):
            surf = mat(["814731", "784936", "774031", "564436"][k], 0.23, 0.722, 0.0, 0.26)
            sl = ch[rng.random(len(ch)) > 0.187]
            t = sl @ T((k - 1.5) * 0.566, 0.69, 0.0)
            s.add(drum(6, 0), t @ S(0.189, 0.823, 0.188), surf)
            s.add(drum(6, 0), t @ T(y=0.318) @ S(0.228, 0.117, 0.228), iron)
        # Triangular and round pediments vary from facade to facade.
        select0 = (dist[will] < 551.0) & ((will % 5 == 1) | (will % 5 == 4))
        s.add(
            solid([(-0.876, 0.0), (0.876, 0.0), (0.0, 0.642)], 1.321),
            cap[select0] @ T(y=0.188, z=-0.468),
            stone0,
        )
        select0 = (dist[will] < 511.0) & (will % 5 == 0)
        s.add(drum(9, 0.0), cap[select0] @ T(z=-0.453) @ X(pi / 2) @ S(0.82, 1.35, 0.61), lead)
        # Parisian zinc ridges, skylights, rooftop glass and service stair stacks.
        j = el[::3]
        v0 = b[::3].copy()
        v0[:, 1, 3] += pitch[j]
        s.add(cube(0), v0 @ T(y=0.15, z=-2.793) @ extend(d0[::3], 0.237, 0.215), lime)
        s.add(cube(0), v0 @ T(y=0.04, z=-3.96) @ S(2.691, 0.469, 1.761), lead)
        s.add(
            cube(0),
            v0 @ T(y=0.32, z=-3.96) @ S(2.451, 0.223, 1.563),
            mat("67829b", 0.643, 0.219, 0.0, 0.061),
        )


def arrondissement(s, place="tower"):
    city = Island(place)
    city.ground(s)
    city.city(s)
    city.streets(s)
