// The two eye materials are independent. The waking face uses the skin pass.
// Pigment comes from strands just as it does on the rest of the face.
fn scleraVessels(xy:vec2f,seed:f32)->f32{
    // Thin capillaries originate at the canthi, branch and taper towards
    // the corneal limbus. Work in eye-space to keep them fixed to the globe.
    let c0=abs(xy.x);
    let t=1.-c0;
    let side=sign(xy.x);
    let phi=13.7*seed+2.7*side;
    let root=(seed-.51)*.779;
    let course=xy.y-root*(.91+.143*sin(7.*t+phi))-.086*sin(3.13*phi+4.91*t)
              -.008*sin(19.*t+phi)-.0037*sin(51.*t+2.*phi)-.0018*sin(124.*t+phi);
    let branch=smoothstep(.13,.351,t);
    let curve=.036*branch*sin(11.*phi)+.039*branch*sin(11.*t+phi);
    let width=max(.0006,.0021-.0027*t);
    let footprint=max(width,fwidth(xy.y)*.86);
    let thread=exp(-s2(course/footprint))+.34*branch*exp(-s2((course+curve)/footprint));
    return thread*width/footprint*smoothstep(.433,.728,c0);
}
// BODY
if(c.aux[5].x==7627. && tag==795.){
    // A soft dermal lobe under the high-frequency specular layer. The
    // raised rim behind the lashes catches moisture before the cheek does.
    let x=uv.y; let y=select(q.y,p.y,c.fx.w==707.);
    let lid=exp(-s2(uv.x*9.));
    let corner=exp(-s2((x+.873)*6.51)-s2((y+.171)*5.71));
    let edge=exp(-s2(uv.x*36.));
    let dermal=textureSampleLevel(field,smoothRep,.029*q.xy+.031*q.z,1.);
    let pores=textureSampleLevel(field,smoothRep,.174*q.xy+.006*dermal.gb,.0);
    let skin=normalize(s.n)*select(-1.,1.,dot(s.n,n)>=0.);
    let warmth=vec3f(.413,.199,.127);
    let vascular=mix(warmth,vec3f(.46,.104,.083),sat(.817*corner+.291*lid+.441*edge));
    let flush=.84+.217*dermal.r+.136*pores.g;
    let shadow=1.-.43*exp(-s2((uv.x-.018)*23.));
    a=mix(a,vascular*flush*shadow,.517)*vec3f(.893,.989,1.021);
    n=normalize(mix(skin,n,.59)+.091*(pores.rgb-.5));
    let back=pow(1.-sat(dot(v,n)),2.);
    r=clamp(.541+.101*(dermal.r-.5)+.133*(pores.r-.5)-.286*edge-.192*corner,.229,.767);
    radiance*=vec3f(.861,.913,.937);
    let rimLight=clamp(dot(skin,normalize(vec3f(-.7,.311,.83))),.0,1.);
    let bounce=smoothstep(-1.37,.14,x)*(.057-.036*lid);
    radiance+=vascular*(.086+.047*lid+.043*back+.060*rimLight+bounce)*(.673+.327*sat(n.z));
    let lacrimal=vec2f((x+.873)*4.87,(y+.177)*6.41);
    let fold=length(lacrimal)-.37-.027*dermal.r;
    radiance+=vec3f(.19,.084,.063)*exp(-s2(fold*23.))*edge*corner;
    // Skin breaks up under the skim of the window. Keep the moist
    // margin smooth. Narrow creases follow the lower orbicularis.
    let hideLayer=textureSampleLevel(field,smoothRep,.054*q.xy+.023*q.z,0.);
    let under=exp(-s2((y+.744)*3.571)-s2((x-.173)*.98));
    let bridge=-y-.717+.157*s2(x-.131)+.062*(hideLayer.g-.5);
    let foldA=exp(-s2(76.*bridge))+.63*exp(-s2(96.*(bridge-.097+.031*hideLayer.r)));
    let skinLine=under*foldA;
    let fine=textureSampleLevel(field,smoothRep,.351*q.xy+.004*hideLayer.rb+.021*q.z,0.);
    let dark=smoothstep(.49,.921,fine.g)*(1.-edge);
    let light=exp(-s2((fine.g-.596)*13.))*(1.-edge);
    let stain=smoothstep(.592,.924,hideLayer.r+.046*pores.b);
    let lashLine=exp(-s2((uv.x-.051)*14.7))*(1.17+.357*smoothstep(-.317,.173,y));
    a*=1.-.113*dark-.071*stain-.184*skinLine-.249*lashLine+.029*light;
    n=normalize(n+vec3f(.157,.141,.079)*(fine.rgb-.5)*(.91-.81*lid));
    r=clamp(r-.063*light-.081*under,.193,.741);
    radiance*=1.-.078*dark-.219*lashLine-.076*stain-.129*skinLine;
    if c.fx.w==707. {
        let closure=c.aux[4].x;
        let seam=exp(-s2(uv.x*91.));
        let darken=mix(.561,.137,closure)*seam;
        radiance*=1.-.414*seam;
        a*=1.-.37*seam;
        r+=edge*(.137+.17*closure);
        let wet=vec3f(.09,.051,.041)*darken;
        radiance+=wet*exp(-s2((y+.558+.081*pores.r-.193*x*x)*14.));
        let curl=exp(-s2((x-.056)*.913)-s2((y-.061)*2.741))*(1.-edge);
        let micro=textureSampleLevel(field,smoothRep,.493*vec2f(p.x,.61*p.y)+.035*p.z,0.);
        a*=1.+curl*(.173*(micro.g-.5)+.113*(dermal.r-.5));
        n=normalize(n+curl*vec3f(.041,.062,.032)*(micro.rgb-.5));
        if prm.y==2. {
            a=vec3f(.217,.061,.049)*(.67+.54*pores.r);
            r=.226+.083*dermal.r;
            radiance=vec3f(.114,.038,.029)*(.51+.31*pores.b);
        }
    }
}
if(tag==797. && c.aux[5].x==7627. && prm.x<1.5){
    let lower=select(1.-smoothstep(-.286,-.162,q.y),select(.0,1.,prm.y<0.),prm.y!=0.);
    let tip=smoothstep(.043,.971,uv.x);
    let fibre=.637+.794*uv.y;
    let sheen=(.024+.022*tip+.019*lower)*fibre;
    let base=1.-smoothstep(.0,.449,uv.x);
    let tangent=normalize(s.n);
    let sheen2=exp(-s2(3.43*dot(tangent,normalize(v+c.sun.xyz))));
    let backlit=vec3f(.041,.019,.012)*sheen2*(1.-.77*lower);
    radiance=radiance*.37+vec3f(1.,.469,.257)*sheen+backlit+
        vec3f(.046,.016,.009)*base;
    a*=vec3f(1.37,1.19,1.11);
    r=.571;
    m=.127;
}
if(tag==796. && c.aux[5].x==7627.){
    let basis=mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz);
    let lv=normalize(transpose(basis)*v);
    let skin=mindCornealNormal(q);
    let ray=refract(-lv,skin,.7485);
    let st=(q.xy+ray.xy*((q.z-.808)/max(.17,-ray.z)))/.483;
    let radius=length(st);
    let rr=reflect(-lv,skin);
    // Tint the meniscus with the reflected window. Its highlights
    // break up as it curves away from the taking lens.
    let gaze=sat(c.aux[5].z);
    let upright=spin((.164-.044*sin(2.42*PI*gaze))*(1.-gaze))*q.xz;
    let tilt=.054+.036*(1.-gaze)-.031*sin(PI*gaze);
    let lidY=(spin(tilt)*vec2f(q.y,upright.y)).x;
    var tearH=.51-.219*s2(upright.x-.173)+.021*cos(5.97*upright.x)+lidY-.017;
    if c.fx.w==707. {
        // The narrow wet highlight follows the rising and falling lower
        // lid. It is never a separate ring hovering above the tear film.
        let line=awakeSkin(p.x,.0,1.,-1.);
        tearH=p.y-line.y-.012;
    }
    let fluid=textureSampleLevel(field,smoothRep,vec2f(q.x*.094,lidY*.031),0.);
    let tear=sat(exp(-s2(tearH*55.))*(.431+.27*fluid.r+.161*sin(23.1*upright.x+.417*fluid.b)));
    radiance*=1.-.871*tear;
    let glint=exp(-s2((tearH+.004-.007*fluid.r)*369.))*smoothstep(.543,.872,fluid.g);
    radiance+=vec3f(.173,.21,.23)*glint;
    // Broad studio card outside the photograph, an amber horizon below.
    let stripe=exp(-s2((rr.y+.751)*27.)-s2((rr.x-.274)*2.1))*(1.-.119*tear);
    let fres=.024+.167*p5(1.-sat(dot(lv,skin)));
    radiance=max(radiance*.287,radiance-vec3f(1.,.51,.161)*stripe*7.7*fres);
    let vein=scleraVessels(q.xy,.116)+scleraVessels(q.xy,.248)+scleraVessels(q.xy,.319)
            +scleraVessels(q.xy,.465)+scleraVessels(q.xy,.571)+scleraVessels(q.xy,.663)
            +scleraVessels(q.xy,.743)+scleraVessels(q.xy,.854);
    let white=smoothstep(1.02,1.27,radius);
    radiance*=vec3f(1.008,1.029,1.033)-vec3f(.089,.49,.617)*min(1.,vein)*white;
    let radial=textureSampleLevel(field,smoothRep,vec2f(.5+atan2(st.y,st.x+.0001)/TAU,radius*.057),.0);
    let polar=textureSampleLevel(field,smoothRep,.278*st,.0);
    let border=.643+.087*(radial.b-.5)+.097*(polar.b-.5);
    let cat=exp(-s2((radius-border)*29.))+.4*exp(-s2((radius-border+.065)*27.));
    let reveal=smoothstep(.351,.457,radius)*(1.-smoothstep(.767,1.,radius));
    let rim=vec3f(.067,.126,.136)*(.247+.83*radial.g+.343*polar.r)
           +vec3f(.127,.057,.024)*cat*smoothstep(.293,.67,radial.r);
    radiance+=reveal*rim*(.137+.489*(1.-smoothstep(-.84,.59,st.y)))*(1.-c.aux[5].y);
    // At full closure the lid admits a very small amount of warm light.
    // Neither the catchlights nor the blue stroma shine through it.
    if c.fx.w==707. {
        radiance=mix(radiance,vec3f(.021,.005,.003),smoothstep(.691,.968,c.aux[4].x));
    }
}
// Material 799 never runs the human eyelid's blood and skin shading (795).
if(tag==799. && c.aux[3].z>.5){
    let opening=c.aux[3].y;
    let direction=prm.x;
    let shift=smoothstep(.35,1.,opening);
    let rel=vec2f(uv.x*direction*.194,
                  (.035+.064*uv.y)*pow(max(0.,1.-uv.x*uv.x),.878)
                  +.034*uv.x-.018);
    let aim=vec2f(-direction*.027-.014*(1.-shift),-.003+.017*shift);
    let off=(rel-aim)*vec2f(13.96,13.43);
    let ring=length(off);
    let theta=atan2(off.y,off.x+.00001);
    let haze=sin(off.y*27.+.84*sin(theta*17.))*sin(off.x*16.+.387*cos(theta*27.));
    let path=theta+.018*haze+.023*sin(ring*6.4+theta*5.)+.007*cos(theta*27.-ring*13.);
    let striation=.38+.21*cos(path*89.)+.23*cos(path*57.+1.9*ring)+.17*cos(path*31.-ring*2.7);
    let strands=s2(.5+.5*cos(path*121.+ring*5.+sin(theta*27.)));
    let shade=smoothstep(-.02,.893,-uv.y*.8+.37);
    let line=smoothstep(.464,.541,ring)*(1.-smoothstep(.767,1.02,ring));
    let tidal=smoothstep(.527,.598,ring)*(1.-smoothstep(.598,.712,ring));
    let sheen=s2(.53+.47*sin(173.*rel.y+6.*rel.x));
    let sclera=vec3f(.214,.461,.727)*(.038+.029*sheen+.054*shade)*smoothstep(.98,1.21,ring);
    let glint=exp(-184.*dot(off+vec2f(.36,-.39),off+vec2f(.36,-.39)));
    let small=exp(-401.*dot(off-vec2f(.427,.226),off-vec2f(.427,.226)));
    let lid=exp(-s2((uv.y+.917)*28.))*(1.-abs(uv.x));
    let iris=mix(vec3f(.024,.121,.318),vec3f(.184,.537,.981),sat(striation));
    let rim=vec3f(.027,.129,.247)*exp(-s2((ring-.91)*23.));
    let light=iris*(.209+.55*striation+.263*strands+.239*tidal)*line;
    // The top of the globe sits in the shadow of the projected lid.
    // Two faint, bowed streaks reflect the ring behind the camera.
    let bow=off.y+.193*off.x*off.x+.044*direction*off.x;
    let reflection=exp(-s2((bow-.332)*13.))*exp(-s2((off.x+.09)*1.02));
    let glimmer=exp(-s2((bow-.468)*34.))*exp(-s2((off.x+.48)*2.1));
    let wet=vec3f(.809,.931,1.)*3.47*glint+vec3f(.43,.745,1.)*.926*small
           +vec3f(.28,.65,.981)*(.053*reflection+.061*glimmer+.007*sheen);
    radiance=(wet+(sclera+light+rim)*(.196+.71*shade)+.127*lid*vec3f(.57,.84,1.))
                *smoothstep(.06,.68,opening)*(1.-smoothstep(.61,.991,abs(uv.x)));
    a=vec3f(.0);m=.034;r=.96;
}
if(c.aux[3].z>.5 && (tag==760. || tag==761. || tag==762. || tag==765.)){
    let edge=smoothstep(.14,.65,-q.x)*smoothstep(.31,.91,s.n.y+s.n.x*(-.72));
    let after=1.-smoothstep(.28,.92,c.aux[3].w);
    radiance+=vec3f(.381,.183,.034)*edge*after;
    if(tag==765.){radiance*=vec3f(1.09,1.26,1.37);}
}

