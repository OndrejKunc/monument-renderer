"""Monument. A Vulkan film renderer built on WebGPU. Linear deferred frame graph."""

import os
import re
from functools import lru_cache
from math import ceil, cos, log2, sin, sqrt
from pathlib import Path

import wgpu as g
from .render_slot import BURST, scheduler
import numpy as np
from .space import v
from .program import Program


def noise(cache, size=1024):
    from .cache import texture

    return texture(cache / f"noise{size}.npy", (size, size, 4), lambda: _synthesise(size))


def _synthesise(size):
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import cKDTree

    rng = np.random.default_rng(515)

    def normed(z):
        return z / (np.std(z) + 1.0e-10)

    def fractal(falloff, scale):
        field = 0.0
        for k in range(7):
            h = rng.normal(size=(size, size)).astype("f")
            sig = 0.55 * 1.95**k * scale
            h = gaussian_filter(h, sig, mode="wrap")
            field += normed(h) * (falloff**k)
        return normed(field)

    a = fractal(1.38, 1.0)
    b = fractal(0.78, 1.0)
    d = fractal(1.22, 0.7)
    yy, xx = np.mgrid[0:size, 0:size]
    coords = np.stack([xx + 21 * a, yy + 18 * d], axis=-1).reshape(-1, 2)
    tree = cKDTree(rng.uniform(0, size, (49, 2)), boxsize=size)
    l = tree.query(coords, k=2, workers=4)[0]
    v = np.diff(l, axis=-1).reshape(size, size) / (size / 8)
    data = np.clip(
        np.stack([0.5 + 0.194 * a, 0.5 + 0.213 * b, 0.5 + 0.187 * d, v * 2.7], axis=-1) * 255.0,
        0,
        255,
    ).astype("uint8")
    return data


# Freeze comparisons to tags absent in this scene. The declarations stay in
# the WGSL module for layout compatibility. Vulkan can eliminate the branches
# and temporaries of lenses and surfaces that could not be reached by a ray.
test_tag = re.compile(r"(?<![\w.])(?:tag|ob\.detail\.w)\s*==\s*(\d+)\.0*(?![\w.])")


def specialise(code, tags):
    if tags is None:
        return code
    return test_tag.sub(lambda m: m[0] if int(m[1]) in tags else "false", code)


COPY = g.BufferUsage.COPY_DST
DATA = g.BufferUsage.STORAGE | COPY
RT = g.TextureUsage.RENDER_ATTACHMENT | g.TextureUsage.TEXTURE_BINDING
HDR = "rgba16float"
DEP = "depth32float"
RGB = "rgba8unorm"
ADD = {
    "color": dict(src_factor="one", dst_factor="one", operation="add"),
    "alpha": dict(src_factor="one", dst_factor="one", operation="add"),
}
LAYOUT = [
    dict(
        array_stride=36,
        step_mode="vertex",
        attributes=[
            dict(shader_location=i, format=fmt, offset=ofs)
            for i, (fmt, ofs) in enumerate(
                [("float32x3", 0), ("float32x3", 12), ("float32x2", 24), ("float32", 32)]
            )
        ],
    )
]


def attachment(view, load=False):
    return dict(
        view=view,
        resolve_target=None,
        clear_value=(0.0, 0.0, 0.0, 0.0),
        load_op="load" if load else "clear",
        store_op="store",
    )


def zbuffer(view, load=False):
    return dict(
        view=view,
        depth_clear_value=1.0,
        depth_load_op="load" if load else "clear",
        depth_store_op="store",
        stencil_read_only=True,
    )


def radical(x, n):
    r = 0.0
    scale = 1.0 / n
    while x:
        x, k = divmod(x, n)
        r += k * scale
        scale /= n
    return r


