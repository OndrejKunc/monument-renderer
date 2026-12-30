// In still air the standards hang from a horizontal arm. For the army, turn the bias
// through 90 degrees, carry pressure from a pole at the right and allow the fly edge
// to fold back as the reflected waves meet their wake.
fn historyStandard(st:vec2f,phase:f32,upright:bool)->vec3f{
    let t=c.eye.w;
    let u=1.-st.x;
    let v=1.-st.y;
    if(upright){
        let s=st.x-.5;
        let h=.77*cos(1.74*t+phase+3.4*v)+sin(4.32*v-2.95*t+phase);
        let a=st.x*16.72+.55*sin(11.*st.x+phase)+h*(.27+v);
        let drape=.032*sin(a)+.008*sin(3.12*a-1.383*v)+.0023*sin(6.7*a+4.41*v);
        let edge=sin(13.*v+3.4*st.x-5.73*t+phase);
        let d=smoothstep(.0,.13,v);
        return vec3f(s*(1.-d*.054)+v*(.068*h-.09*v)+.024*v*edge,
                     .5-v+.043*v*(.59+.31*h+.2*sin(a))+.011*d*sin(1.74*a-3.54*v+phase),
                     d*drape+v*(.083*h+.047*edge+.022*sin(14.*st.x+8.54*v-4.1*t)));
    }
    let pressure=sin(1.74*t+phase+u*.44);
    let wave=u*9.41-5.8*t+phase+.84*sin(4.67*v+.42*phase+2.6*t-u*5.87);
    let a=wave+1.93*v;
    let b=wave*2.13-v*4.74;
    let localfold=.029*sin(1.64*wave-7.73*v+.6*cos(9.4*u+phase))+.013*cos(3.5*wave+4.11*v);
    let edge=.007*cos(wave*5.7+13.81*v)+.0027*sin(9.1*wave-12.47*v);
    let f=u*(.47+.53*u);
    let bend=f*(.138*sin(a)+.041*sin(b)-.13*pressure+edge)+sin(1.83*u)*localfold;
    let fall=.039*sin(PI*u*.91)+u*(.07-.035*pressure);
    return vec3f(.5-u+f*(.081+.034*sin(a*1.63)+.012*cos(b)),
                 .5-v-fall+f*(.058*sin(a+1.67)+.019*cos(b+2.)+.014*sin(3.*a-9.*v)),bend);
}

// Seven deep-water gravity waves. Velocity depends on wavelength. One mirrored
// family gives the white crests places to cross without repeating as a grid.
fn historySea(xz:vec2f,amp:f32)->mat2x3f{
    let waves=array<vec3f,7>(
        vec3f(.264,.352,.787),vec3f(.514,-.49,.453),vec3f(-.88,-.37,.263),
        vec3f(-.34,1.43,.141),vec3f(1.74,.94,.096),vec3f(-2.51,-1.15,.053),
        vec3f(1.42,-3.61,.028));
    var offset=vec3f(xz.x,0.,xz.y);
    var n=vec2f(0.);
    for(var k=0;k<7;k++){
        let w=waves[k];
        let q=length(w.xy);
        let angle=dot(xz,w.xy)-sqrt(9.81*q)*c.eye.w;
        let height=w.z*amp;
        let grad=height*w.xy*cos(angle);
        offset+=vec3f(grad.x*.573/q,height*sin(angle),grad.y*.573/q);
        n-=grad;
    }
    return mat2x3f(offset,normalize(vec3f(n.x,1.,n.y)));
}

