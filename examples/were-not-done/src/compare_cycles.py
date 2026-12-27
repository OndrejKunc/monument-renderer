"""Calibrate our near-field lighting against a path-traced shot under the same lens.
Run with Blender 5 in background mode. This file is independent of the interactive preferences.
"""

from pathlib import Path
import math, sys, os, time
from math import *
import numpy as np
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
PBR = ROOT / ".cache" / "pbr"
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def init(width=1536, spp=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "HIP"
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "HIP"
    print("Devices", [(d.name, d.type, d.use) for d in prefs.devices], flush=True)
    s.cycles.device = "GPU"
    s.cycles.samples = spp
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 3
    s.cycles.use_denoising = True
    if hasattr(s.cycles, "denoising_use_gpu"):
        s.cycles.denoising_use_gpu = True
    s.cycles.sample_clamp_indirect = 4.0
    s.cycles.use_adaptive_sampling = False
    s.render.use_persistent_data = True
    s.render.resolution_x = width
    s.render.resolution_y = width * 9 // 16
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"
    s.render.image_settings.compression = 8
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = -0.73
    s.world = bpy.data.worlds.new("Midnight")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.021, 0.049, 0.12, 1.0)
    s.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.31
    return s


def link(name, data, mat=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    if mat is not None:
        data.materials.append(mat)
    return obj


def model(name, points, indices, mat=None, ao=None, smooth=True):
    geo = bpy.data.meshes.new(name)
    geo.vertices.add(len(points))
    geo.vertices.foreach_set("co", np.ascontiguousarray(points, "f").ravel())
    geo.loops.add(indices.size)
    geo.polygons.add(len(indices))
    geo.loops.foreach_set("vertex_index", np.ascontiguousarray(indices, "i").ravel())
    geo.polygons.foreach_set("loop_start", np.arange(0, indices.size, 3, dtype="i"))
    geo.polygons.foreach_set("use_smooth", np.full(len(indices), smooth, bool))
    if ao is not None:
        attr = geo.attributes.new("Accessibility", "FLOAT", "POINT")
        attr.data.foreach_set("value", np.asarray(ao, "f").ravel())
    geo.update()
    return link(name, geo, mat)


def aims(eye, to, roll=0):
    z = (Vector(eye) - Vector(to)).normalized()
    x = Vector((0.0, 1.0, 0.0)).cross(z).normalized()
    y = z.cross(x)
    a = roll * pi / 180
    cols = Matrix((x * cos(a) + y * sin(a), y * cos(a) - x * sin(a), z)).transposed().to_4x4()
    cols.translation = Vector(eye)
    return cols


def boxlight(name, eye, aim, power, colour, width, height):
    light = bpy.data.lights.new(name, "AREA")
    o = link(name, light)
    light.energy = power
    light.color = colour
    light.shape = "RECTANGLE"
    light.size = width
    light.size_y = height
    o.matrix_world = aims(eye, aim)
    return o


def lens(eye, to, field, roll, stop=0.02):
    data = bpy.data.cameras.new("Monument 65")
    cam = link("Lens", data)
    bpy.context.scene.camera = cam
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 24.0
    data.lens = 12.0 / tan(radians(field) * 0.5)
    cam.matrix_world = aims(eye, to, roll)
    data.dof.use_dof = stop > 0.0
    data.dof.focus_distance = (Vector(eye) - Vector(to)).length
    data.dof.aperture_fstop = data.lens / (2000.0 * (stop or 0.012))
    data.dof.aperture_blades = 9
    return cam


def settings(mat, base, roughness, metallic):
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*base, 1.0)
    node.inputs["Roughness"].default_value = roughness
    node.inputs["Metallic"].default_value = metallic
    return node


