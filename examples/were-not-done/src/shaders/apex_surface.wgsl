// Independent moving-part charts. The optical shield sees a view dependent
// reconstruction of the same starting bridge and the two lines of red lamps.
fn apexLine(x:f32,width:f32)->f32{
    let f=clamp(.489*fwidth(x),.000001,.731);
    return sat((min(width,x+f)-max(-width,x-f))/max(.000002,2.*f));
}
fn apexPaint(x:f32)->f32{
    let f=clamp(fwidth(x)*.541,.000077,.031);
    return smoothstep(-f,f,x);
}
fn apexBand(x:f32,w:f32)->f32{
    return apexPaint(w-abs(x));
}
fn apexLive(index:f32)->f32{
    let onset=86.978+.281*index;
    return smoothstep(onset-.007,onset+.009,c.eye.w)*(1.-smoothstep(88.651,88.665,c.eye.w));
}
fn apexInk(team:f32)->vec3f{
    if(team<.5){return vec3f(1.,.496,.011);}
    if(team<1.5){return vec3f(.971,.931,.83);}
    if(team<2.5){return vec3f(.87,.41,.031);}
    return vec3f(.066,.196,.61);
}
fn apexTrim(position:vec3f,n:vec3f,v:vec3f,rough:f32)->vec3f{
    let L=reflect(-v,n);
    let glare=pow(1.-sat(dot(v,n)),4.);
    let horizon=exp(-s2((L.y-.061)*8.71));
    let clear=probe(L,i32(c.probe.x),c.probe.y,1.9+7.*rough)*c.probe.z;
    let rim=vec3f(.639,.784,.923)*horizon*.33;
    let hot=exp2((dot(L,c.sun.xyz)-1.)*411.);
    let line=vec3f(.563,.711,.919)*exp(-s2((L.y-.317)*49.))*.357;
    let eye=clear+rim+line+.23*c.key.rgb*hot;
    return eye*(.052+.247*glare);
}
// Exponential storage recovers highlights well above white without baking
// the film transform. Face order is shared with apex_probe.capture().
fn apexProbe(ray:vec3f,mip:f32)->vec4f{
    let side=abs(ray);
    var face=vec2f(.0);
    var st=vec2f(.0);
    if(side.z>=max(side.x,side.y)){
        face=vec2f(.0,f32(ray.z<.0));
        st=vec2f(-sign(ray.z)*ray.x,-ray.y)/side.z;
    }else if(side.x>side.y){
        face=vec2f(1.+f32(ray.x<.0),.0);
        st=vec2f(sign(ray.x)*ray.z,-ray.y)/side.x;
    }else{
        face=vec2f(1.+f32(ray.y<.0),1.);
        st=vec2f(-sign(ray.y)*ray.x,ray.z)/side.y;
    }
    let coords=(face+.5+.482844*st)/vec2f(3.,2.);
    let value=textureSampleLevel(atlas,linearAtlas,coords,mip);
    return (exp2(value*vec4f(11.,11.,11.,15.))-1.)*vec4f(.03125,.03125,.03125,.125);
}
fn apexShield(p:vec3f,n:vec3f,v:vec3f,uv:vec2f,team:f32)->vec3f{
    let r=reflect(-v,n);
    let nv=sat(dot(v,n));
    let hot=sat(dot(r,c.sun.xyz));
    let fieldLight=min(probe(r,4,c.probe.y,2.833),vec3f(1.13));
    let road=mix(vec3f(.081,.096,.134),vec3f(.163,.19,.231),abs(r.x));
    let sky=fieldLight*.21+mix(c.horizon.xyz,c.sky.xyz*1.41,smoothstep(.047,.891,r.y));
    let ahead=max(.00001,r.z);
    let lane=(11.439-p.z)/ahead;
    let q=p.xy+lane*r.xy;
    var gate=.0;
    var room=mix(road,sky,smoothstep(-.007,.014,r.y));
    var sun=c.key.rgb*(.081*pow(hot,73.)+3.1*pow(hot,1731.));
    if(team<.5&&c.aux[4].w==1.){
       let origin=vec3f(-2.684,.821,.056);
       let offset=p-origin;
       let slope=max(length(dpdx(r)),length(dpdy(r)));
       let mip=clamp(log2(slope*491.),.51,3.713);
       // First intersect the distant scenery. The near-field lookup
       // has its own depth test for the hoop, stays, mirror and wheel.
       let ray=normalize(r+offset/12.141);
       let farLight=apexProbe(ray,mip);
       let nearRay=normalize(r+offset/.364);
       let forward=apexProbe(nearRay,mip);
       let nearGate=1.-smoothstep(.634,1.173,forward.w);
       let nearField=apexProbe(normalize(r+offset/max(.209,forward.w)),mip);
       let point=apexProbe(normalize(r+offset/max(2.17,farLight.w)),mip);
       let body=mix(forward.rgb,nearField.rgb,1.-smoothstep(.19,.616,abs(forward.w-nearField.w)));
       room=mix(point.rgb,body,nearGate);
       let lampView=step(.0,r.z)*step(9.37,point.w)*(1.-nearGate);
       gate=lampView;
       sun*=.074;
    }
    let cluster=clamp(round(q.x/.883),-2.,2.);
    let st=q-vec2f(cluster*.883,5.6235);
    let radius=length(vec2f(st.x,abs(st.y)-.3075));
    // A bronze multilayer shield goes blue at grazing angles. The two
    // tear-off sheets have a narrow silver edge and slightly different tints.
    let wave=3.1*pow(nv,2.)+.6*uv.y;
    let layer=.5+.5*cos(vec3f(4.7,3.8,3.1)*wave+vec3f(.1,2.4,.53));
    let amber=vec3f(.927,.55,.221);
    let violet=vec3f(.147,.191,.482);
    let tint=mix(violet,amber,smoothstep(.061,.974,nv*nv*nv*1.413-.37*uv.y));
    let dust=tex(uv*vec2f(.91,2.167));
    let fine=tex(uv*vec2f(3.71,12.37));
    let score=apexLine(uv.y-.18-.034*cos(uv.x*2.7),.00073);
    let haze=apexLine(uv.y-.23-.03*cos(uv.x*2.3),.00057);
    let flare=pow(1.-nv,1.91);
    let glint=mix(.871,1.041,dust.g)+.131*(fine.b-.5);
    var paint=(.014*layer+room*(.081+.716*tint+.126*layer)+sun*.216)*glint;
    paint+=.007+(.026+.341*flare)*fieldLight+.076*score+.052*haze;
    let led=1.-smoothstep(.166,.257,radius);
    let lit=apexLive(2.-cluster)*gate;
    let shine=vec3f(1.,.026,.007)*(8.431*led+.913*exp(-s2(radius*2.71)))*lit;
    let eyelid=smoothstep(.0,.072,uv.y)*(1.-smoothstep(.811,.942,uv.y));
    return (paint+shine)*(.407+.593*eyelid);
}
// Dynamic ambient contact follows the road tangent and the axle locations,
// including the softer, wider footprint of the surrounding floor and wings.
fn apexContact(xz:vec2f)->f32{
    var occlusion=.0;
    for(var i=1;i<=3;i++){
        let b=c.aux[i];
        let offset=xz-b.xy;
        let x=abs(dot(vec2f(b.z,-b.w),offset));
        let z=dot(b.wz,offset);
        let fore=vec2f(x-.839,z-1.708);
        let aft=vec2f(x-.7995,z+1.873);
        let wheel=min(length(fore*vec2f(4.29,5.7)),length(aft*vec2f(3.817,5.673)));
        let core=1.-smoothstep(.227,.973,wheel);
        let blur=1.-smoothstep(.177,2.681,wheel);
        let box=vec2f(x,abs(z+.227));
        let body=(1.-smoothstep(.42,1.07,x))*(1.-smoothstep(1.47,2.61,box.y));
        let yaw=1.-smoothstep(.0,.71,length(max(vec2f(.0),box-vec2f(.412,1.63))));
        let under=1.-smoothstep(.117,.671,length(max(vec2f(.0),vec2f(x-.731,abs(z-2.471)-.136))));
        occlusion=max(occlusion,max(max(.69*core+.294*blur,.71*body+.251*yaw),.631*under));
    }
    return sat(occlusion);
}
// BODY
 if(tag==190.){
    let paintType=prm.x;
    let palette=prm.y;
    let speedStripe=apexInk(palette);
    let dark=mix(vec3f(.006,.009,.014),a,.091);
    let coat=tex((q.xy+q.z*vec2f(.616,.371))*1.731);
    let flake=tex((q.xz+q.y*vec2f(.921,.736))*17.13);
    if(paintType==1.){
       let crown=abs(uv.x);
       let flow=.727+.079*cos(5.1*q.z)+.037*smoothstep(.7,1.6,q.z);
       let offset=crown-flow;
       let nose=smoothstep(.56,.98,q.z)*smoothstep(.09,.31,uv.y)*(1.-smoothstep(2.62,2.813,q.z));
       let base=apexPaint(-.157-uv.y);
       a=mix(a,dark,.739*base);
       a=mix(a,dark,.613*nose*apexPaint(offset+.028));
       a=mix(a,speedStripe,nose*apexLine(offset,.0361));
       a=mix(a,vec3f(.869,.891,.947),nose*apexLine(offset-.121,.008));
       let seam=apexLine(q.z-1.183,.0017)+apexLine(q.z-2.621,.0019);
       a*=1.-.73*seam;
    }else if(paintType==2.){
       let side=smoothstep(.117,.941,uv.x);
       let wave=-.377+.793*smoothstep(.163,.974,-q.z);
       let sweep=uv.y-wave;
       a=mix(a,dark,apexPaint(.0-sweep)*(.761+.22*side));
       a=mix(a,speedStripe,apexBand(sweep-.046,.114)*side);
       a=mix(a,vec3f(.896,.949,.981),apexLine(sweep-.247,.022)*side);
       let seam=apexLine(q.z-.146,.0017)+apexLine(q.z+.754,.0017);
       let top=abs(uv.x-.381-.146*sin(q.z*5.7));
       a*=1.-.59*seam-.194*apexLine(top,.009);
       ao*=mix(.667,1.,smoothstep(-.87,.627,uv.y));
    }else if(paintType==3.){
       let scoop=uv.y-.79+.321*q.z;
       let flank=smoothstep(.741,.973,abs(uv.x));
       a=mix(a,dark,.491*apexPaint(.031-scoop));
       a=mix(a,speedStripe,.976*apexLine(scoop,.047)*flank);
       let edge=apexLine(q.z+.741,.0017)+apexLine(q.z+1.787,.0016);
       a*=1.-.64*edge;
    }
    if(paintType==9.){
        let s=abs(uv.x)+.153*(uv.y-.47);
        let edge=apexLine(s-.413,.0191)+apexLine(s-.654,.037);
        let white=apexLine(s-.516,.047)+apexLine(s-.773,.046);
        a=mix(a,dark,.811*apexPaint(s-.419));
        a=mix(a,speedStripe,sat(white+.57*edge));
        a=mix(a,speedStripe,.621*apexLine(uv.y-.891,.014));
    }
    if(paintType!=8.){a*=.97+.077*(coat.r-.51)+.12*(flake.b-.477);}
    r=clamp(r+.021*(flake.g-.47),.111,.561);
    let clear=apexTrim(p,n,v,r);
    radiance+=clear*ao;
    if(paintType!=8.){
       radiance+=a*(.068+.146*pow(1.-sat(dot(v,n)),3.))*max(.0,n.y+.439);
    }
 }
 if(tag==191.){
    let st=(spatial.xy+spatial.z*vec2f(.614,.933))*416.;
    let ux=st.x+st.y*.391;
    let uy=st.y-st.x*.391;
    let fill=fract(.25*(floor(ux)-floor(uy)));
    let weave=step(.5,fill);
    let shade=cos(TAU*mix(ux,uy,weave))*sin(.5*TAU*(ux+uy));
    let resolveMask=1.-smoothstep(.041,.861,max(fwidth(ux),fwidth(uy)));
    let fiber=tex(st*vec2f(.0031,.027));
    let dark=mix(.711,1.316,weave);
    a*=1.+resolveMask*((dark-1.)+.411*shade)+.286*(fiber.b-.451);
    r=clamp(r+.053*(fiber.r-.497)+resolveMask*shade*.045,.107,.817);
    if(prm.x!=2.&&prm.x!=4.){radiance+=.527*ao*apexTrim(p,n,v,r);}
 }
 if(tag==192.){
    let radius=length(q.xz);
    let angle=atan2(q.z,q.x);
    let h=abs(q.y)/prm.y;
    let speed=abs(c.aux[0].x);
    let blur=smoothstep(3.,21.,speed);
    let wet=vec2f(angle*.29,q.y);
    let fleck=tex(wet*vec2f(1.261,4.061));
    let compound=tex(wet*vec2f(.263,2.77));
    let scratch=tex(wet*vec2f(1.44,17.34));
    let tread=smoothstep(.329,.359,radius);
    let scuff=sin(q.y*1361.+.21*sin(angle*14.146))*(1.-smoothstep(.001,.009,fwidth(q.y)));
    let sidewall=mix(vec3f(.012,.012,.014),vec3f(.037,.038,.041),smoothstep(.238,.367,radius));
    let ink=vec3f(.761,.391,.014);
    a=sidewall*(.668+.716*compound.g+.177*(fleck.b-.51));
    a*=1.+tread*(.71*(scratch.b-.5)+.164*scuff+.46*(compound.r-.53));
    let band=apexLine(radius-.254,.0031)+apexLine(radius-.317,.0034);
    let fillet=apexLine(radius-.329,.0013);
    let bubble=apexLine(radius-.246,.0017)+apexLine(radius-.339,.0021);
    let edge=apexLine(radius-.263,.0011)+apexLine(radius-.323,.0011);
    let ring=apexBand(radius-.286,.013)*blur*.243;
    a=mix(a,ink,(.82*band+.646*fillet+ring)*(1.-tread));
    a*=1.-.561*bubble-.316*edge;
    r=.597+.164*(fleck.g-.53)+.141*tread+.033*scuff;
    m=mix(m,.39,tread);
    a*=1.-.387*tread;
    if(prm.x==2.){
        a=mix(ink,a,.941*blur);
        r=.516;
    }
    let ragged=tex(q.xz*.87+q.y*vec2f(1.,.78));
    let dust=smoothstep(.62,.819,.471*ragged.r+.529*compound.b);
    n=normalize(n+tread*(vec3f(fleck.r,scratch.g,fleck.g)-.5)*.064);
    a+=dust*vec3f(.021,.017,.013);
    ao*=.329+.671*smoothstep(.0,.131,p.y-ob.m[3].y+.3585);
 }
 if(tag==193.){
    let radius=length(q.xz);
    let lathe=cos(6411.*radius);
    let anti=1.-smoothstep(.00017,.0019,fwidth(radius));
    let grit=tex(q.xz*4.631+q.y*.11);
    let stain=tex(q.xy*3.71+q.z*.916);
    a*=.964+.194*(grit.r-.5)+.11*lathe*anti;
    r=clamp(r+.037*lathe*anti+.131*(grit.b-.51),.126,.83);
    if(prm.x==1.){
        let s=stain.b+.171*stain.r;
        a=mix(a,vec3f(.191,.132,.231),.714*smoothstep(.31,.761,s));
    }
    if(prm.x==3.){
        let wide=apexLine(radius-.134,.0021)+apexLine(radius-.136,.0007);
        let skin=smoothstep(.078,.168,radius);
        a=mix(a,vec3f(.014,.019,.027),skin*.71);
        a+=vec3f(.161,.186,.211)*wide;
        r=.249+.097*skin+.06*lathe*anti;
        radiance+=apexTrim(p,n,v,r)*.37;
    }
 }
 if(tag==194.){
    let shot=apexShield(p,n,v,uv,prm.x);
    return GBuffer(vec4f(shot,.027),vec4f(n*.5+.5,.444));
 }
 if(tag==195.){
    let phi=atan2(q.x,q.z);
    let bluecoat=select(vec3f(.013,.053,.491),vec3f(.537,.017,.011),prm.x>.5);
    let gilt=apexInk(prm.x);
    let white=vec3f(.891,.912,.944);
    let canopy=q.y-.066+.047*abs(sin(phi));
    let rise=q.y-.061-.73*abs(q.x)+.041*(q.z-.071);
    let line=q.y+.136-.073*abs(q.x)-.076*abs(q.x)*sin(2.3*phi);
    a=mix(white,bluecoat,apexPaint(canopy));
    a=mix(a,gilt,apexPaint(rise));
    a=mix(a,white,apexLine(rise+.013,.0034));
    a=mix(a,gilt,apexLine(canopy-.013,.004));
    a=mix(a,bluecoat,apexPaint(-line));
    a=mix(a,gilt,apexLine(line,.0051));
    radiance+=apexTrim(p,n,v,r);
 }
 if(tag==196.){
    let textureBed=textile(p.xz*.381,11);
    let stones=tex(p.xz*1.971);
    let grain=tex(p.xz*4.829);
    let kind=prm.x;
    let micro=1.+1.731*textureBed.b+.471*(grain.g-.5)+.367*(stones.g-.5);
    n=normalize(n+vec3f(textureBed.r,.0,textureBed.g)*.79+vec3f(grain.r-.5,.0,stones.g-.5)*.136);
    if(kind==.0){
       // The rubbered-in line shifts to the inside of the long bend.
       // Tiny marble deposits collect outside the pair of tyre paths.
       let route=tex(uv*vec2f(.71,.164));
       let rough=tex(uv*vec2f(.046,.021));
       let tar=tex(uv*vec2f(.621,.0043));
       let lane=-.919+6.721*smoothstep(278.,498.,uv.y);
       let dist=abs(uv.x-lane);
       let rubber=(1.-smoothstep(.043,1.161,abs(dist-.795)))*(.451+.743*route.g);
       let wearLine=1.-smoothstep(.781,2.781,dist);
       let flank=smoothstep(1.37,3.717,dist);
       let marble=flank*smoothstep(.609,.923,.551*grain.r+.449*stones.b);
       let tarjoin=abs(uv.x-.031*rough.r)-3.771;
       let seam=apexLine(tarjoin,.023)+apexLine(tarjoin-.044,.009);
       let tint=.899+.373*(rough.r-.5)+.227*(tar.g-.5);
       a*=max(.143,micro*tint-.247*rubber-.081*wearLine-.249*seam-.481*marble);
       r=.623+.211*textureBed.a-.119*rubber+.046*seam;
       let stain=apexContact(p.xz);
       a*=1.-.891*stain;
       ao*=1.-.947*stain;
       r+=.077*stain;
    }else if(kind<3.5){
       if(kind==2.){
          let rib=uv.y/2.853;
          let shade=apexPaint(fract(rib)-.5);
          let joint=apexLine(fract(rib*2.+.5)-.5,.0081);
          a=mix(a,vec3f(.589,.019,.011),shade);
          a*=1.-.674*joint;
       }
       let chip=smoothstep(.564,.734,.331*stones.g+.269*grain.b+.401*stones.r);
       let grit=tex(uv*vec2f(.123,.091));
       a=mix(a,vec3f(.14,.126,.112),.39*chip);
       a*=max(.216,.537+.396*micro+.621*(grit.b-.51));
       r+=.193*textureBed.a+.079*chip;
       ao*=1.-.924*apexContact(p.xz);
    }else if(kind==4.){
       let grate=apexBand(fract(uv.y*13.4)-.5,.314);
       let opening=apexBand(abs(uv.x)-11.241,.091);
       a*=1.-.811*grate*opening;
       ao*=1.-.791*grate*opening;
    }else if(kind==6.){
       let top=tex(p.xz*.0617);
       let tufts=tex(p.xz*.493);
       let turf=tex(p.xz*vec2f(.071,.011));
       let line=.46+.53*sin(dot(p.xz,vec2f(.751,.41)));
       let soil=smoothstep(.517,.781,tufts.r*.46+top.r*.54);
       a=mix(a,vec3f(.171,.121,.079),soil);
       a*=.891+.83*(tufts.g-.5)+.941*(top.g-.5)+.141*line;
       a*=.89+.234*turf.r;
       n=normalize(n+.711*(vec3f(stones.r,grain.g,tufts.g)-.5));
    }else{
       let joint=apexLine(fract(uv.y*.121)-.5,.0031);
       a*=max(.249,micro*.571+.436-.427*joint);
       r+=.164*textureBed.a;
    }
 }
 if(tag==197.){
    let metal=tex((p.xy+p.z*vec2f(.16,.233))*.617);
    if(prm.x==1.){
       let seam=apexLine(fract(uv.y*.261)-.5,.0041);
       let face=tex(vec2f(p.y*.361,p.z*.134+p.x*.473));
       a*=.851+.541*(face.g-.5)+.317*(metal.b-.5)-.491*seam;
       r+=.141*(metal.g-.5);
       ao*=.713+.287*smoothstep(.07,.49,uv.x);
    }else if(prm.x==2.){
       let top=apexLine(uv.x-.271,.038);
       let row=fract(uv.y/8.141+.031*uv.x);
       let joint=apexLine(fract(uv.y*.2457)-.5,.0031);
       let cut=apexLine(fract(uv.y*.237+uv.x*.206)-.5,.017);
       let stamp=apexLine(row-.173,.081)*apexLine(uv.x-.711,.054);
       a=mix(a,vec3f(.07,.149,.297),cut*.803);
       a=mix(a,vec3f(.751,.397,.021),top+stamp*.741);
       a*=.89+.431*(metal.g-.5)-.481*joint;
       ao*=.617+.383*smoothstep(.21,.56,uv.x);
    }else if(prm.x==3.){
       let viewRay=reflect(-v,n);
       let highlight=apexLine(viewRay.y-.259,.027);
       let ledge=apexLine(viewRay.y+.034,.067);
       let height=apexLine(fract((p.x+p.z)*.063)-.5,.18);
       let glass=mix(vec3f(.031,.046,.069),vec3f(.163,.221,.319),smoothstep(-.156,.267,viewRay.y));
       let sheen=(.11+.23*smoothstep(.01,.87,-viewRay.y))*height;
       radiance+=glass*.771+vec3f(.431,.667,.932)*(.34*highlight+.137*ledge+sheen);
    }else{
       a*=.97+.19*(metal.g-.5);
    }
 }
 if(tag==198.&&prm.x<6.){
    // Stagger the LEDs by half a pitch on alternate rows. The continuous
    // energy term takes over once a pixel is wider than a diode.
    let radius=length(q.xz);
    let h=q.xz*vec2f(11.,12.7017);
    let grid=fract(h+vec2f(.5*fract(floor(h.y)*.5)*2.,.0))-.5;
    let t=length(grid*vec2f(1.,.866));
    let freq=max(fwidth(h.x),fwidth(h.y));
    let level=1.-smoothstep(.244,.774,freq);
    let flare=mix(.471,1.-smoothstep(.127,.373,t),level);
    let center=mix(.391,1.-smoothstep(.081,.194,t),level);
    let activeLED=apexLive(prm.x)*apexPaint(.953-radius)*f32(q.y>.42);
    let face=.077+flare+.194*center;
    let line=apexLine(radius-.98,.0081);
    a*=.657+.97*flare;
    a+=vec3f(.194,.011,.007)*line;
    radiance+=vec3f(1.,.0073,.0021)*activeLED*face*22.16;
    radiance+=vec3f(1.,.076,.007)*activeLED*center*1.53;
    ao*=.679+.321*sat(.5-.5*q.z);
 }
 if(tag==198.&&prm.x>6.){
    let load=smoothstep(.0,6.,-c.aux[0].z);
    let strobe=smoothstep(.61,.941,sin(19.77*c.eye.w+prm.y*.437));
    let flux=mix(.343,1.763,load);
    emission=.107+flux*strobe;
    a*=.217+.783*strobe;
 }
 if(tag==200.){
    if(round(uv.x)==1.){a=mix(vec3f(.217,.097,.061),vec3f(.647,.416,.284),mo.x);}
    if(round(uv.x)==2.){a=mix(vec3f(.017,.011,.009),vec3f(.221,.103,.057),mo.y*mo.y);}
    if(round(uv.x)==3.){a=mix(vec3f(.007,.011,.017),vec3f(.049,.076,.133),mo.z);}
    if(round(uv.x)==4.){a=mix(a,vec3f(.77,.74,.663),step(.61,mo.x));}
    if(round(uv.x)==5.){a=mix(a,vec3f(.961,.517,.031),apexLine(abs(q.y-1.981)-.037,.007));}
    a*=mix(.53,1.28,mo.w);
    let crowdLight=vec3f(.359,.473,.661)*(.76+.83*ao)+c.key.xyz*(sat(.091+.316*dot(sun,n))*.483+.051);
    let shade=smoothstep(.0,1.67,q.y);
    return GBuffer(vec4f(a*crowdLight*ao*(.641+.549*shade),.0),vec4f(n*.5+.5,.894));
 }
 if(tag==201.){
    let pine=tex(q.xy*.761+.17*q.z);
    let tips=tex(q.zy*1.11-.13*q.x);
    let scatter=1.+.847*(pine.g-.5)+.541*(tips.b-.5);
    let upper=smoothstep(.13,.96,q.y);
    n=normalize(n+vec3f(tips.rb-.5,pine.g-.5)*.649);
    let back=pow(sat(dot(-v,sun)),3.);
    let sky=vec3f(.163,.247,.341)*(.31+.86*ao);
    let sunlit=shadow(p,n,rand)*c.key.xyz*(.043+.361*sat(.31+.647*dot(n,sun))+.117*back);
    let fade=.417+.287*ao+.273*upper;
    let trees=a*scatter*fade*(sky+sunlit)*vec3f(1.091,1.141,.879);
    return GBuffer(vec4f(trees,.0),vec4f(n*.5+.5,.943));
 }
 if(tag==202.){
    let st=p.xz*vec2f(.0031,.0061)+.0074*p.y;
    let grain=tex(st);
    let fineRock=tex(st*4.043);
    let stone=smoothstep(.138,.536,.816-n.y+.537*(grain.r-.517));
    a=mix(vec3f(.063,.107,.079),vec3f(.174,.161,.14),stone);
    a*=.944+.537*(grain.g-.5)+.449*(fineRock.g-.5);
    n=normalize(n+vec3f(fineRock.gb,grain.g)*.244-.122);
 }
 if(tag==199.){
    let age=prm.x;
    let heat=prm.y;
    let tip=.319+.681*smoothstep(-.5,.4,q.y);
    let warm=mix(vec3f(1.,.254,.026),vec3f(1.,.874,.516),sat(heat-age));
    let power=tip*(11.+46.*heat)*exp2(-2.31*age)*(1.-smoothstep(.684,.99,age));
    return GBuffer(vec4f(warm*power,.0),vec4f(n*.5+.5,1.));
 }
