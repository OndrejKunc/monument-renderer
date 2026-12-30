"""An offline, contact-constrained retarget of measured human locomotion.

No BVH files or foreign application are needed on the render machine. Angles
are relative to gravity. The cycle starts at right heel load. Joint centres
are in metres, not fractions of a particular display or film resolution.
"""

import argparse
import os
from pathlib import Path

if __name__ == "__main__":
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
from scipy.linalg import solve
from scipy.spatial.transform import Rotation
from walker_form import Form


def read(path):
    header, motion = Path(path).read_text().split("MOTION")
    count, period, channels = motion.strip().split("\n", 2)
    frames = int(count.split(":")[-1])
    assert abs(float(period.split(":")[-1]) * 120 - 1) < 0.0001
    values = np.fromstring(channels, sep=" ").reshape(frames, -1)[1:]
    angles = values[:, 3:].reshape(frames - 1, -1, 3)
    rotations = Rotation.from_euler("ZYX", angles.reshape(-1, 3), degrees=True).as_matrix()
    rotations = rotations.reshape(frames - 1, -1, 3, 3)
    poses = {}
    parents = []
    matrices = {}
    cursor = 0
    for line in header.splitlines():
        bits = line.strip().split()
        if not bits:
            continue
        if bits[0] in ("JOINT", "ROOT"):
            name = bits[1]
        elif bits[0] == "End":
            name = parents[-1] + "Tip"
        elif bits[0] == "{":
            parents.append(name)
        elif bits[0] == "}":
            parents.pop()
        elif bits[0] == "OFFSET":
            if len(parents) == 1:
                poses[name] = values[:, :3].copy()
                continue
            offset = np.array(bits[1:], float)
            prev = parents[-2]
            poses[name] = poses[prev] + matrices[prev] @ offset
        elif bits[0] == "CHANNELS":
            assert bits[-3:] == ["Zrotation", "Yrotation", "Xrotation"]
            r = rotations[:, cursor]
            matrices[name] = r if len(parents) == 1 else matrices[parents[-2]] @ r
            cursor += 1
    assert cursor == rotations.shape[1]
    return poses


def length(x):
    return np.linalg.norm(x, axis=-1)


def orient(p, lo=None, hi=None):
    hips = (p["LeftUpLeg"] + p["RightUpLeg"]) * 0.5
    basis = hips[slice(lo, hi)]
    forward = basis[-1] - basis[0]
    forward[1] = 0.0
    forward /= length(forward)
    scale = 0.867 / np.mean(
        [
            length(p["RightUpLeg"] - p["RightLeg"]) + length(p["RightLeg"] - p["RightFoot"]),
            length(p["LeftUpLeg"] - p["LeftLeg"]) + length(p["LeftLeg"] - p["LeftFoot"]),
        ]
    )
    up = np.array([0.0, 1.0, 0.0])
    rot = np.stack((forward, up, np.cross(forward, up)), axis=1) * scale
    q = {key: (value - hips[:1] * [1, 0, 1]) @ rot for key, value in p.items()}
    q["Pelvis"] = (q["LeftUpLeg"] + q["RightUpLeg"]) * 0.5
    q["Chest"] = (q["LeftArm"] + q["RightArm"]) * 0.5
    return q


N = 128
K = N // 2
Q = np.arange(N) / K
ROOT = Path(__file__).resolve().parents[1]


def low(x, bands=6):
    spectrum = np.fft.rfft(x, axis=0)
    spectrum[bands + 1 :] = 0
    return np.fft.irfft(spectrum, n=len(x), axis=0)


def normalize(x):
    return x / length(x)[..., None].clip(1.0e-7)


def opposite(x):
    return 0.5 * (x - np.roll(x, K, axis=0))


def repeat(x):
    return 0.5 * (x + np.roll(x, K, axis=0))


