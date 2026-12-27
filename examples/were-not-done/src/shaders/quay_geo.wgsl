// Rain shutters have a second-order stop as the rolled edges nest.
fn registerAngle(ob:Object)->mat2x2f{
    let t=c.eye.w-ob.motion.x-.0057*(8.-ob.motion.w);
    let load=smoothstep(.0,.244,t);
    let rebound=max(.0,t-.244);
    let rattle=.064*exp(-16.1*rebound)*abs(sin(53.*rebound));
    return spin(-1.436*(1.-load)-rattle);
}
// BODY
if(tag==293.){p=vec3f(p.x,registerAngle(ob)*p.yz);}
// NORMAL
if(ob.detail.w==293.){n=vec3f(n.x,registerAngle(ob)*n.yz);}
