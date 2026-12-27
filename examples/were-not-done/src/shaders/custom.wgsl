if(tag==28.){
    let st=select(q.xy*.593,(p.xy-vec2f(0.,20.))*.14,prm.x>.5);
    let ra=glass(st,prm.x);
    let d=length(st-vec2f(-.209,.067));
    let high=exp(-d*10.)*4.63;
    let light=ra*(.69+.51*high)+vec3f(1.,.63,.19)*exp(-d*23.)*4.;
    return GBuffer(vec4f(light*ob.detail.y,1.),vec4f(.5+.5*n,1.));
 }
 if(tag==31.){
    let st=vec2f(p.x+.86*p.z,p.y+.043*p.z);
    let st1=st*vec2f(1.47,3.717);
    let joints=vec2f(st1.x+.5*floor(st1.y),st1.y);
    let key=floor(joints);
    let offset=h2(key);
    let grout=1.-smoothstep(.451,.486,vmax(vec3f(abs(fract(joints)-.5),0.)));
    let low=1.-smoothstep(.086,.95,fwidth(st1).x);
    let stone=tex(st*.096);
    let grain=tex(st*1.117);
    let mottle=tex(st*vec2f(.42,.053));
    a*=.237+.717*mottle.r+.267*grain.r+.384*stone.g;
    a=mix(a,mix(vec3f(.041,.032,.026),a*(.577+offset),grout),low*.73);
    n=normalize(n+vec3f(stone.r-.5,grain.r-.5,stone.b-.5)*.371);
 }
 if(tag==32.){
    let on=select(c.aux[1].z,1.-c.aux[1].z,prm.x>.0);
    let st=q.xy;
    let r=length(st);
    let focus=.5+.36*sin(r*117.)+.11*sin(r*576.);
    let tile=sin(167.*q.x)*cos(125.*q.y);
    let energy=(.63+focus*1.673+.614*tile)*s2(sat(1.-r*.49));
    a*=.051+on;
    emission=energy*on*19.6;
    radiance+=vec3f(.413,.063,.029)*energy*on;
 }
 if(tag==33.||tag==34.){
    let strip=tex(p.xy*.24);
    let fibre=tex(p.xy*vec2f(4.7,64.13));
    let cloud=tex(p.xy*6.41);
    let scuff=tex(p.xy*17.78);
    let pulp=.29*strip.g+.33*fibre.r+.18*cloud.g+.24*scuff.r;
    a=mix(ob.pigment.rgb,a,.31)*(.73+.556*pulp);
    if(tag==34.){
        let miss=smoothstep(.57,.674,pulp*.63+.41*scuff.r);
        a=mix(a,vec3f(.776,.617,.518),miss*.92);
    }
 }
 if(tag==36.){
    let st=vec2f(p.x-p.z,p.y);
    let s0=(st.x+st.y)*.761;
    let s1=(st.x-st.y)*.761;
    let ij=vec2f(s0,s1);
    let diamond=abs(fract(ij*.513)-.5);
    let f0=max(diamond.x,diamond.y);
    let hue=select(vec3f(.764,.67,.514),vec3f(.549,.331,.257),f0<.306);
    let tint=select(hue,vec3f(.874,.669,.466),f0<.167);
    let seam=1.-smoothstep(.446,.496,max(abs(fract(s0*2.)-.5),abs(fract(s1*2.)-.5)));
    a=tint*(.451+.221*seam+.559*tex(st*.076).r);
 }
 if(tag==37.){
    let st=(uv-.5)*vec2f(1.,1.5);
    let star1=eur(st*vec2f(.666667,1.)+.5);
    let paint=smoothstep(-.05,.05,star1);
    let edge=1.-smoothstep(.002,.0031,abs(min(min(uv.y,1.-uv.y),min(uv.x,1.-uv.x))-.011));
    let weave=tex(uv*vec2f(1.,1.5));
    a=mix(a,vec3f(1.,.61,.023),paint)*(.89+.227*weave.b+.172*edge);
    radiance+=a*(.321+.391*paint+.37*abs(n.y));
 }
 if(tag==38.){
   let az=atan2(p.x,p.z);let r=length(p.xz);
   let phase=r*.0111+c.eye.w*1.14;
   let streak=1.-smoothstep(.0,.489,abs(fract(phase)-.5));
   emission=1.44+(.376+streak*1.931)*c.aux[0].y;
 }
 if(tag==39.){
    let gate=smoothstep(.094,.84,c.aux[0].x+.28*cos(atan2(p.x,p.z)));
    emission=.37+5.73*gate*c.aux[0].y;
 }
 if(tag==40.){
    let st=vec2f(atan2(q.z,q.x),q.y);
    let oil=tex(st*vec2f(.11,1.67));
    let scuff=tex(st*vec2f(.181,17.4));
    let scrub=sin(q.y*732.+.276*sin(st.x*14.64))*.129;
    a=mix(a,vec3f(.046,.044,.048),.17*sat(prm.x));
    a*=.24+.47*oil.g+.76*scuff.r+scrub;
    r=.571-.196*prm.x+.18*(scuff.g-.41);
 }
 if(tag==41.){
    let st=q.xy+q.z*vec2f(-.37,.79);
    let silk=cos(st.x*921.)*sin(st.y*823.);
    let wear=(1.-smoothstep(.0012,.004,length(fwidth(st))))*.262;
    a*=1.+wear*silk;
    r+=.031*silk;
 }
 if(tag==42.){
    let eye=reflect(-v,n);
    let h=eye.y+.29;
    let wind=atan2(eye.x,eye.z);
    let st=vec2f(wind,h);
    let fres=pow(1.-abs(dot(n,v)),1.54);
    let terraced=1.-smoothstep(.092,.16,h-.54*abs(sin(wind)));
    let bay=abs(fract(st*vec2f(11.,42.))-.5);
    let steel=1.-smoothstep(.021,.11,min(bay.x,bay.y));
    let day=tex(st*vec2f(.13,.25)+.2);
    let sky=vec3f(.671,.323,.119)*(.316+.931*day.b)+vec3f(.14,.211,.375)*max(.0,h);
    let arena=(.081+.217*steel)*vec3f(.113,.176,.317)+vec3f(.316,.067,.017)*step(.89,h2(floor(st*vec2f(11.,42.))));
    let coating=mix(vec3f(.081,.036,.027),mix(sky,arena,terraced),smoothstep(-.153,.076,h));
    let gleam=exp(-s2((h-.049-.216*abs(sin(wind)))/.027));
    let grad=mix(coating,vec3f(.011,.026,.057),fres)+vec3f(1.,.51,.123)*gleam*.372;
    let back=vec2f(wind,h-.154);
    let housing=(1.-smoothstep(.083,.126,abs(back.y)))*(1.-smoothstep(.349,.402,abs(back.x)));
    let index=clamp(round(wind/.143),-2.,2.);
    let circle=length(vec2f(back.x-index*.143,abs(back.y)-.039));
    let light=1.-smoothstep(.029,.039,circle);
    let x=step(86.97+.277*(index+2.),c.eye.w)*(1.-smoothstep(88.665,88.684,c.eye.w));
    let hot=(vec3f(4.6,.096,.008)*light+vec3f(.82,.011,.002)*exp(-circle*24.))*x;
    radiance+=mix(grad,vec3f(.007,.009,.014),housing*.93)+hot;
    m=.407;r=.13;
    a=vec3f(.011,.009,.007);
 }
 if(tag==43.){
    let st=q.xz;
    let d=length(st);
    let lamp=step(86.97+.277*prm.x,c.eye.w)*(1.-smoothstep(88.665,88.684,c.eye.w));
    let fine=st*15.3;
    let fr=length(fract(fine)-.5);
    let led=1.-smoothstep(.216,.477,fr);
    let mask=1.-smoothstep(.943,1.,d);
    let core=mask*(.154+led*1.243+pow(1.-min(1.,d),1.661)*.431);
    radiance+=vec3f(9.53,.152,.021)*lamp*core;
    a=mix(vec3f(.061,.007,.003),vec3f(.288,.003,.001),lamp)*(.31+core*.391);
 }
 if(tag==44.){
    let small=tex(p.xz*1.9);
    let grain=tex(p.xz*.281);
    let rubber=tex(p.xz*.127);
    let w=tex(p.xz*.02);
    let path=(1.-smoothstep(.073,.983,abs(abs(uv.x*16.-8.)-1.6)))*(.4+.6*rubber.b);
    n=normalize(n+vec3f(small.r-.5,.0,small.b-.5)*.394);
    a*=.227+small.r*.549+grain.r*.397+rubber.g*.261+.34*w.b-.17*path;
    r=.571+.151*grain.g-.109*path;
 }
 if(tag==45.){
    let st=p.xy*.12+p.zy*.17;
    let branch=tex(st);
    let leaf=tex(st*.26);
    let sparkle=tex(st*4.68);
    a*=pow(.41+.39*branch.b+.618*leaf.g+.382*sparkle.r,2.);
    n=normalize(n+vec3f(branch.r-.5,leaf.b-.5,sparkle.r-.5)*.87);
    radiance+=vec3f(.041,.032,.006)*max(0.,dot(n,-sun))*(.31+branch.g);
 }
 if(tag==46.){
    // A silicon wafer with independent diffraction orders, stepped dies and masked scribe lanes.
    let st=q.xz;
    let eye=normalize(v);
    let wave=3.14*(dot(eye,vec3f(.499,.17,.415))+.184*st.x+.71*st.y);
    let rings=length(st);
    let chip=st*vec2f(11.,9.);
    let key=floor(chip+.5);
    let u=abs(fract(chip+.5)-.5);
    let size=max(u.x,u.y);
    let inside=1.-smoothstep(.962,.987,rings);
    let lane=1.-smoothstep(.463,.49,size);
    let lanes=step(.437,size)-step(.447,size);
    let trace=abs(fract(chip*vec2f(5.,6.)+.22)-.5);
    let bar=1.-smoothstep(.387,.493,max(trace.x,trace.y));
    let bank=abs(fract(chip*vec2f(24.,67.)+.7)-.5);
    let fin=1.-step(.32,max(bank.x,bank.y));
    let phase=wave+.074*h2(key)+.069*sin(key.y+key.x)+.051*s2(rings);
    let orient=normalize(v+vec3f(.001,-.017,.02));
    let ro=reflect(-orient,n);
    let sw=vec2f(ro.x+.4*ro.z,ro.z-.37*ro.x);
    let halo=pow(.5+.5*cos(vec3f(1.,1.24,1.51)*phase*2.+vec3f(.28,2.911,4.717)),vec3f(2.));
    let edge=s2(.5+.5*cos(phase*1.396+1.566));
    let iridescence=vec3f(.0097,.021,.081)+halo*vec3f(.137,.133,.411)
                  +vec3f(.38,.178,.017)*edge*edge;
    let froth=.286+.37*bar+.238*fin+.369*h2(floor(chip*vec2f(7.,3.)));
    let solder=vec3f(.833,.597,.22)*(.48+.21*h2(key));
    let glow=exp(-19.*abs(sw.x+.128))+.66*exp(-16.*abs(sw.y-.1));
    let energy=(.527+.47*sin(phase+.487))*1.466;
    let raw=mix(vec3f(.011,.026,.076),iridescence*froth,lane*inside);
    let wafer=mix(raw,solder,(1.-lane)*.186+lanes*.62);
    let hit=abs(p.x-.196);
    let laser=exp(-91.*hit)+.17*exp(-16.*hit);
    let on=c.aux[1].y;
    let lit=vec3f(.216,.331,1.)*on*(1.71+2.7*bar)*laser;
    let north=step(.966,rings)*(1.-step(.976,rings));
    a=wafer;
    radiance+=wafer*(.197+.914*energy+.314*glow)+vec3f(.71,.436,.115)*north+lit;
    r=.211;m=.51;
 }
 if(tag==47.){
    let st=q.xz;
    let phase=prm.x;
    let x=length(p.xz)*.741+phase;
    let t=c.aux[1].x-x;
    let ahead=smoothstep(-.097,.064,t);
    let kick=exp(-abs(t)*12.7);
    let ray=pow(max(.0,sin(19.*t)),12.)*ahead;
    let micro=tex(p.xz*4.771);
    let ember=mix(vec3f(1.,.317,.029),vec3f(.074,.36,1.74),step(.827,prm.y));
    radiance+=ember*(kick*3.13+ray*.776+ahead*.419)*(.54+micro.g);
    a*=.831+micro.g*.316;
 }
 if(tag==48.){
    let s0=q.xz*.5+.5;
    let st=s0*vec2f(9.,7.);
    let u=abs(fract(st)-.5);
    let block=1.-smoothstep(.44,.49,max(u.x,u.y));
    let trace=fract(st*vec2f(18.,47.));
    let cell=step(.146,trace.y)*step(.31,trace.x);
    let silicon=h2(floor(st));
    let chip=mix(vec3f(.077,.13,.21),vec3f(.457,.237,.11),step(.629,silicon));
    let impact=c.aux[1].x-length(p.xz)*.6;
    let pulse=exp(-abs(impact)*2.1);
    a=mix(vec3f(.063,.081,.141),chip,(.471+.527*cell)*block);
    radiance+=a*(.311+1.341*pulse)*(.3+.81*silicon)+vec3f(.6,.32,.067)*cell*(1.-block);
    r=.149;
 }
 if(tag==54.||tag==55.){
    // Re-entry surface. Fibrous tile variation and individual joints diminish below a pixel.
    let black=tag==54.;
    let st=uv*mo.xy;
    let ij=vec2f(st.x+.5*floor(st.y),st.y);
    let at=fract(ij)-.5;
    let span=max(fwidth(st).x,fwidth(st).y);
    let distance=max(abs(at.x),abs(at.y));
    let seam=1.-smoothstep(.451,.508,distance);
    let mask=1.-smoothstep(.109,1.,span);
    let variation=h2(floor(ij));
    let pat=tex(st*vec2f(.11,.64));
    let reentry=tex(st*vec2f(.041,.003));
    let acc=tex(st.yx*vec2f(.051,.43));
    let coating=.731+.223*reentry.b+.107*pat.g+.117*acc.b;
    let tone=mix(.513,1.371,variation);
    a*=mix(1.,mix(1.,.643,1.-seam)*tone,mask*select(.216,.688,black))*coating;
    let edge=pow(1.-abs(dot(n,v)),4.);
    radiance+=a*(.063+.06*edge);
    r=mix(.451,.584,variation);
 }
 if(tag==56.){
    let viewRay=reflect(-v,n);
    let sky=smoothstep(-.116,.547,viewRay.y);
    let vanishing=viewRay.x/(.489+abs(viewRay.z));
    let truss=abs(fract(4.431*vanishing+.674*viewRay.y)-.5);
    let segment=(1.-smoothstep(.016,.039,truss))*smoothstep(-.16,.33,viewRay.y);
    let film=tex(viewRay.xy*.841);
    let room=mix(vec3f(.013,.031,.067),vec3f(.154,.33,.557),sky)+
             vec3f(.148,.317,.563)*segment+vec3f(1.,.411,.103)*exp(-s2((viewRay.y-.181)/.048));
    let outer=mix(vec3f(.005,.011,.036),vec3f(.12,.374,.694),1.-smoothstep(.045,.127,viewRay.y));
    radiance+=mix(room,outer,prm.x)*(.172+.19*film.g);
    m=.643;r=.129;
 }
 if(tag==57.){
    let phase=c.aux[1].y;
    let inside=1.-smoothstep(10.,31.,abs(p.z));
    let path=tex(p.xz*.19);
    let st=p.xz*vec2f(.033,.147);
    let rough=tex(st);
    let joints=abs(fract(p.xz*.236+.33)-.5);
    let seam=1.-smoothstep(.492,.501,max(joints.x,joints.y));
    let back=exp(-s2((p.x+.083)/8.71));
    let light=exp(-s2((p.z-12.117)/16.73));
    let image=vec3f(.417,.196,.084)*back*light*phase;
    let line=vec3f(.013,.037,.089)*inside*back;
    a*=.413+(.57*path.g+.364*rough.g)*seam;
    n=normalize(n+vec3f(rough.r-.5,.0,path.r-.5)*.167);
    radiance+=(image+line)*(.411+.767*path.g);
    let mainGap=length(max(abs(p.xz)-vec2f(3.66,5.44),vec2f(0.)));
    let soft=smoothstep(.0,4.76,mainGap);
    let tyre1=length(vec2f(abs(p.x)-3.487,p.z+2.764)*vec2f(.77,1.473));
    let tyre2=length(vec2f(p.x,p.z-6.473)*vec2f(1.377,2.817));
    ao*=mix(.116,.87,smoothstep(.07,.867,min(tyre1,tyre2)))*(.61+.39*soft);
    n=normalize(n);
 }
 if(tag==58.){
    emission*=mix(c.aux[1].y,c.aux[1].z,prm.x);
 }
 if(tag==59.){
    // Smoked curved front plate. Reflections follow the camera, the status filament is
    // fixed to the scan rail behind the cover.
    let re=reflect(-v,n);
    let st=vec2f(atan2(re.x,re.z),re.y);
    let hair=tex(st*vec2f(.076,.459));
    let pillars=abs(fract(st.x*2.731+.173)-.5);
    let loft=step(.16,st.y)*(1.-smoothstep(.007,.03,abs(fract(st.y*6.11+sin(st.x))-.5)));
    let sun=exp(-s2((st.x+.7+st.y*.26)/.147)-s2((st.y-.1)/.666));
    let side=exp(-s2((abs(st.x)-1.342-.114*st.y)/.26));
    let stripe=(1.-smoothstep(.019,.059,pillars))*.173*side;
    let hall=vec3f(.041,.136,.283)*(.04+.084*loft+1.14*sun+side+stripe*4.74);
    let energy=c.aux[1].y;let stop=c.aux[1].z;let on=c.aux[1].x;
    let x=2.*(uv.x-.5);let y=uv.y*2.-1.;
    let rail=abs(y-.014+.171*x*x-.073*smoothstep(.531,.792,abs(x)));
    let taper=1.-smoothstep(.571,.89,abs(x));
    let line=1.-smoothstep(.024,.111,rail);
    let electrical=.673+.327*sin(283.*x);
    let moving=exp(-s2((x-.59*sin(c.eye.w*6.3))/.279));
    let vivid=vec3f(.016,.497,1.67)*(1.+moving*1.831)*energy + vec3f(2.17,.111,.007)*stop;
    let lit=electrical*line*2.36+.721*exp(-rail*9.);
    let reticle=1.-smoothstep(.014,.028,abs(abs(x)-.73));
    let hbar=1.-smoothstep(.111,.241,abs(y));
    let lid=1.-smoothstep(.81,.978,abs(y));
    let edge=.117*exp(-s2((abs(y)-.893)*27.));
    let light=vivid*taper*(lit+edge+reticle*hbar*.58)*on;
    let grain=tex(uv*vec2f(2.47,1.37));
    a=vec3f(.004,.012,.021)*(.66+grain.g*.387);
    radiance+=hall*(.28+hair.r)*lid+light;
    m=.321;r=.127;
 }
 if(tag==60.){
    let phase=c.aux[1];
    let light=phase.x*(vec3f(.049,.74,2.13)*phase.y+vec3f(3.21,.273,.011)*phase.z);
    radiance+=light*prm.x;
    a*=.11;
 }
 if(tag==61.){
    let x=uv.x*mo.x+mo.z;
    let wave=.5+.5*cos(.637*x+3.46*mo.y-13.441*c.eye.w);
    let sparkle=pow(wave,17.);
    let trail=.17+3.1*sparkle+.31*wave;
    let light=mix(vec3f(.048,.64,1.89),vec3f(2.77,.916,.037),step(.71,mo.y));
    let power=c.aux[1].x*c.aux[1].y;
    radiance+=light*trail*power*prm.x;
    a*=.416;
 }
 if(tag==62.){
    let bronze=survey(spatial*.391,normalize(s.n),basis,4);
    let touch=survey(spatial*2.761+vec3f(.653,.947,.51),s.n,basis,5);
    let mark=survey(spatial*.27+vec3f(.611,.271,.05),s.n,basis,1);
    let flecks=survey(spatial*1.17,s.n,basis,2);
    let pat=survey(spatial*.097,s.n,basis,0);
    let smoothStone=survey(spatial*3.436,s.n,basis,14);
    let grade=bronze.z*.611+.316*touch.z+.441*(ao-.776)+.213*pat.z+.017;
    let wax=smoothstep(-.17,.071,grade);
    let edge=smoothstep(.789,1.,ao);
    let cavity=1.-smoothstep(.243,.846,ao);
    let corrosion=mix(vec3f(.0047,.0081,.0113),vec3f(.029,.087,.067),.411+.463*wax);
    let yellow=mix(vec3f(.131,.047,.015),vec3f(.667,.346,.096),.316+.411*edge+mark.z*.717);
    let crust=mix(corrosion,yellow,wax);
    let metal=crust*(.822+.41*bronze.z+.173*flecks.z+.427*touch.z);
    let marble=mix(vec3f(.141,.096,.073),vec3f(.683,.569,.437),smoothstep(-.482,.136,pat.z+.117));
    let stone=marble*clamp(.827+mark.z*.59+flecks.z*.404+.436*smoothStone.z,.411,1.533);
    let helm=smoothstep(1.047,1.106,p.y-.26*p.x+.087*p.z);
    let pigment=select(0.,1.,prm.x>.5);
    let pale=select(pigment,1.-helm,prm.x==2.);
    let fracture=1.-smoothstep(-.399,-.31,mark.z+.077*flecks.z);
    a=mix(metal,stone,pale)*(.96-.64*cavity);
    a=mix(a,vec3f(.63,.317,.057),fracture*.647);
    m=mix(.537+.434*wax,.043,pale)+.26*fracture;
    r=clamp(mix(.601-.281*wax,.637,pale)+.31*touch.g+.21*mark.g-.057*edge,.213,.824);
    let relief=mark.d*.173+flecks.d*.171+touch.d*.217+smoothStone.d*.143+bronze.d*(1.-pale)*.214;
    n=normalize(n+relief*.937);
    ao*=.391+.71*smoothstep(.091,.961,ao);
    radiance+=vec3f(.129,.057,.017)*(.176+edge)*fracture;
 }
 if(tag==63.){
    let st=q.xy-vec2f(.003,.008);
    let r0=length(st);
    let a0=atan2(st.x,st.y);
    let iris=1.-smoothstep(.061,.069,r0);
    let groove=exp(-s2((r0-.067)/.00317));
    let pupil=1.-smoothstep(.017,.027,r0);
    let line=pow(.5+.5*cos(a0*45.+sin(a0*77.+r0*133.)),4.);
    let veins=tex(st*8.351);
    let lapis=mix(vec3f(.019,.051,.056),vec3f(.046,.137,.157),line*.67+.38*veins.r);
    let adjust=select(.0,1.,prm.x>=1.);
    let ivory=mix(vec3f(.249,.176,.107),vec3f(.578,.481,.337),adjust);
    a=mix(ivory,lapis,iris*mix(1.,.51,adjust));
    a=mix(a,vec3f(.011,.009,.007),pupil*mix(1.,.619,adjust));
    a*=.673+.291*veins.b+.148*veins.g;
    a=mix(a,vec3f(.046,.032,.016),groove);
    let aged=vec3f(.282,.146,.039)*(.86+.34*veins.r+.52*veins.b);
    a=mix(a,aged,.487*(1.-adjust));
    n=normalize(n+vec3f(veins.b-.5,.0,veins.g-.5)*.117);
    r=mix(.474,.323,iris);
    m=mix(.731,.69,iris)*(1.-adjust*.717);
 }
 // SCENE_MATERIALS
