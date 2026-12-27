"""GPU and image regression tests for the opaque-depth pre-pass."""

from engine import *
from edit import timeline
import argparse


def measure(w=1280, spp=3, sample=None):
    p = Projector(w, 9 * w // 16, max(1536, min(4096, 2 * w)))
    for shot, last in timeline():
        if sample and shot.name not in sample:
            continue
        scene = shot.builder()
        moment = round(0.51 * shot.first + 0.49 * (last - 1))

        def draw(t):
            return shot.frame(moment, last, p.aspect, t)

        active = None
        times = [[], []]
        images = []
        for flag in (0, 1, 1, 0):
            if active != flag:
                p.prefill = p.compact = bool(flag)
                p.use(scene)
                p.expose(draw)
                active = flag
            start = time.perf_counter()
            img = p.expose(draw, spp)
            dt = time.perf_counter() - start
            times[flag].append(dt * 1.0e3 / spp)
            images.append(img[:, :, :3].astype("i2"))
        delta = abs(images[0] - images[1])
        drift = abs(images[0] - images[3])
        plain, early = np.min(times, axis=1)
        print(
            "%s  %.1f ms -> %.1f ms/sample  x%.2f    error %.5f, max %i, changed %.6f%%   control %.6f"
            % (
                shot.name,
                plain,
                early,
                plain / max(early, 1.0e-6),
                delta.mean(),
                delta.max(),
                np.sum(delta > 1) * 100 / delta.size,
                drift.mean(),
            ),
            flush=True,
        )
        if delta.mean() > 0.032 or np.mean(delta > 6) > 0.0005:
            raise AssertionError(f"Unexpected image difference in {shot.name}")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--size", type=int, default=1280)
    a.add_argument("--spp", type=int, default=3)
    a.add_argument("names", nargs="*")
    args = a.parse_args()
    measure(args.size, args.spp, args.names)
