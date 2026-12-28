// Hull plating. Separate panel, die and fastener frequencies disappear
// gradually as their projected pitches fall below a pixel. Recessed markings
// vary in both scale and handedness from plate to plate.
fn silverPlate(uv:vec2f,id:f32)->vec4f{
    let addr=uv*vec2f(9.,19.)+vec2f(.17,.43);
    let dice=rnd(floor(addr)+id*7.);
    let local=fract(addr);
    let trim=graticule(addr,.009);
    let seam=max(trim.x,trim.y);
    let diag=abs(local.x-.5)+.46*abs(local.y-.5);
    let width=max(.00001,length(fwidth(addr)));
    let resolved=1.-smoothstep(.21,.89,width);
    let surround=resolved*(1.-smoothstep(.0,.08,abs(diag-.488)))*step(.84,dice.b);
    let deck=addr*vec2f(5.,3.);
    let bay=rnd(floor(deck)+id*13.);
    let bevel=graticule(deck,.033);
    let groove=max(bevel.x,bevel.y);
    let fascia=graticule(addr*vec2f(33.,21.),.071);
    let louvre=fascia.x*step(.81,bay.z);
    let fade=1.-smoothstep(.13,.41,width);
    let shade=mix(.84,.701+dice.r*.281,resolved);
    let joinery=.63*seam+.18*groove+.17*surround+.31*louvre;
    let finish=shade*(1.-joinery)*(1.+(.41*bay.r-.19)*fade);
    let service=hairline(local.y-.123,.013)*step(.41,dice.g);
    let seamLight=service*step(.97,dice.g)*resolved;
    let lines=graticule(deck*vec2f(13.,2.),.173);
    let tiny=hairline(fract(deck.y)-.49,.067);
    let windows=lines.x*tiny*step(.821,bay.g)*step(.73,dice.g);
    let rows=graticule(deck*vec2f(3.,1.),.196).x;
    let lines2=rows*service*step(.867,dice.r);
    return vec4f(finish,service,windows+seamLight+lines2*.63,fade*bay.b);
}

// Reflect the long hot edges of adjoining collectors, then the open sky.
// Broader lobes stand in for the reflected backs of the far-side housings.
fn silverEnvironment(r:vec3f,g:f32)->vec3f{
    let normal=normalize(vec3f(-.44,.91,.29));
    let axis=normalize(vec3f(.83,.19,-.11));
    let q=dot(r,normal);
    let across=dot(r,axis);
    let falloff=s2(g);
    let broad=exp(-s2((q-.26)/(.117+falloff)));
    let key=exp(-s2((q-.31)/(.019+falloff*.39)));
    let cold=exp(-s2((across+.491)/(.009+falloff*.24)));
    let bronze=exp(-s2((q+.371)/(.041+falloff*.81)));
    let roof=exp(-s2((r.y-.671)/(.023+falloff*.57)));
    let light=vec3f(.71,.847,1.)*(.023+.111*broad+.413*key+.581*cold+.281*roof);
    return light*(.46+.47*r.y+.31*r.z*r.z)+DAWN*.376*bronze;
}

fn stellarReflection(position:vec3f,n:vec3f,v:vec3f,r:vec3f,f:f32,rough:f32,
                     body:vec4f,power:f32,temp:f32,mirror:f32)->vec3f{
    let delta=body.xyz-position;
    let source=normalize(delta);
    let angular=clamp(body.w/length(delta),.001,.991);
    let facing=dot(n,source);
    let nl=sat((facing+.53*angular)/(1.+.53*angular));
    let a=length(r-source);
    let blur=.012+rough*rough*.97;
    let disc=1.-smoothstep(max(.0,angular-blur),angular+blur,a);
    let penumbra=exp(-s2(a/(.061+angular*1.54+blur)));
    let direct=disc*(2.61+2.7*mirror)+.86*penumbra;
    let irradiance=angular*angular*(1.34*nl+.061);
    let tint=mix(vec3f(1.,.392,.127),vec3f(.741,.894,1.),smoothstep(.31,.98,temp));
    let warm=tint*(irradiance+.031*angular*sat(dot(source,-v)));
    let patchRay=normalize(r-.817*source);
    let at=patchRay*vec3f(.331,.143,.271)+.018*c.aux[2].x;
    let haze=veil(at);
    let mark=veil(at*3.911+.113*haze.brg);
    let flare=mix(1.,.51+.537*haze.r+.313*mark.b,disc*(1.-smoothstep(.076,.27,rough)));
    return power*(warm+mix(tint,WHITE,.14*disc)*direct*(.74+.54*f)*flare);
}

