// A soft tremor of the fingers propagates into her distal filaments.
// BODY
 if(tag==766.||tag==768.||tag==769.){
    let front=smoothstep(.331,.941,p.y);
    let wave=.0071*front*sin(4.1*c.eye.w+7.*p.x);
    p.z+=wave;
    if(tag==769.){
        let t=c.eye.w;
        let seed=fract(v.uv.y*11781.16);
        let vapor=.002+.06*pow(seed,11.);
        p+=vapor*vec3f(sin(.86*t+seed*TAU),cos(t+24.31*seed),cos(1.31*t+7.13*seed));
        let eye=c.eye.xyz-ob.m[3].xyz;
        let b=normalize(transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*eye);
        let side=normalize(cross(vec3f(.0,1.,.0),b));
        let up=cross(b,side);
        p+=v.uv.y*(cos(v.uv.x)*side+sin(v.uv.x)*up);
    }
 }
 if(tag==774.){
    let u=v.uv.x;
    let seed=v.uv.y;
    let A=vec3f(-.067,-.416-.173*seed,.016);
    let B=c.aux[5].xyz;
    let C=c.aux[2].xyz;
    let D=c.aux[1].xyz;
    let q0=mix(A,B,u);
    let q1=mix(B,C,u);
    let q2=mix(C,D,u);
    let a=mix(q0,q1,u);
    let b=mix(q1,q2,u);
    let axis=normalize(b-a);
    let side=normalize(cross(vec3f(.134,.164,1.),axis));
    let up=cross(axis,side);
    let phase=1.617*c.eye.w-6.7*u+1.86*p.x+7.*seed;
    let x=p.x+u*.173*sin(phase);
    let z=p.z+u*.143*cos(1.37*phase);
    p=mix(a,b,u)+side*x+up*z-axis*(p.y+8.*u);
 }

 if(tag==775.||tag==776.){
    let elapsed=c.aux[0].x;
    let seed=fract(v.uv.y*92831.41);
    let angle=3.1*elapsed+2.7*seed;
    let speed=.367+seed*1.317;
    let u=select(v.uv.x,fract(p.x+elapsed*speed),tag==775.);
    let start=smoothstep(-.473,.017,elapsed);
    let spread=.174+.826*start;
    let edge=pow(max(.000001,4.*u*(1.-u)),.61);
    let offset=spin(angle+u*1.7)*p.yz;
    let source=c.aux[4].xyz;
    let tip=c.aux[3].xyz;
    let point=mix(source,tip,u*start);
    let side=normalize(cross(vec3f(.0,1.,.0),c.eye.xyz-point));
    let up=cross(normalize(c.eye.xyz-point),side);
    let spark=select(.0,v.uv.y,tag==775.)*spread;
    let wave=.047*edge*sin(1.71*u+5.73*elapsed);
    let thread=select(1.,.117+.883*edge,tag==775.);
    p=point+vec3f(.0,wave+offset.x*spread*thread,offset.y*spread*thread);
    p+=spark*(cos(v.uv.x)*side+sin(v.uv.x)*up);
    if(elapsed<-.489){p=source;}
 }
 if(tag==779.){
    let t=c.eye.w;
    let seed=fract(v.uv.y*12792.7);
    let base=(ob.m*vec4f(p,1.)).xyz;
    let lag=distance(base,c.aux[3].xyz)*.162;
    let u=c.aux[0].x-lag;
    let age=max(.0,u);
    let motion=.073*sin(seed*TAU+t*5.7);
    let path=vec3f(sin(seed*8.14+age*7.31),1.,cos(seed*12.7+age*2.7));
    p+=age*((.073+1.273*pow(seed,3.7))*v.n+motion*path);
    let eye=c.eye.xyz-ob.m[3].xyz;
    let b=normalize(transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*eye);
    let side=normalize(cross(vec3f(.0,1.,.0),b));
    let up=cross(b,side);
    p+=v.uv.y*smoothstep(-.047,.063,u)*(cos(v.uv.x)*side+sin(v.uv.x)*up);
 }
