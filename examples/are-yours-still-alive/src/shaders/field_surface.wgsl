// The outside and interior sets have their own split lighting, but share
// one family of coatings and physical source visibility.
fn grooveField(q:vec2f)->vec3f{
    let etching=inlay(q*vec2f(.213,.619));
    let scratches=inlay(q*vec2f(.037,2.117));
    let rub=smoothstep(.57,.766,scratches.b)*smoothstep(.39,.66,etching.r);
    return vec3f(etching.g,scratches.r,rub);
}
fn fieldRake(R:vec3f,roughness:f32)->vec3f{
    let warmSide=dot(R,normalize(vec3f(-.611,.719,.533)));
    let blueSide=dot(R,normalize(vec3f(.843,.143,.471)));
    let s=.037+.616*roughness;
    let left=exp(-s2((warmSide-.741)/s));
    let right=exp(-s2((blueSide-.691)/s));
    let roof=exp(-s2((R.y-.711)/s));
    return DAWN*left*.73+ICE*right*.57+WHITE*roof*.34;
}
// The rotor, trunnions and hydraulic tubes move independently. Paint,
// grease, turning marks and grit must stay fixed in each of their frames.
fn forgeGrime(q:vec3f,w:vec3f)->vec4f{
    return w.x*inlay(q.zy+.317)+w.y*inlay(q.xz)+w.z*inlay(q.xy-.613);
}
fn forgeCards(p:vec3f,r:vec3f,w:f32)->vec3f{
    let side=max(.07,abs(r.x));
    let d=(7.531-sign(r.x)*p.x)/side;
    let y=p.y+d*r.y;
    let z=p.z+d*r.z;
    let spread=1.19*w*(1.+.117*d);
    let vents=fract(z/5.417+.5);
    let panes=smoothstep(.031,.137,min(vents,1.-vents));
    let streak=exp(-s2((y-3.59)/(.137+spread)))*(.31+.69*panes);
    let top=smoothstep(5.71-spread,6.617+spread,y)
           *(1.-smoothstep(10.47-spread,11.31+spread,y));
    let hot=exp(-s2((y-2.27)/(.44+.71*spread)));
    let tape=exp(-s2((r.y-.831)/(.029+.231*w)));
    let cool=vec3f(.413,.71,1.)*(top*(.43+.71*panes)+.673*tape);
    let fire=vec3f(1.41,.481,.167)*(.29+.91*panes)*(hot+.31*streak);
    return (.061*vec3f(.49,.67,.91)+cool+fire+1.11*streak)*(.97-.53*w);
}
fn foundrySurface(s:Surf,ob:Object,V:vec3f,face:vec3f)->Buffers{
    let tag=ob.detail.w;
    let p=s.p;
    let frame=mat3x3f(normalize(ob.m[0].xyz),normalize(ob.m[1].xyz),normalize(ob.m[2].xyz));
    let q=transpose(frame)*(p-ob.m[3].xyz);
    let local=transpose(frame)*face;
    var weight=local*local;
    weight=weight*weight*weight;
    weight/=max(.001,dot(weight,WHITE));
    let grain=forgeGrime(q*.611,weight);
    let bloom=forgeGrime(q*.129+.197,weight);
    let scaleMix=forgeGrime(q*.311+.51,weight);
    let wide=veil(.479*q+.311);
    let grainPlane=select(select(q.xy,q.zy,weight.x>weight.z),q.xz,weight.y>.51);
    let scuff=inlay(grainPlane*vec2f(.147,3.713)+.147*wide.xy);
    let brush=inlay(grainPlane*vec2f(3.14,.051)+.0017*grain.rg);
    let streak=inlay(grainPlane*vec2f(.029,2.117)+.017*bloom.br);
    let sampleSize=max(length(dpdx(q)),length(dpdy(q)));
    let fidelity=1.-smoothstep(.007,.039,sampleSize);
    let scratch=smoothstep(.741,.889,scuff.b*.68+.32*grain.r);
    let pitting=smoothstep(.591,.741,.347*scaleMix.b+.311*grain.g+.342*bloom.r);
    let worn=smoothstep(.99,1.103,s.ao);
    let deposit=smoothstep(.481,.843,.45*bloom.r+.23*scaleMix.b+.32*wide.r);
    let damp=smoothstep(.361,.779,.47*brush.r+.317*scaleMix.b+.213*grain.g);
    let wear=ob.detail.z;
    let density=.29+.691*wear;
    let pit=clamp(1.-s.ao,.0,.67);
    var base=ob.pigment.xyz;
    var metal=ob.pigment.w;
    var rough=ob.detail.x;
    var light=base*ob.detail.y;
    var relief=.093;
    var tangent=grain.rgb-.5+.47*(scaleMix.rgb-.5);
    let dust=.19*(wide.r-.47)+.27*(bloom.b-.51)+.43*(grain.r-.517);
    base*=1.+density*dust;
    if tag==481. || tag==482. || tag==487. || tag==489. {
        let painted=tag!=481.;
        let rustMask=smoothstep(.647,.817,deposit*.267+grain.b*.316+bloom.g*.237+brush.b*.197);
        let streaks=smoothstep(.41,.761,.411*brush.r+.19*scuff.r+.399*wide.b);
        let flake=smoothstep(.487,.739,.331*grain.g+.413*scaleMix.r+.256*bloom.b+.37*worn+.31*pit);
        let chip=fidelity*sat(.79*flake+.47*scratch+.477*pitting);
        let raw=mix(vec3f(.097,.109,.114),vec3f(.51,.473,.387),.37+.39*grain.r);
        let exposed=density*chip*select(.387,.937,painted);
        if tag==487. {
            let paint=smoothstep(.371,.447,fract(6.*s.uv.x+.697*s.uv.y));
            let edge=smoothstep(.39,.491,max(abs(s.uv.x-.5),abs(s.uv.y-.5)));
            base=mix(vec3f(.013,.014,.017),base,paint*(1.-edge));
        }
        if tag==489. {
            // Machinist's calibration ticks, witness stripe and plate screws.
            let st=s.uv;
            let tick=graticule(vec2f(24.,1.)*st,.121).x;
            let line=step(.51,st.y)*step(st.y,.913)*tick*step(.17,st.x);
            let low=step(.16,st.y)*step(st.y,.391)*graticule(st*vec2f(11.,1.),.337).x;
            let badge=1.-smoothstep(.159,.211,length((st-vec2f(.086,.631))*vec2f(4.,1.)));
            base*=.081+.827*sat(line+low+badge);
        }
        base*=.907+.071*streaks+.213*damp-.27*deposit-.24*pit;
        base=mix(base,raw,exposed);
        base=mix(base,vec3f(.157,.059,.019),rustMask*density*.814);
        metal=mix(metal,.839,exposed);
        rough+=.113*deposit+.143*rustMask-.193*exposed-.143*damp;
        relief+=.146*chip+.077*pitting;
        tangent+=vec3f(pitting,-pitting,.0)*.417;
    }
    if tag==483. || tag==485. {
        // Ground stock retains fine transverse cutter marks and dark oil.
        let turned=(.61*streak.r+.31*scuff.b+.08*scaleMix.g)-.51;
        let stain=smoothstep(.517,.77,bloom.g*.49+scaleMix.b*.19+brush.r*.32);
        base*=.971+.447*turned-.39*stain;
        base+=vec3f(.047,.051,.056)*scratch;
        rough+=.253*turned+.119*stain-.037*damp;
        tangent+=vec3f(turned,.47*turned,-turned);
        relief=.119;
    }
    if tag==493. {
        // A fired refractory sleeve between the gas cup and the jacket.
        let band=smoothstep(.911,1.079,-q.y+.043*(wide.r-.47));
        let oxide=smoothstep(.53,.87,grain.r*.41+scaleMix.b*.591);
        base*=.931-.361*band-.57*oxide;
        base=mix(base,vec3f(.211,.133,.079),.591*deposit*band);
        rough+=.21*oxide-.13*damp;
        relief=.119;
    }
    if tag==494. {
        // Circumferential lapping marks and temper colour on the spindle.
        let temper=veil(vec3f(.49,2.13,.49)*q+.031*grain.bgr);
        let turn=sin(q.y*819.+.31*temper.g)*fidelity;
        let soot=smoothstep(.961,1.179,-q.y+.113*(wide.r-.47));
        let stain=smoothstep(.17,.731,deposit*.397+temper.b*.613);
        let damaged=soot*stain;
        base*=.911+.133*turn;
        base=mix(base,vec3f(.147,.094,.071),damaged);
        base=mix(base,vec3f(.11,.137,.233),s2(stain)*.479);
        rough+=.19*damaged-.131*damp+.037*turn;
        tangent=vec3f(turn*.193,streak.r-.5,.13*turn)+grain.bgr-.5;
        relief=.081;
    }
    if tag==484. {
        let rib=sin(237.71*q.y+241.*q.x-171.*q.z);
        let wrap=sin(431.*q.y-379.*q.x+213.*q.z);
        let raised=rib*wrap*fidelity;
        base*=.941+.26*raised;
        tangent+=vec3f(.21,-.19,.11)*raised;
        rough+=raised*.061;
        relief=.139;
    }
    if tag==490. {
        let lattice=graticule(p.zy*vec2f(.867,.691),.067);
        let mask=.89-.71*max(lattice.x,lattice.y);
        light*=mask*(.451+.67*bloom.b+.119*brush.r);
        base*=.211;
    }
    if tag==492. {
        let flicker=veil(.411*p+vec3f(.1,-.971,.31)*c.eye.w);
        let baffle=graticule(p.zy*vec2f(11.13,3.713),.131);
        let brake=.81+.27*hash(floor((p.z+.731)*1.13));
        let soot=.91-.43*deposit-.47*baffle.x;
        light*=brake*soot*(.311+1.471*flicker.b+.337*bloom.r)*vec3f(1.47,.97,.761);
    }
    if tag==491. {
        // Stamped diamond plate. Offset alternate rows of elongated
        // lozenges and let scraped highlights break up their silhouette.
        let uv=p.xz*vec2f(9.71,13.07);
        let panel=graticule(p.xz*vec2f(.791,.617),.017);
        let cut=max(panel.x,panel.y);
        let side=select(-1.,1.,fract(.5*floor(uv.x)+.5*floor(uv.y))>.1);
        let r=fract(uv)-.5;
        let v=vec2f(r.x+side*r.y,.87*r.y-side*r.x);
        let rise=abs(v.x)*1.51+abs(v.y)*6.13;
        let distanceAA=.087+length(fwidth(uv))*.871;
        let mask=1.-smoothstep(.817-distanceAA,1.017+distanceAA,rise);
        let bump=mask*(1.-smoothstep(.11,.41,distanceAA));
        base*=(1.-.67*cut)*(.547+.387*bump);
        rough=.791-.31*deposit-.133*bump;
        tangent+=vec3f(-side,.0,.87)*sign(v.y)*bump*.73;
        relief=.197;
    }
    let index=u32(clamp(ob.motion.x,.0,3.));
    let arc=c.aux[index+1u];
    let rel=p.xz+vec2f(.0,c.aux[0].z*ob.motion.x);
    let radius=length(rel);
    let relArc=arc.xz+vec2f(.0,c.aux[0].z*ob.motion.x);
    // Heat is deposited in the rotating material frame. A shutdown
    // leaves a cooling line carried by the platen instead of moving a
    // second heat source with the retreating nozzle.
    if tag==488. || tag==485. {
        let t=c.aux[0].x;
        let station=ob.motion.x;
        let sector=u32(station)%4u;
        let start=select(select(-3.2,.713,sector==1u),1.651,sector==3u);
        let stop=select(t,min(t,1.107),sector==2u);
        let live=smoothstep(start-.041,start,t)*(1.-smoothstep(.0,.049,t-stop));
        let intensity=select(arc.w,live,station>3.5);
        if tag==488. { light*=intensity; }
        if tag==485. {
            let sense=select(ob.motion.y,1.,station==1.);
            let remote=.763*sin(.836*stop+2.013*station)-.781*(t-stop);
            let pivot=select(atan2(relArc.x,relArc.y),remote*sense,station>3.5 || stop<t);
            let angle=atan2(rel.x,rel.y);
            let delta=sense*(pivot-angle);
            let behind=atan2(sin(delta),cos(delta));
            let speed=clamp(.781+select(sense*c.aux[5][index],
                         .638*cos(.836*stop+2.013*station),station>3.5),.241,1.57);
            let travel=clamp(speed*(stop-start),-.111,3.141);
            let width=radius-c.aux[0].y;
            let turn=199.*atan2(q.x,q.z)+473.*width;
            let ripple=sin(turn)*(1.-smoothstep(.917,3.311,fwidth(turn)));
            let crest=exp(-s2(width*61.));
            let arcBody=smoothstep(-.037,.009,behind)*(1.-smoothstep(travel,travel+.031,behind));
            let decay=exp(-2.191*(max(.0,behind)/speed+t-stop));
            let heat=arcBody*decay;
            light+=vec3f(9.71,.711,.074)*crest*heat*(1.+.139*ripple);
            light+=vec3f(4.713,2.63,.379)*s2(s2(heat))*crest;
            base*=.519+.197*ripple-.19*heat;
            relief=.37;
            tangent+=.71*crest*vec3f(.61,-.27,.53)*ripple;
        }
    }
    rough=clamp(rough+.097*wear*(grain.b-.47),.119,.913);
    var n=normalize(face+fidelity*relief*(frame*tangent));
    if dot(n,V)<.003 {n=face;}
    let F=mix(vec3f(.041),base,metal);
    let diffuse=(1.-metal)*base;
    let alpha=s2(s2(rough));
    // Interior lighting is local. Fade the directional term into the
    // dark nave before reaching the edge of its finite shadow frustum.
    let shadowUv=sunuv(p);
    let extent=min(shadowUv,WHITE-shadowUv);
    let edge=min(min(extent.x,extent.y),extent.z);
    let visibility=occulted(p,n)*smoothstep(.0,.157,edge);
    let fres=F+(max(vec3f(1.-rough),F)-F)*p5(sat(1.-dot(n,V)));
    let refl=reflect(-V,n);
    let deck=smoothstep(.09,1.037,p.y);
    let occ=clamp(s.ao*(.641+.314*deck-.097*deposit),.211,1.);
    let sky=mix(vec3f(.091,.059,.041),c.sky.xyz,.611+.377*n.y);
    let bounce=diffuse*sky*c.key.w+fres*forgeCards(p,refl,rough)*c.tick.w;
    var rgb=bounce*occ;
    rgb+=brdf(c.sun.xyz,V,n,F,alpha,diffuse)*visibility*c.key.xyz;
    for(var i=0;i<6;i++) {
        let lamp=c.lamps[2*i];
        let energy=c.lamps[2*i+1].rgb;
        if vmax(energy)<=.0 {continue;}
        let d=lamp.xyz-p;
        let ds=max(.00001,dot(d,d));
        let size=sat(lamp.w*inverseSqrt(ds));
        let exposed=lampVisibility(i,p+.0011*n);
        rgb+=brdf(normalize(d),V,n,F,alpha+s2(size),diffuse)*energy*exposed/(ds+s2(lamp.w));
    }
    // Warm caged lamps on the left catwalk and cool work lights on
    // the opposite bank, supported by the same girders as the fixtures.
    let pitch=c.aux[0].z;
    let side=sign(p.x);
    let localZ=p.z-select(-.731,.571,side>.0);
    let bulb=vec3f(5.237*side-p.x,3.673-p.y,-pitch*(fract(localZ/pitch+.5)-.5));
    let rate=dot(bulb,bulb);
    let falloff=s2(sat(1.-rate/31.))*(1.-smoothstep(3.617,3.937,p.y));
    let cage=select(vec3f(27.1,8.17,2.117),vec3f(8.7,13.1,17.1),side>.0);
    let spot=brdf(normalize(bulb),V,n,F,alpha+.177/(.11+rate),diffuse);
    rgb+=cage*spot*falloff*occ/(.79+rate);
    if tag==491. {
        let k=floor(-p.z/pitch+.5);
        let sideX=select(-3.186,3.186,fract(.5*k)>.1);
        let clear=abs(vec2f(p.x-sideX,p.z+pitch*k))-vec2f(.866,.844);
        let footing=length(max(clear,vec2f(.0)));
        let gap=min(min(footing,abs(p.x)-1.731),abs(abs(p.x)-5.817)-.44);
        rgb*=.211+.789*smoothstep(-.037,.427,gap);
    }
    let torchNear=arc.xyz-p;
    let d2=dot(torchNear,torchNear);
    let reflected=vec3f(.017,.041,.067)*arc.w/(.059+d2);
    rgb+=reflected*diffuse*occ;
    return Buffers(vec4f(max(ZERO,rgb+light),1.),vec4f(n*.5+.5,rough));
}
// The husk folds around each floret. Its veins follow the local surface
// as it turns in the wind. The amber endosperm is visible at open seams.
fn ripeEar(s:Surf,ob:Object,V:vec3f,n:vec3f)->Buffers{
    let tag=ob.detail.w;
    let close=tag>=535.;
    let st=s.uv;
    let uv=st*vec2f(.337,.091)+vec2f(.127,.313);
    let papery=inlay(uv);
    let flecks=inlay(.39*st+.013*papery.br);
    let streak=inlay(st*vec2f(1.47,.117)+papery.gb*.013);
    let behind=pow(sat(dot(-V,c.sun.xyz)),3.);
    let part=sat(dot(V,n));
    let rim=pow(1.-part,1.77);
    let solar=occulted(s.p,n);
    let sun=select(.107+.893*solar,.551+.449*solar,close);
    var hue=ob.pigment.xyz;
    let green=smoothstep(.57,.839,.43*papery.r+.57*streak.g);
    let edge=s2(s2(abs(st.x-.5)*2.));
    let stripe=.5+.5*cos(31.73*st.x+.83*papery.r);
    let thin=smoothstep(.161,.957,st.y);
    let dirt=.231*(flecks.g-.5)+.471*(streak.r-.5)+.237*(papery.r-.5);
    var thinness=.317;
    var occlusion=clamp(s.ao,.137,1.);
    if close {
        if tag==535. {
            let fibre=graticule(vec2f(9.71,1.)*st+.017*papery.rg,.066).x;
            let veins=graticule(vec2f(21.3,1.)*st+.137*papery.rg,.073).x;
            let root=mix(vec3f(.151,.049,.007),vec3f(.737,.419,.107),thin);
            hue=mix(root,vec3f(.971,.763,.39),sat(.137*fibre+.051*stripe+.311*edge));
            hue=mix(hue,vec3f(.341,.277,.073),.37*green);
            hue*=.617+.291*stripe+.173*fibre+.191*veins;
            occlusion*=.631+.293*thin+.163*abs(st.x-.5);
            thinness=.083+.219*thin+.31*edge;
        }
        if tag==537. || tag==539. {
            thinness=.493;
            hue*=.71+.397*thin;
        }
        if tag==536. {thinness=.119;}
        if tag==538. {
            let veins=graticule(vec2f(7.11,1.)*st,.093).x;
            hue*=.669+.33*veins+.181*thin;
            thinness=.217;
        }
        hue*=1.+1.541*dirt;
    } else {
        let grain=tag==456.;
        let harvest=ob.motion.y;
        let yellow=mix(vec3f(.461,.217,.037),vec3f(.917,.581,.181),harvest);
        let glint=.913+.237*(ob.motion.x-.39)+.119*stripe+.37*dirt;
        hue=glint*yellow*select(.471,1.,grain);
        thinness=select(.239,.419,grain);
        occlusion*=.091+.909*smoothstep(.21,1.171,s.p.y);
    }
    let sky=mix(vec3f(.317,.139,.043),c.sky.xyz,.713+.249*n.y);
    let normal=normalize(n+select(.031,.153,close)*(streak.rgb-.5));
    let wax=brdf(c.sun.xyz,V,normal,vec3f(.043),.069,hue);
    let grain=vec3f(1.,.693,.331)*hue*(.331+1.531*behind);
    let halo=pow(sat(dot(-V,c.sun.xyz)),11.)*rim;
    let scatter=(grain*(.31+thinness*1.471)+vec3f(1.,.781,.491)*halo*thinness)*sun;
    let glow=vec3f(.417,.219,.119)*rim*thinness;
    let ambient=sky*hue*c.key.w+vec3f(.171,.109,.063)*hue;
    let rgb=(ambient+scatter+glow+wax*c.key.xyz*sun)*occlusion;
    return Buffers(vec4f(max(ZERO,rgb),1.),vec4f(.5*n+.5,.673));
}
fn combineLight(s:Surf,ob:Object,V:vec3f,face:vec3f)->Buffers{
    let tag=ob.detail.w;
    let m=mat3x3f(normalize(ob.m[0].xyz),normalize(ob.m[1].xyz),normalize(ob.m[2].xyz));
    let local=transpose(m)*(s.p-ob.m[3].xyz);
    let tangent=transpose(m)*face;
    var w=tangent*tangent;
    w=w*w*w;
    w/=max(.001,dot(w,WHITE));
    let flakes=forgeGrime(local*.371,w);
    let rust=forgeGrime(local*.071+.221,w);
    let dry=forgeGrime(local*vec3f(.131,1.277,.53),w);
    let tile=select(select(local.xy,local.zy,w.x>w.z),local.xz,w.y>.7);
    let scratch=inlay(tile*vec2f(.133,3.737)+.021*dry.br);
    let etched=graticule(tile*vec2f(.617,.941),.009);
    let scar=max(etched.x,etched.y);
    let mottled=.71*(rust.g-.5)+.47*(flakes.r-.5)+.28*(dry.g-.5);
    let sharp=1.-smoothstep(.007,.057,max(length(dpdx(local)),length(dpdy(local))));
    let back=pow(sat(dot(c.sun.xyz,-V)),3.);
    let dirt=1.-smoothstep(.57,3.11,s.p.y);
    let soot=smoothstep(.357,.783,.44*dry.r+.56*rust.r);
    let wake=smoothstep(.439,.793,.57*scratch.b+.31*flakes.g+.12*rust.b);
    let wear=smoothstep(.981,1.117,s.ao);
    let chipped=sat(.97*wear+.391*wake+.77*smoothstep(.361,.699,mottled+.131));
    let brown=vec3f(.247,.103,.031);
    var base=ob.pigment.xyz*(.871+1.037*mottled);
    var rough=ob.detail.x+.119*(flakes.r-.5);
    var metal=ob.pigment.w;
    var relief=.177;
    var light=ob.pigment.xyz*ob.detail.y;
    if tag==540. || tag==542. || tag==546. {
        if tag==546. {
            let hazard=smoothstep(.43,.48,fract(tile.x*3.1+tile.y*1.731));
            base=mix(vec3f(.017,.014,.013),base,hazard);
        }
        let painted=tag!=540.;
        base*=1.-.41*scar-.29*soot;
        base=mix(base,vec3f(.197,.181,.159),chipped*select(.371,.74,painted));
        metal=mix(metal,.817,chipped);
        rough+=.143*soot-.291*chipped;
        relief+=.211*chipped;
        base=mix(base,brown,.619*soot*chipped);
    }
    if tag==541. {
        let brush=.61*scratch.r+.39*dry.b;
        rough+=.211*(brush-.5);
        base*=.691+brush*.49;
        relief=.119;
    }
    if tag==547. || tag==548. {
        base*=.41+1.19*flakes.b;
        relief=.49;
    }
    if tag==544. {
        relief=.29;
        base*=.67+dry.g;
    }
    base=mix(base,vec3f(.37,.191,.081),dirt*(.047+.079*rust.g)+.197*soot*sat(face.y));
    let bump=m*(.673*flakes.rgb+.327*dry.bgr-.5);
    var n=normalize(face+relief*(.37+.63*sharp)*bump);
    if tag==543. {
        n=face;
        rough=.119+.217*soot;
        base=ob.pigment.xyz*(.39+.29*rust.g);
    }
    let shadow=occulted(s.p,n);
    let vis=.071+.929*shadow;
    let F=mix(vec3f(.041),base,metal);
    let diffuse=(1.-metal)*base;
    let edge=pow(sat(1.-dot(n,V)),4.);
    let fres=F+(max(vec3f(1.-rough),F)-F)*edge;
    let R=reflect(-V,n);
    let sky=smoothstep(-.17,.29,R.y);
    let sun=pow(sat(dot(c.sun.xyz,R)),127./(.47+rough));
    let amber=vec3f(1.0,.571,.213);
    let strip=exp(-s2((R.y-.041)/(.051+.37*rough)));
    let blue=vec3f(.257,.511,.871);
    let env=mix(amber*.31,blue*(.69+.73*sat(R.y)),sky)+strip*amber*.89;
    let contact=smoothstep(.17,1.37,s.p.y);
    let occlusion=sat(s.ao)*(.41+.59*contact)*(.877+.171*rust.g);
    let reflected=fres*(.57*env+5.413*sun*amber*vis);
    let ambient=mix(amber*.219,blue*.571,.611+.389*n.y);
    let alpha=s2(s2(clamp(rough,.091,.947)));
    var rgb=occlusion*(diffuse*ambient+.739*reflected);
    rgb+=brdf(c.sun.xyz,V,n,F,alpha,diffuse)*c.key.xyz*vis;
    rgb+=brdf(normalize(vec3f(.79,.481,.611)),V,n,F,alpha+.091,diffuse)*vec3f(.591,1.017,1.517)*occlusion;
    rgb+=vec3f(.511,.217,.071)*edge*back*vis;
    let visor=pow(sat(dot(normalize(R),normalize(vec3f(.37,.131,.91)))),47.);
    let side=pow(sat(dot(normalize(R),normalize(vec3f(.93,.31,-.27)))),117.);
    rgb+=fres*(.719*blue*visor+1.171*amber*side)*occlusion;
    if tag==543. {
        let film=veil(R*.31);
        let cloud=smoothstep(.517,.747,film.g);
        let reflection=mix(blue*.671,vec3f(1.,.817,.671),cloud);
        let body=mix(vec3f(.113,.066,.037),reflection,sky);
        let flare=pow(sat(dot(normalize(R),normalize(vec3f(-.37,.317,.887)))),137.);
        let dusk=smoothstep(-.241,.239,R.y+.27*(film.g-.5));
        let high=mix(vec3f(.091,.059,.037),vec3f(.091,.217,.34),dusk);
        let glint=exp(-s2((R.y+.081)/.033));
        let interior=.167+.331*smoothstep(-.441,.97,R.y);
        let pane=graticule(local.xy*vec2f(.691,.917),.009);
        rgb=base+interior*high+body*(.119+.411*edge);
        rgb+=.14*strip*vec3f(.671,.391,.17)+.93*flare*blue;
        rgb+=.113*glint*vec3f(.971,.719,.431)*(.23+.771*film.r);
        rgb*=.79+.149*flakes.r+.221*dry.g-.291*pane.x;
    }
    return Buffers(vec4f(max(ZERO,rgb+light),1.),vec4f(.5*n+.5,rough));
}
// BODY
    if c.fx.w==513. { return foundrySurface(s,ob,V,n); }
    if c.fx.w==512. && tag>=540. && tag<=548. {
        return combineLight(s,ob,V,n);
    }
    if c.fx.w==512. && ((tag>=535. && tag<=539.) || tag==456. || tag==457.) {
        return ripeEar(s,ob,V,n);
    }
    if tag>=451. {
        let local=c.aux[0].x;
        let outside=c.fx.w<=512.;
        let P=s.p;
        let R=reflect(-V,n);
        let id=f32(s.id);
        let sunVisibility=occulted(P,n);
        let incidence=sat(dot(n,V));
        let rim=1.-incidence;
        var transmission=ZERO;
        var emit=base*ob.detail.y;
        let grain=tag==456. || tag==457.;
        var ambientStrength=1.;
        if tag==451. || tag==461.{
            let uv=s.uv;
            let abrasion=grooveField(uv);
            let edge=smoothstep(.41,.499,max(abs(uv.x-.5),abs(uv.y-.5)));
            let metalTone=.41*(abrasion.x-.5)+.47*(patina.r-.5);
            base*=1.+ob.detail.z*metalTone;
            let maintenance=.11+.57*ob.detail.z;
            base=mix(base,vec3f(.467,.411,.337),abrasion.z*.176*edge*maintenance);
            rough=clamp(rough+.167*(abrasion.x-.5)+.071*abrasion.z,.071,.827);
            if outside {
                // Servicing seams have a small beveled lip. Wear is evaluated in
                // local coordinates so it stays on the skin through the rig motion.
                let at=uv*vec2f(3.,2.);
                let edgeAA=fwidth(at);
                let resolveFactor=1.-smoothstep(.059,.39,max(edgeAA.x,edgeAA.y));
                let seams=graticule(at,.011);
                let seal=max(seams.x,seams.y);
                let shine=graticule(at+.019,.006);
                let bolt=length((abs(fract(at)-.5)-.437)*vec2f(1.,1.43));
                let hole=(1.-smoothstep(.013,.026,bolt))*resolveFactor;
                let bushing=(1.-smoothstep(.025,.037,bolt))*resolveFactor;
                let drip=inlay(uv*vec2f(3.43,.67)+fract(id*.37));
                let streak=inlay(uv*vec2f(.43,11.31)+fract(id*.173));
                let grit=smoothstep(.57,.673,.33*patina.r+.29*drip.g+.38*streak.b);
                let fraction=fract(id*.618);
                base*=.737+.217*fraction+.23*drip.r;
                base*=1.-.49*seal-.34*hole-.13*bushing;
                base+=vec3f(.131,.16,.17)*(.21*max(shine.x,shine.y)+.41*(bushing-hole));
                let scratch=smoothstep(.591,.676,.671*streak.b+.329*drip.g);
                base=mix(base,vec3f(.37,.34,.31),(.051+.37*edge)*scratch*resolveFactor);
                let rust=smoothstep(.48,.79,drip.g)*(.079+.573*edge)*grit;
                base=mix(base,vec3f(.13,.041,.013),rust);
                rough=clamp(rough+.219*rust+.116*(drip.r-.47)+.061*seal,.09,.931);
                // The vehicles move but weathering is fixed to each
                // casting. Keep the raised edge cool and the sheltered
                // side of the panel warmer with oxidised residue.
                let frame=mat3x3f(normalize(ob.m[0].xyz),normalize(ob.m[1].xyz),normalize(ob.m[2].xyz));
                let localPoint=transpose(frame)*(P-ob.m[3].xyz);
                let tangent=transpose(frame)*n;
                var w=tangent*tangent;
                w*=w;
                w/=max(.001,dot(w,WHITE));
                let seedMetal=fract(id*.718+.331);
                let casing=forgeGrime(localPoint*.741+seedMetal,w);
                let dirt=forgeGrime(localPoint*.277-seedMetal,w);
                let scratches=inlay(uv*vec2f(.377,3.717)+.07*casing.rg);
                let paintLoss=smoothstep(.57,.74,.36*scratches.g+.41*dirt.r+.23*casing.b);
                let peeling=smoothstep(.573,.687,.47*scratches.g+.53*casing.r);
                let roughCast=.69*casing.r+.31*casing.b-.5;
                let scale=ob.detail.z;
                let corrosion=paintLoss*(.51+.91*edge)*scale;
                base*=.87+scale*(roughCast*.79+(dirt.r-.5)*.547);
                base=mix(base,vec3f(.041,.027,.017),corrosion*.813);
                base=mix(base,vec3f(.317,.337,.356),peeling*scale*(.18+.53*edge));
                let dusting=pow(sat(.331+.19*n.y+.271*roughCast+.391*(dirt.g-.5)),2.);
                base=mix(base,vec3f(.221,.117,.059),dusting*scale);
                rough=clamp(rough+.131*roughCast+.217*corrosion-.131*peeling+.119*dusting,.147,.871);
                let surfaceSlope=(drip.rg-.5)*.087+(patina.gb-.5)*.091;
                n=normalize(n+vec3f(surfaceSlope.x,surfaceSlope.y,-surfaceSlope.x)*resolveFactor
                          +frame*(casing.rgb-.5)*(.117+.167*corrosion));
            }
            if c.fx.w>=514. && tag==451. {
                let surfaceFrame=mat3x3f(normalize(ob.m[0].xyz),normalize(ob.m[1].xyz),normalize(ob.m[2].xyz));
                let q=transpose(surfaceFrame)*(P-ob.m[3].xyz);
                let tangent=transpose(surfaceFrame)*n;
                var w=tangent*tangent;
                w*=w;
                w/=max(.001,dot(w,WHITE));
                let micro=forgeGrime(q*.773+.671*fract(id*.37),w);
                let rub=forgeGrime(q*.267+.37,w);
                let scratch=forgeGrime(q*vec3f(.137,1.43,5.391)+.017*rub.rgb,w);
                let pat=(rub.r-.5)+.57*(micro.g-.5);
                let scale=ob.detail.z;
                let scrape=smoothstep(.647,.791,.33*micro.g+.67*scratch.b);
                let nacre=1.-smoothstep(.41,.671,metal);
                base*=.917+scale*(pat*.49+.211*(scratch.g-.5));
                base=mix(base,vec3f(.49,.43,.341),.153*scrape*scale);
                base=mix(base,vec3f(.861,.779,.603),.137*nacre);
                rough=clamp(rough+.191*pat+.087*scrape,.119,.714);
                let bump=(micro.rgb-.5)*.11+.073*(scratch.bgr-.5);
                n=normalize(n+surfaceFrame*bump*scale);
                ambientStrength=.807+.171*micro.g;
            }
            if tag==461. {
                let b=etch(P.xy*vec2f(.011,.71),.61);
                let grainField=veil(P*vec3f(.031,1.177,.331));
                let burl=sin(P.y*14.61+b.g*.717+grainField.r*7.31);
                base*=.67+.413*b.g+.47*grainField.g+.081*burl;
                rough=.181+.091*grainField.r;
            }
            if c.fx.w==511. {
                let skirt=1.-smoothstep(.0,3.713,P.y);
                let sand=veil(P*.213);
                let dirt=pow(sat(.69*skirt+.441*sand.r+.171*patina.r),2.71);
                base=mix(base,vec3f(.214,.121,.049),.47*dirt);
                rough+=.147*dirt;
            }
        }
        if tag==453. {
            let hot=mix(vec3f(1.,.207,.034),vec3f(1.,.589,.173),sat(dot(n,V)));
            let rank=clamp(round(-P.z/13.),-1.,20.);
            let lag=.027*(rank+1.)+.051*step(.0,P.x);
            let dark=1.-smoothstep(66.631+lag*.91,67.131+lag*.719,c.eye.w);
            emit=mix(emit,hot*4.137,.371)*dark*(.637+.041*sin(13.*local));
            base*=.071+.413*dark;
        }
        if tag==454. || tag==455. {
            let wet=inlay(.113*P.xz);
            let fine=inlay(.917*P.xz);
            let wind=veil(.031*P);
            let rubble=wet.r*.317+fine.g*.173+wind.g*.51;
            let ripple=.5+.5*sin(14.*P.z+2.17*P.x+3.711*wet.g);
            let trench=1.-smoothstep(.0,1.37,abs(abs(P.x)-17.716));
            let erosion=smoothstep(.361,.51,wet.b)*smoothstep(.49,.719,fine.b);
            let slope=1.-sat(n.y);
            base*=.437+.84*rubble+.143*ripple-.24*erosion-.241*slope;
            base*=1.-.517*trench;
            rough=.961;
            n=normalize(n+vec3f(fine.r-.5,0.,wet.g-.5)*.216);
        }
        if tag==458. {
            let at=P.xz;
            let lane=round((P.x-c.aux[1].x)/c.aux[1].y);
            let across=abs(P.x-(c.aux[1].x+lane*c.aux[1].y));
            let z=P.z-c.aux[1].z+abs(lane)*c.aux[1].w;
            let crop=smoothstep(5.631,6.737,z)+(1.-smoothstep(5.631,6.737,z))*smoothstep(5.731,6.197,across);
            let plough=inlay(at*vec2f(.419,.041));
            let straw=inlay(at*vec2f(2.017,.419));
            let roughness=inlay(at*.216);
            let wide=veil(P*.081);
            let clod=.51*roughness.b+.237*straw.r+.253*plough.g;
            let ruts=abs(across-2.341);
            let tire=(1.-smoothstep(.413,.71,ruts))*(1.-smoothstep(.261,1.497,z));
            let furrow=fract(P.z*3.411+ruts*1.471+.111*straw.r);
            let ridge=(1.-smoothstep(.079,.237,abs(furrow-.5)))*tire;
            let stub=smoothstep(.417,.791,.611*plough.b+.389*straw.g);
            let earth=vec3f(.137,.061,.023)*(1.-.411*tire+.473*ridge);
            let line=.41+.59*smoothstep(.13,.41,abs(fract(P.x*.413+wide.r*.173)-.5));
            let cut=mix(earth,vec3f(.617,.329,.097),stub*line*(1.-.891*tire));
            let far=smoothstep(27.,67.,length(at));
            let living=vec3f(.661,.337,.061)*(.19+.671*wide.g+.33*plough.r);
            base=mix(cut,living,mix(.07,.811,crop)+.139*far);
            base*=.43+.973*clod+.131*ridge+.091*line;
            n=normalize(n+vec3f(roughness.r-.5,.0,straw.g-.5)*.49);
            let vehicle=1.-smoothstep(2.19,3.717,across);
            let below=vehicle*(1.-smoothstep(3.21,6.313,abs(z+.571)));
            ambientStrength=.93-.67*below;
            transmission=vec3f(.171,.087,.013)*(.537+.49*wide.g)*(1.-below)*sunVisibility;
        }
        if grain {
            let mature=ob.motion.y;
            let tint=mix(vec3f(.517,.323,.037),vec3f(.917,.637,.179),mature);
            let blade=1.-smoothstep(.26,1.1,P.y);
            let gold=select(.523,1.,tag==456.);
            let floret=pow(sat(dot(n,V)),.71);
            let striping=sin(21.3*s.uv.y+ob.motion.x*6.28);
            let warmth=.61+.37*patina.b+.103*striping+.19*floret;
            base=gold*tint*warmth;
            let tipped=smoothstep(1.09,1.33,P.y);
            let glint=mix(vec3f(1.,.61,.167),vec3f(1.,.83,.47),tipped);
            let lightFromBehind=pow(sat(dot(-V,c.sun.xyz)),3.);
            let kernel=step(.73,ob.motion.w)*.131;
            transmission=glint*tint*(.14+1.447*lightFromBehind+kernel)*(.061+.939*sunVisibility)*gold;
            transmission+=glint*tipped*.317*lightFromBehind*rim*sunVisibility;
            ambientStrength=(.17+.83*(1.-blade))*(.41+.63*floret);
            rough=.667;
        }
        if tag==459. || tag==460. {
            let q=length(P.xz);
            let signal=.881+.119*sin(7.*q+24.*local);
            emit*=signal*(1.+.117*c.tick.y);
        }
        if tag==462. {
            let idx=i32(ob.motion.x);
            if idx>=0 && idx<=7 {
                let hit=c.aux[2u+u32(idx)/4u][u32(idx)%4u];
                emit=DAWN*hit*.399*pow(sat(sin(4.71*P.y+11.77*local)),3.);
            }
        }
        if tag==524. || tag==525. {
            let ebony=tag==525.;
            let surfaceFrame=mat3x3f(normalize(ob.m[0].xyz),normalize(ob.m[1].xyz),normalize(ob.m[2].xyz));
            let q=transpose(surfaceFrame)*(P-ob.m[3].xyz);
            let band=fract(id*.38197);
            let grainField=veil(q*vec3f(.731,.391,.133)+band*.171);
            let ivory=inlay(vec2f(q.x*.416+.023*grainField.b,q.z*.016)+band);
            let tooth=inlay(vec2f(q.x*4.371+.031*grainField.r,q.z*.109));
            let tool=inlay(vec2f(q.x*1.173,q.z*.41)+band);
            let scratch=smoothstep(.641,.73,.77*tooth.r+.23*tool.b);
            let hue=.116*(ivory.b-.5)+.086*(tooth.r-.5)+.077*(band-.5);
            let root=1.-smoothstep(-2.51,2.117,P.z);
            let sides=1.-sat(n.y);
            base*=1.+hue-.177*root-.13*sides;
            base=mix(base,vec3f(.151,.123,.119),select(.023,.043,ebony)*scratch);
            let dull=.059*scratch+.097*(tool.g-.5)+.111*root+.129*sides;
            rough=clamp(select(.239,.184,ebony)+dull,.121,.614);
            let burnish=vec3f(ivory.r-.5,.067*ivory.g,tooth.r-.5);
            n=normalize(n+.027*surfaceFrame*burnish);
            var ambientKey=1.;
            for(var side=0;side<2;side++){
                for(var i=0;i<4;i++){
                    let channel=i32(i);
                    let strike=c.aux[2+side][channel];
                    let air=c.aux[1+3*side][channel];
                    let padY=-.921*strike+.781*air;
                    let headX=2.337*(f32(i)-1.5);
                    let tip=vec3f(select(headX,-9.*2.337-headX,side==1),padY,select(3.271,2.71,i==1));
                    let sep=P-tip;
                    let d=dot(sep,sep);
                    ambientKey*=1.-.77*exp(-d*1.79)-.131*exp(-d*.137);
                }
            }
            ambientStrength=.71*ambientKey;
            base*=.19+.81*ambientKey;
        }
        if tag==527. {
            let flakes=inlay(2.73*P.xz);
            let field=veil(.71*P);
            base*=.43+.777*flakes.r+.571*field.b;
            transmission+=.14*base*sunVisibility;
        }
        if tag==528. {
            let horizon=smoothstep(-.037,.041,R.y);
            let straw=vec3f(.311,.137,.026)*(.437+.317*patina.r);
            let sky=vec3f(.077,.163,.241)*(.713+sat(.31-R.y));
            let sun=pow(sat(dot(R,c.sun.xyz)),211.);
            let beam=exp(-s2((R.y-.041)*31.));
            transmission+=mix(straw,sky,horizon)*(.074+.411*rim)+DAWN*(.071*beam+sun);
        }
        if tag==526. {
            let fibre=inlay(P.xy*vec2f(.79,2.27));
            base*=.78+.71*fibre.g;
            transmission+=.431*base*rim*rim;
        }
        if tag==463. {
            // Light through a red, pleated and slightly translucent membrane.
            // Fine venation diverges toward the lip. The petal occludes its
            // neighbours in the real sun and both area-light shadow maps.
            let st=s.uv;
            let k=ob.motion;
            let layer=k.x/7.;
            let a=st.x-.5;
            let t=st.y;
            let lip=smoothstep(.747,.996,t);
            let edge=smoothstep(.941,1.,t);
            let vein=a*(.793+.31*t)+.014*sin(7.*t+k.z+11.*a)+.004*patina.r;
            let bundle=vec2f(vein,.191*t)+k.w;
            let cloth=inlay(.361*bundle);
            let cells=inlay(2.71*st+11.*k.w);
            let fibre=inlay(bundle*vec2f(1.84,.319)+.017*cloth.bg);
            let ribs=sin(59.3*vein+2.*k.z+.94*cloth.g);
            let seams=pow(sat(.51+.49*sin(143.1*vein+.733*cloth.b)),9.);
            let velvet=pow(sat(dot(normalize(s.n),n)*.477+.523),2.);
            let ridges=(.43*cloth.g+.25*fibre.r+.23*cells.g+.09*seams-.507);
            let detail=.946+.719*ridges+.057*ribs-.11*seams;
            let gapLight=.031+.969*smoothstep(.031,.731,s.ao);
            let cavity=smoothstep(.03,.63,s.ao);
            let speckle=inlay(st*5.387+.461*k.w);
            let papilla=.097*(speckle.g-.5)+.113*(cells.r-.5);
            let heart=mix(vec3f(.041,.00034,.0014),vec3f(.217,.00093,.0077),t);
            let silk=mix(vec3f(.321,.0014,.0047),vec3f(.437,.0024,.0093),t*t);
            let hue=mix(heart,silk,smoothstep(.27,.961,t));
            let sun=normalize(c.lamps[0].xyz-P);
            let cold=normalize(c.lamps[2].xyz-P);
            let lightA=lampVisibility(0,P+.00177*n);
            let lightB=lampVisibility(1,P+.00197*n);
            let basis=normalize(n+.063*(cells.rgb-.5)+.095*(fibre.rgb-.5));
            let warm=dot(basis,sun);
            let cool=dot(basis,cold);
            let ray=sat(1.-dot(basis,V));
            let translucency=pow(sat(.43-.57*warm),1.31);
            let sheen=pow(ray,3.)+.161*pow(sat(.5+.5*cool),7.);
            let fold=mix(.313,1.087,smoothstep(.17,.976,t))*(1.-.091*layer);
            let indirect=(.041+.099*velvet+.037*lip)*fold;
            let card=lightA*(.139+1.536*sat(warm)+.719*translucency);
            let theatre=.081+.919*smoothstep(-.627,2.911,(P.y-c.aux[2].y)*.73-.71*(P.x-c.aux[2].x));
            let transmitted=(.033+.533*translucency)*sunVisibility;
            let light=vec3f(1.,.693,.461)*(card+transmitted)+indirect+
                      vec3f(.691,.947,1.)*lightB*(.231+.593*sat(cool));
            let blood=mix(hue,hue*vec3f(.691,.596,1.84),k.w)*detail*(1.+papilla);
            let thin=mix(vec3f(.283,.0091,.021),vec3f(.771,.137,.073),k.w);
            let rimGlow=thin*(lip*.077+edge*.24)*(.117+.63*lightA+.79*sunVisibility+.47*lightB);
            let satin=mix(vec3f(.061,.007,.013),vec3f(.184,.016,.029),layer);
            let outer=vec3f(.913,.657,.411)*.191*pow(ray,7.);
            let silkSpec=(satin*(.17+.77*sheen)+outer)*(.071+.641*lightB+.37*lightA);
            let reflectance=vec3f(1.,.51,.59)*.029*edge*edge*edge;
            let scatter=.036+.873*gapLight+.25*lightA+.091*cavity;
            let color=fold*(blood*light*(.21+1.21*theatre)*scatter
                          +(reflectance+rimGlow*detail)*(.107+1.14*gapLight)*(.537+.79*theatre))
                       +silkSpec*(.137+.73*t)*(.183+.817*gapLight)*(1.+2.71*papilla);
            return Buffers(vec4f(color,1.),vec4f(.5*basis+.5,.714));
        }
        if tag==521. {
            let dew=sat(dot(n,V));
            let glint=pow(sat(dot(R,normalize(vec3f(-.561,.791,.327)))),71.);
            let crescent=pow(sat(dot(R,normalize(vec3f(.114,-.71,-.51)))),4.);
            let crest=pow(sat(dot(R,normalize(vec3f(.53,.71,.26)))),26.);
            let reflection=ICE*(.021+.211*p5(1.-dew))+.81*ICE*crest+DAWN*glint*4.731;
            let focus=vec3f(.491,.037,.043)*crescent;
            let water=vec3f(.193,.003,.011)*(.37+.63*dew)+reflection+focus;
            return Buffers(vec4f(water,1.),vec4f(.5*n+.5,.121));
        }
        if tag==464. || tag==522. {
            let st=s.uv;
            let ridge=abs(st.x-.5);
            let veins=graticule(vec2f(st.y*13.-ridge*2.7+.047*patina.b,st.x+.5),.037);
            let side=pow(sat(.5+.5*sin(st.y*77.37-ridge*17.73)),3.1);
            let leaf=inlay(st*.211+ob.motion.y*.917);
            let light=sat(.5+.5*dot(n,c.sun.xyz));
            let albedo=mix(vec3f(.019,.046,.0063),vec3f(.11,.193,.026),.27*side+.63*leaf.b);
            base=albedo*(.51+.537*leaf.g+.24*veins.x+.24*veins.y);
            if tag==522. {base=vec3f(.093,.137,.033);}
            transmission=base*(.31+.591*light)*sunVisibility;
            rough=.46;
        }
        let F0=mix(vec3f(.041),base,metal);
        let alpha=s2(s2(rough));
        let matte=base*(1.-metal);
        let fres=F0+(max(vec3f(1.-rough),F0)-F0)*p5(sat(1.-dot(n,V)));
        let env=studio(R,rough)+fieldRake(R,rough);
        let ambient=matte*c.key.w*mix(c.horizon.xyz,c.sky.xyz,.61+.39*n.y);
        var radiance=(ambient+env*fres*c.tick.w)*ambientStrength;
        radiance+=brdf(c.sun.xyz,V,n,F0,alpha,matte)*c.key.xyz*sunVisibility;
        if outside && tag==451. {
            let streak=pow(sat(.61+.39*dot(R,normalize(vec3f(.541,.77,.31)))),27.);
            let beam=exp(-s2((R.y-.191)/(.09+.411*rough)));
            let dark=pow(sat(1.-dot(V,n)),2.);
            radiance+=(.37*streak+.247*beam+.29*dark)*fres*vec3f(.347,.631,.941);
            radiance+=.193*DAWN*matte*sat(n.y+.361);
        }
        if outside && c.fx.w==511. {
            let edge=pow(sat(dot(R,normalize(vec3f(-.33,.217,-1.)))),27.);
            radiance+=edge*AMBER*.713*sunVisibility;
            let heat=1.-smoothstep(0.,2.73,P.y);
            radiance+=matte*heat*AMBER*.041;
        }
        if c.fx.w!=512. {
            for (var i=0;i<6;i++) {
                let lamp=c.lamps[2*i];
                let power=c.lamps[2*i+1].rgb;
                if vmax(power)<=.0 {continue;}
                let d=lamp.xyz-P;
                let ds=max(.00001,dot(d,d));
                let penumbra=min(1.,lamp.w*inverseSqrt(ds));
                let vis=lampVisibility(i,P+.00017*c.optics.y*n);
                radiance+=vis*brdf(normalize(d),V,n,F0,alpha+s2(penumbra),matte)*power/(ds+s2(lamp.w));
            }
        }
        return Buffers(vec4f(max(ZERO,radiance+emit+transmission),1.),vec4f(.5*n+.5,rough));
    }
