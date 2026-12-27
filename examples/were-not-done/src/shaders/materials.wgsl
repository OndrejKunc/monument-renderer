// Poly Haven surface library packed into tangent perturbation, albedo deviation and roughness.
@group(0) @binding(12) var pbr:texture_2d_array<f32>;
@group(0) @binding(13) var probes:texture_2d_array<f32>;
fn probe(direction:vec3f,index:i32,rotation:f32,mip:f32)->vec3f{
 let lng=atan2(direction.x,direction.z);
 let st=vec2f(.5+lng/TAU+rotation,clamp(acos(clamp(direction.y,-1.,1.))/PI,.002,.998));
 return textureSampleLevel(probes,smoothRep,st,index,mip).xyz;
}
fn illuminate(direction:vec3f,r:f32)->vec3f{
 let mip=clamp(1.47+log2(1.+419.*r*r),.0,9.);
 return probe(direction,i32(c.probe.x),c.probe.y,mip)*c.probe.z;
}
struct Relief {d:vec3f,z:f32,g:f32}
fn textile(st:vec2f,layer:i32)->vec4f{
 return textureSample(pbr,smoothRep,st,layer)-.5;
}
fn rock(local:vec3f,n:vec3f,id:i32)->Relief{
 let z=abs(n);
 let w=s2(z.x*z.x)+s2(z.y*z.y)+s2(z.z*z.z);
 let p=z*z*z*z/max(.01,w);
 let x=textile(local.zy,id);
 let y=textile(local.xz,id);
 let b=textile(local.xy,id);
 let q=x*p.x+y*p.y+b*p.z;
 let d=vec3f(.0,x.y,x.x)*p.x+vec3f(y.x,.0,y.y)*p.y+vec3f(b.x,b.y,.0)*p.z;
 return Relief(d-n*dot(n,d),q.z,q.w);
}
fn materialScale(o:Object)->mat3x3f{
 return mat3x3f(normalize(o.m[0].xyz),normalize(o.m[1].xyz),normalize(o.m[2].xyz));
}
fn scaledPoint(ob:Object,p:vec3f)->vec3f{
 return p*vec3f(length(ob.m[0].xyz),length(ob.m[1].xyz),length(ob.m[2].xyz));
}
fn survey(p:vec3f,n:vec3f,basis:mat3x3f,id:i32)->Relief{
 let nl=transpose(basis)*n;
 let q=rock(p,nl,id);
 return Relief(basis*q.d,q.z,q.g);
}
fn fidelity(a:vec3f,g:f32)->vec3f{
 return a*clamp(1.+1.467*g,.19,1.947);
}
fn feature(q:vec2f)->f32{
 return 1.-smoothstep(.0,.051,min(abs(fract(q.x)-.5),abs(fract(q.y)-.5)));
}
fn materialType(tag:f32,metal:f32,rough:f32,hue:vec3f)->i32{
 if(tag==7.||tag==13.||tag==14.||tag==35.||tag==37.||tag==38.||tag==20.){return 8;}
 if(tag==11.||tag==44.||tag==57.){return 11;}
 if(tag==24.){return 13;}
 if(tag==2.||tag==31.){return 0;}
 if(tag==1.||tag==17.||tag==27.){return 4;}
 if(tag==54.){return 10;}
 if(tag==55.){return 14;}
 if(tag==40.){return 11;}
 if(metal>.55){return select(5,4,rough>.371);}
 if(rough>.673){return select(2,1,hue.r>hue.b*1.117);}
 return select(14,5,metal>.271);
}
fn microfacetSpec(refl:vec3f,rough:f32)->vec3f{
 let map=illuminate(refl,rough);
 let horizon=smoothstep(-.347,.36,refl.y);
 let sky=mix(c.horizon.xyz,c.sky.xyz,sat(1.41*refl.y));
 let edge=pow(1.-abs(refl.y),3.);
 return map*(.627+.574*horizon)+sky*(.117+.206*edge);
}
fn levelProbe(normal:vec3f)->vec3f{
 let m=probe(normal,i32(c.probe.x),c.probe.y,8.178);
 return m*c.probe.w;
}
@group(0) @binding(14) var keyA:texture_depth_2d;
@group(0) @binding(15) var keyB:texture_depth_2d;
fn penumbra(t:texture_depth_2d,p:vec3f,n:vec3f,rand:f32,slot:i32)->f32{
 let vp=c.spots[slot];
 let scale=1./f32(textureDimensions(t).x);
 let h=vp*vec4f(p,1.);
 if(h.w<=0.){return 1.;}
 let sz=h.w*scale/length(vec3f(vp[0][0],vp[1][0],vp[2][0]));
 let clip=vp*vec4f(p+n*1.516*sz,1.);
 let coords=clip.xyz/clip.w;
 let d=coords.z;
 let edge=1.-smoothstep(.85,1.,max(abs(coords.x),abs(coords.y)));
 if(edge<=0.||d<=0.||d>=1.){return 1.;}
 let st=.5+vec2f(.5,-.5)*coords.xy;
 let bias=scale*(1.-d)*.65;
 var delta=scale*vec2f(cos(rand*TAU),sin(rand*TAU));
 var sum=0.;
 for(var b=0;b<5;b++){
    sum+=textureSampleCompareLevel(t,compare,st+delta*(.32+.34*f32(b)),d-bias);
    delta=mat2x2f(-.73737,.67549,-.67549,-.73737)*delta;
 }
 return mix(1.,sum*.2,edge);
}
