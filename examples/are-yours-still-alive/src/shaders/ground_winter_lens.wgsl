// Upper atmosphere over the pass. The horizon is still lit by the last sun,
// above it the sky is cold with a little green airglow under the dust lane.
fn passAir(dir:vec3f)->vec3f{
    let h=max(.0,dir.y);
    let twilightRim=exp(-6.71*h);
    let rose=pow(sat(dot(normalize(vec3f(-.651,.04,-1.)),dir)),5.7);
    let air=vec3f(.041,.107,.166)*exp(-h*4.18)+vec3f(.0016,.0033,.0094);
    let sunset=vec3f(.73,.283,.116)*twilightRim*(.57+.91*rose);
    let bow=vec3f(.012,.026,.031)*exp(-s2(13.71*(h-.17)));
    return air+sunset+bow;
}
fn highSilence(dir:vec3f)->vec3f{
    let axis=normalize(vec3f(.391,.917,.523));
    let up=dot(dir,axis);
    let sky=skyLens(dir);
    let gal=roll2(sky,.39);
    let mass=veil(dir*.576+vec3f(.117,.273,.281));
    let b=veil(dir*1.471+.079*mass.rgb);
    let drift=veil(dir*3.13+.036*mass.grb+.107*(b.gbr-.5));
    let shreds=etch(gal*vec2f(.291,.66)+.037*b.gb+.017*mass.rg,.54);
    let silk=etch(gal*1.31+.054*shreds.bg+.017*drift.rg,.139);
    let knots=etch(gal*4.37+.027*shreds.rg+.011*silk.gr,.36);
    let uv=up+.066*(mass.g-.5)+.043*(b.b-.5)+.024*(drift.g-.5);
    let ridge=exp(-s2(7.21*uv));
    let inner=exp(-s2(17.37*uv));
    let dust=.36*mass.r+.241*b.g+.179*drift.b+.136*shreds.r+.084*silk.b;
    let voids=.45*mass.b+.31*b.r+.12*drift.g+.081*shreds.g+.039*knots.g;
    let clumps=smoothstep(.344,.781,voids+.16*shreds.g);
    let w=uv-.081*(mass.r-.5)-.053*(b.g-.5)-.027*(shreds.r-.5);
    let lane=exp(-s2(27.1*w))*(.51+1.6*clumps);
    let pocket=exp(-s2(19.6*(w-.094+.059*(b.r-.5))))*clumps;
    let shadow=exp(-(.331+.731*inner)*clumps-1.47*lane-.87*pocket);
    let galaxy=exp(-s2(3.43*up));
    let light=(.14*galaxy+.471*ridge+.27*inner)*(.27+.91*mass.g);
    let dustlight=light*pow(sat(dust+.081*knots.g),2.71)*shadow;
    let h2=pow(sat(.48*drift.r+.35*shreds.g+.14*mass.g+.043*knots.b),6.1);
    let nebula=mix(vec3f(.456,.693,1.),vec3f(1.,.693,.431),sat(.129+mass.r*.89+.18*b.g));
    let angular=c.lens.x/(1.+.25*dot(sky,sky));
    var pins=speckle(sky+.71,29.,.000573,angular,.31);
    pins+=speckle(roll2(sky+.219,.734),64.,.000397,angular,.531)*.819;
    pins+=speckle(sky+vec2f(.38,.47),171.,.000273,angular,.617)*.51;
    pins+=speckle(roll2(sky,1.17)-.23,396.,.000137,angular,.65)*.279;
    let tide=etch(1.37*sky+.083*mass.gr,.29);
    let sparks=pow(sat(.861*knots.r+.139*tide.g),3.7);
    let path=dustlight*(.77*nebula+.11+h2*vec3f(2.37,.291,.241))*(.79+1.67*sparks);
    let extinction=smoothstep(.086,.346,dir.y);
    let stars=pins*(.27+(.19+.767*galaxy)*(.36+.81*shadow));
    return passAir(dir)+extinction*(path+stars+vec3f(.091,.123,.179)*galaxy*sparks);
}

