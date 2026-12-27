# Monument

**Monument is an offline 3D renderer for filmmakers and AI coding agents.**

We built Monument for the music video [*We're Not Done*](examples/were-not-done/README.md). We needed to frame 155 shots separately for 16:9 and 9:16 while keeping both versions in sync with the song.

Scenes, cameras and cuts are Python code. That let agents work on [Venice](examples/were-not-done/src/venezia.py), [Paris](examples/were-not-done/src/paris.py) and [chip fabrication](examples/were-not-done/src/silicon.py) in parallel. An agent can change one camera, render a single frame from the command line and show you the image and the Git diff without opening a 3D editor.

## When to use it

| Tool | Best fit |
| --- | --- |
| **Monument** | Animating in code, testing cuts frame by frame and rendering multiple versions as PNGs or silent MP4s. |
| **Blender** | Hands-on modeling, rigging and character animation. We used Blender for the [Berlin Wall simulation](examples/were-not-done/src/abbey_bullet.py). |
| **Unreal Engine** | Staging shots in a real-time viewport or building interactive worlds. |

## Try a camera change

Use Python 3.12+ and a GPU with WebGPU support. Run from the repository root in a virtual environment. The demo includes all assets.

```sh
python -m pip install -e .
python -m monument doctor
python -m monument demo out/wide.png --still 11
python -m monument demo out/tall.png --still 11 --vertical
```

Give your agent this task for [`orrery.py`](shared/monument/examples/orrery.py#L146).

> Move the portrait camera 10% farther back. Render frame 11 again in both formats. Show me the before and after. Verify that every pixel in the wide shot stayed the same.

![The demo scene, a brass armillary sphere in an observatory](docs/orrery.png)

[Build a shot](docs/RENDERING.md) · [Render the astronaut’s visor](examples/were-not-done/README.md) · [Rights and credits](RIGHTS.md)