// BODY
if tag>=201. && tag<=208. {
    let id=hash(f32(s.id)*.1961);
    let power=c.aux[1].x;
    let seconds=c.aux[2].x;
    let reserve=c.aux[2].w;
    let running=.011+.989*smoothstep(id*.67,id*.67+.29,reserve);
    if ob.detail.y>0. {
        let travel=.57+.43*sat(sin(9.*id+seconds*1.1));
        var level=(.71+.27*c.tick.y)*travel*running;
        if c.fx.w==103. && tag==203. && ob.params.z>.0 {
            let at=s.p-c.aux[3].xyz;
            let turn=atan2(at.y,at.x+.00001);
            let delay=ob.params.z+.064*id+.097*sin(turn*3.);
            let wave=seconds-1.339-delay;
            let bite=smoothstep(.0,.137,wave)*(1.-smoothstep(.19,.931,wave));
            let forced=c.aux[2].z*(.619+.371*sin(9.71*seconds+7.61*delay+turn));
            level=running*(.11+1.31*bite+.531*forced)*smoothstep(-.17,.083,wave);
            base=mix(base,vec3f(.413,.697,1.),smoothstep(2.877,3.531,seconds));
        }
        if tag==207. {
            let flux=c.aux[2].z;
            let r=length(s.p-c.aux[3].xyz);
            let wave=sin(seconds*17.+id*3.+r*7.1);
            level=flux*(.41+.36*wave)*(.31+1.63*id);
            base=mix(AMBER,ICE,id*.31);
        }
        if tag==208. {
            let age=seconds-ob.params.z;
            level=(.731+2.17*id)*(1.-smoothstep(.21,.811,age));
            base=mix(AMBER,DAWN,id);
        }
        let rgb=base*ob.detail.y*level;
        return Buffers(vec4f(rgb,1.),vec4f(n*.5+.5,rough));
    }
    let st=s.uv;
    let plate=silverPlate(st,id);
    let mirror=select(0.,1.,tag==206.);
    let dent=etch(st*.11+id,.067);
    let tile=rnd(floor(st*vec2f(9.,19.))+id);
    let dentDepth=mix(.049,.021,mirror);
    let deflect=.041*(dent.brg-.5)+dentDepth*(tile-.5)+.061*(patina.rgb-.5);
    let panel=st*vec2f(9.,19.)+vec2f(.17,.43);
    let baySeed=rnd(floor(panel)+id*7.);
    let size=max(length(fwidth(panel)),.0001);
    let spec=1.-smoothstep(.081,.314,size);
    let subdeck=fract(panel)-.5;
    let reveal=abs(subdeck)-vec2f(.377,.343);
    let mask=max(reveal.x,reveal.y);
    let fittings=step(.51,baySeed.x)*spec;
    let hatch=hairline(mask,.017)*fittings;
    let inset=(1.-smoothstep(-.02,.04,mask))*fittings;
    let latch=length(abs(subdeck)-vec2f(.319,.264));
    let bolts=(1.-smoothstep(.013,.052,latch))*fittings;
    let rib=graticule((st+id)*vec2f(311.,57.),.051).x*spec;
    let etching=etch(st*vec2f(.59,.069)+id,max(.0,log2(max(.001,size*11.))));
    let wear=(.31*etching.r+.46*patina.b+.23*etching.g-.5);
    let edgeN=vec3f(subdeck,hatch*.21)*(.257*bolts+.117*hatch+.041*inset);
    let normal=normalize(n+deflect+edgeN+.046*spec*(etching.rbg-.5));
    let nv=sat(dot(normal,V));
    let graze=p5(1.-nv);
    let R=reflect(-V,normal);
    let key=occulted(s.p,n);
    let polished=clamp(rough*(1.17-.37*plate.w),.073,.73);
    let edge=abs(dot(n,V));
    let highlights=silverEnvironment(R,polished);
    let directional=sat(dot(normal,c.sun.xyz));
    let frosted=exp(-s2(length(R-c.sun.xyz)/(.071+polished*.513)));
    let blue=vec3f(.56,.723,.937);
    let cool=blue*(.083*directional+frosted*1.37)*key;
    let reflected=highlights*(.111+.61*graze+.41*key+.117*mirror);
    var hot=stellarReflection(s.p,normal,V,R,graze,polished,c.aux[0],power,c.aux[1].y,mirror);
    if c.fx.w==103. {
        hot+=stellarReflection(s.p,normal,V,R,graze,polished,c.aux[3],c.aux[1].z,c.aux[1].w,mirror);
        let wireAxis=zturn(xturn(vec3f(.0,.0,1.),1.137),-.417);
        let pos=s.p-c.aux[3].xyz;
        let h=dot(pos,wireAxis);
        let station=2.267*sign(h)*wireAxis;
        let delta=station-pos;
        let intake=normalize(delta);
        let cap=.61*sat(dot(intake,normal))+1.71*exp(-s2(length(R-intake)*3.11));
        let phase=seconds-1.491+.127*sign(h);
        let waves=smoothstep(.0,.41,phase)*(1.-smoothstep(1.134,1.963,phase));
        hot+=mix(vec3f(1.,.317,.077),ICE,smoothstep(1.31,2.01,phase))*waves*cap/(.37+dot(delta,delta));
        hot+=ICE*.24*c.aux[4].z;
    }
    let tooling=1.-.33*hatch-.19*inset+.391*bolts-.119*rib+.223*spec*wear;
    let finish=plate.x*(.819+.381*patina.r)*tooling;
    let alloy=mix(base,vec3f(1.,.677,.341),.369*plate.y);
    let metalBase=mix(alloy,WHITE,.61*graze)*finish;
    var rgb=metalBase*(cool+reflected+hot+.006*blue);
    rgb+=mix(ICE,DAWN,id)*plate.z*running*(1.71+3.51*id);
    rgb+=blue*.019*graze*key;

    if c.fx.w==101. {
        let pole=length(s.p.xy);
        let turn=atan2(s.p.y,s.p.x+.00001);
        let engraved=smoothstep(.19,.727,pole)*(1.-smoothstep(5.491,7.417,pole));
        let phase=.5+.5*cos(turn*2.-seconds*1.73-pole*1.329);
        let trail=pow(phase,12.)*engraved*running;
        let louver=graticule(st*vec2f(171.,81.),.19);
        let bank=step(.63,baySeed.r)*louver.x*step(.23,baySeed.b)*spec;
        let bulb=bolts*step(.71,baySeed.g)+.37*bank*inset;
        rgb+=mix(vec3f(.937,.449,.163),ICE,id)*(.71+4.71*trail)*bulb;
        rgb+=AMBER*plate.z*trail*1.943;
        rgb+=AMBER*(.002+.027*graze)*trail;
    }
    if tag==204. {
        // Black optical glass with a faint caustic inside the lens.
        let q=normalize(s.p-ob.m[3].xyz);
        let rimLight=1.-smoothstep(.0,.341,edge);
        let highlight=exp(-s2(length(reflect(-V,n)-c.sun.xyz)*5.31));
        let halo=exp(-s2((length(q.xy)-.861)*63.));
        rgb=vec3f(.001,.002,.006)+.09*highlights*graze;
        rgb+=blue*(.021*sat(n.y)+.043*highlight);
        rgb+=AMBER*power*(.137*rimLight+.016*halo);
        let ring=length(q.xy);
        let radial=vec2f(atan2(q.y,q.x+.00001)*.15915494,ring);
        let slots=graticule(radial*vec2f(241.,27.),.077);
        let filament=hairline(ring-.79,.004)+.27*hairline(ring-.683,.003);
        let dim=smoothstep(.57,.74,ring);
        let signal=etch(radial*vec2f(1.47,.097),.7);
        let pin=slots.x*slots.y*pow(signal.r,3.)*dim;
        let caustic=exp(-s2((ring-.693-.071*sin(6.283*radial.x*3.+seconds*.913))*111.));
        let signalWave=p5(.5+.5*cos(radial.x*12.566+.69*seconds));
        let flex=smoothstep(.09,.47,ring)*signalWave;
        let ports=hairline(ring-.519,.009)+hairline(ring-.493,.0021);
        let darkGlass=vec3f(.273,.433,.731)*(.003+.043*rimLight+.016*pow(max(q.y,.0),5.));
        rgb+=darkGlass+.091*ICE*graticule(radial*vec2f(71.,1.),.117).x*ports*flex;
        rgb+=AMBER*(.041*filament+.31*pin+.049*caustic*flex)*(.41+.59*running);
    }
    return Buffers(vec4f(max(rgb,ZERO),1.),vec4f(n*.5+.5,rough));
}
