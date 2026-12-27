"""Quick local tests for the final edit. No GPU or network required."""

import unittest
import numpy as np
from edit import timeline
from render import production_rates, N, FPS
from words import CUES, Title, bt709
from single import resolve, FRAMES, START


class Pictures(unittest.TestCase):
    def test_edit(self):
        shots = timeline()
        self.assertEqual(len(shots), 155)
        self.assertEqual(shots[-1][1], N)
        self.assertEqual(N, 175 * FPS)
        self.assertEqual(shots[0][0].first, 0)
        self.assertEqual(len(set(q.name for q, end in shots)), len(shots))
        for w, h in [(1920, 1080), (1080, 1920), (3840, 2160), (2160, 3840)]:
            plan = production_rates(w, h)
            self.assertEqual(set(plan.keys()), set(s.name for s, n in shots))
            self.assertTrue(min(plan.values()) >= 16)
        for previous, current in zip(shots, shots[1:]):
            self.assertEqual(previous[1], current[0].first)
        for q, end in shots:
            self.assertGreater(end, q.first)
            for aspect in [16.0 / 9.0, 9.0 / 16.0]:
                for index, tau in [(q.first, -0.5), (end - 1, 0.5)]:
                    with self.subTest(shot=q.name, frame=index, aspect=aspect):
                        state = q.frame(index, end, aspect, tau)
                        self.assertTrue(q.first <= state.t * FPS < end)
                        self.assertGreater(state.focus, 0)
                        vp, _ = state.matrices([0.0, 0.0], np.zeros(2, dtype="f"))
                        self.assertTrue(np.isfinite(vp).all())
                        self.assertLess(state.near, state.far)

    def test_web_timing(self):
        from xpost import takes, scene_frame, COUNT, RATE, LENGTH

        shots = takes()
        self.assertEqual((len(shots), COUNT, RATE, LENGTH), (155, 5250, 30, 175))
        self.assertEqual(shots[0][2], 0)
        self.assertEqual(shots[-1][3], COUNT)
        for previous, current in zip(shots, shots[1:]):
            self.assertEqual(previous[3], current[2])
        for shot, last, a, b, samples in shots:
            with self.subTest(shot=shot.name):
                self.assertGreaterEqual(samples, 16)
                self.assertLess(a, b)
                self.assertIn(a * 2 - shot.first, [0, 1])
                self.assertIn(b * 2 - last, [0, 1])
                # Never borrow light or motion from the other side of a cut.
                for i in [a, (a + b) // 2, b - 1]:
                    left = max(2 * i, shot.first)
                    right = min(2 * i + 2, last)
                    frame_times = []
                    for phase in (-0.5, 0.0, 0.5):
                        state = scene_frame(shot, last, i, 16.0 / 9.0, phase)
                        self.assertEqual(state.name, shot.name)
                        self.assertGreaterEqual(state.t * FPS, left - 1e-8)
                        self.assertLess(state.t * FPS, right)
                        frame_times.append(state.t * FPS)
                    self.assertLess(frame_times[0], frame_times[1])
                    self.assertLess(frame_times[1], frame_times[2])
                    self.assertAlmostEqual(frame_times[1], 0.5 * (left + right))
        self.assertEqual(sum(b - a for _, _, a, b, _ in shots), COUNT)

    def test_x_endnote(self):
        from endnote import ON, LINES, TOP, HEIGHT, WIDTH, add, masks

        self.assertIn("openstreetmap.org/copyright", LINES[0])
        self.assertIn("on request", LINES[0])
        self.assertGreater(ON, CUES[-1].b)
        self.assertGreater(175 - ON, 3)
        self.assertEqual(timeline()[-1][0].name, "coda")
        self.assertGreaterEqual(ON, timeline()[-1][0].first / 60)
        # Work in the same strided planar view as the print process.
        base = np.full((3, 1080, WIDTH), 63, dtype=np.uint8).transpose(1, 2, 0)
        add(base, ON - 0.005)
        self.assertFalse((base != 63).any())
        add(base, 174.96)
        self.assertTrue((base[:TOP] == 63).all() and (base[TOP + HEIGHT :] == 63).all())
        ink, shade = masks()
        patch = base[TOP : TOP + HEIGHT, :, 0]
        self.assertGreater(np.median(patch[ink[:, :, 0] > 0.92]), 160)
        outline = (shade[:, :, 0] > 0.8) & (ink[:, :, 0] < 0.03)
        self.assertGreater(outline.sum(), 3200)
        self.assertLess(np.median(patch[outline]), 38)

    def test_signature(self):
        import signature
        from coda import BEAT
        from fontTools.ttLib import TTFont
        from words import ASSETS
        from single import FRAMES, START

        with TTFont(ASSETS / "type" / "Cinzel.ttf") as font:
            self.assertTrue(all(ord(c) in font.getBestCmap() for c in signature.CREDIT))
        self.assertGreater(signature.ON, BEAT)
        for w, h in [(1920, 1080), (3840, 2160), (1080, 1920)]:
            x, y, ink, shade = signature.plate(w, h)
            rows, cols = np.nonzero(ink[:, :, 0] > 0.7)
            self.assertGreater(float(rows.min() + y) / h, 0.59)
            self.assertLess(float(rows.max() + y) / h, 0.70 if h > w else 0.94)
            self.assertGreater(x + cols.min(), w * 0.2)
            self.assertLess(x + cols.max(), w * 0.8)
            self.assertEqual(shade.shape, ink.shape)
            # Verify timing in the same strided planar YUV layout as the encoder.
            frame = np.full((3, h, w), 48, dtype=np.uint8).transpose(1, 2, 0)
            if w == 1920:
                stamp = lambda t: signature.add(frame, t)
            else:
                letters = signature.UploadLettering(w, h, shorts=w < h)
                shift = (N - START - FRAMES) / FPS if w < h else 0.0
                stamp = lambda t: letters.add(frame, t - shift, yuv=True)
            stamp(BEAT)
            self.assertTrue((frame == 48).all())
            stamp(174.5)
            self.assertTrue((frame[:y] == 48).all())
            self.assertGreater(np.median(frame[y + rows, x + cols, 0]), 171)

    def test_large_iris(self):
        from render import extended_iris

        takes = {q.name: (q, end) for q, end in timeline()}
        for name in ["signal", "awake", "stories", "presshead", "alive", "needle", "wisdom"]:
            for w, h in [(3840, 2160), (2160, 3840)]:
                self.assertTrue(extended_iris(*takes[name], w, h), name)
                self.assertFalse(extended_iris(*takes[name], w // 4, h // 4), name)
            self.assertTrue(extended_iris(*takes[name], 2560, 1440), name)
        # No additional pass for the ignition volumes or distant city views.
        for name in ["pilotlight", "deflect", "iron", "continent"]:
            self.assertFalse(extended_iris(*takes[name], 3840, 2160), name)

    def test_foreground_focus(self):
        from render import extended_iris
        from foreground import readings, near_radius, broadest_circle

        shots = timeline()
        self.assertEqual(list(readings()), [(q.name, q.first, last) for q, last in shots])
        for a, b in readings().values():
            self.assertTrue(0 <= a <= 0.033 * 2160 and 0 <= b <= 0.033 * 3840)
        takes = {q.name: (q, end) for q, end in shots}
        for name in ("ahead", "arches", "along", "freedom", "fracture"):
            self.assertTrue(extended_iris(*takes[name], 2560, 1440), name)
        self.assertTrue(extended_iris(*takes["ahead"], 1920, 1080))
        self.assertFalse(extended_iris(*takes["arches"], 1920, 1080))
        self.assertAlmostEqual(near_radius(*takes["ahead"], 2560, 1440), 47.52, places=1)
        self.assertTrue(extended_iris(*takes["grounded"], 2160, 3840))
        q, last = takes["ahead"]
        c = q.frame(last - 1, last, 16 / 9)
        z = np.zeros((32, 32), "f")
        self.assertAlmostEqual(broadest_circle(c, z, 288), 71.28, places=2)
        self.assertAlmostEqual(broadest_circle(c, 1.0 - z, 288), 0.0)
        # A thread crossing an otherwise clear field has little overlap.
        z[:, 1:] = 1.0
        self.assertLess(broadest_circle(c, z, 288), 10.0)

    def test_mobile_stadium_lens(self):
        from engine import film_samples
        from xpost import STADIUM_GATES, takes, ray_offset, scene_frame, exposed_frame, W, H

        for shot, last, a, b, spp in takes():
            if shot.name not in STADIUM_GATES:
                continue
            radius, minimum = STADIUM_GATES[shot.name]
            self.assertGreaterEqual(spp, minimum)
            self.assertEqual(spp % 8, 0)
            i = (a + b) // 2
            rays = np.array([v[0] for v in film_samples(spp)])
            offsets = np.array([ray_offset(s, spp) for s in rays])
            self.assertEqual(len(np.unique(offsets, axis=0)), 4)
            np.testing.assert_allclose(np.mean(offsets, axis=0), [0, 0], atol=1.0e-10)
            np.testing.assert_allclose(rays @ offsets, [0, 0], atol=1.0e-10)
            for s, off in zip(rays, offsets):
                camera = scene_frame(shot, last, i, 16.0 / 9.0, s)
                filtered = exposed_frame(shot, last, i, 16.0 / 9.0, s, spp)
                np.testing.assert_allclose(camera.eye, filtered.eye)
                self.assertEqual(camera.t, filtered.t)
                delta = (np.array(filtered.shift) - camera.shift) * [W / 2, H / 2]
                np.testing.assert_allclose(delta, radius * off, atol=0.00001)

    def test_casting(self):
        from spillway import TOP, WET, THICK, LEVEL, OUTLET, FLIGHT, DOWN, G, VX, SPEED, RADIUS

        self.assertAlmostEqual(TOP(OUTLET), LEVEL)
        self.assertAlmostEqual(TOP(OUTLET, 1), -DOWN / VX)
        self.assertAlmostEqual(THICK(OUTLET), RADIUS)
        self.assertAlmostEqual(WET(OUTLET), RADIUS)
        self.assertAlmostEqual(OUTLET + FLIGHT * VX, 0.533)
        self.assertAlmostEqual(LEVEL - FLIGHT * (DOWN + 0.5 * G * FLIGHT), 0.553)
        t = np.linspace(0, FLIGHT, 1001)
        speed = np.hypot(DOWN + G * t, VX)
        r = RADIUS * np.sqrt(SPEED / speed)
        self.assertTrue((np.diff(r) < 0).all())
        np.testing.assert_allclose(r * r * speed, RADIUS * RADIUS * SPEED)

    def test_arc_exposure(self):
        from fusion import arc_radiance, WELD_START, WELD_END

        # Sample only the steady discharge. Ignition and shutdown remain fast.
        times = np.arange(8096, 8160) / FPS
        light = np.array([[arc_radiance(t, side) for t in times] for side in (-1, 1)])
        self.assertTrue((abs(light.mean(axis=1) - 0.79) < 0.015).all())
        self.assertLess(float(np.max(abs(np.diff(light, axis=1)))), 0.06)
        self.assertLess(float(np.max(abs(np.diff(light, 2, axis=1)))), 0.055)
        self.assertGreater(float(np.std(light[0] - light[1])), 0.04)
        for side in (-1, 1):
            self.assertEqual(arc_radiance(WELD_START, side), 0.0)
            self.assertEqual(arc_radiance(WELD_END + 0.04, side), 0.0)

    def test_closing_pane(self):
        # Hold a single relay in view for its complete stroke, including
        # the small time offset between the nine blades.
        from bureaux import index

        frames, meta = index(True)
        (bay,) = np.flatnonzero((meta[:, 2] == 6) & (meta[:, 3] == 7))
        centre = frames[bay] @ np.asarray([0.0, 0.0, 0.517, 1.0])
        start = float(meta[bay, 0])
        shot, last = next((shot, last) for shot, last in timeline() if shot.name == "window")
        for ar in [16.0 / 9.0, 9.0 / 16.0]:
            path = []
            for frame in range(shot.first, last):
                c = shot.frame(frame, last, ar)
                if start <= c.t <= start + 0.244 + 8 * 0.0057:
                    vp, _ = c.matrices([0.0, 0.0], np.zeros(2, dtype="f"))
                    clip = vp @ centre
                    self.assertGreater(clip[3], 0.0)
                    path.append(clip[:2] / clip[3])
            self.assertGreaterEqual(len(path), 17)
            self.assertLess(float(np.max(np.abs(path))), 0.72)
            self.assertLess(float(np.max(abs(np.diff(path, axis=0)))), 0.07)

    def test_patch_to_medal(self):
        from eva_camera import BASE, stance
        from evasuit_patch import lift, ROOT_L, FACE_H
        from evasuit_arms import AXIS_Y, AXIS_Z
        from space import v, tau, sin, cos

        shots = {q.name: (q, end) for q, end in timeline()}
        patch, last = shots["insignia"]
        medal, end = shots["coda"]

        def project(cam, point):
            vp, _ = cam.matrices((0.0, 0.0), v([0, 0]))
            z = vp @ v([*point, 1.0])
            return v([0.5 + z[0] / z[3] / 2.0, 0.5 - z[1] / z[3] / 2.0])

        for aspect in [16.0 / 9.0, 9.0 / 16.0]:
            p = patch.frame(last - 1, last, aspect)
            m = medal.frame(last, end, aspect)
            for k in range(12):
                theta = tau * k / 12.0
                x, y = sin(theta), cos(theta)
                at = lift(x * FACE_H / 3.0, y * FACE_H / 3.0, 0.000661)
                fabric = (stance(p.t) @ ROOT_L @ v([*at, 1.0]))[:3]
                gilt = (4.885 * x, 4.885 * y, 0.147)
                a = project(p, BASE @ fabric)
                b = project(m, gilt)
                self.assertLess(float(abs((a - b) * v([aspect, 1.0])).max()), 0.016)
        for t in np.linspace(168.435, 171.92, 50):
            for x in (-0.26, 0.26):
                rail = v([x, AXIS_Y, AXIS_Z, 1.0])
                np.testing.assert_allclose(stance(t) @ rail, rail, atol=2.0e-7)

    def test_fast_trackside_camera(self):
        # The right-hand kerb passes the camera many times per second. Keep
        # its striped section outside both pictures for the whole dolly.
        from apex_drive import fast_pos, spine

        q, last = next((shot, last) for shot, last in timeline() if shot.name == "hub")
        for ar in [16.0 / 9.0, 9.0 / 16.0]:
            for i in range(q.first, last):
                with self.subTest(frame=i, aspect=ar):
                    c = q.frame(i, last, ar)
                    vp, _ = c.matrices([0.0, 0.0], np.zeros(2, dtype="f"))
                    _, progress = fast_pos(c.t, 0)
                    edge = spine(progress + np.arange(-6.0, 9.0, 0.007), 7.633, 0.0009)[0]
                    clip = edge @ vp[:, :3].T + vp[:, 3]
                    seen = (clip[:, 3] > 0.03) & (np.abs(clip[:, 0]) <= clip[:, 3])
                    self.assertFalse((clip[seen, 1] > -clip[seen, 3]).any())

    def test_single(self):
        seq = resolve()
        self.assertEqual(sum(r["frames"] for r in seq), FRAMES)
        self.assertEqual(FRAMES, 1800)
        self.assertEqual(len(seq), 35)
        self.assertEqual(START, 7758)
        previous = 0
        for r in seq:
            self.assertEqual(previous, r["frame"])
            previous += r["frames"]
            self.assertTrue(0 <= r["head"] <= r["source_length"] - r["frames"])
        for r in seq[-4:]:
            self.assertEqual(r["source"] - r["frame"], N - FRAMES)
        for r in seq:
            if r["shot"] in ("pilotlight", "deflect"):
                self.assertEqual(r["source"] - r["frame"], START)


class Lyrics(unittest.TestCase):
    def test_edit_cues(self):
        import json
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from words import publish
        from single import subtitles

        with TemporaryDirectory() as work:
            folder = Path(work)
            publish(folder, CUES[42:51], "short", START / FPS)
            subtitles(folder / "proof.srt")
            self.assertEqual(
                (folder / "short.srt").read_bytes(), (folder / "proof.srt").read_bytes()
            )
            text = json.loads((folder / "short.json").read_text(encoding="utf8"))
            self.assertEqual(len(text), 9)
            self.assertAlmostEqual(text[0]["start"], 0.390)
            self.assertAlmostEqual(text[-1]["end"], 25.57)
            for record, cue in zip(text, CUES[42:51]):
                for current, source in zip(record["words"], cue.syllables):
                    printed = [current["start"], *current["accents"]]
                    np.testing.assert_allclose(
                        np.array(printed) + START / FPS, source, atol=1.0e-6, rtol=0
                    )

    def test_short_mobile_captions(self):
        from legibility import targets

        for cue in CUES[42:51]:
            title = Title(cue, 1080, 1920, shorts=True)
            rows, cols = np.where(title.mask > 0)
            rows += title.y0
            cols += title.x0
            self.assertGreaterEqual(cols.min(), 0.06 * 1080)
            self.assertLessEqual(cols.max(), 0.83 * 1080)
            self.assertGreaterEqual(rows.min(), 0.61 * 1920)
            self.assertLessEqual(rows.max(), 0.747 * 1920)
            self.assertGreaterEqual(title.em, 70)
            self.assertTrue(abs(float(title.runs[0][2][0]) - cue.a) < 0.0001)
            y, x, _ = targets(cue, 1080, 1920, shorts=True)
            self.assertTrue(y.min() >= round(1920 * 0.298) and y.max() < round(1920 * 0.418))
        with self.assertRaises(ValueError):
            Title(CUES[42], 1920, 1080, shorts=True)

    def test_video_titles(self):
        from youtube import FILM_TITLE, SHORT_TITLE, encoding
        from pathlib import Path

        for w, h, name in [(3840, 2160, FILM_TITLE), (1080, 1920, SHORT_TITLE)]:
            self.assertTrue(all(c not in name for c in ("\u2013", "\u2014")))
            args = encoding(Path("print.mp4"), w, h, 0, N, 13, False, Path("track.wav"), True)
            self.assertIn("title=" + name, args)
            self.assertEqual(args[args.index("-g") + 1], str(FPS // 2))
            self.assertEqual(args[args.index("-bf") + 1], "2")
            self.assertEqual(args[args.index("-use_editlist") + 1], "0")
            self.assertIn("faststart", args[args.index("-movflags") + 1])

    def test_scaled_ink(self):
        from legibility import targets, resampled_targets

        for cue in [CUES[i] for i in [3, 15, 20, 36, 47]]:
            rows, cols, time = targets(cue, 1920, 1080)
            for w, h in [(1920, 1080), (1280, 720), (960, 540)]:
                y, x, stamp = resampled_targets(cue, w, h, (1920, 1080))
                self.assertEqual(len(y), len(np.unique(y * (w // 2) + x)))
                self.assertTrue(((y >= 0) & (y < h // 2) & (x >= 0) & (x < w // 2)).all())
                self.assertTrue(np.all(np.isfinite(stamp)))
                self.assertAlmostEqual(float(np.min(stamp)), float(np.min(time)), delta=0.009)
                self.assertAlmostEqual(float(np.max(stamp)), float(np.max(time)), delta=0.009)
                if w == 1920:
                    for original, test in [(rows, y), (cols, x), (time, stamp)]:
                        np.testing.assert_array_equal(original, test)
            with self.assertRaises(AssertionError):
                resampled_targets(cue, 1280, 900, (1920, 1080))

    def test_ink_values(self):
        np.testing.assert_allclose(bt709([0.0, 0.0, 0.0]), [16, 128, 128])
        np.testing.assert_allclose(bt709([255.0, 255.0, 255.0]), [235, 128, 128])
        self.assertTrue(bt709([255.0, 192.0, 39.0])[1] < 60)
        self.assertTrue(bt709([251.0, 249.0, 241.0])[1] > 121)

    def test_ribbon(self):
        self.assertEqual(len(CUES), 53)
        self.assertEqual(sum(len(q.syllables) for q in CUES), 258)
        for w, h in [(1920, 1080), (1080, 1920), (3840, 2160), (2160, 3840)]:
            for q in CUES:
                title = Title(q, w, h)
                low, high = title.runs[0][2][0], title.runs[-1][2][-1]
                self.assertAlmostEqual(float(low), q.a, places=4)
                self.assertLess(abs(float(high) - q.b), 0.012)
                self.assertTrue(0 <= title.x0 <= w - title.width)
                self.assertTrue(0 <= title.y0 <= h - title.height)
                self.assertGreaterEqual(title.em, min(w, h) * 0.049)
                self.assertTrue(
                    all(
                        (np.diff(t) > 0).all() and (np.diff(x) > 0).all()
                        for _, _, t, x in title.runs
                    )
                )
                # Every word starts at a sweep key and the next line restarts at the left.
                starts = set(round(float(v), 3) for _, _, t, _ in title.runs for v in t)
                for syllables in q.syllables:
                    for tick in syllables:
                        self.assertIn(round(tick, 3), starts)


if __name__ == "__main__":
    unittest.main()
