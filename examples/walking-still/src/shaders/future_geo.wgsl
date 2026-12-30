fn fsShift(ob:Object,travel:vec3f)->vec3f{
    let x=ob.m[0].xyz;
    let y=ob.m[1].xyz;
    let z=ob.m[2].xyz;
    let n=cross(y,z);
    let det=dot(x,n);
    if(abs(det)<1.e-14){return ZERO;}
    return vec3f(dot(n,travel),dot(cross(z,x),travel),dot(cross(x,y),travel))/det;
}
fn fsBanner(st:vec2f,seed:f32)->vec3f{
    let u=st.x;
    let a=st.y;
    let w=c.eye.w;
    let wind=seed+u*7.7-5.167*w-.623*a;
    let rise=.071*sin(wind+a*2.7)+.031*sin(2.61*wind+2.3*a);
    let tension=.71+.193*a+.096*cos(2.96*w+seed);
    let fall=.14*u*u+.087*u*sin(seed+w*2.41);
    let fold=.184*sin(wind)+.066*cos(2.17*wind+1.74*a)+.019*sin(5.415*wind);
    return vec3f(u*(1.-.093*cos(1.37*wind)-.107*s2(2.*a-1.)),a+rise*u-fall,
                 fold*tension*smoothstep(.0,.347,u)+.213*u*sin(.67*wind));
}
// Matrix rows are joint-major. The vertex instance column identifies
// the same person in every row, including casing and umbrella fittings.
fn fsCommute(v:Vertex,ob:Object)->mat4x4f{
    let first=v.index-u32(ob.motion.x);
    let width=u32(ob.motion.y);
    let bits=u32(v.uv.x);
    let a=things[first+(bits&31u)*width].m;
    if(v.uv.y<=.0){return a;}
    let b=things[first+(bits>>5u)*width].m;
    return a*(1.-v.uv.y)+b*v.uv.y;
}
// BODY
 if(tag==354.){
    p=fsBanner(v.uv,ob.motion.x);
 }
 if(tag==356.){
    let m=ob.motion;
    let t=c.eye.w+m.y*3.1;
    let cheer=smoothstep(.0,.17,abs(v.pos.z)-.147)*smoothstep(1.26,1.77,v.pos.y);
    let jump=sin(6.41*t+4.31*m.x);
    p.x+=.151*cheer*sin(7.46*t);
    p.y+=smoothstep(.0,.77,v.pos.y)*(.063*m.z*jump+.021);
    p.z+=.187*cheer*jump;
 }
 if(tag>=350.&&tag<=353.){
    p=(fsCommute(v,ob)*vec4f(v.pos,1.)).xyz;
 }
 if(tag==312.){
   let phase=c.aux[0].y;
   let u=fract(phase);
   let foot=cos(PI*floor(phase));
   let seed=ob.motion;
   let toe=step(.49,seed.z);
   let h=(u-.087*seed.z-.091*toe)*.528;
   let theta=TAU*seed.x+.1*floor(phase);
   let across=vec2f(cos(theta),sin(theta));
   let velocity=.367+1.083*seed.y;
   let rim=across*(vec2f(.073+.034*toe,.057)+.863*velocity*h);
   let lift=velocity*(.651+.697*seed.w);
   let splash=h*(lift-4.905*h);
   let at=vec3f(.277-.68*u+rim.x+.153*toe,splash,foot*(.075+.013*toe)+rim.y);
   let extent=.00079+.00287*seed.w*seed.w;
   p=at+vec3f(extent,extent*(1.+abs(lift-9.81*h)*1.76),extent)*v.pos;
 }
 if(tag==313.){
   let phase=c.aux[0].y;
   let u=fract(phase);
   let foot=cos(PI*floor(phase));
   let toe=ob.motion.x;
   let h=(u-.124*toe)*.528;
   let angle=TAU*v.uv.x+.31*floor(phase);
   let noise=.41*sin(11.*angle)+.37*cos(17.*angle)+.22*sin(29.*angle);
   let t=h+.006*noise;
   let life=smoothstep(.0,.017,t)*(1.-smoothstep(.047,.154,t));
   let velocity=.677+.24*noise;
   let radius=vec2f(.068+.029*toe,.053)+velocity*max(.0,t);
   let centre=vec2f(.277+.153*toe-.68*u,foot*(.075+.013*toe));
   let height=life*max(.0,.021+.019*noise+.007*cos(41.*angle))*v.pos.y;
   let offset=centre+radius*v.pos.xz;
   p=vec3f(offset.x,height-.0021,offset.y);
 }
 if(tag==325.){
    let x=v.pos.xz;
    p.y+=.112*sin(dot(x,vec2f(.31,.41))-c.eye.w*2.238);
    p.y+=.071*sin(dot(x,vec2f(-.19,.73))-c.eye.w*2.727);
    p.y+=.042*sin(dot(x,vec2f(.73,.34))-c.eye.w*2.809);
 }
 if(tag==327.){
    let x=ob.m[3].xz+vec2f(c.aux[1].x,.0);
    let wave=sin(x.x*1.07+x.y*.673-3.1*c.eye.w);
    let rustle=sin(x.x*7.33+x.y*4.01-6.46*c.eye.w);
    let force=.114*wave+.061*rustle;
    p.x+=v.pos.y*v.pos.y*(.11+force);
    p.z+=v.pos.y*v.pos.y*.173*wave;
 }
 if(tag==337.){
    let d=c.aux[5].y;
    let seed=ob.motion;
    let foot=(d-.51)/.678;
    let cycle=floor(foot);
    let elapsed=fract(foot)*.527-.099*seed.x;
    let side=select(-1.,1.,seed.z>.5);
    let theta=seed.y*TAU;
    let speed=.417+1.663*seed.w;
    let vel=vec3f(cos(theta)*.641,.746+.891*sin(theta),side*(.21+.53*seed.y))*speed;
    let at=vec3f(1.249+.678*cycle-.115,-.098,side*.857);
    let trail=vel-vec3f(.0,9.81*elapsed,.0);
    let alive=smoothstep(.04,.59,d)*(1.-smoothstep(10.73,11.67,d))
              *smoothstep(.0,.013,elapsed)*(1.-smoothstep(.037,.111+.274*seed.w,elapsed));
    let offset=v.pos*.0021+trail*.0143*v.pos.y;
    p=at+vel*elapsed-vec3f(.0,4.905*elapsed*elapsed,.0)+alive*offset;
    p.y-=9.*(1.-step(.001,alive));
 }
 if(ob.params.w== -93. && c.eye.w>105.08){
    if(c.eye.w>107.19){return ZERO;}
    let t=c.eye.w;
    let u=smoothstep(105.12,107.18,t);
    let side=select(-1.,1.,ob.m[3].z>.0);
    // The full street opens in two wings along the line of his stride.
    let sink=1.521*u+94.*u*u*u;
    let away=vec3f(.0,-sink-.008*smoothstep(105.08,105.15,t),side*42.*u);
    // Keep trees, trail and lamps welded to the same descending bed.
    // The distant range lowers last, as the new city comes over it.
    let ridgeDelay=select(.0,.09*ob.params.x,ob.params.x==1. || ob.params.x==2.);
    let lower=vec3f(.0,-88.*smoothstep(105.08,107.01,t-ridgeDelay),.0);
    p+=fsShift(ob,select(away,lower,tag==311.));
 }
 if(ob.params.w== -94.){
    if(c.eye.w<130.14){return ZERO;}
    let pt=(ob.m*vec4f(p,1.)).xyz;
    let x=pt.x+c.aux[5].w;
    let reach=.109*clamp(x,-2.62,4.76)+.038*min(4.,abs(pt.z));
    let u=1.-smoothstep(131.37,133.04,c.eye.w+reach);
    let far=1.-smoothstep(130.14,132.39,c.eye.w);
    p+=fsShift(ob,vec3f(.0,-select(8.*u*u,419.*far,tag==430.),.0));
 }
// NORMAL
 if(ob.detail.w>=350.&&ob.detail.w<=353.){n=transformed(v.n,fsCommute(v,ob));}
 if(ob.detail.w==354.){
    let a=fsBanner(v.uv+vec2f(.001,.0),ob.motion.x)-local;
    let b=fsBanner(v.uv+vec2f(.0,.001),ob.motion.x)-local;
    n=normalize(cross(a,b));
 }
