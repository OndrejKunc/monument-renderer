# Star to Star · Revelation

A wave of light spreads from a single world. As the camera pulls back, pairs of bright lines trace journeys between the newly lit stars.

![The wave has crossed half of the spiral, with warm routes connecting the first settlements.](orbit.png)

This is a standalone adaptation of one shot from *Star to Star*. It keeps the film’s star positions, routes and volumetric dust, with one continuous orbit in place of the adjoining close-ups. The shot has 261 frames at 60 fps. All geometry and textures are generated locally.

## Render the orbit

Run from the repository root with Python 3.12+ and a WebGPU adapter.

```sh
python -m pip install -e ".[materials]"
python examples/star-to-star/revelation.py --frame 130 --size 960 540 --samples 12
python examples/star-to-star/revelation.py --frame 84 --size 360 640
python examples/star-to-star/revelation.py --movie
```

The first command after installation reproduces the preview. Look in `examples/star-to-star/out/960x540/`. The first run builds a 4096 × 4096 density map in `.cache/`. The last command needs FFmpeg with libx264 and writes a silent MP4 under `out/640x360/`. Use `--samples 1` for a draft.

## Change the shot

- Start in [revelation.py](revelation.py). The timeline begins at zero. The camera restores the original time in seconds so the particles ignite at the right moment.
- Change `HOME` or `FLIGHT` in [voyage_sky.py](src/voyage_sky.py) to move the origin or adjust the speed of the wave. Compare frames 30, 130 and 230.
- [The density field](../filmkit/galaxy.py) supplies old stars, young clusters, dust and nebulae. [The lens](src/shaders/voyage_galaxy_lens.wgsl) integrates them along each sightline. [The orbit pass](preview/orbit_lens.wgsl) connects this lens to Monument’s default lighting.
- The [same field in Walking Still](../walking-still/README.md) appears in a reflection at the start of the walk and surrounds the character much later.
