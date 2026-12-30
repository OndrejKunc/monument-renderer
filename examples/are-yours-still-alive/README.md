# Are Yours Still Alive?

Earth’s AI makes first contact with an intelligence built around another star. Its first question is about us.

**A short film by Ondřej Kunc, made with GPT-6.3 Astra.** This example includes the 3D scenes, shaders and camera moves for the film. The [cut list](score/monument.tsv) covers 8,841 frames at 60 fps, including a final hold on black. The original recording, lyrics, title overlays and finished film stay outside the repository.

![Earth’s voice, the stellar machine and an automated factory. Three portrait frames rendered by the example.](frames.png)

## Render a shot

From the repository root, use Python 3.12 or newer and a WebGPU-capable GPU.

```sh
python -m pip install -e ".[materials]" freetype-py shapely
python examples/are-yours-still-alive/render.py --frames 350 824 5118
python examples/are-yours-still-alive/render.py --movie --range 820 844
```

Open `examples/are-yours-still-alive/out/640x360/`. The second command renders three stills. The last one writes a silent MP4 and needs FFmpeg with libx264. Frame ranges exclude the last number.

Use `--list` for shot names, `--shot reply` for the stellar machine or `--gallery` for one still per image shot. The image above uses `--frames 350 824 5118 --size 360 640 --samples 12 --shadow 2048`. For production sampling use `--size 3840 2160 --shadow 4096 --samples 0`. Start small, as some sets contain millions of triangles.

## Inside the shot

- [The camera](src/film.py) evaluates motion at each shutter sample. [The final close-up](src/ending.py) adds six frames inside the last word while keeping both ends at normal speed.
- [The stellar iris](src/solar_iris.py) and [the orbital port](src/worlds_port.py) use instanced geometry. [The foundry](src/field_auto.py) gives each welding arm its own work area.
- [The offline material set](../filmkit/preview.py) uses reduced texture arrays and procedural Earth colours. The full production used larger maps. The scalar light curve drives animation without audio.

## Credits

Shared scene code, fonts, Mont Blanc relief and the orbital shaders come from [We’re Not Done](../were-not-done/CREDITS.md). The [film credits](../were-not-done/assets/terra-credits.md) cover the full Earth maps. The offline coastlines and city positions are derived from [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/). Reduced material and radiance layers come from [Poly Haven](https://polyhaven.com/license) (CC0). Mesh measurements use Human Base Meshes 1.4.1 by Dan Ulrich, Blender Studio and contributors (CC0). See [rights and attribution](../../RIGHTS.md).
