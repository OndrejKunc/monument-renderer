@group(0) @binding(1) var source:texture_2d<f32>;
@group(0) @binding(2) var fil:sampler;
@group(0) @binding(3) var small:texture_2d<f32>;
@group(0) @binding(4) var medium:texture_2d<f32>;
@group(0) @binding(5) var large:texture_2d<f32>;
@group(0) @binding(6) var halo:texture_2d<f32>;
fn src(uv:vec2f)->vec3f{return textureSampleLevel(source,fil,uv,0.).rgb;}
fn blur(uv:vec2f)->vec3f{
 let d=1./vec2f(textureDimensions(source));
 var light=src(uv)*.20;
 light+=.10*(src(uv+d)+src(uv-d)+src(uv+vec2f(-d.x,d.y))+src(uv+vec2f(d.x,-d.y)));
 let m=d*1.65;
 light+=.10*(src(uv+vec2f(m.x,0.))+src(uv-vec2f(m.x,0.))+src(uv+vec2f(0.,m.y))+src(uv-vec2f(0.,m.y)));
 return light;
}
@fragment fn pre(px:Pixel)->@location(0) vec4f{
 let col=blur(px.uv)/c.aux[5].w;
 return vec4f(max(ZERO,col-.19)*smoothstep(.15,.83,lum(col)),1.);
}
@fragment fn down(px:Pixel)->@location(0) vec4f{return vec4f(blur(px.uv),1.);}
fn blend(t:texture_2d<f32>,uv:vec2f)->vec3f{
 let delta=.83/vec2f(textureDimensions(t));
 return (textureSampleLevel(t,fil,uv+delta,0.).xyz+textureSampleLevel(t,fil,uv-delta,0.).xyz+
         textureSampleLevel(t,fil,uv-delta*vec2f(-1.,1.),0.).xyz+textureSampleLevel(t,fil,uv-delta*vec2f(-1.,1.),0.).xyz)*.25;
}
// Direction-dependent colour cross-talk, gentle toe and shoulder. The inner
// matrix brings bright saturated light within the range of the emulsion.
fn grade(rgb:vec3f)->vec3f{
 let neutral=max(rgb,ZERO);
 let y=lum(neutral);
 let base=(neutral*vec3f(1.+.116*c.lens.y,1.,1.-.104*c.lens.y));
 let neg=mix(base,vec3f(y),.061+.191*smoothstep(.73,7.,y));
 let x=neg*1.13;
 let peak=vmax(x);
 let slope=2.21;
 let s=vec3f(2.28,.523,.163);
 let shape=x*(slope*x+.047)/(x*(s.x*x+s.y)+s.z);
 let tint=x*(slope*peak+.047)/(peak*(s.x*peak+s.y)+s.z);
 let main=mix(shape,tint,.304-.273*smoothstep(.59,3.8,peak));
 let g=pow(max(ZERO,main),vec3f(1./2.22));
 let light=lum(g);
 let color=mix(vec3f(light),g,1.083-.147*smoothstep(.67,1.,light));
 let curved=mix(color,smoothstep(vec3f(.012),vec3f(.991),color),.184+(c.film.x-1.)*.911);
 let silver=vec3f(.013,.023,.039)*(1.-curved)*(1.-curved);
 let cyan=vec3f(-.009,.008,.017)*sin(PI*light)*(1.-light);
 let linen=vec3f(.994,.987,.966);
 let gold=vec3f(.017,.002,-.018)*light*(1.-light)*3.;
 let print=curved*linen+silver+cyan+gold*(.53+c.lens.z);
 return clamp(print,ZERO,WHITE);
}
@fragment fn finish(px:Pixel)->@location(0) vec4f{
 let st=px.uv;let pos=st*2.-1.;let d=1./vec2f(textureDimensions(source));
 let height=c.resolution.y;
 let uv=st;
 let noise=ign(px.clip.xy+fract(59.*c.eye.w)*193.);
 let original=src(uv);
 let near=blend(small,uv);
 let mid=blend(medium,uv);
 let haze=blend(large,uv);
 let light=blend(halo,uv);
 let glow=.033*near+.036*mid+.039*haze+.038*light;
 let halation=vec3f(.027,.007,.003)*max(.0,lum(mid)*.62+lum(haze)*.38-lum(near));
 let fringe=pos*d*dot(pos,pos)*.18*sqrt(height/1080.);
 var col=vec3f(src(uv+fringe).r,original.g,src(uv-fringe).b);
 let y=lum(col);
 let diffusion=src(uv+1.23*d)+src(uv-1.23*d)+src(uv+vec2f(1.23,-1.23)*d)+src(uv-vec2f(1.23,-1.23)*d);
 let edge=clamp((y-lum(diffusion)*.25)/(.117+y),-.317,.576);
 col=col*(1.+edge*.148)/c.aux[5].w;
 let vignette=1.-.437*c.film.w*smoothstep(.048,2.38,dot(pos,pos));
 col=grade((col+(glow+halation)*c.optics.x*c.film.z)*vignette);
 let coarse=h2(floor(px.clip.yx*(1167./height))+fract(c.eye.w)*29.6);
 let film=(.64*noise+.23*coarse+.43*h2(px.clip.yx+fract(c.eye.w)*.71)-.65)*.034;
 col=(col+film*c.film.y*(1.12-.717*abs(lum(col)*2.-1.)))*c.focus.w;
 return vec4f(col,1.);
}
