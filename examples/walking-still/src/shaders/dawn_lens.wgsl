fn dawnGroundFog(rd:vec3f,lim:f32,under:vec3f,rand:f32)->vec3f{
 let t=c.eye.w;
 let hill=c.fx.w==15.;
 let ice=c.fx.w==14.;
 let reach=min(lim,select(select(48.,27.,ice),346.,hill));
 let stepSize=reach/14.;
 let sun=sat(dot(rd,c.sun.xyz));
 let phase=.061*pow(sun,6.)+.121*pow(sun,29.);
 let shift=c.aux[0].x;
 var sum=ZERO;
 var tr=1.;
 for(var j=0;j<14;j++){
    let dist=stepSize*(f32(j)+rand);
    let p=c.eye.xyz+dist*rd;
    let worldP=p+vec3f(shift,.0,.0);
    let drift=vec3f(-.013*t,.273,.015);
    var altitude=exp(-abs(p.y-.34)*select(1.74,.51,ice));
    if(hill){
       let high=2.1-9.*smoothstep(42.4,47.91,t);
       altitude=exp(-abs(p.y-high)*.273)*smoothstep(5.,21.,dist);
    }
    if(altitude<.013){continue;}
    let q=worldP*select(vec3f(.037,.184,.042),vec3f(.00231,.021,.00231),hill)+drift;
    let vap=vapour(q);
    let fray=vapour(q*3.11+vap.rbg*.17).r;
    let tuft=smoothstep(.201,.817,.76*vap.r+.41*fray);
    let thick=select(select(.036,.037,ice),.0138*(1.-.89*smoothstep(45.1,48.,t)),hill)*altitude*tuft;
    let vis=select(testShade(p),1.,hill);
    let col=c.fog.rgb*(.64+.81*tuft)+c.key.rgb*(.021+phase)*(.28+.72*vis);
    let a=1.-exp(-thick*stepSize);
    sum+=tr*a*col;
    tr*=1.-a;
 }
 return under*tr+sum;
}

