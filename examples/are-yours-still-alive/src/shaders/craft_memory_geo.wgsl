// BODY
if(tag==848.){
    let u=v.uv.x;
    let seed=fract(v.uv.y*618.031);
    let at=c.aux[3].x-v.uv.y+.024;
    let d=at/(.274+.139*seed);
    let gap=d-u;
    let head=smoothstep(-.032,.0,gap)*(1.-smoothstep(.0,.153,gap));
    let heat=exp(-s2(67.*gap));
    let f=(head*.039+heat*.079)*(.546+.76*seed)*(.741+.597*u);
    p=v.pos+f*v.n;
    p+=sin(PI*u)*vec3f(.719,.413,.973)*cos(3.47*u+8.94*c.eye.w+9.36*seed);
    p+=u*u*(c.aux[5].xyz-vec3f(-19.753,25.674,-21.76));
}
