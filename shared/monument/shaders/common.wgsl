struct Lens {
 vp:mat4x4f, inv:mat4x4f, light:mat4x4f,
 eye:vec4f, sun:vec4f, key:vec4f, sky:vec4f, horizon:vec4f, fog:vec4f,
 resolution:vec4f, tick:vec4f, fx:vec4f, optics:vec4f, focus:vec4f,
 lamps:array<vec4f,12>, aux:array<vec4f,6>, probe:vec4f, film:vec4f, lens:vec4f, bokeh:vec4f,
 spots:array<mat4x4f,2>, casters:vec4f
}
@group(0) @binding(0) var<uniform> c:Lens;
const PI=3.14159265359;
const TAU=6.28318530718;
const ZERO=vec3f(0.);
const WHITE=vec3f(1.);
fn sat(a:f32)->f32{return clamp(a,0.,1.);}
fn s2(t:f32)->f32{return t*t;}
fn p5(v:f32)->f32{return v*v*v*v*v;}
fn vmax(q:vec3f)->f32{return max(max(q.r,q.g),q.b);}
fn lum(q:vec3f)->f32{return dot(q,vec3f(.2126,.7152,.0722));}
fn spin(a:f32)->mat2x2f{return mat2x2f(cos(a),sin(a),-sin(a),cos(a));}
fn hash(x:f32)->f32 {
 var h=fract(x*.1031);h*=h+33.33;return fract(h*(h+h));
}
fn h2(p:vec2f)->f32{
 var x=fract(p.xyx*vec3f(.1031,.103,.0973));
 x+=dot(x,x.yzx+33.33);return fract((x.x+x.y)*x.z);
}
fn ign(p:vec2f)->f32{return fract(52.982 * fract(dot(p,vec2f(.06711056,.00583715))));}
fn world(uv:vec2f,d:f32)->vec3f{
 let v=c.inv*vec4f(uv*vec2f(2.,-2.)+vec2f(-1.,1.),d,1.);
 return v.xyz/v.w;
}
fn depth(d:f32)->f32{return (c.optics.z*c.optics.w)/(c.optics.w-d*(c.optics.w-c.optics.z));}
fn sunuv(pos:vec3f)->vec3f {
 let t=(c.light*vec4f(pos,1.)).xyz;
 return vec3f(.5+t.xy*vec2f(.5,-.5),t.z);
}
struct Pixel{
 @builtin(position) clip:vec4f,
 @location(0) uv:vec2f,
}
@vertex fn tri(@builtin(vertex_index) n:u32)->Pixel{
 let x=f32((n<<1u)&2u);let y=f32(n&2u);
 return Pixel(vec4f(x*2.-1.,1.-y*2.,0.,1.),vec2f(x,y));
}
