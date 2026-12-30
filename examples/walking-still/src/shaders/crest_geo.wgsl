// The last metre of the path is fixed at the lip of an escarpment.
// The land beyond it turns outward about that lip, progressively later
// around the more distant banks. Return an offset in world metres.
fn crestEdge(xz:vec2f)->vec2f {
    return xz-min(vec2f(1.74,2.94),max(vec2f(-100.,-2.94),xz));
}
fn crestDate(r:f32)->f32 {
    return 50.66+1.51*(1.-exp(-.132*r));
}
fn crestEar(root:vec2f,seed:f32)->f32{
    let radius=length(crestEdge(root));
    let wind=.063*sin(root.x*3.47-root.y*2.83)+.044*cos(root.x*1.79+root.y*5.77);
    return crestDate(radius)-.54+.036*root.x+.061*seed+wind;
}
fn crestRotate(p:vec3f,start:f32)->vec3f {
    let edge=crestEdge(p.xz);
    let radius=length(edge);
    let end=crestDate(radius);
    let u=smoothstep(end-2.62,end,c.eye.w);
    let a=(1.-u)*1.570796;
    let fold=(cos(a)-1.)*.928*edge;
    let y=(start-p.y)*sin(a);
    return vec3f(fold.x,y,fold.y);
}
// Translate a masonry course through its own basis. The normals, grooves,
// flags and window frames ride with the stone, even on the skew stair.
fn crestDrop(m:mat4x4f,lift:f32)->vec3f{
    let x=m[0].xyz;
    let y=m[1].xyz;
    let z=m[2].xyz;
    let t=cross(y,z);
    let det=dot(x,t);
    if(abs(det)<.00000000001){return ZERO;}
    return vec3f(t.y,cross(z,x).y,cross(x,y).y)*(lift/det);
}
// BODY
 if((ob.params.z== -61. && c.eye.w>52.43) || (ob.params.z== -62. && c.eye.w<50.81)){
    return ZERO;
 }
 if(tag==431.){
    p+=crestRotate(v.pos,v.uv.x);
    // Erode the lip down the bedding planes. The upper path remains
    // fixed and the folded face goes flat under the approaching fields.
    let h=v.uv.x;
    let extent=smoothstep(.096,.78,-h)*(1.-smoothstep(5.83,8.06,-h));
    let old=1.-smoothstep(-.83,-.17,c.eye.w-crestDate(length(crestEdge(v.pos.xz))));
    let t=v.pos.x-abs(v.pos.z)*.65-.193*h;
    let fold=.067*sin(t*3.974+.62*h)+.061*abs(sin(t*8.371-1.387*h));
    let ledge=.044*sin(7.46*h+2.581*t)+.039*sin(3.47*h+1.79*t);
    let cleft=.097*exp(-s2(4.1*sin(1.63*t-.52*h+.529)));
    let out=normalize(vec2f(.01+smoothstep(-.38,1.63,v.pos.x),clamp(v.pos.z,-1.,1.)));
    p+=vec3f(out.x,0.,out.y)*extent*old*(fold+ledge-cleft);
 }
 if(tag==432.){
    let centre=ob.m[3].xyz+vec3f(c.aux[0].x,.0,.0);
    let r=length(crestEdge(centre.xz));
    let age=c.eye.w-crestDate(r)+.257+ob.motion.y;
    if(age<.0 || age>1.17){return ZERO;}
    let h=age*(3.74-3.13*age)*ob.motion.z;
    let f=ob.motion.w;
    let wind=vec3f(age*(1.71+.93*f),h+.041,age*(.13-1.44*f));
    let gust=sin(TAU*f+13.8*age)*.043*age;
    let size=smoothstep(.0,.13,age)*(1.-smoothstep(.77,1.17,age));
    p=wsOffset(p*size,ob,wind+crestRotate(centre,ob.motion.x)+vec3f(gust,-gust,1.37*gust));
 }
 if(tag==210.){
    let root=ob.m[3].xyz+vec3f(c.aux[0].x,.0,.0);
    let sprout=crestEar(root.xz,ob.motion.x);
    let q=smoothstep(sprout-.16,sprout+.636,c.eye.w);
    p*=vec3f(sqrt(q),q,sqrt(q));
    if(q==.0){return ZERO;}
    let push=crestRotate(root,ob.motion.y);
    p+=vec3f(dot(ob.m[0].xyz,push),dot(ob.m[1].xyz,push),dot(ob.m[2].xyz,push))
        /max(.000001,dot(ob.m[0].xyz,ob.m[0].xyz));
 }
 if(tag==216. || tag==237.){
    let world=(ob.m*vec4f(p,1.)).xyz+vec3f(c.aux[0].x,.0,.0);
    let r=length(crestEdge(world.xz));
    let start=-6.33-.96*r;
    let push=crestRotate(world,start);
    let enter=smoothstep(crestDate(r)-.34,crestDate(r)+.41,c.eye.w);
    p=wsOffset(p,ob,push-vec3f(.0,(1.-enter)*1.36,.0));
 }
 if(tag==218. && ob.params.z==.0){
    if(c.eye.w<ob.motion.x-.26){return ZERO;}
    let centre=ob.m[3].xyz+vec3f(c.aux[0].x,.0,.0);
    let r=length(crestEdge(centre.xz));
    let wick=smoothstep(ob.motion.x-.26,ob.motion.x+.01,c.eye.w);
    p=wsOffset(p*vec3f(wick,1.,wick),ob,crestRotate(centre,-6.33-.96*r+.068));
 }
 if((tag==0. || (tag>=200. && tag<250.)) && ob.params.z>45. && ob.params.z<60.){
    let centre=ob.m[3].xz+vec2f(c.aux[0].x,.0);
    let delay=select(.0,crestDate(length(crestEdge(centre)))-50.66,ob.params.w<.0);
    let t=c.eye.w-ob.params.z-delay;
    if(t<.0){return ZERO;}
    let h=abs(ob.params.w);
    let u=smoothstep(.0,.431+min(h,15.)*.066,t);
    if(u<1.){p+=crestDrop(ob.m,(u-1.)*h);}
 }
 if(tag==219.){p*=smoothstep(52.31,54.17,c.eye.w);}
