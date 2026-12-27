struct Grain {
 birth:vec4f, travel:vec4f, color:vec4f, force:vec4f
}
@group(0) @binding(1) var<storage,read> particles:array<Grain>;
@group(0) @binding(2) var depthTex:texture_depth_2d;
struct P{
 @builtin(position) clip:vec4f,@location(0) uv:vec2f,@location(1) color:vec3f,
 @location(2) defocus:f32,@location(3) ratio:f32
}
@vertex fn particle(@builtin(vertex_index) n:u32,@builtin(instance_index) i:u32)->P{
 let q=particles[i];
 let mode=q.force.w;
 let lifetime=q.travel.w;
 var age=c.eye.w-q.birth.w;
 let seed=hash(f32(i)*.023+.61);
 if(mode==0.||mode==2.||mode==4.||mode==6.||mode==8.){age=fract(age/lifetime)*lifetime;}
 if(age<0.||age>=lifetime){return P(vec4f(-4.,-4.,2.,1.),vec2f(0.),ZERO,0.,0.);}
 let rel=age/lifetime;
 var delta=q.travel.xyz+age*q.force.xyz;
 var pos=q.birth.xyz+age*(q.travel.xyz+.5*age*q.force.xyz);
 var color=q.color.xyz;
 if(mode==8.){
    let dist=length(pos.xz);
    let wave=fract(dist*.00977+(c.eye.w-83.17)*.627);
    let line=exp(-s2((wave-.5)*8.4));
    let sparkle=.72+.27*sin(c.eye.w*7.+seed*21.);
    color*=sparkle*(.317+1.11*line);
 }else if(mode==6.){
    pos+=vec3f(c.aux[2].x,c.aux[3].x,c.aux[2].y);
    color*=(1.-smoothstep(.34,1.,rel))*smoothstep(.0,.11,rel);
 }else if(mode==0.){
    pos+=.064*vec3f(sin(age*3.+seed*8.),cos(age*2.9+6.*seed),sin(age+seed*3.));
    color*=s2(sin(rel*PI))*(.36+.64*abs(cos(4.*c.eye.w+37.*seed)));
 }else if(mode==4.){
    color*=.85+.15*sin(8.*c.eye.w+40.*seed);
 }else{
    color*=(1.-smoothstep(.26,1.,rel))*mix(1.33,.68,rel);
 }
 let center=c.vp*vec4f(pos,1.);
 if(center.w<c.optics.z||max(abs(center.x),abs(center.y))>1.3*center.w){
   return P(vec4f(-4.,-4.,2.,1.),vec2f(0.),ZERO,0.,0.);
 }
 let ends=c.vp*vec4f(pos+delta*.007,1.);
 let movePx=(ends.xy/ends.w-center.xy/center.w)*.5*c.resolution.xy;
 let trail=length(movePx);
 let along=normalize(movePx+vec2f(.000001,0.));
 let up=vec2f(-along.y,along.x);
 let f=length(vec3f(c.vp[0].y,c.vp[1].y,c.vp[2].y))*c.resolution.y*.5;
 let px=f*q.color.w/center.w;
 let fuzzy=f*c.focus.y*abs(1./c.focus.x-1./center.w);
 let r=sqrt(px*px+fuzzy*fuzzy+1.);
 let corners=array<vec2f,6>(vec2f(-1,-1),vec2f(1,-1),vec2f(1,1),vec2f(1,1),vec2f(-1,1),vec2f(-1,-1));
 let t=corners[n];let width=trail*.5+r;
 let offset=(along*width*t.x+up*r*t.y)*2./c.resolution.xy;
 color*=min(1.,px*px/(r*width)*1.5)*exp(-center.w*c.fog.w)*c.tick.z;
 return P(center+vec4f(offset*center.w,0.,0.),t,color,fuzzy/r,width/r);
}
@fragment fn glint(p:P)->@location(0) vec4f{
 let depth=textureLoad(depthTex,vec2i(p.clip.xy),0);
 if(p.clip.z>depth+.00000025){discard;}
 let d=length(vec2f(max(0.,abs(p.uv.x)*p.ratio-(p.ratio-1.)),p.uv.y));
 let shape=mix(exp(-d*d*5.),(.62+.27*smoothstep(.57,.77,d))*(1.-smoothstep(.77,1.,d)),p.defocus);
 return vec4f(p.color*shape,0.);
}
