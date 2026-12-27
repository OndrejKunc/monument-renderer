// Forward scatter inside the chamber. Integrate the moving reveal and
// the actual sun shadow together, including the craft and service cranes.
fn aeroShaft(ray:vec3f,lim:f32,rand:f32,base:vec3f)->vec3f{
    let gate=c.aux[0];
    if(gate.x<.001){return base;}
    let eye=c.eye.xyz;
    let clip=intersectBox(eye,ray,vec3f(-19.317,gate.w,-29.47),vec3f(19.317,gate.z,gate.y),lim);
    if(clip.x>=clip.y){return base;}
    let ds=(clip.y-clip.x)/19.;
    let axis=c.sun.xyz;
    let mu=sat(dot(axis,ray));
    let g=.663;
    let phase=(1.-g*g)/pow(1.+g*g-2.*g*mu,1.5);
    var total=.0;
    for(var i=0;i<19;i++){
        let step=clip.x+(rand+f32(i))*ds;
        let p=eye+ray*step;
        let span=(gate.y-p.z)/max(axis.z,.01);
        let entry=p+span*axis;
        let sigma=.037+.014*span;
        let iris=smoothstep(-sigma,sigma,gate.x-abs(entry.x))*smoothstep(-sigma,sigma,gate.z-entry.y);
        let atten=exp2(-span*.037-step*.0117);
        let light=testShade(p)*iris;
        let dust=vapour(p*.071+vec3f(-.014,.009,.011)*c.eye.w);
        let curl=vapour(p*.213+dust.gbr*.074+vec3f(.013,-.012,.011)*c.eye.w);
        let density=.231+1.093*dust.r+.386*curl.b;
        total+=density*atten*light;
    }
    let shaft=total*ds*.002417;
    let color=c.key.rgb*vec3f(1.,.817,.679);
    let response=.064+.143*phase;
    return base*exp(-shaft*.814)+color*shaft*response;
}
// BODY
 if(c.fx.w==330.){col=aeroShaft(ray,dist,rand,col);}
