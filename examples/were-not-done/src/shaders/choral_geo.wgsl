// The first handset is carried by a real spectator in the south stand.
// An uneven response radiates in both directions. The second, coherent
// crest propagates later and reaches the opposite bank on "me".
fn choralCue(param:vec4f)->vec4f{
    let t=c.eye.w;
    let u=param.x;
    let row=param.y;
    let seed=param.z;
    let time=param.w;
    let travel=abs(fract(u-.026351+.5)-.5);
    let wave=121.737+9.791*travel+.739*abs(row-.149)+.89*time*time;
    let on=smoothstep(wave-.051,wave+.091,t);
    let wait=t-(123.691+9.37*travel+.411*row+.151*seed);
    let gold=exp(-4.171*wait*wait);
    let pulse=smoothstep(129.591,129.713,t);
    let display=smoothstep(132.543+row*.357,132.937+row*.171,t);
    return vec4f(on,gold,pulse,display);
}
fn choralRise(ob:Object,point:vec3f,limb:f32,asNormal:bool)->vec3f{
    let voice=choralCue(ob.params);
    let t=c.eye.w-120.98;
    let seed=ob.params.z;
    let flow=t*(2.247+.83*seed)+seed*31.791;
    let rush=smoothstep(129.517,129.731,c.eye.w);
    let beat=.431+.537*rush;
    let arm=abs(limb);
    let sway=.163*sin(flow)+.161*sin(1.71*flow+2.31*limb);
    let pump=beat*(.097*sin(1.41*flow)+.139*cos(.671*flow+limb));
    let forward=arm*(.791*(voice.x-1.)+pump+.141*voice.y);
    let turn=limb*(sway*beat-.061-.017*voice.x+.121*voice.y);
    let bend=select(smoothstep(.183,1.,point.y),1.,asNormal);
    let w=select(1.,.0,asNormal);
    let pivot=vec3f(.179*sign(limb),1.417,.0)*w;
    var pp=point-pivot;
    pp=vec3f(spin(turn)*pp.xy,pp.z);
    pp=vec3f(pp.x,spin(forward)*pp.yz);
    pp+=pivot;
    let rock=.034*bend*sin(.731*flow+.141);
    pp=vec3f(spin(rock)*pp.xy,pp.z);
    let leap=pow(sat(.47+.53*cos((c.eye.w-129.717)*8.419+.93*ob.params.w)),3.);
    pp.y+=w*bend*(.014*sin(flow)+.049*voice.y+.141*rush*leap);
    return pp;
}
// Real support along all four seams. Each carrier's wrist samples the
// boundary value at its own position in world space.
fn choralCarry(st:vec2f)->f32{
    let t=c.eye.w;
    let lag=.047*sin(.31*st.x+.17*st.y)+.051*cos(.167*st.x-.67*st.y);
    let wave=.041*sin(.837*st.x+.511*st.y-3.1*t)+.069*cos(.41*st.x-.317*st.y+4.117*t);
    let start=smoothstep(127.811+lag,128.917+lag,t);
    let press=smoothstep(128.921,129.373,t);
    let pull=smoothstep(129.383+lag,129.751+lag,t);
    let rebound=smoothstep(129.731,130.417,t);
    let hoist=smoothstep(132.567+lag,132.937+lag,t);
    let y=1.073+.331*start-.413*press+.881*pull-.117*rebound+.123*hoist;
    return y+wave*(.531+.469*pull);
}
fn choralSheet(uv:vec2f,thickness:f32)->vec3f{
    let t=c.eye.w-127.831;
    let p=(uv-.5)*vec2f(85.2,-56.8);
    let dist=max(.0,min(42.6-abs(p.x),28.4-abs(p.y)));
    let pressure=max(.0,sin(PI*uv.x)*sin(PI*uv.y));
    let centre=pow(pressure,.917);
    let free=1.-exp(-dist*.417);
    let inflex=smoothstep(.011,1.311,t);
    let releaseWave=smoothstep(1.417,1.941,t);
    let pulse=smoothstep(1.611,2.911,t);
    // Air entering under the near edge travels through the membrane.
    // The strongest crests are almost parallel. A smaller diagonal mode
    // and the clamped perimeter draw narrower, asymmetric return folds.
    let axis=.183*p.x-.841*p.y;
    let lateral=.873*p.x+.211*p.y;
    let surge=.731*t+.139*p.y-.037*p.x;
    let lift=2.131*inflex+(1.33+.577*cos(surge))*pulse+.91*releaseWave;
    let flow=.241*axis-1.771*t+.913*sin(.139*lateral+.617*t);
    let catchWave=.423*axis-3.171*t+.671*cos(.163*lateral-.427*t)+.517*sin(flow);
    let ridge=.731*axis-4.817*t+.467*cos(.271*lateral-.417*t)+.731*sin(catchWave);
    let drag=.533*lateral+.137*axis+.741*cos(.611*axis-.713*t)-.717*t;
    let diagonal=sin(.281*lateral+.171*axis-.773*t+.117*sin(2.17*flow));
    let hill=sin(flow)+.231*sin(2.*flow-.71)-.087*sin(3.*flow+.731);
    let leading=sin(catchWave)+.333*sin(2.*catchWave+.731)+.157*sin(3.*catchWave);
    let tuck=cos(ridge)+.771*exp(-7.31*s2(cos(.5*ridge+.647)));
    let pinch=sin(1.717*drag+.313*sin(.317*axis));
    let sag=.511*diagonal+.677*hill+.397*leading;
    let wind=.197*diagonal+.061*pinch+.091*tuck;
    let selvedge=exp(-dist*.137);
    let lug=sin(1.311*drag+.371*t+.171*p.x);
    let energy=.091+.317*inflex+.491*releaseWave+.117*smoothstep(4.637,5.171,t);
    let motion=energy*free;
    let broad=sag*(.57+.43*centre);
    let pressureFold=2.113*axis+.419*lateral+.917*sin(drag)+.637*sin(flow)-6.71*t;
    let wrinkle=1.623*lateral-.71*axis+.873*cos(catchWave)-3.671*t;
    let smallFolds=.031*sin(pressureFold)*sin(.517*drag)
                   +.027*cos(wrinkle)*sin(.67*ridge)
                   +.011*sin(1.71*pressureFold-.331*wrinkle);
    let detail=wind+.171*selvedge*lug+smallFolds;
    // Lose chord length at the steepest parts of a fold; the boundary
    // itself stays fixed to the line of hands.
    let inset=(.13*diagonal+.071*cos(drag)+.059*leading)*motion;
    let crosswind=(.117*sin(2.*flow)+.089*sin(2.*catchWave)+.047*cos(ridge))*motion;
    let elastic=vec2f(inset,crosswind)-p*.0177*centre*energy;
    let support=choralCarry(p);
    let height=support+thickness+centre*lift+motion*(broad+detail);
    return vec3f(p.x+elastic.x,height,p.y+elastic.y);
}
fn choralJoint(ob:Object,point:vec3f,limb:f32,asNormal:bool,rest:vec3f)->vec3f{
    let bone=abs(limb);
    let x=.179*sign(limb);
    let grip=(ob.m*vec4f(x,.0,-.413,1.)).xz;
    let y=choralCarry(grip);
    let w=select(1.,.0,asNormal);
    let reach=.197*(ob.params.x-.5);
    // Taller carriers flex their knees on the downbeat. This keeps both
    // elbow chains within reach while the edge drops below waist height.
    let lift=.087*smoothstep(1.671,1.917,y)-.073*(1.-smoothstep(.937,1.131,y));
    let root=1.419+reach+lift;
    if(bone<.5){
        let stretch=select(smoothstep(.117,1.417,point.y),.0,asNormal);
        let width=(.853+.277*ob.params.z);
        let lean=sin(3.11*c.eye.w+9.71*ob.params.w);
        let head=smoothstep(1.491,1.717,point.y)*w;
        let tilt=.09*sin(ob.params.z*21.731+c.eye.w*2.7);
        let step=.071*cos(7.13*ob.params.w)*w*(1.-stretch);
        let body=vec3f(point.x*width,point.y,point.z+step);
        return body+vec3f(.031*lean,reach+lift,-.041*(y-1.13))*stretch
                   +head*vec3f(tilt*.61,.011*lean,.031*lean);
    }
    if(bone>3.5 && bone<4.5){return point+w*vec3f(x,y,-.317);}
    let shoulder=vec2f(root,-.041*(y-1.13));
    let wrist=vec2f(y-.079,-.29);
    let delta=wrist-shoulder;
    let d=clamp(length(delta),.071,.671);
    let line=normalize(delta);
    let along=(.322*.322-.352*.352+d*d)/(2.*d);
    let side=sqrt(max(.0,.322*.322-along*along));
    let elbow=shoulder+along*line+side*vec2f(line.y,-line.x);
    if(bone>4.5){
        // The entire sleeve shares a single tube. Round the hinge over a
        // four-centimetre arc before switching from the upper arm to the cuff.
        let alongSleeve=rest.y;
        let upper=normalize(elbow-shoulder);
        let lower=normalize(wrist-elbow);
        let deltaY=alongSleeve-.322;
        let roundY=sqrt(deltaY*deltaY+.0016);
        let centre=elbow+.5*((upper+lower)*deltaY+(lower-upper)*roundY);
        let tangent=normalize(mix(upper,lower,smoothstep(.219,.401,alongSleeve)));
        let outward=vec2f(-tangent.y,tangent.x);
        let elbowPosition=vec3f(x+point.x,centre+point.z*outward);
        let elbowNormal=vec3f(point.x,point.y*tangent+point.z*outward);
        let bind=1.-smoothstep(-.037,.117,alongSleeve);
        // Same elliptical dropped armhole used to cut the body panels.
        let sideAxis=sign(limb);
        let circle=normalize(-rest.xz);
        let sa=circle.x*sideAxis;
        let ca=circle.y;
        let width=(.853+.277*ob.params.z);
        let lean=sin(3.11*c.eye.w+9.71*ob.params.w);
        let attach=vec3f(sideAxis*(.152+.027*sa+.008*ca*ca)*width+.031*lean,
                         root-.023-.107*sa,shoulder.y+.013+.114*ca);
        let cap=normalize(vec3f(sideAxis*.83,-.617*sa,.397*ca));
        let position=mix(elbowPosition,attach,bind);
        let normal=normalize(mix(elbowNormal,cap,bind*.81));
        return select(position,normal,asNormal);
    }
    let origin=select(shoulder,elbow,bone>2.5);
    let direction=normalize(select(elbow-shoulder,wrist-elbow,bone>2.5));
    let local=point.y*direction+point.z*vec2f(-direction.y,direction.x);
    return vec3f(x*w+point.x,origin*w+local);
}
// The charge throws a compressed bundle before it opens. After deployment
// use the closed form of gravity and linear drag, with a slow crosswind.
fn choralPaper(uv:vec2f,ob:Object,asNormal:bool)->vec3f{
    let age=c.eye.w-ob.params.x;
    if(age<.0){return select(vec3f(.0,-91.,.0),vec3f(.0,1.,.0),asNormal);}
    let seed=ob.params.y;
    let rate=ob.params.z;
    let launch=ob.motion.xyz;
    let fall=vec3f(.0,-9.81,.0);
    let release=.711+.117*sin(seed);
    let initial=min(age,release);
    let flight=initial*(launch+.5*initial*fall);
    let x=max(.0,age-release);
    let k=4.179+.731*sin(seed+.77);
    let decay=(1.-exp(-k*x))/k;
    let drift=vec3f(.971+.317*sin(seed),-9.81/k,-.79+.41*cos(seed));
    let residual=launch+initial*fall-drift;
    let wind=drift*x+residual*decay;
    let wobble=vec3f(sin(x*rate+seed),.217*cos(2.31*x*rate),cos(1.331*x*rate+seed));
    let pos=flight+wind+.147*wobble*(1.-exp(-2.41*x));
    let phase=seed+age*rate;
    let a=phase+.37*sin(phase*1.71);
    let h=.871*phase+.61*cos(1.173*phase);
    let q=uv-.5;
    let width=ob.params.w;
    let height=ob.motion.w;
    var pp=vec3f(q.x*width,q.y*height,height*.217*q.y*q.y);
    if(asNormal){pp=normalize(vec3f(.0,-.434*q.y,1.));}
    pp=vec3f(spin(a*1.183)*pp.xy,pp.z);
    pp=vec3f(pp.x,spin(h)*pp.yz);
    pp=vec3f(spin(a*.917)*pp.xy,pp.z);
    return pp+select(pos,ZERO,asNormal);
}
// BODY
 if(tag==363.){p=choralPaper(v.uv,ob,false);}
 if(tag==360.){
    p=choralSheet(v.uv,p.y);
    if(ob.params.x>1.5){
        let initialXZ=(v.uv-.5)*vec2f(85.2,-56.8);
        p+=vec3f(v.pos.x-initialXZ.x,.0,v.pos.z-initialXZ.y);
    }
 }
 if(tag==361.){p=choralJoint(ob,p,v.uv.x,false,v.pos);}
 if(tag==357.){
    if(v.uv.y==10.){
        let rise=choralCue(ob.params);
        let lit=rise.x*(.827+.173*rise.y);
        let focus=length(c.eye.xyz-ob.m[3].xyz);
        let radius=.0097+.0703*smoothstep(7.,91.,focus);
        p+=v.n*(lit*radius-v.ao);
    }
    p=choralRise(ob,p,v.uv.x,false);
 }
// NORMAL
 if(ob.detail.w==363.){n=choralPaper(v.uv,ob,true);}
 if(ob.detail.w==360. && ob.params.x<.5){
    let du=choralSheet(v.uv+vec2f(.00017,.0),v.pos.y)-local;
    let dv=choralSheet(v.uv+vec2f(.0,.00017),v.pos.y)-local;
    n=normalize(cross(du,dv));
 }
 if(ob.detail.w==361.){n=choralJoint(ob,n,v.uv.x,true,v.pos);}
 if(ob.detail.w==357.){n=choralRise(ob,n,v.uv.x,true);}
