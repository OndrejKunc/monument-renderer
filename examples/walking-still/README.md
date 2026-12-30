# Walking Still

A traveller steps off the wing of a biplane and onto the Moon. At frame **5199** the leading boot touches lunar dust while the other foot is still on the wing. Compare frames 5193 and 5205 to see how the two sets meet.

The film follows one continuous walk through 24 sets, from a pool at dawn to a distant shore. The visual sequence runs for 13,632 frames at 60 fps (3 min 47.2 s). The recording, lyrics, end card, face reference images and finished footage stay outside this example.

<p>
  <img src="fire.png" width="32%" alt="A traveller lights a torch from a burning tree">
  <img src="moon.png" width="32%" alt="A boot crosses from a biplane wing to lunar soil">
  <img src="galaxies.png" width="32%" alt="The traveller and his guide above the spiral galaxy">
</p>

Recreate the three previews with `python examples/walking-still/render.py --frames 1814 5199 11019 --size 360 640 --samples 8 --shadow 2048`.

## Render the step

From the repository root, use Python 3.12 or newer in a virtual environment and a GPU supported by WebGPU.

```sh
python -m pip install -e ".[materials]"
python -m monument doctor
python examples/walking-still/render.py --frames 5193 5199 5205
python examples/walking-still/render.py --frames 5193 5199 5205 --size 360 640
```

Open `examples/walking-still/out/` and compare `05199-flight-moon.png` in the `640x360` and `360x640` folders. The portrait camera changes its viewing angle to keep both boots in frame. Both views use the same moment of foot contact. The first run builds local caches for faces and other procedural textures.

For a one-second silent MP4, install FFmpeg with libx264 on your path or set `MONUMENT_FFMPEG` to the executable. The stop frame is exclusive.

```sh
python examples/walking-still/render.py --range 5169 5229 --movie
```

- `--list` prints the frame numbers and overlaps for each set without opening the GPU.
- `--shot fire` renders the middle frame of the fire sequence. Add `--movie` to render that whole interval. Use `--range 0 13632 --movie` for the full walk.
- `--small --samples 1` reduces geometry where available and uses one shutter sample. Try `--size 1920 1080 --shadow 2048 --samples 16` after choosing a frame. Large sets can contain millions of triangles.
- `--out PATH` chooses the directory above the resolution folders. A PNG with two set names is inside an overlap.

## Follow the motion

| Frame | What to watch | Where to change it |
| ---: | --- | --- |
| 0 | Footprints disturb a spiral reflected in a pool. | [Water contacts](src/springs.py) and [reflection](src/shaders/pond_lens.wgsl) |
| 1814 | Fire follows the forks of a struck tree. | [Fire and smoke](src/pyre.py) |
| 5199 | A cloud front reveals the Moon under the leading boot. | [Gait](src/walker_stride.py), [pose](src/walker_pose.py) and [depth ordering](src/transition.py) |
| 6250 | Commuters pass on a wet street at different speeds. | [Pedestrians](src/future_walk.py) |
| 11019 | The traveller follows the winged guide above the galaxy. | [Space sequence](src/beyond.py) and [spiral generator](../filmkit/galaxy.py) |
| 13302 | The traveller looks at his companion. She takes the lead. | [Final steps](src/coda.py), [wide camera](src/camera.py) and [portrait camera](src/portrait.py) |

The [clock](src/score.py) converts time to a continuous step count. One ordinary step advances the ground by 68 cm. To change the pace, edit the time and step pairs in `_MARKS`. The [camera and rig](src/film.py) evaluate the same clock for each shutter sample. During a transition, [the renderer](render.py) photographs both sets at the same instant and uses the fourth channel for depth ordering. This lets a single foot cross the boundary before the rest of the body.

The [offline preview](../filmkit/preview.py) uses reduced materials, lighting probes and a procedural Earth. Skin detail is generated locally. Without the recording, the guide's iris follows the scripted gestures with no additional voice modulation. The previews differ from the original production in those details.

## Check a change

Run `python -m unittest discover -s examples/walking-still/tests`. The tests cover the step cycle, contact with water, the timing of the handover and all 13,632 output positions with a substitute camera. For a visual check, render frames 5193, 5199 and 5205 at the same sample count before and after your edit.

## Credits

- The two fictional adult travellers and the sculptor’s hand use fitted geometry derived from **Human Base Meshes 1.4.1** by Dan Ulrich, Blender Studio and contributors ([CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)). See the [actor notice](assets/walker/NOTICE.md) and [hand notice](assets/history/NOTICE.md).
- The data used in this project was obtained from [mocap.cs.cmu.edu](https://mocap.cs.cmu.edu/). The database was created with funding from NSF EIA-0196217. The walking curves were fitted from five takes via Bruce Hahne’s [2010 BVH conversion](https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871). The actor notice lists the takes.
- The film rotates, resamples, deforms and relights Alpine and Norwegian elevation grids from [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/). Norway terrain data © Kartverket under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Europe terrain data produced using Copernicus data and information funded by the European Union – EU-DEM layers. Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. [Source acknowledgments](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
- The offline Earth uses [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) geography. [Poly Haven](https://polyhaven.com/license) provides the CC0 materials and lighting probes. [We’re Not Done](../were-not-done/CREDITS.md#surfaces-and-lighting) lists the individual works and artists and supplies the terrain tools, spacesuit components and lighting shaders. The spiral generator is shared with [Star to Star](../star-to-star/README.md).

See [rights and attribution](../../RIGHTS.md) for reuse of code and production data.
