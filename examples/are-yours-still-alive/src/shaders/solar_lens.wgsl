// Both suns are evaluated at every sub-frame. Use object-relative impact
// coordinates so the same granules survive a move from orbit to the limb.
fn chromaticFire(temp:f32)->vec3f{
    return mix(vec3f(1.,.276,.053),vec3f(.591,.793,1.),smoothstep(.211,1.076,temp));
}

fn fusion(p:vec3f,t:f32,temp:f32,mu:f32)->vec3f{
    // Equatorial bands slip under the polar caps. The separate, slower
    // motion of the magnetic cells keeps filaments anchored at both ends.
    let x=yturn(p,t*(.057-.0091*p.y*p.y));
    let st=x*.369+vec3f(.196,.531,.721);
    let magnitude=veil(st);
    let warp=veil(.734*x+vec3f(.009*t,-.003*t,.119));
    let vortex=veil(1.37*x+.081*(magnitude.rgb-.5)+.0041*t);
    let chisel=.16*(warp.rgb-.5)+.057*(vortex.gbr-.5);
    let wave=veil(2.31*x+chisel+.211*magnitude.rgb-.0041*t);
    let surf=veil(4.713*x+chisel*2.7+.317*magnitude.brg+.007*t);
    let cells=veil(13.71*x+chisel*4.11);
    let pores=veil(24.11*x+.103*surf.gbr);
    let storm=pow(sat(.69*magnitude.r+.39*warp.r+.191*vortex.g),4.);
    let holes=smoothstep(.637,.891,.61*magnitude.g+.241*warp.r+.149*wave.r);
    let cloud=.47*wave.r+.31*surf.b+.17*cells.r+.05*pores.a;
    let filaments=1.-smoothstep(.0,.119,abs(wave.r+.53*vortex.b-.781));
    let lace=smoothstep(.28,.531,cloud)-smoothstep(.531,.659,cloud);
    let sheet=smoothstep(.217,.793,cloud);
    let grain=.31+.899*sheet+.46*(surf.b-.5)+.47*(cells.g-.5)+.33*(pores.a-.5);
    let body=(.41+.61*mu)*max(.039,grain)*(1.-.84*holes);
    let ribbons=1.71*storm*(.11+.36*filaments+.671*sheet)+.21*filaments+.137*lace;
    let flashes=pow(sat(storm+vortex.b-.417),7.)*3.1;
    let core=body*(.93+.63*magnitude.g+.71*vortex.b);
    let fire=chromaticFire(temp);
    let heat=sat(body*.74+storm*.43+.33*temp);
    let coal=mix(vec3f(1.,.069,.005),vec3f(1.,.491,.111),heat);
    let chroma=mix(coal,vec3f(.691,.863,1.),smoothstep(.61,1.193,temp));
    let network=.731*ribbons+1.29*exp(-19.*mu);
    let advect=.179*(magnitude.bgr-.5)+.113*(warp.gbr-.5);
    let sunspot=veil(x*.241+advect+.0041*t);
    let activeBelt=exp(-s2(3.21*(abs(x.y+.067*sunspot.g)-.39)));
    let dipole=veil(.611*x+advect+.034*vortex.gbr+.0031*t);
    let pole=.67*dipole.g+.23*sunspot.r+.1*wave.r;
    let spot=activeBelt*smoothstep(.601,.817,pole);
    let coreShade=1.-.86*spot*spot;
    let strand=veil(x*1.737+.34*dipole.rgb+.133*surf.bgr);
    let spirals=veil(x*6.37+.41*strand.brg+.317*dipole.gbr);
    let fibril=.47*strand.r+.37*spirals.b+.16*cells.r;
    let arch=exp(-s2((fibril-.469)*21.7));
    let bridge=exp(-s2((fibril-.601)*31.7));
    let filament=.11*arch+.21*bridge*pow(sat(dipole.r*1.217),3.);
    let laceFire=vec3f(1.,.61,.251)*filament*(.49+.87*activeBelt);
    let pressure=.796+.257*smoothstep(.119,.876,mu)+.071*sunspot.g;
    let faculae=pow(sat(.69*strand.r+.23*spirals.g+.377*sunspot.r),6.31)*activeBelt;
    let granule=1.169-.293*arch-.117*spirals.b+.184*(pores.a-.5);
    let flares=mix(DAWN,ICE,temp)*(flashes+.431*faculae);
    let detail=(chroma*core*pressure+fire*network)*granule*coreShade;
    let penumbra=mix(vec3f(1.,.537,.231),vec3f(.42,.771,1.),smoothstep(.41,.89,temp));
    let edge=mix(penumbra,WHITE,smoothstep(.043,.49,mu));
    return (detail+flares+laceFire)*edge;
}

