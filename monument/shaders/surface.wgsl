// Compact studio material. Linear-light microfacet highlights, six local emitters,
// and two area cards in the environment. No file-backed texture resources.
@group(0) @binding(2) var shade:texture_depth_2d;
@group(0) @binding(3) var cmp:sampler_comparison;
@group(0) @binding(14) var spotA:texture_depth_2d;
@group(0) @binding(15) var spotB:texture_depth_2d;

fn lampVisibility(source:i32,p:vec3f)->f32 {
    let second=c.casters.y==f32(source);
    if !second && c.casters.x!=f32(source) {return 1.;}
    let clip=c.spots[select(0u,1u,second)]*vec4f(p,1.);
    if clip.w<=0. {return 1.;}
    let d=clip.xyz/clip.w;
    let uv=d.xy*vec2f(.5,-.5)+vec2f(.5);
    if any(uv<vec2f(0.)) || any(uv>vec2f(1.)) || d.z<=0. || d.z>=1. {return 1.;}
    if second {return textureSampleCompareLevel(spotB,cmp,uv,d.z-.000021);}
    return textureSampleCompareLevel(spotA,cmp,uv,d.z-.000021);
}

fn studio(r:vec3f, rough:f32)->vec3f {
    let up=sat(r.y*.5+.5);
    let warm=vec3f(1.,.77,.5);
    let cool=vec3f(.43,.64,1.);
    let w=rough*rough*.36+.026;
    let key=1.-smoothstep(.0,w,abs(dot(r,normalize(vec3f(1.,-.24,.26)))+.25));
    let rim=1.-smoothstep(.03,w+.08,abs(r.y-.32));
    let env=mix(c.horizon.xyz,c.sky.xyz,up*up);
    return env*(.1+.75*up) + (2.1*key*warm*up + rim*cool*1.6)*(.92-.7*rough);
}
fn brdf(L:vec3f,V:vec3f,N:vec3f,F:vec3f,k:f32,albedo:vec3f)->vec3f {
    let H=normalize(L+V);
    let nL=sat(dot(N,L));
    let nV=max(.001,dot(N,V));
    let nH=sat(dot(N,H));
    let fres=F+(WHITE-F)*p5(1.-sat(dot(H,V)));
    let dist=k/(PI*max(.000001,s2(nH*nH*(k-1.)+1.)));
    let g1=nL*sqrt(nV*nV*(1.-k)+k);
    let g2=nV*sqrt(nL*nL*(1.-k)+k);
    return nL*(albedo*(WHITE-fres)/PI+fres*(.5*dist)/max(.001,g1+g2));
}
struct Buffers { @location(0) lighting:vec4f, @location(1) normals:vec4f }
@fragment fn paint(s:Surf)->Buffers {
    let ob=things[s.id];
    let tag=ob.detail.w;
    let V=normalize(c.eye.xyz-s.p);
    var n=normalize(s.n);
    if dot(n,V)<0. {n=-n;}
    var base=ob.pigment.xyz;
    let metal=ob.pigment.w;
    var rough=clamp(ob.detail.x,.07,1.);
    // SCENE_MATERIALS
    let F=mix(vec3f(.04),base,metal);
    let matte=base*(1.-metal);
    let k=s2(s2(rough));
    let shadow=sunuv(s.p+.00024*c.optics.y*n);
    var visible=1.;
    if all(shadow>ZERO) && all(shadow<WHITE) {
        visible=textureSampleCompareLevel(shade,cmp,shadow.xy,shadow.z-.000021);
    }
    let fres=F+(max(vec3f(1.-rough),F)-F)*p5(1.-sat(dot(n,V)));
    let reflected=studio(reflect(-V,n),rough)*fres*c.tick.w;
    let diffuse=matte*c.key.w*mix(c.horizon.xyz,c.sky.xyz,.58+.42*n.y);
    var rgb=(diffuse+reflected)*s.ao + base*ob.detail.y;
    rgb+=brdf(c.sun.xyz,V,n,F,k,matte)*c.key.xyz*visible;
    for (var i=0;i<6;i++) {
        let lamp=c.lamps[2*i];
        let energy=c.lamps[2*i+1].rgb;
        if vmax(energy)<=0. {continue;}
        let delta=lamp.xyz-s.p;
        let d2=max(dot(delta,delta),.00001);
        let width=clamp(lamp.w*inverseSqrt(d2),0.,1.);
        let visibility=lampVisibility(i,s.p+.00024*c.optics.y*n);
        rgb+=visibility*energy*brdf(normalize(delta),V,n,F,k+s2(width),matte)/(d2+s2(lamp.w));
    }
    // SURFACE_FINISH
    return Buffers(vec4f(rgb,1.),vec4f(n*.5+.5,rough));
}
