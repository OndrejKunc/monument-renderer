// Fog-lit, gently diverging columns fired from fixed searchlight positions.
// Integrate the radial scattering lobe at the ray's closest approach and
// clip its chord against the actual roof/depth buffer.
fn abbeyCone(rd:vec3f,farZ:f32,src:vec3f,aim:vec3f,flux:f32)->vec3f{
    let base=c.eye.xyz-src;
    let axis=normalize(aim-src);
    let dotAB=dot(axis,rd);
    let projected=dot(axis,base);
    let reach=(dotAB*projected-dot(rd,base))/max(.001,1.-dotAB*dotAB);
    let height=clamp(dotAB*reach+projected,.0,567.);
    let center=axis*height-base;
    let along=dot(rd,center);
    let radius=.931+.0147*height;
    if(along<.13||along>farZ+radius*3.){return ZERO;}
    let v=center-along*rd;
    let ds=dot(v,v)/(radius*radius);
    if(ds>114.){return ZERO;}
    let pos=c.eye.xyz+rd*along;
    let air=vapour(pos*.00211-c.eye.w*vec3f(.0067,.0011,-.0029));
    let cloudCover=vapour(pos*.00753+air.brg*.094-c.eye.w*vec3f(.0219,.003,-.0056));
    let motes=air.r*.381+air.g*.196+cloudCover.g*.293+cloudCover.r*.13;
    let reachFade=.93-smoothstep(164.,423.,height)*.88;
    let f=smoothstep(-1.04,1.04,(farZ-along)/radius);
    let gate=f*smoothstep(.0,4.7,height)*reachFade*exp(-.0014*along);
    let through=gate*(.32+1.39*motes*motes)*flux;
    let width=.613+1.194*motes;
    let core=exp(-ds/width)+.263*exp(-ds/5.33);
    let pen=.094*exp(-ds/24.);
    let slant=1./sqrt(.137+1.-dotAB*dotAB);
    let backlit=sat(-dotAB);
    let phase=.86+.83*backlit*backlit;
    let color=mix(vec3f(.467,.587,.834),vec3f(.74,.87,1.),motes*.83);
    return color*(core+pen)*phase*through*slant/(.941+.286*radius);
}
fn abbeyShafts(rd:vec3f,farZ:f32)->vec3f{
    let t=c.eye.w-40.;
    let sweeping=vec3f(-71.+77.*t,292.+17.*cos(.719*t),-187.+17.*t);
    var out=ZERO;
    out+=abbeyCone(rd,farZ,vec3f(-213.,17.2,-172.),sweeping+vec3f(137.,-27.,42.),.722);
    out+=abbeyCone(rd,farZ,vec3f(-89.,12.6,-168.),sweeping+vec3f(74.,.0,12.),.451);
    out+=abbeyCone(rd,farZ,vec3f(114.,15.9,-182.),sweeping-vec3f(19.,23.,31.),.917);
    out+=abbeyCone(rd,farZ,vec3f(179.,14.7,-137.),vec3f(-121.+35.*t,216.,-93.),.413);
    if(c.fx.w==162.){
        // A more distant pair searches the low cloud behind the cross.
        let highEast=vec3f(-249.+67.2*t,212.,-211.);
        out+=abbeyCone(rd,farZ,vec3f(-172.,19.,-271.),highEast+vec3f(64.,.0,31.),1.073);
        out+=abbeyCone(rd,farZ,vec3f(149.,17.2,-162.),highEast+vec3f(-79.,.0,-81.),.713);
    }
    let high=vec3f(127.*sin(.327*t),188.,-142.);
    out+=abbeyCone(rd,farZ,vec3f(56.7,7.3,-61.1),high+vec3f(-143.,53.,53.),.38);
    return out;
}