fn historyPowder(x:vec2f)->f32{
    let c0=floor(x);
    let blend=smoothstep(vec2f(.0),vec2f(1.),fract(x));
    let a=mix(h2(c0),h2(c0+vec2f(1.,.0)),blend.x);
    let b=mix(h2(c0+vec2f(.0,1.)),h2(c0+1.),blend.x);
    return 2.*mix(a,b,blend.y)-1.;
}
// The same x-forward last and thirteen pairs of chevron blocks used for
// the EVA boot. Integer step is heel strike. The handoff to the toe bends
// through the next heel strike, after which the toe kicks a short furrow.
// Return displacement, pressed powder and the imprint of the chevrons.
fn historyTread(xz:vec2f)->vec3f{
    let last=c.aux[1];
    let k=round((xz.x-last.x-.125)/.68);
    let side=1.-4.*fract(k*.5);
    let d=xz-vec2f(last.x+.68*k,side*last.y);
    let contact=c.aux[0].y-162.-k;
    if(k<.0||contact<-.052||abs(d.y)>.151||abs(d.x)>.412){return vec3f(.0);}
    let q=mat2x2f(last.z,-last.w*side,last.w*side,last.z)*d/(1.072*1.068);
    let u=(q.x-.076)/.1415;
    let abscissa=sign(u)*pow(abs(u),1./.821);
    let sidewall=.051+.007*abscissa+.006*sin(3.*abscissa);
    let v=(q.y-.0013*side*smoothstep(.107,.217,q.x))/sidewall;
    let edge=length(vec2f(abscissa,pow(abs(v),1./.731)))-1.;
    let load=.214*pow(sat((q.x+.046)/.251),.493);
    let roll=smoothstep(-.032,.053,contact-load);
    let toe=smoothstep(1.13,1.24,contact);
    let force=roll*(1.-(.911-.871*toe)*smoothstep(.163,.221,q.x));
    let print=force*(1.-smoothstep(-.091,.089,edge));
    let grit=historyPowder(xz*85.17);
    let wall=force*exp2(-s2((edge-.117-.041*grit)/.192));
    var width=mix(.032,.04,sat((q.x+.047)/.068));
    width+=.015*sat((q.x-.021)/.111)-.014*sat((q.x-.132)/.063);
    let center=.216*(abs(q.y)-.49*width);
    let lane=(q.x+.047-center)/.02016667;
    let line=abs(lane-clamp(round(lane),.0,12.));
    let tread=print*(1.-smoothstep(.172,.347,line))*(1.-smoothstep(width-.002,width+.003,abs(q.y)));
    let drag=smoothstep(1.201,1.421,contact);
    let scratch=q.x-.187-.088*drag;
    let curl=length(vec2f(max(scratch,.0),q.y-.093*side*(q.x-.171)))/.035;
    let swept=toe*smoothstep(.17,.214,q.x);
    let gouge=swept*(1.-smoothstep(.291,1.198,curl));
    let ridge=swept*exp2(-s2((curl-1.11)/.429));
    let bed=-.0089*print-.0054*tread-.0088*gouge;
    let clumps=(.0076*wall+.0054*ridge)*(.97+.369*grit);
    return vec3f(bed+clumps,max(print,gouge),tread);
}

fn historyStrike(x:f32,y:f32)->f32{
    let t=c.eye.w-c.aux[0].z;
    return fract(t*1.127+select(.137,.571,x+c.aux[0].x>3.)+y*.217);
}

