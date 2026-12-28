// From inside the atmosphere the primary is always at the same place
// above the bridge. Occlusion is mutual between the disk and the ice.
fn dustDepth(d:f32)->f32{
    let f0=etch(vec2f(.47,d*.391),.367);
    let f1=etch(vec2f(.34,d*.617),.83);
    let f2=etch(vec2f(.63,d*1.371),1.31);
    let inner=.217*smoothstep(1.174,1.389,d);
    let outer=.414*smoothstep(1.539,1.561,d)-.314*smoothstep(1.841,1.861,d);
    let divisions=smoothstep(.013,.031,abs(d-1.837))*smoothstep(.003,.011,abs(d-2.013))
                *smoothstep(.011,.016,abs(d-1.531))*smoothstep(.004,.006,abs(d-1.907));
    let fine=.419*f0.r+.937*f1.g+.371*f2.r+.217*f2.b;
    let disc=(inner+outer)*divisions*(1.-smoothstep(2.093,2.117,d))*max(.013,fine-.13);
    return sat(disc+.21*exp(-s2(291.*(d-2.173))));
}
fn eddySpot(p:vec2f,centre:vec2f,r:vec2f,turn:f32)->vec2f{
    let d=(p-centre)/r;
    return centre+r*roll2(d,turn*exp(-dot(d,d)));
}
fn primary(ray:vec3f,late:f32)->vec4f{
    let cen=normalize(c.aux[3].xyz);
    let radius=c.aux[3].w;
    let origin=-cen/radius;
    let impact=ballHit(origin,ray,1.);
    let up=normalize(vec3f(.331,.977,-.206));
    let sun=normalize(vec3f(-.931,.267,.196));
    let cosPhi=dot(ray,up);
    let orbit=-dot(origin,up)/(cosPhi+.000001);
    let local=orbit*ray+origin;
    let d=length(local);
    var result=vec4f(.0);
    if impact.y>.0 {
        let n=normalize(ray*impact.x+origin);
        let y=dot(n,up);
        let storm=veil(.71*n+vec3f(.69,.141,.49));
        let latitude=vec2f(dot(n,normalize(cross(up,vec3f(.13,.01,.97)))),y);
        let shower=eddySpot(latitude,vec2f(-.27,.37),vec2f(.271,.091),4.71);
        let swirl=eddySpot(shower,vec2f(-.16,-.37),vec2f(.187,.061),-3.49);
        let curl=etch(swirl*vec2f(.131,.591)+.013*storm.gr,1.17);
        let h=swirl.y+.031*(storm.b-.5)+.011*(curl.b-.5);
        let wave=etch(vec2f(swirl.x*.237,h*1.19)+.011*curl.gr,1.31);
        let belt=h+.013*(wave.r-.5);
        let snow=etch(vec2f(swirl.x*.317,belt*2.19)+.017*wave.br,1.713);
        let bands=.51+.137*sin(17.*belt+.71)+.106*sin(47.*belt)+.043*sin(141.*belt);
        let cloud=bands+.273*(wave.g-.5)+.461*(curl.r-.5)+.217*(snow.g-.5);
        let copper=mix(vec3f(.093,.131,.217),vec3f(.471,.281,.154),smoothstep(.127,.481,cloud));
        let ice=mix(copper,vec3f(.891,.779,.639),smoothstep(.317,.831,cloud));
        let along=-y/dot(sun,up);
        let depth=select(.0,dustDepth(length(n+sun*along)),along>.0);
        let nl=dot(n,sun);
        let day=sat(nl+.037)*(1.-.91*depth);
        let limb=p5(sat(1.+dot(ray,n)));
        let direct=(day*.741+.021)*(.471+.81*cloud)*ice;
        let haze=vec3f(.33,.51,.741)*(.117+.63*day)*limb;
        let air=vec3f(.117,.139,.161)*smoothstep(-.19,.087,nl)*(.17+.37*limb);
        let wind=etch(swirl*vec2f(.771,3.717)+.007*snow.rg,2.1);
        let turbulence=1.+.119*(wind.b-.5)+.047*(wind.g-.5);
        let optic=pow(sat(1.+dot(ray,n)),2.3)*(.231+.719*day);
        let limbBlue=vec3f(.069,.191,.291)*optic;
        result=vec4f(direct*turbulence+haze+air+limbBlue,.79-.143*late);
    }
    if orbit>.0 && orbit<impact.x && d>1.141 && d<2.211 {
        let density=dustDepth(d);
        let iceDust=.813+.271*etch(local.xz*.19,.37).b;
        let optical=1.-exp(-density*iceDust/max(.09,abs(cosPhi)));
        let distance=length(local-sun*min(.0,dot(local,sun)));
        let sunlit=smoothstep(.971,1.029,distance);
        let albedo=mix(vec3f(.229,.217,.227),vec3f(.871,.781,.61),density);
        let colour=albedo*(.013+.41*sunlit)*(.67+.71*density);
        let opacity=result.a*(1.-optical)+.69*optical;
        let light=result.rgb*result.a*(1.-optical)+colour*.69*optical;
        result=vec4f(light/max(.001,opacity),opacity);
    }
    return result;
}
fn vespers(ray:vec3f,late:f32)->vec3f{
    let h=abs(ray.y);
    let dusk=exp(-h*4.371);
    let plane=ray/(h+.24);
    let dir=normalize(ray);
    let atmosphere=veil(plane*.083+vec3f(.47+.00051*c.aux[2].w,.71,.13));
    let shreds=veil(plane*.297+atmosphere.rgb*.09);
    let cloud=smoothstep(.41,.89,.76*atmosphere.g+.24*shreds.b);
    let pillar=exp(-s2(ray.x*1.49));
    let warmth=pow(sat(dot(dir,c.sun.xyz)),18.);
    let flare=pow(sat(dot(dir,c.sun.xyz)),1171.);
    let noon=vec3f(.057,.14,.319)*(1.-.59*cloud)+dusk*vec3f(.677,.393,.181)*(.63+.64*cloud)
            +warmth*vec3f(1.4,.711,.278)+5.71*flare*DAWN;
    let midnight=vec3f(.004,.016,.051)+(.117+.49*pillar)*(.36+.51*cloud)*dusk*vec3f(.14,.41,.631);
    var bg=mix(noon,midnight,late);
    let moon=primary(ray,late);
    let stars=speckle(skyLens(dir),37.,.00047,c.lens.x,.397);
    let v0=veil(plane*vec3f(.643,1.17,.617)+shreds.rgb*.071);
    let v1=veil(plane*vec3f(1.667,2.71,1.121)+.0197*c.aux[2].w+v0.rgb*.039);
    let cirrus=smoothstep(.53,.87,.41*v0.b+.237*v1.r+.36*atmosphere.g);
    let haze=clamp(cloud*.361+cirrus*.391,.0,.83);
    bg+=.427*stars*late*smoothstep(.093,.313,h)*(1.-haze)*(1.-sat(3.*moon.w));
    bg=mix(bg,moon.rgb+bg*.217,moon.w*(.97-haze)*smoothstep(.031,.183,h));
    if c.fx.w==408. {
        let axis=normalize(c.aux[3].xyz);
        let r=length(cross(ray,axis))/c.aux[3].w;
        let limb=exp(-abs(r-1.)*7.71)*smoothstep(.71,.99,r);
        let daylight=sat(.49-dot((ray-axis)/c.aux[3].w,vec3f(.77,-.331,.0)));
        bg+=limb*daylight*vec3f(.046,.079,.114)*(1.-haze);
    }
    bg+=mix(vec3f(.391,.367,.343),vec3f(.019,.037,.063),late)*cirrus*(.617+.83*dusk);
    return bg;
}
// Ray visibility is integrated in metres through the very same colonnade,
// cloaks and headdresses that produced the direct shadow. Far beyond the
// local map the two tower walls cut off illumination from the low sun.
fn skyShadow(pos:vec3f)->f32{
    let t=sunuv(pos);
    let farLight=mix(.146,.891,1.-smoothstep(3.,10.,abs(pos.x)));
    let inside=min(t,WHITE-t);
    let boundary=smoothstep(.001,.117,min(inside.x,min(inside.y,inside.z)));
    if boundary<=0. {return farLight;}
    let v=textureSampleCompareLevel(shade,cmp,t.xy,t.z-.000021);
    return mix(farLight,v,boundary);
}
fn shafts(rd:vec3f,len:f32,late:f32,jitter:f32)->vec3f{
    let h=min(57.,len);
    let stepH=h/10.;
    var total=0.;
    let bias=vec3f(0.,-.017,.011)*c.aux[2].w;
    let eye=c.eye.xyz;
    let a=veil(eye*.037+bias*.13);
    for(var i=0;i<10;i++){
        let range=(jitter+f32(i))*stepH;
        let here=eye+rd*range;
        let field=veil(.079*here+.493*a.rgb+bias*.177);
        let dust=.239+1.013*field.g+.381*field.b;
        let d=exp(-range*.014)*dust*skyShadow(here);
        let altitude=exp(-.037*max(.0,here.y-2.));
        total+=d*altitude;
    }
    let spread=sat(dot(rd,c.sun.xyz));
    let forward=.171+.481*pow(spread,9.)+1.391*pow(spread,87.);
    let glow=DAWN*forward*(.91-.69*late);
    return glow*(total*stepH*.0097);
}
// Integrate a pair of finite-radius contact lobes over many lens samples.
// Very near folds are measured on the small lobe. Recesses between whole
// figures and at the base of piers are measured on the second.
fn obscurance(at:vec2i,point:vec3f,range:f32,noise:f32)->f32{
    let n=normalize(textureLoad(normalsTex,at,0).xyz*2.-1.+vec3f(.00001));
    let rad=min(.497,.139+.015*range);
    let proj=min(139.,c.lens.x*rad/max(.21,range));
    if proj<1.17 {return 1.;}
    var amount=0.;
    var arm=vec2f(cos(noise*TAU),sin(noise*TAU));
    let jitter=fract(noise*17.17);
    for(var j=0;j<9;j++){
        arm=spin(2.39996323)*arm;
        let f=(f32(j)+.471+jitter)/9.77;
        let px=vec2f(at)+.5+arm*(1.17+proj*f*f);
        if any(px<vec2f(.0)) || any(px>=c.resolution.xy) {continue;}
        let pt=vec2i(px);
        let zz=textureLoad(distanceTex,pt,0);
        if zz>=1. {continue;}
        let neighbor=world((vec2f(pt)+.5)/c.resolution.xy,zz);
        let normalStep=dot(n,neighbor-point);
        let depthDelta=length(neighbor-point);
        let cone=max(.0,normalStep/(.00017+depthDelta)-.177);
        let w=1.-smoothstep(.017,1.77,depthDelta/rad);
        amount+=cone*w;
    }
    let ao=1.-min(.671,amount*.204);
    return mix(ao,1.,smoothstep(37.,113.,range));
}
// Sparse pollen advected past the sun gate. Intersect the actual
// view ray with each slab so close grains exhibit parallax and defocus.
fn airDust(rd:vec3f,far:f32)->vec3f{
    if rd.z>-.21 {return ZERO;}
    let time=c.aux[2].x;
    var scatter=ZERO;
    let align=sat(dot(rd,c.sun.xyz));
    let weight=.11+.93*pow(align,19.);
    for(var i=0;i<7;i++){
        let seed=f32(i);
        let z=8.937-2.013*seed;
        let t=(z-c.eye.z)/rd.z;
        if t<.361 || t>far+.31 {continue;}
        let here=c.eye.xyz+rd*t;
        let drift=vec2f(.059*seed-.16,.043+.033*cos(seed*1.617));
        let p=here.xy+.017*vec2f(cos(z+time*2.7),sin(.91*time+1.39*z));
        let g=(p+time*drift+.179*z)*3.11;
        let cell=floor(g);
        let n=rnd(cell+vec2f(z,113.1*seed));
        let radius=.0011+.0033*n.z*n.z;
        let footprint=t*2.09/c.lens.x;
        let r=max(radius,footprint);
        let d=fract(g)-.817*(n.xy-.5)-.5;
        let core=exp(-dot(d,d)/(r*r))*(radius*radius)/(r*r);
        let particle=step(.51,n.z)*core*smoothstep(.21,1.17,t)*smoothstep(.0,.31,far-t);
        if particle>.0001 {
            let shine=.061+.94*skyShadow(here);
            let fleck=select(1.,2.741,c.fx.w==402.);
            scatter+=particle*shine*DAWN*(.316+.831*n.x)*weight*fleck;
        }
    }
    return scatter;
}
fn airlight(colour:vec3f,rd:vec3f,len:f32,late:f32,interior:f32)->vec3f{
    let lane=exp(-s2(rd.x*2.71));
    let shafts=veil(rd.xzy*.31+vec3f(.247,.81,.391));
    let warmth=pow(sat(dot(rd,c.sun.xyz)),24.);
    let low=exp(-max(.0,rd.y)*4.67);
    let horiz=vec3f(.161,.307,.451)*(.31+.641*low);
    let day=horiz+vec3f(.907,.344,.096)*warmth*(.431+.59*shafts.b);
    let glow=vec3f(.041,.136,.241)*low*(.283+.817*lane);
    let night=vec3f(.006,.019,.049)+glow*(.397+.441*shafts.b);
    var glowColour=mix(day,night,late);
    let atStreet=1.-smoothstep(24.,117.,c.eye.y);
    let openDay=(1.-late)*(1.-interior);
    let density=mix(.00131,.00533-.00291*openDay,atStreet)+.00361*interior;
    let veilAmount=1.-exp(-density*len);
    let diffuse=(1.-.31*interior)*mix(.813,.993,atStreet);
    glowColour*=diffuse;
    var paint=mix(colour,glowColour,veilAmount);
    if c.fx.w==403. {
        // Only a narrow low sun between buildings. Keep the pavement
        // and the unbroken route ahead visible beyond the couple.
        let open=smoothstep(7.,28.,len);
        let warmth=pow(sat(dot(rd,c.sun.xyz)),38.);
        let backLight=mix(vec3f(.129,.139,.149),vec3f(.657,.229,.077),warmth);
        paint=mix(paint,backLight,open*(1.-exp(-.009*max(.0,len-4.))));
    }
    return paint;
}
// Low cloud emerges in the gaps between spires. Integrate to the first
// visible surface instead of painting a layer over the whole view. The
// shallow temperature inversion stays at one altitude as we pass through.
fn cityCloud(rd:vec3f,far:f32,night:f32,jitter:f32)->vec4f{
    let reach=min(617.,far);
    let time=c.aux[2].w;
    let wind=vec3f(.041,.0,-.013)*time;
    let align=sat(dot(rd,c.sun.xyz));
    let warm=pow(align,13.);
    let disk=pow(align,89.);
    let orange=vec3f(.731,.419,.171)*warm+DAWN*.79*disk;
    let day=vec3f(.079,.151,.231)+orange;
    let moon=pow(sat(dot(rd,normalize(c.aux[3].xyz))),9.);
    let midnight=vec3f(.014,.047,.093)+moon*vec3f(.053,.133,.154);
    let tint=mix(day,midnight,night);
    let weight=reach/15.;
    var total=ZERO;
    var trans=1.;
    for(var i=0;i<15;i++){
        let f=(jitter+f32(i))*(1./15.);
        let range=reach*f*f;
        let delta=2.*f*weight;
        let p=c.eye.xyz+rd*range;
        if p.y>317. {continue;}
        let xy=p*vec3f(.0039,.0071,.0027)-wind*.091;
        let storm=veil(xy);
        let vapor=veil(xy*vec3f(2.917,2.714,3.911)+.173*storm.brg-wind*.129);
        let depth=.631*storm.g+.273*vapor.b+.096*vapor.r;
        let broken=smoothstep(.367,.711,depth);
        let haze=exp(-s2((p.y-17.)*.0137));
        let band=exp(-s2((p.y-79.-21.*(storm.r-.5))*.051));
        let scud=exp(-s2((p.y-157.-51.*(storm.b-.5))*.031));
        let ambient=.173*haze+.081*scud;
        let layers=.147*haze+1.151*band+.763*scud;
        let extinction=.00671*delta*(ambient*broken+layers*s2(broken));
        let absorbed=1.-exp(-extinction);
        var shadow=1.;
        if night<.5 && range<191. {
            let beam=skyShadow(p);
            shadow=mix(.53+.591*beam,1.,smoothstep(97.,191.,range));
        }
        let brightRim=vec3f(.081,.161,.247)*scud*night*(.23+.71*moon);
        let scatter=(tint+brightRim)*(.41+1.091*vapor.g)*shadow;
        total+=trans*scatter*absorbed;
        trans*=1.-absorbed;
    }
    return vec4f(total,trans);
}
fn lumen(a:vec3f,rd:vec3f,far:f32,brilliant:f32)->vec3f{
    let off=a-c.eye.xyz;
    let t=dot(rd,off);
    if t<.0 || t>far+2.331{return ZERO;}
    let closest=t*rd-off;
    let r2=dot(closest,closest);
    let r=sqrt(r2);
    let distanceFall=exp(-t*.014);
    let rays=pow(sat(.47+.51*cos(6.*atan2(closest.x,closest.y))),11.);
    let M=1./(.31+r2);
    let fres=exp(-r*1.19)+.17*exp(-r*.34);
    let lobe=exp(-2.31*r-16.*abs(closest.y));
    let energy=.161*M+.24*fres+.117*lobe+.23*rays*exp(-r*2.57);
    return brilliant*distanceFall*(HONEY*energy+DAWN*exp(-r*3.47));
}
// A narrow lobe around the glass survives the extinction along the full
// path to the lamp. The much broader light through rain is integrated
// separately, including the part of the column below the visible globe.
fn arcScatter(a:vec3f,rd:vec3f,far:f32,power:f32)->vec3f{
    let off=a-c.eye.xyz;
    let t=dot(rd,off);
    if t<.0 || t>far+2.031 {return ZERO;}
    let v=t*rd-off;
    let d2=dot(v,v);
    if d2>49. {return ZERO;}
    let r=sqrt(d2+.0001);
    let tau=exp(-t*.0127)*(1.-smoothstep(.17,1.971,t-far));
    let aureole=.147/(.399+d2)+.113*exp(-r*.891);
    let streak=exp(-1.69*r-11.*abs(v.y));
    let flare=pow(sat(.47+.51*cos(6.*atan2(v.x,v.y))),8.)*exp(-r*1.737);
    let radiance=aureole+.081*streak+.161*flare;
    return power*tau*(HONEY*radiance+DAWN*.31*exp(-r*3.47))*(1.-smoothstep(17.,49.,d2));
}
fn coldFog(rd:vec3f,far:f32,jitter:f32)->vec4f{
    let lamps=c.aux[1];
    let span=min(63.,far);
    let wind=vec3f(.061,.007,-.014)*c.eye.w;
    var glow=ZERO;
    var optical=0.;
    let bias=veil(c.eye.xyz*.017-wind*.31).rgb;
    // Squaring distance gives the near, low-lying spray and the closest
    // pair of lights a greater share of the samples.
    for(var i=0;i<13;i++){
        let f=(f32(i)+jitter)*(1./13.);
        let t=span*f*f;
        let ds=2.*f*span*(1./13.);
        let here=c.eye.xyz+rd*t;
        if here.y>13. {continue;}
        let g=here*vec3f(.037,.081,.017)-wind*.47;
        let mist=veil(g+.079*bias);
        let scud=veil(g*vec3f(2.17,2.77,3.91)+mist.gbr*.271-wind*.863);
        let broken=smoothstep(.331,.827,.637*mist.g+.231*scud.r+.132*scud.b);
        let skin=exp(-s2(here.y*.937));
        let low=exp(-s2((here.y-.46)*.317));
        let dust=(.093+.63*broken+skin*.391)*(1.-smoothstep(7.,13.,here.y));
        let column=.147+.471*low+.691*skin;
        let amount=dust*ds*exp(-t*.0197);
        optical+=amount*column;
        let row=round((lamps.z-here.z)/lamps.w);
        let toLamp=vec3f(lamps.x*sign(here.x),lamps.y,lamps.z-row*lamps.w)-here;
        let r2=dot(toLamp,toLamp);
        if r2<51. {
            let beam=lampEpoch(row);
            let cosPhi=dot(normalize(toLamp),rd);
            let forward=.571+.417*s2(cosPhi)+1.06*s2(sat(cosPhi));
            let fall=(1.-smoothstep(19.,51.,r2))/(1.041+r2);
            let down=.243+.757*smoothstep(-1.41,.63,toLamp.y);
            let shaft=.271+.729*smoothstep(-.039,1.23,toLamp.y*inverseSqrt(.171+r2));
            let warm=mix(HONEY,DAWN,.11+.151*skin);
            glow+=warm*amount*beam*forward*fall*down*(.151+.271*shaft);
        }
    }
    let scatter=1.-exp(-.027*optical);
    return vec4f(glow+vec3f(.051,.114,.166)*scatter,scatter);
}
// Irregular curtains of drops in world space. A drop maintains its
// cell in wind coordinates through the shutter and loses focus as it
// passes close to the glass. The blue sky shines through unlit rain.
fn showers(rd:vec3f,far:f32)->vec3f{
    if rd.z>-.117 {return ZERO;}
    var drops=ZERO;
    let path=c.aux[1];
    let speed=c.eye.w;
    for(var k=0;k<11;k++){
        let j=f32(k);
        let z=17.93-j*2.013-.017*j*j*j+.171*cos(j*2.47);
        let t=(z-c.eye.z)/rd.z;
        if t<.117 || t>far+.11 {continue;}
        let p=c.eye.xyz+t*rd;
        let a=.147+.047*cos(j*2.174)+.024*sin(speed*1.117+.63*j);
        let v=6.71+1.291*sin(1.71*j);
        let g=vec2f(p.x+a*p.y-.091*sin(.971*speed+j),p.y+v*speed);
        let freq=vec2f(8.711,1.769);
        let uv=g*freq;
        let seed=rnd(floor(uv)+vec2f(.093,z));
        let st=(fract(uv)-.5-(seed.xy-.5)*vec2f(.711,.57))/freq;
        let dia=.00034+.00087*seed.y*seed.y;
        let width=dia+.47*t/c.lens.x+.0057*exp(-t*.73);
        let lengthY=.021+.033*seed.x;
        let strength=step(.437,seed.z)*exp(-s2(st.x/width)-s2(st.y/lengthY));
        if strength<.001 {continue;}
        let row=round((path.z-p.z)/path.w);
        let lamp=vec3f(path.x*sign(p.x),path.y,path.z-row*path.w);
        let off=lamp-p;
        let lampLight=lampEpoch(row)*exp(-.117*dot(off,off));
        let sky=ICE*(.141+.091*smoothstep(4.,11.,p.y));
        let amber=vec3f(1.,.643,.331)*lampLight*1.717;
        let fade=smoothstep(.317,1.571,t)*smoothstep(-.097,.21,far-t);
        drops+=(sky+amber)*strength*fade*dia/width*(.43+.97*seed.z);
    }
    return drops;
}
fn sodium(rd:vec3f,far:f32)->vec3f{
    let points=c.aux[1];
    let interior=c.aux[2].y;
    var light=ZERO;
    let count=select(17,7,interior>.5);
    for(var i=0;i<count;i++){
        let no=f32(i)-1.;
        let zs=points.z-no*points.w;
        if zs<c.eye.z-1. {
            if interior>.5 {
                if zs<c.aux[4].w-.37 {continue;}
                light+=lumen(vec3f(0.,13.317,zs),rd,far,.719);
                light+=lumen(vec3f(-6.147,1.116,zs+.63),rd,far,.23);
                light+=lumen(vec3f(6.147,1.116,zs+.63),rd,far,.23);
            } else {
                let on=lampEpoch(no);
                if on>.01 {
                    light+=arcScatter(vec3f(points.x,points.y,zs),rd,far,on);
                    light+=arcScatter(vec3f(-points.x,points.y,zs),rd,far,on);
                }
            }
        }
    }
    return light;
}
fn ripple(plane:vec2f,g:f32,hz:f32)->vec2f{
    let u=g*plane;
    let id=floor(u);
    let seed=rnd(id);
    let age=fract(hz*c.eye.w+seed.z);
    let cell=fract(u)-.25-.5*seed.xy;
    let d=length(cell);
    let phase=age*.231-d;
    let life=sat(4.*age)*s2(1.-age);
    let wave=sin(phase*324.)*exp(-s2(phase*23.));
    return life*wave*cell*8.331;
}
// A ring train and central splash only survive in the standing water.
// The first wave travels quickly, then separates into diminishing crests.
fn raindrop(xz:vec2f,span:f32,rate:f32)->vec3f{
    let st=xz/span;
    let seed=rnd(floor(st)+span);
    let xy=(fract(st)-.5-.399*(seed.xy-.5))*span;
    let t=fract(c.eye.w*rate*(.731+.591*seed.x)+seed.z);
    let d=length(xy);
    let front=.221*span*sqrt(t);
    let lip=(d-front)/span;
    let wave=sin(237.*lip-7.3*t)*exp(-s2(lip*17.));
    let fade=smoothstep(.0,.13,t)*s2(1.-t);
    let jet=exp(-s2((t-.086)*21.)-s2(lip*53.));
    let rim=dot(xy,normalize(vec2f(.71-seed.x,1.)))/max(.001,d);
    let sparkle=(s2(wave)*fade*.116+.47*jet)*(.33+.83*s2(rim));
    return vec3f(xy*(wave*fade)/max(.001,d),sparkle);
}
fn marble(uv:vec2f,dir:vec3f,realdist:f32,late:f32,interior:f32)->vec3f{
    let foot=c.eye.xyz+dir*realdist;
    let level=log2(max(1.,realdist*169./c.lens.x));
    let cell=vec2f(1.071,.641);
    let rows=foot.xz/cell;
    let st=rows+vec2f(.5*(floor(rows.y)-2.*floor(.5*rows.y)),0.);
    let edges=abs(fract(st)-.5);
    let seed=rnd(floor(st));
    let grain=etch(foot.xz*.19,level);
    let fine=etch(.91*foot.xz+seed.xy,level+1.031);
    let smear=etch(.013*foot.xz+.061*grain.rg,level);
    let hewn=textureSampleLevel(weaves,periodic,foot.xz*.431+seed.xz,0,level+1.97)-.5;
    let sand=textureSampleLevel(weaves,periodic,foot.xz*.231,1,level+1.33)-.5;
    let oxide=textureSampleLevel(weaves,periodic,foot.xz*.677+seed.xy,4,level+2.291)-.5;
    let rain=c.aux[2].z;
    let fleck=.481*grain.b+.231*fine.r+.21*seed.y+.081*smear.r;
    let water=smoothstep(.33,.63,.291*grain.r+.63*smear.b+.071*seed.b);
    let chips=sat(.49+1.311*oxide.z+1.213*sand.z);
    let mortar=smoothstep(.461+.027*chips,.493+.009*chips,max(edges.x,edges.y));
    let bevel=smoothstep(.431,.493,max(edges.x,edges.y));
    let nwave=ripple(foot.xz*.931,1.63,1.13)+ripple(foot.zx,.841,1.417).yx;
    var wave=nwave+.61*ripple(foot.xz+.117,2.117,1.617);
    var spray=ZERO;
    var pool=.0;
    if rain>.0 {
        let coarse=veil(vec3f(foot.x*.039,.139,foot.z*.047));
        let hollows=.471*coarse.b+.297*smear.r+.171*grain.b+.067*seed.y;
        pool=smoothstep(.481,.594,hollows+.047*sand.z);
        if realdist<24. {
            let a=raindrop(foot.xz,.614,1.611);
            let b=raindrop(roll2(foot.xz,.61),.763,1.423);
            let c0=raindrop(roll2(foot.xz,1.761),.411,2.11);
            let local=vec3f(roll2(b.xy,-.61)+roll2(c0.xy,-1.761),b.z+c0.z);
            spray=(a+local)*(.23+.77*pool)*(1.-smoothstep(8.,24.,realdist));
            wave+=1.17*spray.xy;
        }
    }
    let flood=smoothstep(.297,.686,.41*smear.g+.317*smear.b+.273*grain.r);
    let height=rain*mix(.14+.61*water+.25*flood,1.03,pool);
    let wet=mix(.63,.99,height);
    var roughness=clamp(.373+.133*grain.r+.117*fleck+.33*mortar+.127*hewn.w+.291*sand.w,.241,.99);
    roughness*=1.-.83*height-.63*interior;
    let slope=.047*(grain.rg-.5)+.079*(fine.gb-.5)+.021*(seed.xy-.5)+.26*hewn.xy+.13*sand.xy;
    let wrinkle=slope*(.27+.79*roughness)*(1.-.39*height-.31*pool)+wave*.043*height;
    let normal=normalize(vec3f(wrinkle.x,1.,wrinkle.y));
    let nV=sat(dot(-dir,normal));
    let reflection=reflect(dir,normal);
    let jagged=wrinkle*(.391+.47*(1.-nV))+.031*(fract(st)-.5)*bevel;
    let o=vec2f(jagged.x*.61,-jagged.y)*c.lens.x;
    let pixelXY=uv*c.resolution.xy;
    let jitter0=ign(pixelXY+vec2f(11.13,18.447)*c.resolution.w);
    let jitter1=ign(pixelXY.yx+vec2f(3.16,7.931)*c.resolution.w);
    let jitter=vec2f(jitter0,jitter1)-.5;
    let wobble=o+c.resolution.y*jitter*vec2f(.014,.093)*roughness;
    let pt=vec2i(clamp(pixelXY+wobble,vec2f(0.),c.resolution.xy-1.));
    let zDepth=textureLoad(distanceTex,pt,0);
    var bounce=textureLoad(directTex,pt,0).rgb;
    if zDepth>=1. {
        bounce=vespers(reflection,late);
    } else {
        let mirrorPoint=world((vec2f(pt)+.5)/c.resolution.xy,zDepth);
        let reflectedRay=select(reflection,normalize(mirrorPoint-c.eye.xyz),interior>.5);
        bounce=airlight(bounce,reflectedRay,distance(c.eye.xyz,mirrorPoint),late,interior);
    }
    let fresnel=(.096+.751*p5(1.-nV))*(.473+.49*wet)*(1.-.54*roughness);
    let finery=clamp(.91+.747*hewn.b+.53*sand.b+.367*oxide.b,.241,1.43);
    let glaze=mix((1.-.83*mortar)*(.737+.39*fleck)*finery,1.,.51*pool);
    let diffuse=mix(vec3f(.078,.114,.151),vec3f(.137,.109,.081),seed.z);
    var ink=diffuse*glaze*(.61+fleck)*mix(c.sky.xyz,c.horizon.xyz,.46);
    let path=c.aux[1];
    let no=round((path.z-foot.z)/path.w);
    for(var k=-1;k<=1;k++){
        let idx=no+f32(k);
        let lamp=vec3f(path.x*sign(foot.x),path.y,path.z-idx*path.w);
        let power=lampEpoch(idx);
        let axis=normalize(lamp-foot);
        let heightFall=max(.0,dot(axis,normal));
        let ph=pow(sat(dot(axis,reflection)),31.+101.*(1.-roughness));
        let radius=length(lamp-foot);
        // The entire contribution, including the reflected halo, has
        // fallen to zero by the time the next row enters the sum.
        let cutoff=1.-smoothstep(11.,17.99,radius);
        let iri=pow(heightFall,1.437)/(radius*radius+.071);
        let haze=ph*(.417+.83*height)*smoothstep(.0,.317,heightFall);
        let scatter=haze/(1.+.0141*radius*radius);
        ink+=HONEY*power*cutoff*(iri*(1.71+1.141*fleck)+scatter*.441);
    }
    let paint=mix(.047,.16,late)*QUARTZ;
    ink+=interior*paint*(.713+.31*fleck)*exp(-s2(foot.x*.53));
    let caustic=(1.-.71*mortar)*.093*mix(ICE,DAWN,water)*length(wave)*rain;
    var floorColour=(ink+fresnel*(1.+pool*.347)*clamp(bounce,ZERO,vec3f(11.71)))*glaze+caustic;
    if rain>.01 {
        let axis=vec2f(abs(foot.x)-path.x,foot.z-(path.z-no*path.w));
        let dist=length(axis);
        let socket=1.-smoothstep(.377,.71,dist);
        let drop=exp(-s2(dist*.873));
        let streetShade=1.-.57*smoothstep(6.719,8.371,abs(foot.x));
        let openSky=sat(.149+.74*occulted(foot,vec3f(.0,1.,.0)));
        let light=sat(lampEpoch(no));
        let ring=1.-smoothstep(.011,.026,abs(dist-.636));
        let slot=1.-smoothstep(.039,.071,abs(dist-.563));
        let sectors=smoothstep(-.741,.617,cos(32.*atan2(axis.x,axis.y)));
        let grate=slot*(.11+.717*sectors)*(1.-smoothstep(9.,31.,realdist));
        let metalLine=ring*rain*(.017+.043*fleck);
        floorColour+=metalLine*mix(ICE,HONEY,light);
        floorColour*=1.-grate;
        floorColour*=streetShade*(1.-.33*drop)*(1.-.89*socket);
        floorColour+=.021*openSky*height*ICE;
        let glint=mix(ICE,DAWN,light*sat(abs(foot.x)*.233));
        floorColour+=glint*spray.z*height*(.279+.419*light);
    }
    if c.fx.w==402. || c.fx.w==403. {
        // Sample actual ground visibility even where the reflected ray
        // misses the set. This also keeps penumbrae on the paving as
        // reflected characters walk across them.
        let sunVisibility=occulted(foot,vec3f(0.,1.,0.));
        let skyVisibility=lampVisibility(5,foot+vec3f(0.,.0047,0.));
        let lost=interior*smoothstep(.594,.797,c.tick.x);
        let occult=mix(.437*sunVisibility+.563*skyVisibility,1.,lost);
        var ao=1.;
        for(var i=0;i<10;i++){
            let centre=c.lamps[i];
            let h=abs(centre.w);
            let d=foot.xz-centre.xy;
            if h<.01 || abs(d.x)>.946 || abs(d.y)>1.71 {continue;}
            let point=d/centre.w;
            let walk=select(1.,c.aux[5].y,centre.z<0.);
            ao*=1.-.711*exp(-s2(point.x*2.293)-s2(point.y*1.713));
            for(var k=0;k<2;k++){
                let beat=abs(centre.z)+f32(k)*PI;
                let gait=stride(fract(beat/TAU),1.547)*vec3f(1.,walk,walk);
                let delta=point-vec2f(select(.104,-.104,k==1),gait.x+.067);
                ao*=1.-.956*exp(-s2(delta.x*8.371)-s2(delta.y*4.716)-gait.y*11.);
            }
        }
        floorColour=(floorColour+.071*DAWN*occult*(1.-late))*mix(ao,1.,lost)*(.341+.659*occult);
    }
    return airlight(floorColour,dir,realdist,late,interior);
}

