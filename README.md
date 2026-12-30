# Monument

An offline 3D renderer for Python and WebGPU. Describe a shot to a coding agent or write it yourself. Keep the scene, camera and edit in Git, inspect individual frames, then render a silent film on your GPU.

<p>
  <img src="examples/walking-still/fire.png" width="32%" alt="A traveller lights a torch from a burning tree">
  <img src="examples/walking-still/moon.png" width="32%" alt="A boot crosses from a biplane wing to lunar soil">
  <img src="examples/walking-still/galaxies.png" width="32%" alt="The traveller and his guide above the spiral galaxy">
</p>

*Walking Still* · [Render these three frames](examples/walking-still/README.md) from one continuous walk through 24 sets.

## Run the demo

Use Python 3.12+ in a virtual environment and a GPU with WebGPU support. Run from the repository root.

```sh
python -m pip install -e .
python -m monument doctor
python examples/rings.py
```

Open [the six reference frames](docs/rings.png) and compare them with `out/rings/frames.png`. To make both movies, install FFmpeg with libx264 and run `python examples/rings.py --movie`.

## Choose a starting point

| Example | What to borrow |
| --- | --- |
| [Brass rings](examples/rings.py) | One scene, six previews and independent wide and portrait framing. |
| [Pendulum](tools/pendulum.py) | A continuous swing across a cut. |
| [Observatory](monument/examples/orrery.py) | A custom metal finish and animated geometry. [Preview](docs/orrery.png) |
| [Star to Star](examples/star-to-star/README.md) | Combine two shader modules to fly over a spiral of stars, dust and glowing routes. |
| [Walking Still](examples/walking-still/README.md) | Keep a foot planted as the ground, costume and lighting change beneath it. |
| [Are Yours Still Alive?](examples/are-yours-still-alive/README.md) | A speaking projection, an iris around a star and a welding line on a [57-shot timeline](examples/are-yours-still-alive/score/monument.tsv). |
| [We’re Not Done](examples/were-not-done/README.md) | A 155-shot production with separate crews working on [Venice](examples/were-not-done/src/venezia.py), [Paris](examples/were-not-done/src/paris.py) and [chip fabrication](examples/were-not-done/src/silicon.py). |

The first three examples use the base install. Try the galaxy and the lunar step from the same directory.

```sh
python -m pip install -e ".[materials]"
python examples/star-to-star/revelation.py
python examples/walking-still/render.py --frames 5193 5199 5205
```

The shots use local procedural textures and small material arrays. First runs build caches. The other films list their extra dependencies in their own guides. No recording is required for these previews.

## How to work with an agent

Open this repo in your coding agent and give it a brief like this.

> Make a three-second animation at 24 fps. Three brass rings spin around a blue sphere, then line up like a target. Show me frames 0, 36 and 71 in both widescreen and portrait.

1. **Build.** The agent writes a [Python script](examples/rings.py) for the scene, motion and cameras.
2. **Review.** Ask the agent to pull the portrait camera back 10% and verify that the wide frames stay identical. See the [six revised previews](docs/rings.png).
3. **Export.** Once you like the framing, ask for a silent MP4 in each format.

[Agent guide](AGENTS.md) · [Build a shot](docs/RENDERING.md) · [Shared film assets](examples/filmkit/README.md) · [MIT license](LICENSE) · [Rights and credits](RIGHTS.md)
