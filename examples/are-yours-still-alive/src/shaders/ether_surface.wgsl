// Cross-pass resources. The cloudy medium is periodic in 3D, the etched
// detail sheet has a full mip chain and is always evaluated in object space.
@group(0) @binding(4) var etched:texture_2d<f32>;
@group(0) @binding(5) var periodic:sampler;
@group(0) @binding(11) var mist:texture_3d<f32>;

const AMBER=vec3f(1.,.419,.106);
const AZURE=vec3f(.117,.581,1.);
const DAWN=vec3f(1.,.729,.437);
const ICE=vec3f(.411,.747,1.);
fn roll2(x:vec2f,a:f32)->vec2f{return spin(a)*x;}
fn xturn(p:vec3f,a:f32)->vec3f{return vec3f(p.x,spin(a)*p.yz);}
fn yturn(p:vec3f,a:f32)->vec3f{return vec3f(spin(-a)*p.xz,p.y).xzy;}
fn zturn(p:vec3f,a:f32)->vec3f{return vec3f(spin(a)*p.xy,p.z);}
fn veil(p:vec3f)->vec4f{return textureSampleLevel(mist,periodic,p,0.);}
fn etch(p:vec2f,level:f32)->vec4f{return textureSampleLevel(etched,periodic,p,level);}
fn inlay(p:vec2f)->vec4f{return textureSample(etched,periodic,p);}
fn rnd(p:vec2f)->vec3f{
    var t=fract(vec3f(p.xyx)*vec3f(.1031,.103,.0973));
    t+=dot(t,t.yxz+33.33);
    return fract((t.xxy+t.yxx)*t.zyx);
}
fn starColour(x:f32)->vec3f{
    return mix(mix(vec3f(1.,.393,.163),vec3f(1.,.819,.651),smoothstep(.0,.4,x)),
               vec3f(.429,.701,1.),smoothstep(.31,.971,x));
}
fn toFace(v:vec3f)->vec2f{
    return vec2f(atan2(v.x,-v.z),asin(clamp(v.y,-1.,1.)));
}
fn skyLens(rd:vec3f)->vec2f{
    // Stereographic charts keep stellar shapes round at the edges of a wide shot.
    return rd.xy*2./max(.17,1.-rd.z);
}
fn segment(p:vec2f,a:vec2f,b:vec2f)->f32{
    let ab=b-a;
    return length(p-a-ab*sat(dot(p-a,ab)/max(1e-10,dot(ab,ab))));
}
fn crossLight(d:vec2f,width:f32)->f32{
    let t=abs(d)/width;
    let r=length(t);
    return exp(-1.3*r*r)+.133*exp(-.371*r)
          +.071*(exp(-.121*r-2.4*t.x)+exp(-.094*r-2.4*t.y));
}
// Positive depths for a camera whose ray points towards a sphere.
fn ballHit(eye:vec3f,ray:vec3f,r:f32)->vec2f{
    let t=-dot(eye,ray);
    let at=eye+t*ray;
    let d=r*r-dot(at,at);
    if(d<0.){return vec2f(1.e20,-1.);}
    let span=sqrt(d);
    return vec2f(t-span,t+span);
}
fn lineWidth(x:f32,r:f32,aa:f32)->f32{
    return 1.-smoothstep(max(.0,r-aa),r+aa,abs(x));
}
fn hairline(x:f32,w:f32)->f32{
    let aa=.61*fwidth(x)+.0001;
    return lineWidth(x,max(w,.5*aa),aa)*min(1.,w*1.6/aa);
}
fn graticule(p:vec2f,stroke:f32)->vec2f{
    let aa=.65*fwidth(p)+.00001;
    let dx=abs(fract(p+.5)-.5);
    return (1.-smoothstep(max(vec2f(.0),vec2f(stroke)-aa),vec2f(stroke)+aa,dx))
           *min(vec2f(1.),stroke/(.68*aa))*(1.-smoothstep(vec2f(.14),vec2f(.62),aa));
}
fn occulted(p:vec3f,n:vec3f)->f32{
    let u=sunuv(p+n*.00029*c.optics.y);
    if any(u<=ZERO)||any(u>=WHITE){return 1.;}
    return textureSampleCompareLevel(shade,cmp,u.xy,u.z-.000021);
}
// BODY
    let patina=inlay(s.uv*.733);
    let weather=veil(.079*s.p);
    base*=1.+ob.detail.z*(.361*(patina.r-.5)+.28*(weather.r-.5));
    rough=clamp(rough+.113*ob.detail.z*(patina.g-.5),.041,.996);
