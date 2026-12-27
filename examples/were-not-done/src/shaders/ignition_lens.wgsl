// ATLAS_IN_LIGHT
// Exhaust radiance is integrated in the moving frame of each exit plane.
// Pad steam moves in the fixed frame of the trench. Positive jet Y is down.
const IGN_LO=vec3f(-121.875,-3.75,-71.25);
const IGN_HI=vec3f(148.125,116.25,63.75);
const IGN_DX=1.875;
const IGN_EPOCH=146.30;
const IGN_FRAME=.081;
fn ignNoise(p:vec3f)->vec4f {return vapour(p)-.5;}
fn ignRead(tile:i32,uv:vec2f)->vec4f {
    let xy=vec2f(f32(tile%56)*144.,f32(tile/56)*64.);
    return textureSampleLevel(atlas,linearAtlas,(xy+uv)/8192.,0.);
}
// Four octaves of curl-distorted lobes use the remaining atlas rows.
fn ignCell(tile:i32,uv:vec2f)->vec4f {
    return ignRead(7128+tile/2,uv+vec2f(64.*f32(tile%2),.0));
}
fn ignLobes(st:vec3f)->vec4f {
    let point=fract(st)*60.;
    let uv=point.xy+2.;
    let z=point.z-.5;
    let a=(i32(floor(z))+60)%60;
    return mix(ignCell(a,uv),ignCell((a+1)%60,uv),fract(z))-.5;
}
fn ignVoxel(coord:vec3f,slot:i32)->vec4f {
    let st=clamp(coord,vec3f(.5),vec3f(143.5,63.5,71.5));
    let z=st.z-.5;
    let j=min(70,i32(floor(z)));
    let q=slot*81+j;
    return mix(ignRead(q,st.xy),ignRead(q+1,st.xy),z-f32(j));
}
fn ignCoarse(slot:i32,i:i32,uv:vec2f)->vec4f {
    let j=i%4;
    let shift=vec2f(f32(j%2)*72.,f32(j/2)*32.);
    return ignRead(slot*81+72+i/4,uv+shift);
}
fn ignWind(coord:vec3f,slot:i32)->vec4f {
    let st=clamp(coord*.5,vec3f(.5),vec3f(71.5,31.5,35.5));
    let z=st.z-.5;
    let i=min(34,i32(floor(z)));
    return mix(ignCoarse(slot,i,st.xy),ignCoarse(slot,i+1,st.xy),z-f32(i));
}
struct IgnFrame {
    clock:f32,slot:i32,alpha:f32,space:f32,
    rpm:f32,solid:f32,impulse:f32,
    vent:f32,deluge:f32,scatter:f32,
}
fn ignClock(rd:vec3f)->IgnFrame {
    let t=c.eye.w;
    let q=clamp((t-IGN_EPOCH)/IGN_FRAME,0.,87.);
    let i=min(86,i32(floor(q)));
    let space=smoothstep(.0,83.,-c.aux[2].w);
    let main=c.aux[0].w;
    let solid=c.aux[1].w;
    let pulse=.937+.043*sin(86.7*t)+.028*sin(142.8*t)+.032*sin(211.8*t);
    let fire=(main*.23+solid*.77)*pulse;
    let vent=1.-smoothstep(148.66,149.41,t);
    let wet=smoothstep(146.03,146.52,t)*(1.-smoothstep(149.88,151.32,t));
    let mu=sat(dot(rd,c.sun.xyz));
    let silver=.69*pow(mu,7.)+1.23*pow(mu,59.);
    return IgnFrame(t-146.,i,q-f32(i),space,main,solid,fire,vent,wet,silver);
}
fn ignVapor(p:vec3f,frame:IgnFrame)->vec4f {
    let st=(p-IGN_LO)/IGN_DX;
    let v0=ignWind(st,frame.slot);
    let v1=ignWind(st,frame.slot+1);
    let potential=max(v0.a,v1.a);
    if(potential<.005){return vec4f(0.);}
    let zenith=1.-sat((mix(v0.a,v1.a,frame.alpha)-.04)/.96);
    let velocity=(mix(v0.xyz,v1.xyz,frame.alpha)-.5)*192.;
    let flow=st-velocity*(IGN_FRAME*frame.alpha/IGN_DX);
    let age=frame.clock;
    let phase=fract(.901*age);
    let second=fract(phase+.5);
    let w=abs(phase*2.-1.);
    let drift=velocity*.189+vec3f(.17,.61,.09);
    // Two overlapping advection windows remove the reset in the fine eddies.
    let plume=p-vec3f(.72*age,.41*age,-.163*age);
    let a=ignNoise((plume-(phase-.5)*drift)*.0141);
    let b=ignNoise((plume-(second-.5)*drift)*.0141+.317);
    let gust=mix(a,b,w);
    let body=ignNoise((p-velocity*.032-vec3f(.28,1.31,-.27)*age)*.0057);
    let q=p+gust.rgb*2.67+body.rgb*1.41;
    let fine=mix(ignNoise((q-(phase-.5)*drift)*.0417),
                 ignNoise((q-(second-.5)*drift)*.0417+.31),w);
    let fractal=ignNoise(q*.109+fine.zyx*.21-vec3f(.12,.19,.078)*age);
    let amount=smoothstep(.0,9.,p.y)*(.63+.77*smoothstep(6.,37.,abs(p.x)));
    let warp=(body.xyz*1.36+gust.xyz*2.31+fine.rgb*1.18+fractal.rgb*.46)*amount;
    let u=ignVoxel(flow+warp,frame.slot);
    let v=ignVoxel(flow+warp+velocity*(IGN_FRAME/IGN_DX),frame.slot+1);
    let gas=mix(u,v,frame.alpha);
    let edge=min((p-IGN_LO)/(IGN_HI-IGN_LO),(IGN_HI-p)/(IGN_HI-IGN_LO));
    let taper=smoothstep(.003,.101,min(edge.x,min(edge.z,2.4*edge.y)));
    let cells=q+fine.yzx*.72;
    let k0=(cells-(phase-.5)*drift*1.52)*.0268;
    let k1=(cells-(second-.5)*drift*1.52)*.0268+.317;
    let lobe=mix(ignLobes(k0),ignLobes(k1),w);
    // Constant RMS across the two overlapping transport windows.
    let rms=.781*inverseSqrt(s2(w)+s2(1.-w));
    let weight=vec4f(.676,.314,.179,.093)*(.58+.42*frame.solid)*rms;
    let structure=dot(lobe,weight);
    let rough=.193*gust.w+.134*fine.a+.101*fractal.x-.059*body.a+structure;
    let burn=smoothstep(.7,1.3,frame.clock);
    let loss=.141+.057*burn;
    let d=max(.0,gas.x+(rough-loss)*smoothstep(.0,.143,gas.x));
    let ragged=.51+.59*smoothstep(-.21,.21,gas.x+fine.g-.22);
    let mass=s2(d)*2.*smoothstep(.014,.109+.063*burn,gas.x)*ragged*taper;
    if(mass<.00031){return vec4f(0.);}
    // A second, short visibility step resolves the backlit lip of each
    // convective roll beyond the resolution of the baked optical depth.
    let toSun=c.sun.xyz*.74;
    let grad=p+c.sun.xyz*1.387;
    let fineSun=mix(ignNoise((grad+gust.rgb*2.67+body.rgb*1.41-(phase-.5)*drift)*.0417),
                    ignNoise((grad+gust.rgb*2.67+body.rgb*1.41-(second-.5)*drift)*.0417+.31),w);
    let sampleSun=flow+warp+toSun+(fineSun.rgb-fine.rgb)*amount*1.18;
    let sf=mix(ignVoxel(sampleSun,frame.slot),
               ignVoxel(sampleSun+velocity*(IGN_FRAME/IGN_DX),frame.slot+1),frame.alpha);
    let up=c.sun.xyz*.03719;
    let sunCells=mix(ignLobes(k0+up),ignLobes(k1+up),w);
    let adj=dot(sunCells-lobe,weight);
    let lift=vec3f(.0,.032,.0);
    let skyCells=mix(ignLobes(k0+lift),ignLobes(k1+lift),w);
    let litTop=smoothstep(.013,.19,dot(lobe-skyCells,weight)+.091*fine.a);
    let beyond=max(.0,sf.x+(rough+adj+.143*(fineSun.a-fine.a)-loss)*smoothstep(.0,.143,sf.x));
    let brink=smoothstep(-.068,.173,d-beyond+.056*(fractal.b-fractal.a));
    let micro=exp(-beyond*beyond*7.9);
    let shadow=sat(mix(gas.g,sf.g,.23)+.069*gust.b-.037*fine.x);
    let daylight=shadow*shadow*(.16+.86*micro)*(.38+1.317*brink);
    let soot=gas.a;
    let cool=vec3f(.066,.081,.099)+.173*c.sky.rgb;
    let sun=c.key.rgb*(.239*daylight+.036*shadow)*(.86+1.52*frame.scatter);
    let blue=cool*(.127+.39*shadow+.191*micro+.274*brink+.38*zenith)*(.31+1.01*zenith);
    let skylight=vec3f(.166,.174,.198)*(.181+.916*zenith)*litTop*(.21+.53*burn);
    let bounce=vec3f(.237,.137,.071)*s2(zenith)*(.52+.82*brink)*(.58+.42*micro);
    let opacity=mix(vec3f(.943,.969,1.),vec3f(.372,.273,.197),soot);
    let rocket=c.aux[0].xyz;
    let throat=rocket.y-p.y;
    let r2=dot(p.xz,p.xz)+s2(max(.0,-throat));
    let shaft=frame.impulse*(.29+2.79*frame.solid)*(1.-smoothstep(19.,69.,throat))/(1.+r2*.0087);
    let exit=length(vec3f(abs(p.x)-29.,p.y-5.,p.z));
    let trench=(.123*frame.rpm+1.63*frame.solid)*(1.-smoothstep(9.,81.,c.aux[2].w))/(1.+.0063*exit*exit);
    let flame=(shaft+trench)*c.aux[3].y*gas.b*(.61+gust.x*.21+.21*daylight);
    let hot=vec3f(1.43,.488,.083)*flame;
    let haze=1.-exp(-.009*max(.0,length(c.eye.xyz-p)-69.));
    let high=smoothstep(22.,59.,p.y)*(1.-smoothstep(15.,27.,abs(p.x)))*frame.solid;
    let upscatter=vec3f(.249,.266,.282)*high*(.133+.49*zenith+.28*shadow+.571*brink+.31*micro);
    let smoke=mix((sun+blue+bounce)*opacity+skylight+hot+upscatter,c.fog.rgb,.111*haze);
    let extinction=(1.09+3.46*smoothstep(7.,23.,abs(p.x))+3.91*frame.solid)*mass*c.aux[3].z;
    return vec4f(smoke*extinction,extinction);
}
fn ignVent(p:vec3f,point:vec3f,axis:vec3f,flow:f32,clock:f32)->f32 {
    let v=p-point;
    let x=dot(v,axis);
    if(x<-.03 || x>8.3){return .0;}
    let noise=ignNoise(v*.043-axis*(clock*.597));
    let detail=ignNoise(v*.179-axis*(clock*2.071)+.38*noise.bgr);
    let r=.143+.214*x;
    let offset=(v-axis*x)/r+.52*noise.rgb+.21*detail.rgb;
    let envelope=1.-smoothstep(.03,1.+noise.w+.31*detail.w,length(offset));
    return flow*envelope*(1.-smoothstep(2.4,8.3,x))*(1.68+.72*detail.r)/(1.+x*.19);
}
fn ignCold(p:vec3f,f:IgnFrame)->vec4f {
    if(f.vent<.001 || abs(p.z)>6.7 || abs(p.x)>12.5 || p.y<17.){return vec4f(.0);}
    let a=ignVent(p,vec3f(-2.72,57.43,-.11),normalize(vec3f(-.83,-.359,.463)),f.vent,f.clock);
    let b=ignVent(p,vec3f(2.72,34.98,-.38),normalize(vec3f(.942,-.131,.27)),f.vent,f.clock);
    let cold=(a+b)*c.aux[3].z;
    let edge=.11+.29*f.scatter;
    let color=c.sky.rgb*.53+c.key.rgb*edge;
    return vec4f(color*cold,cold);
}
fn ignWater(p:vec3f,f:IgnFrame)->vec4f {
    if(f.deluge<=.0 || p.y>13.41 || p.y<3.1){return vec4f(.0);}
    let y=13.41-p.y;
    let r=7.21-y*1.012+.033*y*y;
    let side=length(p.xz)-r;
    let width=.051+.108*y;
    if(abs(side)>2.24*width){return vec4f(.0);}
    let angle=atan2(p.x,p.z);
    let spray=ignNoise((p+vec3f(.0,12.41*f.clock,.0))*.138);
    let stripe=(fract(angle*20./TAU+.5)-.5)*r*.314159;
    let flowDir=normalize(vec3f(p.x/max(.12,r),1.-.044*y,p.z/max(.12,r)));
    let q=p+flowDir*(f.clock*14.19);
    let streams=ignNoise(vec3f(stripe,side,y-15.73*f.clock)*vec3f(.521,.621,.031)+.063*spray.zyx);
    let mist=ignNoise(q*.553+.149*streams.zxy);
    let plume=length(vec2f(side,abs(stripe)*.754)+(spray.xy+.48*streams.wz)*width);
    let d=(1.-smoothstep(.0,1.67*width,plume))*(1.-smoothstep(3.,10.,y));
    let density=clamp(.918+1.31*streams.b+.82*spray.a+.69*mist.w,.033,1.93);
    let flow=f.deluge*d*density*c.aux[3].z;
    let froth=pow(sat(.47+1.12*mist.g+.91*streams.a),3.);
    let liquid=vec3f(.109,.169,.241)+(.092+.381*froth)*vec3f(.716,.884,1.)+f.impulse*vec3f(1.33,.722,.261);
    return vec4f(liquid*flow,flow);
}