// Hot gas rolls around logs, then breaks into several thin flame sheets.
// Integrate from front to back to retain the separate coals through gaps.
fn liveFire(eye:vec3f,ray:vec3f,stop:f32,jitter:f32)->vec4f{
    let st=c.aux[1];
    let axes=vec3f(.693,1.229,.673);
    let center=vec3f(.08,.969,-.07);
    let o=(eye-st.xyz-center)/axes;
    let d=ray/axes;
    let hit=ballHit(o,normalize(d),1.121)/length(d);
    let end=min(hit.y,stop);
    if end<=hit.x{return vec4f(ZERO,1.);}
    let time=c.eye.w;
    let ds=(end-hit.x)/43.;
    var glow=ZERO;
    var attenuation=1.;
    for(var i=0;i<43;i++){
        let delta=hit.x+ds*(f32(i)+fract(jitter+.75487767*f32(i)));
        let p=eye+ray*delta-st.xyz;
        let y=p.y;
        let lift=y-1.37*time;
        let fraction=smoothstep(.079,.417,y);
        let d0=vec3f(p.x-.081*y*y-.093*y,p.y,p.z+.076*y);
        let q=d0*vec3f(.39,.21,.363)-time*vec3f(.041,.359,-.046);
        let a=veil(q);
        let b=veil(q*2.39+.114*(a.rgb-.5)+vec3f(.0,lift*.084,.31));
        let turbulent=veil(q*4.817+.049*b.gbr+.061*a.grb);
        let curl=vec2f(.294,.213)*(a.rg-.5)+.116*(b.gb-.5)+.049*(turbulent.rb-.5);
        let r=d0.xz+curl*(.44+fraction)-vec2f(.016*sin(lift*12.7),.0);
        let plume=length(r);
        let radius=.229-.212*y+.197*(a.g-.5)+.086*(b.b-.5);
        let folds=.27*a.b+.431*b.r+.199*turbulent.r+.11*turbulent.b;
        let height=sat(1.-y*.687);
        let sheet=(radius-plume)*4.41+1.37*(folds-.51);
        let fire=.44*smoothstep(-.076,.221,sheet)+.791*exp(-s2(sheet*8.14));
        let hot=fire*height*smoothstep(.05,.241,y)*smoothstep(.0,.787,folds);
        let edge=1.-smoothstep(.77,1.107,length((p-center)/axes));
        let soot=smoothstep(.471,.814,folds+.217*a.g)*(1.-smoothstep(.021,.34+.041*y,plume));
        let burning=hot*edge*(.47+1.37*height);
        let warm=sat(1.61*height+.291*(a.r-.5)-.68*plume-.4);
        let temp=mix(vec3f(1.,.103,.0091),vec3f(1.,.603,.147),warm*warm);
        let smoke=soot*edge*smoothstep(.31,.761,y)*(1.-smoothstep(1.119,2.117,y));
        glow+=(temp*burning*13.8*st.w+vec3f(.173,.063,.029)*smoke/(.31+y*y))*ds*attenuation;
        attenuation*=exp(-ds*(.479*burning+.84*smoke));
    }
    return vec4f(glow,attenuation);
}
// BODY
if c.fx.w==323.{
    let water=c.aux[2].x;
    let mirrored=sight.y<.0 && (p.y<water || z>=1.);
    let dist=select(1.e20,length(p-c.eye.xyz),z<1.);
    var dir=sight;
    var direct=textureLoad(directTex,at,0).rgb;
    var h=p.y;
    var ripple=.0;
    var Fresnel=.84;
    if mirrored{
        h=2.*water-h;
        let t=(water-c.eye.y)/sight.y;
        let wp=c.eye.xyz+sight*t;
        let a=etch(wp.xz*vec2f(.0073,.041)-vec2f(.0031,.015)*c.eye.w,.917);
        let b=etch(wp.xz*vec2f(.019,.087)+vec2f(.0041,.013)*c.eye.w,1.17);
        ripple=(.71*a.g+.29*b.r-.5)*(1.-smoothstep(16.,171.,t));
        let loc=clamp(at+vec2i(vec2f(.61*ripple,14.3*ripple)),vec2i(0),vec2i(textureDimensions(directTex))-1);
        let candidate=textureLoad(directTex,loc,0).rgb;
        if textureLoad(distanceTex,loc,0)<1. && z<1.{direct=candidate;}
        dir=normalize(vec3f(sight.x,-sight.y+.017*ripple,sight.z));
        Fresnel=clamp(.19+.76*p5(1.+sight.y)+.41*ripple,.27,.87);
    }
    let air=passAir(dir);
    if z>=1.{
        col=highSilence(dir);
    }else{
        let distant=1.-exp(-.00123*dist);
        let groundFog=exp(-max(.0,h)*.081);
        let fog=veil(vec3f(.00231*p.x,.013*h,.0021*p.z)+vec3f(.041*c.eye.w,.0,.0));
        let haze=smoothstep(12.,73.,dist)*groundFog*(.26+.54*fog.r);
        let extinction=sat(distant+haze*.67);
        let frost=mix(vec3f(.057,.104,.184),air,.467);
        col=mix(direct,frost*vec3f(.79,.81,.94),extinction);
    }
    if mirrored{
        col=mix(vec3f(.004,.009,.014),col,Fresnel);
    }
    let grate=c.aux[1].xyz+vec3f(.0,.478,.0);
    let radius=length(cross(grate-c.eye.xyz,sight));
    if radius<1.871{
        let noise=fract(ign(floor(px.clip.xy))+.618*c.resolution.w);
        let ember=liveFire(c.eye.xyz,sight,dist,noise);
        let veilHot=exp(-radius*3.63)*vec3f(.369,.119,.0171)*c.aux[1].w;
        col=col*ember.a+ember.rgb+veilHot*smoothstep(2.1,4.7,dist);
    }
}
