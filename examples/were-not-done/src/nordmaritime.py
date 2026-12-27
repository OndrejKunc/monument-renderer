"""Shared kinematic response for the ship, the launch and the patrol cutter."""

from dataclasses import dataclass
from space import *
from scipy.ndimage import gaussian_filter1d
from nordwaves import heights


@dataclass(frozen=True)
class Vessel:
    epoch: float
    speed: float
    bow: float
    beam: float
    spectrum: float
    inertia: float
    trim: float
    lift: float
    heel: float
    x: float = 0.0
    z: float = 0.0
    hz: int = 76

    def track(self, c):
        return T(self.x, 0.0, self.z + self.speed * (c.t - self.epoch))

    @lru_cache(None)
    def observations(self):
        # The water footprint follows the ship. Sample the same spectrum as
        # the rendered mesh. Fit heave, pitch and roll over the displacement
        # volume rather than shaking the entire hull with every ripple.
        u = np.linspace(-0.941, 0.946, 19)
        wet = (1.0 - u * u) ** 0.691
        beam = self.beam * 0.936 * wet
        xi = np.r_[u * 0.0, beam, -beam]
        zi = np.tile(u * self.bow, 3)
        mass = np.outer([1.0, 0.61, 0.61], wet).ravel()
        stations = np.column_stack([xi, zi])
        A = np.c_[zi * 0.0 + 1.0, zi, xi]
        inverse = np.linalg.solve((A.T * mass) @ A, A.T * mass)
        times = np.arange(-2.01, 2.01, 1.0 / self.hz)
        path = np.column_stack([times * 0.0 + self.x, self.z + self.speed * times])
        h = np.stack(
            [heights(stations + p, self.epoch + t, self.spectrum) for p, t in zip(path, times)]
        )
        raw = h @ inverse.T

        def damp(x, ratio):
            return gaussian_filter1d(x, max(0.01, self.hz * self.inertia * ratio), axis=0)

        heave = damp(raw[:, 0], 1.0) + self.lift
        pitch = self.trim - np.arctan(damp(raw[:, 1], 1.164))
        roll = self.heel + np.arctan(0.589 * damp(raw[:, 2], 1.47))
        # Amplitude at the bow and its velocity drive transient spray.
        crest = damp(h[:, len(u) - 1], 0.46)
        immersion = crest - heave + pitch * self.bow * 0.941
        speed = np.gradient(immersion) * self.hz
        intensity = np.clip(0.917 + 0.314 * immersion + 0.066 * speed, 0.436, 1.411)
        return np.stack((heave, pitch, roll, crest, intensity), axis=-1)

    def state(self, t):
        table = self.observations()
        frame = np.clip((t - self.epoch + 2.01) * self.hz, 0.0, len(table) - 1.001)
        i = int(frame)
        return mix(table[i], table[i + 1], frame - i)

    def ride(self, t):
        y, pitch, roll, _, _ = self.state(t)
        z = self.z + (t - self.epoch) * self.speed
        return T(self.x, y, z) @ X(pitch) @ Z(roll)

    def wake(self, c, power=1.0):
        _, _, _, crest, intensity = self.state(c.t)
        c.aux[2] = [self.x, self.z + (c.t - self.epoch) * self.speed, self.bow, intensity * power]
        c.aux[3, 0] = crest


FRIGATES = tuple(
    Vessel(52.0, 8.15, 23.43, 5.3, 1.18, 0.296, 0.009, 0.071, -0.057, x, z)
    for x, z in [(0.0, 0.0), (-16.0, -138.0)]
)
LAUNCH = Vessel(103.142, 10.14, 3.56, 1.17, 0.889, 0.081, -0.034, -0.103, 0.0)
CUTTER = Vessel(104.88, 10.4, 13.07, 3.448, 1.17, 0.188, -0.019, 0.024, 0.0)
