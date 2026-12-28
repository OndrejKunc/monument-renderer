// BODY
if tag>=1481. && tag<=1483. {
    let line=tex(p.xy*7.7+p.zz*13.119);
    let sweep=rock(p*2.761,n,5);
    n=normalize(n+.167*sweep.d);
    r=clamp(r+.117*sweep.g+.027*line.g,.163,.591);
    a*=.863+.311*sweep.z+.139*line.r;
    let rise=sat(1.-dot(n,v));
    if tag>1481. {
        let pulse=29.3-33.41*(c.eye.w-20.24);
        let y=p.y+.093*mo.x+.317*p.x;
        let signal=exp(-abs(p.z-pulse+.39*cos(y*3.1))*.73);
        let seed=fract(sin(dot(floor(p.zy*vec2f(.877,2.)),vec2f(32.17,71.73)))*113.97);
        let power=select(.079+.076*seed,.217+.237*seed,tag==1483.);
        let glint=vec3f(.061,.477,.931)*(signal*1.667+power);
        radiance+=glint*(.913-.757*rise);
    }else{
        radiance+=vec3f(.027,.039,.061)*rise*rise;
    }
}

if tag==763. {
    // At the end of the aisle a narrow rim across the hair separates the
    // real projection behind the opening from the concentric ridges.
    let axis=normalize(s.n);
    let halfLight=normalize(v+normalize(vec3f(-.66,.47,.29)));
    let sheen=exp(-s2(4.7*(dot(axis,halfLight)-.061)));
    let lift=vec3f(.097,.373,.61)*(.21+.487*sheen);
    radiance=min(.53*radiance,vec3f(.113,.24,.31))+lift*(.29+.661*uv.y);
}
