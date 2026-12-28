fn skyMetal(n:vec3f,v:vec3f)->vec3f{
    return ICE*(.137+.93*sat(n.y)+2.1*sat(dot(reflect(-v,n),c.sun.xyz)));
}
// BODY
if tag==302.{
    let cell=veil(n*1.41+c.eye.w*.041);
    let star=vec3f(1.,.317,.076)*(.516+3.1*cell.g+9.4*cell.b*cell.r);
    return Buffers(vec4f(star,1.),vec4f(n*.5+.5,rough));
}
if tag==301.{
    let view=abs(dot(n,V));
    let rndLight=step(.73,hash(floor(s.uv.x*713.)));
    base*=.247;
    let activeStrip=rndLight*exp(-s2((s.uv.y-.44)*31.));
    let colour=base*skyMetal(n,V)+vec3f(1.,.381,.0601)*(.237*(1.-view)+activeStrip);
    return Buffers(vec4f(colour,1.),vec4f(n*.5+.5,rough));
}
