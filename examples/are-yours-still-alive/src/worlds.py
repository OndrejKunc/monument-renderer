"""Three sidereal systems, four cameras, one light left on.

Each camera travels in units of its nearest body's radius. The collector,
foreground debris and their shadows share this space with the ray-traced
atmospheres. Charts are generated once, then uploaded by Monument.
"""
from math import exp

import numpy as np
from monument.geometry import Scene, Shape, mat, ball, normals
from monument.space import Frame as Camera, I, X, Z, v, series, unit, smooth, mix
from worlds_atlas import atlas
from worlds_port import BEACON, CENTRE, ORBIT, collector

GLOBE = mat('35415b', .17, .51, 0, 0, 481)
ROCK = mat('755445', .17, .71, 0, .37, 484)

SHUTTER = {'cities': .327, 'globe': .327, 'procession': .48, 'passage': .58}
HARBOUR = np.linalg.inv(ORBIT)[:3]


def boulder(rng):
    """Two tessellations of one fractured body, complete with fissures.

    Carry the original three rock coordinates in UV and AO so that cuts
    and minerals stay firmly attached throughout the tumble.
    """
    phase = rng.uniform(-5., 5., (7, 3))
    offset = rng.uniform(0, 6., 7)

    def rubble(mesh):
        direction = mesh.data[:, :3]
        x = direction @ phase.T
        radius = 1 + .077*np.sin(x+offset).sum(axis=1)
        radius += .046*np.sin(3.13*x).sum(axis=1)
        cut = np.sin(6.7*x+offset).sum(axis=1)
        radius -= .021*np.abs(cut)+.063*np.exp(-4.3*cut**2)
        p = direction*np.maximum(.51, radius)[:, None]
        tri = p[mesh.indices]
        face = unit(np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]))
        smooth_n = normals(p, mesh.indices)
        n = .69*smooth_n[mesh.indices] + .31*face[:, None]
        n *= np.sign((n*tri).sum(axis=2))[:, :, None]
        return Shape(tri, np.arange(tri.size//3), unit(n), tri[:, :, :2], tri[:, :, 2])

    return rubble(ball(51, 31)), rubble(ball(14, 9))


def spin_belt():
    # Rotate the three basis vectors of the scaled bodies in world space.
    # Doing this after scaling keeps their silhouettes rigid. Cache the
    # constant Rodrigues coefficients for all further shutter samples.
    coefficients = None

    def tumble(frame, dynamic, base):
        nonlocal coefficients
        if coefficients is None:
            ids = np.flatnonzero(base[:, 5, 3] == 484)
            basis = base[ids, :3, :3]
            rng = np.random.default_rng(8143)
            axis = unit(rng.normal(size=(len(ids), 1, 3)).astype('f'))
            parallel = (axis*basis).sum(axis=2, keepdims=True)*axis
            rate = rng.uniform(.14, .877, size=(len(ids), 1, 1)).astype('f')
            coefficients = ids, rate, parallel, basis-parallel, np.cross(axis, basis)
        ids, rate, parallel, radial, tangent = coefficients
        phase = rate*frame.u
        dynamic[ids, :3, :3] = parallel + np.cos(phase)*radial + np.sin(phase)*tangent

    return tumble


def debris(s):
    """A rocky belt viewed from within, with gaps between the larger shards."""
    rng = np.random.default_rng(4137)
    for i in range(7):
        count = 413
        a = rng.uniform(-1.51, 1.13, count)
        r = rng.uniform(1.32, 2.87, count)
        x, z = np.sin(a)*r, np.cos(a)*r
        y = -.183*x + .026*z + rng.normal(0, .087, count)
        size = np.minimum(.019, .00049*(1+rng.pareto(1.13, count)))
        # Keep a narrow flight corridor through the tumbling fragments.
        clearance = np.abs(x+.468+.697*(z-1.29))
        size *= .13 + .87*np.clip((clearance-.087)/.119, 0, 1)
        shape = size[:, None] * rng.uniform(.47, 1.47, (count, 3))
        m = series(np.stack((x, y, z), axis=1), shape, 5*a)
        bare, chip = boulder(rng)
        large = size > .0061
        s.add(bare, m[large] @ X(i*1.75) @ Z(i*.47), ROCK)
        s.add(chip, m[~large] @ X(i*1.75) @ Z(i*.47), ROCK)
    s.events.append(spin_belt())


def stage(region):
    s = Scene()
    s.atlas = atlas(region)
    # The proxy carries the receiver's shadow into the geometry pass. The
    # resolve stage replaces its silhouette and normals by the analytic hit.
    s.add(ball(233, 117), I, GLOBE)
    if region == 'vesper':
        collector(s)
    elif region == 'ochre':
        debris(s)
    return s


def vesper():
    return stage('vesper')


def ice():
    return stage('ice')


def ochre():
    return stage('ochre')


def light(c, idx):
    c.type = float(idx)
    c.key = (3.17, 2.641, 1.91)
    c.sky = (.00074, .00147, .0037)
    c.horizon = (.014, .047, .09)
    c.fog = (0., 0., 0.)
    c.density = 0.
    c.stars = .77
    c.ambient = .36
    c.env = .17
    c.vignette = .89
    c.grit = .57
    c.bloom = .89
    c.contrast = 1.093
    c.shadow = (0., 0., 0., 1.31)
    c.penumbra = .009
    c.sun = (.439, .857, -.383)


def ascent(c, u):
    """Sunrise through orbital altitude in one take, split at the lyric.

    All rates continue across frame 6609. The camera accelerates outward,
    widening the composition as it clears the equatorial machinery.
    """
    c.shadow = (*CENTRE, .947)
    c.penumbra = .013
    c.aux[1:4] = HARBOUR
    c.aux[4] = BEACON
    # Give the reveal time to breathe without changing the speed of the
    # ground beneath the camera at the start of the pullback.
    u += 2.43*max(0., u)**2*(1.-u)**3
    ratio = 199/104
    t = 1.+u*ratio
    c.aux[5, 2] = .006*t
    start = v((-.019, -.026, 1.071))
    velocity = v((.056, -.064, .072))
    eye = start + velocity*t
    target = v((.012-.011*t, .15+.055*t, .987-.002*t))
    clear = smooth(0., .51, u)
    pivot = smooth(.47, 1.07, u)
    if u > 0:
        travel = (u-.13*(1.-exp(-u/.13)))/(1.-.13*(1.-exp(-1./.13)))
        eye += travel * (v((.50, .407, 3.82))-start-velocity*(1.+ratio))
        wide = v(((.19+.117*u)*(1.-.94*c.tall), .09+.113*u, 0.))
        target = mix(target, wide, smooth(0., .61, u))
        # Pass through the basin, then turn back to reveal the lit docks
        # and the full curvature of the crescent against the limb.
        bank = smooth(.27, 1.15, u)
        eye += bank*v((-2.103+.67*c.tall, -.73, -.37))
        target += bank*v((.263+.199*c.tall, -.09, 0.))
        if c.tall:
            # Stagger the harbour and the planet down the tall diagonal.
            eye += pivot*v((-.29, .57, .23))
            target += pivot*v((.23, -.163, 0.))
        else:
            reveal = smooth(.53, 1.21, u)
            eye += reveal*v((-1.14, .561, .099))
            target += reveal*v((.21, -.051, 0.))
    roll = mix(-11.7+9.3*t, 3., clear)
    fov = 45.7-4.1*t + (46.-45.7+4.1*(1.+ratio))*clear
    if c.tall:
        roll += 41.*pivot-44.*(1.-clear)
        fov += 27.+3.*pivot
    c.camera(eye, target, fov, roll, near=.007, far=27.)


def cities(c):
    light(c, 521)
    ascent(c, (c.u-1.)*104/199)


def globe(c):
    light(c, 522)
    ascent(c, c.u)


def procession(c):
    light(c, 523)
    u = c.u
    c.aux[4] = [-12.7, 5.33, -31., 6.91]
    c.aux[5, 2] = .013*u
    c.sun = (.617, .737, .269)
    eye = v((-.57-.53*u, .097+.26*u, 1.277+.22*u))
    target = eye + v((.017, .08, -1.))
    if c.tall:
        eye[1] += .123
        target = eye + v((-.241-.097*u, .026, -1.))
    c.camera(eye, target, 46.7+19.7*c.tall, 4.7-6.1*u, near=.017, far=97.)


def passage(c):
    light(c, 524)
    u = c.u
    c.aux[5, 2] = .026*u
    c.sun = (-.673, .189, -.728)
    c.shadow = (0., 0., 0., 2.47)
    c.stars = 1.19
    c.key = (4.17, 2.59, 1.51)
    pull = u + .623*u**4
    eye = v((-.47-.77*pull, .09+.206*pull, 1.29+1.105*pull))
    target = eye + v((-.397+.64*u + (-.113+.253*u)*c.tall + .15*u**3,
                      -.061-.041*u, -1.))
    c.camera(eye, target, 52.3-7.3*u+19.7*c.tall, -10.1+17.4*u, near=.004, far=91.)


BUILD = {'cities': vesper, 'globe': vesper, 'procession': ice, 'passage': ochre}
