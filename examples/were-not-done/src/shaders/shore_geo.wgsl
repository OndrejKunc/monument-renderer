// BODY
if(tag==503. && v.uv.x>.0){
    // Wind twists each rachis about the stem. The first joint is pinned.
    let world=(ob.m*vec4f(.0,.0,.0,1.)).xyz;
    let leaf=p.xz;
    let phase=dot(world.xz,vec2f(.136,.091))+dot(leaf,vec2f(1.11,.86));
    let gust=.173+.123*sin(c.eye.w*2.7-phase)+.041*sin(c.eye.w*4.2+phase);
    let wave=vec3f(gust,-.064*sin(c.eye.w*3.16+.86*phase),.083*cos(c.eye.w*3.71-phase));
    p+=s2(v.uv.y)*wave;
}
if(tag==504.){
    let elapsed=c.eye.w-146.;
    let phase=dot(p.xz,vec2f(.73,.184))-elapsed*3.77;
    let wind=.041+.052*sin(phase)+.019*sin(2.81*phase+.3*p.z);
    let range=length(p.xz);
    let front=smoothstep(3.05,3.98,elapsed-range*.0068);
    let shock=p.xz*(.126*front/max(range,1.));
    p+=vec3f(wind+shock.x,-.039*front,.014*cos(.771*phase)+shock.y)*v.uv.y;
}
