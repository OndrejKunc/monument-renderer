// ATLAS_IN_CAST
// 128 periodic frames per band, 224 physical texels and 16 tiled texels
// of border per side. Explicit mip selection keeps the border invisible.
fn nordField(st:vec2f,clock:f32,slice:i32,lod:f32)->vec4f{
   let t=clock*128.;
   let j=i32(floor(t))&127;
   let a=slice*128+j;
   let b=slice*128+((j+1)&127);
   let pos=fract(st)*224.+vec2f(16.5);
   let uv0=(vec2f(f32(a%24),f32(a/24))*256.+pos)/vec2f(6144.,8192.);
   let uv1=(vec2f(f32(b%24),f32(b/24))*256.+pos)/vec2f(6144.,8192.);
   let weight=fract(t);
   let texel=mix(textureSampleLevel(atlas,linearAtlas,uv0,lod),textureSampleLevel(atlas,linearAtlas,uv1,lod),weight);
   return texel;
}
fn nordScalar(q:vec4f)->vec4f{return (q*255.-128.)/127.;}
fn nordDisplace(xz:vec2f,amount:f32,spacing:f32,t:f32)->vec3f{
   let texelSize=max(.00001,spacing);
   let a=nordScalar(nordField(xz/164.,t*.125,0,clamp(log2(texelSize*1.36),0.,3.92))).xyz;
   let b=nordScalar(nordField(xz/24.7,t*.25,2,clamp(log2(texelSize*9.07),0.,3.92))).xyz;
   let m=1.-smoothstep(.817,3.8,texelSize);
   let n=1.-smoothstep(5.1,18.,texelSize);
   return amount*(a*1.92*n+b*.266*m);
}
// Planing hulls have transoms. Keeping half-beam at the stern also keeps
// the first, short diverging pressure waves beside the rubber collar.
fn nordNightSection(y:f32,bow:f32,beam:f32)->f32{
    let t=sat(y);
    let offset=select(.017,.072,bow<6.);
    let w=pow(sat(1.-s2(1.-t)),select(.732,.497,bow<6.));
    let flare=select(.927,.969,bow<6.);
    return beam*(offset+flare*w)*(1.-.104*smoothstep(1.,2.11,y));
}

