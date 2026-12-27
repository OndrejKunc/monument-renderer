// The shuttle traverses the width of the wheel and locks in a raised socket.
// x is material length, not world-space length. The two sides of the break
// meet at x=0 on the very same irregular line until their individual threads part.
fn strap(st:vec2f,ob:Object)->vec3f{
    let t=c.eye.w;
    let k=ob.motion.y;
    let signX=ob.motion.x;
    let w=ob.motion.z;
    let len=ob.motion.w;
    let delay=t-ob.params.x;
    let towards=ob.params.y;
    let feed=2.*smoothstep(-.196,.196,delay)-1.;
    let l=st.x;
    let r=st.y-.5;
    let slot=towards*len*feed;
    let tearAt=74.437+(5.-k)*.114;
    let rip=.118*abs(r)+.006*sin(r*51.+k)+.004*cos(r*83.);
    let age=max(.0,t-tearAt-rip);
    let wave=smoothstep(.0,.046,age);
    let ageRoll=max(.0,t-tearAt-.017);
    let tau=mix(ageRoll,age,exp(-l*23.-ageRoll*13.4));
    let ret=smoothstep(.012,.572,tau);
    let extended=l*len;
    let tooth=.017*sin(r*28.19+7.*k)+.011*sin(r*74.91)+.078*r+.004*cos(r*173.);
    // The broken ends of the warp yarns are free to recoil and twist.
    let yarn=pow(.5+.5*sin(r*249.4+5.34*k),5.);
    let edge=exp(-19.*l);
    let breakLine=(tooth-signX*wave*.048*yarn)*edge;
    let offset=signX*extended+(feed-1.)*len*towards+breakLine;
    let travel=offset+signX*len*ret*1.14;
    let x=clamp(travel,-len,len);
    let span=1.-pow(abs(x)/len,1.8);
    let pulse=(1.-feed*feed);
    let nearSlot=1.-smoothstep(.0,.86,abs(x-slot));
    let spring=span*exp(-9.7*max(.0,delay-.184))*(.32+.68*pulse)*(1.-nearSlot);
    let wind=cos(7.7*x-45.*delay+1.63*k);
    let bow=.086*span+.018*spring*(1.+wind);
    let release=sin(PI*ret)*edge;
    let free=1.-smoothstep(.0,1.23,l*len);
    let snap=free*wave*span;
    let phi=7.231*l+signX*1.74+1.165*k+tau*16.;
    let tensionWave=sin(smoothstep(.0,.531,tau)*PI);
    let twist=.167*spring*wind+snap*tensionWave*(.39+.91*sin(phi));
    let yShift=.016*spring*sin(x*3.1+27.*delay)+snap*tensionWave*(.272*sin(phi+.87)+.067*signX);
    let zShift=snap*tensionWave*(.274+.179*cos(phi))+release*.057;
    let weave=.0039*cos(25.*r-2.1*x+.417*k)+.0023*cos(40.*r+1.83*x);
    let lip=.0037*exp(-abs(.457-abs(r))*127.);
    let y=r*w*cos(twist)+yShift;
    let z=bow+span*(weave+lip)+r*w*sin(twist)+zShift;
    return vec3f(x,y,z);
}
// BODY
if(tag==35.){p=strap(v.uv,ob);}
// NORMAL
if(ob.detail.w==35.){
    let a=strap(v.uv+vec2f(.0004,.0),ob)-local;
    let b=strap(v.uv+vec2f(.0,.0004),ob)-local;
    n=normalize(cross(a,b)*ob.motion.x+vec3f(0.,0.,.0000000001));
}