// The hydrogen core has a relatively clear sheath and a shock-cell train.
// Aluminum-rich booster exhaust is hotter in the visible bands and optically
// thick. The two profiles expand at different rates as ambient pressure falls.
fn ignHydrogen(q:vec3f,f:IgnFrame)->vec4f {
    let y=q.y;
    let s=max(.0,y);
    let time=f.clock-.657;
    let air=f.space;
    let limit=(37.+47.*air)*(.28+.72*f.rpm);
    if(f.rpm<.0001 || y<-.92 || s>limit || time*108.+.1<s){return vec4f(0.);}
    let rho=length(q.xz);
    let scale=1.154+s*(.036+.231*air);
    if(rho>scale*2.41){return vec4f(.0);}
    let igniter=1.-smoothstep(.218,.586,time);
    let pressure=.2+.8*pow(f.rpm,.541);
    let sea=c.fx.w==445.;
    let phase=s*.263/(1.+.037*s)+.019*sin(39.71*time-.63*s)+.006*sin(91.*time+.11*s);
    let wave=select(s*.316/(1.+(.048+.056*air)*s)+.0117*sin(38.1*time),phase,sea)*TAU;
    let mach=(1.-.84*air)*exp(-s*.083);
    let neck=1.-select(.129,.058,sea)*sin(wave)*mach;
    let width=max(.021,scale*pressure*neck+min(.0,y)*.21);
    let p=vec3f(q.x/width,s/(1.+.037*s),q.z/width);
    let q0=ignNoise(p*vec3f(.041,.009,.041)-vec3f(.0,.53*time,.0));
    let q1=ignNoise(p*vec3f(.113,.023,.113)-vec3f(.0,1.64*time,.0)+q0.rgb*.042);
    let q2=ignNoise(p*vec3f(.471,.092,.471)-vec3f(.0,4.35*time,.0)+q1.gbr*.082);
    let q3=ignNoise(p*vec3f(.804,.174,.804)-vec3f(.0,6.17*time,.0)+q2.brg*.136);
    let onset=smoothstep(.0,.278,s);
    let edge=onset*(.52+.731*smoothstep(.0,13.,s)+igniter*1.41);
    let curl=(q0.r*.36+q1.b*.297+q2.w*.139+q3.a*.124)*edge;
    let k=rho/width+curl;
    let veil=(1.-smoothstep(.76,1.02+.14*onset,k))*smoothstep(-.92,-.22,y);
    let ring=exp(-s2((k-.84)/.127));
    let front=smoothstep(s-.4,s+.61,time*108.);
    let cell=abs(fract(wave/TAU+.137)-.5)*1.83;
    let shocks=exp(-s2((cell-k)/.115))+.67*exp(-s2((cell+k)/.176));
    let tail=smoothstep(.0,limit,s);
    let decay=(1.-tail)*exp(-s*(.071+.073*air));
    let turbulence=clamp(.879+(.87*q0.g+.71*q1.r+.89*q2.b+.633*q3.g)*(onset+.82),.017,2.13);
    let depth=veil*front*f.rpm;
    let clear=depth*decay*turbulence;
    let cooled=mix(vec3f(.091,.292,1.33),vec3f(1.13,.774,.518),smoothstep(.18,5.7,s)*(1.-.86*air));
    let transition=4.*igniter*(1.-igniter);
    let gas=mix(cooled,vec3f(1.43,.724,.179),igniter)+vec3f(.013,.39,.061)*transition;
    let pulse=.953+.049*sin(91.*time)+.038*sin(119.3*time+1.6*s);
    let streak=pow(sat(.413+.61*q2.r+.73*q3.w+.81*q1.g),2.);
    let continuum=gas*(.082+(.118+.93*streak)*ring+mach*(1.79*shocks+.05*cos(wave)));
    let cyan=vec3f(.17,.685,1.72)*(.14+ring*(.217+.91*streak))*exp(-1.5*s)*(1.-.97*igniter);
    let outer=1.-smoothstep(.05,.42+edge*.51,abs(k-1.11)+q1.g*.36);
    let after=outer*front*onset*decay*(.24+.85*q2.b+.31*q0.r);
    let mantle=mix(vec3f(.438,.109,.013),vec3f(.078,.132,.423),air)*max(.0,after)*f.rpm*(.62+2.17*igniter);
    let tongues=pow(sat(.426+q0.g+.7*q1.r+.84*q2.w+.711*q3.b),2.);
    let flare=vec3f(3.21,.842,.093)*igniter*(.17+2.87*tongues)+vec3f(.61,.791,.321)*transition*(.27+1.93*tongues);
    // Close to the deck, the hydrogen exhaust has an unbroken white-blue
    // potential core. Oblique shocks modulate it without cancelling it.
    // The mixing layer entrains the air around that core in long filaments.
    var source=(continuum+cyan+flare)*clear*(1.01+.31*air)*pulse;
    if(sea){
        let core=exp(-s2(k/.684));
        let plume=vec3f(.173,.527,1.53);
        let fade=smoothstep(1.43,8.77,s);
        let stream=mix(plume,vec3f(1.02,.512,.417),fade);
        let funnel=exp(-s2((k-.721)/.281))*(1.-fade*.43);
        let curlRate=sin(5.11*s-82.1*time+.71*q2.r);
        let thread=pow(sat(.41+1.34*q1.b+1.587*q2.g+1.313*q3.r+curlRate*.091),3.19);
        let flux=clamp(.954+q0.g*.451+q1.b*.713+q2.w*1.14+q3.g*.473,.217,1.793);
        let fluid=(.067+.213*core+.114*funnel+.49*mach*shocks)*flux;
        let jet=stream*(fluid+(.071+thread*3.47)*ring+.914*thread*funnel);
        let axial=vec3f(.214,.741,1.91)*(.331+.111*curlRate+.141*q0.g)*core*exp(-s*.793);
        let main=(jet+axial)*depth*decay;
        let hotFilm=vec3f(.061,.227,.617)*max(.0,after)*thread*(1.-fade);
        source=mix((main+hotFilm+cyan*.77*clear)*pulse,source,igniter);
    }
    let deep=(.072+.151*igniter)*depth*decay;
    return vec4f(source+mantle,deep);
}
fn ignSolid(q:vec3f,f:IgnFrame)->vec4f {
    let s=max(.0,q.y);
    let age=f.clock-2.867;
    let lag=s/283.;
    let flow=smoothstep(.0,.168,age-lag)*(1.-smoothstep(8.177,8.501,f.clock-lag));
    let span=65.+52.*f.space;
    if(flow<.0001 || q.y<-.63 || s>span){return vec4f(.0);}
    let a=abs(q.xz);
    let local=a-3.144;
    let radius=.846+s*(.064+.146*f.space);
    let width=radius*(.37+.63*sqrt(flow));
    let r=length(local)/max(.001,width);
    if(r>2.54 && s<14.){return vec4f(.0);}
    let raw=vec3f(q.x+.011*s,s-age*123.,q.z-.006*s);
    let st=vec3f(q.x/max(.91,radius),s-age*86.35,q.z/max(.91,radius));
    let billow=ignNoise(raw*vec3f(.025,.0031,.025));
    let plume=ignNoise(st*vec3f(.071,.011,.071)+billow.brg*.074);
    let filament=ignNoise(st*vec3f(.244,.027,.244)+plume.rgb*.071);
    let k=smoothstep(.0,5.6,s);
    let rot=(.67*billow.g+.63*plume.a+.36*filament.b)*(.06+1.13*k);
    let radial=mix(r,length(q.xz)/(width+3.46),smoothstep(22.,59.,s));
    let shape=radial+rot+.09*sin(s*1.17-.021*age)*exp(-s*.051);
    let density=(1.-smoothstep(.71,1.18,shape))*smoothstep(-.61,-.12,q.y);
    let light=sat(.71+.84*plume.r+.61*filament.w+.68*billow.b);
    let u=s/span;
    let end=smoothstep(.338,1.,u+.27*plume.g+.33*billow.g);
    let luminance=flow*(1.-end)*exp(-s*(.032+.046*f.space));
    let white=vec3f(1.,.824,.648);
    let amber=vec3f(1.,.291,.029);
    let edge=smoothstep(.19,1.14,shape+.71*u+.37*(.54-light));
    let core=mix(white,amber,edge);
    let jet=core*density*(.837+3.46*light)*(1.+.71*exp(-s*.61));
    let band=(1.-smoothstep(.51,1.41,abs(shape-1.03)*2.29))*k;
    let outer=band*pow(sat(.56+plume.r+filament.a+.371*billow.g),2.);
    let plumeLight=vec3f(1.06,.217,.024)*outer;
    let depth=flow*density*.416*(1.-end)/(1.+.038*s);
    let tip=(1.-smoothstep(.0,.39,abs(q.y)))*exp(-s2((shape-.907)/.086));
    return vec4f((jet+plumeLight+vec3f(1.6,.7,.14)*tip)*luminance,depth);
}
fn ignChannel(p:vec3f,f:IgnFrame)->vec4f {
    if(p.y>14.1 || abs(p.z)>8.4 || abs(p.x)>44. || f.rpm<.001){return vec4f(0.);}
    let x=abs(p.x);
    let delay=x*.0118;
    let age=f.clock-delay;
    let main=smoothstep(.657,1.01,age);
    let solid=smoothstep(2.867,3.012,age);
    let fall=1.-smoothstep(6.7,99.,c.aux[2].w);
    if(main*fall<.0003){return vec4f(0.);}
    let lane=vec3f(x+f.clock*(-51.),p.y,p.z);
    let n=ignNoise(lane*vec3f(.007,.036,.036));
    let burst=ignNoise(lane*vec3f(.021,.071,.071)+n.rba*.113);
    let h=2.15+.032*x+.047*s2(max(.0,x-23.));
    let r=length((p.yz-vec2f(h+n.r*1.41,.63*n.a))*vec2f(.96,.757));
    let radius=(1.61+solid*2.15)*(1.-.011*x);
    let width=r/max(.1,radius)+.83*n.x+.54*burst.z;
    let cut=1.-smoothstep(.61,1.32,width);
    let atten=exp(-x*mix(.17,.067,solid))*(1.-smoothstep(29.,41.,x));
    let flame=cut*atten*fall*(.249*main+4.57*solid)*(.89+.72*burst.r);
    return vec4f(vec3f(1.,.358,.058)*flame,.092*cut*solid*fall);
}
fn ignTrail(p:vec3f,f:IgnFrame)->vec4f {
    let h=p.y;
    let space=f.space;
    let activeTime=f.clock-h/283.;
    if(h<9. || activeTime>8.63){return vec4f(.0);}
    let axis=vec3f(p.x,h-f.clock*168.,p.z);
    let a=ignNoise(axis*vec3f(.0039,.00131,.0039));
    let b=ignNoise(axis*vec3f(.0167,.00386,.0167)+.09*a.brg);
    let rise=smoothstep(8.,64.,h);
    let width=4.23+h*(.081+.163*space);
    let r=length(p.xz)/width;
    let core=r+.46*a.b+.34*b.g;
    let flame=(1.-smoothstep(8.12,8.61,activeTime));
    let outside=max(.0,1.-smoothstep(.77,1.27,core));
    let thickness=outside*flame*rise*exp(-h*.0097)*(.68+.74*b.a+.44*a.b);
    let k=thickness*.132/(.34+space);
    let radial=smoothstep(.1,.91,r);
    let ambient=vec3f(.137,.174,.26);
    let lit=ambient+c.key.rgb*(.041+.124*radial+.086*f.scatter);
    let fire=vec3f(2.94,1.14,.323)*exp(-h*.031);
    return vec4f((lit+fire)*k,k);
}

