// Default pass for procedural sets. A film can provide its own vertex stage.
struct Object {
    m:mat4x4f, pigment:vec4f, detail:vec4f, params:vec4f, motion:vec4f
}
@group(0) @binding(1) var<storage,read> things:array<Object>;

struct Vertex {
    @location(0) pos:vec3f, @location(1) n:vec3f, @location(2) uv:vec2f,
    @location(3) ao:f32, @builtin(instance_index) index:u32
}
struct Surf {
    @invariant @builtin(position) clip:vec4f, @location(0) p:vec3f, @location(1) n:vec3f,
    @location(2) uv:vec2f, @location(3) ao:f32, @location(4) @interpolate(flat) id:u32
}
fn deform(v:Vertex, ob:Object)->vec3f {
    var p=v.pos;
    // SCENE_GEOMETRY
    return p;
}
fn position(v:Vertex)->vec4f {
    let ob=things[v.index];
    return ob.m * vec4f(deform(v,ob),1.);
}
@vertex fn caster(v:Vertex)->@builtin(position) vec4f { return c.light * position(v); }
@vertex fn spot0(v:Vertex)->@builtin(position) vec4f { return c.spots[0] * position(v); }
@vertex fn spot1(v:Vertex)->@builtin(position) vec4f { return c.spots[1] * position(v); }
@vertex fn early(v:Vertex)->@invariant @builtin(position) vec4f { return c.vp * position(v); }
@vertex fn model(v:Vertex)->Surf {
    let ob=things[v.index];
    let p=position(v);
    var n=v.n;
    // SCENE_NORMAL
    // Cofactor matrix preserves lighting on non-uniformly scaled meshes.
    let a=ob.m[0].xyz; let b=ob.m[1].xyz; let d=ob.m[2].xyz;
    n=normalize(cross(b,d)*n.x+cross(d,a)*n.y+cross(a,b)*n.z);
    return Surf(c.vp*p,p.xyz,n,v.uv,v.ao,v.index);
}