// Fire volume accumulated front to back over the background and clipped at
// the first visible surface. Its centre follows the practical under the hand.
fn dawnFlame(rd:vec3f,lim:f32,rand:f32,centre:vec3f,size:f32,heat:f32,under:vec3f)->vec3f{
 let relative=centre-c.eye.xyz;
 let b=dot(rd,relative);
 let h2=dot(relative,relative)-b*b;
 let r=size*2.7;
 if(b<0. || h2>r*r || lim<b-r){return under;}
 let start=max(.0,b-r);
 let stop=min(b+r,lim);
 let stepSize=(stop-start)/24.;
 var trans=1.;
 var result=ZERO;
 let t=c.eye.w;
 for(var j=0;j<24;j++){
    let u=start+(f32(j)+rand)*stepSize;
    let p=(c.eye.xyz+rd*u-centre)/size;
    let y=p.y;
    if(y<-.33||y>2.56){continue;}
    let q=p-vec3f(.19*y+.087*sin(y*3.-8.*t),0.,0.);
    let blend=vapour(q*vec3f(.571,.35,.513)-vec3f(t*.076,t*.914,0.));
    let fray=vapour(q*.922+blend.gbr*.24-vec3f(0.,t*1.27,.1));
    let noise=.71*blend.r+.47*fray.g;
    let radius=length(q.xz+.46*(blend.bg-.5));
    let temp=sat(noise*1.35+.25-radius*1.817-y*.387);
    let h=smoothstep(-.31,-.091,y)*(1.-smoothstep(1.37,2.54,y));
    let fire=smoothstep(.243,.61,temp)*h;
    let soot=smoothstep(.1,.54,noise-.53*radius)*smoothstep(.41,1.36,y)*h;
    let extinction=(3.1*fire+.51*soot)*heat;
    let a=1.-exp(-extinction*stepSize/size);
    let source=vec3f(1.32,.132,.007)*temp+vec3f(8.27,1.73,.133)*pow(temp,3.)
              +vec3f(9.4,6.36,2.27)*pow(temp,8.);
    result+=trans*a*(fire*source+soot*vec3f(.091,.041,.018));
    trans*=1.-a;
 }
 return trans*under+result;
}
// The first chorus begins inside cloud. A wind-scoured bank separates
// from the near crest while its other edge is still in the valley.
fn wsCondensate(p:vec3f,time:f32)->f32{
 let b=(p.y+12.3)/10.21;
 let st=p*vec3f(.00256,.0041,.00256)+vec3f(.071,-.016,.26);
 let cells=vapour(st);
 let billow=vapour(st*3.11+.074*cells.brg);
 let loft=.43*cells.r+.27*cells.b+.213*billow.g+.087*billow.b;
 let taper=1.-smoothstep(.61,1.11,abs(b));
 let opening=-.091+.18*smoothstep(42.97,48.69,time);
 let shape=loft-.378-.19*b*b-opening;
 return sat(5.41*shape)*taper;
}
fn wsInversion(rd:vec3f,lim:f32,background:vec3f,rand:f32)->vec3f{
 let t=c.eye.w;
 let lift=11.76*(1.-smoothstep(42.4,47.02,t));
 let offset=vec3f(c.aux[0].x+1.014*(t-44.),-lift,-1.21*(t-44.));
 let ro=c.eye.xyz+offset;
 let cut=intersectBox(ro,rd,vec3f(-553.,-23.7,-681.),vec3f(693.,-.934,451.),lim);
 if(cut.x>=cut.y){return background;}
 let sun=c.sun.xyz;
 let mu=dot(sun,rd);
 let forward=exp2((mu-1.)*7.);
 let flare=exp2((mu-1.)*52.);
 let stepLen=(cut.y-cut.x)/32.;
 let parting=smoothstep(44.43,48.61,t);
 let night=smoothstep(47.79,50.89,t);
 var tr=1.;
 var sum=ZERO;
 for(var i=0;i<32;i++){
    let d=cut.x+stepLen*(f32(i)+rand);
    let p=ro+rd*d;
    let f=wsCondensate(p,t);
    if(f>.001){
       let clear=smoothstep(3.,22.,d);
       let fringe=vapour(p*.027);
       let density=max(.0,f+.367*(fringe.r-.51))*clear;
       let opacity=1.-exp(-.108*density*stepLen);
       let cover=wsCondensate(p+sun*3.7,t)*.68+wsCondensate(p+sun*13.4,t)*1.13+
                 wsCondensate(p+sun*41.76,t)*1.73;
       let surface=exp(-1.26*cover);
       let loft=smoothstep(-21.,-4.3,p.y);
       let ambient=vec3f(.181,.267,.441)*(.427+.77*loft)*(.971-.411*f)*(1.-.84*night);
       let edge=(.19+.23*forward+.37*flare)*surface+.013+.038*forward;
       let col=ambient+c.key.xyz*edge;
       let fog=1.-exp(-d*.00214);
       sum+=mix(col,c.fog.rgb+c.key.xyz*.066*forward,fog)*tr*opacity;
       tr*=1.-opacity;
    }
    if(tr<.023){break;}
 }
 return mix(background,sum+background*tr,(1.-.17*parting)*(1.-.83*night));
}
// The tip of the branch is the origin. Work in metres, with larger
// vortices deforming the thinner shear layer on the way up. Combustion
// peaks on the fuel/air boundary. A separate ash plume survives above it.
fn dawnPracticalFire(rd:vec3f,lim:f32,rand:f32,centre:vec3f,under:vec3f)->vec4f{
 let size=select(1.,c.aux[1].z,c.fx.w==14.);
 if(size<.011){return vec4f(under,0.);}
 let ro=(c.eye.xyz-centre)/size;
 let cut=intersectBox(ro,rd,vec3f(-.344,-.094,-.177),vec3f(.177,.608,.177),lim/size);
 if(cut.x>=cut.y){return vec4f(under,0.);}
 let t=c.eye.w-30.;
 let stepLen=(cut.y-cut.x)/64.;
 var tr=1.;
 var result=ZERO;
 var cover=0.;
 for(var j=0;j<64;j++){
    let p=ro+rd*(cut.x+(f32(j)+rand)*stepLen);
    let y=p.y;
    let h=max(.0,y);
    let lift=smoothstep(-.086,.0,y);
    let gust=sin(6.7*t-18.9*h)+.51*sin(13.13*t-32.47*h+1.86);
    let sway=h*(.157+.609*h+.153*gust)-.007;
    let q=p+vec3f(sway,.0,.046*h*sin(5.41*t-13.31*h));
    if(length(q.xz)>.156){continue;}
    let v=q*vec3f(.914,.526,.916)-vec3f(.03*t,.396*t,-.033*t);
    let curl=vapour(v)-.5;
    let w=v*2.47+curl.gbr*.051-vec3f(.073,.37*t,.123);
    let shear=vapour(w)-.5;
    let tuft=vapour(w*1.87+shear.rgb*.091+curl.gbr*.041+vec3f(.0,.13*t,.0))-.5;
    let centreline=q.xz+(.037+.364*min(h,.24))*curl.rg+.019*shear.bg+.008*tuft.rg;
    let rr=length(centreline);
    let mixAir=.514*curl.b+.143*shear.r+.056*tuft.g;
    // Streams lift from the three exposed faces of the split wood.
    let shearWind=.071*sin(14.36*t-47.*h)+.093*gust;
    let reach=.024+.013*sin(53.*h-17.71*t)+.111*h;
    let lhs=length(centreline+vec2f(reach+.01,.011)+shearWind*h);
    let rhs=length(centreline-vec2f(.032+.081*h,-.014)-.048*curl.bg);
    let shaft=.68+.152*lift-rr*25.8-h*3.05;
    let fingers=max(.571-lhs*33.1-2.37*h,.507-rhs*32.1-2.73*h);
    let front=max(shaft,fingers)+mixAir+.102*sin(2.16+79.*p.x+92.*p.z+16.*t-39.*h+curl.g*2.47);
    let base=smoothstep(-.073,-.015,y+.037*shear.g-.44*rr);
    let seam=exp2(-241.*s2(front-.071));
    let inside=smoothstep(.02,.173,front);
    let flame=(seam+.019*inside)*base;
    let heat=sat(.712+.54*front+.31*seam-2.67*h+mixAir*.16)*(.41+.59*lift);
    let core=heat*heat;
    let source=vec3f(2.44,.073,.003)+vec3f(5.97,1.26,.014)*core+vec3f(4.87,4.14,1.4)*core*core;
    let soot=smoothstep(.096,.257,h)*(1.-smoothstep(.379,.577,h))*
             smoothstep(.081,.66,.393+mixAir+.34*shear.a-4.1*rr);
    let burn=flame*(19.7+20.4*core);
    let smoke=soot*11.3;
    let extinction=burn+smoke;
    let a=1.-exp(-extinction*stepLen);
    let ash=vec3f(.031,.017,.013)+vec3f(.341,.061,.009)*exp(-9.1*h);
    result+=tr*a*(source*burn+ash*smoke)/max(.0001,extinction);
    cover+=tr*a*flame;
    tr*=1.-a;
    if(tr<.007){break;}
 }
 return vec4f(under*tr+result,cover);
}
// The volume is in the tree's metre frame, ordered x,z on each horizontal
// slice. The two bilinear samples provide true trilinear interpolation.
// One field carries bark area, lofted fuel, soot and local ignition time.
fn pyreField(p:vec3f)->vec4f{
 let cell=clamp(p*25.+vec3f(95.5,-.5,71.5),ZERO,vec3f(191.,222.999,143.));
 let layer=u32(cell.y);
 let a=vec2f(f32(layer&15u),f32(layer>>4u));
 let b=vec2f(f32((layer+1u)&15u),f32((layer+1u)>>4u));
 let local=(cell.xz+.5)/vec2f(192.,144.);
 let sheet=vec2f(16.,14.);
 let lower=textureSampleLevel(atlas,linearAtlas,(local+a)/sheet,0.);
 let upper=textureSampleLevel(atlas,linearAtlas,(local+b)/sheet,0.);
 return mix(lower,upper,fract(cell.y));
}

