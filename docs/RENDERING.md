# How to build a shot

The fastest starting point is [tools/pendulum.py](../tools/pendulum.py). Install the package with `python -m pip install -e .` while editing the core. Keep a project’s own geometry, shader files, data and edit outside the installed package.

## 1. Build the set once

`Scene` batches by mesh identity. `box`, `cyl`, `hoop`, `link`, `beam` and `pipe` cover basic shapes. For arrays of identical objects, pass an `(N,4,4)` float32 array to `add` with one mesh. A custom `Shape` accepts positions, triangle indices, optional normals, UVs and vertex occlusion. Primitives such as `ball` and `drum` are cached. Treat cached objects as immutable.

```python
from math import sin
from monument import Scene, mat
from monument.geometry import ball
from monument.space import T, S, Y

scene = Scene()
brass = mat("cc9252", metal=.87, rough=.22)
with scene.scope(lambda f: Y(.8 * f.t)):
    scene.add(ball(), T(.7, 0, 0) @ S(.15), brass)
    with scene.scope(lambda f: T(.7, .3 * sin(2 * f.t), 0)):
        scene.add(ball(), S(.05), brass)
```

The coordinate system is right-handed with Y up. Local transforms multiply on the right. `T(...) @ S(...)` scales an object before translating it. Rotation helpers take radians. The camera takes degrees. Finish building the graph before calling `use`. The renderer packs instance matrices for the shader, then compiles a parent-first update list. A fixed child of a moving group still moves. A fixed branch is composed once.

Use a pure transform callback for most motion. An advanced `scene.events` callback receives `(frame, dynamic, base)` and can write any packed row. That flexibility requires a full instance upload. Keep material tags fixed for a bound scene. The renderer can specialize shader branches for the tags present at bind time.

## 2. Choose a clock

A `Take` has a name, an integer frame count, a zero-argument scene factory, a rig, samples per pixel and a shutter fraction. A `Timeline` maps frame indices to takes using exact cut boundaries. Adjacent takes that share the same factory object reuse the same scene. A request for a still jumps directly to its take.

For frame `i` the exposure centre is `i + 0.5`. The sample phase runs between −0.5 and 0.5. Multiply that phase by the shutter fraction and clamp the resulting instant to the current take. The shot never samples its neighbour.

| Value in a rig | Unit or meaning |
| --- | --- |
| `f.t` | Seconds since the edit began |
| `f.local` | Seconds since this take began |
| `f.u` | Normalized progress from zero to just below one |
| `f.ar` and `f.tall` | Aspect ratio and portrait flag |
| `f.pulse` | Optional scalar sampled from `Timeline(..., pulse=fn)` |
| `f.camera(eye, target, fov=38, roll=0, aperture=0, focus=None)` | Vertical field of view, roll, lens radius control and focus distance |
| `f.lamp(index, pos, color, radius)` | One of six local sources, with linear light intensity |
| `f.shade(index, spread, target, radius)` | One of two local shadow projections |
| `f.shadow` | Centre and radius of the directional shadow projection |

Keep animation a function of sample time. Requests can arrive out of order or repeat. Integrate simulations ahead of time and interpolate from a bake. An update that increments angle on every call will change speed with the sample count.

## 3. Expose and develop

1. `Projector.use` uploads the meshes and fixed instance rows, binds resources and discards the previous set.
2. Each sample updates the camera and moving groups. Shadow maps and the early depth pass feed the material pass. Selected fragments can skip the early pass when their silhouette depends on shading.
3. The light pass resolves the intermediate buffers into linear HDR. A subframe has its own time, pixel offset and lens sample. Repeated static draw commands use WebGPU render bundles.
4. The lens separates near and far defocus. `set_iris(True)` requests 32-bit additive targets on a sufficiently large, capable device. Its return value reports the actual format. The final passes combine highlights, grade the result and read back an RGBA8 array.
5. `Timeline.render` streams a silent H.264 MP4 or selects one frame for a PNG. It checks dimensions and frame count and replaces the destination only on success. Use `Timeline.expose(device, indices)` for a custom encoder or to inspect selected frames.

Use `with Projector(...) as device` to release resources on exception or at the end of a render. Create one device for a run of takes. For a small proof, reduce resolution and samples together. A 16:9 YUV 4:2:0 movie needs even dimensions. The demo CLI accepts a long edge divisible by 32.

## 4. Extend materials without forking the engine

The [orrery](../shared/monument/examples/orrery.py) uses the default passes and inserts its own WGSL. Its program looks like this.

```python
from pathlib import Path
from monument import Program

program = Program(
    folder=Path(__file__).with_name("shaders"),
    modules=("machining",),
    inserts=(("SURFACE_FINISH", "foot"),),
)
```

Use the directory from [the example](../shared/monument/examples/shaders) for that snippet. A module named `machining` can provide `machining_geo.wgsl`, `machining_surface.wgsl` or `machining_lens.wgsl`. Put helper functions before `// BODY` and the code for the insertion point after it. An optional `// NORMAL` separates normal updates in a geometry module. Insertions run in the declared order. An absent module, missing marker or invalid stage name fails before drawing.

A production can supply complete stages, explicit binding IDs and a texture provider. See [the film program](../examples/were-not-done/src/engine.py). [Common uniforms](../shared/monument/shaders/common.wgsl), defocus, sparks and post-processing stay in the shared package. Keep the CPU uniform layout and the WGSL structure in step.

## 5. Manage expensive work

The core has no persistent movie cache by default. `monument.cache.fingerprint` hashes an explicit mapping of logical names to source files. `record` stores a sidecar with settings, length and SHA-256 for an encoded file. `matches` checks both recipe and payload. The film uses these helpers to protect the per-shot negatives.

Set `MONUMENT_BUNDLES=0` to diagnose a driver with direct draws. `MONUMENT_BURST` limits the number of samples submitted before a queue drain. It defaults to four on Windows and zero elsewhere. Windows processes using the same `MONUMENT_SLOT` share a named mutex during bursts. These settings affect scheduling. They leave the requested number of shutter samples intact.
