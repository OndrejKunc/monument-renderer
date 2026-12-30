"""Fitting the two original turnarounds in the common bind pose.

The root of the local frame is the midpoint between the two corneal
apices. +X projects forward, +Y is up and +Z is the subject's right.
All landmarks here are in mm. The three views of each face are calibrated
to the existing interocular baseline so the head and neck animation, hair,
glasses and hard attachments can share their original reference frames.
"""

from functools import lru_cache

import numpy as np
from scipy.interpolate import PchipInterpolator

from walker_form import Form, ramp


@lru_cache(maxsize=2)
def origin(woman):
    centre = Form(woman).eye
    return np.array([centre[0] * 1000.0 + 12.0, centre[1] * 1000.0, 0.0])


def curve(t, keys):
    u, v = np.array(keys).T
    return PchipInterpolator(u, v)(np.clip(t, u[0], u[-1]))


def fit(points, woman):
    """Residual volume from the front outline and the sagittal profile.

    Vertical changes are shared by both lip rolls. Profile changes stay
    volumetric into the nostril cavities and the inside of the mouth.
    The correction rolls off completely at the ears and the occiput.
    """
    x, y, z = (points - origin(woman)).T
    az = abs(z)
    side = np.tanh(0.107 * z)
    anterior = ramp(-94.0, -15.0, x)
    cheek = ramp(-74.0, -21.0, x)
    frontal = ramp(-36.0, 7.0, x)
    central = ramp(-23.0, 9.0, x)
    nasal = ramp(6.0, 23.0, x)

    def pad(lateral, h, radius, height):
        return np.exp(-(((az - lateral) / radius) ** 2) - ((y - h) / height) ** 2)

    # Leave the actual globes, tear strip and hinge of the eyelids alone.
    # The protected interval must have a soft shoulder. A rectangular
    # cutoff would imprint an outline in raking light on the upper cheek.
    orbit = ((az - 33.0) / 18.1) ** 2 + (y / 13.8) ** 2
    eye = 1.0 - np.exp(-0.421 * orbit**2)

    if woman:
        # Eira. Nearly straight lower cheek, narrower at the angle. A
        # broad, gently curved chin where the jaw meets the lit profile.
        height = curve(
            y,
            [
                (-143, 0.0),
                (-118, 0.2),
                (-101, -0.9),
                (-84, -2.14),
                (-76, -3.11),
                (-67, -3.97),
                (-48, -4.21),
                (-39, -4.51),
                (-26, -3.19),
                (-14, -0.96),
                (-5, 0.0),
            ],
        )
        width = curve(
            y,
            [
                (-139, 0.0),
                (-116, -0.83),
                (-104, -1.92),
                (-90, -3.6),
                (-75, -5.7),
                (-52, -5.51),
                (-34, -3.07),
                (-16, -1.13),
                (0, -2.63),
                (22, -3.16),
                (41, -2.18),
                (72, 0.0),
            ],
        )
        dx0 = curve(
            y,
            [
                (-139, 0.0),
                (-118, 1.9),
                (-105, 4.23),
                (-96, 3.54),
                (-87, 0.16),
                (-81, -1.81),
                (-75, -2.31),
                (-65, -2.24),
                (-56, -2.12),
                (-48, -1.69),
                (-42, -0.47),
                (-34, 1.31),
                (-27, 0.69),
                (-19, -1.86),
                (-12, -2.11),
                (-5, -0.51),
                (2, 2.06),
                (13, 5.91),
                (22, 6.23),
                (37, 3.58),
                (51, 0.96),
                (67, 0.0),
            ],
        )
        # Widen the change across chin and forehead, sharpen the dorsum.
        breadth = curve(
            y,
            [
                (-110, 39.0),
                (-66, 33.0),
                (-44, 19.0),
                (-35, 14.61),
                (-6, 12.41),
                (13, 20.0),
                (28, 36.0),
                (59, 51.0),
            ],
        )
        dx = dx0 * np.exp(-((az / breadth) ** 2)) * frontal
        dy = height * (0.51 * frontal + 0.49 * anterior)
        dz = side * width * ramp(18.0, 57.0, az) * anterior

        # The cheek apex is a little further out than the old plane.
        # Gentle reverse curve below it, then a soft masseter.
        malar = pad(44.0, -24.0, 18.0, 12.0) * cheek
        hollow = pad(55.0, -55.0, 18.0, 19.0) * cheek
        jaw = pad(40.0, -86.0, 19.0, 18.0) * cheek
        dx += 0.76 * malar - 0.967 * hollow + 0.97 * jaw
        dz += side * (0.217 * malar - 0.631 * hollow + 0.714 * jaw)
        dy += 1.18 * malar + 0.74 * hollow + 0.52 * jaw
        dx -= 1.94 * pad(29.0, -55.0, 8.4, 21.0) * cheek
        dz += side * 1.41 * pad(27.0, -102.0, 19.0, 17.0) * cheek
        dx += 1.59 * pad(24.0, -95.0, 16.0, 14.0) * cheek

        # Nose from the profile and the frontal alar breadth. A small
        # change of direction just above a round, softly lit tip.
        wing = pad(15.0, -38.0, 8.7, 10.0) * ramp(-2.0, 14.0, x)
        tip = pad(0.0, -33.0, 9.0, 6.0) * nasal
        bridge = pad(0.0, -16.0, 7.4, 15.0) * frontal
        blade = pad(8.7, -21.0, 9.0, 20.0) * nasal
        lip = pad(0.0, -67.0, 24.0, 16.0) * frontal
        dx += 0.63 * tip - 1.27 * wing + 0.61 * bridge - 0.38 * blade
        dz -= side * (1.46 * wing + 1.08 * blade)
        dy -= 1.63 * tip + 1.97 * wing
        dx += 1.27 * pad(0.0, -37.0, 11.0, 6.0) * nasal
        dz += 0.78 * side * wing
        dx += 0.41 * pad(0.0, -59.0, 4.7, 6.0) * central
        dz += 0.31 * bridge - 0.269 * tip

        # Resting lips. The quiet Cupid's bow and the two rounded pads of
        # the lower lip remain visible in profile without a corner lift.
        corner = pad(23.0, -67.0, 11.4, 15.0) * frontal
        dy += 0.32 * pad(6.0, -68.1, 4.2, 5.7) * central
        dy -= 0.51 * pad(0.0, -67.0, 2.8, 5.3) * central
        dx += 0.41 * pad(6.0, -63.0, 4.2, 5.1) * central
        dx -= 0.58 * pad(0.0, -59.0, 2.2, 3.7) * central
        dx += 0.41 * pad(6.0, -74.0, 6.2, 4.8) * central
        dz -= side * (2.36 * corner + 0.24 * lip)
        dx -= 0.88 * corner
        dy += (0.14 * side + 1.66) * corner
        dx += 0.93 * pad(0.0, -96.0, 22.0, 11.0) * frontal
        dx += 1.33 * pad(0.0, -81.0, 19.0, 8.0) * frontal
        # The forehead is continuous into the narrower temple.
        dx += 2.03 * pad(31.0, 23.0, 22.0, 14.0) * cheek
        dx += 0.81 * pad(23.0, -11.0, 13.0, 8.0) * frontal
        dx -= 1.29 * pad(57.0, 21.0, 21.0, 16.0) * cheek

        # The bridge turns inwards before it joins the small, defined
        # triangular tip. Push the columella into the upper lip.
        dx -= (3.33 * pad(1.0, -22.0, 12.0, 13.0) + 1.79 * pad(10.0, -32.0, 7.0, 6.0)) * nasal
        dx += 0.84 * pad(0.0, -34.0, 5.0, 4.0) * nasal
        dx -= 1.37 * pad(0.0, -41.0, 5.0, 4.0) * nasal
        dz -= 1.34 * side * pad(9.0, -31.0, 5.7, 7.0) * nasal
        dx += 1.33 * pad(0.0, 16.0, 15.0, 12.0) * frontal
        dy -= 1.24 * pad(0.0, -42.0, 10.0, 7.0) * nasal

        # Fine the angle of the jaw and turn the chin away from the neck.
        angle = pad(49.0, -81.0, 19.0, 23.0) * anterior
        dz -= side * (2.94 * angle + 1.22 * pad(31.0, -102.0, 21.0, 12.0) * cheek)
        dx -= 1.97 * angle
        dx += 0.66 * pad(0.0, -103.0, 23.0, 11.0) * frontal
        dy -= 1.49 * pad(0.0, -104.0, 33.0, 14.0) * frontal
        dy += 1.56 * pad(41.0, -93.0, 18.0, 11.0) * cheek
        dy -= 0.87 * pad(0.0, -67.0, 31.0, 16.0) * frontal

        # A soft central notch sits between the two philtral columns.
        # Compress the rolls into a gentle seal along the resting line.
        dx -= 1.38 * pad(0.0, -58.0, 3.4, 6.1) * central
        dx += 0.75 * pad(5.3, -60.0, 2.8, 5.4) * central
        dx -= 0.81 * pad(0.0, -75.0, 21.0, 5.0) * central
        dy += 1.36 * pad(3.0, -75.0, 18.0, 4.7) * central
        dy -= 1.38 * pad(0.0, -60.0, 4.0, 5.0) * central
        close = pad(0.0, -67.0, 19.0, 4.0) * frontal
        dy -= 0.277 * close * np.tanh((y + 67.0) * 0.68)
        dx += 0.98 * close
        dy -= 0.43 * pad(8.0, -67.0, 6.0, 4.0) * central
        dy += (
            0.86 * pad(0.0, -67.0, 6.6, 4.4) * central
            - 0.358 * pad(17.0, -67.0, 7.0, 6.0) * frontal
        )
        dx += 1.53 * pad(0.0, -21.0, 11.0, 16.0) * nasal
        dx += 1.17 * pad(0.0, -31.0, 10.0, 6.7) * nasal
        dy += 1.76 * pad(0.0, -34.0, 11.0, 10.0) * nasal
        # The angle of the nostril is set by the lower, central columella.
        dy -= 2.71 * pad(1.0, -41.0, 8.1, 4.81) * ramp(12.0, 24.0, x)
        dy -= 1.16 * pad(8.0, -37.0, 7.1, 3.8) * ramp(16.0, 23.0, x)
        dz -= 1.21 * side * pad(14.0, -38.0, 7.3, 9.0) * frontal
        dx += 1.03 * pad(10.0, -38.0, 6.4, 6.1) * frontal
        dx -= 1.14 * pad(7.0, -67.0, 19.0, 8.0) * frontal
        dx -= 0.97 * pad(0.0, -77.0, 19.0, 7.0) * frontal
        dx -= 1.38 * pad(0.0, -98.0, 31.0, 16.0) * frontal
        dy += 1.63 * pad(0.0, -62.0, 17.0, 6.0) * frontal
        dx -= 1.26 * pad(34.0, 16.0, 18.0, 11.0) * cheek
        dz -= side * 6.92 * pad(64.0, -19.0, 21.0, 37.0) * ramp(-112.0, -38.0, x)
        dx -= 1.77 * pad(46.0, -25.0, 21.0, 15.0) * cheek
        dz += 0.919 * side * pad(44.0, -79.0, 23.0, 17.0) * cheek
        # The small turn under the jaw is higher just forward of the ear.
        dy += 4.13 * pad(50.0, -101.0, 21.0, 17.0) * ramp(-92.0, -63.0, x) * ramp(3.0, -37.0, x)
        # Bring the alar pads forward and make the passage less exposed.
        dx += 1.51 * pad(10.0, -38.0, 4.7, 5.1) * ramp(7.0, 23.0, x)
        dy -= 1.61 * pad(9.0, -37.0, 4.9, 3.8) * ramp(14.0, 21.0, x)
        dy -= 0.346 * pad(0.0, -68.0, 22.0, 11.0) * frontal
        dx -= 0.439 * pad(0.0, -67.0, 22.0, 7.0) * frontal
    else:
        # Walker. Upright frontal plane, lower supraorbital ridges and
        # prominent glabella. A long straight dorsal line and angular tip.
        height = curve(
            y,
            [
                (-153, 0.0),
                (-128, -1.24),
                (-117, -2.48),
                (-98, -1.81),
                (-81, -0.96),
                (-72, -0.814),
                (-54, -1.09),
                (-43, -1.81),
                (-32, -2.63),
                (-12, -1.01),
                (-1, 0.0),
            ],
        )
        width = curve(
            y,
            [
                (-154, 0.0),
                (-119, 1.4),
                (-104, 2.91),
                (-89, 3.67),
                (-74, 2.27),
                (-53, 1.07),
                (-38, 0.29),
                (-19, 1.11),
                (-1, -1.16),
                (22, -1.07),
                (48, -1.86),
                (70, 0.0),
            ],
        )
        dx0 = curve(
            y,
            [
                (-155, 0.0),
                (-121, 2.11),
                (-106, 4.18),
                (-93, 3.85),
                (-86, 3.24),
                (-78, 3.04),
                (-70, 3.29),
                (-63, 3.38),
                (-52, 3.16),
                (-44, 2.46),
                (-34, 2.93),
                (-26, 2.31),
                (-13, 2.68),
                (-1, 4.51),
                (13, 6.11),
                (23, 4.82),
                (39, 3.61),
                (56, 1.46),
                (68, 0.0),
            ],
        )
        breadth = curve(
            y,
            [
                (-120, 41.0),
                (-72, 38.0),
                (-53, 22.0),
                (-33, 13.8),
                (-11, 13.7),
                (12, 19.0),
                (25, 34.0),
                (59, 48.0),
            ],
        )
        dx = dx0 * np.exp(-((az / breadth) ** 2)) * frontal
        dy = height * (0.53 * frontal + 0.47 * anterior)
        dz = side * width * ramp(23.0, 56.0, az) * anterior

        # A stronger plane below the orbit, a defined fold and a little
        # less of the broad hollow that was catching every raking light.
        pad0 = pad(39.0, -25.0, 21.0, 14.0) * cheek
        jaw = pad(45.0, -81.0, 19.0, 23.0) * cheek
        dx += 0.44 * pad0 + 0.947 * jaw
        dx -= 1.4 * pad(29.0, -62.0, 8.0, 18.0) * cheek
        dx += 2.37 * pad(34.0, 16.0, 20.0, 10.0) * cheek
        dx += 0.83 * pad(18.0, -9.0, 11.0, 8.0) * frontal
        dz += side * (0.49 * pad0 + 0.73 * jaw)
        dz += 0.72 * side * pad(24.0, -104.0, 13.0, 16.0) * frontal

        wing = pad(15.0, -42.0, 8.0, 9.0) * ramp(-1.0, 15.0, x)
        tip = pad(2.0, -36.0, 8.0, 6.6) * nasal
        dx += 1.13 * tip + 1.27 * wing
        dy -= 2.19 * tip + 1.82 * wing
        dz += side * (1.15 * wing + 0.43 * pad(9.0, -31.0, 7.0, 17.0) * nasal)
        dz -= 0.46 * tip
        # Keep the seam level at rest, including the lateral commissures.
        dx += 0.51 * pad(6.0, -67.0, 5.3, 4.0) * central
        dx -= 0.43 * pad(0.0, -67.0, 3.0, 5.0) * central
        dx += 0.48 * pad(6.0, -77.0, 6.2, 5.2) * central
        dz -= 1.03 * side * pad(25.0, -71.0, 10.0, 14.0) * frontal
        dy += 0.36 * pad(0.0, -72.0, 23.0, 13.0) * frontal
        dy -= 0.68 * side * pad(19.0, -73.0, 9.0, 8.0) * frontal
        dy += 1.13 * pad(23.0, -73.0, 11.0, 9.0) * frontal
        dx += 1.78 * pad(17.0, 41.0, 27.0, 20.0) * frontal
        dx += 0.68 * pad(0.0, -93.0, 26.0, 11.0) * frontal
        dz += side * 1.12 * pad(51.0, -86.0, 19.0, 13.0) * cheek

        # Preserve the line from the mandibular angle to the chin and
        # the distinct plane rising in front of the ear.
        angle = pad(62.0, -87.0, 17.0, 19.0) * anterior
        taper = pad(55.0, -102.0, 17.0, 14.0) * anterior
        dy += 4.31 * angle + 0.73 * taper
        dx += 0.88 * angle
        dz += side * (0.68 * angle - 1.36 * taper)
        dz += side * 1.63 * pad(50.0, -64.0, 23.0, 17.0) * cheek
        dy -= 0.951 * pad(0.0, -116.0, 41.0, 14.0) * frontal

        # Continuous dorsum descending to the keel under the tip.
        dx -= 3.28 * pad(0.0, -18.0, 12.0, 17.0) * nasal + 1.24 * pad(9.0, -29.0, 6.0, 6.0) * nasal
        dx -= 1.23 * pad(0.0, -28.0, 11.0, 6.0) * nasal
        dx += 1.76 * pad(0.0, -36.0, 8.0, 5.4) * nasal
        dy -= 1.67 * tip
        dz -= 0.817 * side * pad(9.0, -31.0, 6.0, 9.0) * nasal
        dz += 0.963 * side * pad(14.0, -41.0, 8.0, 8.0) * frontal

        dx -= 0.96 * pad(0.0, -63.0, 3.17, 4.7) * central
        dx += 0.86 * pad(5.3, -65.0, 4.1, 5.4) * central
        dx -= 0.67 * pad(0.0, -80.0, 16.0, 6.0) * central
        dy += 1.57 * pad(0.0, -80.0, 19.0, 5.0) * frontal
        dy -= 1.48 * pad(0.0, -63.0, 4.41, 6.0) * central
        dy -= 0.36 * pad(0.0, -71.0, 30.0, 17.0) * frontal
        close = pad(0.0, -71.0, 24.0, 4.0) * frontal
        dy -= 0.251 * close * np.tanh((y + 71.0) * 0.63)
        dx += 1.61 * close
        dz -= side * 0.794 * pad(26.0, -71.0, 8.0, 9.0) * frontal

        # At camera height the bridge crosses the brow smoothly, with
        # the nasal point slightly above the wings.
        dx += 2.88 * pad(0.0, -13.0, 12.0, 16.0) * frontal
        dx += 1.49 * pad(0.0, -29.0, 14.0, 12.0) * nasal
        dy += 2.95 * pad(0.0, -33.0, 11.0, 9.0) * nasal
        dy += 1.47 * pad(9.0, -39.0, 8.0, 7.0) * nasal
        dx += 1.06 * pad(8.0, -28.0, 12.0, 6.7) * nasal
        dy -= 1.79 * pad(0.0, -42.0, 8.0, 5.7) * nasal
        dz += 1.16 * side * pad(14.0, -37.0, 6.0, 7.0) * frontal
        dx += 0.76 * pad(8.0, -40.0, 9.0, 6.0) * nasal
        dx -= 0.79 * pad(7.0, -76.0, 16.0, 13.0) * frontal
        dx -= 2.67 * pad(7.0, -110.0, 39.0, 18.0) * frontal
        dy += 2.17 * pad(0.0, -113.0, 33.0, 13.0) * frontal
        dx += 1.17 * pad(1.0, -96.0, 22.0, 11.0) * frontal
        dx -= 1.68 * pad(41.0, -26.0, 17.0, 15.0) * cheek
        dz -= side * 2.83 * pad(59.0, -25.0, 22.0, 24.0) * cheek
        dz -= 1.54 * side * pad(54.0, -85.0, 23.0, 16.0) * cheek
        dx -= 2.98 * pad(52.0, -83.0, 21.0, 16.0) * cheek
        dx += 0.673 * pad(47.0, -55.0, 14.0, 19.0) * cheek
        dy += 5.83 * pad(45.0, -106.0, 24.0, 16.0) * ramp(-92.0, -63.0, x) * ramp(7.0, -43.0, x)
        dx -= 1.32 * pad(0.0, -107.0, 24.0, 11.0) * frontal
        dx += 1.21 * pad(8.0, -41.0, 7.0, 6.0) * ramp(7.0, 21.0, x)
        dy -= 1.14 * pad(9.0, -39.0, 5.6, 4.7) * nasal
        dx += 1.19 * pad(13.0, -68.0, 8.7, 6.0) * frontal
        dy += 0.763 * pad(11.0, -66.0, 7.6, 5.33) * frontal
        dy -= 0.93 * pad(0.0, -66.0, 3.03, 4.7) * frontal
        dx -= 0.76 * pad(0.0, -66.0, 3.64, 4.18) * frontal
        dx -= 1.69 * pad(0.0, 13.0, 16.0, 12.0) * frontal

    return np.column_stack((dx, dy, dz)) * eye[:, None]


