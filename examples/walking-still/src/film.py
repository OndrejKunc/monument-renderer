"""Walking Still on Monument. Single source of camera, material and time state."""

from dataclasses import dataclass
import importlib
import os

import numpy as np
from score import V2, SHADERS, BY_NAME, ENDS, CACHE, FPS, travel, pulse, step

from monument import Scene, Program, Frame, Projector, mat
from monument.space import T, S, v, sat, smooth
import optics
from camera import direct


def spiral_texture():
    from filmkit.galaxy import atlas

    return atlas(CACHE)


@dataclass(frozen=True)
class Emulsion(Program):
    """Reuse the previous film's calibrated IBL, penumbra, GI and noise library."""

    closeup: bool = False

    def source(self, *parts):
        program = super().source(*parts)
        if "walker" not in self.modules:
            return program
        from walker_closeups import specialize

        return specialize(program, self.closeup)

    def _read(self, name):
        if name == "post":
            # The delivery negative is RGB. On either side of a moving
            # front use the unused byte to keep the surface order, in metres
            # relative to the performer's plane. Both plates use one camera.
            shader = super()._read(name)
            anchor = "return vec4f(col,1.);"
            if shader.count(anchor) != 1:
                raise ValueError("Check Monument's final print pass")
            return "@group(0) @binding(7) var elevation:texture_depth_2d;\n" + shader.replace(
                anchor,
                """
 var plane=1.;
 if c.eye.w>36.9 && c.eye.w<91.21 {
    let z=depth(textureLoad(elevation,vec2i(px.clip.xy),0));
    let forward=normalize(world(vec2f(.5),.5)-c.eye.xyz);
    let centre=dot(vec3f(.0,.97,.0)-c.eye.xyz,forward);
    let delta=z-centre;
    plane=.5+.5*delta/(.83+abs(delta));
 }
 return vec4f(col,plane);
 """,
            )
        if name == "sparks":
            # The last glass district carries the meadow's floating seeds
            # throughout. Release them when the plant heads rise past the rail.
            shader = super()._read(name)
            anchor = "var color=q.color.xyz;"
            if anchor not in shader:
                raise ValueError("Check the Monument particle shader")
            return shader.replace(
                anchor,
                anchor
                + """
 if(c.fx.w==33.){color*=smoothstep(132.26,133.19,c.eye.w);}
 // Keep the salt spray with the ocean as the airborne camera approaches.
 if(c.fx.w==45. && mode==0. && c.eye.w<194.64){
    let dt=194.64-c.eye.w;
    pos.y-=.16*dt*dt+(.0107+.0057*(1.-smoothstep(191.50,191.97,c.eye.w)))*pow(dt,9.);
 }
 """,
            )
        if name == "dof":
            # The ordinary depth buffer sees *through* a flame to the distant
            # scenery. Radiative coverage in the HDR alpha channel brings just
            # those rays to the focal depth of the moving brand.
            shader = super()._read(name)
            anchors = {
                "return vec4f(c1,1.);": "return vec4f(strandEdge(c1,far,vec2i(px.clip.xy)),1.);",
                "let signedCoC=coc(depth0);": "let signedCoC=practicalCoC(depth0,sample);",
                "let s=coc(z)/gate_scale();": "let s=practicalCoC(z,vec2i(px.clip.xy))/gate_scale();",
            }
            for key, replacement in anchors.items():
                if shader.count(key) != 1:
                    raise ValueError("Check the Monument bokeh pass")
                shader = shader.replace(key, replacement)
            return shader + (self.folder / "practical.wgsl").read_text(encoding="utf-8-sig")
        if name == "common":
            # The film owns the last 160 bytes of Monument's 1 KiB camera block.
            groups = "soleR soleL heelR heelL companionR companionL backR backL palmR palmL"
            tail = "".join(f"{key}:vec4f," for key in groups.split())
            text = super()._read(name)
            if "casters:vec4f" not in text:
                raise ValueError("Check the Monument uniform ABI")
            return text.replace("casters:vec4f", "casters:vec4f,\n " + tail)
        if name in ("materials", "transport", "volume"):
            return (V2 / "shaders" / (name + ".wgsl")).read_text(encoding="utf-8-sig")
        return super()._read(name)


