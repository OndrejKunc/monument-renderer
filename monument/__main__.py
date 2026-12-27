"""Small, offline commands for the renderer. The film has its own entry points."""

import argparse
import importlib.metadata
import os
import platform
import shutil
import sys


def doctor():
    """Exercise a real WebGPU adapter, the built-in shaders and a readback."""
    print(f"Python {platform.python_version()} on {platform.system()}")
    for dependency in ("numpy", "wgpu", "pillow", "mapbox-earcut"):
        try:
            print(f"{dependency} {importlib.metadata.version(dependency)}")
        except importlib.metadata.PackageNotFoundError:
            print(f"{dependency} missing")
    ff = os.getenv("MONUMENT_FFMPEG") or "ffmpeg"
    print("FFmpeg", "available" if shutil.which(ff) else "missing (MP4 only)")
    from . import Frame, Projector, Scene

    scene = Scene()
    scene.box((0, 0, 0), (1.2, 1.2, 1.2))
    with Projector(128, 96, shadow=256) as projector:
        print("Device", projector.adapter.info["device"], projector.adapter.info["backend_type"])
        projector.use(scene)

        def state(phase):
            f = Frame(0, 0, projector.aspect)
            f.camera((1.1, 1.2, 3.8), (0, 0, 0))
            return f

        image = projector.expose(state, 2)
        if image.shape != (96, 128, 4) or image[:, :, :3].max() == image[:, :, :3].min():
            raise RuntimeError("Adapter returned no visible geometry")
    print("Offscreen smoke test passed")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(
        prog="monument", description="Offline procedural film renderer"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Test the GPU, shader pipeline and frame readback")
    commands.add_parser("demo", help="Render a self-contained still or animation", add_help=False)
    if argv and argv[0] == "demo":
        from .examples.orrery import main as demo

        return demo(argv[1:])
    parser.parse_args(argv)
    return doctor()


if __name__ == "__main__":
    raise SystemExit(main())