def objcoords():
    curve = np.load(ROOT / "assets" / "10100.npz")
    mat = bpy.data.materials.new("Gilt bronze")
    shader = settings(mat, (0.459, 0.273, 0.119), 0.438, 0.817)
    tree = mat.node_tree

    def node(typ):
        return tree.nodes.new("ShaderNode" + typ)

    def feed(source, sink):
        tree.links.new(source, sink)

    xyz = node("TexCoord").outputs["Object"]

    def fetchmap(key, kind, factor):
        image = bpy.data.images.load(str(PBR / (key + "_" + kind + "_2k.jpg")), check_existing=True)
        image.colorspace_settings.name = "Non-Color"
        lookup = node("TexImage")
        lookup.image = image
        lookup.projection = "BOX"
        lookup.projection_blend = 0.423
        scale = node("VectorMath")
        scale.operation = "SCALE"
        feed(xyz, scale.inputs[0])
        scale.inputs[3].default_value = factor
        feed(scale.outputs[0], lookup.inputs[0])
        return lookup.outputs[0]

    def gradient(data, a, x, b, y):
        ramp = node("ValToRGB")
        ramp.color_ramp.elements[0].position = a
        ramp.color_ramp.elements[0].color = (*x, 1.0)
        ramp.color_ramp.elements[1].position = b
        ramp.color_ramp.elements[1].color = (*y, 1.0)
        feed(data, ramp.inputs[0])
        return ramp.outputs[0]

    patches = fetchmap("rusty_metal_04", "Diffuse", 8.4)
    wear = fetchmap("sandstone_cracks", "Diffuse", 13.311)
    p = node("MixRGB")
    p.blend_type = "MULTIPLY"
    p.inputs[0].default_value = 0.571
    feed(patches, p.inputs[1])
    feed(wear, p.inputs[2])
    ao = node("Attribute")
    ao.attribute_name = "Accessibility"
    q = node("MixRGB")
    q.blend_type = "MULTIPLY"
    q.inputs[0].default_value = 0.547
    feed(p.outputs[0], q.inputs[1])
    feed(ao.outputs["Fac"], q.inputs[2])
    col = gradient(q.outputs[0], 0.193, (0.019, 0.051, 0.041), 0.452, (0.567, 0.311, 0.117))
    feed(col, shader.inputs["Base Color"])
    feed(gradient(patches, 0.21, (0.67,) * 3, 0.613, (0.274,) * 3), shader.inputs["Roughness"])
    feed(gradient(q.outputs[0], 0.147, (0.56,) * 3, 0.391, (0.939,) * 3), shader.inputs["Metallic"])
    b = node("Bump")
    b.inputs["Strength"].default_value = 0.547
    b.inputs["Distance"].default_value = 0.0047
    feed(p.outputs[0], b.inputs["Height"])
    feed(b.outputs[0], shader.inputs["Normal"])
    mo = model("Pallas", curve["v"], curve["f"], mat, curve["ao"])
    mo.matrix_world = (
        Matrix.Scale(22, 4)
        @ Matrix.Translation((0.033, -0.423, -0.036))
        @ Matrix.Rotation(0.084, 4, "Z")
        @ Matrix.Rotation(pi - 0.46, 4, "X")
    )
    return mo


def trial():
    s = init(int(args[0]) if args else 1440, int(args[1]) if len(args) > 1 else 24)
    objcoords()
    eye = (-5.284, 0.621, 1.917)
    look = (-0.582, 0.37, 1.117)
    cam = lens(eye, look, 32.17, -2.16, 0.048)
    boxlight("Gold", (-2.0, 4.631, -2.44), look, 1493.0, (1.0, 0.677, 0.341), 1.81, 3.126)
    boxlight("Rim", (2.167, 0.446, 1.721), look, 713.0, (0.403, 0.63, 1.0), 0.547, 1.61)
    boxlight("Key", (-1.41, 3.817, 4.23), look, 721.0, (1.0, 0.816, 0.653), 2.716, 3.61)
    boxlight("Edge", (-4.933, -1.621, -0.377), look, 86.0, (0.287, 0.514, 0.911), 0.711, 3.71)
    for i in range(3):
        q = (-5.013 + 0.391 * i, 0.369 - 0.387 * i, 1.529 + 0.971 * i)
        cam.matrix_world = aims(q, look, 4.0 - 3.0 * i)
        cam.data.dof.focus_distance = (Vector(q) - Vector(look)).length - 0.05
        s.render.filepath = str(ROOT / ".cache" / ("treaty" + str(i) + ".png"))
        t = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        print(
            "BENCH",
            s.render.resolution_x,
            s.cycles.samples,
            round(time.perf_counter() - t, 3),
            flush=True,
        )


if __name__ == "__main__":
    trial()
