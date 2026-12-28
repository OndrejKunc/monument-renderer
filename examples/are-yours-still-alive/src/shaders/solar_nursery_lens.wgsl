// An old star losing its outer envelope to an artificial binary.
// Work in the three local frames (the old photosphere, the polar
// receivers and the growing star). No screen-space travelling mattes.
fn photosphericAsh(pt:vec3f,t:f32,view:vec3f)->vec4f{
    let q=yturn(pt,.093*t);
    let cell=veil(.121*q+.013*t+vec3f(.614,.045,.821));
    let bulge=veil(.402*q+.146*cell.brg+.031*t);
    let drag=.213*(bulge.rgb-.5)+.086*(cell.bgr-.5);
    let pits=veil(.983*q+drag+.027*t);
    let crust=veil(2.611*q+2.17*drag+.16*pits.gbr-.017*t);
    let slag=veil(7.711*q+3.46*drag+.11*crust.brg-.024*t);
    let fracture=.47*bulge.r+.31*pits.g+.159*crust.b+.063*slag.r;
    let fold=(fracture-.528)*1.76+.246*(cell.r-.5);
    let seam=1.109+.498*q.x-.241*q.y+.13*pt.z+.837*fold;
    let hot=1.-smoothstep(-.046,.249,t-seam);
    let running=exp(-s2((t-seam)*12.7));
    let coal=exp(-s2((t-seam-.23)*3.1));
    let incidence=sat(dot(pt,-view));
    let cellular=fusion(pt,t*1.63,.02,incidence);
    let amber=vec3f(1.,.181,.037);
    let fire=mix(vec3f(1.,.053,.009),vec3f(1.,.947,.781),hot*.85);
    let lightField=cellular*fire*(.623+.439*c.aux[4].x+.16*pt.x);
    let sparks=pow(sat(.69*crust.r+.429*slag.g+.101),6.);
    let frost=pow(sat(.51+pits.b-.67*bulge.g),2.);
    let current=amber*(.431+3.29*sparks)*(running*.743+.19*coal)+lightField*hot;
    let gas=(.671+.613*slag.r)*(.867+.277*crust.b);
    let scar=exp(-s2((fracture-.505)*44.91))*frost;
    let burn=exp(-max(.0,t-seam)*1.991);
    let heat=vec3f(1.,.147,.017)*(.231*scar+.39*sparks+.039*frost)*gas*burn;
    let halo=pow(1.-incidence,4.6);
    let facing=sat(dot(pt,normalize(c.aux[3].xyz-c.aux[0].xyz)));
    let late=smoothstep(1.61,2.51,t)*(1.-smoothstep(1.971,2.871,t))*facing*facing*(.039+.811*halo)*(.1+.71*slag.r);
    let ember=heat+late*vec3f(.171,.411,.771)+amber*burn*halo*.237;
    let opacity=1.-smoothstep(1.381+fold,2.411+.36*fold,t);
    return vec4f(current*opacity+ember*opacity,opacity);
}

