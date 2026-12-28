fn archiveSun(ro:vec3f,ray:vec3f,depth:f32,xi:f32)->vec3f{
    // Sunlight shafts from the central glazed compass. Preserve legible
    // shadow detail near the reader when seen from high in the gallery.
    let stepLen=min(depth,171.)/18.;
    var t=0.;
    let axis=vec3f(-.16,.975,-.21);
    for(var i=0;i<18;i++){
        let p=ro+ray*(stepLen*(f32(i)+xi));
        let uv=p.xz+(axis.xz/axis.y)*(p.y+11.);
        let r=length(uv);
        let slit=.52+.48*smoothstep(.03,.38,abs(sin(12.*atan2(uv.x,uv.y))));
        let lens=exp(-r*r/830.);
        let mist=.43+.606*vapour(p*.0158+vec3f(.317,c.eye.w*.0011,.36)).g;
        t+=mist*slit*(lens+exp(-r*r/99.)*1.72);
    }
    return vec3f(.00188,.00126,.00067)*stepLen*t*(1.-c.aux[3].y*.7);
}
// BODY
if(c.fx.w==836.){
    if(c.aux[3].y>.5) {
        // Blue light scatters inside the projection while the room behind it
        // is absorbed. The dust and face keep their true parallax.
        let axis=c.aux[5].xyz-c.eye.xyz;
        let focal=dot(axis,ray);
        let separation=length(axis-focal*ray);
        let density=1.-smoothstep(.917,1.747,separation/c.aux[3].z);
        let obscured=smoothstep(focal+7.,focal+23.,dist);
        col=mix(col,vec3f(.0023,.0077,.018),density*obscured*.997);
    }
    col+=archiveSun(c.eye.xyz,ray,dist,rand);
}
