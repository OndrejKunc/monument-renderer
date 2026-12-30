@group(0) @binding(6) var atlas:texture_2d<f32>;
@group(0) @binding(7) var linearAtlas:sampler;
struct Object {
 m:mat4x4f, pigment:vec4f, detail:vec4f, params:vec4f, motion:vec4f
}
@group(0) @binding(1) var<storage,read> things:array<Object>;
struct Vertex{
 @location(0) pos:vec3f,@location(1) n:vec3f,@location(2) uv:vec2f,@location(3) ao:f32,
 @builtin(instance_index) index:u32
}
struct Surf{
 @invariant @builtin(position) clip:vec4f, @location(0) p:vec3f,@location(1) n:vec3f,
 @location(2) uv:vec2f,@location(3) local:vec3f,@location(4) ao:f32,
 @location(5) @interpolate(flat) id:u32
}
fn cloth(uv:vec2f,phase:f32,time:f32)->vec3f{
 let x=uv.x;let y=uv.y;let h=x*9.18+phase-time*4.85+.22*sin(phase+time*1.35);
 let wake=x*(.65+.35*x);let sway=sin(phase+time*2.7+x*.87);
 let a=h+1.47*y-.33*sin(y*5.+h*.75);
 let b=2.14*h-2.27*y;let d=3.63*h+4.*y;
 let ripple=(.024*sin(6.6*x+h+9.1*y)+.0105*sin(5.*h-6.02*y)+.0065*sin(3.*h+18.*y)+.003*sin(5.2*h+25.*y))*x;
 let diagonal=h*1.14-8.91*y+.47*cos(11.57*x+y*1.95);
 let gathering=.0124*sin(diagonal*2.7+.61*sin(3.13*x))*sin(x*PI)*sin(a+.28);
 let taper=x*(.015+.01*cos(6.6*x+time*2.))
          *sin(1.47*diagonal+1.537*sin(8.*x+2.7*y+time*1.65));
 let z=gathering+taper+(.131*sin(a)+.041*sin(b)+.018*sin(d))*wake+.084*x*sway+ripple+.041*sin(3.14*x)*sin(2.2*h+5.9*y);
 let drop=.076*sin(PI*x*.902)+.048*x*(1.-sway);
 let rise=.056*sin(h+.5*y)+.031*sin(.57*h+.3*y)+.0115*sin(2.16*h+3.74*y);
 return vec3f(x-.5-wake*(.084+.023*sin(2.*a)+.022*cos(b-a)),
              y-.5-drop+wake*rise-.007*x*sin(2.*h+8.*y),z);
}
fn swell(x:vec2f,scale:f32)->mat2x3f{
 let waves=array<vec3f,7>(vec3f(.193,.346,.46),vec3f(-.34,.271,.325),vec3f(.73,.569,.207),vec3f(1.71,-.624,.10),
       vec3f(2.38,.331,.043),vec3f(-3.3,.73,.033),vec3f(4.52,-2.85,.019));
 var u=vec3f(x.x,0.,x.y);
 var k=vec2f(0.);
 for(var j=0;j<7;j++){
    let w=waves[j];
    let mag=length(w.xy);let omega=sqrt(9.81*mag);
    let angle=dot(w.xy,x)-omega*c.eye.w;
    let a=w.z*scale;
    let d=w.xy*a*cos(angle);
    u+=vec3f(d.x*.51/mag,sin(angle)*a,d.y*.51/mag);
    k-=d;
 }
 return mat2x3f(u,normalize(vec3f(k.x,1.,k.y)));
}
fn sail(uv:vec2f,phase:f32)->vec3f{
 let x=uv.x*2.-1.;let y=uv.y;let h=1.-y;
 let roll=h*sin(2.4*c.eye.w-5.*x+phase);
 let ripple=h*(.57+.43*abs(x))*(.052*sin(31.*x+roll*4.)+.022*sin(73.*x+2.41*y));
 let pressure=sin(PI*h*.865)*(.88+.071*sin(c.eye.w*3.1+phase));
 let bow=(1.-x*x);
 let y1=y-.5-.035*bow*h+.007*roll;
 return vec3f(.5*x*(1.-.084*h)+.0075*roll,y1,pressure*(.85+.9*bow)+ripple+bow*.34*h);
}
// A vertical flag, fixed along the top edge of its rail.
fn drape(st:vec2f)->vec3f{
 let x=st.x;let y=st.y;
 let u=1.-y;
 let t=c.eye.w;
 let d=x*14.15+u*1.1-.97*sin(t*2.37+u);
 let a=d+.5*cos(u*3.41+t*1.46);
 let w=sin(u*8.46-t*3.34+x*1.67)+.34*sin(x*5.77+u*16.8-t*5.37);
 let gain=smoothstep(.0,.161,u);
 let fold=.027*sin(a)+.013*sin(d*2.63+u*3.33-t*1.177)+.0041*sin(6.11*d-2.14*u+t*.91);
 let z=fold*gain+u*(.083*w+.054*sin(t*2.43));
 let lift=.013*gain*sin(a+1.5)+u*(.03+.013*sin(2.1*d)+.017*w);
 return vec3f(x-.5+.017*u*sin(u*8.+t*2.9)+(.5-x)*gain*.037,y-.5+lift,z);
}
fn deform(v:Vertex,ob:Object)->vec3f{
 let tag=ob.detail.w;
 var p=v.pos;
 if(tag==37.){p=drape(v.uv);}
 if(tag==20.){p=sail(v.uv,ob.params.y);}
 if(tag==19.){p=swell(v.pos.xz,ob.params.x)[0];}
 if(tag==7.){p=cloth(v.uv,ob.params.y,c.eye.w);}
 // SCENE_GEOMETRY
 return p;
}
fn transformed(n:vec3f,m:mat4x4f)->vec3f{
 let a=m[0].xyz;let b=m[1].xyz;let d=m[2].xyz;
 return normalize(cross(b,d)*n.x+cross(d,a)*n.y+cross(a,b)*n.z);
}
@vertex fn caster(v:Vertex)->@builtin(position) vec4f{
 let ob=things[v.index];
 // The arch is made of light. Its unlit wire paths must not cut
 // shadows in the bronze before the threads appear or as they fade.
 if(ob.detail.w==463. || ob.detail.w==464. || ob.detail.w==468. || ob.detail.w==158.
    || (ob.detail.w>=471. && ob.detail.w<=477.)){
    return vec4f(0.,0.,-1.,1.);
 }
 // Only the witness on the scanner needs a separate caster. On the
 // hillside the visible body and its shadow share every deformation.
 if(ob.detail.w==470. && ob.motion.w>0.){
    let start=v.index-u32(ob.motion.w);
    let bits=vec2u(v.uv);
    let joint=vec4u(bits.x>>19u,(bits.x>>14u)&31u,bits.y>>19u,(bits.y>>14u)&31u);
    let w=vec4f(vec4u((bits.x>>7u)&127u,bits.x&127u,(bits.y>>7u)&127u,bits.y&127u));
    let m=(things[start+joint.x].m*w.x+things[start+joint.y].m*w.y
          +things[start+joint.z].m*w.z+things[start+joint.w].m*w.w)*(1./max(1.,dot(w,vec4f(1.))));
    return c.light*ob.m*m*vec4f(v.pos,1.);
 }
 return c.light*ob.m*vec4f(deform(v,ob),1.);
}
@vertex fn spot0(v:Vertex)->@builtin(position) vec4f{
 let ob=things[v.index];
 return c.spots[0]*ob.m*vec4f(deform(v,ob),1.);
}
@vertex fn spot1(v:Vertex)->@builtin(position) vec4f{
 let ob=things[v.index];
 return c.spots[1]*ob.m*vec4f(deform(v,ob),1.);
}
@vertex fn model(v:Vertex)->Surf{
 let ob=things[v.index];
 let local=deform(v,ob);var n=v.n;
 let worldp=(ob.m*vec4f(local,1.)).xyz;
 if(ob.detail.w==37.){
   let a=drape(v.uv+vec2f(.001,0))-local;
   let b=drape(v.uv+vec2f(0,.001))-local;
   n=normalize(cross(a,b));
 }
 if(ob.detail.w==7.){
   let a=cloth(v.uv+vec2f(.001,0),ob.params.y,c.eye.w)-local;
   let b=cloth(v.uv+vec2f(0,.001),ob.params.y,c.eye.w)-local;
   n=normalize(cross(a,b));
 }
 if(ob.detail.w==20.){
   let a=sail(v.uv+vec2f(.001,0),ob.params.y)-local;
   let b=sail(v.uv+vec2f(0,.001),ob.params.y)-local;
   n=normalize(cross(a,b));
 }
 if(ob.detail.w==19.){n=swell(v.pos.xz,ob.params.x)[1];}
 // SCENE_NORMAL
 let nn=transformed(n,ob.m);
 return Surf(c.vp*vec4f(worldp,1.),worldp,nn,v.uv,v.pos,v.ao,v.index);
}
// The colour pass can then perform an early depth test before microfacet
// shading. Keep the sequence of matrix products identical to model().
@vertex fn early(v:Vertex)->@invariant @builtin(position) vec4f{
 let ob=things[v.index];
 let local=deform(v,ob);
 let worldp=(ob.m*vec4f(local,1.)).xyz;
 return c.vp*vec4f(worldp,1.);
}