@lru_cache(64)
def film_samples(n):
    """Deterministic (shutter phase, pixel jitter, pupil) sequence, centre last."""
    if type(n) is not int or n < 1:
        raise ValueError("Sample count must be a positive integer")
    if n == 1:
        return ((0.0, (0.0, 0.0), (0.0, 0.0)),)
    rng = np.random.default_rng(17)
    seq = rng.permutation(n)
    p = []
    for i, k in enumerate(seq):
        a = k * 2.39996323
        r = sqrt((k + 0.5) / n)
        p.append(
            (
                (i + 0.5) / n - 0.5,
                (radical(k + 1, 2) - 0.5, radical(k + 1, 3) - 0.5),
                (r * cos(a), r * sin(a)),
            )
        )
    p.append(p.pop(n // 2))
    return tuple(p)


class MeshBatch:
    def __init__(self, renderer, scene):
        self.scene = scene
        self._bundles = {}
        self._record = renderer.bundles
        self._device = renderer.device
        d = renderer.device
        vert, ind = scene.finalize()
        tags = frozenset(np.unique(scene.base[:, 5, 3]).tolist())
        renderer.surfaces(tags)
        self.v = d.create_buffer_with_data(data=vert, usage=g.BufferUsage.VERTEX)
        self.i = d.create_buffer_with_data(data=ind, usage=g.BufferUsage.INDEX)
        self.buf = d.create_buffer_with_data(data=scene.dynamic, usage=DATA)
        self.active = bool(scene.updates)
        self.cost = (
            len(vert),
            len(scene.base),
            len(scene.ranges),
            sum(r[0] * r[1] // 3 for r in scene.ranges),
        )
        self.atlas = getattr(scene, "atlas", None)
        self.atlastex = renderer.upload(self.atlas, True) if self.atlas is not None else None
        # Thin wrought grilles and spray discard individual fragments. Skip their
        # whole batch here even when the mesh is shared with an opaque instance.
        # The final pass still draws everything, in original submission order.
        masked = np.isin(scene.base[:, 5, 3], renderer.program.masked_tags)
        self.opaque = [r for r in scene.ranges if not masked[r[4] : r[4] + r[1]].any()]
        self.early = renderer.bind(renderer.early, renderer.shadow_inputs, self)
        self.shadow = renderer.bind(renderer.caster, renderer.shadow_inputs, self)
        self.crops = [renderer.bind(c, renderer.shadow_inputs, self) for c in renderer.spotcas]
        self.paint = renderer.bind(renderer.paint, renderer.paint_inputs, self)
        self.light = renderer.bind(renderer.resolve, renderer.light_inputs, self)
        self.parts = None
        if scene.particles:
            from .particles import Sparks

            self.parts = Sparks(renderer, scene.particles)

    def _commands(self, encoder, pipeline, bindings, ranges):
        encoder.set_pipeline(pipeline)
        encoder.set_bind_group(0, bindings)
        encoder.set_vertex_buffer(0, self.v)
        encoder.set_index_buffer(self.i, "uint32")
        for draw in ranges:
            encoder.draw_indexed(*draw)

    def draw(self, render_pass, pipe, group, ranges=None):
        """Draw in submission order. Only immutable lists can be recorded once.

        A bundle captures GPU resource references, not their contents. The same
        commands therefore see new camera, pose and shadow data every sample.
        """
        draws = self.scene.ranges if ranges is None else ranges
        if self._record and (ranges is None or ranges is self.opaque):
            key = (pipe, group, ranges is self.opaque)
            if key not in self._bundles:
                encoder = self._device.create_render_bundle_encoder(
                    color_formats=[HDR, RGB] if group is self.paint else [],
                    depth_stencil_format=DEP,
                    stencil_read_only=True,
                )
                self._commands(encoder, pipe, group, draws)
                self._bundles[key] = encoder.finish()
            render_pass.execute_bundles([self._bundles[key]])
        else:
            self._commands(render_pass, pipe, group, draws)
        render_pass.end()

    def close(self):
        self._bundles.clear()
        if self.parts:
            self.parts.buffer.destroy()
        for buf in [self.v, self.i, self.buf, self.atlastex]:
            if buf is not None:
                buf.destroy()


class Projector:
    """An offscreen renderer. Compile the selected stage once per material set."""

    def __init__(
        self, width=960, height=540, shadow=2048, *, program=None, cache=None, bundles=None
    ):
        if any(type(n) is not int or n < 1 for n in (width, height, shadow)):
            raise ValueError("Positive dimensions and shadow size required")
        self._closed = False
        self.bundles = (
            os.environ.get("MONUMENT_BUNDLES", "1") == "1" if bundles is None else bool(bundles)
        )
        self.program = program if program is not None else Program()
        self.cache = Path(cache) if cache is not None else Path(".cache/monument")
        if self.program.material_library is not None:
            self.cache.mkdir(parents=True, exist_ok=True)
        self.width = width
        self.height = height
        self.aspect = width / height
        self.adapter = g.gpu.request_adapter_sync(power_preference="high-performance")
        # A large defocused disc can receive several thousand contributions.
        # Keep the scene in FP16, but allow a full-precision additive iris.
        need = {"float32-filterable", "float32-blendable"}
        self.precise_iris = (
            max(width, height) >= 1920
            and need <= self.adapter.features
            and self.adapter.limits.get("max-color-attachment-bytes-per-sample", 0) >= 32
        )
        self.device = d = self.adapter.request_device_sync(
            required_features=sorted(need) if self.precise_iris else []
        )
        self.queue = d.queue
        self.assets = {}

        def target(name, fmt, div=1, flags=RT):
            tex = d.create_texture(
                label=name,
                size=(max(1, width // div), max(1, height // div), 1),
                format=fmt,
                usage=flags,
            )
            return tex, tex.create_view()

        self.uniform = d.create_buffer(size=1024, usage=g.BufferUsage.UNIFORM | COPY)
        self.shadow = d.create_texture(size=(shadow, shadow, 1), format=DEP, usage=RT).create_view()
        ss = min(3072, max(768, shadow * 3 // 5))
        self.spottex = [
            d.create_texture(size=(ss, ss, 1), format=DEP, usage=RT).create_view() for _ in range(2)
        ]
        self.gbuffer = [target("illumination", HDR)[1], target("normals", RGB)[1]]
        self.depth = target("depth", DEP)[1]
        self.sum = target("exposure", HDR)[1]
        self.pitch = (
            int(os.environ.get("MONUMENT_IRIS_STEP", "2")) if max(width, height) >= 3000 else 2
        )
        if self.pitch not in (2, 4):
            raise ValueError("Iris step must be two or four pixels")
        self.iris_banks = {}
        self.exposed = target("image plane", HDR)[1]
        self.blurs = [target("light", HDR, n)[1] for n in (2, 4, 8, 16, 32, 64)]
        self.result, self.final = target("negative", RGB, flags=RT | g.TextureUsage.COPY_SRC)
        self.check = d.create_sampler(
            compare="less-equal", min_filter="linear", mag_filter="linear"
        )
        self.sampler = d.create_sampler(
            min_filter="linear", mag_filter="linear", mipmap_filter="linear"
        )
        self.tile = d.create_sampler(
            min_filter="linear",
            mag_filter="linear",
            mipmap_filter="linear",
            address_mode_u="repeat",
            address_mode_v="repeat",
            address_mode_w="repeat",
        )
        self.none = self.upload(np.zeros((4, 4, 4), "uint8")).create_view()
        self.map = self.vapor = self.materials = self.radiance = None
        if self.program.material_library is not None:
            self.materials = self.program.material_library(self)
            self.radiance = self.program.material_library(self, True)
        self.make_programs()
        self.batch = None

    def upload(self, data, mipmap=False):
        h, w = data.shape[:2]
        levels = 1 + int(log2(min(w, h))) if mipmap else 1
        tex = self.device.create_texture(
            size=(w, h, 1),
            format=RGB,
            usage=g.TextureUsage.TEXTURE_BINDING | g.TextureUsage.COPY_DST,
            mip_level_count=levels,
        )
        for k in range(levels):
            self.queue.write_texture(
                dict(texture=tex, mip_level=k),
                np.ascontiguousarray(data),
                dict(bytes_per_row=w * 4, rows_per_image=h),
                (w, h, 1),
            )
            if k + 1 < levels:
                import cv2

                h, w = h // 2, w // 2
                data = cv2.resize(data, (w, h), interpolation=cv2.INTER_AREA)
        return tex

    def compile(self, code, vs, fs, formats, layout=None, depth=False, blend=None):
        d = self.device
        mod = code if not isinstance(code, str) else d.create_shader_module(code=code)
        z = None
        if depth:
            z = dict(format=DEP, depth_write_enabled=True, depth_compare="less")
            if vs == "early":
                # Push stored Z a few ULP away from the lens. With a strict
                # less-than test the closest fragments re-run and resolve any
                # coplanar ties just as in the original colour-only path.
                z.update(depth_bias=12, depth_bias_slope_scale=0.0)
            elif not fs:
                z.update(depth_bias=1, depth_bias_slope_scale=1.1)
        return d.create_render_pipeline(
            label=fs or vs,
            layout="auto",
            vertex=dict(module=mod, entry_point=vs, buffers=layout or []),
            primitive={"topology": "triangle-list", "cull_mode": "none"},
            depth_stencil=z,
            fragment=dict(
                module=mod, entry_point=fs, targets=[dict(format=k, blend=blend) for k in formats]
            )
            if fs
            else None,
        )

    def bind(self, pipe, ids, batch=None, override=None):
        options = {0: dict(buffer=self.uniform)}
        if batch is not None:
            options.update(
                {
                    1: dict(buffer=batch.buf),
                    2: self.shadow,
                    3: self.check,
                    4: self.map,
                    5: self.tile,
                    6: self.none if batch.atlastex is None else batch.atlastex.create_view(),
                    7: self.sampler,
                    8: self.gbuffer[0],
                    9: self.gbuffer[1],
                    10: self.depth,
                    11: self.vapor,
                    12: self.materials,
                    13: self.radiance,
                    14: self.spottex[0],
                    15: self.spottex[1],
                }
            )
        if override is not None:
            options.update(override)
        return self.device.create_bind_group(
            layout=pipe.get_bind_group_layout(0),
            entries=[dict(binding=i, resource=options[i]) for i in ids],
        )

    def surfaces(self, tags):
        if not self.compact:
            tags = None
        if tags == self.compiled_tags and self.program is self.compiled_program:
            return
        self.compiled_tags = False  # retry a failed compilation from the beginning
        vertex = specialise(self.program.source("geo"), tags)
        self.shadow_inputs = [0, 1, 6, 7] if "// ATLAS_IN_CAST" in vertex else [0, 1]
        geo = self.device.create_shader_module(code=vertex)
        self.early = self.compile(geo, "early", None, [], LAYOUT, True)
        self.caster = self.compile(geo, "caster", None, [], LAYOUT, True)
        self.spotcas = [
            self.compile(geo, "spot" + str(i), None, [], LAYOUT, True) for i in range(2)
        ]
        code = specialise(self.program.source(*self.program.stages), tags)
        self.paint_inputs = list(self.program.paint)
        self.light_inputs = list(self.program.light)
        # A camera can switch programs between scenes on the same device.
        # Upload each periodic field once, when either pass first requests it.
        bindings = self.paint_inputs + self.light_inputs
        if 4 in bindings and self.map is None:
            self.map = self.upload(noise(self.cache), True).create_view()
        if 11 in bindings and self.vapor is None:
            from .vapour import upload

            self.vapor = upload(self)
        if "// ATLAS_IN_LIGHT" in code:
            self.light_inputs += [6, 7]
        mod = self.device.create_shader_module(code=code)
        self.paint = self.compile(mod, "model", "paint", [HDR, RGB], LAYOUT, True)
        self.resolve = self.compile(mod, "tri", "resolve", [HDR], blend=ADD)
        self.compiled_program = self.program
        self.compiled_tags = tags

    def make_programs(self):
        self.prefill = os.environ.get("MONUMENT_DEPTH", "1") == "1"
        self.compact = os.environ.get("MONUMENT_COMPACT", "1") == "1"
        self.compiled_program = None
        self.compiled_tags = False
        self.lens = self.device.create_shader_module(code=self.program.source("dof"))
        self.develop = self.compile(self.lens, "tri", "develop", [HDR])
        self.set_iris(False)
        post = self.device.create_shader_module(code=self.program.source("post"))
        self.pre = self.compile(post, "tri", "pre", [HDR])
        self.down = self.compile(post, "tri", "down", [HDR])
        self.finish = self.compile(post, "tri", "finish", [RGB])
        self.post = []
        for i, view in enumerate(self.blurs):
            pipe = self.down if i else self.pre
            bindings = self.bind(
                pipe,
                [1, 2] if i else [0, 1, 2],
                override={1: self.blurs[i - 1] if i else self.exposed, 2: self.sampler},
            )
            self.post.append((view, pipe, bindings))
        self.post.append(
            (
                self.final,
                self.finish,
                self.bind(
                    self.finish,
                    list(range(7)),
                    override={
                        1: self.exposed,
                        2: self.sampler,
                        3: self.blurs[0],
                        4: self.blurs[2],
                        5: self.blurs[4],
                        6: self.blurs[5],
                    },
                ),
            )
        )

    def set_iris(self, extended):
        """Cache the two precision modes and switch only between takes."""
        fmt = "rgba32float" if extended and self.precise_iris else HDR
        if fmt not in self.iris_banks:
            size = (max(1, self.width // self.pitch), max(1, self.height // self.pitch), 1)

            def target(name):
                return self.device.create_texture(
                    label=name, size=size, format=fmt, usage=RT
                ).create_view()

            far, near = target("behind focus"), target("ahead of focus")
            splats = self.compile(self.lens, "splat", "iris", [fmt, fmt], blend=ADD)
            optics = {1: self.sum, 2: self.sampler, 3: self.depth, 4: far, 5: near}
            halves = self.bind(splats, [0, 1, 2, 3], override=optics)
            bokeh = self.bind(self.develop, list(range(6)), override=optics)
            self.iris_banks[fmt] = (far, near, splats, halves, bokeh)
        self.far_bokeh, self.near_bokeh, self.splats, self.halves, self.bokeh = self.iris_banks[fmt]
        return fmt

    def __enter__(self):
        if self._closed:
            raise RuntimeError("Projector has been closed")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def _release_scene(self):
        previous, self.batch = self.batch, None
        if previous is not None:
            previous.close()

    def close(self):
        """Release device and scene resources. Safe after an exception or a prior close."""
        if not self._closed:
            self._closed = True
            try:
                self._release_scene()
            finally:
                self.device.destroy()

    def use(self, scene):
        """Bind a scene. Retire the last one before allocating another large atlas."""
        if self._closed:
            raise RuntimeError("Projector has been closed")
        self._release_scene()
        self.batch = MeshBatch(self, scene)

    def sample(self, state, i, count, pix, lens):
        b = self.batch
        h = self.height
        state.aux[5, 3] = count
        state.blades = self.pitch
        ub = state.uniform(self.width, h, 2.0 * v(pix) / h, lens, i)
        self.queue.write_buffer(self.uniform, 0, ub)
        if b.active:
            records = b.scene.pose(state)
            for region in b.scene.updates:
                self.queue.write_buffer(b.buf, region.start * records.strides[0], records[region])
        enc = self.device.create_command_encoder()
        p = enc.begin_render_pass(
            color_attachments=[], depth_stencil_attachment=zbuffer(self.shadow)
        )
        b.draw(p, self.caster, b.shadow)
        for k in range(len(state.spots)):
            p = enc.begin_render_pass(
                color_attachments=[], depth_stencil_attachment=zbuffer(self.spottex[k])
            )
            b.draw(p, self.spotcas[k], b.crops[k])
        if self.prefill:
            p = enc.begin_render_pass(
                color_attachments=[], depth_stencil_attachment=zbuffer(self.depth)
            )
            b.draw(p, self.early, b.early, b.opaque)
        p = enc.begin_render_pass(
            color_attachments=[attachment(a) for a in self.gbuffer],
            depth_stencil_attachment=zbuffer(self.depth, self.prefill),
        )
        b.draw(p, self.paint, b.paint)
        p = enc.begin_render_pass(color_attachments=[attachment(self.sum, i > 0)])
        p.set_pipeline(self.resolve)
        p.set_bind_group(0, b.light)
        p.draw(3)
        p.end()
        if b.parts is not None:
            b.parts.emit(enc, self, state)
        if i == count - 1:
            p = enc.begin_render_pass(
                color_attachments=[attachment(self.far_bokeh), attachment(self.near_bokeh)]
            )
            if state.aperture > 0.0:
                p.set_pipeline(self.splats)
                p.set_bind_group(0, self.halves)
                p.draw(6, ceil(self.width / self.pitch) * ceil(self.height / self.pitch))
            p.end()
            p = enc.begin_render_pass(color_attachments=[attachment(self.exposed)])
            p.set_pipeline(self.develop)
            p.set_bind_group(0, self.bokeh)
            p.draw(3)
            p.end()
            for buf, pipe, bindings in self.post:
                p = enc.begin_render_pass(color_attachments=[attachment(buf)])
                p.set_pipeline(pipe)
                p.set_bind_group(0, bindings)
                p.draw(3)
                p.end()
        self.queue.submit([enc.finish()])

    def expose(self, settings, count=1):
        if self._closed:
            raise RuntimeError("Projector has been closed")
        if self.batch is None:
            raise RuntimeError("Call Projector.use(scene) before exposure")
        samples = iter(film_samples(count))
        span = min(count, BURST or count)
        slot = scheduler()
        for first in range(0, count, span):
            stop = min(first + span, count)
            with slot():
                for i in range(first, stop):
                    t, pix, lens = next(samples)
                    self.sample(settings(t), i, count, pix, lens)
                if stop == count:
                    return self.read()
                self.queue.on_submitted_work_done_sync()

    def read(self):
        pitch = self.width * 4
        data = self.queue.read_texture(
            dict(texture=self.result),
            dict(bytes_per_row=pitch, rows_per_image=self.height),
            (self.width, self.height, 1),
        )
        return np.frombuffer(data, "u1").reshape(self.height, self.width, 4)
