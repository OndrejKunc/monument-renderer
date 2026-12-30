fn wsOffset(p:vec3f,ob:Object,displacement:vec3f)->vec3f{
 return p+displacement/max(vec3f(.000002),vec3f(length(ob.m[0].xyz),length(ob.m[1].xyz),length(ob.m[2].xyz)));
}
fn modSnow(x:f32,period:f32)->f32{return period*(fract(x/period+.5)-.5);}
// The torch comes close enough to resolve the burning edge of each fibre.
// Its wide-shot solids recede inside the char and yield to a real volume.
fn dawnPractical()->f32{
 return select(0.,c.aux[1].w,c.fx.w==13. || c.fx.w==14.);
}
// The leading crest pulls free first. The tangent at each station is
// evaluated in the ballistic plane, with the rim normal around that axis.
fn fordJet(q:vec3f,g:vec4f)->mat2x3f{
 let age=clamp(c.eye.w-g.w,.0,.312);
 let r=q.y;
 let along=vec3f(cos(g.z),.0,sin(g.z));
 let side=vec3f(-along.z,.0,along.x);
 let scale=g.x*age;
 let lengthwise=.178+.538*r+.284*r*r;
 let radius=scale*lengthwise+.009*r;
 let height=g.y*age*r-4.905*age*age-.001;
 let speed=scale*(.538+.568*r)+.009;
 let tilt=normalize(vec2f(speed,g.y*age));
 let profile=vec3f(-tilt.y*along.x,tilt.x,-tilt.y*along.z);
 let drift=.00234*sin(9.*r+7.*g.z+3.*age)*r;
 let axis=along*radius+vec3f(.0,height,.0)+side*drift;
 let roll=sin(21.*r+8.*g.z+.83*speed);
 let breakup=smoothstep(.047,.134,age);
 let neck=1.-.94*smoothstep(.78,.917,r);
 let film=(.00316-.00234*r)*(.81+.263*roll)*neck;
 let strand=film*(1.-breakup*mix(.268,1.,smoothstep(.0,.71,roll)));
 let cap=.00214*sqrt(max(.0,1.-s2((r-.966)/.034)));
 let w=(strand+cap)*smoothstep(.0,.007,age);
 let n=side*q.x+profile*q.z;
 let tiltTip=clamp((r-.966)/.034,-1.,1.);
 let tip=mix(.0,tiltTip,smoothstep(.923,.943,r));
 let round=normalize(n*sqrt(max(.0,1.-tip*tip))+vec3f(tilt.x*along.x,tilt.y,tilt.x*along.z)*tip);
 return mat2x3f(axis+w*n,round);
}
// Ember roots are area-sampled on the fluted bark. Each particle has an
// independent travel time, launch delay, and cooling time. No random frame seed.
fn pyreMote(item:Object)->vec3f{
 let source=item.m[3].xyz+vec3f(c.aux[0].x-3.91,-3.39,1.23);
 let seed=item.motion.w;
 let ignition=length(source*vec3f(.438,.417,.51));
 let t=c.eye.w-29.04-ignition-seed*.627;
 let duration=.713+1.23*fract(seed*317.407);
 let u=fract(t/duration);
 let strength=smoothstep(.0,.118,t)*smoothstep(.0,.116,u)*(1.-smoothstep(.37,.95,u));
 return vec3f(u,u*duration,strength);
}
// BODY
 if(tag==429.){
    if(c.eye.w<=ob.motion.w || c.eye.w>ob.motion.w+.306){return ZERO;}
    p=fordJet(v.pos,ob.motion)[0];
 }
 if(tag==112.){
   p=mix(p,vec3f(.005,.245,0.),dawnPractical());
 }
 if(tag==412.){
   let w=p.x*.91+p.z*.34+c.eye.w*2.7;
   let h=v.uv.x;
   p.x+=h*h*(.061*sin(w)+.036*sin(w*2.13)+.074);
   p.z+=h*h*(.021*sin(w*2.69)+.024);
 }
 if(tag==414.){
   p.x+=.0041*sin(6.1*p.z+6.01*p.x+c.eye.w*3.)*p.y;
   p.z+=.003*sin(4.1*p.y+7.13*p.x+c.eye.w*2.3)*p.y;
 }
 if(tag==421.){
   let t=c.eye.w-ob.motion.w;
   let h=t*(ob.motion.y-4.9*t);
   var shift=vec3f(ob.motion.x*t,h,ob.motion.z*t);
   if(t<0. || h<-.013){shift=vec3f(.0,-3.,0.);}
   p=wsOffset(p,ob,shift);
 }
 if(tag==428.){
   let age=c.eye.w-ob.params.x;
   if(age<.0 || age>.303){return ZERO;}
   let palm=ob.params.y;
   let a=v.uv.y;
   let u=v.uv.x;
   let v0=.68+.24*palm;
   let roll=6.17*age+.071*(1.-u)*sin(11.*a+17.*age);
   let crest=sin(14.*a+1.33+roll)+.45*sin(27.*a+2.7*age+1.34*roll)+.27*cos(53.*a-.61*roll);
   let decay=1.-smoothstep(.096,.26,age);
   let broad=.19*sin(6.*a+age*.87)+.28*cos(9.*a-4.1*age);
   let rise=max(.0,age*(1.21+.227*broad+.129*crest-6.94*age));
   let ring=(.017*crest+.007*broad)*decay*.46;
   let lip=.45+.98*age;
   let g=exp(-s2((u-lip)/(.168+.33*age)));
   let uneven=.51+.49*sin(3.*a+3.1*age+.43*crest);
   let h=g*rise*v0*(.316+.094*crest+.056*broad+.159*uneven);
   let radius=(u-.51)*.076+ring+age*.427+.021*g*g+.005*sin(4.27*a+age*7.);
   p=vec3f((.042+.009*palm+radius)*v.pos.x+.003*crest*g+.014*age,
           h-.0046+.002*decay*cos(3.13*u+6.11*a),
           (.038+.003*palm+radius)*v.pos.z);
 }
 if(tag==422.){
   let torch=ob.params.x>.5;
   let f=fract(c.eye.w*select(.694,1.77,torch)+ob.motion.w);
   let size=select(1.,.207,torch);
   let seed=ob.motion.w;
   let age=f*size;
   let origin=select(vec3f(3.84,3.04,-1.47),c.aux[5].xyz+vec3f(c.aux[0].x,.027,0.),torch);
   let drift=ob.motion.xyz*2.13*age+age*vec3f(.22*sin(seed*513.+f*12.),.41,.2*cos(14.*f+seed*3.));
   var breeze=ZERO;
   if(torch){
      let reveal=dawnPractical();
      let burn=fract(seed*121.3);
      let gust=.47*sin(seed*15.+f*5.7)+.63*cos(f*8.6+7.13*seed);
      let lean=.13+.63*f-.21*gust;
      let chip=vec3f(p.x*(.11+.13*burn)-.24*lean*p.y,p.y*(.24+.31*burn),.16*p.z);
      p=mix(p,chip*(.31+.68*smoothstep(.04,.44,fract(seed*13.7))),reveal);
      breeze=reveal*vec3f(-f*(.184+.191*f-.061*gust),.068*burn*f,.079*sin(51.*seed+f*7.)*f);
   }
   if(!torch){
      let burn=pyreMote(ob);
      let rise=burn.y;
      let roll=seed*47.13+rise*6.4;
      let lift=ob.motion.xyz*rise+vec3f(.115*cos(roll)-.27*rise,
                 .414+.041*sin(2.7*roll),.18*sin(roll*.674))*rise;
      let turn=spin(-.39+.381*sin(roll)+.271*seed)*p.xy;
      p=wsOffset(burn.z*vec3f(turn,p.z),ob,lift);
   } else {
      p=wsOffset(p*(1.-f)*c.aux[1].y,ob,origin+drift+breeze);
   }
 }
 if(tag==423.){
   if(c.aux[1].z<.003){return ZERO;}
 }
 if(tag==427.){
   let u=ob.motion.w;
   let t=c.eye.w-28.984-.176*u;
   if(t<0. || t>1.43){return ZERO;}
   let g=ob.motion.xyz*t-vec3f(.0,4.905*t*t,.0);
   let q=spin(4.17*t+6.11*u)*p.xy;
   p=wsOffset(vec3f(q,p.z)*(.43+.39*u)*(1.-smoothstep(.43,1.23,t)),ob,g);
 }
 if(tag==424.){
   let t=c.eye.w-37.;
   let initial=ob.m[3].xyz+vec3f(c.aux[0].x,0.,0.);
   let g=ob.motion;
   let dx=modSnow(initial.x-t*(2.17+2.35*g.z)+.213*cos(6.*g.x+t*3.),21.);
   let dy=modSnow(initial.y-t*(1.7+.616*g.y)+.109*sin(6.*g.x+t*5.),8.);
   let flurry=vec3f(dx-initial.x+3.,dy-initial.y+3.71,.074*sin(t*3.14+g.w*6.));
   let nearby=distance(c.eye.xyz,ob.m[3].xyz+flurry);
   // Deflect the spindrift in front of the lens. Avoid solid near flakes.
   let turn=spin(g.z*6.28+t*(.57+3.11*g.x));
   p=vec3f(turn*p.xy,p.z)*smoothstep(.547,2.52,nearby);
   p=wsOffset(p,ob,flurry);
 }
// NORMAL
 if(ob.detail.w==429.){
    n=fordJet(v.pos,ob.motion)[1];
 }
