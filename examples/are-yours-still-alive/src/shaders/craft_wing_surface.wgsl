// BODY
if(tag==888.){
    let grain=textile(q.xz*1.173,9);
    let fiber=tex(q.xz*vec2f(3.47,6.11)+q.y*.337);
    let pores=tex(q.xz*vec2f(13.71,7.19)+.031*grain.rg);
    let distanceToRib=abs(fract(uv.x+.5)-.5);
    let edge=max(.0017,.641*fwidth(uv.x));
    let band=1.-smoothstep(.051-edge,.058+edge,distanceToRib);
    let welt=1.-smoothstep(.003,.011+edge,abs(distanceToRib-.051));
    let thread=1.-smoothstep(.003,.01+edge,abs(distanceToRib-.02));
    let stitch=thread*smoothstep(-.4,.43,sin(uv.y*471.));
    let leading=1.-smoothstep(.006,.017,uv.y);
    let seam=1.-smoothstep(.002,.006,abs(uv.y-.044));
    let trailing=smoothstep(.971,.993,uv.y);
    let wood=1.-smoothstep(.006,.021+edge,distanceToRib);
    let bracing=exp2(-s2((uv.y-.221)/.021))+.747*exp2(-s2((uv.y-.653)/.019));
    let tension=prm.x;
    let pigment=.923+.369*grain.b+.173*fiber.r+.091*(pores.g-.5);
    a*=pigment*(1.-tension*sat(.164*band+.247*welt+.211*wood+.319*leading+.271*trailing+.237*seam));
    a=mix(a,vec3f(.413,.237,.107),tension*.437*stitch);
    n=normalize(n+basis*vec3f(.076*grain.rg,.083*(pores.g-.5)));
    r=clamp(r+.113*grain.a-.136*band,.271,.827);
    let through=sat(dot(-n,c.sun.xyz));
    let spine=1.-tension*sat(.39*band+.243*wood+.219*bracing);
    let warm=vec3f(1.,.867,.717);
    // Start the transmission shadow test on the sunward face, above the
    // internal spars. The upper wing can eclipse the lower as the pilot banks.
    var light=1.;
    if(through>.031 && tension>.5){
        let shell=.047+.164*sin(PI*pow(max(.0,uv.y),.641));
        let shift=min(1.23,shell/max(through,.129));
        let test=p+c.sun.xyz*shift*(.931+.367*rand);
        light=.513+.487*shadow(test,-n,rand);
    }
    if(prm.y>.5){
        a=vec3f(.194,.0041,.004)*pigment;
        radiance+=a*(.21+.231*through);
    }else{
        radiance+=a*(.037+through*c.key.rgb*warm*spine*.117*light);
    }
}
if(tag==889.){
    let weave=tex(uv*vec2f(.241,1.31));
    let hem=1.-smoothstep(.006,.024,abs(abs(uv.x-.5)-.417));
    let thread=1.-smoothstep(.004,.016,abs(abs(uv.x-.5)-.449));
    a=mix(a,vec3f(.93,.47,.093),hem+.43*thread);
    a*=.83+.337*weave.r;
    n=normalize(n+(weave.rgb-.5)*.117);
    let through=sat(dot(-n,c.sun.xyz));
    radiance+=a*(.273+.527*through)+vec3f(.037,.003,.001);
}
if(tag==890.){
    let st=q.xz*vec2f(5.1,3.7)+q.y*.317;
    let wood=textile(st*.437,7);
    let curl=tex(st+.021*wood.rg);
    let line=tex(st*3.71+.037*curl.rg);
    let fiber=.871+.147*wood.g+.217*curl.b+.139*(line.b-.51);
    a*=fiber;
    n=normalize(n+basis*vec3f(.117*wood.xy,.037*(line.g-.5)));
    r=clamp(r+.061*wood.b,.191,.571);
    let rim=pow(1.-sat(dot(n,v)),2.);
    radiance+=a*.116+rim*(.031+.037*curl.r)*vec3f(1.,.633,.391);
}
if(tag==891.){
    let q0=vec2f(atan2(q.x,q.y-.061),q.z);
    let scuff=tex(q0*vec2f(.237,2.117));
    let fleck=tex(q0*vec2f(1.737,4.717)+.011*scuff.rg);
    let noise=.37*scuff.b+.713*fleck.g;
    let rim=pow(1.-sat(dot(n,v)),2.);
    let sky=reflect(-v,n);
    let hot=sat(dot(sky,c.sun.xyz));
    let glint=pow(hot,31.);
    a*=.881+.211*noise;
    n=normalize(n+.027*(fleck.rgb-.5));
    r=clamp(r+.139*(noise-.51),.174,.61);
    radiance+=rim*(vec3f(.079,.167,.216)*(.61+.561*sky.y)+vec3f(1.,.47,.137)*glint);
}
