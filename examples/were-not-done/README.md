# We're Not Done

At 2:49 the camera pulls back. Europe at night turns out to be a reflection in an astronaut’s visor. The [wide and portrait cameras](src/eva_camera.py) follow different paths through [the same set](src/spacewalk.py). The [visor shader](src/shaders/sunshade_lens.wgsl) traces the reflection back to [Earth](src/shaders/terra_lens.wgsl).

## Render the helmet

Use a fresh Python 3.14 environment and a WebGPU adapter. Start in the repository root. These two stills need no film downloads, audio or encoder.

```sh
python -m pip install -r examples/were-not-done/requirements.txt
python -m pip install --no-deps -e .
cd examples/were-not-done
python extras/visor.py out/wide.png --look geometry --time 2.85
python extras/visor.py out/tall.png --look geometry --time 2.85 --vertical
```

All commands below run from this example directory. `--time` uses seconds within the ten-second demo. Try `--look normals` to see the surface directions.

## Render a finished shot

Install FFmpeg with libx264 and ffprobe on your path, or set `MONUMENT_FFMPEG` and `MONUMENT_FFPROBE`. The first three commands prepare [Poly Haven](https://polyhaven.com/) textures and lighting and [Earth data](assets/terra-credits.md). The last two render a silent breakdown and the original shot.

```sh
python src/optics.py fetch
python src/terra_sources.py --fetch
python src/terra_map.py
python extras/visor.py out/visor.mp4 --size 960 --samples 6
python src/render.py expose --shots goldglass --cache trial --size 640 --spp 2
```

Find the shot in `.cache/trial/640x360/goldglass.mp4`. Add `--vertical` for portrait. Choose any of the 155 names in the [shot list](score/negative.tsv). The [edit](src/edit.py) runs at 60 fps for 175 seconds.

Repeating a command reuses verified shots. After an edit, choose a new `--cache` name or use `--force` to replace the selected shots. The [Berlin Wall simulation](src/abbey_break.py) ships with the film. Only rebaking it requires Blender.

## Rebuild the edit

The recording, lyrics and finished videos are excluded. For a different song, start with [your own timeline](../../docs/RENDERING.md). To reproduce this edit, supply the matching files locally.

| File | Format |
| --- | --- |
| `inputs/score.wav` | 175 seconds of stereo 16-bit PCM at 48 kHz |
| `inputs/lyrics.tsv` | UTF-8, an `English` header and 53 lines matching [the word timings](score/words.txt) |

Render a short preview first. Add `--clean` to omit the lettering and skip the lyric file.

```sh
python src/render.py build --cache preview --size 640 --spp 2 --start 8.4 --end 11.2 --output proof.mp4
```

<details>
<summary>Full 4K renders and the 30-second cut</summary>

These commands can take hours. If you change the cameras or timing, run `python src/foreground.py` and update the shot list first.

```sh
python src/render.py build --cache cinema --size 3840 --edition --press --rate 13 --output Cinema/wide.mp4
python src/render.py build --cache cinema --size 3840 --vertical --edition --press --rate 13 --output Cinema/portrait.mp4
python src/master.py 4k
python src/master.py vertical4k
python src/single.py --uhd --rate 13
python src/youtube.py film
python src/youtube.py short
```

The scripts write local files without uploading them.

</details>

<details>
<summary>Tests and benchmarks</summary>

```sh
python -m unittest discover -s src -p test_project.py
python -m unittest discover -s src -p typecheck_mesh.py
python -m unittest discover -s extras -p test_negative.py
python extras/benchmark.py --compare --frames 15
```

The [benchmark](extras/benchmark.py) needs the downloaded data. It compares two ways of drawing the same frames in Monument and checks pixel equality. [Sample results](../../docs/benchmark.json) include timings and hashes for eight shots.

</details>

[Credits](CREDITS.md) · [Earth data](assets/terra-credits.md) · [Venice map](assets/lagoon-credits.md) · [Rights](../../RIGHTS.md)
