// BODY
if(tag>=880. && tag<=882.){
    let st=p.xy+vec2f(.36,.22)*p.z;
    let grain=tex(st*1.217);
    if(tag==880.){
        // Fine creases in aluminized insulation between the actual folded seams.
        let tension=tex(st*vec2f(.311,.127)+.014*grain.gb);
        let ridge=(tension.rgb-.5)*1.071+.671*(grain.rgb-.5);
        n=normalize(n+ridge-dot(n,ridge)*n);
        a*=.83+.39*tension.b;
        r=.237+.217*grain.r;
        radiance+=a*vec3f(.041,.032,.019);
    }
    if(tag==881.){
        // The narrow windows are pitched downward to reflect the sunlit ground.
        let ray=reflect(-v,n);
        let rim=1.-sat(dot(v,n));
        let hill=-.037+.021*cos(42.*ray.x)+.017*cos(107.*ray.x+1.23);
        let terrain=1.-smoothstep(hill-.013,hill+.004,ray.y);
        let polarizer=vec3f(.013,.031,.053)*(.49+rim);
        radiance+=polarizer+terrain*vec3f(.078,.106,.133)*(.37+.71*grain.r);
        radiance+=vec3f(.091,.141,.217)*exp(-abs(ray.y-hill)*146.);
    }
    if(tag==882.){
        let grit=tex(st*vec2f(3.47,.157));
        let seal=smoothstep(.331,.537,grain.z);
        n=normalize(n+.051*(grit.rgb-.5));
        r+=.121*(grit.g-.5);
        a*=.93+.073*seal+.133*(grain.g-.5);
    }
}
