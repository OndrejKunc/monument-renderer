// Extra material functions are placed at module scope.
fn chatter(p:vec3f)->f32 {
    let a=sin(dot(p,vec3f(619.,982.,112.)));
    let b=sin(dot(p,vec3f(-1279.,-31.,695.)));
    return a*.7+b*.3;
}
// BODY
if tag==1. {
    let grain=chatter(s.p);
    base*=1.+grain*.03;
    rough+=grain*.026;
}
if tag==2. {
    let p=normalize(s.p-vec3f(0.,.29,0.));
    let enamel=.5+.5*cos(p.x*48.+sin(p.y*26.)*2.+4.*p.z);
    base*=.87+.28*enamel;
}
if tag==3. {
    let rho=length(s.p.xz);
    let r=abs(fract(rho*.5)-.5);
    let bevel=1.-smoothstep(.0,.006,r);
    let radius=smoothstep(.945,1.59,rho);
    let sweep=.015*chatter(s.p)+.48+.38*sin(7.*atan2(s.p.z,s.p.x)+.33);
    let band=1.-smoothstep(.0,.004,abs(r-.015));
    let engraving=max(band*.6,bevel);
    let stone=vec3f(.0028,.0068,.012)*(.75+sweep);
    base=mix(stone,vec3f(.26,.116,.036),engraving)*radius;
    rough=.83-.44*engraving;
}
