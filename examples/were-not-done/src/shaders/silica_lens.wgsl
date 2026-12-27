// Visible false-colour energy in this macro shot represents the exposure
// dose. Integrate only between the pupil and the first visible surface.
fn silicaDose(ray:vec3f,farT:f32,xi:f32)->vec3f {
    let c0=c.aux[1];
    let h=c0.x+.004;
    let energy=c0.z;
    if(energy<.001){return ZERO;}
    let ext=vec3f(.041,h*.5,c0.y*.613);
    let stage=c.fx.w==204.;
    let unitScale=select(1.,.1,stage);
    let eye=(c.eye.xyz-vec3f(.0,select(.0,c.aux[5].x,stage),.0))*unitScale;
    let rel=eye-vec3f(.0,h*.5,.0);
    let inv=select(vec3f(-1.),vec3f(1.),ray>=vec3f(.0))/max(vec3f(.0000001),abs(ray));
    let lo=(-ext-rel)*inv;
    let hi=(ext-rel)*inv;
    let a=min(lo,hi);
    let b=max(lo,hi);
    let near0=max(max(max(a.x,a.y),a.z),.0);
    let far0=min(min(min(b.x,b.y),b.z),farT*unitScale);
    if(far0<=near0){return ZERO;}
    let ds=(far0-near0)/18.;
    var gain=vec3f(.0);
    for(var i=0;i<18;i++){
        let p=abs(eye+ray*(near0+(f32(i)+xi)*ds));
        let height=sat(p.y/h);
        let width=.0043+.0029*height;
        let edge=1.-smoothstep(.082,.0914,p.z);
        let beam=1.-smoothstep(width-.0021,width+.0021,p.x);
        let shoulder=exp2(-s2(p.x/.015));
        let fringe=exp2(-s2((p.x-.011)/.0019));
        let shine=s2(1.-height);
        gain+=edge*(beam*vec3f(.797,.887,2.314)*(.298+shine)+
                    fringe*vec3f(.031,.143,.591)+
                    shoulder*vec3f(.046,.131,.461)*(.731+shine));
    }
    return gain*(16.2*ds*energy);
}

// BODY
 if(c.fx.w==203.||c.fx.w==204.){
    col+=silicaDose(ray,dist,rand);
 }
