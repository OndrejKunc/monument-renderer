// Walking Still, after the Star to Star ray integrator. Coordinates local to each moving body.
fn voyageCorona(dir:vec3f,star:vec3f,width:f32,tint:vec3f)->vec3f{
    let d=dir-star;
    let r=length(d);
    let halo=exp2(-r*3.39)*.077+exp2(-r*21.)*.47+exp2(-r*91.)*1.93;
    let a=atan2(d.y,d.x);
    let spider=pow(abs(cos(4.*a+.14)),79.)*.277*exp(-19.*r);
    let disk=(1.-smoothstep(width-.391/c.lens.x,width+.391/c.lens.x,r))*37.1;
    return tint*(halo+spider+disk);
}


// The crossing has a finite photosphere. The travelling camera changes
// the angle of incidence while the foot points of each eruption stay put.
// Magnetic tubes in the arch share their curl with the spicules below.
fn swFlare(p:vec2f,a:f32,width:f32,height:f32,shear:f32,seconds:f32)->f32{
    let base=vec2f(cos(a),sin(a));
    let up=dot(p,base)-.971;
    let across=dot(p,vec2f(-base.y,base.x));
    let local=vec2f((across+shear*up)/width,up/height);
    if(abs(local.x)>2. || local.y>1.91 || up<-.092){return .0;}
    let v=vec3f(local*.091,a+.0061*seconds);
    let arc=vapour(v*.317);
    let warm=vapour(v+.047*arc.gbr+.071);
    let fine=vapour(v*3.13+.037*warm.rbg+.413);
    let warp=vec2f(1.13,.91)*(arc.gb-.5)+.46*(warm.rg-.5)+.17*(fine.bg-.5);
    let corona=length(local+warp*(.41+.56*local.y));
    let shape=abs(corona-1.)+.031*(fine.g-.5);
    let hot=smoothstep(.516,.787,.417*arc.r+.624*warm.b+.19*fine.r);
    let path=sin(41.*corona-3.13*seconds+6.11*warm.g);
    let tube=exp(-19.*shape)+.31*exp(-7.3*shape)*(.61+.39*path);
    let shell=exp(-43.*abs(corona-.756))+.43*exp(-26.*abs(corona-1.153));
    let w=smoothstep(-.027,.049,up)*(1.-smoothstep(1.43,1.88,length(local)));
    let wisps=(.83+.41*sin(93.*corona+seconds*4.76+.647*hot));
    return w*(tube+.471*shell)*hot*wisps;
}
fn voyageGiant(rd:vec3f,star:vec3f,radius:f32,below:vec3f)->vec3f{
    let h=dot(star,rd);
    if(h<0.){return below;}
    let tangent=h*rd-star;
    let r=length(tangent);
    let extent=r-radius;
    let tint=vec3f(1.13,.377,.097);
    let glow=tint*exp(-max(.0,extent)*5.31)*.374;
    let canopy=exp(-max(.0,extent)*4.91);
    let night=below*(1.-canopy*.924);
    let seconds=c.eye.w-171.;
    if(r>radius+.379){return night+glow;}
    let right=normalize(cross(star,vec3f(0.,1.,0.)));
    let up=cross(right,star);
    let xy=vec2f(dot(rd,right),dot(rd,up))/radius;
    let v=tangent/max(.0001,r);
    let arc=vapour(v*.117+vec3f(.311,.091,seconds*.0071));
    let a=vapour(v*.473+arc.bgr*.113+extent*.533);
    let b=vapour(v*1.413+a.rgb*.073+arc.rgb*.11+extent*1.41);
    let rays=sat(arc.b*.571+a.r*.61+b.b*.371-.231);
    let flame=.31+5.71*rays*rays;
    let flare=exp(-abs(extent)*317./flame);
    let lobe=exp(-abs(extent)*39./flame)*rays*rays;
    let falloff=1.-smoothstep(.173,.379,extent);
    let belt=smoothstep(.0,.91,arc.a)*exp(-abs(extent)*137.);
    var loops=.0;
    if(abs(extent)<.12 && r>.86*radius){
       let burst=.5+.5*sin(.91*seconds+.66);
       loops=swFlare(xy,3.943,.087,.141+.041*burst,-.763,seconds+.77);
       loops+=swFlare(xy,5.641,.071,.079,.541,seconds-.81);
       loops+=swFlare(xy,.427,.126,.137+.094*burst,-.546,seconds+.341);
       loops+=swFlare(xy,.491,.144,.171+.057*burst,-.453,seconds+.73);
       loops+=swFlare(xy,.153,.083,.167-.046*burst,.517,seconds+1.79);
    }
    let veil=(1.03*flare+.77*lobe+.413*belt)*falloff;
    let arch=vec3f(3.417,.617,.031)*loops;
    let envelope=night+glow+tint*veil+arch;
    let blur=.731/c.lens.x;
    if(extent>blur){return envelope;}
    let radial=sqrt(max(.0,1.-s2(r/radius)));
    let n=tangent/radius-radial*rd;
    let time=vec3f(.0013,.0017,.0021)*seconds;
    let cellA=vapour(n*.091+vec3f(.73,.13,.051)+time);
    let cellB=vapour(n*.36+.083*cellA.bgr+time*1.83);
    let cellC=vapour(n*1.413+.044*cellB.gbr+time*2.33);
    let cellD=vapour(n*4.137+.031*cellC.brg+time*4.13);
    let heat=.671*cellA.r+.417*cellB.b+.391*cellC.r+.31*cellD.b-.447;
    // The penumbra is an annulus of radially ordered filaments surrounding
    // dark umbrae. The fine mesh of granules carries brighter boundaries.
    let lane=abs(.69*cellC.g+.31*cellD.b-.51);
    let line=exp(-s2(29.*lane));
    let activity=.731*cellA.g+.491*cellB.r+.213*cellD.b;
    let sunspot=smoothstep(.843,1.017,activity+.117*cellC.r);
    let blot=smoothstep(.563,.84,.67*cellC.b+.551*cellD.g+.094*heat);
    let centre=xy-vec2f(.32,.276);
    let polar=atan2(centre.y,centre.x);
    let offset=(1.+.41*cellB.r+.23*cos(41.*polar)*cellC.g)*length(centre);
    let spot=1.-smoothstep(.037,.067,offset+.019*cellC.r);
    let group=1.-smoothstep(.013,.031,length(centre-vec2f(-.093,-.059))+.021*cellC.g);
    let shadow=sat(sunspot*blot+.931*spot+.741*group);
    let plage=smoothstep(.604,.917,.613*cellB.g+.531*cellC.r+.147*line);
    let red=vec3f(1.19,.137,.011);
    let yellow=vec3f(4.13,1.611,.314);
    let convection=mix(red,yellow,smoothstep(.137,.794,heat));
    let welding=vec3f(1.97,.797,.117)*(line*.337+plage*.67);
    let burning=convection*(.674+.87*heat+.13*plage)+welding;
    let eruption=sat(.83+.617*cellA.b+.27*cellA.g-.31*cellB.b-.219*cellC.r);
    let region=exp(-s2(1.91*(xy.x+.71))-s2(1.613*(xy.y-.067)));
    let photosphere=mix(burning,vec3f(.49,.049,.006),shadow)*(.334+.593*radial)*eruption*(1.-.41*region);

    let chroma=vec3f(1.43,.471,.073)*(1.-radial);
    let shell=vec3f(1.12,.57,.047)*exp(-radial*14.)*(.79+1.141*rays);
    return mix(photosphere+chroma+shell,envelope,smoothstep(-blur,blur,extent));
}