fn nordNightCrest(d:vec4f,track:vec4f)->f32{
    let bow=track.z;let x=d.x;let y=d.y;
    let scale=sqrt(.24+.062*bow);
    let lead=exp(-s2((y-.237)*1.824));
    let centre=exp2(-s2((x-d.z)/(.359*scale+.117)));
    let shoulder=exp2(-s2((x-d.z-1.11*scale)/(.749*scale)));
    let fan=exp2(-s2((x-d.w)/(.557*scale+.047*bow*max(.0,y))))*exp(-s2((y-1.17)*.469));
    let roll=sin(4.41*x-7.37*y+4.32*c.eye.w)+.411*sin(17.37*x-4.39*y+9.43*c.eye.w);
    let edge=lead*((.823+.173*roll)*centre-.316*shoulder);
    let crest=(.447+.057*roll)*fan;
    let tail=smoothstep(1.71,2.43,y)*exp(-s2(x/(.673+.098*bow)));
    let boil=tail*(.217+.274*sin(16.37*y+7.13*c.eye.w));
    return (crest+edge+boil)*scale*.316*track.w*smoothstep(-.046,.164,y);
}
fn nordPlaningCoordinates(xz:vec2f,track:vec4f)->vec4f{
   let d=xz-track.xy;
   let q=track.z-d.y;
   let along=q/max(.1,track.z);
   let beam=c.aux[3].y;
   let hull=nordNightSection(along,track.z,beam);
   let pressure=hull+(.177+.084*beam)*smoothstep(.0,.46,along);
   let kelvin=hull*.639+.178+max(.0,q)*.38;
   return vec4f(abs(d.x),along,pressure,kelvin);
}
// The launch cuts the surface along oblique lines running aft from the
// measured wetted strips (left, right, and their two outboard neighbours).
// Use metres here. A normalized ordinate on the fixed bow plane leaves a
// horizontal edge at the front of the wake whenever the boat pitches.
fn nordLaunchStart(side:f32)->vec2f{
    let water=c.aux[5];
    return mix(water.xz,vec2f(water.y,c.aux[4].x),smoothstep(-.109,.109,side));
}
fn nordLaunchBeam(run:f32,reach:f32)->f32{
    let span=clamp(reach,.71,1.39);
    let s=max(.0,run);
    let partial=s*mix(.371/span,.497,smoothstep(.74,3.8,s));
    return (.061+1.079*(1.-exp(-partial)))*(1.-.139*smoothstep(4.79,7.63,s));
}
fn nordLaunchFront(q:vec2f)->vec4f{
    let wet=nordLaunchStart(q.x);
    let run=wet.x-q.y;
    let beam=nordLaunchBeam(run,wet.x-wet.y);
    let shoulder=beam+.169*smoothstep(.07,1.59,run);
    let wing=.712*beam+.024+max(.0,run)*.391;
    return vec4f(abs(q.x),run,shoulder,wing);
}
fn nordLaunchRise(q:vec2f,force:f32)->f32{
    let d=nordLaunchFront(q);
    let x=d.x;let run=d.y;
    let along=max(.0,run);
    let head=smoothstep(-.079,.423,run-1.033*x);
    let t=c.eye.w-103.142;
    let drift=q.y+t*9.37;
    let chop=.061*sin(3.77*drift+4.16*q.x)+.027*sin(6.32*drift-5.67*q.x);
    let contact=x-d.z+chop;
    let lip=exp2(-s2(contact/(.163+.061*along)));
    let draw=exp2(-s2((contact-.57)/(.381+.048*along)));
    let near=(.187*lip-.043*draw)*exp2(-s2((run-1.63)*.396));
    let surge=exp2(-s2((x-d.w-1.37*chop)/(.22+.092*along)));
    let vee=.067*surge*exp2(-s2((run-3.23)*.187));
    // Both outboard jets aerate and broaden astern. Avoid a regular train of
    // transverse humps, which cuts evenly spaced dark holes into the foam.
    let aft=max(.0,-q.y-3.91);
    let prop=smoothstep(.0,.79,aft)*exp2(-s2(x/(1.084+.139*aft))-.21*aft);
    let churn=prop*(.037+.409*chop+.027*sin(5.47*q.x+drift*2.39));
    return head*force*(near+vee+churn);
}
fn nordPlaningY(xz:vec2f,track:vec4f)->f32{
   if(track.z<6.){return nordLaunchRise(xz-track.xy,track.w);}
   return nordNightCrest(nordPlaningCoordinates(xz,track),track);
}
fn nordWakeCoords(xz:vec2f,center:vec2f,bow:f32)->vec4f{
   let d=xz-center;
   let q=bow-d.y;
   let along=q/bow;
   let beam=bow*select(.174,.233,bow>17.);
   let wide=beam*pow(sat(1.-s2(1.-along)),.756);
   let nearHull=wide+.17+.084*bow*smoothstep(-.09,.45,along);
   let kelvin=.117+max(.0,q)*.325+.026*bow;
   return vec4f(abs(d.x),along,nearHull,kelvin);
}
fn nordWakeY(xz:vec2f,tracking:vec4f)->f32{
   let bow=max(.1,tracking.z);
   let rel=nordWakeCoords(xz,tracking.xy,bow);
   let spread=.078*bow+.127;
   let crest=exp(-s2((rel.x-rel.z)/spread)*1.43);
   let trough=exp(-s2((rel.x-rel.z-.133*bow)/spread)*.86);
   let near=exp(-s2((rel.y-.198)*2.1));
   let wash=exp(-s2((rel.x-rel.w)/(.116*bow+.12)))*exp(-s2((rel.y-1.11)*.52));
   let rough=sin(c.eye.w*4.74+rel.x*3.1+rel.y*8.46);
   let amp=min(.493,bow*.033)*tracking.w;
   return (near*((.887+.137*rough)*crest-.276*trough)+.342*wash)*amp*smoothstep(-.14,.136,rel.y);
}
// A shoreward travelling group shoals and pitches up on the last ledge.
fn nordBreakers(p:vec2f)->vec3f{
    let t=c.eye.w-105.67;
    let x=p.x;let y=p.y;
    let swell=sin(.247*x-.083*y+.711*t)+.47*sin(.61*x+.313*y-1.947*t);
    let sweep=.731*sin(.31*x-.37*y-1.137*t)+.241*sin(.517*x+.73*y+2.69*t);
    let radius=length(p*vec2f(.857,1.033));
    let bank=exp2(-s2((radius-17.)*.079));
    let wash=exp2(-s2(max(.0,radius-13.)*.069));
    let st=y+x*.139+.771*swell+.41*sweep+10.617*t;
    let a=(st-24.717);
    let b=(st-37.813);
    let ca=exp2(-s2(a*select(.313,.617,a<.0)));
    let cb=exp2(-s2(b*select(.347,.44,b<.0)));
    let ca0=exp2(-s2((a+2.701)*.196));
    let cb0=exp2(-s2((b+2.417)*.211));
    let attenuation=exp2(-s2((x-3.71)*.031));
    let height=((1.617*ca-.311*ca0)*(.741+.317*bank)+1.139*cb-.237*cb0)*attenuation;
    let rim=exp2(-s2((radius-18.7+swell*2.7)*.247));
    let islet=min(length((p-vec2f(32.,-4.1))*vec2f(.71,1.)),length((p-vec2f(-34.,6.37))*vec2f(.69,1.)));
    let far=exp2(-s2((islet-3.71+sweep)*.217));
    let density=(ca*.939+cb*.731)*attenuation+.61*rim+.53*wash+.96*far;
    return vec3f(height+.237*bank*swell,density,bank);
}
fn nordBlast(v:Vertex,ob:Object)->vec3f{
    let u=v.pos;let k=ob.motion;
    let drift=ob.params.x;
    let lead=drift==1.;
    let phi=TAU*u.z;
    let theta=TAU*v.uv.x;
    let radial=sqrt(v.uv.y);
    let delay=.257*u.x+.176*s2(u.y)+.07*sin(3.14*u.y);
    let age=max(.0,c.eye.w-k.z-delay);
    let power=.41+.731*pow(1.-u.x,1.471);
    let speed=k.w*power*(.719+.429*v.ao);
    let xz=k.xy+vec2f(select(5.117,3.717,lead)*cos(phi),2.579*sin(phi))*radial;
    // The highest drops carry on ahead while a north-westerly shreds the lip.
    let wind=vec2f(select(3.21,6.17,lead)*power,-1.43);
    let spread=vec2f(cos(theta),sin(theta))*(1.17+3.717*u.y);
    let velocity=vec3f(wind.x+spread.x,speed-9.81*age,wind.y+spread.y);
    let track=xz+(wind+spread)*age+vec2f(.671,-.317)*s2(age);
    let rise=.851+age*(speed-4.905*age);
    let alpha=smoothstep(.0,.117,age)*(1.-smoothstep(1.11,2.24,age));
    let spritz=normalize(velocity);
    let radius=(.007+.024*s2(v.uv.y))*alpha*select(1.,1.21,lead);
    let shape=v.n+spritz*.093*dot(v.n,spritz)*length(velocity);
    return vec3f(track.x,rise,track.y)+shape*radius;
}
fn nordSeaMesh(p:vec3f,spacing:vec2f,scale:f32)->vec3f{
   var pos=p+nordDisplace(p.xz,scale,max(spacing.x,spacing.y),c.eye.w);
   if(c.aux[2].w>.01){
      if(c.fx.w==102.){pos.y+=nordPlaningY(pos.xz,c.aux[2]);}
      else{pos.y+=nordWakeY(pos.xz,c.aux[2]);}
   }
   if(c.fx.w==102. && c.aux[3].w>3.5){pos.y+=nordBreakers(pos.xz).x;}
   return pos;
}
// The corner rings and the entire head of the sail are fixed. Pressure
// rolls along the belly in the wind, gathering cloth only where it is free.
fn nordSail(st:vec2f,phase:f32)->vec3f{
    let t=c.eye.w;
    let x=2.*st.x-1.;
    let y=1.-st.y;
    let span=max(.0,1.-x*x);
    let centre=sin(PI*y);
    let force=sin(t*2.661+phase+.721*x+.091*y);
    let loose=y*(span+.48*centre);
    let head=smoothstep(.0,.116,y);
    let pressure=centre*(.103+.062*span)*(.96+.041*force);
    let curve=y*(.109*span+.061);
    let knot=(x+.051*y-.028*force)/(1.+.113*y);
    let a=53.31*knot+2.331*phase-3.831*t+1.4*force;
    let b=86.47*x+11.71*y+.712*phase+2.3*force;
    let stress=exp(-y*14.)+.418*y*y+.799*s2(x);
    let ripple=(.0037*sin(a)+.0023*sin(b)+.00113*sin(181.*x+7.86*y+5.*t))*stress;
    let diagonal=sin(41.*(x-.077*force)-19.*y+phase+1.351*t);
    let corner=ripple*head*(centre+.691*span)+.00281*diagonal*loose;
    let roll=.012*sin(2.57*t-5.22*x+phase)*loose;
    let zz=curve*(1.-.317*centre)+pressure+roll+corner;
    let xx=x*(.5-.062*y-.017*centre)+.012*span*centre*force;
    let lifting=(.0094*force+.011*sin(7.*x+phase+2.67*t))*loose;
    let yy=.5-y+lifting-.028*span*y+.007*centre*sin(x*3.+phase);
    return vec3f(xx,yy,zz);
}
fn nordVane(st:vec2f,phase:f32)->vec3f{
    let t=c.eye.w;
    let u=st.x;
    let q=st.y-.5;
    let h=8.24*u-11.378*t+phase;
    let flap=.089*sin(h+.394*q)+.052*sin(2.183*h-.791*q);
    let tip=u*(.126*flap+.057*sin(h*.667+q*2.91));
    return vec3f(u*(.91+.031*flap),q*(1.-.52*u)+tip+.07*u*sin(h),u*flap);
}
fn nordSplashY(xz:vec2f,ob:Object,scale:f32)->f32{
    let w=(ob.m*vec4f(xz.x,.0,xz.y,1.)).xz;
    let dm=nordDisplace(w,scale,.123,c.eye.w);
    let wave=nordDisplace(w-dm.xz,scale,.123,c.eye.w);
    if(c.fx.w==102.){return wave.y+nordPlaningY(w,c.aux[2]);}
    let local=vec4f(.0,.0,ob.motion.x,.74);
    let hero=distance(ob.m[3].xz,c.aux[2].xy)<.1;
    let add=select(nordWakeY(xz,local),nordWakeY(w,c.aux[2]),hero);
    return wave.y+add;
}
// The two fans start on the wetted skin, arc away from the chine, and
// merge into the aerated bow wave. Wind and swell alter each crest.
fn nordLaunchFan(st:vec2f,ob:Object)->vec3f{
    let side=ob.params.x;
    let lane=ob.params.y;
    let wet=nordLaunchStart(side);
    let t=c.eye.w-103.142;
    let power=clamp(c.aux[2].w,.47,1.746);
    let u=st.x;let v=st.y;
    let wake=u*select(3.94+1.017*lane,1.49,lane>2.5);
    let along=wet.x-wake;
    let root=nordLaunchBeam(wake,wet.x-wet.y);
    let a=along+t*ob.motion.z*.897;
    let gust=1.94*side+2.17*lane;
    let pulse=.84*sin(2.917*a+.79*gust)+.29*sin(7.73*a+.47*v);
    let chop=.224*sin(4.13*a+gust+1.57*pulse)+.127*sin(8.43*a-gust+.39*pulse);
    let flick=.11*sin(13.13*a+gust*1.733+4.39*v+chop);
    let front=smoothstep(.0,.69,wake)*(1.-smoothstep(.29,1.,u));
    let energy=front*power*select(1.,.693,lane>2.5);
    let run=v*energy*(.817+.223*lane);
    let lateral=root*.967+run*(1.68+chop+flick+.177*v);
    let z=along-run*(1.583+.093*lane+.573*v-.396*chop);
    let p=vec2f(side*lateral,z);
    let y=nordSplashY(p,ob,ob.motion.w);
    let arc=4.*v*(1.-v)*energy*(.419+.057*lane);
    return vec3f(p.x,y+arc*(.987+chop+flick)-.086,p.y);
}
fn nordPlaningFan(st:vec2f,ob:Object)->vec3f{
    if(ob.motion.x<6.){return nordLaunchFan(st,ob);}
    let bow=ob.motion.x;
    let beam=ob.motion.y;
    let speed=ob.motion.z;
    let side=ob.params.x;
    let lane=ob.params.y;
    let t=c.eye.w;
    let power=clamp(c.aux[2].w,.47,1.746);
    let u=st.x;let v=st.y;
    let small=bow<6.;
    let skirt=lane>2.5;
    let y=select(.011+(.792+.197*lane)*u,-.04+.341*u,skirt);
    let z=bow*(1.-y);
    let size=sqrt(.247+.057*bow);
    let phase=z+speed*t*.678;
    let wind=side*1.471+1.24*lane;
    let fold=.347*sin(2.48*phase+wind)+.131*sin(6.76*phase+wind+v*1.83);
    let cut=7.863*phase+5.517*v+3.173*lane+.79*wind;
    let pinch=.69*sin(cut+2.139*fold)+.31*sin(cut*1.41+.693*fold+3.741*side);
    let mask=smoothstep(.0,.197,u)*(1.-smoothstep(.39,1.,u));
    let height=select(1.,.51,skirt)*size*mask*(.473+.392*power);
    let plume=height*(.98+.161*fold+.053*pinch);
    let root=nordNightSection(y,bow,beam)*.811;
    let run=(1.017+lane*.438)*v*plume;
    let stretch=run*(1.241+.439*fold)+v*v*plume*.27;
    let x=side*max(.007,root+stretch);
    let zz=z-run*select(.876,1.211,small);
    let waveY=nordSplashY(vec2f(x,zz),ob,ob.motion.w);
    let curl=(1.046+.108*lane)*plume*4.*v*(1.-v);
    let billow=(.723+.126*power+.121*pinch+.163*fold);
    let y0=waveY+curl*billow*(1.-.327*u)-.122;
    return vec3f(x,y0,zz);
}
fn nordFan(st:vec2f,ob:Object)->vec3f{
    if(c.fx.w==102.){return nordPlaningFan(st,ob);}
    let bow=ob.motion.x;
    let beam=ob.motion.y;
    let speed=ob.motion.z;
    let k=ob.motion.w;
    let side=ob.params.x;
    let lane=ob.params.y;
    let t=c.eye.w;
    let master=distance(ob.m[3].xz,c.aux[2].xy)<.1;
    let pulse=select(.69,clamp(c.aux[2].w,.37,1.43),master);
    let u=st.x;let v=st.y;
    let slit=lane>2.5;
    let along=select(.017+(.581+.083*lane)*u,-.069+.337*u,slit);
    let z=bow*(1.-along);
    let spread=pow(sat(1.-s2(1.-along)),.834);
    let extent=sqrt(.21+.066*bow);
    let pos=z+t*speed*.831;
    let a=pos*2.39+lane*1.94+side*2.81;
    let b=pos*4.67-1.11*t+side*1.98;
    let jitter=.22*sin(a)+.11*sin(b+1.3*sin(a))+.061*sin(15.71*pos+1.3*v+4.1*t);
    let foam=.741+.17*sin(a+1.92*v)+.19*sin(3.21*a+v)+.091*sin(17.317*pos+1.871*lane);
    let taper=smoothstep(.0,.157,u)*(1.-smoothstep(.54,1.,u));
    let power=taper*(.627+.513*pulse)*extent*select(1.,.317,slit);
    let w=(1.143+.322*lane)*v*power*(.878+.247*foam);
    let reach=.019+beam*spread*(.652+.059*lane)+jitter*.172;
    let x=side*max(.001,reach+w+.204*v*v*power);
    let z0=z-v*power*(.521+.46*lane+.18*foam);
    let base=nordSplashY(vec2f(x,z0),ob,k);
    let crest=(.73+.188*lane)*power*(.804+jitter+.193*foam);
    let profile=4.*v*(1.-v);
    let burst=profile*crest*(1.-.26*u)*(.58+.33*pulse);
    let billow=sin(5.*v+3.681*a+1.531*lane)*.081*power;
    let y=base+burst-select(.192,.067,slit)+billow;
    return vec3f(x,y,z0);
}
// The launch throws a low, broad sheet and a smaller veil of high drops.
// Reconstruct the wave elevation at the time and place of impact, so each
// airborne drop follows gravity independently of the current crest.
fn nordLaunchDrop(v:Vertex,ob:Object)->vec3f{
    let u=v.pos;let fade=v.uv;
    let side=ob.params.x;
    let speed=ob.motion.z;
    let t=c.eye.w;
    let close=u.x<.389;
    let duration=select(.497+.486*u.z,.321+.381*u.z,close);
    let f=fract(t/duration+u.y);
    let age=f*duration;
    let birth=t-age;
    let now=nordLaunchStart(side);
    let wet=mix(now,vec2f(3.57,2.614),smoothstep(.0,.29,age));
    let strip=select(.569+3.473*s2((u.x-.389)/.611),.217+1.571*s2(u.x/.389),close)+.383*u.z;
    let beam=nordLaunchBeam(strip,wet.x-wet.y);
    let x0=side*(beam+.171+.146*fade.y);
    let z0=wet.x-strip-age*speed;
    let w=(ob.m*vec4f(x0,.0,z0,1.)).xz;
    let dm=nordDisplace(w,ob.motion.w,.123,birth);
    let wave=nordDisplace(w-dm.xz,ob.motion.w,.123,birth);
    let pulse=.819+.263*sin(3.41*w.y+side)+.143*sin(8.071*w.y-3.13*side);
    let force=clamp(c.aux[2].w,.47,1.746)*pulse;
    let jet=(1.279+select(3.37,2.49,close)*s2(fade.x))*sqrt(force);
    let lateral=select(1.47+3.73*fade.y,2.183+4.061*fade.y,close);
    let forward=select(.136+.247*(1.-u.z),.287+.196*(1.-u.z),close);
    let vel=vec2f(side*lateral*sqrt(force),speed*forward);
    let p=vec2f(x0,z0)+age*vel;
    let y=wave.y+.174*force+age*(jet-4.905*age);
    let weight=smoothstep(.0,.083,f)*(1.-smoothstep(.713,1.,f));
    let rad=(.0037+.0109*s2(v.ao))*weight*sqrt(force)*select(.847,.91,close);
    let aim=normalize(vec3f(vel.x,jet-9.81*age,vel.y-.761*speed));
    let splash=v.n+.963*aim*dot(v.n,aim);
    return vec3f(p.x,y,p.y)+rad*splash;
}
fn nordDrop(v:Vertex,ob:Object)->vec3f{
    if(c.fx.w==102. && ob.motion.x<6.){return nordLaunchDrop(v,ob);}
    let bow=ob.motion.x;let beam=ob.motion.y;
    let speed=ob.motion.z;let k=ob.motion.w;
    let side=ob.params.x;
    let t=c.eye.w;
    let u=v.pos;let fade=v.uv;
    let master=distance(ob.m[3].xz,c.aux[2].xy)<.1;
    let intensity=select(.76,clamp(c.aux[2].w,.46,1.37),master);
    let gain=sqrt(.29+.0569*bow);
    let duration=.553+.792*u.z;
    let f=fract(t/duration+u.y);
    let age=f*duration;
    let birth=t-age;
    let along=.001+.598*u.x*u.x;
    let z=bow*(1.-along);
    let launch=pow(sat(1.-s2(1.-along)),.821);
    var x0=side*(beam*launch*.932+.237*fade.y);
    if(c.fx.w==102.){x0=side*(nordNightSection(along,bow,beam)*.961+.19*fade.y);}
    let burst=z+birth*speed*.868;
    let chord=.747+.196*sin(2.12*burst+side)+.123*sin(6.7*burst+side);
    let force=gain*intensity*chord*select(1.,1.24,c.fx.w==102.);
    let jet=(1.377+4.951*fade.x)*sqrt(force);
    let vel=vec2f(side*(.964+3.797*fade.y)*force,-speed*(.624+.491*u.z));
    let offset=age*vel;
    let x=x0+offset.x;
    let z1=z+offset.y;
    let start=nordSplashY(vec2f(x0,z1),ob,k);
    let y=start-.073+age*(jet-4.905*age);
    let weight=smoothstep(.0,.089,f)*(1.-smoothstep(.719,1.,f));
    let rad=(.0044+.0135*s2(v.ao))*gain*weight*sqrt(force)*select(1.,1.17,c.fx.w==102.);
    let jetDir=normalize(vec3f(vel.x,jet-9.81*age,vel.y*.569));
    let stretch=v.n+.767*jetDir*dot(v.n,jetDir);
    return vec3f(x,y,z1)+rad*stretch;
}
// BODY
if(tag==100.){p=nordSeaMesh(v.pos,v.uv,ob.params.x);}
if(tag==106.){p=nordSail(v.uv,ob.params.y);}
if(tag==107.){p=nordVane(v.uv,ob.params.y);}
if(tag==108.){p=nordFan(v.uv,ob);}
if(tag==109.){p=nordDrop(v,ob);}
if(tag==119.){p=nordBlast(v,ob);}
if(tag==111.){
    let st=v.uv;
    let x=2.*st.x-1.;
    let d=1.-st.y;
    let pulse=c.eye.w*2.381+ob.params.y+.741*ob.params.x;
    let k=sin(pulse+3.18*x-.49*d);
    let wave=sin(pulse*1.321+7.13*x-6.191*d);
    let fold=.0038*sin(41.8*x+7.3*d+1.141*pulse)+.0017*sin(79.2*x-5.31*d-.521*pulse);
    let power=ob.motion.y*max(.0,1.-x*x);
    let anchor=sin(PI*d);
    if(ob.motion.w<.5){
        p.z+=power*anchor*(.0191*k+.0071*wave+fold);
        p.y+=power*anchor*(.0061*wave-.0114*k);
        p.x+=power*anchor*.0077*k;
    }else{
        p.x+=power*anchor*(.0111*k+.0031*wave+fold);
    }
}
// NORMAL
if(ob.detail.w==106.){
    let du=nordSail(v.uv+vec2f(.001,0.),ob.params.y)-local;
    let dv=nordSail(v.uv+vec2f(0.,.001),ob.params.y)-local;
    n=normalize(cross(du,dv));
}
if(ob.detail.w==107.){
    let du=nordVane(v.uv+vec2f(.001,0.),ob.params.y)-local;
    let dv=nordVane(v.uv+vec2f(0.,.001),ob.params.y)-local;
    n=normalize(cross(du,dv));
}
