// Small-scale figures: plant the foot in world space during stance and
// solve the two-bone leg directly during swing. Y is up, forward is +Z.
fn walkStreet(pos:vec3f,limb:f32,offset:vec4f,normalOnly:bool)->vec3f{
    let t=(c.eye.w-offset.w)*offset.y;
    let u=t+offset.x;
    let stride=offset.z;
    let side=sign(limb);
    let joint=abs(limb);
    let phase=fract(u+select(.0,.5,side<.0));
    let phi=TAU*phase;
    let sd=select(.16,1.,stride>.04);
    let gait=stride*t;
    let bodyLift=-stride*(.017+.018*cos(2.*phi-.693))+.0027*sin(1.71*u);
    let stepU=sat((phase-.60)*2.5);
    let swing=stepU*stepU*(3.-2.*stepU);
    let ankle=vec2f(.093+.108*stride*s2(sin(stepU*PI)),stride*(.30-phase+swing));
    let hip=vec2f(.919+bodyLift,.0);
    let footDir=ankle-hip;
    let run=length(footDir);
    let along=footDir/max(.001,run);
    let fall=(run*run+.438*.438-.432*.432)/max(.001,2.*run);
    let bend=sqrt(max(.0,.438*.438-fall*fall));
    let knee=hip+along*fall+vec2f(along.y,-along.x)*bend;
    let axis=select(knee-hip,ankle-knee,joint>1.5);
    let leg=normalize(axis);
    var q=pos;
    var angle=.0;
    var before=vec2f(.0);
    var after=vec2f(.0);
    if(joint==1.||joint==2.){
        angle=atan2(-leg.y,-leg.x);
        before=select(vec2f(.919,.0),vec2f(.481,.0),joint>1.5);
        after=select(hip,knee,joint>1.5);
    }else if(joint==3.){
        before=vec2f(.093,.0);
        after=ankle;
        angle=s2(sin(stepU*PI))*.127*stride;
    }else{
        if(joint==4.){
            angle=stride*.267*cos(phi-.497)+.031*sin(4.3*u);
        }
        before=vec2f(1.411,.003);
        after=before+vec2f(bodyLift,.0);
    }
    q=vec3f(q.x,spin(angle)*(q.yz-select(before,vec2f(.0),normalOnly)));
    if(!normalOnly){
        q+=vec3f(.0,after+vec2f(.0,gait));
        q.x+=.0147*sd*sin(TAU*u)*smoothstep(.0,.831,pos.y);
    }
    return q;
}
// BODY
 if(tag==184.){p=walkStreet(p,ob.params.x,ob.motion,false);}
// NORMAL
 if(ob.detail.w==184.){n=walkStreet(n,ob.params.x,ob.motion,true);}
