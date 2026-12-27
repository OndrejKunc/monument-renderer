// Ray-cylinder closest approach behind the nickel exhaust. Distortion
// lives on the nozzle axis and cannot cross the foreground tyres.
fn apexHeat(xy:vec2i,ray:vec3f,lim:f32,orig:vec3f)->vec3f{
    let forward=c.aux[5].xyz;
    let nozzle=c.aux[4].xyz+vec3f(.0,.54,.0)-forward*2.589;
    let axis=normalize(-forward+vec3f(.0,.113,.0));
    let offset=c.eye.xyz-nozzle;
    let angle=dot(axis,ray);
    let along=clamp((dot(axis,offset)-angle*dot(ray,offset))/max(.014,1.-angle*angle),.039,1.411);
    let distance=along*angle-dot(ray,offset);
    let p=offset+distance*ray-along*axis;
    let rho=length(p);
    let radius=.109+.145*along;
    if(distance<.071||lim<distance||rho>radius){return orig;}
    let gas=(1.-smoothstep(.0,radius,rho))*(1.-smoothstep(.61,1.731,along));
    let basis=normalize(cross(axis,vec3f(.0,1.,.0)));
    let q=vec3f(dot(p,basis),p.y,along*.331-c.eye.w*3.93);
    let turbulence=vapour(q*3.063);
    let fine=vapour(q*6.403+.147*turbulence.bgr);
    let screen=(.671*turbulence.rg+.329*fine.br-.5)*gas*c.resolution.y*.0071;
    let i=vec2i(floor(screen))+xy;
    let f=fract(screen);
    let a=mix(textureLoad(directTex,i,0),textureLoad(directTex,i+vec2i(1,0),0),f.x);
    let b=mix(textureLoad(directTex,i+vec2i(0,1),0),textureLoad(directTex,i+vec2i(1,1),0),f.x);
    let delta=mix(a,b,f.y).xyz-textureLoad(directTex,xy,0).xyz;
    return max(vec3f(.0),orig+.773*clamp(delta,vec3f(-.63),vec3f(.63)));
}
// BODY
 if(c.fx.w==190.&&(c.aux[4].w==2.||c.aux[4].w==3.)){
    col=apexHeat(xy,ray,dist,col);
 }

 if(c.fx.w==191.){
    // Six shadowed linear-light views of the staging area, with the
    // logarithmic ray length restored in the shield's parallax correction.
    return vec4f(clamp(col,vec3f(.0),vec3f(64.)),log2(1.+8.*dist));
 }
