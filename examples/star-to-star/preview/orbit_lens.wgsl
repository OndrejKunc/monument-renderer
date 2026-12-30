// Supply just the resources used by the disc, without the other film sets.
@group(0) @binding(5) var smoothRep:sampler;
@group(0) @binding(6) var atlas:texture_2d<f32>;
@group(0) @binding(7) var linearAtlas:sampler;
@group(0) @binding(11) var turbulence:texture_3d<f32>;

fn vapour(p:vec3f)->vec4f {
    return textureSampleLevel(turbulence, smoothRep, fract(p), 0.);
}

fn intersectBox(ro:vec3f, rd:vec3f, low:vec3f, high:vec3f, lim:f32)->vec2f {
    let a=(low-ro)/rd;
    let b=(high-ro)/rd;
    return vec2f(max(0.,vmax(min(a,b))), min(lim,-vmax(-max(a,b))));
}

// BODY
if z>=1. {
    let background=voyageStars(ray)+voyageAurora(ray);
    col=voyageDisk(c.aux[4].xyz, ray, fract(ign(px.clip.xy)+0.61803399*c.resolution.w), background);
}
