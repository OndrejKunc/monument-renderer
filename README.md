# Monument

**An offline 3D renderer for AI coding agents.** Describe a shot to your agent. It writes Python, and Monument renders the result on your GPU.

We built Monument to animate 155 shots for [*We're Not Done*](examples/were-not-done/README.md). Agents worked on [Venice](examples/were-not-done/src/venezia.py), [Paris](examples/were-not-done/src/paris.py) and [chip fabrication](examples/were-not-done/src/silicon.py) in parallel. The 16:9 and 9:16 versions needed different camera framing and identical timing.

[**Are Yours Still Alive?**](examples/are-yours-still-alive/README.md) is a first-contact film by Ondřej Kunc, made with GPT-6.3 Astra. Render the speaking projection, an iris around a star or a welding line from the [57-shot timeline](examples/are-yours-still-alive/score/monument.tsv).

## When to use it

| Tool | Best fit |
| --- | --- |
| **Monument** | Versioning scenes and cuts in Git, previewing specific frames and rendering variations without a 3D editor. |
| **Blender** | Hands-on modeling, rigging and character animation. We used Blender for the [Berlin Wall simulation](examples/were-not-done/src/abbey_bullet.py). |
| **Unreal Engine** | Staging shots in a real-time viewport or building interactive worlds. |

## How to work with an agent

Open this repo in your coding agent and give it a brief like this.

> Make a three-second animation at 24 fps. Three brass rings spin around a blue sphere, then line up like a target. Show me frames 0, 36 and 71 in both widescreen and portrait.

1. **Build.** The agent writes a [Python script](examples/rings.py) for the scene, motion and cameras.
2. **Review.** Ask the agent to pull the portrait camera back 10% and verify that the wide frames stay identical. See the [six revised previews](docs/rings.png).
3. **Export.** Once you like the framing, ask for a silent MP4 in each format.

## Run the demo

Use Python 3.12+ in a virtual environment and a GPU with WebGPU support. Run from the repository root.

```sh
python -m pip install -e .
python -m monument doctor
python examples/rings.py
```

Open `out/rings/frames.png`. For both movies, install FFmpeg with libx264 and run `python examples/rings.py --movie`.

[Agent guide](AGENTS.md) · [Build a shot](docs/RENDERING.md) · [MIT license](LICENSE) · [Film assets and credits](RIGHTS.md)

![Three brass rings align around a blue sphere. Frames 0, 36 and 71 in widescreen and portrait.](docs/rings.png)
