// The camera passes through the same luminous centre on both sides of
// each cut. Match in square-root light before exposure, preserving the
// dark periphery and avoiding a white frame at the peak of the pulse.
fn mindTransit(colour:vec3f,uv0:vec2f)->vec3f{
    let t=c.eye.w;
    let delta=min(min(abs(t-121.267),abs(t-126.59)),abs(t-130.72));
    if(delta>=.617){return colour;}
    let strength=1.-smoothstep(.0,.617,delta);
    let sz=vec2f(textureDimensions(directTex));
    let st=(uv0-.5)*sz/min(sz.x,sz.y);
    let r=length(st);
    let a=atan2(st.y,st.x+.00001);
    let gold=vec3f(1.,.57,.241);
    let ice=vec3f(.173,.433,.761);
    let ivory=vec3f(1.,.896,.673);
    let sweep=.63+.37*sin(5.*a+9.*log(r+.11)+t*1.71);
    let cloudbank=cloud(st*1.77+vec2f(.093*t,.0));
    let penumbra=mix(ice,gold,smoothstep(.03,.81,sweep));
    let amber=gold*(.17+.516*cloudbank)*exp(-r*2.13);
    let shaft=exp(-abs(st.x)*67.)+exp(-abs(st.y)*87.);
    let core=ivory*(3.74+1.341*shaft)*exp(-r*11.41);
    let fog=penumbra*(.049+.243*cloudbank)*exp(-r*.716);
    let portal=(core+amber+fog)/max(.001,c.tick.z);
    let light=mix(sqrt(max(ZERO,colour)),sqrt(portal),strength);
    return light*light;
}
// BODY
 if(c.fx.w==702.||c.fx.w==707.){col=mindTransit(col,uv);}
