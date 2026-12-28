// The pivot lies on the outer circumference of the blade in object space.
// Use the same rigid rotation for the depth, shadow and colour passes.
// BODY
if ob.params.y!=0. {
    let pivot=vec2f(ob.params.x,0.);
    let spun=pivot+spin(ob.params.y*c.aux[2].y)*(p.xy-pivot);
    p=vec3f(spun,p.z);
}
if ob.detail.w==207. {
    let flux=c.aux[2].z;
    p+=.021*flux*sin(37.*p.zxy+vec3f(c.aux[2].x*11.));
    if flux<.001 {p=ZERO;}
}
if ob.detail.w==208. {
    let age=c.aux[2].x-ob.params.z;
    let alive=smoothstep(.0,.091,age)*(1.-smoothstep(.247,.891,age));
    let flight=age*ob.params.w;
    let radius=c.aux[3].w+flight*(1.-.41*age);
    p=vec3f(p.xy*alive,radius+p.z*alive*(.006+.011*ob.params.w));
}
// NORMAL
if ob.params.y!=0. {
    n=vec3f(spin(ob.params.y*c.aux[2].y)*n.xy,n.z);
}
