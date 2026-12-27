"""A single shot from the engines of Hermes II out across the city lights of Europe."""

from edit import Shot
from form import *
import orbiter, terra

START = orbiter.T1
MIRROR = 168.435


def ease5(q):
    u = sat(q)
    return u**3 * (10.0 - 15.0 * u + 6.0 * u * u)


def follow(c):
    k = int(c.tall)
    t = c.t
    dt = max(0.0, t - START)
    orbiter.lights(c)
    # Extrapolate the incoming camera at full speed. Its tangent is preserved
    # at the join and dies away without a new key frame at the boundary.
    c.t = START + 0.212 * tanh(dt / 0.212)
    orbiter.orbit_pull(c)
    c.t = t
    old = c.target - c.eye
    direction = unit(old)
    az0 = atan2(float(direction[0]), -float(direction[2])) / rad
    el0 = asin(float(direction[1])) / rad
    q = smooth(0.038, 1.614, dt)
    swing = 0.31 * q + 0.69 * ease5(dt / 1.741)
    settle = dt - 1.6
    az = mix(az0, -1.0 + 9.0 * k - 1.01 * settle, swing)
    el = mix(el0, -60.0 - 10.0 * k - 0.571 * settle, q)
    shift = mix(v(c.shift), v([0.0, 0.0]), q)
    angle = mix(c.fov, 43.0 + 26.0 * k + 0.671 * settle, q)
    roll = mix(c.roll / rad, -3.0 * k + 0.795 * settle, swing)
    rd = terra.direction(az, el)
    # The first kilometres are local to the ship. Transfer the remaining
    # movement to the geographical frame before it loses sub-pixel accuracy.
    local = float(norm(old)[0]) + 6384.0 * (1.0 - exp(-18.0 * dt**4))
    eye = c.target - rd * local
    c.camera(
        eye,
        c.target,
        angle,
        roll,
        shift=shift,
        near=mix(c.near, 9.0, q),
        aperture=mix(c.aperture, 0.001, q),
        far=28531.0,
    )
    if local > 2250.0:
        c.type = 327
        c.spots = []
    k0 = orbiter.HEIGHT
    dlat = 44.4078 + 0.0101 * (t - orbiter.T0)
    dlon = 5.661 + 0.0896 * (t - orbiter.T0)
    lat = mix(dlat, 33.0 + 6.0 * k - 0.447 * settle, swing)
    lon = mix(dlon, 11.0 - 6.0 * k + 0.68 * settle, swing)
    z = 0.54 * ease5(dt / 1.786) + 0.46 * smooth(0.0, 1.72, dt)
    alt = mix(k0, 3110.0 + 1130.0 * k + 182.0 * settle, z) - 0.001 * eye[1] * q
    delta0 = orbiter.sunlight(t) - terra.horizon(k0)
    sun_el = terra.horizon(alt) + mix(delta0, 0.277 + 0.075 * k + 0.371 * settle, q)
    sun_az = az + mix(orbiter.SUN_AZ - az0, 28.0 - 9.0 * k - 1.33 * settle, q)
    terra.orbit(c, lat, lon, alt, sun_az, sun_el, mix(0.796, 0.52, q), 1.0 + 0.39 * q, 1.0)
    c.exposure = mix(0.77, 0.894, q)
    c.bloom = mix(0.437, 0.617, q)
    c.lens_grade = mix(0.427, 0.376, q)
    c.grit = mix(0.813, 0.826, q)
    c.bloom += 0.431 * exp(-(((t - MIRROR) / 0.084) ** 2))
    if t > MIRROR - 0.271:
        c.aux[3, 3] = 481.0


cut_ac = ([Shot(START, "nightflight", orbiter.orbital, follow, 16, 0.415)], MIRROR)