// Local fire lamps illuminate the pads and bells in the material pass.
// The volumes below replace the renderer's spherical glow around each lamp.
fn ignLampGlow(ray:vec3f,lim:f32)->vec3f {
    let first=clamp(i32(c.aux[3].x)-1,0,2);
    var out=ZERO;
    for(var j=0;j<4;j++){
        let lamp=c.lamps[2*(first+j)];
        let energy=c.lamps[2*(first+j)+1];
        if(lamp.w>.0 && energy.w>.0){
            let t=clamp(dot(lamp.xyz-c.eye.xyz,ray),0.,lim);
            let d=c.eye.xyz+ray*t-lamp.xyz;
            let dd=dot(d,d);
            let radius=lamp.w;
            out+=energy.xyz*(energy.w*radius)*exp(-t*c.fog.w)*
                 (.1/(dd+s2(radius)*1.35)+.052/(dd+s2(radius)*.06));
        }
    }
    return out;
}
fn ignDistance(q:vec3f,f:IgnFrame)->f32 {
    let s=max(.0,q.y);
    let central=length(q.xz)-(1.91+s*(.097+.441*f.space));
    let booster=length(abs(q.xz)-3.144)-(1.74+s*(.156+.342*f.space));
    let r=select(central,min(booster,central),f.clock>2.86 && f.clock<8.88);
    return max(r,-q.y-1.11);
}