// Ballistic expansion of a corrugated shell. Density is sampled in
// co-moving coordinates. The ionisation front overtakes the cool ejecta,
// so the closest and farthest limbs do not disappear together.
fn outerAtmosphere(eye:vec3f,rd:vec3f,occ:f32,t:f32,jitter:f32)->vec4f{
    let phase=smoothstep(.231,1.671,t);
    if phase<.001 {return vec4f(0.);}
    let dt=max(.0,t-.411);
    let r=1.+.427*dt+.15*(1.-exp(-dt*3.1));
    let chord=ballHit(eye,rd,r*1.621);
    let farSide=min(chord.y,occ);
    if farSide<=chord.x {return vec4f(.0);}
    let length0=(farSide-chord.x)/14.;
    var total=ZERO;
    var transparency=1.;
    let axis=normalize(vec3f(.48,.84,-.43));
    let t0=t*.037;
    for(var i=0;i<14;i++){
        let at=eye+rd*(chord.x+(f32(i)+jitter)*length0);
        let seedPoint=at/r;
        let d=length(seedPoint);
        if d<.54 || d>1.611 {continue;}
        let normal=seedPoint/d;
        let belt=dot(normal,axis);
        let envelope=.836+.349*belt*belt+.083*normal.x;
        let q=yturn(seedPoint,.089*t);
        let fluid=veil(.251*q+vec3f(.244,.673,t0*.57));
        let wake=veil(.691*q+.137*(fluid.bgr-.5)+t0*.47);
        let vortex=.16*(fluid.r-.5)+.19*(wake.g-.5);
        let h=d-envelope-vortex;
        let sheet=exp(-s2(h*14.19))+.217*exp(-s2((h+.143)*7.37));
        let shreds=veil(2.311*q+.29*fluid.brg+.178*wake.rgb-t0*.617);
        let lace=veil(5.711*q+.43*wake.rgb+.29*shreds.gbr-t0*.491);
        let ridge=.48*fluid.g+.331*wake.b+.211*shreds.r+.137*lace.r;
        let concentration=pow(sat(ridge-.067+.07*normal.x),3.);
        let edge=exp(-s2((h+.07*(lace.r-.5))*61.));
        let veins=exp(-s2((ridge-.719)*31.))*(.34+.87*lace.b);
        let density=concentration*(sheet*(.53+.78*veins)+.6*edge);
        let red=vec3f(1.,.132,.033);
        let pink=vec3f(.76,.11,.21);
        let blue=vec3f(.113,.452,1.);
        let tint=smoothstep(-.03,.181,h+.117*normal.y+.14*(wake.r-.5));
        let plume=mix(mix(red,pink,smoothstep(.85,2.9,t)),blue,tint);
        let dose=length0*phase/(r*r)*(.69+.23*normal.x);
        let lit=smoothstep(2.943,3.573,t)*(.513+.47*normal.x);
        let refire=blue*lit*(1.9+3.73*c.aux[4].z);
        let behind=scatterFalloff(t,at.z);
        total+=transparency*(plume*(1.391+1.861*phase)*behind+refire)*density*dose;
        transparency*=exp(-density*3.111*dose);
    }
    return vec4f(total,1.-transparency);
}

fn scatterFalloff(t:f32,z:f32)->f32{
    return .171+.829*exp(-.51*max(.0,t-.837+.143*z));
}