// Advect a burning sheet up from the exposed faces of the timber. Heat
// peaks on the shear layer; the unburnt heart of a curl is translucent.
// Heavier, cooler soot rolls out into the sky above the burning front.
fn pyreTree(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec4f{
 let t=c.eye.w-29.04;
 if(t<=0.){return vec4f(under,0.);}
 let ro=c.eye.xyz-vec3f(3.69-c.aux[0].x,-.077,-1.49);
 let cut=intersectBox(ro,rd,vec3f(-3.84,.331,-2.88),vec3f(3.84,8.96,2.88),lim);
 if(cut.x>=cut.y){return vec4f(under,0.);}
 let count=min(94,max(18,i32((cut.y-cut.x)*15.9)));
 let ds=(cut.y-cut.x)/f32(count);
 let updraft=vec3f(.413,-1.851,-.141)*t;
 let gust=.331*sin(4.17*t)+.169*sin(7.81*t+1.23);
 let late=smoothstep(.04,.391,t);
 var trans=1.;
 var result=ZERO;
 for(var j=0;j<count;j++){
    let p=ro+rd*(cut.x+(f32(j)+rand)*ds);
    let st=p+updraft;
    let roll=vapour(st*vec3f(.181,.093,.194))-.5;
    let shear=vapour(st*vec3f(.413,.237,.431)+.121*roll.gbr+vec3f(.3,-.033*t,1.))-.5;
    let breeze=(.151*gust+.121*roll.g)*smoothstep(2.71,7.36,p.y);
    let currents=roll.rgb*vec3f(.483,.228,.521)+shear.gbr*vec3f(.128,.087,.143);
    let q=p+currents+vec3f(breeze,.0,.0);
    let feed=pyreField(q);
    let foundation=smoothstep(.643,1.49,p.y);
    let edge=1.-smoothstep(.71,.999,vmax(abs(q/vec3f(3.84,8.96,2.88))));
    let front=smoothstep(-.217,.274,t-2.5*feed.a+.24*roll.g);
    let ready=late*front*edge*foundation;
    // The smoke outruns the burning front above the split, but never
    // ignites the outer branches by itself. Entrained air tears holes
    // in the plume and cools it from amber to blue-black.
    let reach=length((p-vec3f(.22,3.465,.26))*vec3f(.47,.221,.523));
    let up=late*foundation*edge*smoothstep(-.05,.34,t-min(2.5*feed.a+.036,reach+.076));
    if(max(ready*feed.g,up*feed.b)<.008){continue;}
    let tuft=vapour(st*vec3f(.897,.341,.917)+.139*shear.brg+.119*roll.rgb)-.5;
    let band=sin(dot(q,vec3f(29.3,-13.1,-19.2))+.39+11.*roll.r+3.46*shear.b+21.3*t);
    let fray=.774*roll.b+.573*shear.r+.228*tuft.g+.05*band;
    let fuel=feed.g+.127*feed.r;
    let mixAir=fuel*.619-.643+fray;
    let wick=smoothstep(.093,.413,fuel);
    let reaction=exp2(-207.*s2(mixAir-.017))*wick;
    let body=smoothstep(.039,.278,mixAir);
    let intensity=sat(.231+.453*mixAir+.381*feed.g+.144*feed.r+.477*roll.g+.263*tuft.b);
    let heat=intensity*intensity;
    let glow=vec3f(1.49,.051,.003)+vec3f(8.92,1.47,.032)*heat
            +vec3f(11.71,6.31,1.79)*heat*heat;
    let activeGas=(3.07*reaction+.147*body)*ready;
    let billow=.411+.804*roll.g+.431*shear.a+.224*tuft.r;
    let carbon=feed.b*billow;
    let smudge=smoothstep(.026,.373,carbon);
    let smoke=up*smudge*(1.34+2.01*smoothstep(2.93,5.1,p.y))*(1.-.46*wick);
    let ash=vec3f(.019,.024,.039)*(.94+.79*roll.r+.427*shear.g)
           +vec3f(.374,.061,.009)*sat(.776*feed.g+.277*feed.r)*front;
    let thick=activeGas+smoke;
    let alpha=1.-exp(-thick*ds);
    result+=trans*alpha*(glow*activeGas+ash*smoke)/max(.0001,thick);
    trans*=1.-alpha;
    if(trans<.011){break;}
 }
 return vec4f(under*trans+result,-sat(lum(result)));
}
// BODY
 var coverage=0.;
 if(c.fx.w==15.){
    col=wsInversion(ray,dist,col,rand);
 }
 if(c.fx.w==13. || c.fx.w==14.){
    let flame=c.lamps[0].xyz;
    if(c.fx.w==13.){
       let crown=pyreTree(ray,dist,rand,col);
       col=crown.rgb;
       coverage=crown.a;
    }
    if(c.lamps[0].w>.01){
       let detail=dawnPractical();
       var practical=col;
       if(detail<1.){practical=dawnFlame(ray,dist,rand,flame,.217,sat(c.lamps[1].x),col);}
       if(detail>0.){
          // Use the char, not the jittered sample on the area light.
          let plume=dawnPracticalFire(ray,dist,rand,c.aux[5].xyz,col);
          practical=mix(practical,plume.rgb,detail);
          // Moving streaks may escape the depth test at the end of the shutter.
          // Preserve focus on bright particles accumulated near the hand.
          let delta=pos-c.aux[5].xyz;
          let fleck=smoothstep(.42,1.62,lum(col))*(1.-smoothstep(.59,.83,length(delta)));
          let held=max(fleck,plume.a)*detail;
          if(held>.0005){coverage=held;}
       }
       col=practical;
    }
 }
 if(c.fx.w<=14.){col=dawnGroundFog(ray,dist,col,rand);}
 if(c.fx.w==13. || c.fx.w==14.){
   return vec4f(min(vec3f(64.),max(ZERO,col)),coverage)*c.tick.z;
 }
