@group(0) @binding(8) var directTex:texture_2d<f32>;
@group(0) @binding(9) var normalsTex:texture_2d<f32>;
@group(0) @binding(10) var distanceTex:texture_depth_2d;
fn cloud(q:vec2f)->f32{
 let a=textureSampleLevel(field,smoothRep,.067*q,0.);
 let b=textureSampleLevel(field,smoothRep,.223*q+.48*a.rb,1.);
 return a.r*.50+.18*a.b+.24*b.r+.08*b.b;
}
fn skyColor(ray:vec3f,rand:f32)->vec3f{
 if(c.fx.w==29.){
   let rd=normalize(vec3f(.402,.252,-1.));
   return wsGlobe(ray,rd,.089,normalize(vec3f(.768,.443,.46)),1.23,
     vec3f(.001,.002,.006)+.39*wsStars(ray,vec3f(.49,.81,-.12)));
 }
 let y=ray.y;
 let s=dot(ray,c.sun.xyz);
 if(c.fx.z>0.){
    let st=ray.xy/(.48+abs(ray.z))+.29*ray.zx;
    let mist=cloud(st*1.6+vec2f(c.eye.w*.035,0.));
    let beam=sat(s);
    return c.sky.rgb*.36+c.horizon.rgb*(.18+1.6*pow(beam,6.))*mist+c.key.rgb*c.sun.w*exp(-16.*(1.-s));
 }
 let t=c.eye.w;
 var sky=mix(c.sky.xyz,c.horizon.xyz,exp(-max(.0,y)*5.85));
 let blendSky=smoothstep(-.07,.21,y);
 let shift=.1-atan2(c.sun.x,c.sun.z)/TAU;
 let index=select(6,5,c.sky.b<.116);
 let data=probe(ray,index,shift+t*.000317,1.017);
 let envLight=mix(c.horizon.xyz,c.sky.xyz,smoothstep(.03,.61,y));
 let phaseLuma=max(1.,vmax(data)*.28);
 let photographic=(data*.77/phaseLuma+vec3f(.22))*envLight*1.863;
 sky=mix(sky,photographic,blendSky*.547);
 sky*=.28+.72*smoothstep(-.2,.01,y);
 let theta=acos(clamp(s,-1.,1.));
 if(c.horizon.w>0.){
   sky+=wsStars(ray,vec3f(-.49,.56,.47))*c.horizon.w;
 }
 let bright=c.key.rgb;
 let glow=exp(-theta*8.6);
 sky+=bright*(.08*glow+.26*exp(-theta*43.))*c.sun.w;
 // When the low sun passes behind the walker, its growing solid angle
 // already feeds the bloom. Do not scale radiance a second time with
 // diameter or the flare resolves as a bright rectangle on his back.
 var disc=max(.0,c.sun.w)*4.3;
 if(c.fx.w==12.){
   disc=mix(disc,min(disc,4.125),smoothstep(15.85,18.86,t));
 }
 sky+=bright*disc*(1.-smoothstep(.009,.010,theta/max(.0001,c.sun.w)));
 if(c.sky.w>1.10){return overcast(ray,rand,sky);}
 if(c.sky.w>0.){
    let st=ray.xz/(.079+max(.0,y))+.1*ray.xy+vec2f(.009*t,.002*t);
    let cl=cloud(st);
    let weight=smoothstep(.615-.155*c.sky.w,.874-.28*c.sky.w,cl)*smoothstep(-.025,.11,y);
    let warm=bright*(1.-smoothstep(.36,.79,cl))*(.023+.3*glow);
    sky=mix(sky,(c.horizon.rgb*.79+c.sky.rgb*.44)*(1.33-cl)+warm,weight*.87);
 }
 return sky;
}
fn air(p:vec3f,dir:vec3f,len:f32,rand:f32)->vec3f{
 let reach=min(len,1.9/max(.00001,c.fog.w));
 let mu=dot(c.sun.xyz,dir);
 var scatter=ZERO;
 if (c.fx.y>0.){
    let stepLen=reach/14.;
    var total=0.;
    let phase=.035+.65*pow(max(0.,mu),8.);
    for(var j=0;j<14;j++){
        let dx=(f32(j)+rand)*stepLen;
        let x=c.eye.xyz+dx*dir;
        let illum=testShade(x);
        total+=illum*exp(-1.25*dx*c.fog.w);
    }
    scatter=total*stepLen*c.fog.w*phase*c.fx.y*c.key.rgb;
 }
 for(var k=0;k<6;k++){
   let point=c.lamps[2*k];
   let energy=c.lamps[2*k+1];
   if(energy.w>0.){
     let along=clamp(dot(point.xyz-c.eye.xyz,dir),0.,len);
     let closest=c.eye.xyz+dir*along-point.xyz;
     let dd=dot(closest,closest);
     let rad=point.w;
     scatter+=energy.xyz*(energy.w*rad)*exp(-along*c.fog.w)*(.1/(dd+s2(rad)*1.35)+.052/(dd+s2(rad)*.06));
   }
 }
 return scatter;
}
@fragment fn resolve(px:Pixel)->@location(0) vec4f{
 let uv=px.uv;let xy=vec2i(px.clip.xy);
 let d=textureLoad(distanceTex,xy,0);
 let nearp=world(uv,.7);
 let ray=normalize(nearp-c.eye.xyz);
 var pos=world(uv,d);
 var dist=length(pos-c.eye.xyz);
 let rand=ign(px.clip.xy+c.resolution.w*17.);
 var col=ZERO;
 if (d>=.99999995){
    dist=c.optics.w;
    col=skyColor(ray,rand);
 }else{
    var direct=textureLoad(directTex,xy,0);
    let angles=textureLoad(normalsTex,xy,0);
    let n=normalize(angles.xyz*2.-1.);
    if(direct.w<.0){
       col=direct.rgb;
    }else{
       col=diffuseBounce(uv,pos,n,dist,rand,direct.rgb,direct.w);
       col=glossyBounce(pos,n,ray,dist,rand,angles.w,direct.w,col);
    }
    let haze=1.-exp(-dist*c.fog.w);
    col=mix(col,c.fog.rgb,haze);
 }
 col+=air(pos,ray,dist,rand);
 // SCENE_LIGHT
 if(c.fx.w==45. && c.eye.w>=200.27 && c.eye.w<=210.38){
    // Accumulate the fraction of the shutter looking at the near
    // shoreline, in the same spare channel as the torch volume.
    let hit=1.-step(.393,depth(d)-c.focus.x);
    return vec4f(min(vec3f(64.),max(ZERO,col))*c.tick.z,hit/c.aux[5].w);
 }
 return vec4f(min(vec3f(64.),max(ZERO,col))*c.tick.z,1.);
}