fn ashes(eye:vec3f,view:vec3f,occ:f32,t:f32,jitter:f32,sky:vec3f)->vec3f{
    let a=c.aux[0];
    let rel=(eye-a.xyz)/a.w;
    let far=occ/a.w;
    let proj=-dot(view,rel);
    let foot=rel+view*proj;
    let impact=length(foot);
    let n=foot/max(.00001,impact);
    let front=proj-sqrt(max(.0,1.-s2(impact)));
    var rgb=sky;
    var stop=far;
    if front<far && impact<1. {
        let sphere=foot-view*sqrt(max(.0,1.-s2(impact)));
        let core=photosphericAsh(sphere,t,view);
        rgb=sky*(1.-core.a)+core.rgb;
        stop=min(far,front+(1.-core.a)*4.14);
    }
    if impact<4.7 && proj<far+.1 {
        let high=max(.0,impact-1.);
        let k=veil(n*.31+.013*t);
        let h=veil(n*.837+.17*k.rgb+.023*t);
        let wave=veil(n*3.731+.23*h.brg+.091*high-.071*t);
        let lag=.11+.911*n.x-.49*n.y+.37*(k.r-.5)+.233*(h.b-.5);
        let alive=1.-smoothstep(.644,1.83,t-.616*lag);
        let fire=vec3f(1.,.271,.071)*alive;
        let outer=pow(sat(.522*k.g+.346*h.b+.331*wave.r),3.7);
        let radial=exp(-3.436*high)*(.073+1.731*outer);
        let haze=exp(-2.41*high)*(.067+.271*wave.b)*outer;
        rgb+=fire*(.931+.531*c.aux[4].x)*(haze+radial)*smoothstep(.88,1.061,impact);
        if impact>=.99 && high<.63{
            let flares=prominences(n,high,t*2.091);
            let prominence=flaringChromosphere(n,high,t);
            rgb+=fire*((.314+wave.g)*flares+.73*prominence+.541*exp(-high*27.));
        }
    }
    let shell=outerAtmosphere(rel,view,stop,t,jitter);
    rgb=rgb*(1.-shell.a)+shell.rgb;
    // The compressed remnant is a seedPoint in the old centre of mass.
    let hot=smoothstep(1.785,2.416,t)*(1.-.677*smoothstep(2.276,4.37,t));
    if far>proj {rgb+=mix(AMBER,ICE,.731)*hot*(.441*exp(-impact*13.)+2.371*exp(-104.*impact));}
    return rgb;
}
fn flaringChromosphere(n:vec3f,h:f32,t:f32)->f32{
    let q=veil(n*.39+.037*t);
    let ripple=veil(n*2.411+q.gbr*.237+.064*h-.017*t);
    let skin=veil(n*6.37+.319*ripple.gbr+.313*h-.053*t);
    let width=.051+.148*q.g+.171*ripple.b;
    let flame=pow(sat(.357*q.r+.331*ripple.r+.49*skin.g),4.);
    return exp(-h/width)*flame*(.41+1.43*pow(sat(ripple.b),2.));
}
// The two intakes share a lengthwise gas coordinate. Sheets nearer the
// core turn finally into a thin incandescent wire as they enter the throat.
fn capture(eye:vec3f,ray:vec3f,occ:f32,t:f32,direction:f32,jitter:f32)->vec3f{
    if t<.079 || t>3.751{return ZERO;}
    let tail=c.aux[0].xyz+vec3f(.217,.657*direction,.669);
    let head=c.aux[3].xyz+vec3f(.761,1.738,-.877)*direction;
    let span=head-tail;
    let mid=(.109-eye.z)/ray.z;
    if occ<mid-2.171 {return ZERO;}
    let initial=sat((eye.x+ray.x*mid-tail.x)/span.x);
    let follow=mix(tail,head,initial);
    let z0=follow.z+(.173+.423*direction)*sin(PI*initial);
    let dz=(z0-eye.z)/ray.z;
    let pos=eye+ray*dz;
    let u0=(pos.x-tail.x)/span.x;
    let u=sat(u0);
    let rise=sin(PI*u);
    let arc=rise*(1.281+.613*(1.-u));
    let y0=tail.y+span.y*u+arc*direction;
    let width=.051+.299*(1.-u)*(.59+rise);
    if abs(pos.y-y0)>width*4.29 || u0<-.1 || u0>1.17{return ZERO;}
    let elapsed=t-.117-1.719*pow(u,.879)-.137*direction;
    let bright=smoothstep(.0,.673,elapsed)*(1.-smoothstep(1.13,1.871,elapsed));
    let phase=smoothstep(-.037,.147,u0)*(1.-smoothstep(.963,1.033,u0));
    if bright*phase<=.0001{return ZERO;}
    let x=u-.47*t+.011*sin(7.*u+3.1*t);
    let curl=veil(vec3f(.83*x,.11*direction,.063*t));
    let inv=1./width;
    let origin=vec2f(y0,z0)+width*(curl.rg-.5)*.81;
    let hot=exp(-s2((elapsed-.491)*3.211));
    var radiance=ZERO;
    for (var k=0;k<6;k++){
        let travel=dz+width*((f32(k)+jitter)*.661-1.983);
        if travel>occ{continue;}
        let at=eye+travel*ray;
        var q=(at.yz-origin)*inv;
        let a=7.613*u-2.747*t+.46*direction;
        q=spin(a)*q;
        let cloud=veil(vec3f(x*.593,q*.109)+.071*curl.rgb);
        let wake=veil(vec3f(x*2.941,q*.281)+.121*cloud.brg);
        let brightGas=veil(vec3f(x*5.617,q*.857)+.213*wake.rbg);
        let s=q+1.031*(cloud.rg-.5)+.37*(wake.gb-.5);
        let d=length(s);
        let power=pow(sat(.69*cloud.r+.53*wake.g+.214*brightGas.b),3.7);
        let outer=exp(-s2(d*.981))*power;
        let edge=exp(-s2((d-.461)*6.41))+.53*exp(-s2((d-1.043)*8.71));
        let twist=exp(-s2((s.y+.141*sin(a*1.1))*5.71))*exp(-s2(.57*s.x));
        let cold=mix(vec3f(.931,.119,.039),vec3f(1.,.51,.19),power);
        let fuel=mix(cold,vec3f(.321,.59,1.),smoothstep(.643,.992,u)*.73);
        radiance+=fuel*(.29*outer+.174*edge*power+.43*twist*power)*(.673+.793*brightGas.r);
    }
    return radiance*phase*bright*(.621+.59*hot+u*.44)*(.911+.16*direction);
}

