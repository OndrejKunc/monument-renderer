# Make an animation with Monument

1. Follow [setup](README.md#run-the-demo) and run `python -m monument doctor` to check the GPU. New projects can start with the base install. Keep shared production looks in [filmkit](examples/filmkit/README.md) and individual cameras and scores with their films.
2. Start a Python file for the shot using [this minimal scene](docs/RENDERING.md), [two camera formats](examples/rings.py) or [two shots](tools/pendulum.py). Run your file with Python. The `demo` command always renders the observatory.
3. Use `f.t` for motion across cuts, `f.u` for progress within a shot and `f.tall` for portrait framing. Derive motion from time so frames can be rendered in any order.
4. Preview at 640×360 and 360×640. Reuse a `Projector` per size. Iterate over `edit.expose(device, [0, 36, 71], samples=2)` for a 72-frame timeline. Save RGBA arrays with `PIL.Image.fromarray` under `out/`. Inspect the frames and show them to the user.
5. For revisions, keep the same frame numbers and save new previews separately. Compare the pixels of any views that should stay unchanged.
6. Export with `edit.render(device, "out/film.mp4")` at the requested dimensions. Check duration, frame rate and framing. MP4 is silent and requires FFmpeg with libx264. Keep rendered movies, recordings and caches out of Git.
