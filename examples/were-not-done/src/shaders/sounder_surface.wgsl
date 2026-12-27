// Painted range board beneath an antireflection-coated face.
// The sweep and the track cue are timed to meet on the same geographic bearing.
// BODY
if(tag==298.){
    let t=c.eye.w-101.683333;
    let st=vec2f(q.x,-q.z);
    let radius=length(st);
    let theta=atan2(st.x,st.y);
    let line=-1.674+4.784*t;
    let d=fract((line-theta)/TAU)*TAU;
    let echo=exp(-d*1.718);
    let beam=echo*.412+1.6*exp(-d*153.);
    let p0=tex(st*3.721);
    let p1=tex(st*.241);
    let fineDust=tex(st*11.745);
    let pixel=st*vec2f(.5,-.5)+.5;
    let phosphor=textureSample(atlas,linearAtlas,pixel);
    let offset=(phosphor.r-.5)+.017*(p0.b-.5);
    let coast=exp(-abs(offset)*34.);
    let return0=smoothstep(-.009,.019,offset);
    let decay=exp(-abs(offset)*6.);
    let offshore=1.-return0;
    let flicker=tex(vec2f(radius*2.114+t*.17,sin(theta)*.14));
    let fuzz=(p0.g*.57+fineDust.b*.53);
    let clutter=pow(sat(.67*fuzz+.54*p1.b),4.)*.356;
    let waves=offshore*(.017+clutter*.513+.054*exp(-5.*radius));
    let land=return0*(.063+1.21*decay)*(.021+fuzz*fuzz*1.74)+coast*(.33+.67*fuzz);
    let whiteLine=(1.-smoothstep(.75,.966,radius))*.117;
    let hazy=1.-smoothstep(.882,.956,radius);
    let wash=smoothstep(.011,.096,radius)*(.921+.079*sin(theta*121.+p1.b*5.641));
    let strength=(waves+land)*(1.+2.06*echo)+beam*wash*(.084+.53*flicker.b+.163*p1.r);
    let rim=exp(-abs(radius-.958)*314.);
    let own=exp(-s2(radius/.008));
    let label=phosphor.b;
    let pips=exp(-s2(length((st-vec2f(-.417,.109))*vec2f(.81,1.773)/.021)))
           + exp(-s2(length((st-vec2f(.576,.111))*vec2f(.7,1.1)/.017)))
           + exp(-s2(length(st-vec2f(-.213,-.376))/.011));
    let green=vec3f(.041,.879,.689);
    let ice=vec3f(.22,1.,.817);
    let mark=vec2f(.217,.441);
    let point=length(st-mark);
    let lock=smoothstep(.437,.511,t);
    let signal=exp(-abs(t-.49)*9.);
    let tagpoint=abs(st-mark);
    let ret=(1.-smoothstep(.002,.0037,min(tagpoint.x,tagpoint.y)))*step(.049,point)*(1.-step(.089,point));
    let acquire=1.-smoothstep(.0018,.0047,abs(point-(.055+.013*signal)));
    let contactCore=exp(-s2(point/.014))*4.1;
    let pulse=exp(-192.*abs(point-(t-.447)*.386))*signal;
    let gradient=hazy*strength+(.19*whiteLine+.46*rim)*(.42+.51*p1.r);
    let displays=green*gradient+vec3f(.29,.746,.655)*phosphor.g*.734+ice*(2.45*pips+.988*label+3.46*own);
    let targetColor=vec3f(1.,.317,.033);
    let location=targetColor*(contactCore*(.211+lock*1.141)+
                             lock*(ret+acquire+phosphor.a)*2.192+pulse*.681);
    let granule=1.+.281*(fineDust.g-.5)+.116*(p0.g-.5);
    let scan=.911+.089*sin(st.y*1941.)*(1.-smoothstep(.001,.003,fwidth(st.y)));
    let ghost=pow(sat(1.-dot(n,v)),2.);
    let stain=tex(st*.921);
    a=vec3f(.003,.011,.021)*(.843+.327*stain.r);
    r=.142+.073*stain.g;m=.433;
    n=normalize(n+vec3f(st*.061,.0)+.017*(fineDust.rgb-.5));
    let veil=vec3f(.047,.097,.129)*(.23+.77*stain.r)*ghost;
    radiance+=(displays+location)*scan*granule+veil;
}