// Yaw, pitch and roll in the local coordinates of a member of the crowd.
fn historyPose(a:vec3f)->mat3x3f{
    let b=cos(a);
    let s=sin(a);
    return mat3x3f(
        vec3f(b.y*b.z,b.x*s.z+s.x*s.y*b.z,s.x*s.z-b.x*s.y*b.z),
        vec3f(-b.y*s.z,b.x*b.z-s.x*s.y*s.z,s.x*b.z+b.x*s.y*s.z),
        vec3f(s.y,-s.x*b.y,b.x*b.y));
}
fn historyPlayer(v:Vertex,ob:Object)->mat2x3f{
    let role=ob.params.x;
    let pose=ob.params.y;
    let joint=v.uv.x;
    let weight=v.uv.y;
    let phase=ob.motion.x;
    let gait=ob.motion.y;
    let energy=ob.motion.z;
    let luck=ob.motion.w;
    let clock=c.eye.w;
    let travel=c.aux[0].y;
    let age=clock-c.aux[0].z;
    let coarse=clock*(1.498+.17*luck)+phase;
    let fine=clock*(3.627+.479*luck)+2.21*phase;
    let breath=sin(coarse)+.31*cos(1.71*coarse+.73*phase);
    let x=ob.m[3].x;
    let z=ob.m[3].z;
    if(role==1.&&pose==12.&&(joint==3.||joint==8.)){
        // A matched release. The stem stays in the raised palm until its
        // centre of mass describes a 0.75 s arc down to the ancient paving.
        let rel=age-(.647*(x+c.aux[0].x)-.51);
        let elbow=vec3f(.199,1.353,.0);
        let pitch=.781-1.101*smoothstep(-.413,.0,rel)+1.219*smoothstep(.021,.573,rel);
        if(joint==3.){
            let rotation=historyPose(vec3f(pitch*weight,.0,.0));
            return mat2x3f(elbow+rotation*(v.pos-elbow),rotation*v.n);
        }
        let u=sat(rel/.749);
        let start=historyPose(vec3f(select(pitch,-.32,rel>=.0),.0,.0));
        let wrist=elbow+start*(vec3f(.176,1.392,.408)-elbow);
        let dst=vec3f(.449+.137*luck,-.164,1.491+.066*luck);
        let path=mix(wrist,dst,u)+vec3f(.0,2.751*u*(1.-u),.0);
        let rotation=historyPose(vec3f(.73*sin(PI*u),mix(-.379,.683+.294*luck,u),.509*(1.-u)));
        return mat2x3f(path+rotation*v.pos,rotation*v.n);
    }
    let proximity=exp(-abs(x)*.39);
    let near=smoothstep(-1.6,.6,-x+luck);
    let breeze=sin(3.43*age+.17*x+.099*z+phase);
    let guard=role==2.;
    let troop=role==3.;
    let citizen=role==1.;
    let cutter=role==5.;
    let quarry=role==4.;
    let gust=select(.0,smoothstep(.43,.91,c.tick.x),troop);
    let response=smoothstep(-1.873,.549,-x-.13*z+luck*.43);
    let salute=select(.0,(.59*response+.41*sin(PI*response))*(.689+.29*energy),guard);
    let lean=select(.0,.051+.057*proximity,citizen)+select(.0,.067+.081*gust,troop);
    let stepAngle=PI*(travel+.291*phase);
    var bodyLean=lean+.046*luck+.027*breath+gait*.043*cos(stepAngle*2.);
    if(cutter){bodyLean=.194+.093*sin(fine);}
    if(quarry){bodyLean=.029+.046*sin(fine)+.026*sin(stepAngle*2.);}
    if(citizen&&(pose==10.||pose==11.)){
        bodyLean=.181+.224*sin(PI*near)+.027*breath;
    }
    var p=v.pos;
    var n=v.n;
    var origin=vec3f(.0,.923,.0);
    var turn=vec3f(.0);
    let side=select(-1.,1.,joint==3.||joint==5.);
    if(joint==1.){
        origin=vec3f(.0,1.467,-.017);
        let gl=vec2f(-x,-z);
        let facing=atan2(dot(gl,ob.m[0].xz),max(.421,dot(gl,ob.m[2].xz)));
        let track=clamp(facing,-.73,.73);
        let watch=select(.297,.824,citizen);
        let effort=select(.0,.153,quarry||cutter);
        turn.y=select(watch*track,.0,quarry||cutter)+.174*luck+.111*sin(coarse);
        turn.x=effort+.027*sin(fine)+.12*luck+.117*gust-.073*salute;
        if(citizen){
            turn.x+=.22*sin(PI*near)*select(.27,1.,pose==4.||pose==7.||pose==10.);
            if(pose==10.||pose==11.){turn.x-=.266;}
        }
        turn.z=.076*luck+.052*cos(coarse+.56);
    }
    if(joint==2.||joint==3.){
        origin=vec3f(side*.199,1.353,.0);
        let wave=sin(fine+side*1.472)+.26*sin(coarse*3.);
        let flick=sin(1.372*fine+.712*side);
        if(citizen){
            let folded=pose==4.||pose==7.||pose==10.;
            let lifting=select(.0,1.,(side<.0&&(pose==1.||pose==2.||pose==3.||pose==6.))
                            ||(side>.0&&(pose==3.||pose==5.||pose==8.||pose==9.)));
            turn.x=.061*breath+lifting*(.221*wave-.147*proximity+.081*luck);
            turn.z=side*energy*(.044*breath+lifting*(.329*sin(coarse*1.31+side)+.121*flick));
            turn.y=.038*breeze+lifting*.183*cos(coarse+side);
            if(folded){turn=vec3f(.083*breath,.071*side*sin(fine),-.023*side*breath);}
        }
        if(guard){
            turn.x=-.253*salute+.053*luck+.017*breeze;
            turn.z=-side*(.124*salute+.044*breath);
            turn.y=-.199*salute+.054*luck;
            if(side>.0){
                turn.x=.398*salute+.046*sin(fine)*energy+.037*luck;
                turn.z+=select(.0,-.357*salute,gait<.1);
            }
        }
        if(troop){
            turn.x=.106*luck+.047*breath+.031*gust;
            turn.z=side*(.056*luck+.037*sin(fine)+.091*gust);
            turn.y=.073*luck+.064*breeze;
            if(side<.0 && (pose==2.||pose==4.||pose==7.)){
                turn.x-=.235*gust+.046*wave;
                turn.z+=.171*gust;
            }
        }
        if(quarry){turn=vec3f(-.054*breath+.039*sin(stepAngle*2.),.051*side*luck,.039*side*breeze);}
        if(cutter){
            let cycle=historyStrike(x,ob.m[3].y);
            let strike=1.-smoothstep(.0,.42,min(cycle*.97,(1.-cycle)*1.71));
            turn.x=select(.063*wave,-.526+1.348*strike,side>.0);
            turn.z=-.064*side*sin(fine);
        }
    }
    if(joint==1.||joint==2.||joint==3.){
        let aim=historyPose(turn*weight);
        p=origin+aim*(p-origin);
        n=aim*n;
    }
    let involved=select(smoothstep(.76,1.29,v.pos.y),1.,joint==2.||joint==3.);
    let chest=historyPose(vec3f(bodyLean,.061*luck+.043*sin(coarse+.341)-gait*.16*cos(stepAngle),
                               .016*breeze+.034*luck+.017*gust)*involved);
    let pelvis=vec3f(.0,.871,.0);
    p=pelvis+chest*(p-pelvis);
    n=chest*n;
    if(gait>.001){
        let k=fract((travel+.291*phase+select(.0,1.,joint==5.))*.5)*2.;
        let u=smoothstep(1.098,1.996,k);
        let swing=sin(PI*u);
        let delta=.627*gait*(.549-k+2.*u);
        if(joint==4.||joint==5.){
            let leg=1.-smoothstep(.0,.84,v.pos.y);
            let knee=sin(PI*leg);
            p.z+=leg*delta+.143*knee*swing;
            p.y+=leg*.107*swing+.041*knee*abs(delta);
            p.x+=.026*side*swing*leg;
            n=historyPose(vec3f(-delta*1.14,.0,.0))*n;
        }
        p.y+=gait*.031*smoothstep(.23,.876,v.pos.y)*cos(2.*stepAngle+.51);
        p.x+=gait*.029*sin(stepAngle)*smoothstep(.13,.84,v.pos.y);
    }
    if(joint==6.||joint==7.){
        let hem=(1.-smoothstep(.17,1.011,v.pos.y))*weight;
        let q=select(hem,1.-smoothstep(.481,1.411,v.pos.y),joint==7.);
        let flap=sin(7.7*v.pos.y+6.6*v.pos.x-3.78*age+phase);
        let free=select(.025,.083,joint==7.);
        p.z+=q*(.018*breeze+free*flap-.013*gust);
        p.x-=q*(free+.49*free*flap+.014*breath+.043*gust);
        p.y+=q*.013*flap;
        p.z+=hem*.16*gait*sign(v.pos.x)*cos(stepAngle);
    }
    // A held object belongs to the hand, not to the nearest part of the torso.
    // The local pivot follows only the small heave of the thorax.
    p.y+=involved*.0081*breath;
    return mat2x3f(p,n);
}
fn historySnowbank(x:f32,z:f32)->f32{
    let a=sat((abs(z)-.31)/1.16);
    let drift=.031*sin(x*2.7+z*4.31)+.052*sin(z*1.6-.61*x)+.021*sin(8.7*z+.71*x);
    let valley=-1.76*s2(sin(sat(-z/34.)*PI))+clamp((-z-23.)*.163,.0,4.7);
    let ridge=(.31*sin(x*.271-.316*z)+.61*cos(z*.132+.21*x))*sat((-z-5.)/24.);
    return -.008+a*(drift+ridge+valley);
}
fn historyPetal(ob:Object)->mat3x3f{
    let remaining=max(.0,ob.motion.x-(c.eye.w-c.aux[0].z));
    let u=smoothstep(.0,.413,remaining);
    let phase=ob.motion.z+remaining*6.71;
    return historyPose(vec3f(u*1.147*sin(phase),ob.motion.w+remaining*4.762,
                             u*.931*sin(phase*1.73+.461)));
}
// Airflow is evaluated at the fixed roots. A full wave travels up the
// row while each stem has a little independent high-frequency motion.
fn historyWind(ob:Object)->vec2f{
    let x=ob.m[3].x+c.aux[0].x;
    let z=ob.m[3].z;
    let t=c.eye.w;
    let seed=ob.motion.x;
    let wave=2.76*t+2.17*x-1.11*z+.496*sin(.86*x+.79*z+1.61*t);
    let leeward=1.81*t+1.19*x+3.683*z;
    let wind=.093+.082*sin(wave)+.057*sin(leeward)+.021*sin(1.71*wave+2.33*leeward);
    let gust=vec3f(-wind,.0,.047*cos(leeward*.761)+.031*sin(1.47*wave));
    let tangent=vec2f(dot(gust,ob.m[0].xyz),dot(gust,ob.m[2].xyz))/length(ob.m[0].xyz);
    let flutter=.016*vec2f(cos(7.41*t+seed),sin(seed+4.936*t));
    return (tangent+flutter)*ob.motion.z;
}
// Four weights use the traveller's bind-space packing. The pose table sits
// in the instance buffer. Both shadow and colour vertices use this palette.
fn processionPose(v:Vertex,ob:Object)->mat4x4f{
    let start=u32(ob.motion.x);
    let bits=vec2u(v.uv);
    let joint=vec4u(bits.x>>19u,(bits.x>>14u)&31u,bits.y>>19u,(bits.y>>14u)&31u);
    let w=vec4f(vec4u((bits.x>>7u)&127u,bits.x&127u,(bits.y>>7u)&127u,bits.y&127u));
    var m=things[start+joint.x].m*w.x;
    if(w.y>0.){m+=things[start+joint.y].m*w.y;}
    if(w.z>0.){m+=things[start+joint.z].m*w.z;}
    if(w.w>0.){m+=things[start+joint.w].m*w.w;}
    return m*(1./max(1.,dot(w,vec4f(1.))));
}

