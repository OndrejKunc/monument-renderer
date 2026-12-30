// BODY
 if tag==448. {
    // Manganese catches in the crevices. Iron oxide stains the porous
    // planes. Physical roughness and normal detail continue through both.
    let ledge=rock(q*vec3f(.483,.717,.411),n,13);
    let mineral=rock(q*vec3f(2.07,2.573,2.41),n,3);
    let quartz=rock(q*vec3f(7.79,11.02,6.42),n,12);
    let strata=tex(q.xy*vec2f(.146,.41)+q.z*.053);
    let cracks=tex(q.xy*vec2f(.447,1.127)+q.z*.053);
    let chip=ledge.z*.91+mineral.z*.731+quartz.z*.593;
    let deposit=smoothstep(.153,.894,strata.b+chip*1.467);
    let quartzite=mix(vec3f(.19,.142,.094),vec3f(.376,.282,.187),deposit);
    let wash=smoothstep(.041,.47,.563+.36*(cracks.g-.5)+.417*(strata.r-.5)+chip*.624);
    let stain=mix(quartzite,vec3f(.348,.065,.016),sat(uv.x*1.21*wash));
    a=mix(stain,vec3f(.029,.012,.007),sat(uv.y*1.29*wash));
    a*=max(.461,1.+.638*chip+.241*(cracks.b-.5));
    n=normalize(n+ledge.d*.241+mineral.d*.141+quartz.d*.096);
    let satline=1.-smoothstep(.018,.343,q.y+.103*(strata.b-.5));
    a*=1.-.649*satline;
    r=clamp(.719-.486*satline+quartz.g*.74,.19,.95);
    let lip=smoothstep(4.986,5.791,q.x);
    radiance+=vec3f(.293,.143,.073)*lip*lip*pow(sat(n.x),1.9);
    ao*=.784+.216*smoothstep(-.181,.097,chip);
    radiance+=a*vec3f(.138,.067,.056)*smoothstep(.06,.441,q.y);
 }