// Finite, advected plumes. A hot rising cap and diffuse outer smoke share
// the same 3D density, so a shaft vanishes when a plume crosses it.
fn abbeyPlume(rd:vec3f,farZ:f32,origin:vec4f,ix:f32,rand:f32,under:vec3f)->vec3f{
    let dt=origin.w;
    if(dt<-.022){return under;}
    let age=max(.0,dt);
    let extent=14.93+2.663*ix;
    let ro=(c.eye.xyz-origin.xyz)/extent;
    let initial=smoothstep(-.021,.067,dt);
    let reach=.33+1.794*sqrt(age)+age*1.611;
    let cut=intersectBox(ro,rd,vec3f(-3.281,-.63,-4.41),vec3f(10.21,min(12.,reach+.56),3.78),farZ/extent);
    if(cut.x>=cut.y){return under;}
    let len=(cut.y-cut.x)/31.;
    let seed=ix*.1517;
    let flash=exp(-3.476*age);
    let fresh=exp(-1.49*age);
    let pulse=.937+.071*cos(age*14.+ix*3.)+.057*sin(age*8.+ix*7.);
    let radius=.49+.514*smoothstep(-.04,.723,dt);
    let fire=.821+1.49*fresh+6.6*flash;
    let t=age*.663;
    var tr=1.;
    var total=ZERO;
    for(var k=0;k<31;k++){
        let at=cut.x+len*(f32(k)+rand);
        let point=ro+rd*at;
        let h=point.y;
        let wind=vec2f(.261*h+.0212*h*h,-.071*h);
        let st=point-vec3f(wind.x,1.17*t,wind.y);
        let shell=.931+.231*h;
        let radial=length(st.xz)/max(.37,shell*radius);
        if(radial>2.31){continue;}
        let cloud=vapour(st*.128+vec3f(seed,.41+seed,.381));
        let curl=st+.631*(cloud.bgr-.5);
        let billow=vapour(curl*.318+seed-.011*t);
        let broad=.436*cloud.r+.188*cloud.g+.257*billow.r+.119*billow.b;
        let hoops=length(curl.xz+.361*(billow.br-.5))/max(.37,shell*radius);
        let body=1.-smoothstep(.261,1.38,hoops+.461*(.5-broad));
        if(body<.002){continue;}
        let feature=vapour((curl+.323*billow.brg)*.619+seed+.037*t);
        let roll=.773*broad+.227*feature.r;
        let crest=1.-smoothstep(reach-.783,reach+.541,h+1.337*(.5-roll));
        let hollow=smoothstep(-.544,.029,h+.31*(roll-.5));
        let fade=crest*hollow*(1.-smoothstep(7.43,11.97,h));
        let ash=body*smoothstep(.079,.794,roll+.17*(1.-hoops));
        let dens=ash*fade*initial;
        if(dens<.004){continue;}
        let occlude=1.-exp(-dens*len*2.391);
        let sunSide=dot(st.xz,c.sun.xz)/max(.26,shell);
        let edge=1.-smoothstep(.0,.84,ash);
        let black=mix(vec3f(.004,.006,.0101),vec3f(.037,.053,.091),edge+.14*sunSide);
        let scatter=exp(-.051*(1.+at))*max(.0,sunSide)*(.41+.61*feature.g);
        let hot=.44*(roll-.412)+.171*(feature.b-.54)+.221*(billow.g-.5);
        let lift=1.147+fresh*.957+.633*hot;
        let heat=fire*max(.0,.66+hot*4.)*exp(-max(.0,h)*1.386/lift);
        let char=1.-smoothstep(.44,1.34,h+.417*hoops-3.817*hot-.81*fresh);
        let flames=(.067+.933*char)*heat*pulse;
        let source=mix(vec3f(.96,.147,.028),vec3f(1.37,.624,.213),sat(flames*1.61));
        let backscatter=vec3f(.71,.181,.029)*(.043+.41*flash)*exp(-h*.718);
        let color=black+c.key.rgb*scatter*.069+source*flames*2.171+backscatter;
        let fog=exp(-at*extent*c.fog.w*.64);
        total+=tr*occlude*mix(c.fog.rgb,color,fog);
        tr*=1.-occlude;
        if(tr<.009){break;}
    }
    return total+tr*under;
}
fn abbeyRaid(rd:vec3f,farZ:f32,rand:f32,under:vec3f)->vec3f{
    var out=under+abbeyShafts(rd,farZ);
    for(var j=1;j<=4;j++){
        let p=c.aux[j];
        out=abbeyPlume(rd,farZ,p,f32(j),rand,out);
        let to=p.xyz-c.eye.xyz+vec3f(8.,22.,.0);
        let along=dot(rd,to);
        let off=length(to-along*rd);
        let flash=exp(-2.911*max(.0,p.w));
        let ash=smoothstep(-.029,.056,p.w)*smoothstep(-2.,4.,farZ-along);
        let cone=exp(-.0173*off)*(.139+1.19*flash);
        out+=vec3f(.72,.149,.031)*cone*ash*exp(-.0038*max(.0,along));
    }
    return out;
}
// BODY
 if(c.fx.w==161.||c.fx.w==162.){col=abbeyRaid(ray,dist,rand,col);}
