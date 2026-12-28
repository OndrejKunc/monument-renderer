// The pilot's skin catches both sources. Her hand is made of contours
// of light, brightest on the thin edge where the fingers change direction.
fn loomCuticle(p:vec3f,anchor:vec2f,span:vec2f,slope:f32)->vec3f{
    let d=p.xy-anchor;
    let uv=(d-vec2f(slope*d.y,-slope*d.x))/span;
    let q=pow(abs(uv),vec2f(2.81));
    let outline=q.x+q.y;
    let mask=(1.-smoothstep(.93,1.14,outline))*smoothstep(.09,.131,-p.z);
    let tip=smoothstep(.694,.813,uv.y+.281*uv.x*uv.x);
    let cuticle=1.-smoothstep(-.883,-.693,uv.y+.418*uv.x*uv.x);
    return vec3f(mask,mask*tip,mask*cuticle);
}
// BODY
 if(tag==766.){
    let rest=vec3f(uv,-ao);
    ao=.931;
    let flank=1.-sat(dot(n,v));
    let back=sat(dot(n,normalize(vec3f(.618,.174,-.919))));
    let front=sat(dot(n,normalize(vec3f(-.37,.386,.817))));
    let fold=smoothstep(.14,.41,q.y);
    let nail=loomCuticle(rest,vec2f(-.354,1.027),vec2f(.053,.065),-.024)
            +loomCuticle(rest,vec2f(-.047,1.149),vec2f(.058,.071),.037)
            +loomCuticle(rest,vec2f(.246,1.069),vec2f(.054,.066),.024)
            +loomCuticle(rest,vec2f(.663,.838),vec2f(.041,.054),.287);
    let base=vec2f(rest.x+.61*rest.z,rest.y-.27*rest.z);
    let island=textureSampleLevel(field,smoothRep,base*.637,.0);
    let pores=textureSampleLevel(field,smoothRep,base*1.791,.0);
    let wrinkles=textureSampleLevel(field,smoothRep,base*vec2f(.133,.816),.0);
    let mottling=textureSampleLevel(field,smoothRep,base*.159,.0);
    let skin=vec3f(.399,.171,.117);
    let knuckle=exp(-s2(8.61*(rest.y-.31)))+.77*exp(-s2(14.41*(rest.y-.714)));
    let joint=rest.y-.771+.431*s2(rest.x-.043)+.013*(mottling.r-.5);
    let arc0=exp(-s2(113.*joint))+.61*exp(-s2(134.*(joint+.021)));
    let crease=.17*pow(1.-wrinkles.b,1.34)*knuckle+.169*arc0;
    let vein=smoothstep(.571,.931,mottling.b)*(1.-smoothstep(.13,.46,rest.y));
    let heat=exp(-s2((q.y-.913)*3.11));
    let blush=(mottling.r-.5)*.167+.113*knuckle+.093*heat;
    let palm=rest.x+.233+.157*sin(5.71*rest.y)+.019*(mottling.g-.5);
    let web=exp(-s2((rest.y-.011)*4.37))*smoothstep(-.17,.239,rest.z+.163);
    let line=web*exp(-s2(47.1*palm));
    let creaseA=rest.y-.163+.089*sin(4.17*rest.x)+.013*mottling.g;
    let lifeline=(exp(-s2(76.61*creaseA))+.461*exp(-s2(71.11*(creaseA+.031))))*web;
    let flush=blush+.071*line+.091*lifeline;
    a=skin*(.717+.216*pores.r+.214*mottling.g+.093*island.r)+vec3f(.25,-.11,-.13)*flush;
    a*=1.-crease-.119*line-.133*lifeline-.113*smoothstep(.63,.91,island.g);
    a=mix(a,a*vec3f(.74,.97,1.06),vein);
    a=mix(a,vec3f(.494,.256,.192),.464*nail.x);
    a+=vec3f(.19,.132,.093)*(nail.y+.36*nail.z);
    n=normalize(n+(.223*(pores.rgb-.5)+.113*(wrinkles.rgb-.5)+.131*(island.gbr-.5))*(1.-nail.x));
    r=mix(.541+.19*(pores.g-.5),.329,nail.x);
    let lit=vec3f(1.,.307,.087)*(.109*back+.063*pow(flank,3.8));
    let through=vec3f(1.,.167,.076)*(.047+.096*flank)*fold;
    radiance+=(lit+through)*(.136+.864*front)+skin*(.051+.047*front);
 }
 if(tag==768.||tag==769.||tag==774.){
    let t=c.eye.w;
    let tilt=sat(dot(n,v));
    let contour=pow(1.-tilt,2.4);
    let blue=vec3f(.089,.523,1.);
    let mist=vec3f(.59,.91,1.);
    let shade=sat(dot(n,normalize(vec3f(-.51,.784,-.31))));
    let wave=sin(q.x*7.13+1.3*q.y-1.42*t);
    let front=.283+.717*smoothstep(-1.517,-.883,q.y);
    if(tag==768.){
        let noise=textureSampleLevel(field,smoothRep,.067*q.xy+.036*q.zx,.0);
        let turn=.046*sin(q.y*8.46+t*1.26)+.02*sin(6.76*q.x-.46*t);
        let sweep=q.y+.227*q.z+.237*q.x+.091*wave+.143*(noise.r-.5);
        let crosshatch=fract(37.1*sweep);
        let line=exp(-s2(8.71*(crosshatch-.5)));
        let flow=fract(48.2*(q.x+.37*q.z+turn+.064*(noise.b-.5)));
        let hair=exp(-s2(7.71*(flow-.5)));
        let pulse=exp(-s2(6.7*(fract(.671*q.y-.453*t+.039*wave)-.5)));
        let flicker=.471+.529*noise.g;
        let energy=(.019+.061*shade+flicker*(.097*line+.576*hair))+(.681+.347*pulse)*contour;
        radiance+=mix(blue,mist,.38*shade+.61*contour)*energy*front;
    }
    if(tag==769.){
        let seed=fract(uv.y*11781.16);
        let energy=(.27+.193*sin(1.31*t+seed*7.81)+pow(seed,6.)*2.7)*(.3+1.1*contour+.64*shade);
        radiance+=mix(blue,mist,seed)*energy*front;
    }
    if(tag==774.){
        let seed=uv.y;
        let u=uv.x*1.877;
        let rush=exp(-s2(24.*(fract(u*1.6+1.37*seed+t*.81)-.5)));
        let energy=(.127+.39*seed+2.7*rush)*(.6+.31*cos(seed*23.11-t*1.14+u*7.7));
        radiance+=mix(blue,mist,seed)*energy*smoothstep(.0,.046,u)*(1.-smoothstep(.73,1.,uv.x));
    }
    a=vec3f(.0);m=.95;r=.946;ao=1.;
 }
 if(tag==775.||tag==776.){
    let t=c.eye.w;
    let elapsed=c.aux[0].x;
    let seed=fract(uv.y*92831.41);
    let start=smoothstep(-.47,-.139,elapsed);
    let amber=vec3f(1.,.431,.061);
    let silver=vec3f(.627,.871,1.);
    let blue=vec3f(.089,.539,1.);
    let u=select(uv.x,fract(q.x+elapsed*(.367+seed*1.317)),tag==775.);
    let phase=smoothstep(-.1,.173,elapsed)*smoothstep(.043,.914,u+seed*.361);
    let burst=exp(-s2((u-.723*elapsed-.316)*7.143));
    let shade=mix(mix(blue,silver,seed*.761),amber,phase);
    let flicker=.377+.793*pow(.5+.5*sin(seed*44.17+8.37*t+2.17*u),2.71);
    let shine=select(.211+.391*burst,.71+2.11*burst+1.341*seed,tag==775.);
    radiance+=shade*shine*flicker*start;
    a=vec3f(.0);m=.95;r=.946;
 }
 if(tag==779.){
    let elapsed=c.aux[0].x;
    let distance0=distance((ob.m*vec4f(q,1.)).xyz,c.aux[3].xyz);
    let age=elapsed-.162*distance0;
    let seed=fract(uv.y*12792.7);
    let wave=exp(-s2((age-.11)*7.4));
    let twinkle=.23+.971*pow(.5+.5*sin(seed*71.37+c.eye.w*7.381),3.);
    let shade=mix(vec3f(1.,.437,.067),vec3f(.144,.594,1.),smoothstep(.56,.671,seed));
    let flux=(.381+.57*wave+1.31*seed)*twinkle*smoothstep(-.06,.051,age);
    radiance+=shade*flux;
    a=vec3f(.0);m=.95;r=.946;
 }
 if(tag==766.||tag==778.){
    let t=c.eye.w;
    let span=distance(p,c.aux[3].xyz);
    let path=mindPlasma(7.31*q)*.047;
    let age=c.aux[0].x-.162*span+path-.024;
    let arrival=smoothstep(-.057,.031,age);
    let flank=1.-sat(dot(v,n));
    let life=smoothstep(-.073,.063,age);
    let gold=vec3f(1.,.379,.071);
    let sky=vec3f(.076,.551,1.);
    let hot=exp(-s2((age-.014)*19.31))*arrival;
    let filaments=mindConstellation(q*.091,n,t,life);
    let shade=select(.497,.956,tag==766.);
    if(tag==778.){
        let cloth=textureSampleLevel(field,smoothRep,vec2f(2.31,1.74)*l0,.0);
        let thread=sin(q.y*837.1)*sin(atan2(q.z,q.x+.00001)*314.);
        a*=.631+.73*cloth.g+.113*thread;
        n=normalize(n+.184*(cloth.gbr-.5));
    }
    let rim=(.431+.671*flank)*pow(flank,2.41)*life;
    radiance+=filaments*(1.+.361*hot)*shade;
    radiance+=gold*(.367*hot+.153*rim)+sky*.217*rim;
 }
 if(tag==768.||tag==769.){
    let t=c.eye.w;
    let distance0=distance(p,c.aux[4].xyz);
    let time=c.aux[0].x+.431;
    let approach=smoothstep(-.41,-.016,time);
    let arc=exp(-s2((time+.177*distance0-.243)*6.37));
    let trail=mindConstellation(q*.097,n,t,approach);
    let blue=vec3f(.097,.469,1.);
    let energy=exp(-distance0*7.18)*smoothstep(-.46,.0,time);
    radiance+=mix(blue*lum(trail),trail,.21)*(.61+.663*arc);
    radiance+=blue*energy*(.361+1.433*arc);
 }
