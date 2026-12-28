// BODY
if tag==763. {
    p=v.pos;
    let u=smoothstep(.103,.947,v.uv.x);
    p.x+=.043*u*sin(1.13*c.eye.w-5.649*u+1.54*p.x+.697*p.z);
    p.y+=.019*u*cos(.97*c.eye.w+1.731*p.x);
}

if tag==760. || tag==761. || tag==762. || tag==765. {
    let h=v.pos.y;
    let x=abs(v.pos.x);
    let cheek=smoothstep(-.621,-.487,h)*(1.-smoothstep(-.243,-.071,h));
    let bridge=smoothstep(-.577,-.36,h)*(1.-smoothstep(-.15,.087,h));
    let reach=1.-smoothstep(.147,.301,x);
    p.x-=v.pos.x*(.286*cheek*reach+.067*bridge*exp(-s2(x/.136)));
    p.y+=.034*cheek*reach;
    p.z-=.049*exp(-s2((h+.379)/.142)-s2(x/.167))+.013*bridge*exp(-s2(x/.093));
}
