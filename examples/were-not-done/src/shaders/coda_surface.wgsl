// Gilded roman capitals under a travelling strip source.
// BODY
 if(tag==490.||tag==491.){
    let face=smoothstep(.649,.979,abs(n.z));
    let cut=c.aux[2].y;
    let u=p.x*.91+p.y*.397;
    let lightStrip=exp(-s2((u+4.731-5.77*cut)*.91));
    let crest=exp(-s2((u+4.831-5.77*cut)*5.7));
    let clean=tex(p.xy*vec2f(.11,.395));
    let scratch=tex(p.xy*vec2f(.317,11.17));
    let alum=tex(p.xy*vec2f(2.31,.17));
    let mark=.141*(clean.g-.5)+.158*(scratch.b-.5)+.091*(alum.r-.5);
    let coat=survey(p*.571,normalize(s.n),basis,5);
    n=normalize(n+vec3f((clean.gr-.5)*.084,.0)+coat.d*.161);
    r=clamp(r+mark+.031*coat.g,.124,.641);
    let hot=c.aux[1].y;
    a*=1.+mark+.174*coat.z;
    if(tag==490.){
        let row=select((p.y+.611)*.747,(p.y-.751)*1.591,p.y>.276);
        let glint=exp(-s2((row-.113-.033*p.x-.029*sin(p.x*1.637))/.173));
        let body=vec3f(.931,.373,.052);
        let edge=vec3f(1.13,.943,.641);
        let tint=sat(.307+row*.827+clean.g*.16+glint*.317+lightStrip);
        let key=mix(body,edge,tint);
        a*=mix(vec3f(.96,.63,.364),vec3f(1.),tint);
        let intensity=.278+.19*tint+.113*glint+hot*.657+.77*lightStrip+.472*crest;
        radiance+=face*key*intensity*max(.537,1.+1.471*mark+coat.z*.519);
        radiance+=(1.-face)*vec3f(.311,.137,.039)*(.37+.71*crest);
    }else{
        radiance+=face*vec3f(.41,.208,.039)*(.67+.66*hot);
    }
 }
 if(tag==492.){
    let slope=smoothstep(.0,.91,n.z);
    let age=c.aux[2].y;
    let striation=cos(339.*q.z+cos(3.*q.y+q.x*.719));
    let heat=.952*smoothstep(-.669,-.346,age)*(1.-smoothstep(-.138,-.036,age));
    a*=mix(vec3f(.389,.433,.497),vec3f(4.047,2.331,.716),heat)*(1.+.129*striation);
    r=.47+.117*mask.g;
    n=normalize(n+.068*vec3f(detail.rb-.5,.0));
    radiance+=(1.-slope)*vec3f(.224,.113,.039)*(.31+heat)+heat*vec3f(.077,.037,.005);
 }
 if(tag==493.){
    let angle=radial(p.xy)*960.;
    let ridge=cos(angle*TAU);
    let w=1.-smoothstep(.15,.51,fwidth(angle));
    a*=.413+w*ridge*.137;
    n=normalize(n+w*vec3f(normalize(p.yx)*vec2f(.071,-.071)*ridge,.0));
    r+=.17;
 }
