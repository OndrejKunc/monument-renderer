// The cloth is held along the ribs and the two edges. Between them only
// millimetres of movement survive the pull of the doped linen.
fn wingBreath(p:vec3f,st:vec2f)->f32{
    let t=c.eye.w-12.62;
    let chord=st.y;
    let bay=s2(sin(PI*st.x));
    let lag=t-.0091*p.x;
    let a=8.41*chord-26.317*lag+1.173*p.x+3.1*p.y;
    let pulse=.66*sin(a)+.343*sin(1.913*a+.713*p.x);
    let hold=s2(sin(PI*chord))*(1.-smoothstep(.611,.711,chord));
    return .00267*bay*hold*pulse;
}

// Two lengths of silk anchored at one knot. The centre of each strip is
// pushed aft while the free edge rolls in the wake of the open cockpit.
fn wingSilk(st:vec2f,panel:f32)->vec3f{
    let t=c.eye.w-12.62;
    let u=st.y;
    let v=2.*st.x-1.;
    let reach=mix(1.513,.573,panel);
    let phase=10.173*u-21.87*t+panel*.761;
    let twist=.431*sin(5.413*u-10.61*t+panel*.91)+.47*sin(11.31*u-18.7*t)-.347*panel;
    let drift=.463*sin(1.3*t-.13);
    let feather=u*(.67+.33*u);
    let width=(.063-.021*panel)*(1.-.027*u);
    let hem=.007*cos(6.7*v+5.11*u-2.1*t);
    let gust=.087*sin(phase)+.031*sin(1.613*phase-.713)+.011*sin(2.81*phase+.41);
    let y=.836+(.089-.116*panel)*u+gust*feather*(1.-.67*panel);
    let x=-.059-.019*panel+.113*u*sin(4.3*u+drift+panel*.27)+.049*u*cos(1.07*phase);
    let end=.041*abs(v)*u*u+.011*v*panel;
    let z=-.467-u*reach+.013*feather*sin(phase)+end;
    return vec3f(x+width*v*sin(twist),y+width*v*cos(twist)+hem,z+.017*v*feather*cos(phase));
}

// BODY
if(tag==888.&&ob.params.x>0.){
    p.y+=wingBreath(p,v.uv);
}
if(tag==889.){
    p=wingSilk(v.uv,ob.params.x);
}
// NORMAL
if(ob.detail.w==888.&&ob.params.x>0.){
    let h=local.y-v.pos.y;
    let da=wingBreath(v.pos,v.uv+vec2f(.001,.0))-h;
    let db=wingBreath(v.pos,v.uv+vec2f(.0,.001))-h;
    n=normalize(n+n.y*vec3f(-3371.*da,.0,567.*db));
}
if(ob.detail.w==889.){
    let du=wingSilk(v.uv+vec2f(.001,.0),ob.params.x)-local;
    let dv=wingSilk(v.uv+vec2f(.0,.001),ob.params.x)-local;
    n=normalize(cross(du,dv));
}