def earth_texture():
    """Blue Marble, NASA Goddard. The two WND source maps are local and unaltered."""
    import cv2

    data = V2.parent / ".cache"
    out = CACHE / "bluemarble.npy"
    if out.exists():
        return np.load(out)
    sea = cv2.imread(str(data / "terra_world.200408.3x21600x10800.jpg"), cv2.IMREAD_REDUCED_COLOR_4)
    cloud = cv2.imread(str(data / "terra_cloud_combined_2048.jpg"), 0)
    if sea is None or cloud is None:
        raise FileNotFoundError(
            "Prepare the Blue Marble maps with terra_sources.py or use the preview library"
        )
    surface = cv2.resize(sea, (4096, 2048), interpolation=cv2.INTER_AREA)
    image = np.dstack(
        (surface[:, :, ::-1], cv2.resize(cloud, (4096, 2048), interpolation=cv2.INTER_CUBIC))
    )
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(f".{os.getpid()}.npy")
    np.save(tmp, image)
    tmp.replace(out)
    return image


def portrait_library(renderer, layers):
    """Linear reflectance, roughness and normal data, with a clamped mip tail."""
    import cv2
    import wgpu as g

    data = list(layers)
    if not data:
        raise ValueError("Empty portrait atlas")
    w = data[0].shape[0]
    if w < 2 or w & (w - 1) or any(row.shape != (w, w, 4) or row.dtype != np.uint8 for row in data):
        raise ValueError("Expected equally sized power-of-two RGBA8 surfaces")
    usage = g.TextureUsage.TEXTURE_BINDING | g.TextureUsage.COPY_DST
    tex = renderer.device.create_texture(
        size=(w, w, len(data)), format="rgba8unorm", usage=usage, mip_level_count=w.bit_length()
    )
    for i, level in enumerate(data):
        for lod in range(w.bit_length()):
            side = w >> lod
            if lod:
                level = cv2.resize(level, (side, side), interpolation=cv2.INTER_AREA)
            renderer.queue.write_texture(
                dict(texture=tex, mip_level=lod, origin=(0, 0, i)),
                np.ascontiguousarray(level),
                dict(bytes_per_row=side * 4, rows_per_image=side),
                (side, side, 1),
            )
    return tex.create_view(dimension="2d-array")


class Exposure(Frame):
    def __init__(self, plate, t, ar):
        self.plate = plate
        self.name = plate.name
        self.begin, self.end = plate.time, ENDS[self.name]
        self.local = t - self.begin
        super().__init__(t, sat(self.local / (self.end - self.begin)), ar, pulse(t))
        self.type = plate.code
        self.travel = travel(t)
        self.step = step(t)
        self.distance = self.travel - travel(self.begin)
        self.aux[0] = (self.distance, self.step, self.begin, self.end)
        self.head, self.hand, self.foot = (
            v([0.04, 1.66, 0]),
            v([0.26, 1.03, 0.22]),
            v([0.20, 0.04, 0.10]),
        )
        self.phone = v([0.37, 1.32, 0.22])
        self.torch = v([0.39, 1.56, 0.31])
        self.other_head = v([-0.60, 1.54, -0.50])
        self.shadow = (0.3, 1.0, 0.0, 6.0)
        self.grit = 0.66
        self.contrast = 1.05
        self.lens_grade = -0.21
        self.penumbra = 0.0062
        self.bloom = 0.88

    def profile(self):
        return optics.profile(self)

    def uniform(self, *args, **kwargs):
        tail = np.zeros((10, 4), "f")
        tail[:, 1] = 9.0
        if self.name == "pond":
            # There is no second actor in the pool. Reuse that uniform
            # space for the four most recent contact events.
            from springs import recent

            wakes = recent(self.t)
            tail[4:8] = wakes[-4:]

        raw = super().uniform(*args, **kwargs)
        if raw.size != 216:
            raise ValueError("Check the Monument camera block")
        if hasattr(self, "heel"):
            tail[:4, :3] = (self.foot, self.left_foot, self.heel, self.left_heel)
            tail[8:, :3] = (self.hand, self.left_hand)
            if self.name == "answer":
                from walker_pose import pose

                p = pose(self.t, self.step, True)
                tail[4:8, :3] = (p.foot, p.left_foot, p.heel, p.left_heel)
                tail[8:, :3] = (p.hand, p.other_hand)
        if getattr(self, "sibyl", None) is not None:
            _, p, size, voice = self.sibyl
            if self.name != "answer":
                tail[6, :3] = p
            tail[6, 3] = size
            tail[7, 3] = voice
        if self.name in {"answer", "strand"} and hasattr(self, "tracks"):
            # Eight packed shoreline contacts in the free component of
            # each hand and foot socket. The two voice channels stay live.
            tail[[0, 1, 2, 3, 4, 5, 8, 9], 3] = self.tracks
        return np.concatenate([raw, tail.ravel()])


