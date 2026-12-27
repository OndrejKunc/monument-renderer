# Vocabulary

| Term | Meaning |
| --- | --- |
| Scene | Geometry, instance groups and animation callbacks for a set. A scene can serve several camera angles. |
| Rig | A function that chooses camera, focus and lighting at one sampled instant. |
| Frame | The mutable state passed to a rig and to the scene callbacks for **one** shutter sample. |
| Take | A named run of frames with a scene factory, a rig and an exposure policy. |
| Timeline | A sequence of takes, an integer frame rate and half-open cut intervals. |
| Program | The ordered WGSL stages, resource bindings and optional material provider for a project. |
| Projector | The owner of a WebGPU device and its render targets. It exposes the current scene and returns an RGBA8 image. |
| Gate | The width and height at which the camera and its optics are evaluated. |
| Negative | A silent, high-quality intermediate for an individual take in the film example. |
| Print | The finished edit, which can add lettering, audio and delivery-specific encoding. |

The reusable package lives in [shared/monument](shared/monument). It has no dependency on a song, named landmark, film timeline, particular data download or publishing account. Film modules can import the core. The dependency never runs the other way.

The large example preserves its own `Shot` representation with absolute cut times, shared sets and a pulse envelope. It uses the same [sample clock](shared/monument/sequence.py), geometry planner, GPU backend and post stages as `Timeline`. A small project can use the core without adopting the example's directory layout.