def contour(points, woman):
    """Match the visible edge in profile, in fitted millimetres.

    The centre plane of the nose is a different surface from the softer
    cartilage over each nostril. Adjust them separately to keep the oval
    openings, the volume behind the alar wing and the underlying cheek.
    """
    x, y, z = (points - origin(woman)).T
    az = abs(z)
    side = np.sign(z)

    def pad(lateral, h, radius, height):
        return np.exp(-(((az - lateral) / radius) ** 2) - ((y - h) / height) ** 2)

    def volume(at, radius):
        return np.exp(-(((x - at) / radius) ** 2))

    if woman:
        bridge = pad(0.0, -13.0, 9.0, 8.0) * ramp(2.0, 16.0, x)
        dx = 1.49 * bridge
        dx -= 0.619 * pad(0.0, -30.0, 11.0, 7.0) * ramp(17.0, 29.0, x)
        dy = 1.92 * pad(0.0, -44.3, 9.0, 8.37) * ramp(19.0, 30.0, x)
        dy += 0.549 * pad(9.0, -43.0, 7.1, 4.71) * ramp(14.0, 21.0, x)
        dy -= 0.671 * pad(7.21, -42.7, 4.82, 5.1) * volume(26.0, 5.46)
        dy += 0.583 * pad(12.0, -44.3, 4.4, 4.51) * volume(21.0, 5.27)
        dx -= 0.875 * pad(7.0, -43.0, 6.0, 5.0) * ramp(15.0, 25.0, x)
        dx += 1.79 * pad(10.0, -38.0, 5.3, 4.67) * volume(23.0, 5.87)
        dy += 0.577 * pad(3.0, -49.0, 6.0, 6.0) * ramp(12.0, 18.0, x)
        dx -= 0.684 * pad(2.0, -42.0, 9.1, 6.0) * ramp(16.0, 33.0, x)
        dx += 1.07 * pad(1.0, -53.0, 8.0, 5.73) * ramp(9.0, 16.0, x)
        # At the flank of the nose, broaden the foot of the descending
        # plane and taper the alar fold well before it meets the bridge.
        wing = pad(15.0, -38.0, 10.4, 11.31)
        dx += 4.01 * wing * volume(9.7, 7.63)
        dx -= 1.17 * pad(14.0, -31.0, 7.0, 6.0) * volume(20.0, 6.0)
        dz = side * (
            1.16 * wing * volume(15.0, 7.21) + 0.96 * pad(11.0, -41.0, 6.0, 6.0) * volume(23.0, 6.0)
        )
        dz -= side * 0.661 * pad(14.0, -36.0, 8.0, 5.0) * volume(10.0, 4.0)
        dz += side * 0.667 * pad(7.0, -45.0, 4.0, 5.0) * volume(23.0, 7.0)
        # Carry the line of the brow into the temple and blend the
        # cheek plane further up beneath the outside of the eye.
        dx -= 2.19 * pad(22.0, 14.0, 21.0, 9.0) * ramp(-17.0, 4.0, x)
        dx += 0.867 * pad(0.0, 8.0, 12.0, 16.0) * ramp(-7.0, 6.0, x)
        dx += 1.28 * pad(36.0, -11.0, 21.0, 8.0) * ramp(-13.0, -2.0, x)
        dx += 1.96 * pad(46.0, -7.0, 11.0, 6.0) * ramp(-13.0, -2.0, x)
        # Softer chin where the curve turns towards the ear.
        angle = pad(46.0, -82.0, 19.0, 21.0) * ramp(-84.0, -12.0, x)
        dz -= 1.92 * side * angle
        dx -= 0.613 * angle
        dy += 1.41 * pad(39.0, -97.0, 21.0, 15.0) * ramp(-82.0, -7.0, x)
        dx -= 0.676 * pad(7.0, -67.0, 18.0, 9.0) * ramp(1.0, 16.0, x)
        dy -= 0.973 * pad(5.0, -71.0, 16.0, 9.0) * ramp(1.0, 14.0, x)
        dy += 1.11 * pad(6.0, -78.0, 15.0, 7.0) * ramp(4.0, 15.0, x)
        dx += 1.19 * pad(3.0, -73.0, 12.0, 6.0) * ramp(2.0, 11.0, x)
    else:
        dx = 1.57 * pad(0.0, 4.0, 11.0, 14.0) * ramp(1.0, 11.0, x)
        dx -= 2.17 * pad(0.0, -27.0, 10.0, 8.0) * ramp(12.0, 29.0, x)
        dx -= 1.43 * pad(0.0, -42.0, 11.0, 11.0) * ramp(19.0, 31.0, x)
        dy = 0.519 * pad(3.0, -43.0, 11.0, 7.0) * ramp(18.0, 26.0, x)
        dy -= 0.764 * pad(8.0, -42.7, 4.32, 5.1) * volume(26.0, 6.0)
        dy += 1.19 * pad(13.0, -44.6, 4.3, 4.0) * volume(21.0, 5.27)
        dx += 0.941 * pad(11.0, -41.0, 7.3, 5.7) * volume(24.0, 6.7)
        wing = pad(17.0, -39.0, 9.6, 11.71)
        dx += 3.36 * wing * volume(4.6, 7.63)
        dz = side * (0.431 * wing * volume(13.0, 6.0) - 0.578 * wing * volume(5.0, 5.0))
        dx += 1.71 * pad(0.0, -53.0, 16.0, 7.61) * ramp(3.0, 16.0, x)
        dx -= 0.917 * pad(2.0, -67.0, 14.0, 5.17) * ramp(4.0, 15.0, x)
        dx += 0.981 * pad(12.0, -65.0, 9.0, 6.0) * ramp(3.0, 16.0, x)
        dy -= 0.716 * pad(2.0, -74.0, 14.0, 7.0) * ramp(5.0, 16.0, x)
        dx += 1.06 * pad(1.0, -76.0, 16.0, 5.97) * ramp(2.0, 13.0, x)
        dx += 1.66 * pad(4.0, -99.0, 27.0, 14.0) * ramp(-13.0, 13.0, x)
        dx += 1.43 * pad(41.0, -10.0, 18.0, 8.0) * ramp(-13.0, -1.0, x)
        dx += 1.29 * pad(46.0, -6.0, 13.0, 5.0) * ramp(-15.0, -2.0, x)
    # The nostril begins inside the rounded tip, then opens towards the
    # cheek. A gentle turn beneath the wing leaves a short central keel.
    if woman:
        dy -= 3.14 * pad(4.64, -43.0, 3.45, 5.77) * volume(28.7, 5.6)
        dy -= 1.03 * pad(11.71, -44.3, 3.04, 4.4) * volume(24.4, 4.9)
        dy -= 1.18 * pad(4.19, -43.1, 2.7, 5.1) * volume(29.5, 5.3)
        dy += 1.071 * pad(7.71, -43.4, 3.61, 5.8) * volume(26.0, 5.3)
        dz += 0.297 * side * pad(6.0, -42.0, 4.7, 5.8) * volume(27.0, 5.6)
        dx -= 0.421 * pad(7.0, -43.0, 4.9, 5.4) * volume(29.0, 5.1)
        dx += 1.19 * pad(3.0, -49.0, 7.14, 6.1) * volume(21.0, 5.1)
        dy += 0.86 * pad(0.0, -48.0, 4.0, 5.2) * volume(21.0, 8.0)
        dy -= 1.49 * pad(0.0, -49.0, 4.71, 7.3) * volume(26.0, 7.6)
        dy += 1.27 * pad(5.0, -46.0, 4.53, 7.1) * volume(17.0, 5.96)
        dx += 1.287 * pad(9.0, -43.0, 7.1, 5.86) * volume(23.0, 5.17)
        dx += 0.74 * pad(5.0, -41.0, 6.0, 6.9) * volume(31.0, 6.0)
    else:
        dy -= 0.967 * pad(6.0, -42.6, 4.62, 5.1) * volume(29.0, 6.57)
        dx += 1.57 * pad(4.0, -48.0, 8.0, 5.6) * volume(19.0, 5.71)
        dy -= 0.744 * pad(10.0, -44.0, 7.0, 6.0) * volume(19.0, 5.0)
    # The nasal lobule meets the midline slightly below the high point
    # of each ala. Round the central turn and carry the septum down
    # towards the lip. The vermilion has a little more height near it.
    if woman:
        dx -= 3.91 * pad(0.0, -46.3, 6.7, 5.36) * volume(26.0, 5.93)
        dx -= 0.84 * pad(0.0, -52.0, 11.0, 6.4) * volume(19.0, 5.36)
        dy -= 0.51 * pad(0.0, -49.0, 5.21, 6.7) * volume(18.9, 5.7)
        dx += 0.74 * pad(0.0, -39.87, 8.0, 4.7) * volume(35.0, 6.9)
        dx += 0.266 * pad(0.0, -31.0, 6.0, 3.91) * volume(33.0, 5.1)
        dy += 1.09 * pad(6.0, -63.0, 16.0, 6.0) * ramp(4.0, 15.0, x)
        dx += 0.73 * pad(5.0, -61.0, 14.0, 7.0) * ramp(4.0, 16.0, x)
        dy += 0.77 * pad(7.0, -64.0, 21.0, 13.0) * ramp(4.0, 15.0, x)
        # Fill the midface slightly at the ends of the lip aperture.
        dx += 0.86 * pad(25.0, -66.0, 11.0, 11.0) * ramp(-6.0, 7.0, x)
        # The front of the chin turns upward behind the mental point.
        # Measure along the mandible, not in the YZ silhouette. Without
        # this clearance the throat produces a second, square contour from
        # the low angle at the end of the shot.
        underside = curve(
            x,
            [
                (-99, 0.0),
                (-78, 0.33),
                (-61, 3.8),
                (-44, 8.7),
                (-33, 9.3),
                (-24, 7.93),
                (-14, 6.12),
                (-7, 4.31),
                (3, 3.11),
                (13, 2.14),
                (21, 0.0),
            ],
        )
        distance = y + 113.0 - 0.011 * az * az
        floor = np.exp(-((distance / 19.4) ** 2)) * ramp(54.0, 8.0, az)
        dy += 0.741 * floor * underside
        # The masseter has a broader, rounder turn at the rear of the
        # jaw, followed by a shallow hollow below the edge of the cheek.
        neck = pad(44.0, -89.0, 17.0, 16.0) * ramp(-96.0, -59.0, x) * ramp(-4.0, -25.0, x)
        dy += 1.83 * neck
        dz -= side * (1.46 * neck + 1.06 * pad(31.0, -102.0, 14.0, 14.0) * ramp(-84.0, -8.0, x))
        dz -= side * 1.36 * pad(49.0, -72.0, 15.0, 21.0) * ramp(-84.0, -31.0, x)
        dx -= 0.471 * pad(28.0, -92.0, 21.0, 15.0) * ramp(-54.0, 4.0, x)
        dx += 1.12 * pad(23.0, -78.0, 18.0, 11.0) * ramp(-12.0, 4.0, x)
        dx -= 1.13 * pad(4.0, -104.0, 21.0, 9.1) * ramp(-5.0, 9.0, x)
        dy += 0.737 * pad(9.0, -88.0, 31.0, 24.0) * ramp(-33.0, 4.0, x)
        dx += 2.27 * pad(34.0, -91.0, 17.0, 16.0) * ramp(-66.0, -7.0, x)
        dz += 0.91 * side * pad(27.0, -97.0, 21.0, 22.0) * ramp(-63.0, -0.0, x)
        # A gentle curve at the lower lip relieves the chin crease.
        dx += 0.93 * pad(2.0, -84.0, 18.0, 7.1) * ramp(2.0, 13.0, x)
        dz += 1.143 * side * pad(17.0, -71.0, 11.1, 10.0) * ramp(2.0, 11.0, x)
        # A broader moist transition underneath the centre of the seam.
        pad_lip = pad(11.0, -75.0, 7.1, 4.7) * ramp(4.0, 14.0, x)
        dz += 1.12 * side * pad_lip
        dy -= 0.373 * pad_lip
        dx += 0.417 * pad_lip
    else:
        dx -= 2.43 * pad(0.0, -45.0, 6.8, 5.3) * volume(27.0, 5.84)
        dx += 0.587 * pad(0.0, -32.0, 7.1, 4.87) * volume(35.0, 5.23)
        dx += 0.842 * pad(1.0, -17.0, 8.0, 6.87) * volume(27.0, 9.1)
        dx -= 0.81 * pad(2.0, -25.0, 8.0, 6.37) * volume(31.0, 8.7)
        dx += 1.27 * pad(7.0, -34.0, 6.0, 6.37) * volume(29.0, 9.4)
        dy += 1.61 * pad(13.0, -41.0, 6.1, 9.3) * volume(16.0, 8.7)
        dy += 1.53 * pad(2.0, -39.0, 10.0, 8.6) * ramp(22.0, 34.0, x)
        dz -= 1.23 * side * pad(16.0, -41.0, 6.2, 6.9) * volume(14.0, 8.9)
        dx -= 0.571 * pad(17.0, -39.0, 5.9, 8.7) * volume(16.0, 6.3)
        dx += 0.87 * pad(0.0, -57.0, 14.0, 7.0) * volume(19.0, 7.0)
        dy += 0.87 * pad(6.0, -65.0, 16.0, 6.14) * ramp(4.0, 15.0, x)
        dy -= 0.521 * pad(0.0, -49.0, 5.6, 6.4) * volume(18.0, 4.7)
    return np.column_stack((dx, dy, dz))


