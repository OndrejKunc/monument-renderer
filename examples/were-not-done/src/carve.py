"""Integrate hemispherical accessibility over each casting via Vulkan depth maps."""

from engine import *
import sys, json, hashlib
import trimesh
import zipfile, io

SHADOW = 2048
NLOOKS = 104

SRC = """
struct Control { sun:vec4f, m:mat4x4f }
@group(0) @binding(0) var<uniform> c:Control;
@vertex fn vmain(@location(0) p:vec3f)->@builtin(position) vec4f{
 return c.m*vec4f(p,1.);
}
@group(0) @binding(1) var<storage,read> info:array<vec4f>;
@group(0) @binding(2) var<storage,read_write> sum:array<vec2f>;
@group(0) @binding(3) var z:texture_depth_2d;
@compute @workgroup_size(128) fn vis(@builtin(global_invocation_id) id:vec3u){
 let i=id.x;
 if(i>=arrayLength(&sum)){return;}
 let p=info[i*2u].xyz;let n=info[i*2u+1u].xyz;
 let cosT=max(.0,dot(n,c.sun.xyz));
 if(cosT<=0.){return;}
 let r=(c.m*vec4f(p+n*.00056,1.)).xyz;
 let uv=vec2i((.5+vec2f(.5,-.5)*r.xy)*vec2f(textureDimensions(z)));
 let d=textureLoad(z,uv,0);
 let amount=1.-smoothstep(.000097,.00025,r.z-d);
 sum[i]+=vec2f(cosT*amount,cosT);
}
"""


class Bake:
    def __init__(self):
        a = g.gpu.request_adapter_sync(power_preference="high-performance")
        d = self.d = a.request_device_sync()
        sh = d.create_shader_module(code=SRC)
        self.depth = d.create_texture(size=(SHADOW, SHADOW, 1), format=DEP, usage=RT).create_view()
        self.raster = d.create_render_pipeline(
            layout="auto",
            vertex={
                "module": sh,
                "entry_point": "vmain",
                "buffers": [
                    dict(
                        array_stride=32,
                        attributes=[dict(shader_location=0, format="float32x3", offset=0)],
                    )
                ],
            },
            primitive=dict(topology="triangle-list", cull_mode="none"),
            depth_stencil=dict(format=DEP, depth_write_enabled=True, depth_compare="less"),
        )
        self.compute = d.create_compute_pipeline(
            layout="auto", compute=dict(module=sh, entry_point="vis")
        )

    def ao(self, mesh):
        a = mesh.data
        d = self.d
        u = d.create_buffer(size=80, usage=g.BufferUsage.UNIFORM | COPY)
        vi = np.zeros((len(a), 8), "f")
        vi[:, :3] = a[:, :3]
        vi[:, 4:7] = a[:, 3:6]
        buf = d.create_buffer_with_data(data=vi, usage=g.BufferUsage.VERTEX | g.BufferUsage.STORAGE)
        ind = d.create_buffer_with_data(data=mesh.indices, usage=g.BufferUsage.INDEX)
        result = d.create_buffer(
            size=len(a) * 8, usage=g.BufferUsage.STORAGE | g.BufferUsage.COPY_SRC
        )
        opts = [
            dict(binding=i, resource=dict(buffer=b)) for i, b in enumerate((u, buf, result))
        ] + [dict(binding=3, resource=self.depth)]
        rg = d.create_bind_group(layout=self.raster.get_bind_group_layout(0), entries=opts[:1])
        cg = d.create_bind_group(layout=self.compute.get_bind_group_layout(0), entries=opts)
        for k in range(NLOOKS):
            h = (k + 0.5) * 2 / NLOOKS - 1
            t = 2.39996323 * k
            r = sqrt(1 - h * h)
            sun = [r * cos(t), h, r * sin(t)]
            val = v([*sun, 0.0, *ortho([0, 0, 0], sun, 0.821).T.ravel()])
            d.queue.write_buffer(u, 0, val)
            e = d.create_command_encoder()
            p = e.begin_render_pass(
                color_attachments=[], depth_stencil_attachment=zbuffer(self.depth)
            )
            p.set_pipeline(self.raster)
            p.set_bind_group(0, rg)
            p.set_vertex_buffer(0, buf)
            p.set_index_buffer(ind, "uint32")
            p.draw_indexed(mesh.indices.size)
            p.end()
            c = e.begin_compute_pass()
            c.set_pipeline(self.compute)
            c.set_bind_group(0, cg)
            c.dispatch_workgroups(ceil(len(a) / 128))
            c.end()
            d.queue.submit([e.finish()])
        x = np.frombuffer(d.queue.read_buffer(result), "f").reshape(-1, 2)
        ao = x[:, 0] / np.maximum(0.001, x[:, 1])
        return np.maximum(0.048, ao).astype("f")


def head():
    z = zipfile.ZipFile(CACHE / "scan-100.zip")
    a = trimesh.load_mesh(io.BytesIO(z.read("Athena.obj")), file_type="obj", process=False)
    b = a.bounds
    q = v((a.vertices - b.mean(0)) / (b[1] - b[0]).max())
    a.vertices = q
    a.update_faces(q[a.faces, 1].max(1) < -0.22)
    a.remove_unreferenced_vertices()
    if a.volume < 0:
        a.invert()
    print("head", len(a.faces), flush=True)
    return Shape(a.vertices, a.faces)


if __name__ == "__main__":
    output = ASSETS / "origins.json"
    source = json.loads(output.read_text(encoding="utf8")) if output.exists() else {}
    meta = (
        json.loads((CACHE / "scans.json").read_text(encoding="utf8"))
        if (CACHE / "scans.json").exists()
        else []
    )
    b = Bake()
    for arg in sys.argv[1:]:
        idx = int(arg)
        if idx == 10100:
            m = head()
        else:
            model = np.load(CACHE / f"mesh-{idx}.npz")
            m = Shape(model["v"], model["f"])
        ao = b.ao(m)
        np.savez_compressed(
            ASSETS / f"{idx}.npz", v=m.data[:, :3], f=m.indices, ao=ao.astype("float16")
        )
        print(idx, len(m.data), ao.mean(), flush=True)
        if meta and idx < 10000:
            item = meta[idx]
            source[str(idx)] = dict(
                title=item["title"],
                source=item["url"],
                download=item["downloads"][0],
                sha256=hashlib.sha256((CACHE / f"scan-{idx}.zip").read_bytes()).hexdigest(),
            )
    if source:
        (ASSETS / "origins.json").write_text(
            json.dumps(source, indent=2, ensure_ascii=False), encoding="utf8"
        )
