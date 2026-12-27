// A flex circuit bridges every pair of rotating leaves. The CPU solves
// the height of a constant-length parabolic loop as the pins rotate.
// Return position and the actual longitudinal tangent in the leaf frame.
fn satcomRibbon(u:f32,a:vec4f,rail:vec4f)->vec4f{
    let side=a.w;
    let q=c.aux[0].w;
    let cc=cos(q);
    let sn=sin(q)*side;
    let x=rail.x*u;
    let z=side*(rail.y-rail.z*(1.-u*u));
    let dx=rail.x;
    let dz=side*(2.*rail.z*u);
    return vec4f(cc*x-sn*z,sn*x+cc*z,cc*dx-sn*dz,sn*dx+cc*dz);
}
// BODY
 if(tag==407.){
    let saddle=ob.motion;
    let arc=satcomRibbon(p.x,saddle,c.aux[3]);
    let lateral=normalize(vec2f(-arc.w,arc.z));
    p=vec3f(saddle.x+arc.x+lateral.x*p.z,saddle.y+p.y,saddle.z+arc.y+lateral.y*p.z);
 }
// NORMAL
 if(ob.detail.w==407.){
    let arc=satcomRibbon(v.pos.x,ob.motion,c.aux[3]);
    n=normalize(vec3f(-arc.w,.0,arc.z));
 }
