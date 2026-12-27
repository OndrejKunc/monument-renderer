"""Orbital lighting and the local frame used by the Earth pass.

The object at (0,0,0) is above lat, lon, height. +X east, +Y zenith,
-Z north. Scene units are metres, geodetic heights are kilometres above
a spherical Earth and angles passed to this module are in degrees.
"""

from math import cos, sin, radians, atan2, asin, hypot, sqrt, isfinite, degrees
import numpy as np

RADIUS = 6371.0


def install(scene):
    """Bind the geographic atlas to a foreground scene."""
    from terra_map import atlas

    scene.atlas = atlas()
    return scene


def direction(azimuth, elevation):
    """Unit local vector. Azimuth rotates clockwise from north via east."""
    a, e = radians(azimuth), radians(elevation)
    return np.array([sin(a) * cos(e), sin(e), -cos(a) * cos(e)], "f")


def orbit(
    c,
    lat=47.0,
    lon=12.0,
    height=405.0,
    sun_az=104.0,
    sun_el=-13.0,
    clouds=1.0,
    lights=1.0,
    stars=1.0,
):
    """Set up an orbital frame. sun_az=None keeps the rig's own c.sun.

    Height is that of the local origin, so the lens can orbit a ship with
    a normal-sized camera rig. Geographic effects use aux[4] and aux[5,:3].
    310–329 are orbital shot IDs. The other scene IDs never hint an orbit.
    """
    if not (-90.0 <= lat <= 90.0 and isfinite(lon) and 0.0 < height < 1.0e6):
        raise ValueError("Expected latitude within ±90°, longitude in degrees and height in km")
    if not (310 <= c.type < 330):
        c.type = 326
    c.geodetic = (radians(lat), radians((lon + 180.0) % 360.0 - 180.0), float(height))
    c.aux[4] = (*c.geodetic, 310.0)
    c.aux[5, :3] = (clouds, lights, stars)
    if sun_az is not None:
        c.sun = direction(sun_az, sun_el)
    c.density = c.dust = c.rays = 0.0
    return c


def target(c, lat, lon, alt=0.0):
    """A geodetic point relative to the rig's local origin, in metres."""
    phi0, theta0, h = c.geodetic
    d = radians(lon) - theta0
    phi = radians(lat)
    east = cos(phi) * sin(d)
    north = sin(phi) * cos(phi0) - cos(phi) * sin(phi0) * cos(d)
    # Half-angle form preserves height differences close to the camera.
    half_chord = sin(0.5 * (phi - phi0)) ** 2 + cos(phi0) * cos(phi) * sin(0.5 * d) ** 2
    r = RADIUS + alt
    return np.array([r * east, alt - h - 2.0 * r * half_chord, -r * north], "d") * 1000.0


def horizon(height):
    """Local elevation of the sea-level limb at a height in km."""
    if height < 0.0:
        raise ValueError("Height below mean sea level")
    return -degrees(atan2(sqrt(height * (2.0 * RADIUS + height)), RADIUS))