// Bundles of magnetic field lines in the thin chromosphere. Polar cells
// repeat at the chart boundary. The separate slow and fast distortions
// move grains along one arch rather than replacing it with another.
fn prominences(p:vec3f,h:f32,t:f32)->f32{
    let st=p.xy+vec2f(p.z*.247,-p.z*.113);
    let angle=atan2(st.y,st.x+.000001);
    let drift=veil(p*.37+.007*t);
    let hot=veil(p*1.774+drift.rgb*.211-.013*t);
    let fine=veil(p*5.63+.29*drift.bgr+.009*t+h*.91);
    let life=sat((.731*drift.r+.321*hot.r-.183)*1.471);
    let ridge=.043*(hot.g-.5)+.013*(fine.r-.5);
    var ropes=.0;
    for(var i=0;i<3;i++){
        let group=f32(i);
        let x=(angle/TAU+.5)*11.+group*.317;
        let loc=floor(x);
        let phase=hash(loc-floor(loc/11.)*11.+group*.171);
        let radius=.031+.193*phase*phase;
        let w=(fract(x)-.5)*.571+.061*(hot.b-.5);
        let height=(h-.029)*(.96+.17*sin(t*.71+19.*phase));
        let strand=mix(.67,1.31,hash(.119+phase));
        let twist=.167*sin(w*17.61+phase*6.28+t*.47);
        let arc=length(vec2f(w+(.36+twist)*height,height*strand+radius*.17))-radius;
        let plasma=arc+.39*ridge+.017*(hot.g-drift.r);
        let intensity=.11+1.63*pow(phase,1.66);
        let halo=exp(-s2(plasma*41.7));
        let trace=exp(-s2(plasma*198.))+exp(-s2((plasma+.009)*381.));
        let fade=1.-smoothstep(.196,.271,abs(fract(x)-.5)*.571);
        ropes+=(.14*halo+.917*trace)*intensity*smoothstep(.214,.676,life)*fade;
    }
    let flames=(.31+.69*hot.r)*pow(life,4.)*exp(-h*(17.-9.3*fine.b));
    return ropes*(.43+.87*fine.g)+flames*2.47;
}

fn starLight(origin:vec3f,rd:vec3f,occ:f32,object:vec4f,energy:f32,temp:f32,t:f32)->vec4f{
    let eye=(origin-object.xyz)/object.w;
    let projection=-dot(eye,rd);
    if projection<.0 || occ<(.073*projection)*object.w{return vec4f(0.);}
    let foot=eye+rd*projection;
    let radius=length(foot);
    let high=max(.0,radius-1.);
    let normal=foot/max(.00001,radius);
    let flare=chromaticFire(temp);
    var rgb=ZERO;
    var cover=.0;
    let front=projection-sqrt(max(.0,1.-radius*radius));
    let obscured=occ/object.w<front;
    if(radius<1. && !obscured){
        let mu=sqrt(max(.0,1.-radius*radius));
        let pt=foot-rd*mu;
        rgb=fusion(pt,t,temp,mu);
        cover=1.;
    }
    if radius<8.167{
        let d0=veil(.231*normal+.011*t);
        let d1=veil(1.31*normal+.117*d0.bgr-.0031*t+high*.013);
        let d2=veil(4.361*normal+.286*d0.rgb-.019*t);
        let jet=veil(9.371*normal+.361*d1.gbr-.043*t+high*.27);
        let plume=pow(sat(.67*d0.r+.341*d1.r+.086*d2.b),3.7);
        let filaments=pow(sat(.461*d0.r+.251*d1.g+.437*d2.r),3.21);
        let sky=flare*(.037+.431*plume+.277*filaments);
        let glow=exp(-2.41*high)+.094*exp(-.51*high);
        let diffuse=exp(-4.17*high)*(.161+1.73*plume+.711*filaments);
        let brightRidge=exp(-s2((.61*d1.g+.39*d2.r-.544)*11.113))*(.267+jet.r);
        let curls=exp(-high*4.53)*(.11+brightRidge)*plume;
        let ribbon=sky*glow+flare*diffuse+mix(DAWN,ICE,temp)*curls*.761;
        if radius>.927 && !obscured {
            let wisp=exp(-s2((high-.017*jet.b)*47.))*smoothstep(.935,1.009,radius);
            rgb+=flare*wisp*(.213+.749*brightRidge);
        }
        let amplification=select(1.,.009+.014*exp(-high),obscured);
        rgb+=ribbon*amplification*select(1.,.141,radius<1.);
        if radius>.994 && high<.54 && !obscured{
            let fire=prominences(normal,high,t);
            let edge=exp(-high*36.7);
            rgb+=flare*(.811*edge+fire)+mix(DAWN,ICE,temp)*.137*fire;
        }
    }
    return vec4f(rgb*energy,cover);
}

