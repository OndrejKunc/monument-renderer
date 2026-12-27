@group(0) @binding(8) var directTex:texture_2d<f32>;
@group(0) @binding(9) var normalsTex:texture_2d<f32>;
@group(0) @binding(10) var distanceTex:texture_depth_2d;

@fragment fn resolve(px:Pixel)->@location(0) vec4f {
    let at=vec2i(px.clip.xy);
    let z=textureLoad(distanceTex,at,0);
    let p=world(px.uv,z);
    let ray=normalize(p-c.eye.xyz);
    var col=mix(c.horizon.xyz,c.sky.xyz,smoothstep(-.4,.43,ray.y));
    if z<1. {
        let n=textureLoad(normalsTex,at,0).rgb*2.-1.;
        let rim=p5(sat(1.+dot(n,ray)));
        let v=textureLoad(directTex,at,0).rgb+c.sky.xyz*rim*.22;
        col=mix(c.fog.xyz,v,exp(-c.fog.w*distance(c.eye.xyz,p)));
    }
    // SCENE_LIGHT
    return vec4f(clamp(col,ZERO,vec3f(64.))*c.tick.z,1.);
}