// A purge lingers in the bell before ignition. The optical density decays
// downwind as the first high speed gas clears the exit plane.
fn ignPurge(q:vec3f,f:IgnFrame)->vec4f {
    let y=q.y;
    if(f.clock>1.17 || y<-.92 || y>6.07){return vec4f(0.);}
    let s=max(.0,y);
    let extinguish=1.-smoothstep(.59+s*.043,.788+s*.057,f.clock);
    if(extinguish<.001){return vec4f(.0);}
    let flutter=ignNoise(q*.067-vec3f(.01,.173,.013)*f.clock);
    let fine=ignNoise(q*.217-vec3f(.0,.623,.0)*f.clock+flutter.yzx*.13);
    let r=length((q.xz-vec2f(.049,-.003)*s*s)+(flutter.xz*.281+fine.xz*.129)*s);
    let rise=smoothstep(-.92,-.13,y);
    let radius=.913+.143*s+.186*flutter.r;
    let edge=1.-smoothstep(.061,.443+s*.073,abs(r-radius*.897));
    let core=1.-smoothstep(.29,.98,r/radius);
    let head=pow(sat(.573+.964*flutter.w+.57*fine.g),1.68);
    let d=rise*head*(.41*edge+.24*core)*extinguish*(1.-smoothstep(.0,5.84,s))*c.aux[3].z;
    let light=vec3f(.231,.309,.431)+c.key.rgb*(.033+.097*rise);
    return vec4f(light*d,d);
}

