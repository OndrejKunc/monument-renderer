// Orbital glazing. The shared normal target has one byte per axis.
// Save the remaining fraction in the unused, near-black irradiance of
// each pressure pane. This retains a sharply defined half-degree Sun.
// BODY
 if(tag==460.){
    let d=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
    let frit=1.-smoothstep(.007,.019,d);
    let coat=tex(uv*vec2f(.419,.773));
    n=normalize(n+.000391*basis*(coat.bgr-.5));
    let raw=(.5+.5*n)*255.;
    let bin=round(raw);
    let fine=(raw-bin+.5)/128.;
    return GBuffer(vec4f(fine,.9375-.125*frit),vec4f(bin,8.)/255.);
 }
 if(tag==337. && c.fx.w>=316. && c.fx.w<320. && mo.y<.46){
    let h=sat(-q.y/mo.x);
    let inward=prm.x>.5;
    let burn=c.aux[1].w;
    let warmup=smoothstep(.35,.91,h);
    let tint=mix(vec3f(.31,.41,.83),vec3f(.77,.817,.939),warmup);
    let rim=exp2(-s2(h/.047));
    if(inward){radiance+=(.117+2.17*warmup)*burn*tint;}
    else{radiance+=burn*tint*rim*.173;}
 }
