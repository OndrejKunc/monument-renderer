# We're Not Done

A 175-second animated music video built from 155 timed shots. The wide and portrait cameras both run at 60 fps. A second edit reorders 35 shots for a 30-second vertical piece. This directory holds the project-specific code for that edit and the data needed to rebuild the sets.

**Start with the helmet.** You can render the bare geometry of an actual production shot before downloading the material library or supplying any audio.

## Setup

Start at the repository root in a fresh virtual environment. The production requirements are pinned for Python 3.14. For movies, make FFmpeg with libx264 and ffprobe available on your path. You can also set `MONUMENT_FFMPEG` and `MONUMENT_FFPROBE` to full executable paths. The original renders used Vulkan on Windows with a Radeon PRO W6800. Allow substantial memory and disk space for the full production. Start small to check your adapter.

```sh
python -m pip install -r examples/were-not-done/requirements.txt
python -m pip install --no-deps .
python -m monument doctor
cd examples/were-not-done
python extras/visor.py out/clay.png --look geometry --size 960 --time 2.85
python extras/visor.py out/normals.png --look normals --size 960 --time 2.85
```

All remaining commands run from **this example directory**. The first draw can take longer while the driver compiles the shaders. Use `--vertical` for the other camera path.

## From the night sky to a helmet

At 168.435 seconds the shot changes from the homeward flight to the surface of an orbital visor. The reflected rays sample the same spherical Earth used by the exterior camera. The Earth view occupies almost the entire screen at first. The moving lens reveals a curved visor, its gasket, a work suit and a station.

- [eva_camera.py](src/eva_camera.py) defines the two optical tracks, the coordinate frame and the turn of the head. [spacewalk.py](src/spacewalk.py) builds the set.
- [sunshade_surface.wgsl](src/shaders/sunshade_surface.wgsl) packs the lens normal and a small residual. [sunshade_lens.wgsl](src/shaders/sunshade_lens.wgsl) reconstructs the normal and reflects the viewing ray into [terra_lens.wgsl](src/shaders/terra_lens.wgsl).
- [visor.py](extras/visor.py) resamples the two adjacent takes in both directions. The wipes reveal matching 3D exposures. One pass sets the night-light contribution to zero. The final pass restores it.

Fetch the credited inputs once. [The Earth manifest](src/terra_sources.py) checks sizes and SHA-256 digests, including the selected TIFF overviews. [The material library](src/optics.py) packs surface maps and HDR probes into arrays. These commands need a network connection for missing source data. The renderer reads the resulting local cache.

```sh
python src/optics.py fetch
python src/terra_sources.py --fetch
python src/terra_map.py
python extras/visor.py out/visor.mp4 --size 960 --samples 6
```

For the presentation version, use `--size 1920 --samples 48`. The ten-second breakdown is silent and is a separate demonstration of the production camera. `--look final` renders the fully shaded camera path. `--look night` leaves city lights disabled.

## Expose a silent shot

Find shot names and frame intervals in [score/negative.tsv](score/negative.tsv). [edit.py](src/edit.py) joins the reels, maps cuts to integer frames and samples the pulse envelope. [engine.py](src/engine.py) selects the film's shader modules, texture bindings and program. The [core](../../shared/monument) handles draw submission, exposure and lens processing.

```sh
python src/render.py expose --size 640 --spp 2 --shots wisdom --cache trial
python src/render.py expose --size 640 --spp 2 --shots fleet goldglass --cache trial
python src/render.py expose --size 640 --spp 2 --shots wisdom --cache trial --vertical
```

Open `.cache/trial/640x360/wisdom.mp4` in a player with AVC 4:4:4 support. Each negative is a silent intermediate. The first render of some sets builds local geometry, simulation or optical caches. The packaged wall-motion bake is found automatically. Rebaking a modified wall needs Blender with Bullet, accessible via `BLENDER_BIN` or the path.

Run the same command twice to verify reuse. Each newly exposed file has an adjacent receipt. Changes to the source fingerprint, gate, sample count, shutter or shadow settings invalidate it. If an existing negative has no valid receipt, choose a new `--cache` name. `--force` replaces the selected negatives. The `compose` action is for explicitly selected, already finished negatives. It checks duration and frame rate only. Keep proof and release caches separate.

## Reconstruct the edit

The recording, vocal text and final media files are external. The included `score/meter.npz` contains an analysed control envelope. [score/words.txt](score/words.txt) contains attack and release times. Neither can play the song. Silent exposures and geometry checks need neither of the following files.

| Local input | Required format |
| --- | --- |
| `inputs/score.wav` | The corresponding 175-second stereo mix, 48,000 Hz, signed 16-bit PCM, 8,400,000 sample frames |
| `inputs/lyrics.tsv` | A UTF-8 tab-separated file with an `English` header and 53 lines, one for each cue row |

An onset group separated by slashes belongs to a single word. The last number on each row is its release. The cue reader checks the word count on every line. Without text, timing tests use neutral syllables. A normal print requires the lyric file. `--clean` omits lettering. Set `MONUMENT_BYLINE` if a local delivery needs a different signature.

For another song, start with the [independent timeline](../../tools/pendulum.py). This edit's cut points, instrumental splice and checks are specific to its original recording.

For a short proof with the corresponding inputs in place, run the following command.

```sh
python src/render.py build --cache preview --size 640 --spp 2 --start 8.4 --end 11.2 --output proof.mp4
```

Use `--shots` only with `expose`. A print covers a continuous interval. When the shot order or framing changes, regenerate the foreground measurements with `python src/foreground.py` and review the exposure sheet. The production uses a separate sample count for each take and gate. Large foreground discs use higher precision where the GPU supports it.

### Full delivery

The following operations can run for hours. Start with the small proofs above. The film scripts create local files and do not upload them.

```sh
python src/render.py build --cache cinema --size 3840 --edition --press --rate 13 --output Cinema/wide.mp4
python src/render.py build --cache cinema --size 3840 --vertical --edition --press --rate 13 --output Cinema/portrait.mp4
python src/master.py 4k
python src/master.py vertical4k
python src/single.py --uhd --rate 13
python src/youtube.py film
python src/youtube.py short
```

The clean masters preserve the original 4:4:4 picture slices and PCM samples. The main upload file is UHD. The vertical upload uses a 1080 × 1920 Lanczos reduction of the portrait UHD exposures. The last drum is joined to the refrain with a short, sample-aligned stereo splice. `single.py` checks the correlation of the two decays. It will reject an unrelated recording.

For the other two gates, use `--size 1920` with the respective orientation and use `hd` or `vertical` in `master.py`. The full-length 30 fps web version uses a separately sampled shutter at 2560 × 1440 followed by a reduction to 1920 × 1080. Its local entry points are `python src/xpost.py expose` and `python src/xpost.py print`.

## Checks

```sh
python -m unittest discover -s src -p test_project.py
python -m unittest discover -s src -p typecheck_mesh.py
python -m unittest discover -s extras -p test_negative.py
```

The export scripts check frame counts, timestamp continuity, audio lag, subtitle colour and the correspondence of encoded frames to clean masters. To test the renderer itself with the downloaded materials, run the [benchmark](../../docs/PERFORMANCE.md).

```sh
python extras/benchmark.py --compare --shots via floors --frames 15
```

## Sources

See [credits](CREDITS.md), [Earth data](assets/terra-credits.md), the [Venice map notice](assets/lagoon-credits.md) and [repository rights](../../RIGHTS.md). The map extract is [included separately](assets/lagoon-plan.npz). Geometry, simulated lighting and geographic source data have distinct provenance. Preserve the applicable credits and data notices in derived work.