// The coarse, time-resolved optical field acts as a translucent gobo for
// direct sunlight on concrete, gantry members and vehicle skirts.
fn ignCast(pos:vec3f,n:vec3f,f:IgnFrame,rand:f32,under:vec3f)->vec3f {
    let rise=dot(c.sun.xyz,n);
    if(pos.y>49. || rise<=.001 || pos.y< -6.){return under;}
    let lit=testShade(pos+n*.153);
    if(lit<.003){return under;}
    let interval=intersectBox(pos,c.sun.xyz,IGN_LO,IGN_HI,330.);
    if(interval.y<=interval.x){return under;}
    let dt=(interval.y-interval.x)/23.;
    var column=.0;
    for(var i=0;i<23;i++){
        let step=interval.x+dt*(f32(i)+.33+.34*rand);
        let point=pos+step*c.sun.xyz;
        let s=(point-IGN_LO)/IGN_DX;
        let a=ignVoxel(s,f.slot).r;
        let b=ignVoxel(s,f.slot+1).r;
        column+=s2(max(.0,mix(a,b,f.alpha)-.019))*dt;
    }
    let occlusion=(1.-exp(-column*.91*c.aux[3].z))*lit*smoothstep(.0,.31,rise);
    let transmission=mix(vec3f(1.),vec3f(.322,.434,.591),occlusion);
    return under*transmission;
}