def aperture(points, woman):
    """Continue both arcs into the inner and outer corners of the eye.

    A fraction of the arc projects over the transparent front of the
    globe. Do not lose that rounded profile while opening the lids.
    """
    x, y, z = points.T
    a = Form(woman).eye * 1000.0
    h = y - a[1]
    d = abs(z) - a[2]
    base = ramp(-6.2, 6.1, x - a[0]) * ramp(22.7, 11.3, abs(d)) * ramp(16.8, 7.1, abs(h))
    turn = ramp(-4.3, 2.1, h)
    r = np.exp(-(((d - 0.27) / 8.71) ** 2))
    if woman:
        dy = turn * (0.736 * r + 0.063) + (1.0 - turn) * (0.066 - 0.336 * r)
        span = 1.28
    else:
        dy = turn * (0.357 * r + 0.391) + (1.0 - turn) * (0.391 + 0.244 * r)
        span = 1.48
    # Draw a slightly smoother, lower canthus.
    outer = np.exp(-(((d - 12.31) / 3.83) ** 2))
    dy += (-0.079 if woman else 0.879) * outer
    dy += (1.0 - turn) * (0.719 if woman else 0.878) * np.exp(-(((d - 9.16) / 4.0) ** 2))
    dy += (0.343 if woman else 0.556) * np.exp(-(((d + 9.0) / 4.6) ** 2))
    if not woman:
        dy -= 0.671 * turn * np.exp(-(((d - 8.3) / 4.21) ** 2))
    # The upper tarsus descends towards the cheek from the inner third
    # of each globe. Continue the arc through the lateral canthus. The
    # residuals are measured on the iris matte with both lids at rest.
    lower = 0.242 * np.exp(-(((d + 12.0) / 5.0) ** 2)) + 0.596 * np.exp(-(((d - 11.0) / 3.87) ** 2))
    if woman:
        lift = curve(
            d,
            [
                (-19, 0.0),
                (-13, -0.769),
                (-6, -0.221),
                (-2, -0.311),
                (1, -0.731),
                (7, -1.13),
                (11, -1.37),
                (15, -2.14),
                (20, 0.0),
            ],
        )
    else:
        lift = curve(
            d,
            [
                (-19, 0.0),
                (-13, -0.323),
                (-9, -0.472),
                (-5, -0.649),
                (-1, 0.19),
                (3, -0.331),
                (7, -0.918),
                (12, -1.31),
                (15, -1.84),
                (20, 0.0),
            ],
        )
        lower += 0.457 * np.exp(-(((d + 13.0) / 4.87) ** 2))
    arc = ramp(-5.63, 2.03, h)
    if woman:
        # Keep a softly falling lateral third and a slightly lower lacrimal
        # point. The two eyes share the same neutral resting aperture.
        lift += curve(
            d,
            [
                (-20, 0.0),
                (-15, -1.69),
                (-11, -1.42),
                (-7, -0.713),
                (-2, -0.367),
                (4, 0.17),
                (7, -0.493),
                (11, -1.61),
                (16, -1.44),
                (20, 0.0),
            ],
        )
        lower += curve(
            d,
            [
                (-20, 0.0),
                (-14, -1.72),
                (-10, -1.18),
                (-6, -0.463),
                (0, 0.288),
                (5, 0.33),
                (8, 0.262),
                (11, 0.016),
                (15, -0.591),
                (20, 0.0),
            ],
        )
    else:
        lift += curve(
            d,
            [
                (-20, 0.0),
                (-14, 0.49),
                (-7, 0.83),
                (-3, 0.66),
                (2, 0.061),
                (7, -0.927),
                (11, -1.37),
                (16, -0.579),
                (20, 0.0),
            ],
        )
        lower += curve(
            d,
            [
                (-20, 0.0),
                (-12, 0.29),
                (-6, 0.56),
                (1, -0.014),
                (7, 0.243),
                (11, -0.332),
                (16, -1.08),
                (20, 0.0),
            ],
        )
    dy += lower * (1.0 - arc) + lift * arc
    dz = span * np.sign(z) * np.tanh(0.154 * d) * np.exp(-((h / 10.93) ** 2))
    dx = -(2.0 * h + dy) * dy / 25.0 * ramp(15.0, 8.0, abs(d)) * ramp(3.0, 11.0, x - a[0])
    dx += (0.217 if woman else 0.637) * ramp(15.0, 8.0, abs(d)) * (1.0 - turn)
    return np.stack((dx, dy, dz), 1) * base[:, None]


