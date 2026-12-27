// Backlit smoke peeling off the torn edge. This volume is bounded entirely in world space.
fn wickSmoke(ro:vec3f,rd:vec3f,lim:f32,rand:f32,base:vec3f)->vec3f{
    let t=c.eye.w-74.415;
    let local=ro-vec3f(-1.42,3.54,1.256);
    let cut=intersectBox(local,rd,vec3f(-1.43,-.497,-.52),vec3f(1.828,2.6,.849),lim);
    if(cut.x>=cut.y){return base;}
    let stepLen=(cut.y-cut.x)/23.;
    var trans=1.;
    var acc=ZERO;
    let elapsed=smoothstep(.0,.183,t)*(1.-smoothstep(.728,1.824,t));
    for(var i=0;i<23;i++){
        let p=local+rd*(cut.x+stepLen*(rand+f32(i)));
        let hot=p.y+.15;
        let q=p-vec3f(.38*t+.24*hot,1.75*t,-.093*t);
        let a=vapour(q*.967+vec3f(.757,.143,.771));
        let b=vapour(q*2.89+.31*(a.brg-.5));
        let turbulence=mix(a.g,b.r,.379);
        let dist=length(vec2f(p.x-.451*hot,p.z*1.9)+.527*(a.br-.5));
        let mask=(1.-smoothstep(.081,.433+.331*hot,dist))*smoothstep(-.219,.169,hot)*
                  (1.-smoothstep(.34,1.22,hot-1.6*t))*(1.-smoothstep(1.67,2.37,hot));
        let fuel=smoothstep(.337,.731,turbulence)*mask*elapsed;
        let puff=1.-exp(-3.33*fuel*stepLen);
        let light=mix(vec3f(.132,.156,.186),vec3f(.96,.372,.088)*(.76+a.r),
            exp(-abs(hot)*3.)*(1.-smoothstep(.334,.982,t)));
        acc+=trans*puff*light;
        trans*=1.-puff;
    }
    return base*trans+acc;
}
// BODY
if(c.fx.w==264. && c.eye.w>74.415 && c.eye.w<76.24){
   col=wickSmoke(c.eye.xyz,ray,dist,rand,col);
}
