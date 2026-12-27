# Monument

An offline 3D renderer for making films in code. Python describes the sets, camera moves and cut points. WGSL shades the world and integrates the lens. One scene can be photographed repeatedly, from a different angle, at a different resolution or on a different clock.

![A brass armillary sphere with enamel rings and a moving moon, rendered in Monument](docs/orrery.png)

The observatory above ships with the engine. Its geometry, lighting, camera and two custom shader fragments fit in [one example](shared/monument/examples/orrery.py). You can render it offline without any production assets.

## Make the first picture

Use Python 3.12 or newer in a fresh virtual environment. The reference workstation uses Python 3.14 and Vulkan. Rendering needs a WebGPU adapter supported by wgpu-native. A desktop window is unnecessary. For MP4, install FFmpeg with libx264 on your path or set `MONUMENT_FFMPEG`.

```sh
python -m pip install .
python -m monument doctor
python -m monument demo out/orrery.png --size 1280 --samples 48 --still 11
```

`doctor` compiles the shaders, draws a test object and reads pixels back. For an animation or a second camera layout, run one of these commands.

```sh
python -m monument demo out/orrery.mp4 --size 960 --frames 144 --fps 48 --samples 8
python -m monument demo out/portrait.png --vertical --size 960
python tools/pendulum.py out/pendulum.mp4
```

The [pendulum](tools/pendulum.py) is the smallest complete film here. Two cuts share one physical clock. The bob keeps moving across the edit while the camera changes position. Copy that file to start a new piece.

## How it works

```python
from monument import Projector, Scene, Take, Timeline, mat
from monument.space import Y

def set_piece():
    scene = Scene()
    with scene.scope(lambda f: Y(1.7 * f.t)):
        scene.box((0, 0, 0), (1.3, 1.3, 1.3), mat("bd874b", metal=0.8, rough=0.28))
    return scene

def camera(f):
    f.camera((1.1, 0.9, 3.8 - f.u), (0, 0, 0), fov=38)
    f.lamp(0, (-2, 1, 2), (10, 7, 4), radius=0.4)

cut = Timeline([Take("turn", 72, set_piece, camera, samples=8)], fps=24)
with Projector(960, 540) as device:
    cut.render(device, "out/turn.png", still=36)
```

Change the last line to `cut.render(device, "out/turn.mp4")` for three seconds of animation. `f.t` is absolute time in seconds. `f.u` is progress through the current take. Both are evaluated again at each shutter sample. [The rendering guide](docs/RENDERING.md) explains the scene graph, lens, shader hooks, output and cache.

## A production with 155 shots

[We're Not Done](examples/were-not-done/README.md) runs 175 seconds at 60 fps. Two cameras cover 10,500 frames each. The 9:16 camera can change its position, focal length and subject framing. The production also includes a 35-shot, 30-second recut.

| What to inspect | Start here |
| --- | --- |
| Europe appears inside a gold visor as the camera pulls back | [Ten-second pass breakdown](examples/were-not-done/extras/visor.py) and [reflection rays](examples/were-not-done/src/shaders/sunshade_lens.wgsl) |
| The sky, the horizon and the reflection share a planet | [Orbital frame](examples/were-not-done/src/terra.py) and [Earth integration](examples/were-not-done/src/shaders/terra_lens.wgsl) |
| Buildings stay still while a small fraction of a city moves | [Motion planner](shared/monument/geometry.py) and [pixel-checked benchmark](examples/were-not-done/extras/benchmark.py) |
| A rigid-body simulation must agree across cameras and shutter samples | [Berlin wall bake](examples/were-not-done/src/abbey_break.py) |
| A moving colour edge follows syllables, even between frames | [Lettering](examples/were-not-done/src/words.py) and [pixel probes](examples/were-not-done/src/legibility.py) |

The film includes its scene code, timing, credited geometry and preparation scripts. The recording and lyric sheet remain separate. The entire core, the observatory, the pendulum and the untextured visor can run without fetching production data. See the [film guide](examples/were-not-done/README.md) for additional inputs and [rights and credits](RIGHTS.md) before distributing anything.

## Engineering notes

- [Why a custom renderer, and where Blender fits](docs/adr/0001-offline-renderer.md)
- [Benchmark method, results and the Rust decision](docs/PERFORMANCE.md)
- [Core vocabulary and project boundary](CONTEXT.md)
- [Rendering and extension points](docs/RENDERING.md)

## Tests

```sh
python -m unittest discover -s tests
```

Set `MONUMENT_GPU_TESTS=1` to include offscreen comparisons of WebGPU render bundles against direct draws and a portrait exposure using the example material. The other tests cover motion, cuts, shader assembly, invalidation and safe output without opening a GPU. The film has a [separate test suite](examples/were-not-done/README.md#checks).
