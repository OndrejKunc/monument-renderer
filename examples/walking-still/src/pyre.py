"""Fuel for the lightning tree. Build the volume once in its local frame.

The heat comes from the actual surface area of the fluted trunk, boughs and
twigs. Hot gas is carried up through the crown. The sparse plume and the
heavier carbon each have their own transport distance and entrainment rate.
A 2-D sheet of horizontal slices fits Monument's existing atlas binding.
"""

import numpy as np
from scipy.ndimage import convolve1d, gaussian_filter

CELL = 0.04
NX, NZ, NY = 192, 144, 224
COLUMNS = 16
ORIGIN = np.array([-0.5 * NX, 0.0, -0.5 * NZ], np.float32) * CELL


def _ramp(lo, hi, x):
    u = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def _bark(mesh):
    a, b, c = mesh.data[mesh.indices, :3].transpose(1, 0, 2)
    cross = np.cross(b - a, c - a)
    area = np.linalg.norm(cross, axis=1) * 0.5
    p = (a + b + c) / 3.0
    x, y, z = p.T
    # Fiery intervals along the grain. The damp buttresses near the stream
    # resist ignition, while twigs at the perimeter burn in isolated knots.
    exposed = 0.51 + 0.29 * np.sin(4.4 * x + 1.6 * y - 3.1 * z) + 0.27 * np.cos(5.3 * y + 3.1 * z)
    exposed += 0.23 * np.sin(11.1 * x - 7.3 * y + 0.43 * np.sin(13.0 * z))
    hot = _ramp(0.041, 0.918, exposed)
    radius = np.sqrt(((x - 0.16) * 0.74) ** 2 + ((y - 3.26) * 0.65) ** 2 + (0.71 * z) ** 2)
    dry = _ramp(0.49, 1.97, y) * _ramp(2.44, 1.19, radius)
    bare = 0.75 * _ramp(1.13, 2.04, y)
    strength = dry * (0.42 + 0.58 * hot) + bare * hot * _ramp(2.8, 1.74, radius)
    fuel = area * strength
    keep = fuel > 1.0e-10
    return p[keep], fuel[keep]


def _plume(wood):
    positions, mass = _bark(wood)
    # Deposit surface area per voxel face, independent of tessellation.
    ix, iy, iz = np.floor((positions - ORIGIN) / CELL).astype(int).T
    shape = NY, NZ, NX
    cells = np.ravel_multi_index((iy, iz, ix), shape)
    src = np.bincount(cells, weights=mass / CELL**2, minlength=NY * NZ * NX)
    src = src.reshape(shape).astype("f")
    fuel = gaussian_filter(src, (1.02, 1.57, 1.57), mode="constant")
    np.clip(fuel, 0.0, 0.39, out=fuel)
    field = np.zeros((*shape, 4), "f")
    field[:, :, :, 0] = 1.0 - np.exp(-5.3 * fuel)

    # Carry the ignition time with the fuel so even a delicate strand
    # above a twig cannot light until the front reaches that twig.
    y, z, x = np.ogrid[:NY, :NZ, :NX]
    x = x * CELL + ORIGIN[0] - 0.22
    z = z * CELL + ORIGIN[2] - 0.26
    y = y * CELL - 3.465
    arrival = np.sqrt((0.438 * x) ** 2 + (0.417 * y) ** 2 + (0.51 * z) ** 2).astype("f")
    arrival += (
        0.12 + 0.072 * np.sin(4.71 * x - 3.81 * z) + 0.08 * np.cos(4.72 * z + y * 1.63)
    ) * np.minimum(1.0, arrival)
    wind = [np.array([0.22, 0.78], "f"), np.array([0.43, 0.57], "f")]

    def carry(plane, strength):
        # A first-order upwind flux, then radial diffusion. The soot
        # fans out more widely than the hot core as it gains altitude.
        side = [0.203, 0.304][strength]
        shift = wind[strength]
        kernel = np.array([side, 1.0 - 2.0 * side, side], "f")
        drift = convolve1d(plane, shift, axis=1, mode="constant")
        drift = convolve1d(drift, kernel, axis=1, mode="constant")
        return convolve1d(drift, kernel, axis=0, mode="constant")

    gas = np.zeros((NZ, NX, 2), "f")
    soot = np.zeros((NZ, NX), "f")
    for j in range(NY):
        gas = carry(gas, 0) * 0.914
        gas[:, :, 1] += gas[:, :, 0] * (CELL / 2.83)
        gas[:, :, 0] += fuel[j]
        gas[:, :, 1] += fuel[j] * arrival[j]
        soot = carry(soot, 1) * 0.976 + gas[:, :, 0] * 0.032
        field[j, :, :, 1] = 1.0 - np.exp(-1.21 * gas[:, :, 0])
        field[j, :, :, 2] = 1.0 - np.exp(-1.33 * soot)
        front = gas[:, :, 1] / np.maximum(0.000003, gas[:, :, 0])
        field[j, :, :, 3] = (
            np.where(gas[:, :, 0] > 0.0001, front, np.maximum(0.0, arrival[j])) * 0.4
        )
    return field, positions, mass


def kiln(wood, seed, count):
    """Return the tiled field and a set of fixed ember starting points."""
    volume, positions, mass = _plume(wood)
    tiles = volume.reshape(NY // COLUMNS, COLUMNS, NZ, NX, 4).transpose(0, 2, 1, 3, 4)
    atlas = tiles.reshape(NY // COLUMNS * NZ, COLUMNS * NX, 4)
    roots = positions[seed.choice(len(positions), size=count, p=mass / mass.sum())]
    return np.clip(atlas * 255.0 + 0.5, 0.0, 255.0).astype("uint8"), roots