fn ignScene(rd:vec3f,lim:f32,rand:f32,under:vec3f,xy:vec2i)->vec3f {
    let ro=c.eye.xyz;
    let f=ignClock(rd);
    let pad=c.fx.w==445.;
    let right=c.aux[2].xyz;
    let up=c.aux[1].xyz;
    let jet=transpose(mat3x3f(right,-up,cross(right,up)));
    let origin=jet*(ro-c.aux[0].xyz);
    let axis=jet*rd;
    var cut=vec2f(0.);
    if(pad){
        let maxHeight=max(63.,c.aux[0].y+1.);
        let limXZ=vec2f(108.,46.)+smoothstep(3.,7.,f.clock)*vec2f(41.,24.);
        cut=intersectBox(ro,rd,max(IGN_LO,vec3f(-limXZ.x,.06,-limXZ.y)),
                        vec3f(min(IGN_HI.x,limXZ.x),maxHeight,min(IGN_HI.z,limXZ.y)),lim);
    }else{
        let r=17.+f.space*72.;
        cut=intersectBox(origin,axis,vec3f(-r,-1.2,-r),vec3f(r,276.,r),lim);
    }
    var plate=under;
    if(pad && lim<c.optics.w-.1 && f.clock>.67){
        let n=normalize(textureLoad(normalsTex,xy,0).xyz*2.-1.);
        plate=ignCast(ro+rd*lim,n,f,rand,plate);
    }
    if(cut.x>=cut.y){return plate;}
    var dx=cut.x;
    var tr=1.;
    var total=ZERO;
    var warping=vec2f(.0);
    let power=c.aux[3].y;
    for(var i=0;i<303;i++){
        if(dx>=cut.y || tr<.0019){break;}
        let p=ro+rd*dx;
        let q=origin+axis*dx;
        let gap=ignDistance(q,f);
        let width=.051+.00118*dx+.009*max(.0,q.y);
        var stepSize=max(width,gap*.695);
        if(pad){
            stepSize=min(stepSize,1.47+.0067*dx);
            if(p.y<94. && stepSize>.71 && abs(p.z)<41.){
                let potential=ignWind((p-IGN_LO)/IGN_DX,f.slot).a;
                if(potential>.038){stepSize=.413+.0034*dx;}
            }
            if(p.y<15.2 && abs(p.x)<43. && abs(p.z)<10.){
                stepSize=min(stepSize,.244+.0046*dx);
                if(abs(length(p.xz)-6.)<2.1 && f.deluge>.0){
                    stepSize=min(stepSize,.084+.0033*dx);
                }
            }
            if(abs(p.x)<13. && abs(p.z)<7. && f.vent>.0 &&
                (abs(p.y-56.2)<6. || abs(p.y-34.4)<5.)){
                stepSize=min(stepSize,.112+.00241*dx);
            }
        }else{
            stepSize=min(stepSize,6.41);
            if(q.y>46.){stepSize=max(stepSize,.153+.0093*q.y);}
        }
        let ds=min(cut.y-dx,stepSize);
        let u=dx+(.141+.718*rand)*ds;
        let pos=ro+rd*u;
        let local=origin+axis*u;
        var cloud=vec4f(.0);
        var fuel=vec4f(.0);
        if(pad){
            cloud=ignVapor(pos,f)+ignCold(pos,f)+ignWater(pos,f);
            fuel=ignChannel(pos,f);
            if(f.clock<1.17 && gap<.43){cloud+=ignPurge(local,f);}
        }else{
            cloud=ignTrail(local,f);
        }
        if(gap<stepSize*1.49+.51 && local.y> -1.17){
            fuel+=ignHydrogen(local,f)+ignSolid(local+vec3f(0.,.31,.0),f);
            if(pad && local.y>.0 && local.y<13.){
                let warp=ignNoise((local-vec3f(.0,28.7*f.clock,.0))*.149);
                warping+=warp.xz*tr*ds*(.21+f.rpm*.96+f.solid*.43);
            }
        }
        let absorption=max(.0,cloud.w+fuel.w);
        let atten=exp(-absorption*ds);
        let integral=select(ds,(1.-atten)/max(1e-6,absorption),absorption>.00021);
        let haze=exp(-min(.91,c.fog.w*u));
        let source=fuel.xyz*power*haze+cloud.rgb;
        total+=tr*integral*source;
        tr*=atten;
        dx+=ds;
    }
    var col=plate;
    if(pad && tr>.09 && dot(warping,warping)>.00017 && lim<c.optics.w-.1){
        let offset=clamp(warping*13.9,vec2f(-5.41),vec2f(5.41))*c.resolution.y/1080.;
        let to=vec2i(clamp(vec2f(xy)+.5+offset,vec2f(0.),c.resolution.xy-1.));
        let d=textureLoad(distanceTex,to,0);
        if(d<.99999995 && depth(d)>cut.x){
            let ripple=textureLoad(directTex,to,0).rgb-textureLoad(directTex,xy,0).rgb;
            col=max(ZERO,col+ripple*.47*exp(-lim*c.fog.w));
        }
    }
    return total+tr*col;
}