// The large mirror returns light into the open hemisphere. Scattering in
// the coronal plasma brightens the gap between the pressure sail and star.
fn backlight(eye:vec3f,ray:vec3f,occlusion:f32,t:f32)->vec3f{
    let a=ballHit(eye,ray,3.98);
    if a.y<.0 || a.x>=occlusion {return ZERO;}
    let far=min(occlusion,a.y);
    let p=eye+ray*mix(a.x,far,.41);
    let w=normalize(p);
    let source=veil(.41*w+.01*t);
    let dust=veil(1.413*w+.119*source.rgb-.01*t);
    let region=smoothstep(.193,.88,w.x);
    let fade=smoothstep(.0,3.1,far-a.x);
    let braid=pow(sat(.341*source.b+.46*dust.g+.141),3.);
    return AMBER*(.041+.419*braid)*region*fade*c.aux[2].z;
}

// Tangent integral of a paraboloidal shock. In the engine frame ambient
// dust crosses the nose and advects along the two swept-back wings.
fn wind(eye:vec3f,ray:vec3f,occ:f32)->vec3f{
    let motion=c.aux[4].x;
    let k=.121;
    let a=k*max(.0001,dot(ray.yz,ray.yz));
    let b=ray.x+2.*k*dot(ray.yz,eye.yz);
    let s=clamp(-b/(2.*a),.0,occ);
    let p=eye+ray*s;
    let d=p.x+k*dot(p.yz,p.yz)-6.173;
    let travel=clamp(s-sqrt(max(.0,-d/a)),.0,occ);
    let shell=eye+ray*travel;
    let q=shell+vec3f(motion,.0,.0);
    let eddy=veil(q*vec3f(.034,.091,.091));
    let gas=veil(q*vec3f(.114,.27,.27)+.14*eddy.gbr);
    let ripples=veil(q*vec3f(.196,.671,.671)+.171*gas.rbg);
    let distortion=.67*(eddy.g-.5)+.37*(gas.r-.5)+.126*(ripples.g-.5);
    let density=.5*eddy.b+.36*gas.r+.14*ripples.g;
    let front=smoothstep(-18.,6.,shell.x);
    let d0=d+distortion*(1.413-.93*front);
    let broad=exp(-s2(d0*.73));
    let lacy=exp(-s2(d0*3.713));
    let dust=pow(sat(density+.13),3.);
    let shadow=smoothstep(.0,1.13,s)*smoothstep(.0,1.71,occ-s);
    let limb=shadow*front*(.19*broad+.43*lacy);
    let scattered=exp(-abs(d0)*.449)*.047;
    let colour=mix(vec3f(.241,.473,.861),vec3f(1.,.434,.149),smoothstep(.23,.89,front));
    var rgb=colour*dust*(limb+scattered);
    // Slipstream. Advect fine filaments through broader and slower eddies.
    let nearest=clamp(-dot(eye.yz,ray.yz)/max(.0001,dot(ray.yz,ray.yz)),.0,occ);
    let at=eye+ray*nearest;
    let tail=smoothstep(-.19,2.1,-at.x)*smoothstep(-26.,-3.,at.x);
    if tail>.0001 && length(at.yz)<10. {
        let v=vec3f((at.x+motion)*.037,at.yz*.163);
        let cloudy=veil(v);
        let hair=veil(v*vec3f(1.11,4.71,4.71)+.211*cloudy.brg);
        let dustField=veil(v*vec3f(1.47,11.,11.)+.14*hair.grb);
        let r=length(at.yz);
        let flare=pow(sat(.69*cloudy.r+.419*hair.g+.234*dustField.b),4.61);
        let band=exp(-s2((r-1.57+.137*at.x)*.53))+.161*exp(-r*.21);
        let wash=exp(-s2(r*.241))*.13;
        rgb+=mix(AMBER,DAWN,hair.r)*tail*(wash+.263*band)*flare;
    }
    return rgb*c.aux[2].z;
}

