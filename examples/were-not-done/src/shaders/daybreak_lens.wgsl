// BODY
// The last four frames of the flight and the first four frames reflected in
// the gold film share the same solar point spread function on the sensor.
if((c.fx.w==327. || c.fx.w==328.) && c.aux[3].w==481.){
    let elapsed=c.eye.w-168.435;
    if(abs(elapsed)<.259){
        let glintAnchor=select(vec2f(.734,.300),vec2f(.742,.287),c.resolution.z<1.);
        let aim=glintAnchor+max(.0,elapsed*elapsed)*select(vec2f(-1.65,-1.82),vec2f(-1.69,-.88),c.resolution.z<1.);
        let xyGlass=(uv-aim)*c.resolution.xy/min(c.resolution.x,c.resolution.y);
        let width=length(xyGlass);
        let core=exp(-s2(elapsed/.051));
        let halo=exp(-s2(elapsed/.108));
        let ring=exp(-s2((width-.163)*44.));
        let bloomK=core*(exp(-width*3.4)*.231+.187*exp(-abs(xyGlass.y)*37.-abs(xyGlass.x)*2.1));
        let flashK=halo*exp(-width*13.9)*.841+.017*halo*ring;
        col+=(bloomK+flashK)*vec3f(1.,.693,.37);
    }
}
