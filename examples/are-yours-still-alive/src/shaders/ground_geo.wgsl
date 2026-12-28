// BODY
if ob.detail.w==319.{
    let fall=1.-v.uv.y;
    let u=p.x*3.71+p.y*2.7;
    p.x+=.103*fall*fall*sin(2.83*c.eye.w+u);
    p.z+=.069*fall*sin(4.73*c.eye.w+3.2*p.x);
}

if ob.detail.w==318. && c.fx.w!=321. && c.fx.w!=322.{
    let key=ob.m[3].xz;
    let a=h2(floor(p.xz*1.61)+key*.711);
    p*=.91+.237*a;
    p.y+=.21*(a-.5);
}

if ob.detail.w==337.{
    let t=c.eye.w;
    let gust=sin(t*3.17+p.y*11.41)+.31*cos(t*4.71+p.z*6.37);
    let loose=smoothstep(.116,.33,-p.y)*v.uv.x;
    p.x+=.021*loose*gust;
    p.z+=.011*loose*sin(t*4.31+p.x*9.);
}
if ob.detail.w==336.{
    p.x+=.007*s2(v.uv.x)*sin(2.713*c.eye.w+9.3*p.z+13.41*p.y);
}
