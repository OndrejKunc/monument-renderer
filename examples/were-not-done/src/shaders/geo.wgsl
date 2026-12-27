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
 if(tag==16.&&ob.params.x<.5){
    // The local texture coordinate is flight time along the centre line.
    let tau=v.uv.y;
    let u=c.eye.w-tau;
    let gain=smoothstep(-.072,.243,tau);
    let angle=v.uv.x*TAU;
    let rr=vec2f(cos(angle),sin(angle));
    let offset=vec2f(.021*sin(u*16.47)+.008*sin(u*47.),.019*sin(u*21.6)+.009*cos(u*63.1));
    let roll=.006*sin(7.*angle-41.17*u)+.007*sin(angle*4.+u*58.179)+.004*sin(21.*angle+121.44*u);
    let lateral=gain*offset+(.27+.67*gain)*rr*roll;
    p.x+=lateral.x;p.z+=lateral.y;
    p.y+=smoothstep(.0,.347,-tau)*cos(angle)*(.0047*sin(19.*u+4.1*angle)+.003*cos(33.*u-7.*angle));
 }
 if(tag==91.){
    let angle=c.aux[2].x;
    let u=v.uv.y;
    let h=mix(-1.278,1.438,u);
    let delta=.16*sin(angle)-.022*cos(angle)+.037;
    let localR=.85+.43*(h+1.28)/2.718;
    let localX=1.44+((h-1.46)*cos(angle)-delta)/sin(angle);
    let w=sqrt(max(.0,localR*localR-localX*localX));
    let wx=(h-1.46-cos(angle)*delta)/sin(angle);
    let wobble=.0047*sin(wx*7.31+2.79*c.eye.w)*sin(v.uv.x*21.);
    p=vec3f(wx-.418,3.994+delta+wobble,(v.uv.x*2.-1.)*w);
 }
 if(tag==92.){
    let phase=17.*c.eye.w-5.31*v.uv.y;
    p.y+=.007*sin(phase+9.51*p.z);
    p.z+=.0031*sin(6.7*phase+17.3*p.x);
 }
 if(tag==87.){
    let d=length((p.xz-vec2f(.538,0.))*vec2f(.83,1.));
    let r=sin(31.*d-21.*c.eye.w);
    p.y+=.077*exp(-3.37*d)*r+.0067*cos(28.*p.z-13.6*c.eye.w+9.32*p.x)+.008*sin(12.32*p.x-7.82*c.eye.w);
 }
 if(tag==88.){
    let phi=atan2(p.x-.533,p.z);
    let u=c.eye.w;
    let k=.15+.85*pow(sat(.46+.34*sin(11.*phi-14.*u)+.17*sin(23.*phi+21.*u)+.121*cos(38.*phi-37.*u)),1.617);
    let h=v.uv.y;
    p.y=.561+(p.y-.56)*k*(1.67-.89*ob.params.x)+.017*sin(17.42*phi+12.*u)+.008*cos(119.*phi-27.*u);
    p.x+=h*h*.049*sin(19.*phi+23.*u);
    p.z+=h*.031*sin(13.*phi-27.*u);
 }
 if(tag==89.){
    let r=c.eye.w*.716+ob.m[3].x*13.72;
    p.x+=2.61*sin(r);
    p.z+=.17*cos(3.1*r);
    p.y+=.241*sin(r*4.59);
 }
 if(tag==90.){
    let vel=ob.motion.xyz;
    let span=2.*vel.y/9.81;
    let t=fract(c.eye.w/span+ob.motion.w)*span;
    let shift=t*(vel-vec3f(.0,4.905*t,.0));
    p+=shift/max(vec3f(.0001),vec3f(length(ob.m[0].xyz),length(ob.m[1].xyz),length(ob.m[2].xyz)));
 }
 if(tag==37.){p=drape(v.uv);}
 if(tag==20.){p=sail(v.uv,ob.params.y);}
 if(tag==19.){p=swell(v.pos.xz,ob.params.x)[0];}
 if(tag==7.){p=cloth(v.uv,ob.params.y,c.eye.w);}
 if(tag==71.){
    let h=p.y;
    let ss=ob.params.x+c.eye.w*1.76;
    let st=2.44*ss+36.*p.z;
    p.x+=.0041*sin(ss+h*2.7)*h*h;
    p.z+=.0023*cos(ss+11.*p.x)*h;
    p.y+=.0017*sin(st+27.*p.x)*h;
 }
 if(tag==66.||tag==67.){
    let x=abs(p.x);
    let st=c.eye.w*5.61+ob.params.y+6.46*smoothstep(-.4,.4,p.x);
    let h=clamp((2.06-p.y)*2.68,.0,1.)*smoothstep(.451,.524,x);
    let slack=(1.-smoothstep(.13,.46,x));
    p.z+=h*h*(.027*sin(st+3.46*h)+.0145*cos(35.*p.x-st*1.727+2.6*h));
    p.x+=h*(.013*sin(st*.81+4.77*h));
    p.y+=h*.013*sin(st*1.147+26.1*p.x);
    p.z+=slack*(.0031*sin(st+21.*p.x+21.4*p.y)+.0074*cos(2.94*c.eye.w+9.*p.x+ob.params.y));
 }
 if(tag==14.){
    let h=select(max(.0,p.y),2.,ob.params.y>12.);
    let amp=select(ob.params.y,1.,ob.params.y>12.);
    let ph=c.eye.w*5.39+ob.params.x;
    p.y+=sin(ph)*h*.043*amp+.042*max(0.,h-.7)*c.tick.y;
    p.x+=sin(.6*ph+.1)*h*.043;
 }
 // SCENE_GEOMETRY
 return p;
}
fn transformed(n:vec3f,m:mat4x4f)->vec3f{
 let a=m[0].xyz;let b=m[1].xyz;let d=m[2].xyz;
 return normalize(cross(b,d)*n.x+cross(d,a)*n.y+cross(a,b)*n.z);
}
@vertex fn caster(v:Vertex)->@builtin(position) vec4f{
 let ob=things[v.index];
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
