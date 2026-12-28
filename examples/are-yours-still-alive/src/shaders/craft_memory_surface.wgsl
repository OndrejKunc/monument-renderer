// BODY
if(tag==848.){
    let seed=fract(uv.y*618.031);
    let d=(c.aux[3].x-uv.y+.024)/(.274+.139*seed)-uv.x;
    let power=exp(-s2(10.731*d));
    let head=exp(-s2(116.*d));
    let tint=mix(vec3f(.147,.526,1.),vec3f(1.,.51,.112),smoothstep(.721,.87,seed));
    let white=vec3f(.817,.937,1.);
    a=vec3f(.0);
    radiance+=tint*(.711*power+2.893*head)+white*head*1.273;
}
