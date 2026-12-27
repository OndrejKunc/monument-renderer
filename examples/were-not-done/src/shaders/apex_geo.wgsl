// The local road normal is independent of wheel spin.
// The loaded tread and its lobed shoulder meet a shared contact tangent.
fn apexLoad(local:vec3f,ob:Object)->vec4f{
    let up=normalize(vec3f(ob.motion.x,.0,ob.motion.z));
    let height=dot(local,up);
    return vec4f(up,1.-smoothstep(-.362,-.354,height));
}
// BODY
 if(tag==192.){
    let load=apexLoad(p,ob);
    let y=dot(p,load.xyz);
    let h=max(.0,-.3585-y);
    p+=load.xyz*h;
    let sidewall=smoothstep(.57,.991,abs(p.y)/ob.params.y);
    p.y+=sign(p.y)*.0071*sidewall*(1.-smoothstep(-.344,-.199,y));
 }
 if(tag==200.){
    let phase=ob.params.x;
    let mo=ob.motion;
    let beat=.53+.47*sin(c.eye.w*3.761+ob.m[3].z*.14);
    let t=c.eye.w*(3.74+1.341*mo.y)*ob.params.y+phase;
    let torso=smoothstep(.417,1.387,p.y);
    let raised=smoothstep(1.477,1.79,p.y);
    p.x+=.057*torso*sin(t)+.071*raised*beat*sin(t+1.86);
    p.y+=torso*(.041+.071*mo.x)*(.47+.53*sin(2.*t))*beat;
    p.z+=.039*torso*cos(.89*t)+.061*raised*beat*cos(t+.13);
 }
// NORMAL
 if(ob.detail.w==192.&&ob.params.x<.5){
    let load=apexLoad(local,ob);
    let sidewall=smoothstep(.54,.739,abs(local.y)/ob.params.y);
    n=normalize(mix(n,-load.xyz,load.w*(1.-sidewall)));
 }
