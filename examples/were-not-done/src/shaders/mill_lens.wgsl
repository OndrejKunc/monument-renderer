fn weft(p:vec3f)->f32{
    let z=p.z-.383*p.x;
    let y=p.y+.366*p.x;
    let u=abs(fract(z*.176+.5)-.5);
    let w=abs(fract(y*.151+.41)-.5);
    return (1.-smoothstep(.268,.384,u))*(1.-smoothstep(.163,.341,w));
}
fn millFog(ray:vec3f,lim:f32,xi:f32,under:vec3f)->vec3f{
    let ro=c.eye.xyz;
    let cut=intersectBox(ro,ray,vec3f(-19.,.049,-26.),vec3f(16.,16.,9.018),lim);
    if(cut.x>=cut.y){return under;}
    let t=c.eye.w;
    let ds=(cut.y-cut.x)/23.;
    var sum=ZERO;
    var cloud=0.;
    let view=sat(dot(ray,normalize(vec3f(-1.,.477,-.27))));
    for(var i=0;i<23;i++){
        let f=cut.x+ds*(f32(i)+xi);
        let p=ro+ray*f;
        let fd=weft(p);
        let seed=vapour(p*.049-vec3f(.021,.017,.041)*t);
        let shaft=fd*(.169+1.016*seed.b)*smoothstep(-2.,8.,p.y);
        sum+=vec3f(.96,.694,.367)*shaft*(.011+.027*view);
        let rel=p-vec3f(3.161,3.39,.677);
        let dp=vec3f(rel.x,rel.y,fract(rel.z/5.43+.5)*5.43-2.715);
        let rad=length(dp.xz+vec2f(.264*dp.y,.217));
        if(rad<2.1&&dp.y>-.217){
            let v0=vapour(vec3f(p.x,.65*p.y-.76*t,p.z)*.236+vec3f(.119*t,.0,.0));
            let v1=vapour(vec3f(.191*t+p.x,p.y-.824*t,p.z)*.691+.153*v0.rgb);
            let density=smoothstep(.389,.761,.719*v0.g+.281*v1.b);
            let plume=(1.-smoothstep(.0,.364+.481*dp.y,rad))*exp(-.529*dp.y);
            cloud+=density*plume*smoothstep(-.224,.226,dp.y)*.413;
        }
    }
    let air=under+sum*ds*exp(-lim*.018);
    return mix(air,vec3f(.429,.53,.61),1.-exp(-cloud*ds));
}
// BODY
if(c.fx.w==246.){col=millFog(ray,dist,rand,col);}