class Studio:
    """Full-resolution sources for the production camera."""

    material_library = staticmethod(optics.material_library)
    earth_texture = staticmethod(earth_texture)


def theatre(plate, bare=False, solo=False, small=False, library=Studio):
    """Prepare a set and a frame factory. Set origin follows the ground, hero stays at zero."""
    if plate.name == "savanna":
        # A single river bank for the opening 28 seconds. No herd, shadow
        # or camera-relative material gets reset on the far shore.
        plate = BY_NAME["pond"]
    s = Scene(small)
    modules, masks = [], set()
    body = None if bare else importlib.import_module("walker")
    name = plate.name
    crest = name in {"summit", "fields"}
    court = name in {"nile", "silk"}
    module_name = "crest" if crest else "procession" if court else plate.unit
    setpiece = None if solo else importlib.import_module(module_name)
    if name in {"moon", "ascent", "threshold"}:
        s.atlas = library.earth_texture()
    if name in {"pond", "galaxies"}:
        s.atlas = spiral_texture()
    if setpiece:
        with s.scope(lambda c: T(-c.distance, 0, 0)):
            setpiece.build(s, name)
        import passages

        if passages.build(s, name):
            modules.append("passages")
    else:
        s.box((0, -0.074, 0), (100, 0.148, 100), mat("75675a", 0.09, 0.55, 0, 0.39), b=0)
    if body:
        if crest and setpiece:
            # Two fitted wardrobes, one performance, one scene depth buffer.
            # The material front in crest_surface crosses actual world space.
            body.build(s, "summit", era=-61.0)
            body.build(s, "fields", era=-62.0)
            masks.update(range(100, 190))
        elif court and setpiece:
            body.build(s, "nile", era=-63.0)
            body.build(s, "silk", era=-64.0)
            masks.update((541, 542, 543))
            masks.update(range(100, 190))
        else:
            body.build(s, name)
        if name == "ascent":
            # A second walk, out of phase. Only the shadow pass can see her.
            from walker_pose import pose
            from walker_mesh import Actor
            from walker_cloth import dressed

            with s.scope(T(0.951, 0.0, -0.861)):
                other = Actor(s, name, True)
                other.frame = lambda c: pose(218.91, c.step + 0.61, True, echo=True)
                other.material = lambda *a, **k: mat("202331", kind=470)
                dressed(other, "be9877", "544037", bare=False, sleeves=True)
        if name in {"bridge", "ring"}:
            with s.scope(lambda c: T(0, 0, -3.04 if 125.34 < c.t < 129.0 else -3000) @ S(1, 1, -1)):
                body.build(s, name)
        if name == "bridge":
            masks.update((100, 105, 106, 109, 116))
        if name in {"ascent", "threshold", "galaxies", "strand", "answer"}:
            masks.update(range(100, 200))
    for module in filter(None, (setpiece, body)):
        if module.__name__ == "future" and name == "ring":
            modules.append("dawn")
        if module.__name__ == "procession":
            modules.append("history")
        if module.__name__ == "crest":
            modules.extend(("dawn", "history"))
            masks.update(getattr(importlib.import_module("dawn"), "MASKED_TAGS", ()))
        if module.__name__ == "beyond":
            modules.append("dawn")
            if body and name in {"ascent", "threshold", "galaxies", "strand"}:
                modules.append("alloy")
        if any(SHADERS.glob(module.__name__ + "_*.wgsl")):
            modules.append(module.__name__)
        masks.update(getattr(module, "MASKED_TAGS", ()))
    if body and setpiece and name in {"threshold", "galaxies", "strand"}:
        # Geometry in this module lives after skeletal skinning.
        modules.append("wake")
    companion = body is not None and setpiece is not None and plate.unit in {"future", "beyond"}
    if companion:
        import sibyl

        sibyl.build(s)
        modules.append("sibyl")
    if setpiece and name in {"pond", "savanna", "ice"} and any(SHADERS.glob("tundra_*.wgsl")):
        modules.append("tundra")
    if setpiece and name in {"ring", "meadow", "ascent", "strand", "answer"}:
        # The same curved ground passes under both sets of boots.
        modules.insert(0, "heath")
    if body and name in {"pond", "savanna", "fire"}:
        modules.insert(0, "springs")
    if hasattr(s, "weave"):
        modules.append("weave")
    if body and name in {"strand", "answer"}:
        modules.append("tailoring")
    if setpiece and name == "answer":
        modules.extend(("hinterland", "firstlight"))
    stages = ("geo", "surface", "volume", "transport", "firmament")
    if name == "pond" or plate.unit == "beyond":
        stages += ("spiral",)
    if setpiece and name == "pond":
        modules.append("pond")
    if plate.unit == "beyond":
        stages += ("sidereal",)
    bindings = (0, 1, 2, 3, 4, 5, 6, 7, 12, 13, 14, 15)
    if body and "var portraits:" in (SHADERS / "walker_surface.wgsl").read_text(
        encoding="utf-8-sig"
    ):
        bindings += (16,)
    closeup = body is not None and name in {
        "pond",
        "savanna",
        "fire",
        "palms",
        "street",
        "city",
        "meadow",
        "strand",
        "answer",
    }
    if closeup:
        from walker_closeups import prepare

        prepare(name, s)
    program = Emulsion(
        folder=SHADERS,
        closeup=closeup,
        stages=(*stages, "light"),
        modules=tuple(modules),
        inserts=(("SURFACE_LIBRARY", "materials"),),
        masked_tags=tuple(sorted(masks)),
        paint=bindings,
        light=(0, 2, 3, 4, 5, 8, 9, 10, 11, 13),
        material_library=library.material_library,
    )

    def state(t, aspect):
        c = Exposure(plate, t, aspect)
        if body:
            body.rig(c)
        if setpiece:
            setpiece.rig(c)
        direct(c)
        if setpiece:
            passages.focus(c)
        if companion:
            sibyl.on(c)
        return c

    return s, program, state


