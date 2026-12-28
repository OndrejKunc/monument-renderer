// The page rotates about the gutter while its outer corner lags behind.
fn craftLeaf(uv:vec2f,side:f32,moving:f32)->vec3f{
    let t=c.aux[2].x;
    let x=uv.x;
    let a=PI*moving*t+.48*moving*sin(t*PI)*(.4-x+.42*uv.y);
    let z=(uv.y-.5)*3.478;
    let edge=.093*sin(PI*x)+.021*sin(PI*uv.y+.2*x);
    let u=2.591*x;
    let lift=.13*pow(x,.52)+edge+.039*moving;
    return vec3f(side*u*cos(a),.281+u*sin(a)+lift,z);
}
// BODY
if(tag==802.){
    let q=v.pos;
    let u=clamp((-q.z-.48)/1.28,0.,1.);
    let wave=7.*u-18.3*c.eye.w;
    p.y+=u*(.12*sin(wave)+.038*sin(wave*2.13)+.03*q.y);
    p.x+=u*(.068*cos(wave*1.2));
}
if(tag==812.){p=craftLeaf(v.uv,ob.params.y,ob.motion.x);}
// NORMAL
if(ob.detail.w==812.){
    let u=craftLeaf(v.uv+vec2f(.001,0.),ob.params.y,ob.motion.x)-local;
    let w=craftLeaf(v.uv+vec2f(0.,.001),ob.params.y,ob.motion.x)-local;
    n=normalize(cross(w,u));
}
