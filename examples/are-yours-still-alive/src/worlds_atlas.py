"""Local equal-area charts of the three near hemispheres in the last chorus.

The coordinates below are survey marks in a 4096-unit square, north up.
The map channels are elevation, installed power, cloud depth and geology.
All shading, relief, cloud parallax and street-level detail are evaluated
on the sphere at exposure time.
"""
import hashlib
from pathlib import Path

import cv2
import numpy as np
from scipy.spatial import Delaunay

from monument.cache import texture
from stage import CACHE

N = 4096


def atlas(region):
    key = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
    return texture(CACHE / f'wd_{region}-{key}.npy', (N, N, 4),
                   lambda: Chart(region).build(region))


def clip(a):
    return np.clip(a, 0, 1)


def pack(a):
    return np.rint(255 * clip(a)).astype('u1')


class Chart:
    def __init__(self, region):
        self.rng = np.random.default_rng({'vesper': 6117, 'ice': 131, 'ochre': 1958}[region])

    def field(self, cell, stretch=1., n=N):
        cols = max(3, round(N / cell))
        rows = max(3, round(N * stretch / cell))
        noise = self.rng.standard_normal((rows, cols), dtype='f')
        return cv2.resize(noise, (n, n), interpolation=cv2.INTER_CUBIC)

    def fbm(self, bands):
        a = np.zeros((N, N), 'f')
        for cell, weight, *rest in bands:
            a += weight * self.field(cell, *rest)
        return a

    def warp(self, layer, bands):
        x = self.fbm(bands) + np.arange(N, dtype='f')
        y = self.fbm(bands) + np.arange(N, dtype='f')[:, None]
        return cv2.remap(layer, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

    def vesper(self):
        # A long inland sea, two peninsulas and an estuary opening east of
        # the old capital. Low islands break up the west coast of the gulf.
        islands = [
            [(608, 2260), (870, 1633), (1647, 2039), (1950, 2070), (2055, 2168),
             (2113, 2197), (2074, 2230), (1961, 2255), (1914, 2361), (1747, 2468),
             (1607, 2374), (1574, 2567), (1841, 2681), (2001, 2610), (2152, 2428),
             (2296, 2503), (2241, 2927), (1872, 3129), (1459, 3154), (1235, 2764)],
            [(1843, 938), (2271, 1169), (2494, 1062), (2800, 1483), (2679, 1732),
             (2822, 2030), (2584, 2280), (2589, 2476), (2301, 2369), (2122, 2314),
             (2090, 2274), (2244, 2279), (2411, 2158), (2386, 2039), (2143, 2085),
             (2041, 2049), (1822, 1817), (1964, 1617), (1779, 1417)],
            [(3019, 1507), (3257, 1370), (3890, 1756), (3730, 2909), (3177, 2810),
             (2946, 2531), (3120, 2492), (3020, 2350), (3221, 1985)],
            [(297, 492), (1403, 319), (1830, 973), (1325, 1137), (784, 1390), (234, 1330)],
            [(2781, 2579), (2971, 2904), (2631, 3592), (2197, 3752), (2340, 3329)],
        ]
        mask = np.zeros((N, N), 'u1')
        cv2.fillPoly(mask, [np.array(a, 'i') for a in islands], 255)
        small = cv2.resize(mask, (1024, 1024))
        signed = cv2.distanceTransform(small, cv2.DIST_L2, 5)
        signed -= cv2.distanceTransform(255-small, cv2.DIST_L2, 5)
        coast = 4 * cv2.resize(signed, (N, N), interpolation=cv2.INTER_CUBIC)
        rough = self.fbm([(330, 124), (173, 53), (43, 16), (14, 6), (5, 2.4), (2, 1)])
        # Shelter the delta from the large-scale breakup of the continents.
        y, x = np.ogrid[:N, :N]
        r = np.hypot((x-2048).astype('f'), (y-2205).astype('f'))
        coast += rough * (.13 + .84 * clip(r/470))
        coast = self.warp(coast, [(68, 11), (23, 5), (9, 2.5), (3, .92)])
        bed = .5 + .21 * np.tanh(coast/68)
        folds = self.fbm([(129, .68), (79, .37), (25, .31), (11, .13), (4, .11), (2, .07)])
        ridge = np.exp(-3.7*np.abs(folds)) * clip(coast/52)
        bed += .19 * ridge + .071 * np.tanh(rough/181) * clip(coast/141)
        return bed, clip(.54 + .23*folds + .161*ridge)

    def faults(self, frozen):
        # Ice rafts pull apart along thin curved sutures. On the other
        # world the same stress creates a few immense eroded canyons.
        mask = np.zeros((N, N), 'u1')
        for j in range(770 if frozen else 115):
            px, py = self.rng.uniform(0, N, 2)
            a = self.rng.uniform(-3.14, 3.14) if frozen else self.rng.normal(.22, .29)
            length = min(2480., self.rng.pareto(1.47) * 317 + 73)
            width = max(1, round(length*self.rng.uniform(.0005, .003) * (1 if frozen else 10)))
            if not frozen and j == 0:
                px, py, a, length, width = 1450, 1990, .28, 1370, 87
            t = np.linspace(-.5, .5, 96)[:, None]
            ray = np.array([np.cos(a), np.sin(a)])
            centre = [px, py] + length*t*ray
            bend = length * t**2 * self.rng.uniform(-.57, .57)
            bend += 2.7 * np.sin(20*t)
            path = centre + bend*[-ray[1], ray[0]]
            cv2.polylines(mask, [np.rint(path).astype('i')], False,
                          int(self.rng.uniform(80, 255)), width, cv2.LINE_AA)
        bands = [(123, 6.), (27, 1.5), (6, .39), (2, .29)] if frozen else [
            (250, 83), (107, 31), (43, 12), (13, 4.1), (4, 1.9)]
        return self.warp(mask, bands).astype('f')/255.

    def impacts(self, bed, mineral, count):
        # Elliptical excavation, raised rim, central peak and ejecta apron.
        for i in range(count):
            radius = np.clip(self.rng.pareto(1.47)*3.9+1.6, 2, 97)
            if radius > 66 and self.rng.random() < .73:
                continue
            x, y = self.rng.integers(0, N, 2)
            if i == 0:
                x, y, radius = 1437, 2317, 91
            w = int(2.42*radius)
            sx, sy = slice(max(0, x-w), x+w), slice(max(0, y-w), y+w)
            dx = (np.arange(sx.start, min(N, x+w), dtype='f')-x)/radius
            dy = (np.arange(sy.start, min(N, y+w), dtype='f')-y)[:, None]/radius
            r = np.hypot(dx, dy*self.rng.uniform(.89, 1.17))
            r *= 1 + .019*np.sin(np.arctan2(dy, dx)*7)
            bowl = clip((1-r)*2.37)
            ridge = np.exp(-91*(r-.98)**2)
            depth = min(.17, .023*radius**.53)
            bed[sy, sx] += depth*(.45*ridge-bowl+.57*np.exp(-37*r*r))
            ray = np.exp(-2.1*np.abs(r-1))
            if radius > 10:
                a = np.arctan2(dy, dx)
                ray *= np.abs(np.sin(49*a+1.03*r)*np.cos(21*a))
            mineral[sy, sx] += .39*ray + .09*ridge - .061*bowl

    def ice(self):
        mineral = self.fbm([(377, .127), (173, .089), (69, .063), (23, .046),
                            (7, .027), (3, .022)]) + .5
        fissure = self.faults(True)
        self.fissure = pack(fissure)
        lip = cv2.GaussianBlur(fissure, (0, 0), 2.6)
        bed = .56 - .41*fissure + .39*lip + .13*mineral
        bed += self.fbm([(79, .022), (21, .013), (4, .011), (2, .008)])
        mineral -= .57*fissure + .43*cv2.GaussianBlur(fissure, (0, 0), 6.7)
        self.impacts(bed, mineral, 2857)
        return bed, mineral

    def ochre(self):
        rift = self.faults(False)
        upland = self.fbm([(511, .143), (223, .078), (81, .053), (31, .035),
                           (9, .019), (4, .008), (2, .005)])
        folds = self.fbm([(300, .71, 2.7), (89, .41, 3.1), (31, .21, 4.8)])
        folds = self.warp(folds, [(141, 37), (42, 16), (13, 4), (5, 1)])
        lava = np.exp(-4.3*np.abs(folds))
        bed = .48 + upland + lava*.117 - .54*rift
        mineral = .54 + .28*folds - .47*rift + .079*lava
        self.impacts(bed, mineral, 617)
        return bed, mineral

    def settlements(self, region, bed, mineral):
        # Inland roads branch from port cities. The hierarchy is important
        # at planetary scale, where a lit village is smaller than one pixel.
        capital = region == 'vesper'
        if capital:
            zone = np.exp(-12*np.abs(bed-.588))*clip((bed-.496)*90)
        elif region == 'ice':
            zone = clip(.49-mineral) * clip((bed-.47)*7)
        else:
            zone = np.exp(-12*np.abs(bed-.413))
        fertile = clip(.27 + self.fbm([(267, .39), (93, .26), (31, .18), (11, .09)]))
        zone *= fertile
        pts = self.rng.integers(3, N-3, (85043 if capital else 34193, 2))
        x, y = pts.T
        loc = pts[zone[y, x] > self.rng.random(len(pts))]
        if capital:
            loc = np.vstack([[[2049, 2204], [1982, 2206], [2133, 2281], [1908, 2264],
                              [2067, 2179], [2205, 2073], [1953, 2130]], loc])
        network = np.zeros((N, N), 'u1')
        tri = Delaunay(loc)
        ptr, dest = tri.vertex_neighbor_vertices
        for i, p in enumerate(loc):
            for j in dest[ptr[i]:ptr[i+1]]:
                if j <= i:
                    continue
                q = loc[j]
                dx, dy = q-p
                if dx*dx+dy*dy > (116 if capital else 141)**2:
                    continue
                bend = self.rng.uniform(-.14, .14)
                mid = (p+q)*.5 + np.array([dy, -dx])*bend
                path = np.array([p, mid, q], 'i')
                luma = int(self.rng.uniform(27, 107))
                if not capital:
                    luma = int(luma * (.79 if j % 3 == 0 else .19))
                cv2.polylines(network, [path], False, luma, 1, cv2.LINE_AA)
        glow = np.zeros((N, N), 'u1')
        for i, p in enumerate(loc):
            r = min(27, int(self.rng.pareto(1.61)*3+2))
            if capital and i < 7:
                r = [39, 19, 13, 26, 13, 25, 16][i]
            cv2.circle(glow, p, r, int(self.rng.uniform(69, 156)), -1, cv2.LINE_AA)
            cv2.circle(network, p, r//4, 255, -1, cv2.LINE_AA)
            for q in self.rng.normal(p, r*1.34, (r*3, 2)).astype('i'):
                cv2.circle(network, q, 1, int(self.rng.uniform(102, 247)), -1, cv2.LINE_AA)
        mass = cv2.GaussianBlur(glow, (0, 0), 6.7).astype('f')/255
        scatter = self.warp(network, [(51, 2.9), (19, 1.36), (5, .67)]).astype('f')/255
        power = mass * clip(.94 + self.fbm([(21, .77), (4, .55), (1, .61)])) + scatter
        power += .32 * zone * self.rng.random((N, N), dtype='f')**7
        return power

    def storm(self, desert):
        # Advect filaments through cyclonic and anticyclonic pressure cells,
        # then tear through the leading edges with convective cloudlets.
        air = self.fbm([(287, .14, 2.3), (149, .129, 2.7), (69, .103, 2.91),
                        (38, .081, 2.17), (19, .067, 1.73), (8, .039, 1.3)])
        air = self.warp(air, [(297, 71), (116, 24), (41, 7.7), (17, 2.67), (5, .93)])
        for i in range(21):
            cx, cy = map(float, self.rng.uniform(0, N, 2))
            r = self.rng.uniform(47, 207)
            spin = self.rng.choice([-1., 1.]) * self.rng.uniform(1.7, 3.3)
            if i >= 18:
                cx, cy, r, spin = [(2631, 2207, 151, 6.3), (1777, 2597, 227, -3.1),
                                    (2172, 1734, 107, 3.7)][i-18]
            x = np.arange(max(0, int(cx-2.7*r)), min(N, int(cx+2.7*r)), dtype='f')
            y = np.arange(max(0, int(cy-2.7*r)), min(N, int(cy+2.7*r)), dtype='f')
            dx, dy = x-cx, (y-cy)[:, None]
            rr = (dx*dx + dy*dy)/(r*r)
            a = np.exp(-rr)*float(spin)
            xx = cx + dx*np.cos(a) + dy*np.sin(a)
            yy = cy - dx*np.sin(a) + dy*np.cos(a)
            mist = cv2.remap(air, xx, yy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
            mist += .31*np.exp(-3*rr) - .53*np.exp(-196*rr)
            air[int(y[0]):int(y[-1])+1, int(x[0]):int(x[-1])+1] = mist
        air = self.warp(air, [(23, 3.1), (9, 1.51), (4, .73), (2, .47)])
        air += self.fbm([(29, .063), (11, .053), (4, .047), (2, .037)])
        return clip(.19 + air) * .63 if desert else clip(.24 + air)

    def build(self, region):
        bed, mineral = getattr(self, region)()
        out = np.empty((N, N, 4), 'u1')
        out[:, :, 0] = pack(bed)
        out[:, :, 1] = pack(self.settlements(region, bed, mineral))
        out[:, :, 3] = pack(mineral)
        if region == 'ice':
            out[:, :, 2] = self.fissure
        else:
            out[:, :, 2] = pack(self.storm(region == 'ochre'))
        return out
