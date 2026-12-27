// A branching crack reaches the lip before the heavy pieces leave the wall.
// Both skins share the same in-plane chip vectors at the arris.
fn grenzKerf(q:vec3f)->f32{
    let off=(q.xy-vec2f(-.097,1.467))*vec2f(.77,.83);
    let wave=.033*sin(5.47*q.y+2.617*q.x)+.011*sin(23.61*q.x+13.11*q.y);
    let lead=46.796+.117*length(off)+wave;
    return smoothstep(lead,lead+.101,c.eye.w);
}
fn grenzRotate(point:vec3f,ob:Object)->vec3f{
    let t=max(.0,c.eye.w-ob.motion.w);
    let elevate=ob.motion.y;
    let land=(elevate+sqrt(elevate*elevate+19.62*max(.001,ob.m[3].y)))/9.81;
    let age=min(t,land)+.167*(1.-exp(-4.81*max(.0,t-land)));
    let alpha=age*(11.31+ob.motion.x*2.731)+ob.params.y;
    let turn=age*(9.61-3.917*ob.motion.z);
    let p=vec3f(point.x,spin(alpha)*point.yz);
    return vec3f(spin(turn)*p.xy,p.z);
}
// Shoulder response, applause, two-person holds and lean around the hips.
// uv.x is a signed socket weight. uv.y selects the pose in abbey_vigil.
fn grenzAudience(ob:Object,point:vec3f,rig:vec2f,asNormal:bool)->vec3f{
    if(ob.params.y==.0){return point;} // flag bearers move with their staff
    let phase=ob.params.x;
    let pair=ob.params.w;
    let limb=rig.x;
    let side=sign(limb);
    let kind=rig.y;
    let weight=abs(limb);
    let w=select(1.,.0,asNormal);
    // Stagger the response to the breach by 5-12 frames at 60 fps.
    let delay=(8.5+3.5*sin(2.177*phase))/60.;
    let t=c.eye.w-47.762-delay;
    let onset=smoothstep(-.097,.216+.043*sin(phase),t);
    let beat=t*(4.17+.693*sin(phase))+phase;
    let rise=sin(beat*1.633+.767*side)+.267*sin(9.331*t+phase*1.314);
    var pp=point;
    if(weight>.0){
        let socket=vec3f(.179*side,1.416,.0)*w;
        pp-=socket;
        var roll=.0;
        var pitch=.0;
        var yaw=.0;
        if(kind==6.||kind==7.){
            // The common beat closes both hands at once. Allow a short
            // dwell, then open about the axis normal to the clap plane.
            let clap=cos(t*(14.3+2.17*cos(phase))+.761*phase);
            let gap=max(.0,.47-.53*clap);
            if(kind==6.){
                roll=gap*.34;
                pitch=.071*sin(beat)-.276*(1.-onset);
            }else{
                yaw=gap*.516;
                pitch=.111*sin(beat);
            }
        }else if(kind==10.){
            // The clasp remains on the pair's midline during the lift.
            pitch=-.453*(1.-onset)+.125*sin(beat*1.38);
        }else if(kind==8.){
            roll=-.063+.14*rise;
            pitch=-.61*(1.-onset)+.347*sin(beat*1.817);
        }else if(kind>=1.&&kind<=4.){
            roll=-.098+.141*rise;
            pitch=-.443*(1.-onset)+.196*cos(beat*1.34+.857*side);
        }else if(kind==.0||kind==9.){
            roll=-.041+.043*rise;
            pitch=.055*cos(beat+.857*side);
        }
        pp=vec3f(spin(-roll*limb)*pp.xy,pp.z);
        pp=vec3f(pp.x,spin(pitch*weight)*pp.yz);
        pp=vec3f(spin(yaw*limb)*pp.xz,pp.y).xzy;
        pp+=socket;
    }
    if(kind==14.){
        let base=vec3f(.0,1.546,-.033)*w;
        pp-=base;
        pp=vec3f(spin(.158*sin(beat*.837))*pp.xz,pp.y).xzy;
        pp=vec3f(pp.x,spin(.044*sin(beat*1.541)+.053*onset)*pp.yz);
        pp+=base;
    }
    let lean=.021*sin(beat*.671)+.0147*onset*sin(beat*1.447);
    let height=smoothstep(.087,.941,point.y);
    let turn=lean*select(height,1.,asNormal);
    let centre=sign(pair)*select(.282,.366,abs(pair)==1.)*w;
    pp.x+=centre;
    pp=vec3f(spin(turn)*pp.xy,pp.z);
    pp.x-=centre;
    pp.y+=w*height*.042*onset*(.673+.571*sin(beat*1.69));
    return pp;
}
// Integrate unit tangents from the hoist to the fly. A passing wave turns
// the cloth toward the wind instead of stretching the chord of the flag.
fn grenzFlag(uv:vec2f,ob:Object)->vec3f{
    let phase=ob.params.y;
    let t=c.eye.w-48.;
    let flow=3.817*t+phase;
    let gust=.653+.237*sin(t*2.761+.973*phase);
    let sag=.134+.114*cos(flow*.496+phase);
    let h=uv.y-.5;
    let stepU=uv.x/11.;
    var p=vec3f(.0,h,.0);
    for(var j=0;j<11;j++){
        let u=(f32(j)+.5)*stepU;
        let phase0=8.137*u-flow+.721*h+.277*cos(5.117*h+3.717*u);
        let wake=2.131*phase0+2.331*h+.221*sin(flow*.42);
        let tip=3.417*phase0-3.171*h;
        let angle=.147*sin(2.917*t+phase)+(.511+.234*gust+.414*u)*sin(phase0)
                 +.186*cos(wake)+.137*sin(tip)+.112*u*sin(17.27*u+9.13*h-flow*3.141);
        let lift=-sag*(1.-u*1.217)+.174*sin(phase0+1.663)+.094*u*cos(wake+.427)
                 +.067*u*u*sin(23.13*u+2.7*h-9.17*t);
        p+=vec3f(cos(angle)*cos(lift),sin(lift),sin(angle)*cos(lift))*stepU*1.667;
    }
    let gather=sin(PI*uv.x);
    p.z+=.021*gather*sin(13.71*h+3.771*uv.x+flow*.61)+.014*uv.x*sin(24.1*h+flow*.813);
    p.y-=.036*gather;
    return p;
}
// BODY
 if(ob.motion.x==174. && ob.motion.w==.0 && (ob.detail.w==170. || ob.detail.w==171.)){
    p=vec3f(p.xy+v.uv*grenzKerf(v.pos),p.z);
 }
 if(tag==171. && ob.params.x==2.){
    let t=max(.0,c.eye.w-ob.motion.w);
    let elevate=ob.motion.y;
    let height=max(.001,ob.m[3].y);
    let impact=sqrt(elevate*elevate+19.62*height);
    let land=(elevate+impact)/9.81;
    let age=max(.0,t-land);
    let horizontal=min(t,land)+.113*(1.-exp(-7.23*age));
    let y=select(elevate*t-4.905*t*t,.139*impact*age-4.905*age*age,t>=land);
    let displace=vec3f(ob.motion.x*horizontal,select(y,max(.0,y)-height,t>=land),ob.motion.z*horizontal);
    let size=max(.00001,length(ob.m[0].xyz));
    p=grenzRotate(p,ob)*smoothstep(.0,.011,t)+displace/size;
 }
 if(tag==177.||tag==178.){p=grenzAudience(ob,p,v.uv,false);}
 if(tag==179.){p=grenzFlag(v.uv,ob);}
// NORMAL
 if(ob.detail.w==171. && ob.params.x==2.){n=grenzRotate(n,ob);}
 if(ob.detail.w==177.||ob.detail.w==178.){n=grenzAudience(ob,n,v.uv,true);}
 if(ob.detail.w==179.){
    let du=grenzFlag(v.uv+vec2f(.001,.0),ob)-local;
    let dv=grenzFlag(v.uv+vec2f(.0,.001),ob)-local;
    n=normalize(cross(du,dv));
 }
