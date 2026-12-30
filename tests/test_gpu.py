"""Opt-in headless integration tests. No film files, network or audio required."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import numpy as np

from monument import Program, Projector, Take, Timeline, Scene
from monument.examples import orrery
from monument.space import T, Y, S
from monument.geometry import cube


@unittest.skipUnless(os.getenv("MONUMENT_GPU_TESTS") == "1", "set MONUMENT_GPU_TESTS=1 for WebGPU")
class GPU(unittest.TestCase):
    def test_bundles_match_direct_draws_including_sparse_motion(self):
        def build():
            s = Scene()
            with s.scope(T(0.4, 0.1, 0)):
                with s.scope(lambda f: Y(2 * f.u)):
                    s.add(cube(), S(1.5, 1.3, 0.7))
            s.add(cube(), np.stack([T(30, 0, 0)] * 500))
            s.add(cube(), lambda f: T(-0.9, f.u, 0) @ S(0.6))
            return s

        edit = Timeline([Take("motion", 6, build, orrery.camera, samples=3)])
        outputs = []
        for enabled in (False, True):
            with Projector(192, 108, 256, bundles=enabled) as p:
                with self.assertRaisesRegex(RuntimeError, "use"):
                    p.expose(None)
                frames = list(edit.expose(p, [0, 3, 5, 0]))
                self.assertEqual(len(p.batch.scene.updates), 2)
                self.assertGreater(np.ptp(frames[0][:, :, :3]), 20)
                self.assertFalse(np.array_equal(frames[0], frames[1]))
                np.testing.assert_array_equal(frames[0], frames[-1])
                outputs.append(frames)
                previous = p.batch
                p.use(build())
                self.assertIsNot(previous, p.batch)
            p.close()
            self.assertIsNone(p.batch)
            with self.assertRaisesRegex(RuntimeError, "closed"):
                p.use(build())
        np.testing.assert_array_equal(*outputs)

    def test_custom_material_and_portrait(self):
        edit = Timeline([Take("demo", 7, orrery.build, orrery.camera, samples=2)])
        with TemporaryDirectory() as d:
            with Projector(144, 256, 512, program=orrery.programme()) as p:
                self.assertTrue(edit.render(p, Path(d) / "still.png", still=3).is_file())
                self.assertTrue(edit.state(3, 0, p.aspect).tall)

    def test_periodic_fields_load_independently_across_programs(self):
        scene = Scene()
        scene.add(cube())
        with TemporaryDirectory() as d:
            grain = Path(d) / "grain_surface.wgsl"
            grain.write_text(
                "@group(0) @binding(4) var grain:texture_2d<f32>;\n"
                "// BODY\nbase *= textureLoad(grain, vec2i(0), 0).rgb;",
                encoding="utf-8",
            )
            mist = Path(d) / "mist_lens.wgsl"
            mist.write_text(
                "@group(0) @binding(11) var mist:texture_3d<f32>;\n"
                "// BODY\ncol += textureLoad(mist, vec3i(0), 0).rgb;",
                encoding="utf-8",
            )
            paint = Program(paint=Program().paint + (4,)).with_modules([grain])
            light = Program(light=Program().light + (11,)).with_modules([mist])
            # Use tiny fields so this exercises real bind groups without the materials extra.
            with (
                patch("monument.engine.noise", return_value=np.ones((1, 1, 4), "u1")) as noise,
                patch("monument.vapour.thermal", return_value=np.ones((2, 2, 2, 4), "u1")) as fog,
                Projector(128, 72, 256, program=paint, cache=d) as p,
            ):
                noise.assert_not_called()
                p.use(scene)
                fog.assert_not_called()
                p.program = light
                p.use(scene)
                self.assertIn(11, p.light_inputs)
                p.program = paint
                p.use(scene)
                self.assertIn(4, p.paint_inputs)
                noise.assert_called_once_with(Path(d))
                fog.assert_called_once_with(Path(d))