// BODY
 if(tag==246. && ob.params.w==0.){
    var jointPos=v.pos;
    if(ob.params.x==1. && c.fx.w==24. && ob.params.z==7.){
        // The small corneal shells retreat under the eyelids. A broad
        // distribution of phases prevents a whole terrace blinking at once.
        let period=3.271+.853*sin(ob.motion.y*7.61);
        let eye=period*(fract(c.eye.w/period+ob.motion.z*.371)-.5);
        let blink=smoothstep(-.097,-.016,eye)*(1.-smoothstep(.0,.116,eye));
        jointPos.x-=.016*blink;
        jointPos.y=mix(jointPos.y,1.572,blink);
    }
    p=(processionPose(v,ob)*vec4f(jointPos,1.)).xyz;
    if(ob.params.x==1. && c.fx.w==24. && ob.params.z>=2. && ob.params.z<6. && ob.params.y!=3.){
        // The loose end and the stitching ride the same gust. Pin the
        // knees, waist and cuffs, with the largest deflection at the hem.
        let hem=(1.-smoothstep(.134,.817,v.pos.y))*smoothstep(.014,.081,p.y);
        let edge=1.-smoothstep(.197,.339,abs(v.pos.z));
        let phase=.93*ob.motion.z+2.123*c.eye.w-1.26*(ob.m[3].x+c.aux[0].x);
        let fold=phase+8.737*v.pos.y+12.417*v.pos.z;
        p+=hem*edge*vec3f(.007*cos(fold),.004*sin(fold-1.761),.013*sin(phase)+.009*sin(fold));
    }
 }
 if(tag==210.){
    let u=max(p.y,.0);
    let gust=historyWind(ob);
    // Integrate the bend and pay back lost height. Keep the kernels and
    // their glumes together while the entire spike inclines in the breeze.
    let drop=2.*u*dot(gust,p.xz)+.667*u*u*u*dot(gust,gust);
    p+=vec3f(gust.x*u*u,-drop,gust.y*u*u);
 }
 if(tag==211.){
    let u=v.uv.x;
    let phase=ob.motion.x;
    let a=2.81*c.eye.w+.11*(ob.m[3].x+c.aux[0].x)-.31*ob.m[3].z-2.53*u;
    p.y+=u*u*(.047*sin(a+phase)+.014*cos(2.42*a-7.9*p.z+phase)+.011*sin(9.*p.x+phase+6.11*c.eye.w));
    p.z+=u*u*(.031*cos(.86*a+phase)+.012*sin(4.*a+phase));
 }
 if(tag==212.||tag==213.){p=historyStandard(v.uv,ob.motion.x,tag==213.);}
 if(tag==214.){
    let phase=ob.motion.x;
    let t=c.eye.w;
    let gait=ob.motion.y;
    let side=select(-1.,1.,p.x>=0.);
    let r=c.aux[0].y*PI+phase;
    let leg=side*max(.0,.82-p.y);
    let robe=1.-smoothstep(.21,.89,p.y);
    let head=smoothstep(1.32,1.61,p.y);
    let breath=sin(t*2.73+phase);
    let held=smoothstep(.55,2.38,p.y);
    p.z+=leg*leg*.44*sin(r)*gait*side+.027*breath*held;
    p.y+=gait*(.055*max(.0,-cos(r)*side)*robe+.032*(1.-robe)*cos(2.*r))+.011*held*breath;
    p.x+=.014*held*sin(t*1.93+phase+.73*p.y)+gait*.026*cos(r)*(1.-robe);
    p.z+=head*.006*cos(t*1.61+phase);
    p.x+=ob.motion.z*.067*sin(3.18*t+phase+p.y*1.14)*smoothstep(1.1,2.1,p.y);
 }
 if(tag==215.){
    let a=c.eye.w*ob.motion.x+ob.motion.y;
    p.y+=abs(p.x)*(.48*sin(a-.73*abs(p.x))+.073*sin(2.64*a+1.3));
    p.x*=.93+.064*cos(a);
    p.y+=.21*cos(a+.53);
 }
 if(tag==216.){p=historySea(p.xz,ob.params.x)[0];}
 if(tag==218.){
    let t=c.eye.w;
    let h=max(.0,p.y);
    let a=11.2*t+ob.motion.y+2.67*h;
    let ignition=smoothstep(ob.motion.x-.26,ob.motion.x+.12,t);
    p.x+=h*h*(.26*sin(a)+.13*sin(1.66*a+4.31*h)-.17);
    p.z+=h*h*.16*cos(.71*a+2.4*h);
    p.y*=ignition*(.87+.31*sin(.827*a)+.14*cos(1.38*a));
 }
 if(tag==219.){
    let t=c.eye.w-c.aux[0].z;
    let phase=ob.motion.w;
    let speed=ob.motion.xyz;
    let scale=vec3f(length(ob.m[0].xyz),length(ob.m[1].xyz),length(ob.m[2].xyz));
    let box=ob.params.xy;
    let q=ob.m[3].xy;
    let breeze=vec3f(.32*sin(2.73*t+phase),.12*sin(2.39*t+phase),.44*cos(1.51*t+phase));
    let scroll=speed*t+breeze;
    let mapped=box*fract((q+scroll.xy)/box+vec2f(.5,.12))-vec2f(.5,.12)*box;
    p+=vec3f(mapped-q,scroll.z)/scale;
 }
 if(tag==223.){
    let loose=sin(v.uv.x*PI)*sin(v.uv.y*PI);
    let a=3.1*c.eye.w+ob.params.x*1.78;
    p.y+=loose*(.061*sin(a-4.1*v.uv.y)+.034*sin(19.*v.uv.x-2.37*a));
 }
 if(tag==247.){
    let panel=v.uv;
    let pressure=sin(panel.y*PI);
    let a=3.117*c.eye.w+ob.params.x*1.631-4.23*panel.y;
    p.z+=pressure*(.053*sin(a+1.79*panel.x)+.016*cos(8.17*panel.x-1.231*a));
    p.x+=pressure*.017*cos(a+.77*panel.x);
 }
 if(tag==248.){
    let t=max(.0,ob.motion.x-(c.eye.w-c.aux[0].z));
    let u=smoothstep(.0,.418,t);
    let a=ob.motion.z+4.37*t;
    let wind=vec3f(.614*t+.139*sin(a)*u,t*ob.motion.y+.071*u*cos(a*1.921),.103*u*sin(a*.783));
    p=historyPetal(ob)*p+wind/length(ob.m[0].xyz);
 }
 if(tag==230.){
    p.y+=historyTread(p.xz).x;
 }
 if(tag==232.){
    let s=c.eye.w-c.aux[0].z-ob.motion.w;
    let flight=ob.motion.y/.81;
    let t=min(flight,s);
    let bounce=max(.0,s-flight);
    let vxz=ob.motion.xz*(t+.43*bounce);
    let y=t*(ob.motion.y-.81*t)+bounce*(ob.params.z*ob.motion.y-.81*bounce);
    let offset=vec3f(vxz.x,y,vxz.y);
    let scale=length(ob.m[0].xyz);
    let angle=ob.params.x+ob.params.y*s;
    p=historyPose(vec3f(.724,1.079,.311)*angle)*p;
    p+=select(vec3f(.0,-.247,.0),offset,s>.0&&offset.y>-.041)/scale;
 }
 if(tag==235.){p=historyPlayer(v,ob)[0];}
 if(tag==242.){
    let t=c.eye.w-c.aux[0].z;
    let elapsed=1.437*fract((t+ob.motion.w)/1.437);
    let travel=elapsed*(ob.motion.xyz-vec3f(.0,4.905*elapsed,.0));
    let scale=vec3f(length(ob.m[0].xyz),length(ob.m[1].xyz),length(ob.m[2].xyz));
    p*=.914-.413*smoothstep(.563,1.373,elapsed);
    p+=travel/scale;
 }
 if(tag==240.){
    let elapsed=historyStrike(ob.m[3].x,.0)/1.127-ob.motion.w;
    let offset=elapsed*(ob.motion.xyz-vec3f(.0,4.905*elapsed,.0));
    let impact=c.eye.w-c.aux[0].z-elapsed-ob.motion.w;
    let rise=.01787*sin(1.31*impact);
    let spin=vec3f(13.71,11.311,18.617)*elapsed;
    p=historyPose(spin)*p;
    p+=select(vec3f(.0,-1.34,.0),offset+vec3f(.0,rise,.0),elapsed>.0)/length(ob.m[0].xyz);
 }
 if(c.fx.w==26.&&(tag==235.||tag==214.)&&ob.motion.y>.0){
    let q=ob.m[3].xyz;
    let height=historySnowbank(q.x+c.aux[0].x,q.z)-.024;
    p.y+=(height-q.y)/length(ob.m[1].xyz);
 }
 if(tag==238.){
    let t=c.eye.w;
    let phase=ob.motion.y;
    let h=fract(.792*t+phase);
    let height=h*ob.motion.x;
    let dx=height*(-.416+.131*cos(17.*h+52.*phase));
    let dz=.134*height*sin(8.43*t+56.*phase);
    p*=1.-smoothstep(.481,1.,h);
    p+=vec3f(dx,height,dz)/length(ob.m[0].xyz);
 }