def envelope(x, first, last):
    u = np.clip((x - first) / (last - first), 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def raw_cycle(folder, source):
    raw = read(folder / (source + ".bvh"))
    f = orient(raw, 753, 1169) if source == "82_09" else orient(raw)

    def joint(s):
        return f[s]

    hip = joint("Pelvis")

    def direction(s, t):
        return normalize(joint(s) - joint(t))

    def slope(a):
        return np.arctan2(a[:, 0], -a[:, 1])

    curves = []
    for side, k in (("Right", 1), ("Left", -1)):
        foot = joint(side + "Foot")
        d = foot - hip
        # The ankle is furthest forward just before heel strike.
        peaks = find_peaks(
            gaussian_filter1d(d[:, 0], 3.7), height=0.09, prominence=0.16, distance=53
        )[0]
        if source == "82_09":
            peaks = peaks[(peaks > 830) & (peaks < 1160)]
            if side == "Left":
                peaks = np.r_[peaks, 1176]
        pelvis = direction("RightUpLeg", "LeftUpLeg") * k
        chest = direction("RightArm", "LeftArm") * k
        u = direction(side + "Leg", side + "UpLeg")
        v = direction(side + "Foot", side + "Leg")
        elbow = direction(side + "ForeArm", side + "Arm")
        hand = direction(side + "Hand", side + "ForeArm")
        shaft = joint(side + "ToeBase") - foot
        sole = np.arctan2(shaft[:, 1], np.linalg.norm(shaft[:, [0, 2]], axis=1))
        for a, b in zip(peaks, peaks[1:]):
            if b - a < 102 or b - a > 185:
                continue
            n = b - a
            t = a + (0.5 * Q + 0.029) * n
            if t[-1] >= len(hip):
                continue

            # Remove the direction of travel and long-term drift. Distribute
            # sub-frame phase offsets across the whole measured interval.
            def track(m):
                x = CubicSpline(np.arange(len(m)), gaussian_filter1d(m, 1.9, axis=0))(t)
                return x

            def side_tilt(data):
                q = track(data)
                return np.arctan2(q[:, 0], q[:, 2] * k), -np.arcsin(q[:, 1])

            def cyc(x):
                vec = track(x)
                delta = vec[-1] - vec[0]
                return vec - Q * 0.5 * delta

            yaw, roll = side_tilt(pelvis)
            shoulders, slope0 = side_tilt(chest)
            tip = track(sole)
            tip -= np.mean(tip[16:37])
            hx = cyc(hip[:, 0])
            hy = cyc(hip[:, 1])
            hz = cyc(hip[:, 2]) * k
            stance = track(foot[:, 0] - hip[:, 0])
            leg = track(slope(u))
            calf = track(slope(v))
            upper = track(slope(elbow))
            lower = track(slope(hand))
            curves.append(
                np.stack(
                    (
                        repeat(hx - hx.mean()),
                        repeat(hy - hy.mean()),
                        opposite(hz),
                        opposite(yaw),
                        opposite(roll),
                        opposite(shoulders),
                        opposite(slope0),
                        leg,
                        calf,
                        upper,
                        lower,
                        k * track(elbow[:, 2]),
                        k * track(hand[:, 2]),
                        stance,
                        track(foot[:, 1] - hip[:, 1]),
                        tip,
                    ),
                    axis=1,
                )
            )
    return np.mean(curves, axis=0)


def normalized_cycle(folder):
    contributions = {"82_09": 0.39, "12_01": 0.22, "07_01": 0.16, "07_02": 0.12, "08_01": 0.11}
    captured = sum(weight * raw_cycle(folder, k) for k, weight in contributions.items())
    # Suppress marker chatter and velocity seams before fitting a new shoe.
    return low(captured, 8)


def periodic(xp, yp):
    x = np.array(xp)
    return CubicSpline(x, np.r_[yp, yp[0]], bc_type="periodic")(Q)


def sole(cycle, a):
    h = a.ankle[1] * a.scale
    ht = a.toe[1] * a.scale
    lead = length((a.toe - a.ankle) * [1.0, 0.0, 1.0]) * a.scale
    # Roll onto the heel, transfer to the ball, finally pivot on the toes.
    pitch = periodic(
        [
            0.0,
            0.065,
            0.134,
            0.198,
            0.26,
            0.4,
            0.6,
            0.74,
            0.85,
            0.96,
            1.08,
            1.19,
            1.30,
            1.39,
            1.51,
            1.62,
            1.75,
            1.89,
            2.0,
        ],
        [
            0.282,
            0.173,
            0.055,
            0.006,
            0.0,
            0.0,
            0.0,
            -0.015,
            -0.089,
            -0.269,
            -0.539,
            -0.831,
            -0.992,
            -1.036,
            -0.812,
            -0.448,
            0.006,
            0.303,
        ],
    )
    pitch *= envelope(Q, 0.265, 0.148) + envelope(Q, 0.612, 0.771)
    pitch = low(pitch, 14)
    pitch *= envelope(Q, 0.268, 0.166) + envelope(Q, 0.615, 0.754)
    airborne = np.maximum(0.0, np.sin(np.pi * np.clip((Q - 1.166) / (0.834), 0.0, 1.0))) ** 2
    measured = cycle[:, -1]
    pitch += 0.54 * (measured - pitch) * airborne
    toe = pitch * (envelope(Q, 0.28, 0.166) + envelope(Q, 1.103, 1.385))
    sx = 0.336
    stance = 0.066 if not a.woman else 0.061
    base = 0.086 if not a.woman else 0.068
    yaw = base + 0.031 * airborne
    heel = -0.056
    off1 = heel * (1.0 - np.cos(pitch)) - h * np.sin(pitch)
    y1 = h * np.cos(pitch) - heel * np.sin(pitch)
    off2 = (
        lead * (1.0 - np.cos(pitch))
        - (h - ht) * np.sin(pitch)
        + 0.077 * (1.0 - np.cos(toe))
        - ht * np.sin(toe)
    )
    y2 = ht * np.cos(toe) - 0.077 * np.sin(toe) - lead * np.sin(pitch) + (h - ht) * np.cos(pitch)
    offset = np.where(Q < 0.53, off1, off2)
    xx = sx - 0.68 * Q + offset * np.cos(yaw)
    yy = np.where(Q < 0.53, y1, y2)
    zz = stance + offset * np.sin(yaw) + 0.025 * airborne
    zz = zz + 0.012 * airborne * envelope(Q, 1.84, 1.57)
    zz = low(zz, 10)
    ground = np.maximum(y1, y2)
    return pitch, toe, yaw, xx, yy, zz, ground


def fit(cycle, woman):
    a = Form(woman)
    A = length(a.knee - a.hip) * a.scale
    B = length(a.ankle - a.knee) * a.scale
    L = A + B
    width = a.hip[2] * a.scale
    # Hip and shoulder are measured as a pair, not perfect opposites.
    yaw = low(cycle[:, 3], 5) * 1.21
    roll = low(cycle[:, 4], 5) * 0.51
    sway = low(cycle[:, 2], 5) * (1.08 if woman else 0.969)
    pitch, toe, splay, foot_x, foot_y, az, floor = sole(cycle, a)
    hipx = np.sin(yaw) * np.cos(roll) * width
    hipy = -np.sin(roll) * width
    hipz = sway + np.cos(yaw) * np.cos(roll) * width
    # Put the knee over the second toe during loading. Its small frontal
    # deviation is held continuous when the tibia goes behind the femur.
    outer = 0.009 + 0.005 * envelope(Q, 0.85, 1.27) * envelope(Q, 1.85, 1.52)
    kz = hipz + (az - hipz) * A / L + outer + 0.004 * np.cos(np.pi * (Q - 0.29))
    A2 = np.sqrt(A * A - (kz - hipz) ** 2)
    B2 = np.sqrt(B * B - (az - kz) ** 2)
    ankle = a.ankle[1] * a.scale
    dx = low(cycle[:, 0], 4) * 0.64
    py = L + ankle - 0.013 + low(cycle[:, 1], 4) * 1.18
    # Contact markers override the measured foot, not the pelvis. In flight
    # the reconstructed ankle follows the recorded path and clears the floor.
    stance = Q <= 1.17
    xref = cycle[:, 13] * 0.982 + dx
    yref = cycle[:, 14] + 0.904 - 0.007 * woman + low(cycle[:, 1], 4)
    flight = np.clip((Q - 1.17) / 0.83, 0.0, 1.0)
    toe_line = floor + 0.033 * np.sin(np.pi * flight) ** 1.4
    xref = np.where(stance, foot_x, xref)
    yref = np.where(stance, foot_y, np.maximum(toe_line, yref))
    # Measured knee extension includes the actor-specific neutral offsets of
    # the BVH. Calibrate them on one flat contact before the whole-cycle solve.
    uref = cycle[:, 7] - 0.135 - 0.043 * np.cos(Q * np.pi)
    vref = cycle[:, 8] + 0.119 + 0.034 * np.cos(Q * np.pi)
    u0 = np.r_[dx[:K], py[:K], uref, vref]
    J = np.eye(len(u0))
    jx = np.tile(J[:K], (2, 1))
    jy = np.tile(J[K:N], (2, 1))
    ju = J[N : 2 * N]
    jv = J[2 * N :]

    def energy(x, lock, record=False):
        X = np.tile(x[:K], 2)
        Y = np.tile(x[K:N], 2)
        U = x[N : 2 * N]
        V = x[2 * N :]
        r, j = [], []

        def cost(f, g, w):
            r.append(f / w)
            j.append(g / np.reshape(w, (-1, 1)))

        def smooth(f, g, second, third):
            for i in range(3):
                f = np.roll(f, -1) - f
                g = np.roll(g, -1, axis=0) - g
                if i:
                    cost(f, g, third if i == 2 else second)

        xa = A2 * np.sin(U)
        ya = -A2 * np.cos(U)
        xb = B2 * np.sin(V)
        yb = -B2 * np.cos(V)
        kx = X + hipx + xa
        ky = Y + hipy + ya
        ax = kx + xb
        ay = ky + yb
        jK = jx - ya[:, None] * ju
        jL = jy + xa[:, None] * ju
        jA = jK - yb[:, None] * jv
        jB = jL + xb[:, None] * jv
        cost(X - dx, jx, 0.006)
        cost(Y - py, jy, 0.009)
        cost(U - uref, ju, 0.092)
        cost(V - vref, jv, 0.096)
        cost(U - V - 0.126, ju - jv, np.where(U - V < 0.126, 0.008, 50.0))
        cost(ax - xref, jA, np.where(stance, lock, 0.024))
        cost(ay - yref, jB, np.where(stance, lock, 0.018))
        cost(ay - toe_line, jB, np.where((~stance) & (ay < toe_line), 0.00086, 100.0))
        smooth(X, jx, 0.00024, 0.000033)
        smooth(Y, jy, 0.00024, 0.000038)
        smooth(U, ju, 0.00195, 0.00027)
        smooth(V, jv, 0.0023, 0.00041)
        smooth(kx, jK, 0.00093, 0.00013)
        smooth(ky, jL, 0.00083, 0.00014)
        smooth(ax, jA, 0.0026, 0.00054)
        smooth(ay, jB, 0.0021, 0.00031)
        if record:
            error = np.hypot(ax - xref, ay - yref)[stance]
            print(
                "contact mm",
                np.round(1000 * np.percentile(error, [50, 98, 100]), 3),
                "floor mm",
                round(np.min((ay - floor)[~stance]) * 1000, 3),
                "knee",
                np.round(np.degrees([min(U - V), max(U - V)]), 1),
                flush=True,
            )
            data = np.column_stack(
                [X, Y, sway, yaw, roll, kx, ky, kz, ax, ay, az, pitch, toe, splay]
            )
            if (
                error.max() > 0.0006
                or np.min(U - V) < 0.10
                or np.min((ay - floor)[~stance]) < -0.00025
            ):
                raise RuntimeError("Anatomical or contact error in the fitted stride")
            return data
        return np.hstack(r), np.vstack(j)

    for lock in [0.003, 0.001, 0.00055, 0.00015, 0.000045]:
        for it in range(8):
            res, jac = energy(u0, lock)
            change = solve(jac.T @ jac, -jac.T @ res, assume_a="pos")
            a0 = res @ res
            for rate in (1.0, 0.6, 0.27, 0.12, 0.02):
                candidate = u0 + rate * change
                res, _ = energy(candidate, lock)
                if res @ res < a0:
                    u0 = candidate
                    break
            else:
                break
            if abs(a0 - res @ res) < 0.00001:
                break
    data = energy(u0, lock, True)
    # Opposite arms, late elbow recovery, low shoulder counter-rotation.
    twist = low(cycle[:, 5], 4)
    bank = low(cycle[:, 6], 4)
    upper = low(cycle[:, 9], 6)
    lower = low(cycle[:, 10], 6)
    swing = upper * 0.95 - 0.041 + 0.028 * woman
    elbow = np.maximum(0.17, (lower - upper) * 0.84 + 0.058)
    elbow = low(elbow, 5)
    upper_z = 0.163 + 0.73 * low(cycle[:, 11], 5)
    lower_z = -0.083 + 0.8 * low(cycle[:, 12], 5)
    return np.column_stack((data, twist, bank, swing, swing + elbow, upper_z, lower_z))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory with the five original CMU BVH tracks")
    parser.add_argument("--out", type=Path, default=ROOT / "assets" / "walker")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    q = normalized_cycle(args.folder)
    for w in (False, True):
        data = fit(q, w)
        np.savetxt(args.out / ("woman.tsv" if w else "man.tsv"), data, fmt="%.8f", delimiter="\t")