def cup(points, woman):
    """Continue the lower lid over a convex volume.

    Upper and lower margins lie at different depths over the dome. In
    profile the tear shelf sits behind the projecting upper margin and
    both taper away to the outer corner. Retain the original fold loops
    by changing their depth together with the surrounding tissue.
    """
    x, y, z = points.T
    apex, level, offset = Form(woman).eye * 1000.0
    h = y - level
    d = abs(z) - offset
    q = x - apex
    inside = ramp(-23.0, -12.0, d) * ramp(23.0, 13.0, d)
    u = np.exp(-((d / 16.0) ** 2))
    inner = np.exp(-(((d + 12.0) / 5.6) ** 2))
    outer = np.exp(-(((d - 12.5) / 6.7) ** 2))
    # The apex of the lower roll recedes as it approaches the temples.
    if woman:
        drop = curve(
            d,
            [
                (-21, 0.0),
                (-15, 0.13),
                (-10, 1.08),
                (-4, 1.73),
                (1, 2.13),
                (6, 3.54),
                (9, 4.36),
                (12, 4.91),
                (14, 3.27),
                (18, 0.19),
                (23, 0.0),
            ],
        )
        edge = -6.6 + 0.012 * d * d
        base = np.exp(-(((h - edge) / 5.63) ** 2))
        return_fold = (1.51 * u + 0.661 * outer) * np.exp(
            -(((h - 8.64 + 0.027 * d * d) / 2.69) ** 2)
        )
        shift = drop * base + return_fold
        # The lower lid is a shallow arc, with its lowest point about
        # one third of the way out from the tear duct.
        rise = curve(
            d,
            [
                (-20, 0.0),
                (-15, 1.17),
                (-12, 1.34),
                (-9, 0.78),
                (-5, 0.21),
                (1, 0.013),
                (6, -0.33),
                (10, -0.571),
                (13, -0.31),
                (17, 0.0),
                (20, 0.0),
            ],
        )
        arch = curve(
            d,
            [
                (-20, 0.0),
                (-15, 0.719),
                (-12, 0.823),
                (-8, 0.546),
                (-5, 0.109),
                (-1, 0.061),
                (2, -0.103),
                (6, -0.19),
                (9, -0.27),
                (12, -0.137),
                (15, 0.13),
                (20, 0.0),
            ],
        )
        turn = ramp(-5.0, 1.54, h)
        lift = (rise * (1.0 - turn) + arch * turn) * ramp(12.0, 6.29, abs(h))
        span = np.tanh(0.174 * d) * 0.269 - 0.634 * inner
    else:
        drop = curve(
            d,
            [
                (-21, 0.0),
                (-15, -0.66),
                (-11, -0.36),
                (-5, 0.24),
                (1, 0.444),
                (6, 0.91),
                (9, 1.58),
                (12, 1.73),
                (14, 1.14),
                (18, 0.0),
                (23, 0.0),
            ],
        )
        shift = drop * np.exp(-(((h + 6.6 - 0.013 * d * d) / 5.0) ** 2))
        shift += (0.654 * u + 0.769 * outer) * np.exp(-(((h - 6.71 + 0.017 * d * d) / 3.61) ** 2))
        shift -= 1.07 * np.exp(-(((d + 12.6) / 2.79) ** 2) - ((h + 2.76) / 2.22) ** 2)
        rise = curve(
            d,
            [
                (-20, 0.0),
                (-13, -0.196),
                (-9, -0.811),
                (-5, -0.157),
                (1, -0.221),
                (6, -0.315),
                (10, -0.657),
                (13, -0.436),
                (17, 0.0),
                (20, 0.0),
            ],
        )
        arch = curve(
            d,
            [
                (-20, 0.0),
                (-15, 0.139),
                (-12, 0.34),
                (-8, 0.39),
                (-5, 0.039),
                (-1, -0.289),
                (2, -0.441),
                (6, -0.167),
                (10, 0.041),
                (15, -0.019),
                (20, 0.0),
            ],
        )
        turn = ramp(-4.3, 1.6, h)
        lift = (rise * (1.0 - turn) + arch * turn) * ramp(12.0, 6.0, abs(h))
        lift -= 0.441 * u * turn * ramp(11.9, 5.1, h)
        span = np.tanh(0.174 * d) * 0.319 - 0.037 * inner
    if woman:
        outer = np.exp(-(((d - 12.1) / 5.93) ** 2))
        shift += 1.54 * outer * np.exp(-(((h - 1.6) / 4.3) ** 2))
        shift -= 2.71 * np.exp(-(((d - 11.79) / 4.6) ** 2) - ((h - 0.7) / 3.9) ** 2)
        shift -= 0.571 * inner * np.exp(-(((h + 4.4) / 6.7) ** 2))
        slope = curve(
            d,
            [
                (-20, 0.0),
                (-14, -0.761),
                (-11, -0.824),
                (-7, 0.034),
                (-4, 0.381),
                (0, 0.26),
                (3, 0.061),
                (7, -0.379),
                (10, -0.761),
                (12, -1.17),
                (15, -0.937),
                (20, 0.0),
            ],
        )
        low = curve(
            d,
            [
                (-20, 0.0),
                (-14, -0.437),
                (-11, -0.461),
                (-8, -0.359),
                (-5, 0.024),
                (-2, -0.09),
                (2, -0.431),
                (6, -0.11),
                (9, 0.323),
                (12, 1.31),
                (15, 1.65),
                (20, 0.0),
            ],
        )
        lift += (low * (1.0 - turn) + slope * turn) * ramp(12.0, 6.29, abs(h))
        span -= 0.139 * inner + 0.977 * outer
        # The temporal corner tapers gradually rather than ending in a
        # level shelf beside the iris. Give it a little more height in
        # the upper third, keeping both folds together at the very end.
        sector = np.exp(-(((d - 10.6) / 3.73) ** 2)) * ramp(11.9, 4.7, abs(h))
        lift += sector * (1.66 * ramp(-2.73, 0.71, h) - 0.331)
        lift -= 0.819 * np.exp(-(((d - 15.0) / 2.1) ** 2) - (h / 6.1) ** 2)
        shift -= 0.527 * sector
        shift -= 0.632 * np.exp(-(((h - 5.64 + 0.021 * d * d) / 1.94) ** 2) - (d / 11.0) ** 2)
        shift -= 1.47 * np.exp(-(((d + 13.6) / 2.81) ** 2) - ((h + 3.46) / 2.21) ** 2)
        shift -= 1.14 * np.exp(-(((d - 14.4) / 2.84) ** 2) - ((h + 2.6) / 2.52) ** 2)
        shift -= 0.79 * np.exp(-(((d + 9.1) / 5.57) ** 2) - ((h - 4.1) / 3.3) ** 2)
        shift -= 1.29 * np.exp(-(((d - 12.1) / 6.7) ** 2) - ((h - 5.31) / 3.29) ** 2)
        shift += 0.68 * np.exp(-(((d - 8.3) / 5.3) ** 2) - ((h - 3.61) / 3.17) ** 2)
    # The lower tear shelf rolls over the dome then rises again a few
    # millimetres before the medial corner. At the opposite end the
    # narrow temporal commissure blends into the surrounding skin.
    if woman:
        shelf = curve(
            d,
            [
                (-20, 0.0),
                (-14, -0.181),
                (-11, 0.984),
                (-8, 0.91),
                (-5, 0.378),
                (-2, 0.127),
                (2, 0.419),
                (6, 0.186),
                (10, 0.129),
                (13, 0.454),
                (20, 0.0),
            ],
        )
        lid_arc = curve(
            d,
            [
                (-20, 0.0),
                (-14, -0.323),
                (-10, 0.712),
                (-6, 0.547),
                (0, 0.021),
                (6, -0.119),
                (10, 0.571),
                (13, 0.601),
                (20, 0.0),
            ],
        )
        span -= 1.324 * np.exp(-(((d - 15.0) / 3.14) ** 2))
        shift += 0.581 * np.exp(-(((d - 14.0) / 2.97) ** 2) - ((h + 2.7) / 3.1) ** 2)
    else:
        shelf = curve(
            d,
            [
                (-20, 0.0),
                (-14, -0.354),
                (-11, 0.313),
                (-8, 0.377),
                (-5, 0.317),
                (0, 0.186),
                (5, 0.319),
                (9, 0.561),
                (13, 0.256),
                (20, 0.0),
            ],
        )
        lid_arc = curve(
            d,
            [
                (-20, 0.0),
                (-14, -0.527),
                (-10, 0.619),
                (-6, 0.119),
                (0, -0.233),
                (6, 0.117),
                (9, 0.341),
                (14, 0.099),
                (20, 0.0),
            ],
        )
        span -= 0.471 * np.exp(-(((d - 15.0) / 3.91) ** 2))
        shift -= 0.593 * np.exp(-(((h - 6.3) / 4.21) ** 2) - (d / 11.2) ** 2)
        shift += 0.731 * inner * np.exp(-(((h - 3.1) / 3.1) ** 2))
    blend = ramp(-3.2, 2.4, h)
    lift += ((1.0 - blend) * shelf + blend * lid_arc) * ramp(11.9, 5.6, abs(h))
    gate = inside * ramp(-7.3, 6.9, q)
    shift *= gate
    lift *= gate
    span *= gate * ramp(18.0, 8.0, abs(h))
    return np.column_stack((-shift, lift, span * np.sign(z)))