// NORMAL
 if(ob.detail.w==246.){n=transformed(v.n,processionPose(v,ob));}
 if(ob.detail.w==248.){n=historyPetal(ob)*v.n;}
 if(ob.detail.w==210.){
    let bend=historyWind(ob)*(2.*max(v.pos.y,.0));
    n=normalize(n+vec3f(n.y*bend.x,-dot(n.xz,bend),n.y*bend.y));
 }
 if(ob.detail.w==235.){n=historyPlayer(v,ob)[1];}
 if(ob.detail.w==232.){
    let angle=ob.params.x+ob.params.y*(c.eye.w-c.aux[0].z-ob.motion.w);
    n=historyPose(vec3f(.724,1.079,.311)*angle)*v.n;
 }
 if(ob.detail.w==230.&&abs(v.pos.z)<.187){
    let h=local.y-v.pos.y;
    let x=historyTread(v.pos.xz+vec2f(.0017,.0)).x;
    let z=historyTread(v.pos.xz+vec2f(.0,.0017)).x;
    n=normalize(n+vec3f(h-x,.0,h-z)/.0017);
 }
 if(ob.detail.w==212.||ob.detail.w==213.){
    let phase=ob.motion.x;
    let up=ob.detail.w==213.;
    let dx=historyStandard(v.uv+vec2f(.001,0.),phase,up)-local;
    let dy=historyStandard(v.uv+vec2f(0.,.001),phase,up)-local;
    n=normalize(cross(dx,dy));
 }
 if(ob.detail.w==216.){n=historySea(v.pos.xz,ob.params.x)[1];}
