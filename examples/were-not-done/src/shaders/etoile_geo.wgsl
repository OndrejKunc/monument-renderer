// Orthogonal hanging standard. The broad mode lags behind the suspension.
// Each secondary pleat transports a wave along the warp. Compensate for
// the lost chord of the projected arc, so the cloth gathers at its edges.
fn etoileDrop(uv:vec2f)->vec3f{
    let t=c.eye.w-76.771;
    let u=(uv.x-.5)*12.42;
    let d=(1.-uv.y)*18.63;
    let h=1.-uv.y;
    let onset=smoothstep(.011,.511,t);
    let secure=1.-exp(-d*1.227);
    let free=smoothstep(.16,1.,h);
    let border=max(smoothstep(4.611,6.21,abs(u)),smoothstep(4.567,8.677,abs(d-9.315)));
    let sail=secure*(.231+.769*max(border,onset));
    let cloud=1.416*t-.07*d+.133*u;
    let current=.511*sin(cloud)+.69*sin(t*2.664-.191*d+.943);
    let fold=.637*u+.977*cos(2.411*t-.14*d)+.157*d;
    let fold2=1.37*u-.281*d+1.23*sin(.153*d-3.177*t)+.931;
    let fold3=3.236*u+.37*d+.233*sin(9.173*uv.y-1.414*t)+.314*sin(fold)-1.334*t;
    let a=(.337+.137*free)*sail*(.71+.337*sin(1.831*t-.179*d));
    let b=(.293+.121*free)*sail;
    let e=(.191+.127*sin(2.371*t+.671*d))*sail;
    let strength=a*a+b*b+e*e;
    let arc=u*(1.-.249*strength)-.124*(a*a*sin(fold*2.)/.637+
                  b*b*sin(fold2*2.)/1.37+e*e*sin(fold3*2.)/3.236);
    let wind=onset*free;
    let pleat=a*sin(fold)/.637+b*sin(fold2)/1.37+e*sin(fold3)/3.236;
    let spacing=12.342/20.;
    let pin=sin((u+6.171)*TAU/spacing);
    let tension=pin*secure*exp(-d*1.167);
    let bias=.37*sin(t*1.841+.559*d-.471*u);
    let fringe=.057*sin(u*7.713+1.633*fold2-.93*d)*sail;
    let gathered=secure*(.043*sin(2.917*u+.311*d+bias+1.231*t)+
                     .017*sin(4.973*u-.533*d-.714*fold2)+.014*cos(1.957*d+.711*fold));
    let posX=arc+wind*(.443+.611*sin(cloud+.419));
    let turn=(1.+.67*current)*wind;
    let posY=9.315-d+wind*(.357+.174*cos(fold)+.129*cos(1.273*fold2+.6))+
              .043*tension-.019*fringe;
    let posZ=pleat+gathered+.136*tension+.27*fringe+turn*(1.243+.139*u)+
              wind*.234*sin(1.411*fold+.221*d)+.024*sail*sin(5.41*u-.749*d+3.611*t);
    return vec3f(posX,posY,posZ);
}
// Pass a wave through the cloth by integrating angles from the fastened
// hoist rather than offsetting its external silhouette. Vertical gathers
// and the diagonal wave at each free corner lag the large mode.
fn etoileFly(uv:vec2f,ob:Object)->vec3f{
    let t=c.eye.w-76.771;
    let phase=ob.params.y;
    let gust=.57+.21*sin(1.03*t+.13*phase)+.17*cos(3.21*t+phase);
    let wave=t*4.211+phase+.33*sin(1.97*t+phase);
    let y=uv.y-.5;
    let u1=uv.x;
    let size=length(ob.m[0].xyz)/max(.001,length(ob.m[1].xyz));
    let stepU=u1/9.;
    var p=vec3f(-.5,y,.0);
    for(var k=0;k<9;k++){
        let u=(f32(k)+.5)*stepU;
        let mode=7.433*u-wave+.937*y+.34*sin(4.41*y+1.53*u);
        let ripple=2.257*mode+.41*sin(4.17*y)-2.17*y;
        let flutter=3.149*mode+3.173*y;
        let turn=.149*cos(3.116*t+phase)+(.441+.227*gust+.187*u)*sin(mode)
                +.117*cos(ripple)+.091*sin(flutter)+.113*u*sin(17.553*u+5.311*y-9.17*t);
        let up=-.211*(1.-u*1.41)+.11*sin(mode+1.917)+.061*u*cos(ripple+.777)
                +.057*u*u*sin(18.731*u+3.817*y-8.73*t);
        p+=vec3f(cos(turn)*cos(up),size*sin(up),size*sin(turn)*cos(up))*stepU;
    }
    let gather=sin(PI*u1);
    p.z+=.013*gather*sin(13.71*y+3.771*u1+wave*.61)+.011*u1*sin(24.1*y+wave*.813);
    p.y-=.036*gather;
    return p;
}
// An independent downbeat reaches each row. Plant the feet on the setts
// and rotate both forearms from the same sockets as the coat seams.
fn etoileCheer(ob:Object,point:vec3f,limb:f32,asNormal:bool)->vec3f{
    let phase=ob.params.x;
    let motion=ob.motion.w;
    let t=c.eye.w+.081*sin(1.71*phase);
    let wave=(t-76.771)*(3.71+.31*sin(phase))+phase;
    let first=min(abs(t-78.657),abs(t-79.396));
    let second=min(abs(t-81.741),abs(t-83.941));
    let third=min(abs(t-84.471),abs(t-85.217));
    let shout=exp(-17.71*s2(min(min(first,second),third)));
    let sway=.63*sin(wave)+.317*sin(1.513*wave+.71);
    let shoulder=.677*sway+.461*sin(wave*1.257+limb*1.137);
    let rock=.039*motion*sin(.743*wave);
    let turn=(.191*shoulder-.071*shout)*limb*motion;
    let pitch=(.231*sin(wave*.791+limb)-.097*shout)*abs(limb)*motion;
    let w=select(1.,.0,asNormal);
    let pivot=vec3f(.179*sign(limb),1.423,.0)*w;
    var pp=point-pivot;
    pp=vec3f(spin(turn)*pp.xy,pp.z);
    pp=vec3f(pp.x,spin(pitch)*pp.yz);
    pp+=pivot;
    let bend=select(smoothstep(.121,.991,point.y),1.,asNormal);
    pp=vec3f(spin(rock*bend)*pp.xy,pp.z);
    pp.y+=w*bend*motion*(.021*sway+.069*shout);
    return pp;
}
// BODY
 if(tag==280.){p=etoileCheer(ob,p,v.uv.x,false);}
 if(tag==7. && ob.motion.w==277.){p=etoileFly(v.uv,ob);}
 if(tag==274.){
    let t=c.eye.w;
    p.x+=.24*(p.y+1.)*sin(t*12.3-p.y*1.7);
    p.y+=.21*(p.y+1.)*cos(t*14.139);
 }
 if(tag==275.){p=etoileDrop(v.uv);}
// NORMAL
 if(ob.detail.w==280.){n=etoileCheer(ob,n,v.uv.x,true);}
 if(ob.detail.w==7. && ob.motion.w==277.){
    let du=etoileFly(v.uv+vec2f(.00041,.0),ob)-local;
    let dv=etoileFly(v.uv+vec2f(.0,.00041),ob)-local;
    n=normalize(cross(du,dv));
 }
 if(ob.detail.w==275.){
    let du=etoileDrop(v.uv+vec2f(.00011,.0))-local;
    let dv=etoileDrop(v.uv+vec2f(.0,.00011))-local;
    n=normalize(cross(du,dv));
 }
