"""Tempo, local energy and onset measurements on the chosen, unmodified mix."""

from space import *
from scipy import signal, ndimage
from scipy.io import wavfile


def extract():
    rate, raw = wavfile.read(AUDIO)
    y = raw.astype("f").mean(axis=1) / 32768.0
    assert rate == 48000
    power = np.zeros((len(y) // 240, 4), "f")
    for i, (lo, hi) in enumerate([(29, 104), (130, 320), (590, 3750), (5500, 14300)]):
        a = signal.sosfilt(signal.butter(3, (lo, hi), btype="bandpass", fs=rate, output="sos"), y)
        env = np.sqrt((a.reshape(-1, 240) ** 2).mean(axis=-1))
        env = ndimage.gaussian_filter1d(env, 1.3)
        power[:, i] = env / max(0.0001, np.percentile(env, 99))
    kick = power[:, 0]
    spikes = signal.find_peaks(kick, height=0.4, distance=75, prominence=0.18)[0] / 200
    print("kicks", np.round(spikes[:33], 3))
    print("end", np.round(spikes[-20:], 3))
    print("period", np.median(np.diff(spikes)))
    diff = np.diff(power, axis=0, prepend=power[:1])
    onset = ndimage.gaussian_filter1d(np.maximum(diff, 0).sum(axis=1), 1.25)
    for a, b in [(0, 9), (16, 25), (29, 40), (75, 96), (122, 134), (146, 175)]:
        q = signal.find_peaks(onset, height=0.042, distance=33)[0]
        u = q[(q / 200 >= a) & (q / 200 < b)]
        print(" ".join(f"{k / 200:.3f}{('*' if onset[k] > 0.2 else '')}" for k in u))
    np.savez_compressed(SCORE / "meter.npz", env=power, onset=onset)


if __name__ == "__main__":
    extract()
