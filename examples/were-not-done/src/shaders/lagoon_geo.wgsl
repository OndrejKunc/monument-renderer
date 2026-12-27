// Distinct short-period waves in the fetch-limited basin.
fn bacinoSurface(p:vec3f,spacing:vec2f,gain:f32)->vec3f{
    let t=c.eye.w;
    let foot=max(spacing.x,spacing.y);
    let disp=nordDisplace(p.xz,gain,foot,t);
    let near=1.-smoothstep(.078,.411,foot);
    let mm=clamp(log2(max(.001,foot*70.662))-.243,.0,3.8);
    let ripple=nordScalar(nordField(p.xz/3.17,t*.5,4,mm));
    return p+disp+ripple.xyz*(.01527*near);
}
// BODY
if(tag==210.){p=bacinoSurface(v.pos,v.uv,ob.params.x);}