fn voyageSilk(st:vec2f,lod:f32)->vec3f{
    return textureSampleLevel(field,smoothRep,st,lod).rgb-.5;
}
// The last hill is a moon of this world. Both the ring crossing the disc
// and its cast shadow use this optical depth profile; the shadow integrates
// across the diameter of the primary. The thin outer shepherd ring carries
// an opacity proportional to its projected width when it goes subpixel.
fn swIce(r:f32,soft:f32)->vec2f{
    let h=clamp(soft,.001,.064);
    let b=smoothstep(1.158,1.581,r)*(1.-smoothstep(1.711-h,1.711+h,r));
    let a=smoothstep(1.769-h,1.783+h,r)*(1.-smoothstep(1.953-h,1.953+h,r));
    let co=smoothstep(2.011-h,2.025+h,r)*(1.-smoothstep(2.048-h,2.067+h,r));
    let f=(1.-smoothstep(.0,.012+h,abs(r-2.223)))*min(1.,.017/h);
    let gap=smoothstep(.0,.014+h,abs(r-1.621))*smoothstep(.0,.016+h,abs(r-1.853));
    let fine=sat(.006/h);
    let particle=voyageSilk(vec2f(.161+r*.767,.16),.37+h*113.);
    let mid=.13*sin(87.*r)+.117*cos(157.*r)+.044*cos(393.*r);
    let thread=.057*sin(991.*r)+.034*sin(1653.*r+.67);
    let ice=.679+.251*cos(26.*r)+mid*fine+thread*fine*fine+particle.r*.331;
    let density=(b+a*.681+co*.43+f*.711)*sat(ice)*mix(1.,.33+.67*gap,fine);
    return vec2f(density,particle.r-.27*particle.g+.31*a);
}
fn wsGyre(q:vec2f,centre:vec2f,width:vec2f,sense:f32)->vec2f{
    let uv=(q-centre)/width;
    let r2=dot(uv,uv);
    let angle=sense*4.771*exp(-r2*1.67);
    return centre+width*(spin(angle)*uv);
}
// Equal-area projection keeps impact bowls circular up to the terminator.
// Carve their floor and the raised ejecta rim into the normal rather than
// printing a round dark mark on the day side.
fn swBasin(n:vec3f,phase:vec2f,scale:f32)->vec4f{
    let uv=n.xy/sqrt(1.+max(.0,n.z));
    let cell=floor(uv*scale+phase+.5);
    let dice=wsRand(cell+phase);
    let k=(cell+.086*(dice.xy-.5)-phase)/scale;
    let base=sqrt(max(.0,2.-dot(k,k)));
    let center=vec3f(k*base,1.-dot(k,k));
    let radius=(.046+.319*dice.z)/scale;
    let v=n-center;
    let r=length(v)/radius;
    let rim=exp(-s2(8.7*(r-1.)));
    let interior=1.-smoothstep(.76,.993,r);
    let cone=exp(-s2(3.9*(r-1.237)));
    let slope=.473*r*interior+1.977*(1.-r)*rim-.137*cone;
    let gradient=(v-n*dot(n,v))*slope/max(.00001,r*radius);
    return vec4f(gradient,.19*rim-.117*interior+.093*cone);
}
fn swMoon(rd:vec3f,below:vec3f,centre:vec3f,star:vec3f,size:f32,soft:f32)->vec3f{
    let dir=centre/size;
    let t=dot(rd,dir);
    let q=dir-t*rd;
    let r=length(q);
    if(r>1.+soft || t<0.){return below;}
    let n=normalize(rd*(-sqrt(max(.0,1.-dot(q,q))))-q);
    let up=normalize(cross(normalize(centre),vec3f(.131,1.,.317)));
    let basis=mat3x3f(up,cross(-normalize(centre),up),-normalize(centre));
    let local=transpose(basis)*n;
    let phase=select(vec2f(.133,-.311),vec2f(.716,.102),size<.15);
    let grain=voyageSilk(local.xy*.053+phase,1.);
    let dust=voyageSilk(local.xy*.763+grain.rb*.17,.73);
    let at=normalize(local+.011*grain+.004*dust);
    let large=swBasin(at,phase,2.218);
    let fine=swBasin(at,phase+.419,4.173)+swBasin(at,phase-.19,9.91);
    let relief=large+.61*fine;
    let plate=voyageSilk(.0063*local.xy+phase+.017*grain.rb,.0);
    let high=smoothstep(-.037,.091,plate.r+.461*grain.r+.237*dust.b);
    let terrain=.46+.37*high+.617*grain.r+.31*dust.b+.17*dust.g+relief.w;
    let facet=normalize(n+.124*dust-basis*relief.xyz);
    let sunrise=smoothstep(-.07,.041,dot(n,star));
    let light=pow(sat(dot(facet,star)+.069),.746)*sunrise;
    let rim=pow(1.-sat(dot(n,-rd)),3.);
    let parent=select(-up,up,size<.15);
    let reflected=.156*vec3f(.26,.64,.76)*(.5+.5*dot(facet,parent));
    let color=terrain*(vec3f(.006,.009,.014)+reflected+light*vec3f(1.16,.711,.336))
             +rim*vec3f(1.7,.913,.394)*pow(sat(dot(n,star)+.04),2.13);
    return mix(color,below,smoothstep(1.-soft,1.+soft,r));
}
// Broad rotating cells shear into a nested system of jets. Condensing
// high-altitude methane ice leaves a razor of white at the interface.
fn swMantle(n:vec3f,axis:vec3f,center:vec3f,lod:f32)->vec3f{
    let w=normalize(cross(axis,center));
    let y=dot(n,axis);
    let lon=atan2(dot(n,w),dot(n,normalize(cross(axis,w))))+.029*(c.eye.w-190.);
    let back=(1.-smoothstep(2.49,3.141,abs(lon)))*(1.-smoothstep(.91,1.,abs(y)));
    var st=vec2f(lon,y);
    st=wsGyre(st,vec2f(.167,.184),vec2f(.479,.186),1.);
    st=wsGyre(st,vec2f(-.721,.086),vec2f(.224,.126),-1.);
    st=wsGyre(st,vec2f(.764,-.274),vec2f(.413,.173),1.);
    st=wsGyre(st,vec2f(-.171,-.531),vec2f(.273,.147),-1.);
    st=wsGyre(st,vec2f(-.211,.269),vec2f(.086,.042),-1.);
    st=wsGyre(st,vec2f(-.334,.257),vec2f(.066,.031),-1.);
    let warp=voyageSilk(st*vec2f(.046,.271),1.);
    let storm=voyageSilk(st*vec2f(.181,1.34)+.037*warp.rg,lod);
    let p=st.y+.065*warp.r+.051*storm.g+.019*storm.r;
    let grain=voyageSilk(vec2f(.141*st.x,p*2.7)+.043*storm.rb,lod);
    let micro=voyageSilk(vec2f(.713*st.x,p*6.37)+grain.rg*.081,lod+.4);
    let detail=voyageSilk(vec2f(2.17*st.x,p*13.4)+micro.gb*.023,lod+1.);
    let z=mix(y,p+.011*grain.r+.008*grain.b+.0031*micro.g+.0017*detail.b,back);
    let band=.5+.24*sin(19.8*z+3.1)+.163*sin(39.8*z-.346)+.117*sin(83.44*z)+.045*sin(191.4*z);
    let pale=smoothstep(.57,.991,band+.23*grain.r+.146*grain.b);
    let sea=mix(vec3f(.007,.036,.091),vec3f(.051,.487,.517),sat(.29+.73*band+.31*warp.g));
    let shallow=mix(sea,vec3f(1.031,1.29,1.11),pale);
    let coast=smoothstep(.073,.136,z+.109*grain.g)*(1.-smoothstep(.239,.347,z+.081*micro.r));
    let coral=mix(vec3f(.421,.063,.029),vec3f(2.13,.97,.437),sat(band+.271*grain.b));
    let plume=smoothstep(.091,.287,.617*grain.b+.29*storm.r+.33*micro.g+.184*detail.r);
    let body=mix(shallow,coral,coast)+plume*vec3f(.73,.91,1.11);
    let ripple=1.+.451*grain.r+.247*grain.b+.181*micro.r+.094*detail.g;
    return body*ripple;
}
fn wsFirstLight(rd:vec3f,below:vec3f,progress:f32,air:f32)->vec3f{
    let travel=smoothstep(186.63,198.41,c.eye.w);
    let distance=mix(12.91,4.07,progress);
    let soft=mix(.523*distance/c.lens.x,.0041,air);
    let center=normalize(vec3f(.093,.353,-1.))*distance;
    let axis=normalize(vec3f(.613,.917,.823));
    let star=normalize(vec3f(.841,.477,-.241));
    let approach=dot(rd,center);
    if(approach<=0.){return below;}
    let tangent=rd*approach-center;
    let arc=length(tangent);
    let dg=max(.0,1.-dot(tangent,tangent));
    let outer=max(.0,arc-1.);
    let halo=exp2(-62.*outer)+.193*exp2(-9.43*outer);
    let forward=pow(sat(.48+.52*dot(tangent,star)),2.);
    let burnt=vec3f(1.47,.816,.337);
    let turquoise=vec3f(.029,.213,.331);
    var out=below+halo*(.237+1.03*forward)*mix(turquoise,burnt,forward);
    let d=approach-sqrt(dg);
    let across=normalize(cross(center,vec3f(0.,1.,0.)));
    let up=normalize(cross(across,center));
    let transit=center+across*(-.734-.483*travel)+up*(.513-.341*travel)-normalize(center)*1.051;
    if(arc<1.+soft){
        let n=normalize(rd*d-center);
        let y=dot(n,axis);
        let light=dot(n,star);
        let walk=-y/dot(axis,star);
        let shadowRadius=length(n+walk*star);
        let opaque=swIce(shadowRadius,.027).x*step(.0,walk);
        let shadow=1.-.737*opaque;
        let illum=pow(sat(.117+.96*light),.73);
        let body=swMantle(n,axis,center,clamp(.17+soft*97.,.53,2.74));
        let color=body*(shadow*illum*vec3f(1.086,.937,.773)+vec3f(.063,.114,.139));
        let limb=pow(1.-sat(dot(n,-rd)),2.);
        let glow=mix(vec3f(.027,.183,.246),vec3f(1.93,1.179,.629),forward);
        // Only reflected + scattered light reaches the near side of a world.
        // Leave the Milky Way entirely behind its limb.
        let disk=color+glow*(.014+limb*1.31*shadow);
        out=mix(disk,out,smoothstep(1.-soft,1.+soft,arc));
    }
    let ringHit=dot(center,axis)/min(-.00001,dot(rd,axis));
    let hit=rd*ringHit-center;
    let r=length(hit);
    if(r>1.131 && r<2.391 && (dg==.0||ringHit<d)){
        let trans=dot(hit,star);
        let rad=length(hit-trans*star);
        let shade=select(1.,smoothstep(.917,1.071,rad),trans<.0);
        let grain=swIce(r,soft*(1.+abs(dot(hit,rd)/dot(rd,axis))));
        let ringColor=mix(vec3f(1.78,.417,.107),vec3f(1.361,1.239,1.126),sat(.63+grain.y));
        let thread=ringColor*(.717+.63*grain.y)*(.053+.83*shade)+vec3f(.018,.021,.027);
        out=mix(out,thread,grain.x*mix(1.,smoothstep(-.02,.16,rd.y),air)*.94);
    }
    let companion=center+across*(.73+.394*travel)+up*(1.124-.479*travel)-normalize(center)*.317;
    out=swMoon(rd,out,transit,star,.129,soft*7.61);
    return swMoon(rd,out,companion,star,.176,soft*5.61);
}

