// BODY
if(tag==826.||tag==827.){
    let t=c.eye.w-17.76;
    let seed=fract(uv.y*178181.);
    let age=(t-.217*uv.y)*(1.36+1.23*uv.y);
    let pulse=exp(-s2(9.177*(fract(age-.77*uv.x)-.527)));
    let flare=pow(.5+.5*cos(t*7.179+17.431*seed),6.);
    let tone=mix(vec3f(.083,.536,1.),vec3f(.649,.871,1.),smoothstep(.413,.829,seed));
    let life=smoothstep(.0,.39,t)*(1.-smoothstep(1.33,2.216,t));
    if(tag==826.){
        radiance+=tone*life*(.211+2.361*pulse);
    }else{
        let tint=mix(tone,vec3f(1.,.51,.124),smoothstep(.718,.868,seed));
        radiance+=tint*life*(.47+3.073*flare+4.916*pow(seed,7.));
    }
    a=vec3f(.0);
}
