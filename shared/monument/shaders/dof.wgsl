// Weighted thin-lens splat. Each half resolution light sample is projected through the
// aperture in its own focal plane. Film motion is integrated before the bokeh pass.
@group(0) @binding(1) var result:texture_2d<f32>;
@group(0) @binding(2) var linear:sampler;
@group(0) @binding(3) var zpass:texture_depth_2d;
@group(0) @binding(4) var farField:texture_2d<f32>;
@group(0) @binding(5) var nearField:texture_2d<f32>;
struct SourcePixel {
 @builtin(position) clip:vec4f, @location(0) offset:vec2f, @location(1) rgb:vec3f,
 @location(2) values:vec4f
}
// The depth-of-field roll-off is set on a 1920-wide (or tall) gate.
// The scatter radius still uses actual sensor pixels at every resolution.
fn gate_scale()->f32{return max(1.,max(c.resolution.x,c.resolution.y)/1920.);}
fn coc(z:f32)->f32{
 let f=c.lens.x*c.focus.y;
 return clamp(f*(1./c.focus.x-1./max(c.optics.z,depth(z))),-.033*c.resolution.y,.043*c.resolution.y);
}
@vertex fn splat(@builtin(vertex_index) n:u32,@builtin(instance_index) index:u32)->SourcePixel{
 let size=vec2u(c.resolution.xy);
 let stride=u32(c.bokeh.x);
 let span=(size.x+stride-1u)/stride;
 let cell=vec2u(index%span,index/span)*stride;
 let center=vec2f(cell)+vec2f(.5*f32(stride));
 let sample=vec2i(cell+stride/2u);
 let depth0=textureLoad(zpass,sample,0);
 let signedCoC=coc(depth0);
 let radius=abs(signedCoC);
 let gateRadius=radius/gate_scale();
 if(gateRadius<1.27){return SourcePixel(vec4f(-4.,-4.,2.,1.),vec2f(0.),ZERO,vec4f(0.));}
 let uv=center/c.resolution.xy;
 let lum0=textureSampleLevel(result,linear,uv,0.).rgb;
 let corners=array<vec2f,6>(vec2f(-1.,-1.),vec2f(1.,-1.),vec2f(1.,1.),vec2f(1.,1.),vec2f(-1.,1.),vec2f(-1.,-1.));
 let q=corners[n];
 let pixels=f32(stride);
 let w=radius/pixels;
 let r=max(1.,w)+.73;
 let p=(uv*2.-1.+2.*q*r*pixels/c.resolution.xy)*vec2f(1.,-1.);
 let mixture=smoothstep(1.27,3.98,gateRadius);
 return SourcePixel(vec4f(p,.0,1.),q*r,lum0,vec4f(max(1.,w),mixture,step(.0,signedCoC),length(uv-.5)));
}
struct Bokeh {
 @location(0) back:vec4f,
 @location(1) front:vec4f
}
@fragment fn iris(pt:SourcePixel)->Bokeh{
 let p=pt.offset;
 let theta=atan2(p.y,p.x);
 let d=length(p)*(1.+.013*cos(9.*theta));
 let r=pt.values.x;
 if(d>r+.74){discard;}
 let falloff=1.-smoothstep(r-.717,r+.674,d);
 let border=1.+.19*exp(-s2((d/r-.874)*8.));
 let w=pt.values.y*falloff*border/(PI*s2(r));
 let light=vec4f(pt.rgb,1.)*w;
 return Bokeh(light*pt.values.z,light*(1.-pt.values.z));
}
@fragment fn develop(px:Pixel)->@location(0) vec4f{
 let orig=textureLoad(result,vec2i(px.clip.xy),0).rgb;
 let z=textureLoad(zpass,vec2i(px.clip.xy),0);
 let s=coc(z)/gate_scale();
 let near=textureSampleLevel(nearField,linear,px.uv,0.);
 let far=textureSampleLevel(farField,linear,px.uv,0.);
 let blend=smoothstep(1.17,4.54,s);
 let c0=mix(orig,far.rgb/max(.001,far.a),blend*smoothstep(.01,.391,far.a));
 let coverage=sat(near.a*1.044);
 let c1=mix(c0,near.rgb/max(.001,near.a),max(coverage,smoothstep(.03,.54,near.a)*smoothstep(1.686,4.648,-s)));
 return vec4f(c1,1.);
}
