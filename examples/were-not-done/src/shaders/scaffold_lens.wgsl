// Surface tag 333 encodes the coated window of the ship at the pad.
// Sample the sky in the direction of the curved window, using the same
// cirrus field, cloud optical depths and atmospheric sun as the wide shot.
// BODY
if(c.fx.w==445. && d<.99999995 && pos.y>61. && dist<48.){
    let coat=textureLoad(normalsTex,xy,0);
    if(abs(coat.w-.0823)<.0017){
        let pane=normalize(coat.xyz*2.-1.);
        let bounce=reflect(ray,pane);
        let fres=.149+.461*p5(1.-sat(dot(pane,-ray)));
        let gold=exp(-s2((dot(bounce,c.sun.xyz)-1.)/.0019));
        let ground=mix(vec3f(.061,.101,.091),c.horizon.rgb,smoothstep(-.127,.011,bounce.y));
        let sky=mix(ground,ignSky(bounce,rand),smoothstep(.0,.017,bounce.y));
        col+=fres*(sky*vec3f(.816,.943,1.129)+gold*vec3f(3.4,1.177,.43));
    }
}
// The sun on the runway hands off to the same part of the frame at
// the pad. Measure obscuration across the finite angular solar disk.
if(c.fx.w==445. && c.eye.w<142.19){
 let psun=c.vp*vec4f(c.sun.xyz,0.);
 let disk=psun.xy/psun.w*vec2f(.5,-.5)+.5;
 if(psun.w>.1 && all(disk>ZERO.xy) && all(disk<WHITE.xy)){
    var fraction=.0;
    for(var i=0;i<13;i++){
        let f=f32(i);
        let theta=f*2.399963;
        let tap=disk*c.resolution.xy+vec2f(cos(theta),sin(theta))*.0054*c.lens.x*sqrt(f/13.)/psun.w;
        let z=textureLoad(distanceTex,vec2i(clamp(tap,ZERO.xy,c.resolution.xy-1.)),0);
        fraction+=step(.99999995,z)/13.;
    }
    let veil=(uv-disk)*c.resolution.xy/c.lens.x*psun.w;
    let r=length(veil);
    let radialFalloff=8.34*exp(-s2(r/.0097))+.801*exp(-s2(r/.066))+.247*exp(-s2(r/.184));
    let diffuse=(.149+.114*exp(-s2(r/.247)))*exp(-s2(r/.681));
    let splay=exp(-s2(veil.y/.0039)-s2(veil.x/.481))*.081;
    col+=fraction*vec3f(1.37,.784,.391)*(splay+radialFalloff+diffuse);
 }
}