def soften(mesh, woman):
    """Broaden the diffuse transition of the very small face folds.

    Only blur across actual adjacent triangles. The eyelid rim, inside
    of the mouth and inside of each nostril are deliberately separated.
    The finer scale of the surface stays in the tangent-space material.
    """
    from scipy.sparse import coo_matrix

    x, y, z = (mesh.data[:, :3] * 1000.0 - origin(woman)).T
    az = abs(z)

    def mask(l, h, r, ry):
        return np.exp(-(((az - l) / r) ** 2) - ((y - h) / ry) ** 2)

    ridge = mask(16.0, -34.0, 7.0, 8.0) * ramp(25.0, 15.0, x) * ramp(1.0 if woman else -3.0, 7.0, x)
    flank = mask(16.0, -41.0, 5.0, 8.0) * ramp(0.0, 7.0, x) * ramp(28.0, 11.0, x)
    socket = (mask(36.0, -11.0, 26.0, 7.0) + 0.91 * mask(32.0, 9.0, 23.0, 7.0)) * ramp(
        -24.0, -5.0, x
    )
    cheek = mask(39.0, -33.0, 32.0, 51.0) * ramp(-39.0, -14.0, x)
    weight = (0.661 * ridge + 0.496 * flank + 0.621 * socket + 0.237 * cheek).clip(0.0, 0.969)
    weight *= 1.0 - 0.84 * mask(9.0, -44.0, 6.0, 4.0)
    weight *= 1.0 - 0.81 * mask(20.0, -71.0, 16.0, 6.0)
    selected = weight > 0.011
    indices = mesh.indices[selected[mesh.indices].all(1)]
    region = (selected.cumsum() - 1)[indices]
    p = mesh.data[selected, :3] * 1000.0
    i, j = region.ravel(), np.roll(region, -1, axis=1).ravel()
    length = np.linalg.norm(p[i] - p[j], axis=1)
    adjacency = coo_matrix((length.clip(0.13, 2.1), (i, j)), shape=(len(p), len(p))).tocsr()
    adjacency = adjacency + adjacency.T
    adjacency = adjacency.multiply(1.0 / np.maximum(1.0e-6, adjacency.sum(axis=1).A)).tocsr()
    base = mesh.data[selected, 3:6]
    butter = base.copy()
    for _ in range(8):
        butter += 0.527 * (adjacency @ butter - butter)
    blend = base + weight[selected, None] * (butter - base)
    mesh.data[selected, 3:6] = blend / np.maximum(
        np.linalg.norm(blend, axis=1, keepdims=True), 1.0e-7
    )

    # The long diagonal triangles around the orbital plate and alar
    # crease can survive graph smoothing. In bind space the
    # neighbouring directions are a much better estimate of the smooth
    # subsurface response. A bilateral kernel preserves the sharp moist
    # edge of the eyelid and excludes the rear wall of each nostril.
    from scipy.spatial import cKDTree

    nose = mask(6.0, -34.0, 13.0, 17.0) * ramp(4.0, 15.0, x)
    socket = mask(34.0, 0.0, 22.0, 16.0) * ramp(-24.0, -5.0, x)
    alar = mask(16.0, -34.0, 7.0, 13.0) * ramp(-4.0, 11.0, x)
    mouth = mask(11.0, -75.0, 22.0, 11.0) * ramp(4.0, 11.0, x)
    strength = np.minimum(0.953, 0.86 * nose + 0.934 * socket + 0.76 * alar + 0.473 * mouth)
    valid = strength > 0.033
    p = mesh.data[valid, :3] * 1000.0
    n = mesh.data[valid, 3:6]
    ao = mesh.data[valid, 8]
    amount = strength[valid]
    dist, j = cKDTree(p).query(p, k=41)
    cosine = np.einsum("ni,nki->nk", n, n[j])
    # Angular protection against smoothing across a deep fold.
    window = ramp(0.147, 0.931, cosine) * np.exp(-((dist / 2.39) ** 2))
    window /= np.maximum(1.0e-7, window.sum(1, keepdims=True))
    for _ in range(2):
        target = np.einsum("nk,nki->ni", window, n[j])
        n += amount[:, None] * (target - n)
        n /= np.maximum(1.0e-7, np.linalg.norm(n, axis=1, keepdims=True))
    mesh.data[valid, 3:6] = n
    average = np.sum(window * ao[j], axis=1)
    mesh.data[valid, 8] = ao + 0.792 * amount * (average - ao)


