"""Object-local six-face HDR probe for the helmet at the starting line.
Rebuilt from the scene meshes on a cold cache. The dynamic starting lights
are deliberately off here and are evaluated against the current time in
the optical shader. No film grain, vignette, flare or tone curve is baked.
"""

from apex_drive import *
from tempfile import NamedTemporaryFile

SIZE = 1344
VERSION = 7
ORIGIN = (-2.684, 0.821, 0.056)
DIRECTIONS = ((0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 0, -1), (0, 1, 0), (0, -1, 0))


def capture(size=SIZE, samples=6):
    from circuit import race, grid
    from engine import Projector, RT, HDR, g, film_samples

    projector = Projector(size, size, 2560)
    # Copy the accumulated floating-point target before optics and grading.
    # This dedicated projector is local to the cache build.
    target = projector.device.create_texture(
        label="visor probe", size=(size, size, 1), format=HDR, usage=RT | g.TextureUsage.COPY_SRC
    )
    projector.sum = target.create_view()
    projector.use(race(probe=True))
    atlas = np.empty((2 * size, 3 * size, 4), "u1")
    f = Frame(GO + 0.043, 0.0, 1.0)
    f.name = "helmet"
    grid(f)
    f.type = 191.0
    f.aux[4, 3] = 0.0
    f.shadow = (0.0, 2.1, 4.7, 18.471)
    f.bounce = 0.377
    f.reflections = 0.119
    f.dust = 0.0
    eye = v(ORIGIN)
    for k, d in enumerate(DIRECTIONS):
        # The two degrees of overscan keep all bilinear taps on one face.
        f.camera(eye, eye + v(d), 92.0, near=0.009, far=3541.0)
        for j, (_, jitter, lens) in enumerate(film_samples(samples)):
            projector.sample(f, j, samples + 1, jitter, lens)
        data = projector.queue.read_texture(
            dict(texture=target), dict(bytes_per_row=size * 8, rows_per_image=size), (size, size, 1)
        )
        hdr = np.frombuffer(data, "f2").reshape(size, size, 4).astype("f") / samples
        hdr[:, :, :3] = np.log2(1.0 + hdr[:, :, :3] * 32.0) / 11.0
        hdr[:, :, 3] /= 15.0
        x = (k % 3) * size
        y = (k // 3) * size
        atlas[y : y + size, x : x + size] = np.clip(0.5 + 255.0 * hdr, 0.0, 255.0).astype("u1")
    projector.batch.close()
    target.destroy()
    return atlas


@lru_cache(1)
def visor():
    path = CACHE / f"apex-visor-{VERSION}-{SIZE}.npy"
    if path.is_file():
        return np.load(path, allow_pickle=False)
    field = capture()
    # Portrait and landscape jobs may start at the same time.
    with NamedTemporaryFile(dir=CACHE, suffix=".npy", delete=False) as f:
        np.save(f, field)
        stage = Path(f.name)
    stage.replace(path)
    return field