// Clear morning over a humid coast. The same curved shells are observed from
// the pad, the launch tower and the camera carried on the first tens of metres.
fn ignAltitude(eye:f32,mu:f32,h:f32)->f32 {
    let b=(6371.+eye)*mu;
    let d=max(0.,h-eye)*(12742.+h+eye);
    return d/max(.0001,sqrt(max(.0,b*b+d))+b);
}
fn ignAir(rd:vec3f)->vec3f {
    let mu=max(.0,rd.y);
    let dotSun=clamp(dot(rd,c.sun.xyz),-1.,1.);
    let height=max(.0,.001*c.eye.y);
    let top=ignAltitude(height,mu,53.);
    let rayleigh=vec3f(.005802,.01356,.0331);
    let marine=vec3f(.00563,.00511,.00473);
    let phaseR=.05968*(1.+dotSun*dotSun);
    let g=.794;
    let phaseM=.07958*(1.-g*g)*inverseSqrt(pow(1.+g*g-2.*g*dotSun,3.));
    var trans=vec3f(1.);
    var sky=vec3f(.0);
    var a=.0;
    for(var i=1;i<=11;i++){
        let b=top*s2(f32(i)/11.);
        let mid=.5*(a+b);
        let y=height+mid*mu+s2(mid)*(1.-mu*mu)/12742.;
        let r=rayleigh*exp(-y*.125);
        let m=marine*exp(-y*.893);
        let att=exp(-(r+m)*(b-a));
        let sunMu=max(.029,c.sun.y+mid*(dotSun-mu*c.sun.y)/6371.);
        let sunlight=exp(-(r*8.+m*1.12)/sunMu);
        let source=(r*phaseR+m*(phaseM*.77))/(r+m);
        sky+=trans*source*(1.-att)*sunlight;
        trans*=att;
        a=b;
    }
    let elevation=smoothstep(.018,.617,mu);
    let gain=pow(max(vec3f(.01),c.sky.rgb/vec3f(.103,.241,.439)),vec3f(.69));
    let clear=sky*(.716+elevation*.31)*vec3f(19.1,23.5,35.9)*gain+c.sky.rgb*.147;
    let marineHaze=c.horizon.rgb*vec3f(1.17,.927,.813)*(.94+.23*sat(dotSun));
    let mixHaze=exp(-mu*7.31);
    let glow=vec3f(1.,.817,.634)*phaseM*.18;
    let base=mix(clear,marineHaze+glow,mixHaze);
    let balanced=base/(1.+.416*base);
    let theta=acos(dotSun);
    let radius=.0058*c.sun.w;
    let disk=(1.-smoothstep(radius*.93,radius*1.04+.00001,theta))*6.13;
    let aureole=.381*exp(-34.*theta)+.058*exp(-11.*theta);
    let sun=c.key.rgb*(aureole+disk)*c.sun.w;
    return (balanced+sun)*(.44+.56*smoothstep(-.16,.0,rd.y));
}
fn ignCirrus(p:vec2f,layer:f32)->f32 {
    let dir=normalize(vec2f(.961,.261-layer*.437));
    let pos=vec2f(dot(p,dir),dot(p,vec2f(-dir.y,dir.x)));
    let bank=ignNoise(vec3f(pos*vec2f(.0073,.019),.531+layer*.421));
    let q=pos+bank.rb*1.571+vec2f(.0,.25*sin(.716*pos.x));
    let streamer=ignNoise(vec3f(q*vec2f(.019,.071),.278+layer*.336));
    let shear=q+vec2f(streamer.g*.216,streamer.b*.121);
    let feather=ignNoise(vec3f(shear*vec2f(.041,.35),.691+layer*.173));
    let fine=ignNoise(vec3f(shear*vec2f(.164,.788),.351+layer*.339));
    let fibers=smoothstep(-.214,.197,feather.b+.763*fine.g);
    let extent=.87*bank.g+.623*streamer.r+.26*streamer.a+.19*feather.w;
    return smoothstep(-.013,.493,extent)*(.139+.57*fibers+.219*streamer.a);
}
fn ignBank(p:vec3f,h:f32)->vec2f {
    let base=ignNoise(p*vec3f(.0151,.011,.0211)+vec3f(.16,.27,.11));
    let n=ignNoise(p*vec3f(.049,.103,.057)+.071*base.zyx);
    let bulk=.831*base.r+.317*base.b+.71*n.g-.327+.219*c.sky.w;
    let mask=1.-s2(h*2.-.94);
    if(bulk<-.17 || mask<=.0){return vec2f(.0);}
    let rim=ignNoise(p*.173+.061*n.zyx);
    let rake=ignNoise(p*.511+.157*rim.rgb);
    let core=bulk+.36*rim.r+.19*rake.b-.42*(1.-mask);
    let density=smoothstep(-.061,.271,core);
    let forward=p+c.sun.xyz*.276;
    let v=ignNoise(forward*vec3f(.049,.103,.057)+.071*base.zyx);
    let light=sat(.49+1.23*(n.g-v.g)+.69*(h-.43)-bulk*.83+.37*rake.b);
    return vec2f(density,light);
}
fn ignSky(rd:vec3f,rand:f32)->vec3f {
    let sky=ignAir(rd);
    if(rd.y<.003 || c.sky.w<.001){return sky;}
    let eye=c.eye.xyz*.001;
    let wind=vec2f(.0052,-.00044)*(c.eye.w-146.);
    let mu=sat(dot(rd,c.sun.xyz));
    let forward=pow(mu,9.);
    var veil=.0;
    for(var i=0;i<2;i++){
        let layer=f32(i);
        let t=ignAltitude(eye.y,rd.y,8.35+layer*2.15);
        let p=eye.xz+rd.xz*t-wind*(2.89+layer*.57);
        let fibers=ignCirrus(p,layer);
        veil+=fibers*(1.-.36*layer)*exp(-t*.0187);
    }
    let ice=c.horizon.rgb*.67+c.key.rgb*(.077+.064*forward);
    let high=mix(sky,ice,sat(veil*c.sky.w*(1.253-.486*rd.y)));
    if(rd.y>.75){return high;}
    let lower=ignAltitude(eye.y,rd.y,1.412);
    let upper=ignAltitude(eye.y,rd.y,2.273);
    let dt=(upper-lower)*.125;
    var cloud=vec3f(.0);
    var tr=1.;
    let ambient=c.sky.rgb*.696+c.horizon.rgb*.116;
    let haze=exp(-lower*.037);
    for(var j=0;j<8;j++){
        let h=(f32(j)+.31+.38*rand)*.125;
        let pos=eye+rd*(lower+h*(upper-lower))-vec3f(wind.x,.0,wind.y);
        let hit=ignBank(pos,h);
        let clear=exp(-hit.x*dt*6.37);
        let color=ambient+c.key.rgb*(.011+.217*hit.y*hit.y)*(.96+.61*forward);
        cloud+=tr*(1.-clear)*color;
        tr*=clear;
    }
    let visibility=haze*smoothstep(.009,.051,rd.y)*(1.-smoothstep(.37,.75,rd.y));
    return mix(high,cloud+tr*high,visibility);
}

// BODY
if(c.fx.w==445. && d>=.99999995){
    col=ignSky(ray,rand)+air(pos,ray,dist,rand);
}
if((c.fx.w==445. || c.fx.w==310. || c.fx.w==311.) && c.aux[3].w==445.){
    let backdrop=max(ZERO,col-ignLampGlow(ray,dist));
    col=ignScene(ray,dist,rand,backdrop,xy);
}