// The galactic coordinates are rigidly attached to the bar. Radii, dust
// scale heights and the point spread of each stellar population share the
// same units. The point stars are projected from the surface of an arm,
// including the motion of the observation point relative to the midplane.
fn swCore(eye:vec3f,rd:vec3f)->vec3f{
 let axes=vec3f(1.,1.43,1.);
 let aim=normalize(rd*axes);
 let p=eye*axes;
 let sight=dot(p,aim);
 let ray=p-min(.0,sight)*aim;
 let miss=length(ray);
 let fold=spin(-.273);
 let ax=fold*rd.xz;
 let origin=fold*eye.xz;
 let r=normalize(vec3f(.57*ax.x,2.67*rd.y,1.4*ax.y));
 let q=vec3f(.57*origin.x,2.67*eye.y,1.4*origin.y);
 let bar=length(q-min(.0,dot(q,r))*r);
 let core=11.4*exp(-67.*miss)+1.26*exp(-19.1*miss);
 let halo=exp(-5.31*miss);
 let copper=.731*exp(-24.6*bar);
 let lobe=vec3f(1.11,.58,.243)*core+vec3f(1.21,.731,.449)*copper;
 return lobe+vec3f(.121,.063,.029)*halo;
}
fn swWarp(xz:vec2f)->f32{
 let r=dot(xz,xz);
 let warp=.024*r*sin(4.41*xz.x-2.37*xz.y)+.00173*sin(16.7*xz.y+7.13*xz.x);
 return warp+.00119*sin(33.1*xz.x-16.71*xz.y);
}
fn swLight(eye:vec3f,rd:vec3f,layer:vec3f,scale:f32,sigma:f32,id:f32)->vec3f{
 let plane=vec3f(layer.x,1.,layer.y);
 let rate=dot(rd,plane);
 if(abs(rate)<.071){return ZERO;}
 let t=(layer.z-dot(eye,plane))/rate;
 if(t<.013 || t>5.){return ZERO;}
 let p=eye.xz+t*rd.xz;
 let r=length(p);
 if(r>1.04){return ZERO;}
 let cell=p*scale+id*31.317;
 let index=floor(cell);
 let random=wsRand(index);
 if(random.y<.27){return ZERO;}
 let delta=(fract(cell)-(.296+.407*random.xz))/scale;
 let peak=vec3f(delta.x,-dot(delta,layer.xy),delta.y);
 let projected=peak-rd*dot(rd,peak);
 let radius=dot(projected,projected);
 let shine=hash(id*4.741+random.x*41.7+random.y);
 let size=sigma*(.42+.71*shine);
 let area=size*size;
 let pixel=t*.61/c.lens.x;
 let filterArea=area+pixel*pixel;
 let h=radius/filterArea;
 if(h>163.){return ZERO;}
 let home=p-delta;
 let column=textureSampleLevel(atlas,linearAtlas,home*.5+.5,1.31);
 let view=column*column;
 let blue=smoothstep(.03,.491,view.g+.29*view.a);
 let sexp=exp(-max(.0,r-.11)*4.1);
 let stars=.017+1.43*blue+.413*column.r+.217*sexp;
 let flux=stars*(.39+1.21*shine+7.31*pow(shine,8.)+32.17*pow(shine,39.));
 let edge=1.-smoothstep(.20,.29,length(delta)*scale);
 let spectrum=wsSpectrum(hash(random.z*74.+id));
 let tint=mix(spectrum,vec3f(.437,.783,1.47),.71*blue);
 let radial=exp(-h)+.034/s2(1.+h*.17);
 let q=projected*inverseSqrt(filterArea);
 let x=normalize(cross(rd,vec3f(.125,.681,-.59)));
 let xz=spin(.14)*vec2f(dot(q,x),dot(q,cross(rd,x)));
 let u=abs(xz);
 let spike=min(u.x,abs(.866025*u.y-.5*u.x));
 let diff=.083*exp(-2.87*spike-.149*sqrt(h))*smoothstep(.934,.996,shine);
 let glow=.037*exp(-sqrt(h)*.319)*smoothstep(.719,.963,shine)+diff;
 let fade=smoothstep(.074,.21,abs(rate))*smoothstep(.013,.079,t);
 return tint*(radial+glow)*(area/filterArea)*(flux*edge*fade)*(1.-smoothstep(.73,1.02,r));
}
fn swStars(eye:vec3f,rd:vec3f)->vec3f{
 let giants=swLight(eye,rd,vec3f(.031,-.083,.011),34.31,.000917,7.);
 let halo=swLight(eye,rd,vec3f(-.037,.117,.087),49.73,.000686,6.);
 let tracers=swLight(eye,rd,vec3f(.147,-.053,.177),26.13,.00061,9.);
 let young=swLight(eye,rd,vec3f(.0,.0,.013),127.77,.000351,4.);
 let old=swLight(eye,rd,vec3f(-.0173,.0163,-.011),193.13,.000279,3.);
 let mist=swLight(eye,rd,vec3f(.0167,.0417,.027),317.61,.00019,5.);
 return (giants+halo*.611+tracers*.167+young*.921+old*.77+mist*.71);
}
fn swGalaxy(eye:vec3f,rd:vec3f,rand:f32,background:vec3f)->vec3f{
 let stars=swStars(eye,rd);
 let span=intersectBox(eye,rd,vec3f(-1.,-.091,-1.),vec3f(1.,.091,1.),max(6.,length(eye)+1.41));
 let core=swCore(eye,rd);
 if(span.y<span.x){return background+core+stars;}
 let sight=-dot(eye,rd);
 let axis=clamp(sight,span.x,span.y);
 var middle=axis;
 for(var j=0;j<3;j++){
    let centre=eye+rd*middle;
    let error=centre.y-swWarp(centre.xz);
    middle=clamp(middle-rd.y*error/(rd.y*rd.y+.00137),span.x,span.y);
 }
 let above=sqrt(max(.0,middle-span.x));
 let below=sqrt(max(.0,span.y-middle));
 let count=clamp(i32(18.+83.*(span.y-span.x)),24,61);
 let stride=(above+below)/f32(count);
 let face=eye+rd*middle;
 let ax=length(face.xz);
 let a=atan2(face.z,face.x);
 let twist=a-.273-3.11*log((ax+.077)/.313)+.096*(sin(3.*a-1.6)+sin(5.1*ax+4.*a));
 let pitch=sin(twist);
 let spiral=exp(-s2(pitch*2.71));
 let spiralB=exp(-s2(sin(twist+1.53+.35*sin(6.*ax))*3.83));
 let arm=spiral+.45*spiralB;
 let plume=smoothstep(.04,.31,ax)*smoothstep(.08,.27,abs(rd.y));
 let brightness=mix(1.,.51+1.287*arm,plume);
 var t0=span.x;
 var mass=ZERO;
 var sightDepth=WHITE;
 var tr=WHITE;
 var diffuse=ZERO;
 for(var i=0;i<count;i++){
    let u=f32(i+1)*stride-above;
    let t1=middle+u*abs(u);
    let dx=t1-t0;
    let sample_t=t0+dx*fract(rand+.61803399*f32(i));
    t0=t1;
    let p=eye+rd*sample_t;
    let r=dot(p.xz,p.xz);
    if(r>1.){continue;}
    let w=swWarp(p.xz);
    let y=p.y-w;
    if(abs(y)>.068){continue;}
    let n0=vapour(p*vec3f(1.71,4.173,1.71)+vec3f(.17,.61,.397));
    let n1=vapour(p*6.17+.091*n0.gbr);
    let rough=(n0.g-.5)+.57*(n1.r-.5);
    let h=y-.00273*rough;
    // Turbulence carries tenuous clouds above and below the dark dust
    // stratum. A kernel widens with their height above the shock front.
    let width=max(.0,abs(h)-.0007);
    let lod=clamp(log2(2048.*(.43*width+sample_t/c.lens.x))-.57,.0,7.);
    let offset=(n0.gb-.5)*(.014+.81*width)+(n1.ar-.5)*(.0071+1.32*width);
    let lookup=textureSampleLevel(atlas,linearAtlas,(p.xz+offset)*.5+.5,lod);
    let plate=lookup*lookup;
    let thick=exp(-s2(h/.0241));
    let thin=exp(-s2(h/.00311));
    let ridge=exp(-s2((h-.0027)/.00271));
    let cold=exp(-s2((h-.0113)/.0137));
    let shell=exp(-s2((h-.0017)/.0017));
    let ancient=plate.r*7.6*thick*(.931+.197*rough)*mix(1.,.413+.661*arm,plume);
    let plasma=plate.g*134.1*thin*brightness*(.311+1.171*n0.b+.79*rough);
    let hydrogen=plate.a*73.*shell*brightness*(.411+1.44*n1.g);
    let soot=plate.b*(691.*ridge+47.13*thin+61.*cold)*(.451+n1.b+.57*rough);
    let outskirts=plate.g*cold*smoothstep(.419,.714,n0.r)*6.31;
    let blue=mix(vec3f(.073,.337,1.41),vec3f(.38,1.036,1.61),smoothstep(.081,.669,plate.g));
    let red=mix(vec3f(1.046,.043,.073),vec3f(1.39,.154,.326),smoothstep(.17,.83,plate.a));
    let nursery=plasma*blue+hydrogen*red;
    let gas=ancient*vec3f(1.21,.691,.387)+nursery+vec3f(.087,.413,.973)*outskirts;
    let tau=max(.0,soot)*vec3f(.773,1.02,1.237);
    let optical=exp(-tau*dx);
    sightDepth*=exp(-tau*clamp(sight-(t1-dx),.0,dx));
    diffuse+=(tr*sqrt(optical))*dx*gas;
    tr*=optical;
    mass+=tau*dx;
 }
 let embedded=core*sightDepth;
 let pin=stars*mix(WHITE,exp(-mass*.41),.841)*sqrt(brightness);
 let traces=background*tr*exp(-diffuse*.64);
 return traces+1.29*diffuse+embedded+pin;
}
