// All branches and their cell bodies displace in the same medium.
// BODY
 if(tag>=780.&&tag<=784.){
    let world=(ob.m*vec4f(v.pos,1.)).xyz;
    let t=c.eye.w-121.27;
    if(tag==783.){
        let u=v.uv.x;
        let age=c.eye.w-mix(ob.params.x,ob.params.y,u)-.136*v.uv.y;
        let life=smoothstep(-.156,-.037,age)*(1.-smoothstep(.187,.561,age));
        let visible=smoothstep(.317,.831,distance(c.eye.xyz,world));
        p=mix(v.n,p,life*visible);
    }
    if(tag==784.){
        let u=v.ao;
        let seed=fract(v.uv.y*11781.16);
        let age=c.eye.w-mix(ob.params.x,ob.params.y,u)-.139*seed;
        let life=smoothstep(-.21,-.043,age)*(1.-smoothstep(.311,.74,age));
        let visible=smoothstep(.31,.761,distance(c.eye.xyz,world));
        p+=v.n*(.016+.283*seed)*max(.0,age);
        let dir=normalize(c.eye.xyz-world);
        let side=normalize(cross(vec3f(.0,1.,.0),dir));
        let up=cross(dir,side);
        p+=visible*life*v.uv.y*(cos(v.uv.x)*side+sin(v.uv.x)*up);
    }
    let wave=vec3f(.053*sin(.763*world.y+.81*world.z+1.216*t),
                   .066*sin(.693*world.x+.517*world.z+1.431*t),
                   .039*sin(.517*world.x-.361*world.y+1.043*t));
    let radius2=max(dot(ob.m[0].xyz,ob.m[0].xyz),.0001);
    p+=transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*wave/radius2;
 }
