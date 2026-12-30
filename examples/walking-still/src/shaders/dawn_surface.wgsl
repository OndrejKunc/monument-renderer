// BODY
 // Water and the roads are below the cloud ceiling. A single
 // twilight band sweeps downriver and remains in the next landscape.
 if(tag==441.){
    let u=dot(q.xz,vec2f(.7674,-.6411));
    let flicker=tex(vec2f(.147*u+.26*c.eye.w,2.13*uv.y));
    let water=tex(q.xz*.061+.126*flicker.gr);
    let ripples=tex(q.xz*.614+vec2f(.31*c.eye.w, .0));
    let fresnel=pow(1.-sat(dot(v,n)),3.);
    let rift=vec3f(.049,.104,.191)+fresnel*vec3f(.18,.263,.322);
    let hazeStreak=.861+.127*cos(.17*u+4.31*water.b)+.426*(ripples.r-.46);
    let sky=rift*hazeStreak*(.617+.337*water.g);
    let foam=smoothstep(.55,.866,abs(uv.y)+.123*(flicker.g-.56));
    let broken=smoothstep(.41,.761,.51*ripples.g+.26*water.r+.23*flicker.r);
    let gold=exp(-s2((dot(n,normalize(sun+v))-.851)*8.71));
    let reflection=gold*broken*(1.-smoothstep(47.32,50.43,c.eye.w));
    let hour=c.eye.w+.00373*(u-120.);
    let lanterns=smoothstep(47.92,48.87,hour)*uv.x*broken;
    let haze=vec3f(.054,.103,.15)*foam*broken;
    let light=sky+haze+vec3f(1.37,.682,.24)*reflection+vec3f(2.87,.647,.114)*lanterns;
    return GBuffer(vec4f(light,.0),vec4f(n*.5+.5,.71));
 }
 var valley=ZERO;
 var floorBlend=.0;
 if(tag==440. && q.y< -53.){
    floorBlend=1.-smoothstep(-71.,-53.,q.y);
    let shore=uv.y;
    let herb=tex(q.xz*.021+q.y*.017);
    let canopy=tex(q.xz*.127+.107*herb.gb);
    let soil=tex(q.xz*.417+.097*herb.rr);
    let stone=rock(q*.43,n,13);
    let grain=.41*canopy.g+.32*herb.r+.27*soil.b;
    let dark=vec3f(.0093,.021,.031);
    let grey=vec3f(.124,.143,.181);
    let bank=smoothstep(-.77,1.31,shore);
    let mountain=smoothstep(16.,61.,shore)+.44*(1.-sat(n.y));
    let face=.517+.683*dot(n,normalize(vec3f(.76,.341,-.632)));
    let granite=mix(dark,grey,grain)*face*(.92+1.48*stone.z);
    let grass=vec3f(.047,.064,.073)*(.837+.43*herb.g);
    let forest=.37+.61*smoothstep(.284,.68,grain);
    let grit=vec3f(.17,.18,.172)*(.52+.281*soil.r);
    let terrace=mix(grit,grass*forest,bank);
    let lane=abs(shore-3.49-1.42*(herb.r-.5)-.43*(canopy.b-.5));
    let surf=vec3f(.071,.061,.041)*exp(-s2(1.59*lane));
    let floor=mix(terrace+surf,granite,sat(mountain));
    let darken=mix(.86,.43,smoothstep(47.73,50.56,c.eye.w));
    let hour=c.eye.w+.00373*(dot(q.xz,vec2f(.7674,-.6411))-120.);
    let bloom=smoothstep(47.98,49.17,hour);
    let wake=bloom*ao*(.338+.963*canopy.b+.227*soil.g);
    let fires=vec3f(.359,.084,.013)*wake;
    valley=floor*darken+fires;
 }
 if(tag==440.){
   let basin=1.-smoothstep(-42.,-30.,q.y);
   uv.y=mix(clamp(uv.y,.0,1.),n.y,basin);
   ao=mix(ao,.771,basin);
 }
 if(tag==430. || tag==440.){
   // Direct sunlight comes from a relief horizon bake. The avalanche
   // chutes below it still receive the blue hours of light from the sky.
   let ledge=tex(q.xz*.0117+q.y*vec2f(.0137,-.0163));
   let rockface=rock(q*.367,n,13);
   let mineral=rock(q*vec3f(.061,.144,.087),n,3);
   let ground=rock(q*1.17,n,0);
   let chips=.61*rockface.z+.29*mineral.z+.1*ground.z;
   let pockets=uv.y+.23*chips+.114*(ledge.b-.5);
   let iceLine=select(.017,.87,c.fx.w==14.);
   let frost=smoothstep(-21.,32.,q.y+17.*(ledge.g-.5));
   let deposit=smoothstep(.537,.746,pockets)*max(iceLine,frost)*prm.x;
   let black=vec3f(.071,.064,.071);
   let oxide=vec3f(.279,.214,.173);
   let basalt=mix(black,oxide,sat(.863*ledge.r+2.31*chips));
   let granite=basalt*max(.29,.773+2.61*chips);
   let grass=vec3f(.084,.102,.049)*(.74+.34*ledge.g);
   let low=(1.-frost)*smoothstep(.493,.91,pockets)*(1.-prm.y);
   let wall=mix(granite,grass,low*(1.-iceLine));
   let drift=vec3f(.637,.731,.897)*max(.31,1.+2.371*chips);
   let albedo=mix(wall,drift,deposit);
   let strata=.29*mineral.d+.47*rockface.d+.123*ground.d;
   n=normalize(n+strata*(1.-deposit*.47));
   let facing=sat(dot(n,sun)*.94+.07);
   let maskSun=smoothstep(.08,.836,uv.x);
   let key=c.key.rgb*maskSun*(.17+.84*pow(facing,.926));
   let snowSky=mix(c.sky.rgb*vec3f(.62,.85,1.24),c.horizon.rgb,.097);
   let ambient=snowSky*(.51+.17*n.y)*(.74+.39*uv.y);
   let sunlit=albedo*(ambient+key)*clamp(ao,.23,1.);
   let ridge=pow(1.-sat(dot(n,v)),4.)*maskSun*.117;
   let colour=mix(sunlit+ridge*c.key.xyz*(.27+deposit),valley,floorBlend);
   return GBuffer(vec4f(colour,.0),vec4f(n*.5+.5,.923));
 }
 if(tag==409.){
   let high=prm.x>.5;
   let c1=tex(q.xz*.0114+q.y*.0083);
   let rough=rock(q*.037,n,13);
   let face=sat(n.y+.357*rough.z+.18*(c1.r-.5));
   let ice=smoothstep(.57,.867,face)*smoothstep(-2.,20.,p.y+11.4*(c1.b-.5))*prm.y;
   a*=max(.11,1.+2.61*rough.z+.838*(c1.b-.5));
   a=mix(a,vec3f(.62,.741,.87),ice*.931);
   if(!high){a=mix(a,vec3f(.157,.173,.031),smoothstep(.278,.77,c1.r)*face*.61);}
   n=normalize(n+rough.d*.41);
   ao*=.52+.48*face;
 }
 if(tag==410. || tag==411.){
    let scale=select(1.34,.83,tag==411.);
    let chalk=rock(q*scale,n,select(12,1,tag==410.));
    let pebble=rock(q*scale*6.73+vec3f(.175,.351,.098),n,3);
    let sandy=tex(q.xz*.217);
    if(c.fx.w==11. && tag==410.){
       let bed=smoothstep(8.61,11.38,q.x+.91*(sandy.b-.5));
       a=mix(a,vec3f(.293,.102,.026),bed);
       let damp=1.-smoothstep(9.87,10.71,q.x+.64*(sandy.b-.5));
       r*=1.-.59*damp;
    }
    let wash=tex(q.xz*.041);
    let path=1.-smoothstep(.013,1.17,abs(q.z)+.411*(sandy.r-.5));
    a*=max(.162,.83+1.317*chalk.z+1.76*pebble.z+.412*(wash.b-.5));
    a*=1.+path*.18;
    n=normalize(n+chalk.d*.43+pebble.d*.323);
    r=clamp(r+.62*pebble.g,.18,1.);
    ao*=.74+.26*smoothstep(-.218,.29,chalk.z);
    if(c.fx.w==14.){
       a=mix(a,vec3f(.621,.737,.872),.59*smoothstep(.31,.91,n.y));
       r=.48;
       radiance+=vec3f(.14,.227,.32)*smoothstep(.712,.931,fine2.b)*sat(dot(n,sun));
    }
 }
 if(tag==412. || tag==414.){
    let tip=sat(uv.x);
    let stripe=tex(q.xz*.071+q.y*.0091);
    a*=max(.217,.657+.559*uv.y+.812*(stripe.g-.5));
    let warm=vec3f(.97,.624,.261);
    let veil=pow(sat(dot(-v,sun)),3.);
    radiance+=a*c.key.rgb*(.034+.153*veil)*(.31+.69*tip);
    if(c.fx.w==11. || c.fx.w==12.){
       let inland=smoothstep(8.68,10.72,q.x);
       a*=mix(vec3f(1.),vec3f(1.91,1.079,.64),inland);
       radiance+=.166*warm*veil*tip*inland;
    }
    n=normalize(n+vec3f(.13,.236,.07));
 }
 if(tag==413.){
    let wood=rock(q*vec3f(7.7,.972,7.7),n,7);
    a*=max(.12,1.+wood.z*2.67);
    n=normalize(n+wood.d*.514);
 }
 if(tag==416. || tag==417.){
    let felt=rock(q*1.57,n,select(10,8,prm.x>.5));
    let rosette=tex(vec2f(q.x+q.z*.56,q.y)*.71);
    let grooves=sin(71.*q.y+rosette.r*29.);
    n=normalize(n+felt.d*.387+vec3f(.021,grooves*.043,.013));
    a*=max(.14,.87+felt.z*1.33+.79*(rosette.r-.5)+.086*grooves);
    if(tag==417.){a*=.77;ao*=.873;}
    let edge=pow(1.-sat(dot(v,n)),3.)*sat(dot(-v,sun));
    radiance+=c.key.rgb*edge*a*.337;
 }
 if(tag==418.){
   a*=.91+.26*tex(q.xx*.6+q.yz*vec2f(.06,3.)).r;
 }
 if(tag==420.){
   m=.312;
   r=.125;
   a=vec3f(.023,.037,.052);
 }
 if(tag==421. || tag==428. || tag==429.){
   let crest=tag==428.;
   let curvature=tex(q.xz*1.617+q.y*2.17);
   let facet=normalize(cross(dpdx(p),dpdy(p))+.0000000001*n);
   let hull=normalize(facet*sign(dot(v,facet))+.038*(curvature.rbg-.5));
   let slope=select(n,hull,crest);
   let reflected=reflect(-v,slope);
   let star=normalize(vec3f(.19,.654,-.69));
   let sparkle=pow(sat(dot(reflected,star)),31.);
   let rim=pow(1.-sat(dot(slope,v)),2.73);
   let rimLight=pow(sat(dot(reflected,normalize(vec3f(-.37,.91,.39)))),9.);
   let ember=normalize(vec3f(.51,.37,-.58)-p);
   let glow=pow(sat(dot(reflected,ember)),17.);
   let base=vec3f(.021,.025,.037)+.17*levelProbe(slope);
   let blue=vec3f(.59,.733,.97);
   let warm=vec3f(2.66,1.31,.53);
   let sharp=vec3f(3.47,5.17,6.43);
   let fill=select(.053,.009,crest);
   let moon=sharp*(1.73*sparkle+.133*rimLight)+warm*glow;
   let glint=pow(sat(dot(reflected,normalize(vec3f(.22,-.428,-.91)))),21.);
   let rain=blue*(.611*rim+fill)+moon+glint*vec3f(7.31,4.84,1.71);
   if(crest){
     let g=tex(vec2f(.164*uv.y+.16*uv.x,uv.x*.276));
     let haze=tex(vec2f(.361*uv.y,.417*uv.x)+.17*g.rb);
     let spur=sin(15.*uv.y+g.r*3.47);
     let frost=sat(.247+1.09*(haze.b-.51)+.169*spur+.34*rim);
     let chance=fract(ign(s.clip.xy+c.resolution.w*17.)+.416);
     if(chance>frost){discard;}
   }
   let scale=select(1.,.736,tag==429.);
   let bounce=mix(base*.69,base*.83+rain,select(scale,.49,crest));
   return GBuffer(vec4f(bounce,.27),vec4f(slope*.5+.5,.091));
 }
 if(tag==114. && c.fx.w==14.){
    // Heat dies along the flaked edge as the point clears the last coal.
    let f=smoothstep(41.14,41.54,c.eye.w)*(1.-smoothstep(41.556,41.89,c.eye.w));
    let edge=smoothstep(.011,.026,length(q.xz)+.005*fine.g);
    let flake=tex(vec2f(.19*q.x+q.z,.62*q.y)*37.9);
    radiance+=vec3f(2.42,.321,.017)*f*edge*(.47+.79*flake.b);
 }
 if(tag==113.){
   let age=fract(uv.x*.339+c.eye.w*(1.013+uv.y*.647));
   let ember=(.38+.62*fract(uv.x*.831))*(1.-smoothstep(.17,.95,age));
   let tone=mix(vec3f(.483,.014,.002),vec3f(1.,.363,.045),ember);
   a=mix(a,tone,dawnPractical());
   emission*=mix(1.,.38+.74*ember,dawnPractical());
 }
 if(tag==422.){
   if(prm.x>.5){
     emission*=c.aux[1].y*(.91+.51*sin(mo.w*17.+c.eye.w*13.));
     let f=fract(c.eye.w*1.77+mo.w);
     let heat=fract(mo.w*121.3)*(1.-smoothstep(.18,.79,f));
     let colour=mix(vec3f(.79,.031,.003),vec3f(1.,.51,.114),heat*heat);
     a=mix(a,colour,dawnPractical());
     emission*=mix(1.,.41+1.37*heat,dawnPractical());
   } else {
     let mote=pyreMote(ob);
     let hot=fract(mo.w*16.23)*(1.-smoothstep(.19,.89,mote.x));
     a=mix(vec3f(.184,.009,.001),vec3f(1.,.447,.066),hot);
     emission=mote.z*(1.49+5.73*hot);
   }
 }
 if(tag==423.){
   let charge=c.aux[1].z;
   let after=1.-smoothstep(29.04,29.42,c.eye.w);
   let along=smoothstep(.71,.91,charge+.092*(p.y-3.27));
   if(charge<.007 || along<.076){discard;}
   let core=1.-.41*prm.x;
   let flux=(27.*charge*along+18.*c.aux[1].x)*core;
   a=ZERO;
   radiance=vec3f(.411,.716,1.34)*flux*(.161+.91*after);
 }
 if(tag==425.){
   let camp=fract(sin(floor(.19*ob.m[3].x)*.31+floor(.24*ob.m[3].z)*12.37)*243.1);
   let spark=smoothstep(.03,.16,c.aux[1].x-.37*camp);
   emission*=spark*(.673+.313*camp)*(.91+.21*sin(11.*c.eye.w+ob.m[3].x*4.));
 }
 if(tag==426.){
    let lumber=rock(q*vec3f(3.84,.687,3.84),n,7);
    let fibers=rock(q*vec3f(13.71,2.13,13.71),n,12);
    let bark=tex(uv*vec2f(2.13,.14));
    let grain=tex(uv*vec2f(5.43,1.67)+.041*bark.rb);
    let pits=.47*bark.g+.31*grain.b+.27*mask.r;
    let ridges=.527+1.23*lumber.z+.739*fibers.z+.79*grain.g;
    a*=max(.091,ridges);
    n=normalize(n+lumber.d*.371+fibers.d*.211);
    ao*=.547+.557*pits;
    let t=c.eye.w-29.04;
    let delta=q-vec3f(.22,3.465,.26);
    let wave=length(delta*vec3f(.438,.417,.51));
    let age=t-wave-.093+.131*(bark.b-.5)+.19*(mask.r-.53);
    let ignition=smoothstep(-.097,.21,age)*smoothstep(.0,.127,t);
    let dry=smoothstep(.68,1.84,q.y+.461*(mask.b-.5));
    let ember=ignition*dry;
    let hot=pyreField(q);
    // The ridges delaminate across the grain. Use aspect-scaled cellular
    // borders below the finer soot, not uninterrupted glowing stripes.
    let index=uv*vec2f(2.84,.77);
    let chip=tex(index+.049*(bark.rb-.5)+.013*(grain.rg-.5));
    let braid=cos(.847*q.y+9.34*q.z+6.9*q.x+.71*sin(13.*q.y+17.*q.z));
    let fissure=(1.-smoothstep(.0,.137,chip.a))*smoothstep(.31,.693,detail.b+.11*mask.b);
    let seam=.614-.641*s.ao+.283*grain.g+.275*detail.g+.39*(fine.b-.52);
    let crease=smoothstep(.467,.711,seam+.21*braid);
    let coal=smoothstep(.237,.782,mask.r+.436*(grain.r-.5)+.19*braid);
    let grainHeat=.83*fissure+.391*crease+1.79*fissure*crease;
    let live=.76+.13*sin(7.*t+.46*q.y+9.*q.x)+.11*sin(13.*t+6.21*q.y+11.47*q.z);
    let peak=.53+.47*(1.-smoothstep(.16,1.413,age));
    let spread=ember*(.17+.59*hot.r+.371*hot.g)*peak*live;
    let core=spread*grainHeat*(.38+.72*coal);
    radiance+=vec3f(5.41,.577,.024)*core+vec3f(4.2,2.1,.419)*core*core*core;
    radiance+=vec3f(.176,.017,.002)*ember*hot.g*hot.g*(.097+.816*coal);
    a*=1.-.84*ember;
 }
 if(tag==427.){
    let k=mo.w;
    let heat=1.-smoothstep(29.24,29.86,c.eye.w-.25*k);
    radiance=vec3f(5.47,1.34,.161)*(.16+.96*k)*heat;
 }