fn birth(eye:vec3f,rd:vec3f,occ:f32,t:f32,jitter:f32,background:vec3f)->vec3f{
    let seedPoint=c.aux[3];
    let rel=eye-seedPoint.xyz;
    let distance=-dot(rel,rd);
    let off=rel+distance*rd;
    let radius=length(off);
    let axis=off/max(.00001,radius);
    let twin=starLight(eye,rd,occ,seedPoint,c.aux[1].z,c.aux[1].w,t+31.);
    let u=c.aux[4].y;
    let pulse=c.aux[4].z;
    let time=t-3.383;
    // The hot convective lanes turn blue first, followed by the cooler
    // clumps. Preserve surface contrast as the envelope reaches equilibrium.
    let cooling=smoothstep(3.541,4.217,t);
    let heat=lum(twin.rgb);
    let bright=vec3f(.379,.567,.897)+vec3f(.67,.437,.139)*smoothstep(.71,2.1,heat);
    let blueFire=twin.rgb*bright*(.739+.23*smoothstep(.41,1.87,heat));
    var rgb=background*(1.-twin.a)+mix(twin.rgb,blueFire,cooling*twin.a);
    let limit=seedPoint.w;
    let stop=distance-sqrt(max(.0,limit*limit-radius*radius));
    let hit=select(occ,min(stop,occ),radius<=limit);
    rgb+=compress(eye,rd,hit,t);
    if radius<4.74 && distance<occ+1.21 {
        let k=veil(axis*.33+.019*t);
        let e=veil(axis*1.219+.161*k.rgb+.037*t);
        let f=veil(axis*4.113+.221*e.brg+.031*radius-.039*t);
        let fine=.413*k.r+.387*e.g+.2*f.r;
        let r=radius+.27*(fine-.5);
        let wavefront=.91+max(.0,time)*4.711;
        let mark=smoothstep(-.13,.089,time)*(1.-smoothstep(.107,.84,time));
        let waveDist=r-wavefront+.211*(e.b-.5)+.113*(f.r-.5);
        let beam=exp(-s2(waveDist*7.91))+.29*exp(-s2(waveDist*2.34));
        let eddy=exp(-s2((radius-1.137)*.61))*smoothstep(.216,.987,fine);
        let flares=pow(sat(fine*1.171),4.)*exp(-1.43*radius);
        let glare=exp(-s2((off.y-.031)*8.71)-s2(off.x*.743));
        let newLight=vec3f(.637,.863,1.);
        rgb+=newLight*((beam*(.061+.773*pow(fine,3.))+eddy*.197)*mark+
                        (flares*5.417+glare*2.9)*pulse);
    }
    return rgb;
}
// BODY
    if c.fx.w==103. {
        let j=ign(px.clip.xy+vec2f(53.11,43.74)*c.resolution.w);
        col=ashes(c.eye.xyz,sight,occ,time,j,col);
        col+=capture(c.eye.xyz,sight,occ,time,1.,j);
        col+=capture(c.eye.xyz,sight,occ,time,-1.,j);
        col=birth(c.eye.xyz,sight,occ,time,j,col);
        col+=veilLight(sensor,c.aux[3],c.aux[1].z,c.aux[1].w);
    }
