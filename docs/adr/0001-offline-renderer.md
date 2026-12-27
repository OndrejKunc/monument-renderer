# 1. Keep the edit and the renderer programmable

Accepted for the 155-shot production.

## The constraint

At 2:49 the camera pulls away from a view of Europe at night. A gold rim enters the frame. The lights have been a reflection in a helmet all along.

To make that shot work, the surface normal, the orbit of the camera, the astronaut's head and the direction of every reflected ray have to agree throughout the move. The portrait camera follows its own path through the same scene. A still taken at frame 10,152 should show exactly the moment the editor will see at that frame in the movie.

The same problem recurs at smaller scales. A shadow crossing a façade, the moment a panel breaks, a camera rack and the last syllable of a chorus all depend on the same clock. A useful iteration might involve changing one formula and reviewing only a second of footage.

## Decision

Keep the cut list, geometry and motion as Python code. Pass a sampled state to WGSL for the camera, materials, lighting, atmosphere, reflections and optical finish. Draw to textures offscreen. Return completed frames to the encoder. Keep the intermediate files per take so the editor can reprint lettering and audio without exposing the scene again.

The GPU abstraction comes from wgpu-py and wgpu-native. We wrote the scene representation, motion planner, renderer passes, shaders, film optics and edit code. The underlying WebGPU implementation, GPU drivers, math libraries and encoders are existing tools.

## Where Blender helped

Blender did run in the production. Its Bullet solver handled the fractured wall in Berlin. A [background process](../../examples/were-not-done/src/abbey_bullet.py) produced transforms at 120 Hz. The [scene code](../../examples/were-not-done/src/abbey_break.py) interpolates that cache at the requested shutter times. The packed result lets both cameras see the same collapse. There is also an optional [Cycles calibration scene](../../examples/were-not-done/src/compare_cycles.py).

Using Blender for every final exposure was viable. For this edit we wanted direct control of the deferred buffers, scene-specific optical paths, shutter pattern and selective high-precision accumulation. Keeping that code in the same versioned source as the shot descriptions made the small review loop easy to script. A production based on character rigging, sculpting or artist-authored assets could reasonably make a different choice.

## Why we skipped an Unreal project

Unreal's interactive editor, Sequencer and Movie Render Queue are useful when a team wants to stage a world interactively. Here, all cameras, assets and interactions could be specified ahead of time. The review unit was a frame number or a shot name. A headless script could produce exactly that exposure, rebuild only its set, emit diagnostics and exit. It also kept project-specific GPU passes in short source files with no second representation of the edit to maintain.

This was a workflow decision. We did not perform a full-film speed comparison against Blender or Unreal.

## Costs

We own the material library, buffer layouts, memory use, temporal stability, shader portability, debugging tools and export checks. Artists lose a ready-made viewport and rigging UI. The studio program is deliberately small. The example's custom planet, ocean, smoke, woven materials and other specialist effects live in the production directory. Porting one to a second project includes porting its resource bindings and input data.
