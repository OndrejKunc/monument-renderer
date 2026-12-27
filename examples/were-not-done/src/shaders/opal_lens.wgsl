// ATLAS_IN_LIGHT
// Shaft integrator. Cast from each point in air toward the sun, with the
// extinction edge and spectral transmission read in the plane of the glass.
fn lilac(rd:vec3f,lim:f32,xi:f32,under:vec3f)->vec3f{
    let ro=c.eye.xyz;
    let axis=c.sun.xyz;
    let cut=intersectBox(ro,rd,vec3f(-11.,.02,.08),vec3f(11.,33.,66.),lim);
    if(cut.x>=cut.y){return under;}
    let step=(cut.y-cut.x)/33.;
    let st0=ro.xy-axis.xy*(ro.z+.1815)/axis.z-vec2f(.0,20.);
    let motion=rd.xy-axis.xy*rd.z/axis.z;
    let look=pow(max(.0,dot(axis,rd)),16.);
    var sum=ZERO;
    for(var j=0;j<33;j++){
        let at=cut.x+step*(f32(j)+xi);
        let st=st0+motion*at;
        if(dot(st,st)<51.44){
            let p=ro+rd*at;
            let sun=spectrum(st,log2(4.+1.537*p.z));
            let glitter=vapour(p*.119-vec3f(.014,.029,.012)*c.eye.w);
            let density=.321+1.38*glitter.y;
            let warmth=vec3f(1.,.763,.5);
            let peak=exp(-length(st-vec2f(-2.328,2.223))*.838);
            let throughput=exp(-p.z*.067)*density*(.079+2.28*peak);
            sum+=(sun*.216+warmth*lum(sun)*.257+vec3f(.003,.002,.001))*throughput;
        }
    }
    return under+sum*step*(.731+.221*look);
}
// BODY
if(c.fx.w==230.){col=lilac(ray,dist,rand,col);}
