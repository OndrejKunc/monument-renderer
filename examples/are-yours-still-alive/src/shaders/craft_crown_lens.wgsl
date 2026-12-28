fn archiveNight(ray:vec3f)->vec3f {
    let v=ray.xy/(.451+abs(ray.z));
    let gas=vapour(ray*1.28+3.114);
    let frost=vapour(ray*3.846+gas.rgb*.51);
    let band=abs(ray.y+.34*ray.x-.639+.17*(gas.b-.48));
    let depth=exp(-band*6.37);
    let dust=pow(sat(frost.r*gas.g*1.79),1.62);
    var night=mix(vec3f(.018,.049,.103),vec3f(.147,.256,.474),depth*(.51+.91*dust));
    night+=vec3f(.453,.311,.237)*dust*depth;
    for(var j=0;j<3;j++){
        let f=vec3f(32.,101.,193.)[j];
        let st=v*f;
        let cell=floor(st);
        let seed=h2(cell+vec2f(.17,1.13));
        let sub=fract(st)-.164-.67*vec2f(h2(cell),h2(cell.yx+.71));
        let d=length(sub);
        let spec=exp(-d*d*vec3f(246.,186.,124.)[j]);
        let glow=exp(-12.*d);
        let glowTint=mix(vec3f(1.37,1.1,.81),vec3f(.476,.831,1.37),h2(cell.yx+.13));
        night+=glowTint*smoothstep(.963-.08*depth,1.,seed)*(spec+.38*glow)*vec3f(4.81,1.9,1.16)[j];
    }
    let star=normalize(vec3f(.363,1.267,1.));
    let q=ray-star;
    let r=length(q);
    let cuts=exp(-476.*abs(q.x))+exp(-344.*abs(q.y));
    let shine=56.31*exp(-181.*r)+3.411*exp(-33.*r)+.766*exp(-6.37*r)+3.81*cuts*exp(-8.*r);
    return night+vec3f(.887,1.167,1.68)*shine;
}
// BODY
if(c.fx.w==832.){
    if(d>=.99999995){col=archiveNight(ray);}
    // Light and dust through the opening of the drum.
    let ro=c.eye.xyz;
    let l=min(33.,dist);
    var power=.0;
    for(var j=0;j<12;j++){
        let pt=ro+ray*((f32(j)+rand)*l/12.);
        let crossline=pt.x-.233*(18.-pt.y);
        let gap=smoothstep(.0,1.73,c.aux[4].x-abs(crossline));
        let wedge=smoothstep(-7.,6.,pt.z);
        let fog=vapour(pt*.061+c.eye.w*.000671);
        power+=gap*wedge*(.23+fog.b*fog.b)*smoothstep(.0,9.,pt.y);
    }
    col+=vec3f(.0019,.0037,.0087)*power*(l/12.);
    if(c.eye.w<57.816){
        // The last unobstructed ray over the sea becomes the first
        // reflection on the achromat. Drift with its world-space centre.
        let u=smoothstep(57.25,57.816,c.eye.w);
        let point=c.vp*vec4f(c.aux[3].xyz,1.);
        let polaris=vec2f(.5,.42);
        let centre=mix(polaris,point.xy/point.w*vec2f(.5,-.5)+.5,smoothstep(57.25,57.43,c.eye.w));
        let shift=(uv-centre)*vec2f(2.*c.aux[0].w,-2.);
        let rayToStar=c.aux[2].xyz+.16*c.aux[1].xyz;
        let delta=c.aux[0].xyz*shift.x+c.aux[1].xyz*shift.y;
        let refraction=1.+.416*u+.347*u*dot(shift,shift);
        let dusk=tideAurora(normalize(rayToStar+delta*refraction));
        let transition=mix(sqrt(max(ZERO,dusk)),sqrt(max(ZERO,col)),u);
        col=transition*transition;
    }
}
