# Sending less work to the GPU

The office sequence in `floors` contains 280,360 instances. Of these, 193,932 inherit a transform. Most of the transforms position buildings and furniture once. Only 1,060 rows need updates during the shot.

A full upload wrote 35,886,080 bytes of instance data per shutter sample. The motion planner sends 135,680 bytes in two writes for the same view. The camera, textures, shader math and sample count stay the same.

## Try it

Follow the [film setup](../examples/were-not-done/README.md) through preparation of materials and Earth data. Run the benchmark from the example directory. There is no audio or encoder in this measurement.

```sh
python extras/benchmark.py --compare --frames 15 --samples 2 --width 640 --json out/run.json
```

The [harness](../examples/were-not-done/extras/benchmark.py) alternates which mode runs first by shot. Each mode builds the same scene and warms up with two full exposures. It then samples fifteen instants in the second half of the shot, using the same two shutter samples and a 1024-pixel directional shadow map. Each measurement includes the camera and pose, command submission, shading, post-processing, synchronization and readback to a CPU frame. It excludes scene construction, pipeline creation, hashing and encoding.

**Reference** uses direct draws. For a scene with transform groups, a no-op event requests the existing full pose and full upload path. **Optimized** allows precomposed transforms, sparse writes and reusable draw lists. This is a controlled comparison inside the current renderer. The reference mode still shares the new allocation path.

## Results on one workstation

Windows, AMD Radeon PRO W6800, Vulkan, Python 3.14, NumPy 2.5.5 and wgpu-py 0.33.0. Gate 640 × 360. The table gives median milliseconds per finished frame and updated instance bytes per sample. All 120 RGBA frames matched between modes. The [complete timing samples and hashes](benchmark.json) are included.

| Take | Direct ms | Optimized ms | Direct bytes | Optimized bytes |
| --- | ---: | ---: | ---: | ---: |
| `wisdom` | 7.93 | 7.92 | 0 | 0 |
| `supporters` | 28.44 | 19.27 | 9,886,208 | 168,704 |
| `iron` | 15.72 | 12.53 | 18,105,216 | 765,440 |
| `via` | 17.04 | 6.52 | 4,751,104 | 0 |
| `fleet` | 19.95 | 16.06 | 3,328,000 | 1,505,920 |
| `freedom` | 22.41 | 8.41 | 3,766,400 | 3,766,400 |
| `goldglass` | 14.36 | 8.88 | 311,680 | 308,736 |
| `floors` | 86.06 | 8.47 | 35,886,080 | 135,680 |

A sculpted head with a short draw list (`wisdom`) saw almost no change. Arbitrary events on the Berlin wall (`freedom`) still require a complete upload, though the draw list can be replayed. A nearly static city benefits from both changes. GPU load, drivers, scene selection and resolution all matter. These are small-frame timings. They cannot predict the cost of a full UHD movie.

A separate migration check compared the actual pre-extraction renderer with the shared package. The same 120 sampled frames matched bit for bit. The office median went from 85.60 to 9.26 ms in that run. Two of the other scenes were slightly slower, including the stadium at 31.03 to 32.87 ms and the fleet at 20.93 to 21.70 ms. Timing variation is one reason the public harness records every measurement and checks output bytes.

## What changed

- [Mesh packing](../shared/monument/geometry.py) counts instance records and allocates one contiguous array. A fixed branch is multiplied once. A callable transform marks its descendants as moving.
- The planner groups nearby rows. It splits at large gaps, saving the largest gaps first, and limits each sample to eight writes. A 128-byte row means a gap of 256 unused rows saves 32 KiB.
- [The backend](../shared/monument/engine.py) records immutable draw sequences in WebGPU render bundles. The referenced buffers still receive current uniforms and transforms. Closing a set discards its bundles.
- A per-scene event is allowed to modify arbitrary records. The engine takes the conservative full-upload path for those scenes. Direct commands remain available through `MONUMENT_BUNDLES=0`.

## Why keep Python

The raster, material, light, atmosphere and lens work runs as WGSL. The native WebGPU implementation already uses Rust through wgpu-native. A second native layer would introduce packaging, ownership and buffer-lifetime work at a new boundary.

The first useful change was to skip unchanged transforms and uploads. Rewriting the same redundant loop would still leave the transfer cost. Python remains useful for changing an individual rig or generating a set. A future native kernel should have a measured CPU bottleneck, a contiguous array interface and a pixel-equivalence test. For a high-resolution bottleneck in shading, profile the GPU passes first.
