// The quiet hand-off of light from the conductor to the closed eyelid.
// BODY
 if(tag==777.){
    let u=v.uv.x;
    let seed=v.uv.y;
    let t=c.eye.w;
    let age=t-25.137-.219*seed-.327*ob.params.x;
    let front=smoothstep(.0,1.574,age);
    let wave=(.011+.066*(1.-c.aux[5].z))*(1.-smoothstep(.44,.741,u));
    p=mix(v.n,p,smoothstep(-.05,.011,front-u));
    let phi=12.317*u+seed*3.1-3.881*t;
    p.y+=wave*sin(phi);
    p.x+=wave*.361*cos(phi);
    p.z+=wave*.727*cos(phi);
    if(c.aux[5].x<=.0){p=vec3f(.0);}
 }