// A pair of conical plasma columns inside the induction rings. Evaluate
// successive chords across the column at its narrowest apparent diameter.
fn compress(eye:vec3f,ray:vec3f,occ:f32,t:f32)->vec3f{
    let flux=c.aux[2].z;
    if flux<.0001 {return ZERO;}
    let rel=eye-c.aux[3].xyz;
    let a=ballHit(rel,ray,2.44);
    let far=min(occ,a.y);
    if a.x>=far {return ZERO;}
    let stepLen=(far-a.x)/19.;
    var glow=ZERO;
    let jitter=ign(vec2f(c.resolution.w*17.78,19.776)+ray.xy*c.lens.x);
    for(var i=0;i<19;i++){
        let at=rel+ray*(a.x+(f32(i)+jitter)*stepLen);
        let q=xturn(zturn(at,.417),-1.137);
        let r=length(q.xy);
        let h=abs(q.z);
        let wavefront=smoothstep(.03,.527,t-2.057+.313*h);
        let shape=1.-smoothstep(1.749,2.371,h);
        let turn=atan2(q.y,q.x+.00001)*sign(q.z)+.611*h-.771*t;
        let groove=sin(turn*13.+.794*sin(4.271*h-6.718*t));
        let swoop=cos(turn*7.+.497*sin(7.*h+3.611*t));
        let cloud=veil(.413*q+.414*vec3f(.0,.0,sign(q.z))*t);
        let flare=veil(2.117*q+.241*cloud.brg+.031*t+vec3f(.0,.0,sign(q.z)*.641*t));
        let wobble=.113*(cloud.g-.5)+.073*(flare.b-.5);
        let core=.093+.191*smoothstep(.017,1.479,h)+wobble;
        let radius=.131+.69*h-.17*h*h+wobble;
        let arc=r-radius+.047*swoop;
        let edge=exp(-s2(arc*11.7));
        let ripples=exp(-s2((arc+.148-.047*groove)*19.))*pow(sat(.501+.47*swoop),2.);
        let plume=exp(-s2(r/max(.07,core)));
        let density=sat(.511*cloud.r+.719*flare.g);
        let fire=mix(vec3f(1.,.181,.037),DAWN,density);
        let light=vec3f(.519,.817,1.);
        let chroma=mix(fire,light,.74*wavefront);
        let line=sat(.5+.5*groove);
        let bridge=chroma*(.281+7.631*pow(line,5.))*edge+2.617*ripples*fire;
        let jet=light*plume*(1.17+2.117*wavefront);
        glow+=shape*(jet+bridge)*density*density*wavefront;
    }
    return glow*stepLen*flux*1.517;
}

fn veilLight(sensor:vec2f,pos:vec4f,energy:f32,temp:f32)->vec3f{
    let centre=c.vp*vec4f(pos.xyz,1.);
    if centre.w<=.0 {return ZERO;}
    let d=sensor-.5*vec2f(c.resolution.z,1.)*centre.xy/centre.w;
    let dist=length(d);
    let gain=energy*pos.w/centre.w;
    let tint=chromaticFire(temp);
    let axis=vec2f(d.x,d.y*117.);
    let streak=exp(-abs(axis.y)*1.878-abs(axis.x)*4.3)*smoothstep(.0,.871,c.aux[2].y);
    return gain*tint*(.027*exp(-dist*2.31)+.071*streak);
}

// BODY
    let time=c.aux[2].x;
    let occ=select(1.e20,length(p-c.eye.xyz),z<1.);
    if c.fx.w!=103. {
        let star=starLight(c.eye.xyz,sight,occ,c.aux[0],c.aux[1].x,c.aux[1].y,time);
        col=col*(1.-star.a)+star.rgb;
        col+=veilLight(sensor,c.aux[0],c.aux[1].x,c.aux[1].y);
        if c.fx.w==102. && star.a<.5 {
            col+=backlight(c.eye.xyz,sight,occ,time)+wind(c.eye.xyz,sight,occ);
        }
    }
