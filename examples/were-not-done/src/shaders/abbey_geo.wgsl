// An identical mechanism behind all four dials. In each dial's own frame,
// a minute hand completes one clockwise turn per hour.
fn abbeyTime(idx:f32)->mat2x2f{
    return spin(-TAU*(c.eye.w-38.035)*mix(1./43200.,1./3600.,idx));
}
// Thames ripple train, with dispersion and analytic tangents.
fn abbeyTide(xz:vec2f)->vec3f{
    let kx=vec4f(.661,.847,1.679,-1.558);
    let kz=vec4f(.172,-.441,.719,1.353);
    let rt=vec4f(2.586,3.051,4.217,4.496);
    // Each wave travels in a packet over a slightly deflected patch of
    // current. Angular dispersion breaks the regular interference grid.
    let amp=vec4f(.028,.021,.015,.013);
    let driftX=vec4f(.214,-.283,.38,.284);
    let driftZ=vec4f(-.324,.16,.099,.321);
    let phase=driftX*xz.x+driftZ*xz.y-rt*(c.eye.w*.21);
    let local=phase+sin(phase*.517);
    let angle=kx*xz.x+kz*xz.y-rt*c.eye.w+sin(local)*1.51;
    let k=amp*cos(angle);
    let mass=1.51*cos(local)*(1.+.517*cos(phase*.517));
    return vec3f(dot(sin(angle),amp),dot(kx+mass*driftX,k),dot(kz+mass*driftZ,k));
}
// BODY
 if(ob.detail.w==168.){p.y+=abbeyTide(p.xz).x;}

 if(ob.motion.w==160. && ob.motion.x==160.){
    p=vec3f(abbeyTime(ob.motion.y)*p.xy,p.z);
 }
// NORMAL
 if(ob.detail.w==168.){
    let dTide=abbeyTide(v.pos.xz);
    n=normalize(vec3f(-dTide.y,1.,-dTide.z));
 }

 if(ob.motion.w==160. && ob.motion.x==160.){
    n=vec3f(abbeyTime(ob.motion.y)*n.xy,n.z);
 }