def smooth(source, delta, indices, woman):
    """Fair low-frequency displacement across the underlying edge graph.

    Keeping the original surface as a separate term avoids rounding off
    a lip seam, ear fold or palpebral crease. Periorbital margins have
    independent closure measurements, so leave those entirely untouched.
    """
    from scipy.sparse import coo_matrix

    x, y, z = (source - origin(woman)).T
    az = abs(z)
    weight = ramp(-71.0, -16.0, x) * ramp(133.0, 118.0, abs(y)) * ramp(86.0, 71.0, az)
    weight *= ramp(0.81, 1.56, ((az - 33.0) / 18.0) ** 2 + (y / 10.8) ** 2)
    weight *= 1.0 - 0.78 * np.exp(-(((y + 70.3) / 10.0) ** 2) - (az / 23.0) ** 2)
    i = indices.ravel()
    j = np.roll(indices, -1, axis=1).ravel()
    sq = np.sum((source[i] - source[j]) ** 2, 1)
    graph = coo_matrix((1.0 / np.sqrt(sq + 0.31), (i, j)), shape=(len(x), len(x))).tocsr()
    graph = graph + graph.T
    graph = graph.multiply(1.0 / np.maximum(1.0e-6, graph.sum(axis=1).A)).tocsr()
    for _ in range(3):
        delta += 0.291 * weight[:, None] * (graph @ delta - delta)
    delta += contour(source + delta, woman)
    delta += aperture(source + delta, woman)
    delta += cup(source + delta, woman)
    skin = source + delta
    dx, h, z = (skin - origin(woman)).T
    d = abs(z) - 32.9
    crown = 8.3 - 0.026 * d * d
    bottom = -8.4 + 0.011 * d * d
    upper = np.exp(-(((h - crown) / 6.3) ** 2)) * ramp(crown - 3.1, crown + 0.3, h)
    lower = np.exp(-(((h - bottom) / 7.4) ** 2)) * ramp(bottom + 2.7, bottom - 0.6, h)
    cap = np.exp(-(((abs(d) - 11.1) / 6.8) ** 2))
    amount = (upper + lower) * ramp(24.0, 14.0, abs(d)) * ramp(-17.0, -3.0, dx)
    amount *= (0.54 + 0.4 * cap) * (1.0 if woman else 0.714)
    # Fair only the fold above and pad below the two tarsal margins.
    # The wet edge itself is not part of this relaxation.
    amount += np.exp(-(((az - 6.0) / 7.9) ** 2) - ((h + 44.0) / 5.4) ** 2) * ramp(13.0, 23.0, dx)
    amount += 0.361 * np.exp(-((az / 5.6) ** 2) - ((h + 35.0) / 7.9) ** 2) * ramp(22.0, 31.0, dx)
    for _ in range(4):
        skin += 0.373 * amount[:, None] * (graph @ skin - skin)
    return skin - source
