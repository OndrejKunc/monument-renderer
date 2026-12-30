fn orbitalBridge(x:f32,y:f32,z:f32,rail:f32,seed:f32)->vec3f{
 let t=c.eye.w;
 let dist=c.aux[0].x;
 let build=smoothstep(179.04,182.74,t);
 let wind=smoothstep(184.17,188.41,t);
 let span=sin(x*.276)*.5+.5;
 let height=smoothstep(.72,2.,abs(rail));
 let angle=.417*x+4.41*seed-.91*t;
 let stave=y+height*(1.21+4.32*span*span);
 let cable=z+(.11+.13*seed)*sin(angle+4.73*rail);
 let coil=vec2f(cos(angle),sin(angle))*(.916+.167*seed);
 let loose=(1.-build)*(.34+.23*seed);
 let strip=vec2f(stave,cable)+loose*coil*4.;
 let q=x-dist;
 let arched=spin(.067*q-.43*(1.-build)+.13*wind*q)*strip;
 let k=1./(1.+.147*max(.0,q)*wind);
 let backplane=-9.*(1.-build)-.077*q*q*smoothstep(182.9,187.18,t)
              -13.*wind-2.37*(1.-smoothstep(-3.9,.45,q));
 let near=1.-smoothstep(.0,7.63,abs(q-.13));
 let nearDeck=(1.-height)*near*(1.-smoothstep(184.37,186.28,t));
 let sail=1.-smoothstep(182.47,184.04,t);
 let looseRise=sin(.849*q-.817*t)*.46*sail*(1.-height);
 let bridgeY=k*arched.x+.0163*q*q-.238+wind*1.94+looseRise;
 let bridgeZ=k*arched.y+backplane;
 let path=-.136+.66*y+.052*cos(.657*x+seed*3.1)+.023*sin(.747*q+rail);
 let rise=1.-smoothstep(182.71,185.013,t);
 let aura=height*(.123+.137*rise)*sin(.77*q+.31*t+5.41*seed);
 let trail=height*(.084+.173*wind)*cos(.741*q-.44*t+5.84*seed);
 let woven=.42*cable+.11*cos(.905*q-.77*t+seed*3.);
 let sweep=mix(bridgeY,path,nearDeck)+aura;
 let depth=mix(bridgeZ,woven,nearDeck)+trail;
 return vec3f(x,sweep,depth);
}
fn swSetup(z:f32)->f32{
    return .198*(1.-smoothstep(3.75,9.43,-z));
}
fn swFree(bore:vec3f,d:f32)->f32{
    let ledge=1.-smoothstep(.0,.52,abs(d));
    return bore.x+.061*ledge*sat(bore.y+.36*bore.z);
}
// The forward lip runs faster than the returning sheet. The same phase
// feeds the mesh, the streaks it writes in sand, and the water on rock.
// x is the free surface, y the breaking crest, z the signed run-up speed.
fn swBore(u:vec2f,t:f32)->vec3f{
    let beach=1.-smoothstep(3.21,7.36,-u.y);
    let sweep=.41*(u.x-32.)-1.837*(t-27.76)+.873*(u.y+2.8);
    let surge=sweep+.482*sin(.671*u.x+.164*t)+.243*cos(1.37*u.x-.447*t);
    let pulse=surge-.32*cos(surge);
    let steep=.5+.5*cos(pulse);
    let speed=sin(pulse);
    let wind=.377*u.x+2.61*u.y-2.33*t+.437*sin(.91*u.x+.18*t);
    let comb=.5+.5*cos(wind);
    let swash=-.064+.179*steep+.022*sin(2.21*u.x+.411*u.y-1.76*t)
             +.0121*cos(4.87*u.x-1.17*t+u.y);
    let swell=.104*cos(surge)+.061*cos(wind)+.038*sin(1.69*u.y-.931*u.x-2.04*t)
             +.024*cos(3.717*u.y+1.315*u.x-2.781*t);
    let peak=mix(.59*steep+.41*comb,.871*steep+.129*comb,beach);
    return vec3f(-.417+swSetup(u.y)+mix(swell,swash,beach),peak,speed);
}
// BODY
 if(tag==470.){return ZERO;}
 if(tag==468.){
    let t=c.eye.w;
    let id=ob.params.x;
    let end=ob.params.y;
    if(t<157.425 || t>end){return ZERO;}
    let u=p.x;
    let age=t-157.425;
    let stretch=smoothstep(.031,.37,age);
    let slip=smoothstep(end-.29,end,t);
    let wave=u*6.28+id*22.2-age*3.1;
    let bow=u*(1.-u)*stretch;
    let loft=bow*(.151*sin(wave*.667)+.196-.217*id+slip*.354);
    let crosswind=bow*.291*cos(.77*wave);
    let coil=vec2f(cos(wave*2.7),sin(wave*2.7))*(.026+.167*slip)*bow;
    let thread=p.yz*mix(.00048,.00161,id)*(.781+.219*cos(wave*5.7));
    p=vec3f(u,thread+coil+vec2f(loft,crosswind));
 }
 if(tag==465. || tag==466.){
    let t=c.eye.w;
    if(t<204.34 || t>207.74){return ZERO;}
    let age=t-204.34;
    let u=v.uv.x;
    let k=v.uv.y;
    let sweep=.46+.091*cos(u*5.)+.043*sin(k*7.)+.39*k;
    let lift=smoothstep(.71-sweep,1.89-sweep,age);
    let settle=smoothstep(206.89,207.61,t);
    if(tag==465.){
        let phase=u*8.46+t*3.6;
        p.y=1.521+(p.y-1.521)*lift+.0027*sin(phase+k*6.7)+.096*settle*sin(19.*k+8.*u);
        let span=vec2f(.833,-.297)+(p.xz-vec2f(.833,-.297))*lift;
        p=vec3f(span.x,p.y,span.y);
    }else{
        p*=smoothstep(205.13,205.81,t)*(1.-settle);
    }
 }
 if(tag==453.){
   let bore=swBore(p.xz,c.eye.w-191.);
   p.y=swFree(bore,v.uv.y);
 }
 if(tag==455.){
   // Each leaf, fork and crystal on a flowering shoot sees the same
   // gust. Resolve the world-space wind back into its rotated frame.
   let root=ob.m[3].xz+vec2f(c.aux[1].x,.0);
   let phase=.89*root.x-.66*root.y+1.79*c.eye.w;
   let wind=vec2f(-.137+.083*sin(phase)+.053*sin(phase*1.67+2.17*p.y),
                  .048+.053*cos(.67*phase+root.y));
   let h=max(.0,p.y)*length(ob.m[1].xyz);
   let bow=h*h*(1.17+.54*sin(2.17*phase+ob.params.x));
   p.x+=dot(ob.m[0].xz,wind)*bow/max(.001,dot(ob.m[0].xz,ob.m[0].xz));
   p.z+=dot(ob.m[2].xz,wind)*bow/max(.001,dot(ob.m[2].xz,ob.m[2].xz));
 }
 if(tag==463.){
   p=orbitalBridge(p.x,p.y,p.z,v.uv.x,v.uv.y);
 }
 if(tag==464.){
    let rest=ob.m[3].xyz+vec3f(c.aux[0].x,.0,.0);
    let st=rest+vec3f(.7*sin(4.57*ob.motion.z-.713*c.eye.w),.0,.0);
    let rail=ob.motion.x*select(1.,2.,ob.motion.w>.63);
    let next=orbitalBridge(st.x,st.y,st.z,rail,ob.motion.y);
    p*=.83*smoothstep(.67,3.6,length(next-vec3f(c.aux[0].x,.0,.0)-c.eye.xyz));
    p+=(next-rest)/max(.000001,length(ob.m[0].xyz));
 }
