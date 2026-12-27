// The ceiling above the calibrator is a long striped softbox. Its sharp
// rectilinear glints on the visor pass through a blue-cut coating.
fn cleanroomLight(n:vec3f,v:vec3f,rough:f32)->vec3f{
 let r=reflect(-v,n);
 let a=vec2f(atan2(r.x,r.z),r.y);
 let top=r.xz/max(.01,r.y);
 let w=smoothstep(.04,.31,r.y);
 let delta=max(.02,.45*rough);
 let x=abs(fract(top.x*.572+.17)-.5);
 let y=abs(fract(top.y*.637+.21)-.5);
 let strip=(1.-smoothstep(.043,.043+delta,x))*(1.-smoothstep(.361,.361+delta,y));
 let reach=1.-smoothstep(2.4,6.1,length(top));
 let right=(1.-smoothstep(.182,.196+delta,abs(a.x-1.771)))*(1.-smoothstep(.38,.47,abs(a.y-.07)));
 let left=(1.-smoothstep(.226,.244+delta,abs(a.x+2.183)))*(1.-smoothstep(.494,.51,abs(a.y-.05)));
 let slots=1.-.49*smoothstep(.312,.37,abs(fract(4.5*a.y+.02)-.5));
 return vec3f(.583,.819,1.14)*w*strip*reach+vec3f(.44,.67,1.)*right*slots+vec3f(1.,.45,.07)*left*slots;
}
// BODY
if(tag==59.){
  let facing=abs(dot(v,n));
  let film=.4+.6*cos(39.15*facing+vec3f(.2,2.4,4.7));
  radiance+=cleanroomLight(n,v,.081)*(.149+.478*pow(1.-facing,2.))*(.94+.28*film);
  let glass=tex(q.xy*.574+q.zz*.312);
  r=.092+.075*glass.g;
  // A pair of small fixed entrance pupils behind the tinted cover.
  let sub=uv+vec2f(v.x,-v.y)*.009;
  let d=length((abs(sub-.5)-vec2f(.214,.216))*vec2f(2.571,.794));
  let ring=1.-smoothstep(.0012,.0038,abs(d-.037));
  let lens=1.-smoothstep(.022,.034,d);
  let t=c.aux[1];
  radiance+=(vec3f(.023,.063,.133)*ring+vec3f(.032,.096,.159)*lens)*(.27+.77*t.x);
}
if(tag==380.||tag==381.){
  let gr=tex(q.xy*3.1+q.zx*vec2f(2.11,2.91));
  let flake=tex(q.yz*6.186-q.xy*4.186);
  let lobe=abs(dot(n,v));
  var rough=vec3f(gr.r-.5,gr.b-.5,flake.r-.5);
  if(tag==380.){
      // Soft enamel under a sprayed, bead-blasted clearcoat.
      a*=.964+.078*gr.g;
      n=normalize(n+.027*rough);r+=.054*(gr.g-.47);
      radiance+=cleanroomLight(n,v,r)*(.076+.163*pow(1.-lobe,4.));
  }else{
      let cut=sin(429.*q.y+17.*q.z+gr.g)*.5+.5;
      r+=.075*(flake.r-.47)+.044*cut;
      n=normalize(n+.064*rough);
      a*=.916+cut*.073+.094*gr.g;
      radiance+=cleanroomLight(n,v,r)*(.089+.112*pow(1.-lobe,4.))*a;
  }
}
if(tag==382.||tag==384.){
   let st=select(q.xz*vec2f(32.,24.)+q.yy*vec2f(14.,42.),uv*vec2f(33.,11.),tag==384.);
   let w1=sin((st.x-st.y)*TAU);let w2=sin((st.y+st.x)*TAU);
   let yarn=.5+.5*select(w2,w1,fract(floor(st.x)*.5+floor(st.y)*.5)>.27);
   let fade=1.-smoothstep(.23,1.1,length(fwidth(st)));
   let weave=mix(.53,yarn,fade);
   a*=.751+.438*weave;
   n=normalize(n+vec3f(w1,w2,w1*w2)*.064*fade);
   r+=.127*(.5-weave);
}
if(tag==383.){
  var cell=uv*vec2f(19.,12.);
  let f=length(fwidth(cell));
  cell.x+=.5*fract(floor(cell.y)*.5)*2.;
  let d=length(fract(cell)-.5);
  let cavity=smoothstep(.258,.365,d);
  let edge=1.-smoothstep(.013,.065,abs(d-.348));
  a*=mix(.12+.88*cavity+.47*edge,.717,smoothstep(.216,1.5,f));
  m*=.28+.72*cavity;
  r+=.321*(1.-cavity);
}
if(tag==385.){
   radiance+=a*(.09+c.aux[1].w*prm.x);
}
