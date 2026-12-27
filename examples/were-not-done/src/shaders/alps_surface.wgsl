// Rolling and brushed stock in the engineering sequences. The scratches, edge
// protection and deep acoustic drilling are parameterised in local part space.
fn alpsGrain(coord:vec2f,period:vec2f)->vec3f{
    let warp=tex(coord*period);
    let hair=tex(coord*period.yx*1.713+.0071*warp.gb);
    return warp.rgb*.613+hair.rgb*.387-.5;
}
fn alpsGrid(q:vec2f,width:vec2f)->f32{
    let dx=clamp(.441*fwidth(q),vec2f(.0001),vec2f(.5));
    let g=abs(fract(q+.5)-.5);
    let edge=vec2f(1.)-smoothstep(width-dx,width+dx,g);
    return max(edge.x,edge.y);
}
// Distances in part-space with an area correction for narrow paint and
// maintenance seams. Their apparent width should shrink at drone distances.
fn alpsLine(x:f32,width:f32)->f32{
    let f=clamp(.489*fwidth(x),.00001,.933);
    let hi=min(width,x+f);
    let lo=max(-width,x-f);
    return sat((hi-lo)/max(.00002,2.*f));
}
fn alpsStars(xy:vec2f,radius:f32)->f32{
    let a=round(atan2(xy.x,xy.y)*12./TAU)*TAU/12.;
    let st=xy-radius*vec2f(sin(a),cos(a));
    let phi=abs(fract(atan2(st.x,st.y)*5./TAU+.5)-.5)*TAU/5.;
    let h=length(st);
    // The points stay vertical even at the bottom of the ring.
    let edge=(cos(phi)+sin(phi)*3.0776835)*h;
    let f=clamp(fwidth(edge)*.317,.0001,.71);
    return 1.-smoothstep(.1856*radius-f,.1856*radius+f,edge);
}
// BODY
 if(tag==140.){
    let h=uv.x;
    let u=uv.y;
    let layer=vec2f(h,u);
    let weave=alpsGrain(layer,vec2f(.13,2.7));
    let fillet=.116+.034*sin(3.71*u)+.021*u;
    let blur=smoothstep(26.811,28.423,c.eye.w);
    let taper=.0021+.067*blur;
    let leading=1.-smoothstep(fillet-taper,fillet+taper,h);
    let joint=(1.-.91*blur)*(1.-smoothstep(.0,.004+.012*blur,abs(h-fillet-.0023)));
    let scar=tex(vec2f(.217*h,1.337*u));
    let wide=clamp(fwidth(uv.x)*.18,.004+.042*blur,.119);
    let rimMark=1.-smoothstep(.069-wide,.069+wide,h);
    let exposed=pow(sat(1.-h),2.85);
    let carbon=vec3f(.046,.068,.091)*(.46+1.24*scar.g+.25*weave.r+.24*u);
    let metal=vec3f(.531,.572,.592)*(.941+.383*weave.b);
    a=mix(carbon,metal,leading)*(.98-.71*joint);
    m=mix(.521,.947,leading);
    r=mix(.369,.247,leading)+.087*blur+.087*weave.g+.071*joint;
    let grain=tex(vec2f(4.17*u,.061*h)+.005*scar.rg);
    let radial=normalize(q.xy);
    let tangent=basis*vec3f(-radial.y,radial.x,.0);
    n=normalize(n+tangent*.071*weave.g+(basis*vec3f(radial,.0))*(grain.b-.5)*.084);
    ao*=mix(.221,1.,smoothstep(.0,.126,u))*(1.-.57*smoothstep(.911,1.,u))*(.487+.514*exposed);
    let fres=pow(1.-sat(dot(v,n)),4.);
    radiance+=vec3f(.281,.443,.612)*(rimMark*.31+1.31*leading*fres)*ao;
    if(c.fx.w==140.){
        // Integrate reflected energy across the fast in-flight fan. At this
        // shutter speed a blade crosses a given viewing ray several times.
        let glint=pow(sat(.551+.446*dot(normalize(v+sun),n)),3.);
        let source=(.617+.417*u)*(.81+.36*glint)*(.931+.171*scar.g);
        let ring=.38+.49*smoothstep(.02,.186,u)-.52*smoothstep(.821,.999,u);
        let refl=vec3f(.096,.143,.198)*source*ring*(.788+.416*exposed);
        return GBuffer(vec4f(refl,.23),vec4f(n*.5+.5,.39));
    }
 }
 if(tag==141.||tag==143.||tag==144.){
    let t=radial(q.xz);let z=q.y;
    let st=vec2f(t*9.1,z);
    let lines=tex(st*vec2f(.067,3.713));
    let form=alpsGrain(st,vec2f(.061,1.339));
    let radialLocal=normalize(q.xz+.0001);
    let tang=basis*vec3f(-radialLocal.y,.0,radialLocal.x);
    let shin=tex(st*vec2f(.081,13.61));
    n=normalize(n+tang*form.r*.073+basis[1]*((lines.r-.5)*.061+(shin.g-.5)*.047));
    if(tag==141.){
        let joins=alpsGrid(vec2f(t*8.+.247,.5),vec2f(.00067,.002));
        let az=pow(abs(dot(normalize(cross(tang,v)),n)),2.);
        let albedo=vec3f(.447,.475,.509)*(.9+.56*form.r+.117*shin.g);
        a=mix(a,albedo,.19)*(1.-joins*.763);
        r=clamp(.261+.113*form.g+.032*az,.128,.487);
        m=.873;
    }
    if(tag==143.){
        let holes=st*vec2f(144.,158.);
        let h=length(fract(holes+vec2f(.5*floor(holes.y),0.))-.5);
        let mesh=1.-smoothstep(.196,.373,h);
        let depth=smoothstep(-1.312,-.256,z);
        let joint=alpsGrid(vec2f(t*28.,z*3.764+.136),vec2f(.009,.013));
        a=mix(vec3f(.017,.024,.036)*(.51+depth),vec3f(.123,.144,.147),joint)*(.93-.568*mesh);
        r=.541+.118*form.b;
        m=.51;
        ao*=.287+.713*depth;
    }
    if(tag==144.){
        let joint=alpsGrid(vec2f(t*3.+.249,z*.479+.011),vec2f(.00081,.0038));
        a*=.956+.242*form.r+.026*shin.b-.72*joint;
        m=.237+.373*joint;
        r=.231+.056*form.g+.126*joint;
        n=normalize(n+.012*form.r*tang);
    }
 }
 if(tag==142.){
    // Widen the mark as it comes off the spinner crown. Evaluate on the
    // conical surface so the stroke never lifts clear of its support.
    let x=length(q.xz);
    let angle=atan2(q.z,q.x);
    let distanceOnCone=sqrt(s2(x)+s2(q.y-.01));
    let f=distanceOnCone/.531;
    let guide=angle/TAU-.078-1.397*pow(f,.837);
    let dist=abs(fract(guide+.5)-.5)*min(1.71,2.1*x+.063);
    let mark=(1.-smoothstep(.01,.014,dist))*(1.-smoothstep(.757,.972,f));
    let lath=tex(vec2f(angle*.027,distanceOnCone*4.371));
    let pat=tex(q.xz*1.74);
    a=mix(vec3f(.0051,.0076,.0129)*(.774+.451*pat.b),vec3f(.793,.844,.849),mark);
    m=.37-.264*mark;
    r=.283+.137*(lath.r-.5)+.113*(pat.r-.5);
    a*=1.-.52*smoothstep(.617,1.,f);
    n=normalize(n+.0181*vec3f(pat.r-.5,pat.g-.5,pat.b-.5));
 }
 // A single tapered cheatline progresses into a deep blue belly, rises
 // through the empennage and fades into the radome. All coordinates move
 // with the aircraft, including the cut lines between skin panels.
 if(tag==145.){
    let st=vec2f(q.z,atan2(q.x,q.y)*2.87);
    let sheets=tex(st*vec2f(.079,.114));
    let skin=tex(st*vec2f(.197,.73)+sheets.rg*.014);
    let pitch=fract((st.x+.271)*.439+.5)-.5;
    let joins=alpsLine(pitch,.00131)+alpsLine(fract(st.y*.662+.411)-.5,.00117);
    let y=-1.173+4.374*(1.-smoothstep(-25.,-9.,q.z))+.577*smoothstep(14.,29.,q.z);
    let d=q.y-y+.311*smoothstep(25.,31.3,q.z);
    let f=clamp(fwidth(d)*.5,.003,.48);
    let livery=(1.-smoothstep(-f,f,d))*(1.-smoothstep(26.,30.7,q.z));
    let gilded=alpsLine(d-.087,.061)*(1.-smoothstep(24.68,29.3,q.z));
    let dark=alpsLine(d-.212,.031)*(1.-smoothstep(24.,28.7,q.z));
    let band=smoothstep(-1.361,.138,d);
    let body=mix(vec3f(.719,.771,.791),vec3f(.889,.923,.934),.21+.53*max(n.y,.0));
    a=mix(body,mix(vec3f(.0026,.0062,.028),vec3f(.008,.028,.083),band),livery);
    a=mix(a,vec3f(.61,.302,.048),gilded);
    a=mix(a,vec3f(.01,.038,.113),dark);
    a*=.964+.067*sheets.r+.013*(skin.r-.5)-.387*joins;
    r=.231+.063*sheets.r-.063*livery+.113*joins;
    m=.129+.126*livery+.391*gilded;
    n=normalize(n+basis*vec3f(sheets.rg-.5,skin.g-.5)*.021);
    radiance+=vec3f(.142,.179,.231)*pow(1.-sat(dot(n,v)),4.)*(.46+.47*max(.0,n.y));
 }
 if(tag==146.){
    let rudder=prm.x==2.;
    let elevator=prm.x==1.;
    let st=uv;
    let h=st.x;
    let l=st.y;
    let metallic=1.-smoothstep(.043,.047,h);
    let winglet=smoothstep(30.397,30.461,l);
    let whiten=select(.0,.11,abs(q.x)>22.);
    let side=select(.0,1.,n.y<.0);
    let inside=select(1.,.0,rudder);
    let stepY=fract(l*.421+.264)-.5;
    let span=alpsLine(stepY,.00371);
    let slot=alpsLine(h-.114,.0022)+alpsLine(h-.143,.0011)+alpsLine(h-.713,.0031);
    let edge=alpsLine(h-.819,.0024)+alpsLine(h-.848,.0019);
    let flap=smoothstep(.689,.694,h);
    let slat=1.-smoothstep(.142,.147,h);
    let spars=alpsLine(fract(l*.829+.126)-.5,.00241);
    let lip=alpsLine(h-.046,.0021);
    let press=tex(vec2f(h*.531,l*.123));
    let joint=slot+edge+span*max(slat,flap)+lip;
    let base=mix(vec3f(.477,.539,.613),vec3f(.771,.807,.843),sat(flap+slat+whiten+side*.44));
    a=mix(base,vec3f(.0039,.018,.079),winglet);
    m=.231+.238*slat+.058*flap;
    r=.25+.063*flap-.038*winglet;
    if(rudder){
        let ring=alpsStars(vec2f(q.z+28.193,q.y-6.411),1.623);
        let trim=alpsLine(h-.073,.016);
        a=mix(vec3f(.0021,.011,.056),vec3f(.864,.537,.132),sat(ring+trim));
        a*=1.-.341*span*smoothstep(.747,.791,h);
        r=.243+.063*ring;
        radiance+=vec3f(.262,.138,.016)*ring;
    }
    a=mix(a,vec3f(.622,.681,.732),metallic);
    a*=.973+.059*press.r-.617*min(1.,joint)*(.971-.513*winglet)*inside-.237*spars*inside;
    if(prm.x==0.){
        // Paint follows the cambered upper skin and the same flex as the flaps.
        let up=smoothstep(.04,.73,n.y);
        let pathD=max(abs(h-.429)-.212,abs(l-13.53)*.104-1.024);
        let path=alpsLine(pathD,.00212);
        let chevron=abs(fract(l*.361+.18)-.5);
        let arrow=max(abs(h-.292-.44*chevron)-.018,chevron-.071);
        let walk=1.-smoothstep(-.002,.003,arrow);
        let field=(1.-smoothstep(-.001,.001,pathD))*up;
        let lidUV=vec2f((h-.499)*7.6,fract(l*.697+.23)*1.434-.717);
        let lid=max(abs(lidUV.x)-.24,abs(lidUV.y)-.306);
        let handle=length(lidUV-vec2f(.16,.196));
        let inspec=alpsLine(lid,.009)+alpsLine(handle-.031,.009);
        let stripes=alpsLine(h-.663,.00371)*smoothstep(.41,.44,fract(l*1.73));
        let hazard=up*(1.-smoothstep(22.9,23.,l))*(stripes+sat(walk)*field);
        let hatch=alpsLine(length(vec2f(l-13.041,(h-.396)*5.31))-.223,.024);
        a*=1.-.548*sat(path*up)-.469*sat(inspec)*field-.151*field*smoothstep(.86,.91,press.g);
        a=mix(a,vec3f(.061,.083,.118),sat(hazard*.814));
        a=mix(a,vec3f(.441,.079,.041),sat(hatch*up*.768));
        a*=.721+.279*smoothstep(2.94,4.41,l);
        r+=.038*field;
    }
    a*=1.-.613*alpsLine(h-.763,.0041)*select(.0,1.,rudder);
    r=mix(r,.217,metallic)+.031*(press.r-.5);
    m=mix(m,.909,metallic);
    n=normalize(n+basis*vec3f(press.rg-.5,press.b-.5)*.013);
 }
 if(tag==148.){
    // Multi-ply glazing with a recessed dark seal. The changing sky is
    // reflected considerably more strongly towards grazing incidence.
    let ray=reflect(-v,n);
    let view=sat(dot(v,n));
    let edge=max(abs(uv.x-.5),abs(uv.y-.5));
    let trim=smoothstep(.426,.499,edge);
    let layer=tex(uv*vec2f(.27,.447));
    let sky=pow(sat(.573+.397*ray.y),1.9);
    let paneBlue=mix(vec3f(.0051,.013,.028),vec3f(.026,.078,.147),sky);
    let skim=pow(1.-view,3.);
    let cab=sat(prm.x);
    a=paneBlue*(.68+.54*cab)*(.81+.22*layer.g)*(1.-.79*trim);
    m=.271+.319*cab;
    r=.141+.091*trim;
    radiance+=vec3f(.049,.092,.146)*(.133+1.754*skim)*(.417+.532*cab)*sky;
    radiance+=vec3f(.0031,.007,.011)*(.32+.68*cab);
    if(cab<.5){
        // Window shades and recessed reveals break up the reflection along
        // the cabin. The seed belongs to a physical frame, never a pixel.
        let seat=vec2f(round((q.z+19.932)/.793),sign(q.x));
        let shadeSeed=h2(seat+vec2f(53.617,27.031));
        let cover=.61*smoothstep(.733,.973,shadeSeed);
        let lip=.869-.731*cover;
        let fall=clamp(fwidth(uv.y)*.531,.007,.38);
        let blind=smoothstep(lip-fall,lip+fall,uv.y)*(1.-trim);
        let glow=smoothstep(.597,.81,shadeSeed);
        let led=vec3f(.069,.034,.009)*glow;
        radiance+=led*(1.-trim)*(1.-blind)*(1.-uv.y);
        a=mix(a,vec3f(.061,.079,.113),blind*.937);
        r+=blind*.13;
    }
 }
 // Mont Blanc. uv.x stores direct light visibility along the actual
 // terrain horizon; uv.y is the local snow retention field. Terrain paint
 // uses object-space triplanar rock and a separate wind-packed top layer.
 if(tag==147.){
    let face=normalize(s.n);
    let scree=survey(q*.00243,face,basis,13);
    let flake=survey(q*.0117,face,basis,13);
    let ice=survey(q*.00531,face,basis,0);
    let bed=vec2f(q.x+q.z*.433,q.z+q.y*.713-q.x*.19);
    let mass=tex(.00047*bed);
    let fieldA=tex(.00281*(bed+45.*mass.rb));
    let fineRock=tex(q.xy*.00872+vec2f(q.z*.0037,q.z*.0113));
    let flow=tex(bed*vec2f(.00231,.0071)+.016*fieldA.rg);
    let shelf=face.y;
    let grain=(.213*fieldA.r+.116*flow.b+.337*fineRock.r+.334*mass.r)-.5;
    let bank=uv.y+.088*(shelf-.76)+.42*grain+.076*ice.z+.094*scree.z+.061*flake.z;
    let line=.816-.159*smoothstep(2326.,4321.,q.y);
    let snow=smoothstep(line-.062,line+.053,bank);
    let firn=smoothstep(line-.023,line+.164,bank);
    let crack=1.-smoothstep(.0,.051,flow.a+.071*grain);
    let strat=tex(vec2f(.0011*q.z+.00067*q.x,q.y*.0031+.0021*q.x-.0038*q.z)+.031*mass.gr);
    let slash=1.-smoothstep(.0,.061,strat.a+.069*(fieldA.r-.5));
    let shifted=vec3f((fieldA.r-.5)*.223,(flow.g-.5)*.139,(fineRock.g-.5)*.176);
    let rockNormal=normalize(face+1.404*scree.d+.919*flake.d+shifted);
    let snowNormal=normalize(face+.283*ice.d+.087*flake.d+.213*shifted);
    let granite=mix(vec3f(.073,.092,.121),vec3f(.241,.204,.188),sat(mass.g+.129*grain));
    let rockAlbedo=granite*clamp(.943+1.381*scree.z+.891*flake.z+.39*grain-.332*slash+.316*(strat.b-.5),.173,1.95);
    let newIce=mix(vec3f(.276,.487,.591),vec3f(.812,.879,.944),.2+.8*firn);
    let blueIce=(1.-smoothstep(.534,.864,shelf))*(1.-smoothstep(.57,.74,flow.r));
    let snowAlbedo=newIce*clamp(.967+.145*ice.z+.151*grain-.23*blueIce*crack,.681,1.11);
    let lowland=1.-smoothstep(1496.,2611.,q.y);
    let meadow=vec3f(.024,.043,.039)*(.6+1.13*mass.b);
    n=normalize(mix(rockNormal,snowNormal,snow));
    a=mix(mix(rockAlbedo,snowAlbedo,snow),meadow,lowland);
    let diffuse=sat(dot(n,sun));
    let bounce=sat(.09+.33*dot(face,sun));
    let ambient=vec3f(.124,.205,.374)*(.613+.471*shelf)*ao+
                  vec3f(.121,.142,.186)*(.197+.681*ao)*bounce;
    let bedAO=mix(.426,1.,ao);
    let shine=pow(sat(dot(normalize(v+sun),n)),32.)*(.041+.071*firn);
    let transported=exp(-max(.0,4431.-q.y)*.0011)*(.13+.21*max(.0,n.y));
    let light=uv.x*bedAO;
    let lit=a*ambient+a*c.key.xyz*(diffuse*.317+.044*transported)*light;
    let crest=vec3f(.61,.743,.932)*pow(1.-sat(dot(v,n)),4.)*shelf*.11;
    let color=lit+shine*light*c.key.xyz+crest*ao;
    return GBuffer(vec4f(color,.0),vec4f(n*.5+.5,.94));
 }
 // High-speed train surfaces. The stripe follows both the cab shell and
 // the removable doors. Roof, sill and exposed side skirts use different
 // paint systems with wet grime collecting below the running windows.
 if(tag==150.){
    let cab=sat(prm.x);
    let z=-q.z;
    let y=q.y;
    let flank=smoothstep(.911,1.39,abs(q.x));
    let st=vec2f(z,y+.211*q.x);
    let press=tex(st*vec2f(.133,.351));
    let orangePeel=tex(st*vec2f(2.4,4.11));
    let road=tex(st*vec2f(.131,2.51)+press.rg*.011);
    let soil=clamp(.369+.539*road.r+.231*press.b,.0,1.)*(1.-smoothstep(.597,1.621,y));
    let molding=mix(1.,smoothstep(.793,2.836,z),cab);
    let edge=mix(1.,smoothstep(.779,1.911,z),cab);
    let beltY=1.147+.291*molding;
    let stripe=alpsLine(y-beltY,.148*edge);
    let shadowLine=alpsLine(y-beltY+.175,.019)*molding;
    let sill=(1.-smoothstep(.776,.811,y))*molding;
    let line=smoothstep(2.213,2.241,y)*(1.-smoothstep(3.296,3.319,y));
    let windows=line*flank*mix(1.,smoothstep(9.854,9.911,z),cab)*(1.-sat(prm.y));
    let roof=smoothstep(3.94,3.97,y);
    let joints=alpsLine(fract(z*.3161+.17)-.5,.00116)*max(sill,.7*roof);
    let veneer=vec3f(.673,.727,.751)*(.971+.063*press.b);
    let red=mix(vec3f(.311,.007,.011),vec3f(.654,.014,.021),smoothstep(.1,.77,n.y+.273));
    a=mix(veneer,vec3f(.381,.437,.497),roof);
    a=mix(a,vec3f(.053,.068,.082),sill);
    a=mix(a,red,stripe);
    a=mix(a,vec3f(.113,.081,.071),shadowLine);
    a=mix(a,vec3f(.0047,.0081,.013),windows);
    a*=.993+.017*orangePeel.r-.579*joints-.264*soil;
    let coupler=smoothstep(-1.36,-.251,q.z)*cab;
    r=.201+.033*press.r+.261*sill+.081*soil+.179*roof+.213*coupler;
    m=.123+.414*sill+.337*roof+.137*windows;
    n=normalize(n+basis*vec3f(press.g-.5,press.b-.5,orangePeel.r-.5)*.021);
    let grazing=pow(1.-sat(dot(v,n)),4.);
    radiance+=vec3f(.087,.132,.197)*grazing*(1.-.81*windows);
 }
 if(tag==151.){
    // Reflected terrain travels in world space while the window hardware
    // moves with the set. Inside, only the upper aisle strip and seat backs
    // survive the second tinted laminate at an oblique viewing angle.
    let passenger=select(.0,1.,prm.x==2.);
    let ray=reflect(-v,n);
    let view=sat(dot(v,n));
    let edge=max(abs(uv.x-.5),abs(uv.y-.5));
    let border=smoothstep(.419,.498,edge);
    let st=p.xz+ray.xz*(167.+87.*ray.z);
    let needles=tex(st*vec2f(.0317,.021));
    let treeLine=tex(st*.00331+needles.rb*.014);
    let relief=.057+.261*(treeLine.r-.471)+.111*treeLine.g+.128*(needles.r-.5);
    let horizon=smoothstep(relief-.063,relief+.021,ray.y);
    let trees=vec3f(.049,.074,.071)*(.537+.663*needles.b);
    let clouds=tex(ray.xz*.529+vec2f(.0,ray.y*.267));
    let sky=mix(vec3f(.226,.337,.493),vec3f(.097,.169,.259),sat(ray.y+.061));
    let canopy=mix(trees,sky*(.687+.611*clouds.r),horizon);
    let glare=pow(1.-view,3.);
    let st2=uv+.27*vec2f(v.z,v.y);
    let seat=vec2f(fract(st2.x*2.7),st2.y);
    let headrest=(1.-smoothstep(.21,.291,abs(seat.x-.5)))*(1.-smoothstep(.367,.449,seat.y));
    let aisle=alpsLine(st2.y-.837,.013)*passenger;
    a=mix(vec3f(.004,.008,.013),vec3f(.014,.036,.057),horizon);
    a*=1.-.644*border;
    m=.454+.157*passenger;
    r=.142+.14*border;
    radiance+=canopy*(.164+.604*glare)*(1.-.71*border);
    radiance+=vec3f(.012,.017,.024)*passenger*headrest;
    radiance+=vec3f(.213,.18,.143)*aisle;
 }
 // Glacial valley. A separate erosion, meadow and shadow field was baked
 // from the actual mesh in alps_gorge. The foreground rock cuts carry the
 // same strata as the loose talus at their feet.
 if(tag==152.){
    let face=normalize(s.n);
    let boulder=sat(prm.x);
    let facet=normalize(mix(face,n,boulder));
    let block=rock(p*.0367,facet,13);
    let scree=rock(p*.227,facet,12);
    let ground=rock(p*.447,facet,1);
    let bed=vec2f(p.z-p.x*.267,p.y+p.x*.123+p.z*.041);
    let terrace=tex(p.xz*.0039);
    let ledge=tex(bed*vec2f(.013,.083)+.047*terrace.bg);
    let flake=tex((bed+p.zx*.121)*vec2f(.087,.281)+.121*ledge.br);
    let joint=1.-smoothstep(.0,.069,ledge.a+.131*block.z);
    let streak=1.-smoothstep(.0,.113,flake.a+.164*scree.z);
    let grit=tex(p.xz*.173+.051*terrace.rg);
    let scrub=tex(p.xz*.0471+.034*grit.gr);
    let routeDry=smoothstep(.094,.693,scrub.r-.211*ledge.b);
    let grass=smoothstep(.476,.883,uv.y+.123*grit.g-.077*block.z)*(1.-boulder);
    let granite=mix(vec3f(.057,.066,.079),vec3f(.166,.153,.149),sat(ledge.r+.263*(terrace.g-.5)));
    let fissure=1.-.366*joint-.219*streak;
    let erratic=granite*clamp(.954+1.314*block.z+.883*scree.z+.271*(ledge.b-.5),.273,1.86)*fissure;
    let meadow=mix(vec3f(.031,.079,.031),vec3f(.261,.269,.074),routeDry);
    let alpine=meadow*clamp(.13+1.437*grit.r+1.163*ground.z+.427*scrub.b,.263,1.713);
    let shelf=face.y;
    let snow=smoothstep(671.,1231.,p.y+167.*(scrub.r-.5))*smoothstep(.611,.84,shelf+block.z*.211);
    a=mix(mix(erratic,alpine,grass),vec3f(.814,.907,.961),snow);
    let pat=mix(block.d*.871+scree.d*.951,ground.d*.68,grass);
    n=normalize(facet+pat*(1.-.371*snow));
    let vis=mix(uv.x,mo.x,boulder)*shadow(p,facet,rand);
    let ambient=vec3f(.103,.157,.246)*(.64+.46*sat(shelf))*ao;
    let back=vec3f(.11,.087,.063)*(.276+.724*ao)*sat(-dot(n,sun)+.143);
    let light=ambient+back+c.key.xyz*(sat(dot(n,sun))*.301+.061)*vis*mix(.52,1.,ao);
    let rim=vec3f(.113,.147,.206)*pow(1.-sat(dot(v,n)),4.)*ao;
    return GBuffer(vec4f(a*light+rim*.263,.0),vec4f(n*.5+.5,.914));
 }
 if(tag==153.){
    let grass=sat(prm.x);
    let face=normalize(s.n);
    let sampleA=tex(vec2f(q.y,q.z)*.59+.197*q.x);
    let sampleB=tex(vec2f(q.x,q.y)*1.39-.287*q.z);
    let needles=.971+.781*(sampleB.b-.5)+.643*(sampleA.g-.5);
    let upper=smoothstep(.191,.794,q.y);
    let localSun=shadow(p,n,rand);
    let light=mo.x*localSun;
    n=normalize(n+vec3f(sampleB.rb-.5,sampleA.g-.5)*.81);
    let nl=sat(.261+.71*dot(n,sun));
    let trans=pow(sat(dot(-v,sun)),3.)*.271;
    let ambient=vec3f(.146,.224,.343)*(.341+.81*ao);
    let rear=mix(vec3f(.69,.798,.576),vec3f(.91,.859,.664),upper);
    let key=light*c.key.xyz*(.267*nl+.052+.173*trans)*rear;
    let tip=sat(.391+.44*ao+.189*upper+.114*grass);
    let tint=vec3f(1.053,1.117,.81);
    let color=a*tint*needles*tip*(ambient+key+.021*ao);
    return GBuffer(vec4f(color,.0),vec4f(n*.5+.5,.94));
 }
 if(tag==154.){
    let speed=c.eye.w-32.;
    let st=p.xz-vec2f(4.883*speed,.37*speed);
    let rapid=tex(st*vec2f(.041,.071));
    let swirl=tex(st*.169+.121*rapid.gr);
    let grain=tex(st*.571+.277*swirl.bg);
    let crest=tex(vec2f(st.x*.053,p.z*.183)+.137*rapid.gb);
    let riffle=vec2f(.631,.278)*(rapid.rg-.5)+.47*(swirl.gr-.5)+.373*(grain.gb-.5);
    let waterN=normalize(vec3f(riffle.x,.947,riffle.y));
    let reflected=reflect(-v,waterN);
    let surf=smoothstep(.571,.816,.433*swirl.r+.219*rapid.r+.217*crest.r+.131*grain.r);
    let lace=smoothstep(.71,1.,abs(uv.x))*smoothstep(.171,.724,rapid.r+.217*grain.g);
    let packets=tex(p.xz*vec2f(.031,.063)+rapid.rg*.063);
    let pockets=smoothstep(.316,.697,packets.b);
    let barrages=smoothstep(.341,.829,.43*rapid.g+.37*swirl.b+.21*grain.g);
    let foam=sat((.357+.833*pockets)*surf+.449*lace+.427*barrages*pockets);
    let fres=pow(1.-sat(dot(v,waterN)),4.);
    let skyColor=mix(vec3f(.031,.057,.046),vec3f(.273,.414,.571),smoothstep(.13,.681,reflected.y));
    let mineral=mix(vec3f(.004,.067,.083),vec3f(.019,.181,.173),rapid.b);
    let sunlit=shadow(p,vec3f(.0,1.,.0),rand)*uv.y;
    let direct=pow(sat(dot(reflected,sun)),206.);
    let glint=sunlit*c.key.xyz*(.041+1.331*direct);
    let river=mix(mineral,skyColor,.213+.671*fres);
    let flow=mix(river,vec3f(.751,.874,.913),foam);
    let color=flow*mix(vec3f(.39,.614,.774),vec3f(1.147,1.031,.941),sunlit)+glint*.216;
    return GBuffer(vec4f(color,.591),vec4f(waterN*.5+.5,.317));
 }
 if(tag==155.){
    let bed=prm.x>=5.;
    let isSleeper=prm.x==4.;
    let siding=prm.x==2.;
    let rockFace=normalize(s.n);
    let panelUV=vec2f(p.z+.661*p.x,p.y+.271*p.x);
    let block=rock(p*.266,rockFace,2);
    let plaster=rock(p*1.173,rockFace,14);
    let form=tex(panelUV*vec2f(.301,.0173));
    let cement=tex(panelUV*vec2f(.033,.081)+form.gr*.027);
    let pour=abs(fract(panelUV*vec2f(.327,.576))-.5);
    let seam=alpsLine(pour.x-.494,.006)+alpsLine(pour.y-.494,.006);
    let ties=abs(fract(panelUV*vec2f(.981,1.152)+.118)-.5);
    let bolt=1.-smoothstep(.009,.031,length(ties));
    let mold=alpsLine(fract(panelUV.x/21.147)-.5,.0013);
    let drain=smoothstep(.21,.614,form.r)*.36+.14*cement.r;
    let grime=clamp(.829+.241*form.b+.153*cement.b-.216*drain,.431,1.21);
    let joint=clamp(1.-.239*seam-.616*bolt-.181*mold,.257,1.);
    a*=clamp(.988+1.24*block.z+.393*plaster.z,.44,1.41)*grime;
    n=normalize(n+.863*block.d+.446*plaster.d);
    if(!isSleeper&&!bed){
        a*=joint;
        let baseShade=1.-smoothstep(-128.,-72.,p.y);
        let reflected=vec3f(.073,.094,.116)*a*(.753+.317*max(.0,-n.y));
        radiance+=reflected;
        let lip=1.-smoothstep(-4.3,-1.27,p.y);
        a*=1.-.261*baseShade;
        if(siding){ao*=1.-.351*lip;}
    }else{
        let ballast=rock(p*1.531,rockFace,11);
        let chips=tex(p.xz*.411);
        let pebble=smoothstep(.0,.271,chips.a);
        let dark=clamp(.613+1.337*ballast.z+.557*chips.r+.244*pebble,.216,1.497);
        if(bed){
            a*=dark*(.716+.284*pebble);
            n=normalize(n+1.649*ballast.d+.656*vec3f(chips.g-.5,.0,chips.r-.5));
        }
        let behind=smoothstep(c.aux[1].y,c.aux[1].y+5.,p.z)*(1.-smoothstep(c.aux[1].x-5.,c.aux[1].x,p.z));
        let skirt=(1.-smoothstep(.743,1.871,abs(p.x)))*behind;
        ao*=.793-.431*skirt;
        a*=.917-.437*skirt;
    }
 }

 // Offshore enamel. Laminate details rotate with the root, while the
 // saltwater rings stay in wave space around the monopile.
 if(tag==156.||tag==157.||tag==158.){
    let st=q.xy+q.z*vec2f(.71,-.43);
    let coat=alpsGrain(st,vec2f(.09,.761));
    let warp=tex(st*vec2f(2.33,.183)+vec2f(.137,.331));
    let mist=pow(sat(.71*warp.r+.293*warp.b),2.);
    let tone=mix(vec3f(.178,.341,.516),vec3f(.477,.664,.811),sat(.628+.372*n.y));
    let skyLit=pow(sat(dot(normalize(vec3f(.63,.48,.447)),n)),2.);
    a*=.984+.091*coat.r-.072*(mist-.531);
    r=clamp(r+.098*coat.b+.041*(mist-.286),.129,.741);
    if(tag==156.){
       let y=uv.x;
       let u=uv.y;
       let edge=1.-smoothstep(.064,.071,u);
       let guard=alpsLine(y-74.21,2.52)+smoothstep(80.89,81.11,y);
       a=mix(a,vec3f(.816,.076,.031),guard);
       a=mix(a,a*vec3f(.771,.794,.846),edge*smoothstep(8.,17.,y));
       let bond=alpsLine(y-4.392,.023)+alpsLine(y-9.17,.017)+alpsLine(y-31.11,.021);
       let tape=alpsLine(u-.068,.0027)*smoothstep(9.,19.,y);
       let seal=alpsLine(y-3.719,.044);
       let seam=alpsLine(y-4.14,.011);
       let shadowFold=1.-smoothstep(3.54,4.087,y);
       a*=1.-.307*bond-.241*tape-.338*seal-.591*seam-.25*shadowFold;
       let ports=vec2f((fract(4.*u+.5)-.5)*.57,y-4.084);
       let pin=alpsLine(length(ports),.017);
       a*=1.-.61*pin;
       let forward=pow(sat(dot(-v,sun)),9.);
       radiance+=.039*a*c.key.rgb*forward*smoothstep(14.,42.,y);
    }else if(tag==157.&&prm.x==1.){
       let h=q.y;
       let beta=atan2(q.x,-q.z);
       let radius=length(q.xz);
       let panelAngle=fract(.5+3.*beta/TAU)-.5;
       let center=panelAngle*TAU/3.;
       let cut=(.5-abs(panelAngle))*radius*(TAU/3.);
       let ringD=h-2.147;
       let joint=alpsLine(cut,.0094);
       let belt=alpsLine(ringD,.0091);
       let line=alpsLine(ringD-.061,.013);
       let level=radius*cos(center);
       let root=1.-smoothstep(2.714,3.04,level);
       let seal=alpsLine(abs(level-2.687),.0117);
       let sunken=alpsLine(cut,.042);
       let arc=alpsLine(h+1.236,.0141);
       let scuffs=1.-smoothstep(.0,.194,cut);
       ao*=mix(.49,1.,root);
       a*=max(.134,1.-.81*joint-.701*belt-.169*line-.571*arc-.47*seal-.097*sunken-.26*mist*scuffs);
       let bolt=vec2f(cut-.116,(fract(.5+h*2.347)-.5)/2.347);
       let fasten=alpsLine(length(bolt),.0154)*smoothstep(1.11,1.371,radius);
       a*=1.-fasten*.627;
       m+=fasten*.41;
       let mark=alpsLine(h-2.064,.017);
       n=normalize(n+vec3f(.141,.011,-.081)*(.581*sunken-joint)-vec3f(.03,.07,-.147)*belt);
       r+=.21*fasten-.061*mark;
    }else if(tag==157.&&prm.x==2.){
       let p0=alpsLine(fract(q.z*6.+.5)-.5,.0044);
       let p1=alpsLine(q.y+.112,.0021);
       let frame=1.-smoothstep(.361,.499,max(abs(q.y),abs(q.x)));
       a*=1.-(.571*p0+.353*p1)*(.337+.663*frame);
    }else if(tag==158.){
       let transfer=prm.x>.5;
       let xz=p.xz-vec2f(431.,459.)*round(p.xz/vec2f(431.,459.));
       let phi=atan2(xz.x,xz.y);
       let marks=tex(vec2f(phi*4.,p.y*.037));
       let patina=tex(vec2f(phi*9.471,p.y*.16));
       let streak=.574*marks.r+.426*patina.r;
       if(transfer){
          let boundary=p.y+.571*(patina.g-.5)+.673*(marks.g-.45);
          let salt=1.-smoothstep(-.491,2.137,boundary);
          a=mix(a,vec3f(.041,.032,.018),salt);
          a*=1.-.632*streak*streak;
          r-=.189*salt;
       }else{
          let y=fract(p.y/3.91+.5)-.5;
          a*=1.-.207*alpsLine(y,.0071)-.087*streak*streak;
          let tower=1.-smoothstep(118.,131.,p.y);
          ao*=.793+.207*tower;
       }
    }
    let bounce=tone*(.371+.473*skyLit);
    radiance+=bounce*ao*a*(1.-m);
 }
 if(tag==159.){
    let pulse=fract(.81*(c.eye.w-35.11));
    emission=.43+24.*smoothstep(.48,.514,pulse)*(1.-smoothstep(.613,.681,pulse));
 }