// BODY
    let late=c.aux[0].x;
    let interior=c.aux[2].y;
    let mirror=c.aux[0].w>.5;
    let foot=-c.eye.y/min(-.00001,sight.y);
    var range=select(distance(c.eye.xyz,p),c.optics.w,z>=1.);
    let wet=mirror && sight.y<-.00001 && foot<range;
    let jitter=ign(px.clip.xy+vec2f(11.13,18.447)*c.resolution.w);
    if c.fx.w==405. {
        let direct=textureLoad(directTex,at,0).rgb;
        let visibility=select(1.,obscurance(at,p,range,jitter),z<1.);
        col=blueHour(sight,range,direct*visibility,jitter);
    } else {
    if wet {
        range=foot;
        col=marble(px.uv,sight,range,late,interior);
    } else if z>=1. {
        col=vespers(sight,late);
        if c.fx.w==403. {col=airlight(col,sight,range,late,interior);}
    } else {
        // The studio's default edge fill is very broad at grazing incidence.
        // Re-light recesses from the g-buffer to keep textiles matte.
        let direct=textureLoad(directTex,at,0).rgb;
        let ao=obscurance(at,p,range,jitter);
        let indirect=mix(direct,col,.19)*ao;
        col=airlight(indirect,sight,range,late,interior);
    }
    if c.fx.w==402. || c.fx.w==403. {
        col+=shafts(sight,range,late,jitter)+airDust(sight,range);
    }
    if c.fx.w==401. || c.fx.w==408. {
        let stratus=cityCloud(sight,range,late,jitter);
        col=col*stratus.w+stratus.rgb;
    }
    if c.fx.w==404. {
        let t=-c.eye.z/min(-.013,sight.z);
        let front=c.eye.xyz+sight*t;
        let rooms=vec2f(4.79,4.317);
        let projected=(front.xy-vec2f(.0,18.41))/rooms;
        let key=round(projected);
        let centre=vec3f(key*rooms+vec2f(.0,18.41),.616*cos(.81*key.x)-.411);
        let rayToPane=centre-c.eye.xyz;
        let impact=dot(rayToPane,sight);
        let gap=sight*impact-rayToPane;
        let trans=1.-smoothstep(.419,4.761,impact-range);
        let present=select(.0,1.,abs(key.x)<=16. && key.y>=-2. && key.y<=15.);
        let pool=exp(-dot(gap,gap)*.647)*trans*present;
        let warm=windowTint(key)*pool*.029;
        let drizzle=showers(sight,range);
        col+=warm+drizzle*(c.aux[2].z+warm*7.31);
    } else if c.aux[2].z>.03 {
        let drifting=coldFog(sight,range,jitter);
        let rain=sat(1.37*c.aux[2].z);
        col=col*(1.-drifting.a*rain)+drifting.rgb*rain+showers(sight,range)*c.aux[2].z;
    }
    if c.fx.w>=406. || interior>.5 {
        let through=1.-smoothstep(41.,153.,c.eye.y);
        if through>.0 {col+=through*sodium(sight,range);}
    }
    if c.fx.w!=404. {
        let aim=c.vp*vec4f(c.eye.xyz+c.sun.xyz*10.,1.);
        let delta=sensor-.5*aim.xy/aim.w*vec2f(c.resolution.z,1.);
        let intensity=1.-late;
        col+=exp(-length(delta)*9.13)*intensity*DAWN*.217;
        col+=lensStar(delta,DAWN,.161*intensity);
    }
    }
