// Grass and poppies feel the same gusts as the long stems on the hillside.
fn htBend(st:vec2f,h:f32)->vec3f{
 let w=st.x*.91+st.y*.34+c.eye.w*2.7;
 let drift=h*h;
 return drift*vec3f(.134*sin(w)+.083*sin(w*2.13)+.044,-.026,
                     .077*sin(w*2.69)+.014);
}
// BODY
 if(tag==532.){
    p+=htBend(p.xz,v.uv.x*.117);
 }
 if(tag==533.){
    p+=htBend(p.xz,v.uv.x*v.uv.y);
 }
 if(tag==534. || tag==535.){
    let h=ob.motion.y;
    let delta=htBend(ob.motion.xz,h);
    let du=ob.m[0].xyz;
    let dv=ob.m[1].xyz;
    let dw=ob.m[2].xyz;
    p+=vec3f(dot(delta,du)/dot(du,du),dot(delta,dv)/dot(dv,dv),dot(delta,dw)/dot(dw,dw));
 }