class Camera(Projector):
    """Publish a different shader package at each set, keep HDR targets and the device."""

    def __init__(self, width, height, shadow=2048, *, library=Studio, **options):
        self.options = dict(options, library=library)
        self.portraits = None
        super().__init__(
            width,
            height,
            shadow,
            program=Emulsion(folder=SHADERS, material_library=library.material_library),
            cache=CACHE / "monument",
        )
        # A street light far outside the focal plane can add thousands of
        # weak rays to one pixel. FP16 rounds many of them away in closeups.
        self.iris_format = self.set_iris(max(width, height) >= 1920)

    def bind(self, pipe, ids, batch=None, override=None):
        # A stage can opt into a time-sampled cloth cage. Depth, both
        # kinds of shadow and the shaded pass share the same field.
        if batch is not None and hasattr(batch.scene, "weave") and 1 in ids:
            if not hasattr(batch, "weave"):
                import wgpu as g

                batch.weave = self.device.create_buffer_with_data(
                    data=np.ascontiguousarray(batch.scene.weave), usage=g.BufferUsage.STORAGE
                )
            ids = (*ids, 17)
            override = {**(override or {}), 17: dict(buffer=batch.weave)}
        if pipe is getattr(self, "finish", None) and 7 not in ids:
            ids = (*ids, 7)
            override = {**(override or {}), 7: self.depth}
        if 16 in ids:
            if self.portraits is None:
                from walker_atlas import layers

                self.portraits = portrait_library(self, layers())
            override = {**(override or {}), 16: self.portraits}
        return super().bind(pipe, ids, batch, override)

    def load(self, name):
        self._release_scene()
        scene, self.program, self.state = theatre(BY_NAME[name], **self.options)
        self.use(scene)
        return self.batch.cost

    def shoot(self, t, samples=1, fps=FPS, shutter=0.42, scout=False, layers=False):
        frame = self.state(t, self.aspect)
        # High-speed macro lens for the spray. The first six frames
        # otherwise smear the instep by fifty pixels at 1080p.
        if t < 2.8:
            u = max(0.0, min(1.0, t / 2.8))
            shutter *= 0.212 + 0.788 * u * u * (3.0 - 2.0 * u)
        # Reprise the high-speed shutter for the two low passes over
        # his ankles on the beach. Ease it off before he looks up again.
        if 200.36 < t < 210.33:
            bank = smooth(200.36, 202.29, t) * smooth(205.13, 203.5, t)
            landing = smooth(207.87, 208.65, t) * smooth(210.14, 209.59, t)
            shutter *= 1.0 - 0.421 * bank - 0.66 * landing

        def for_ray(shift):
            c = frame if not shift else self.state(t + shutter * shift / fps, self.aspect)
            if scout:
                c.aperture = 0.0
            return c

        raw = self.expose(for_ray, samples)
        return raw.copy() if layers else raw[:, :, :3].copy()
