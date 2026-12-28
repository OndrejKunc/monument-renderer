// Star to Star. The voice is drawn with light in free space.
// BODY

 if(tag==760.||tag==761.||tag==762.||tag==763.||tag==764.||tag==765.){
    let t=c.eye.w;
    let cameo=prm.x>.5;
    let life=select(c.aux[0].x,1.,cameo);
    let unionLight=select(c.aux[0].z,prm.y,cameo);
    let isolated=select(c.aux[2].x,.471,cameo);
    let crest=sin(5.*q.x-3.1*t+.74*q.y);
    let front=smoothstep(.047,.71,life-.053*q.y);
    let tilt=sat(dot(s.n,v));
    let contour=pow(1.-tilt,2.86);
    let sides=dot(normalize(ob.m[0].xyz),v);
    let transmission=mix(1.,.04,smoothstep(.096,.376,-q.x*sign(sides))*smoothstep(.261,.612,abs(sides)));
    let soft=smoothstep(-.144,.052,dot(s.n,v))*transmission;
    let height=q.y+.018*sin(q.x*4.3+t);
    let sweep=exp(-s2((height-.764*sin(.84*t+.22*q.x))/.112));
    let diffuse=sat(dot(s.n,normalize(vec3f(-.311,.864,.21))));
    let pulse=.811+.188*sin(.83*t+q.x*5.2+q.y*2.7);
    let lamp=vec3f(.14,.593,1.);
    let pearl=vec3f(.69,.921,1.);
    let sunlit=vec3f(1.,.469,.108);
    let shade=sat(.134+.27*diffuse+.423*contour+.216*sweep);
    let tint=mix(mix(lamp,pearl,shade),sunlit,unionLight*.77);
    let sculpt=(.079+.457*diffuse+.211*sweep+1.42*contour)*soft*ao*mix(1.32,1.,isolated);
    if(tag==760.){
        let seq=uv.x*1.34+.42*uv.y-.287*t;
        let bolt=exp(-s2((fract(seq)-.5)*39.));
        let carrier=.24+.39*uv.y+.23*pulse+.437*bolt;
        radiance+=front*tint*sculpt*carrier*select(c.aux[1].z,1.35,cameo);
    }
    if(tag==761.){
        let seed=fract(uv.y*174381.1);
        let sparkle=.71+.621*cos(t*(1.17+seed)+25.41*seed);
        let peak=pow(seed,7.61);
        radiance+=front*tint*sculpt*(.61+2.47*peak)*sparkle*1.36*select(c.aux[1].w,.86,cameo);
    }
    if(tag==762.){
        let end=sin(PI*uv.x);
        let ink=mix(pearl,sunlit,unionLight);
        let outward=normalize(ob.m[0].xyz)*sign(q.x);
        let visible=smoothstep(-.472,-.027,dot(outward,v));
        let intensity=mix(1.34,.836,isolated)*(1.-.329*smoothstep(.011,.082,q.y));
        radiance+=front*ink*end*(.376+.44*uv.y)*visible*intensity;
    }
    if(tag==765.){
        let nearSide=1.-.998*smoothstep(-.044,.067,-(uv.x-.5)*sign(sides));
        let thread=sin(PI*uv.x)*(.413+.41*uv.y);
        let arc=exp(-s2((uv.x-.5)*8.));
        let warmth=mix(pearl,sunlit,unionLight);
        let strength=.576+.34*ob.motion.x+.16*prm.z+.1*prm.w;
        radiance+=front*nearSide*thread*warmth*strength*(1.+arc*.36);
    }
    if(tag==763.||tag==764.){
        let pulse2=.664+.443*sin(11.62*uv.y-1.6*t+.371*q.y);
        let bolt=exp(-s2((fract(1.43*uv.x-.327*t+.131*uv.y)-.5)*38.));
        let glow=sin(PI*uv.x)*(.317+1.13*uv.y)*(.194*pulse2+bolt*1.57);
        let orient=normalize(ob.m[0].xyz)*sign(q.x);
        let lightward=select(smoothstep(-.79,-.08,dot(orient,v)),1.,tag==764.);
        let under=smoothstep(.968,1.37,-q.y);
        radiance+=front*tint*glow*select(1.516,.803*under,tag==764.)*lightward;
    }
    if(c.fx.w==836.){
        let aperture=exp(-s2((q.y+.589)*2.647)-s2(q.x*2.7));
        let lens=select(1.537+.937*aperture,2.217,tag==765.);
        radiance*=select(lens,1.193,tag==763.||tag==764.);
    }
    a=vec3f(.0);m=.998;r=.93;
 }
 if(tag==755.&&c.fx.w==700.){
    let theta=atan2(p.y-2.67,p.x+1.e-6);
    let phase=theta-c.eye.w*.74;
    let beam=exp(-s2(sin(phase)*5.71));
    let energy=mix(.16,1.,c.aux[0].x);
    let bank=smoothstep(4.,6.,abs(p.x));
    let distant=smoothstep(6.4,11.,-p.z);
    let bars=.4+.6*smoothstep(-.961,.11,cos(p.z*1.659));
    let fade=(1.-bank*(1.-.137*bars))*(1.-distant*.97);
    let support=mix(1.,.693,smoothstep(.73,1.,energy));
    emission*=support*fade*(mix(.074+.123*energy,.281,prm.x)+beam*.357+.072*c.tick.y)*(1.-.999*c.aux[2].x);
    a=mix(a,vec3f(.994,.43,.128),(.94-.94*prm.x)*c.aux[0].z);
 }
 if(tag==756.){
    emission=.267+6.6*select(1.,c.aux[2].y,c.fx.w==700.);
    if(c.fx.w==704.){emission=.14+1.93*smoothstep(114.789,115.086,c.eye.w);}
 }
 if(tag==757.){
    let pilot=select(1.,c.aux[2].y,c.fx.w==700.);
    let fire=select(smoothstep(.73,1.,pilot),smoothstep(prm.y-.07,prm.y+.06,pilot),prm.y>.0);
    let cool=vec3f(.217,.741,1.);
    let warm=vec3f(1.,.51,.091);
    emission=.076;
    radiance+=mix(cool,warm,prm.x)*fire*mix(6.6,2.1,prm.x);
 }
