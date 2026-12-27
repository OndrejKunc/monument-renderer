// Keep the hips under the shell during a shout. This is the inverse of
// the two rotations in supporters.lift.cheer. At the armholes the weight is
// zero, so the exact sleeve/body cut line remains watertight as the torso leans.
fn seamUndo(phase:f32,lead:f32)->mat4x4f{
    let q=c.eye.w*4.86+phase;
    let ax=.083*(sin(.81*q)-.38*sin(1.9*q));
    let az=mix(.121,.051,lead)*sin(.74*q);
    let sx=sin(ax);
    let cx=cos(ax);
    let sz=sin(az);
    let cz=cos(az);
    let rx=vec3f(cz,-sz,0.);
    let ry=vec3f(sz*cx,cz*cx,-sx);
    let rz=vec3f(sz*sx,cz*sx,cx);
    let height=1.43+.014*sin(.94*q)+c.tick.y*.016;
    let bias=vec3f(0.,1.43,0.)-height*ry;
    return mat4x4f(vec4f(rx,0.),vec4f(ry,0.),vec4f(rz,0.),vec4f(bias,1.));
}
fn seamWeight(y:f32,start:f32,end:f32)->vec2f{
    let w=sat((y-start)/(end-start));
    return vec2f(w*w*(3.-2.*w),6.*w*(1.-w)/(end-start));
}
fn seamFlex(time:f32,side:f32)->vec3f{
    // Independent elbow articulation. The shoulders and both hands stay
    // fixed on the scarf. The outside sleeve yields a beat after the lift.
    let a=time+side*.37;
    return vec3f(.0074*sin(a*.947),.0021*sin(a*1.117),.0156*cos(a*.731-.31*side));
}
fn seamElbow(y:f32)->vec2f{
    let pull=seamWeight(y,1.565,1.691);
    let give=seamWeight(y,1.896,1.716);
    return vec2f(pull.x*give.x,pull.y*give.x+pull.x*give.y);
}
// BODY
 if(ob.motion.w==120. && tag>=120. && tag<=129. && p.y<1.278){
    let undo=seamUndo(ob.motion.y,ob.motion.z);
    let base=(undo*vec4f(p,1.)).xyz;
    p=mix(base,p,seamWeight(p.y,.922,1.278).x);
 }
 if(ob.motion.w==121. && ob.motion.z==121. && p.y>1.565 && p.y<1.896){
    let flex=seamFlex(c.eye.w*4.86+ob.motion.y,ob.motion.x);
    p+=flex*seamElbow(p.y).x;
 }
// NORMAL
 if(ob.motion.w==120. && ob.detail.w>=120. && ob.detail.w<=129. && v.pos.y<1.278){
    let undo=seamUndo(ob.motion.y,ob.motion.z);
    let base=(undo*vec4f(v.pos,1.)).xyz;
    let k=seamWeight(v.pos.y,.922,1.278);
    let dx=mix(undo[0].xyz,vec3f(1.,0.,0.),k.x);
    let dy=mix(undo[1].xyz,vec3f(0.,1.,0.),k.x)+(v.pos-base)*k.y;
    let dz=mix(undo[2].xyz,vec3f(0.,0.,1.),k.x);
    n=normalize(cross(dy,dz)*n.x+cross(dz,dx)*n.y+cross(dx,dy)*n.z);
 }
 if(ob.motion.w==121. && ob.motion.z==121. && v.pos.y>1.565 && v.pos.y<1.896){
    let flex=seamFlex(c.eye.w*4.86+ob.motion.y,ob.motion.x);
    let slope=flex*seamElbow(v.pos.y).y;
    n=normalize(n-vec3f(0.,dot(n,slope)/(1.+slope.y),0.));
 }
