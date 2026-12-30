@group(0) @binding(2) var shade:texture_depth_2d;
@group(0) @binding(3) var compare:sampler_comparison;
@group(0) @binding(4) var field:texture_2d<f32>;
@group(0) @binding(5) var smoothRep:sampler;
fn tex(p:vec2f)->vec4f{return textureSample(field,smoothRep,p);}
 // SURFACE_LIBRARY
fn shadow(p:vec3f,n:vec3f,rand:f32)->f32{
 let scale=1./f32(textureDimensions(shade).x);
 let st=sunuv(p+n*scale*c.optics.y*1.65);
 let edge=1.-smoothstep(.456,.5,max(abs(st.x-.5),abs(st.y-.5)));
 if(edge<=0.||st.z>=1.||st.z<=0.){return 1.;}
 var d=vec2f(cos(rand*TAU),sin(rand*TAU))*scale;
 var result=0.;
 for(var i=0;i<5;i++){
    result+=textureSampleCompareLevel(shade,compare,st.xy+d*(.5+.25*f32(i)),st.z-.32*scale);
    d=mat2x2f(-.73737,.67549,-.67549,-.73737)*d;
 }
 return mix(1.,result*.2,edge);
}
fn testShade(p:vec3f)->f32{
 let q=sunuv(p);
 if(min(q.x,q.y)<0.||max(q.x,q.y)>1.||q.z<0.||q.z>1.){return 1.;}
 return textureSampleCompareLevel(shade,compare,q.xy,q.z);
}
fn brdf(v:vec3f,l:vec3f,n:vec3f,a:vec3f,m:f32,r:f32)->vec3f{
 let nl=sat(dot(n,l));let nv=max(.025,dot(n,v));let h=normalize(l+v);
 let nh=sat(dot(n,h));let lh=sat(dot(l,h));
 let g=s2(r);let g2=g*g;
 let nd=g2/(PI*s2(nh*nh*(g2-1.)+1.));
 let vis=.5/max(.001,nl*(nv*(1.-g)+g)+nv*(nl*(1.-g)+g));
 let fr=mix(mix(vec3f(.041),a,m),WHITE,p5(1.-lh));
 return ((1.-m)*a*(1.-fr)/PI+fr*nd*vis)*nl;
}
fn softbox(r:vec3f,dir:vec3f,width:f32,rough:f32)->f32{
 return exp2((dot(r,normalize(dir))-1.)/(width+.38*rough*rough))*(width/(width+.38*rough*rough));
}
fn studio(r:vec3f,rough:f32,hot:vec3f)->vec3f{
 let dusk=mix(c.sky.rgb,c.horizon.rgb,pow(1.-abs(r.y),3.));
 var col=dusk*(.23+.77*smoothstep(-.35,.24,r.y));
 let key=softbox(r,vec3f(-.65,.83,.5),.05,rough);
 let kick=softbox(r,vec3f(1.,.55,-.7),.09,rough);
 col+=key*vec3f(1.75,2.,2.34)+kick*vec3f(.87,1.3,1.9);
 col+=softbox(r,vec3f(-.7,.12,-.91),.015,rough)*hot;
 let band=exp2(-s2((r.y-.112)/(.034+rough*.43)));
 col+=band*mix(vec3f(.73,1.12,1.5),hot*.6,smoothstep(.35,1.,r.x))*(1.-rough);
 return col;
}
fn radial(p:vec2f)->f32{return atan2(p.y,p.x)/TAU+.5;}
// An analytic contact term below the shoe fills the last centimetre,
// smaller than the sun shadow's normal offset on the very wide sets.
fn soleAmbient(p:vec3f,rear:vec3f,front:vec3f)->f32{
 let axis=front.xz-rear.xz;
 let offset=p.xz-rear.xz;
 let t=clamp(dot(axis,offset)/max(.00001,dot(axis,axis)),-.12,1.26);
 let y=max(.0,mix(rear.y,front.y,t)-.017-p.y);
 let delta=offset-axis*t;
 let dim=dot(delta,delta);
 let sole=exp(-dim/s2(.063+.426*y)-17.*y);
 let penumbra=exp(-dim/s2(.149+.137*y)-8.1*y);
 return .72*sole+.34*penumbra;
}
struct GBuffer{@location(0) hdr:vec4f,@location(1) angles:vec4f}
@fragment fn paint(s:Surf)->GBuffer{
 let ob=things[s.id];let tag=ob.detail.w;let prm=ob.params;let mo=ob.motion;
 var a=ob.pigment.rgb;var m=ob.pigment.w;var r=ob.detail.x;var emission=ob.detail.y;
 let wear=ob.detail.z;
 let p=s.p;let q=s.local;
 let v=normalize(c.eye.xyz-p);
 var n=normalize(s.n);
 if(dot(v,n)<0.){n=-n;}
 let rand=ign(s.clip.xy+c.resolution.w*7.);
 var uv=s.uv;
 // Fixed object-space texture coordinates remain glued to fast-moving parts.
 let local=q*vec3f(1.,1.02,1.04);
 let l0=local.xy+local.z*vec2f(-.51,.39);
 let l1=local.zy+local.x*vec2f(-.48,.61);
 let mask=tex(l0*.87+.3);
 let detail=tex(l1*5.61-.37);
 let fine=tex(l0*23.79);
 let fine2=tex(l1*14.77);
 let weather=mask.r*.50+detail.r*.35+fine.r*.15;
 let scuff=detail.g*.6+fine.g*.4;
 let pits=smoothstep(.59,.82,fine2.r*.75+detail.b*.25);
 let d=vec3f(fine.g,fine2.g,fine.b)-.5;
 n=normalize(n+wear*(d*(.132+.22*r)+vec3f(mask.b-.5,detail.b-.5,mask.g-.5)*.11));
 r=clamp(r+wear*((scuff-.5)*.32+(weather-.5)*.54+pits*.22),.125,.96);
 a*=max(.05,1.+wear*(2.5*(weather-.5)+(scuff-.5)*.35-.7*pits));
 let sun=c.sun.xyz;
 var radiance=ZERO;
 var ao=s.ao;
 let basis=materialScale(ob);
 let spatial=scaledPoint(ob,q);
 let pbrLayer=materialType(tag,m,r,a);
 if(wear>.0 && tag!=19. && tag!=59. && tag<62.){
    let scale=select(.497,.176,tag==11.||tag==24.||tag==31.);
    let strength=(.181+.763*wear)*c.lens.w;
    let base=survey(spatial*scale,normalize(s.n),basis,pbrLayer);
    let tangent=survey(spatial*scale*4.631+vec3f(.341,.617,.742),normalize(s.n),basis,pbrLayer);
    let patina=(base.z*.71+tangent.z*.29);
    let factor=select(.647,.267,m>.54);
    a*=max(.136,1.+patina*strength*2.186);
    n=normalize(n+(base.d*.81+tangent.d*.277)*factor*strength);
    r=clamp(r+(base.g*.641+tangent.g*.237)*strength,.103,.971);
    ao*=mix(1.,.634,1.-smoothstep(-.421,-.182,base.z));
 }
 if(tag==99.){a*=textureSample(atlas,linearAtlas,uv).rgb;}
 // SCENE_MATERIALS
 let nv=sat(dot(n,v));let refl=reflect(-v,n);
 let shadingN=normalize(s.n)*select(-1.,1.,dot(s.n,n)>=0.);
 let direct=shadow(p,shadingN,rand);
 var shadeA=1.;
 var shadeB=1.;
 if(c.casters.x>=0.){shadeA=penumbra(keyA,p,shadingN,rand,0);}
 if(c.casters.y>=0.){shadeB=penumbra(keyB,p,shadingN,rand,1);}
 let skyWeight=clamp(.3+.54*n.y,.12,.92);
 let env=mix(c.horizon.xyz,c.sky.xyz,skyWeight);
 let amb=env*(.21+.53*skyWeight)+vec3f(.021,.024,.035);
 let diffuseEnv=levelProbe(n);
 var out=(amb*.736+diffuseEnv)*a*c.key.w*(1.-m)*ao;
 let fres=mix(mix(vec3f(.034),a,m),vec3f(1.-r*.56),p5(1.-nv));
 let lightWrap=sat(.6+.4*dot(n,sun));
 let ibl=microfacetSpec(refl,r)+studio(refl,r,c.key.rgb)*.371;
 let roughFresnel=mix(fres,a,(1.-m)*.023);
 out+=ibl*c.tick.w*roughFresnel*(1.-r*.61)*ao;
 out+=brdf(v,sun,n,a,m,r)*c.key.rgb*direct;
 out+=(.035*lightWrap+.21*pow(1.-nv,3.))*a*c.key.rgb*(1.-m)*direct;
 for(var i=0;i<6;i++){
    let L=c.lamps[2*i];let energy=c.lamps[2*i+1];
    if(L.w>0.){
        let diff=L.xyz-p;
        let sq=dot(diff,diff);
        let l=diff*inverseSqrt(sq+.0000001);
        let att=1./(sq+L.w*L.w);
        let modR=min(.97,r+.32*L.w*sqrt(att));
        let vis=select(select(1.,shadeB,c.casters.y==f32(i)),shadeA,c.casters.x==f32(i));
        out+=brdf(v,l,n,a,m,modR)*energy.rgb*att*vis;
        out+=a*.034*(1.-m)*att*energy.rgb*(.43+.57*vis);
    }
 }
 out=out*mix(.44,1.,ao)+emission*a+radiance;
 if(p.y<.071 && p.y>-.22 && abs(p.z)<1.17 && abs(p.x)<1.86 && (tag<100.||tag>=200.) && c.fx.w!=44.){
    var occlusion=soleAmbient(p,c.heelR.xyz,c.soleR.xyz)+soleAmbient(p,c.heelL.xyz,c.soleL.xyz);
    if(c.fx.w==46.){
       occlusion+=soleAmbient(p,c.backR.xyz,c.companionR.xyz)+soleAmbient(p,c.backL.xyz,c.companionL.xyz);
    }
    if(c.fx.w==11. || c.fx.w==12. || c.fx.w==46.){
       occlusion+=.86*soleAmbient(p,c.palmR.xyz,c.palmR.xyz+vec3f(.061,0.,0.));
       occlusion+=.86*soleAmbient(p,c.palmL.xyz,c.palmL.xyz+vec3f(.061,0.,0.));
    }
    out*=1.-.86*sat(occlusion)*(1.-smoothstep(.007,.071,p.y));
 }
 return GBuffer(vec4f(min(out,vec3f(95.)),max(m,select(.0,.91,tag==19.))),vec4f(n*.5+.5,r));
}
