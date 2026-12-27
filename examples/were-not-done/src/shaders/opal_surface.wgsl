// An optical transfer function shared by the west window, the nave and the dust.
fn spectrum(st:vec2f,lod:f32)->vec3f{
    let tile=textureSampleLevel(atlas,linearAtlas,st/14.4+.5,lod);
    let g=tile.rgb;
    return g*g*(.13+.87*tile.w)+vec3f(.0017,.0022,.0038);
}
fn glazier(st:vec2f)->vec3f{
    let uv=st/14.4+.5;
    let m=textureSampleLevel(field,smoothRep,st*.316,.0);
    let grime=textureSampleLevel(field,smoothRep,st*3.743,.0);
    let q=textureSampleBias(atlas,linearAtlas,uv+.00031*(m.gb-.5),-.97);
    let g=q.rgb;
    let a=g*g;
    let uneven=clamp(.24+.63*grime.y+.67*m.y+.21*grime.z+.44*m.g,.31,2.1);
    let amber=vec3f(1.,.67,.27);
    let raised=textureSampleLevel(atlas,linearAtlas,uv+vec2f(.00026,-.00019),.0);
    let leadShadow=1.-q.a;
    let ridge=(1.-raised.a)*q.a;
    let bubble=smoothstep(.57,.9,grime.y)+.4*step(.978,m.x);
    let shadow=.746+.254*smoothstep(.0,.11,m.a);
    let grain=pow(max(.0,m.g*.773+grime.r*.371),3.);
    let hot=exp(-length(st-vec2f(-2.328,2.223))*1.264)*4.47;
    let core=1.-smoothstep(1.82,2.32,length(st));
    let shine=s2(max(.0,m.x-.21))*.061+.16*ridge;
    let bevel=leadShadow*vec3f(.022,.028,.034)*(.22+.68*raised.a)*(.33+.8*grime.g);
    return a*(uneven*uneven+.6*grain+1.481*bubble)*shadow*(1.16+.63*core+1.98*hot)*(.39+.61*q.a)
        +bevel+amber*(shine*q.a*.17+.046*hot);
}
fn opalLight(p:vec3f,n:vec3f)->vec3f{
    let axis=c.sun.xyz;
    let st=p.xy-axis.xy*(p.z+.1815)/axis.z-vec2f(.0,20.);
    let distance=length(st);
    var result=ZERO;
    if(distance<7.18 && p.z>.04) {
        let footprint=log2(1.+p.z*1.07);
        let sun=spectrum(st,footprint);
        let ray=max(.012,dot(n,axis));
        let exposure=exp(-p.z*.017);
        result+=sun*(ray*exposure)*(9.+5.*exp(-length(st-vec2f(-2.328,2.223))*1.3));
    }
    return result;
}
// BODY
if(tag==230.){
    let st=p.xy-vec2f(0.,20.);
    let stained=glazier(st)*ob.detail.y;
    return GBuffer(vec4f(stained,0.),vec4f(vec3f(.5,.5,1.),.86));
}
if(tag==234.){
    let st=q.xy;
    let base=spectrum(vec2f(.387*st.x,.392*st.y+2.331),1.);
    let top=spectrum(vec2f(.401*st.x,.419*(4.34-st.y)+4.779),1.);
    let col=select(base,top,st.y>2.171);
    let wave=tex(st*1.617);
    let glassShine=.497+.751*wave.b+.7*wave.r;
    let bars=max(abs(fract(.5+2.161*st.x)-.5),abs(fract(.5+1.393*st.y)-.5));
    let light=col*(1.-smoothstep(.461,.493,bars)*.99)*ob.detail.y*glassShine*(1.047+.73*sin(st.y*2.7));
    return GBuffer(vec4f(light,0.),vec4f(.5+.5*n,.89));
}
if(tag==231.){
    let phase=sin(21.*c.eye.w+dot(p,vec3f(1.17,0.,.467)));
    emission*=max(.05,1.+.117*phase+.3*(.5-uv.y));
    a=mix(vec3f(1.,.76,.324),a,smoothstep(.07,.88,uv.y));
}
if(tag==232.){
    let w=survey(spatial*vec3f(.261,.461,1.493),normalize(s.n),basis,7);
    a*=max(.12,1.+2.237*w.z);n=normalize(n+w.d*.238);
}
if(c.fx.w==230.){
    let solar=opalLight(p,n);
    let spec=pow(max(.0,dot(reflect(-v,n),sun)),49.);
    radiance+=solar*(a*(1.-m)*1.78+mix(.41,.761,m)*spec);
    let k=abs(abs(p.x)-4.993);
    let edgeK=fract((p.z-3.2)/7.8+.5)-.5;
    let rr=length(vec3f(k,p.y-7.9,edgeK*7.8));
    radiance+=a*vec3f(.614,.297,.114)/(.731+rr*rr);
}
