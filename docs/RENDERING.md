# Build a shot

After [installing Monument](../README.md#run-the-demo), save this as `turn.py` and run `python turn.py`. It renders frame 36 of a three-second camera move.

```python
from monument import Projector, Scene, Take, Timeline, mat
from monument.space import Y

def build():
    scene = Scene()
    with scene.scope(lambda f: Y(1.7 * f.t)):
        scene.box((0, 0, 0), (1.3, 1.3, 1.3), mat("bd874b", metal=0.8, rough=0.28))
    return scene

def camera(f):
    distance = 5.2 if f.tall else 3.8
    f.camera((1.1, 0.9, distance - f.u), (0, 0, 0), fov=38)
    f.lamp(0, (-2, 1, 2), (10, 7, 4), radius=0.4)

edit = Timeline([Take("turn", 72, build, camera, samples=8)], fps=24)
with Projector(960, 540) as device:
    edit.render(device, "out/turn.png", still=36)
```

- **Change the framing.** Swap the dimensions to `Projector(540, 960)` and use a different filename. The portrait camera starts farther back.
- **Compare two frames.** Frame numbers start at zero. Use `edit.expose(device, [35, 36])` inside the `with` block to iterate over two RGBA images without rendering earlier frames.
- **Render the movie.** Replace the last line with `edit.render(device, "out/turn.mp4")`. Silent MP4 output requires FFmpeg with libx264 on your path or in `MONUMENT_FFMPEG`.

## Keep motion continuous

Each [`Take`](../monument/sequence.py) names a shot and specifies its length in frames, scene builder and camera function. Adjacent takes can reuse a set by sharing the same builder. See [the two angles on a swinging pendulum](../tools/pendulum.py).

| Use | For |
| --- | --- |
| `f.t` | Seconds since the film began. The pendulum keeps swinging across cuts. |
| `f.local` | Seconds since the shot began. |
| `f.u` | Fraction of the shot elapsed. The camera move restarts at each cut. |
| `f.tall` | Separate framing when height exceeds width. |

Monument samples motion several times per frame and can request frames out of order. Compute positions from time on each call. For simulations, [save the motion once and interpolate it](../examples/were-not-done/src/abbey_break.py).

## Customize the look

Use [`Scene`](../monument/geometry.py) to group shapes and [`Frame`](../monument/space.py) to control lights and focus. Y points up. Rotations use radians and camera angles use degrees.

For custom shading, the [observatory](../monument/examples/orrery.py) loads [WGSL fragments](../monument/examples/shaders) with [`Program`](../monument/program.py). Run `python -m monument demo out/orrery.png --still 11` to try it ([preview](orrery.png)). The [film](../examples/were-not-done/src/engine.py) adds textures and replaces entire shader stages.

## Reuse a shader across sets

[Star to Star](../examples/star-to-star/revelation.py) adds the film’s disc and a small orbit pass to the default renderer. From the repository root, the program can be assembled without opening a device.

```python
from pathlib import Path
from monument import Program

root = Path("examples/star-to-star")
base = Program(light=(0, 5, 8, 9, 10, 11))
program = base.with_modules([
    root / "src/shaders/voyage_galaxy_lens.wgsl",
    root / "preview/orbit_lens.wgsl",
])
source = program.source(*program.stages)
```

Pass the exact `*_geo.wgsl`, `*_surface.wgsl` and `*_lens.wgsl` files you want. Group all stages for one module in the same call. The first occurrence determines module order. Each file has helper declarations followed by `// BODY` and the code to insert into the pass. The new program captures the selected text. Rebuild it after editing a file. The base program and shader directories remain unchanged.

Binding 4 requests the periodic noise texture and 11 requests the volume. Both use the `materials` extra and load on first use, independently of surface maps and light probes. A film-specific set of maps belongs with the examples in [filmkit](../examples/filmkit/README.md). The engine handles texture upload, shader composition and exposure.

## Tested setup

The film previews were checked with Python 3.14, NumPy 2.5.5 and wgpu 0.33.0 on Windows. The [production requirements](../examples/were-not-done/requirements.txt) record the full environment for We’re Not Done. Walking Still and Star to Star only need `.[materials]`.

## Tests

Run `python -m unittest discover -s tests` from the repository root. Set `MONUMENT_GPU_TESTS=1` to include offscreen renders.