if(tag==760. || tag==761.){
    // Compression of the light field must not turn its outer edges into
    // luminous stripes. Preserve detail in the reflected three-quarter view.
    let wing=exp(-s2((abs(q.x)-.111)/.079)-s2((q.y+.366)/.139));
    let bridge=exp(-s2(q.x/.047)-s2((q.y+.207)/.149));
    radiance*=1.-.371*wing+.053*bridge;
}
if(tag==755. && c.aux[0].x>.99 && c.aux[5].x!=7627.){
    // Through the dense part of the projected field the long luminous
    // rails behind the actor lose contrast before crossing the face.
    let scale=vec3f(.689,.506,.631);
    let origin=(c.eye.xyz-vec3f(.0,3.126,-5.86))*scale;
    let path=(p-c.eye.xyz)*scale;
    let closest=origin+path*sat(-dot(origin,path)/max(.001,dot(path,path)));
    let passing=smoothstep(1.159,1.824,length(closest));
    emission*=mix(.009,1.,passing);
    a*=mix(.017,1.,passing);
}
if tag==763. {
    // A fibre is sampled along its tangent, not by the three tiny faces
    // of its cross section. A wide blue glint and a much narrower silver
    // one travel independently through neighbouring layers of the wave.
    let tangent=normalize(s.n);
    let bead=prm.y>2.5;
    let u=select(uv.x,s.ao,bead);
    let seed=select(uv.y,fract(uv.y*57387.154),bead);
    let t=c.eye.w;
    let local=normalize(transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*v);
    let center=q-vec3f(.0,.113,-.17);
    let scale=vec3f(1.317,.91,1.139);
    let path=normalize(local*scale);
    let src=center*scale;
    let dist=length(src-path*min(0.,dot(src,path)));
    let visible=smoothstep(.843,1.051,dist);
    let near=smoothstep(-.913,.14,dot(normalize(src),local));
    let outer=normalize(vec3f(q.x,max(.0,q.y-.19),q.z+.23));
    let edge=1.-sat(dot(outer,local));
    let phase=4.97*q.z+7.61*q.x+2.17*q.y-.739*t;
    let pulse=.817+.193*cos(phase+2.873*seed);
    let key=normalize(v+normalize(vec3f(-.66,.47,.29)));
    let kicker=normalize(v+normalize(vec3f(.71,.61,-.273)));
    let sheen=exp(-s2(4.7*(dot(tangent,key)-.061)));
    let glint=exp(-s2(11.9*(dot(tangent,kicker)+.114)));
    let thread=.19+1.049*seed+.327*s2(sin(31.7*q.z+.71*t));
    let caustic=exp(-s2(4.217*dot(tangent,normalize(v+vec3f(-.51,-.691,.084)))));
    let light=.076+.302*sheen+.506*glint+.18*edge+.046*sin(phase)+.199*caustic;
    let charge=exp(-s2((fract(2.21*u-.317*t+.861*seed)-.5)*57.));
    let warm=c.aux[0].z;
    let tint=mix(vec3f(.066,.371,.773),vec3f(.631,.879,1.),sat(sheen*.43+glint*.77+edge*.32));
    let blue=mix(tint,vec3f(.944,.471,.173),.711*warm);
    let root=smoothstep(.0,.026,u);
    let tip=1.-smoothstep(.796,1.,u);
    let mask=visible*near*tip*root;
    radiance=mask*(.079+s.ao*1.661)*thread*pulse*
             (blue*light+vec3f(.36,.742,1.)*charge*(.107+seed));
    if bead {
        let sparkle=.617+.379*cos(17.16*seed+t*(1.17+seed));
        let pulse2=.11+.93*exp(-s2((fract(1.37*u-.273*t+.134*seed)-.5)*12.));
        radiance=mask*mix(blue,vec3f(.673,.937,1.),.49)*
                 (.317+2.17*seed*seed)*sparkle*(.474+pulse2);
    }
    a=vec3f(.0);m=.998;r=.93;
}
