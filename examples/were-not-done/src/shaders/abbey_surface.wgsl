// Ashlar joints are laid in world space so the bond survives repeated bays.
fn abbeyMasonry(worldPos:vec3f,norm:vec3f,scale:vec2f)->vec3f{
    let side=select(worldPos.x,worldPos.z,abs(norm.x)>abs(norm.z));
    let up=select(worldPos.y,worldPos.z,abs(norm.y)>.82);
    let st=vec2f(side,up)/scale;
    let row=floor(st.y);
    let course=st.x+.5*fract(row*.5)*2.+.081*h2(vec2f(.0,row));
    let corner=vec2f(course,st.y);
    let seam=abs(fract(corner+.5)-.5);
    let width=max(vec2f(.0001),fwidth(corner));
    let edge=vec2f(1.)-smoothstep(vec2f(.002,.003)-width*.5,vec2f(.009,.028)+width*.5,seam);
    let light=h2(floor(corner))-.5;
    let mip=1.-smoothstep(.087,.546,max(width.x,width.y));
    return vec3f(max(edge.x,edge.y)*mip,light*mip,mip);
}
// BODY
 if(tag==160.){
    // Lamp groups behind hand-cut opal panes, glimpsed as they dim in sequence.
    let st=vec2f(q.x,-q.z);
    let l=length(st);
    let angle=atan2(st.x,st.y)/TAU;
    let arc=floor(angle*60.+.5);
    let ring=step(.55,l)+step(.752,l)+step(.817,l)+step(.913,l);
    let cell=h2(vec2f(arc,ring));
    let ridge=tex(st*4.169+.43);
    let fineGlass=textile(st*2.013,10);
    let spun=tex(st*1.336+.17*ridge.xy);
    let arcX=sin(TAU*angle*12.+.144*spun.b);
    let lamplight=.986+.11*sin(16.7*l+.313*arcX)+.061*arcX;
    let lamp=c.aux[0].x;
    let glow=lamp*lamplight;
    let ash=1.-.157*smoothstep(.789,1.,l)+.083*(cell-.5);
    let stress=1.-.22*exp(-s2((l-.77)/.017))-.138*exp(-s2((l-.571)/.014));
    let material=clamp(ash*stress*(1.+.118*(spun.r-.5)+.113*(ridge.g-.5)+fineGlass.b*.271),.517,1.167);
    n=normalize(n+basis*vec3f(.013*fineGlass.x,.0,.013*fineGlass.y));
    r=.451+.131*ridge.b;
    m=.016;
    a=mix(vec3f(.281,.297,.309),vec3f(.704,.643,.506),lamp)*material;
    radiance+=vec3f(1.464,1.213,.859)*glow*material;
    ao*=.921;
 }
 if(tag==161.||tag==162.){
    // Dark naval enamel and rubbed leaf use a common bronze substrate.
    let gilded=tag==162.;
    let etch=survey(spatial*1.835,s.n,basis,10);
    let soft=survey(spatial*.327+vec3f(.74,.03,.69),s.n,basis,14);
    let soot=tex(p.xy*.483+p.z*vec2f(.543,.247));
    let oxide=.341*soft.z+etch.z*.36+.477*(soot.b-.5);
    let age=smoothstep(.031,.297,oxide);
    let dirt=clamp(1.02+.612*soft.z+.597*etch.z-.227*age,.49,1.47);
    a*=dirt;
    if(gilded){
        a=mix(a,vec3f(.111,.078,.033),age*.372);
        a+=vec3f(.014,.007,.002)*(1.-age);
    }
    n=normalize(n+etch.d*select(.095,.167,gilded)+soft.d*.144);
    r=clamp(r+.139*etch.g+.197*soft.g+.18*age,.174,.743);
    m=clamp(m-.17*age,.126,.936);
 }
 if(tag==163.){
    let face=abbeyMasonry(p,n,vec2f(1.192,.469));
    let grain=survey(spatial*.581,s.n,basis,4);
    let polish=survey(spatial*2.793+vec3f(.819,.144,.51),s.n,basis,13);
    let smoke=tex(p.xz*.052+p.y*vec2f(.0081,.0112));
    let drip=tex(vec2f((p.x+p.z)*.393,p.y*.064)+.041*smoke.rb);
    let acid=1.-smoothstep(.224,.731,.427*smoke.g+.54*drip.r+.13*grain.z);
    let cut=face.x*(1.-prm.y);
    let hue=clamp(.992+face.y*.183+.153*drip.r+grain.z*.831+.346*polish.z-.341*acid-.279*cut,.337,1.36);
    a*=hue;
    n=normalize(n+grain.d*.261+polish.d*.173);
    r=clamp(.752+grain.g*.21+.21*polish.g-.119*acid,.48,.943);
    ao*=1.-.227*cut;
    m=.019;
 }
 if(tag==165.){
    let seam=survey(spatial*.397,s.n,basis,14);
    let scale=survey(spatial*.927+vec3f(.257,.471,.116),s.n,basis,10);
    let water=tex(vec2f((p.x+p.z)*.326,p.y*.074)+seam.z*.1);
    let patina=seam.z*.574+scale.z*.341+.416*(water.r-.5);
    let oxidation=smoothstep(.049,.278,patina);
    a=mix(a,vec3f(.039,.099,.098),oxidation*.551);
    a*=clamp(.897+patina*.817+.109*water.b,.474,1.39);
    n=normalize(n+.256*seam.d+.17*scale.d);
    r=clamp(.473+.21*scale.g+.136*oxidation,.269,.834);
    m*=1.-.39*oxidation;
 }

 if(tag==167.){
    let face=abbeyMasonry(p,n,vec2f(.419,.286));
    let inside=survey(spatial*.551,s.n,basis,10);
    let atmo=survey(spatial*1.164+vec3f(.161,.255,.026),s.n,basis,14);
    let condense=tex(vec2f(.414*(p.x+p.z),.067*p.y));
    let wear=clamp(.923+.526*inside.z+.497*atmo.z+.577*face.y-.32*face.x+.266*(condense.g-.47),.39,1.31);
    a*=wear;
    if(c.fx.w==162. && p.y>65.2 && p.y<86.3 && length(p.xz)<18.679){
        // Lead sheets laid between the 32 ribs. The courses bunch near
        // the crown, whereas all the vertical joints converge radially.
        let theta=atan2(p.x,p.z)/TAU;
        let y=asin(clamp((p.y-65.308)/21.654,-.999,.999));
        let patternUV=vec2f(96.*theta,15.*y);
        let metalShade=h2(floor(patternUV));
        let seam=abs(fract(patternUV+.5)-.5);
        let dx=min(vec2f(.32),.43*fwidth(patternUV));
        let gaps=(vec2f(1.)-smoothstep(vec2f(.004)-dx,vec2f(.016)+dx,seam));
        a*=.917+.19*metalShade-.17*max(gaps.x,gaps.y);
        a*=1.+.037*(metalShade-.5);
    }
    n=normalize(n+.17*inside.d+.093*atmo.d);
    r=.447+.244*inside.g+.097*face.x+.064*(condense.g-.42);
    m=.447;
    if(prm.x>.5){m=.051;r=.782+.126*inside.g;a*=.72;}
 }
 if(tag==164.){
    let br=abbeyMasonry(p,n,vec2f(.24,.081));
    let moss=tex(p.xy*.056+vec2f(.073,.017)*p.z);
    let wall=tex(vec2f(.601*(p.x+p.z),.082*p.y)+.11*moss.rg);
    a*=clamp(.78+.477*br.y+.611*(moss.g-.268)+.27*(wall.b-.391)+.167*br.x,.43,1.38);
    r=.782+.206*(wall.r-.5);
    if(prm.y>.5 && abs(n.y)<.51){
        let paneWidth=select(q.x,q.z,abs(q.x)>.49987);
        let count=select(prm.x,4.,abs(q.x)>.49987);
        let grid=vec2f(paneWidth+.5,q.y+.5)*vec2f(count,prm.y);
        let uvp=abs(fract(grid)-.5);
        let dv=clamp(fwidth(grid)*.42,vec2f(.007),vec2f(.153));
        let ext=vec2f(.272,.303);
        let pane=vec2f(1.)-smoothstep(ext-dv,ext+dv,uvp);
        let eq=vec2f(1.)-smoothstep(ext+.067-dv,ext+.067+dv,uvp);
        let rand1=h2(floor(grid)+ob.m[3].xz);
        let spandrel=smoothstep(.417-dv.y,.417+dv.y,uvp.y);
        a*=1.+.39*eq.x*eq.y-.11*spandrel;
        let glass=pane.x*pane.y;
        let dark=vec3f(.0093,.0129,.023)*(.53+.648*rand1);
        a=mix(a,dark,glass);
        r=mix(r,.241+.077*rand1,glass);
        m+=.19*glass;
        let weak=smoothstep(.988,1.,rand1);
        radiance+=vec3f(.054,.017,.007)*weak*glass;
    }
 }
 if(tag==166.){
    let haze=tex(p.xy*.241+vec2f(p.z*.211,.073*p.z));
    let satin=tex(p.zy*.71+vec2f(p.x*.62,.417*p.x));
    let streak=tex(vec2f((p.x+p.z)*2.12,p.y*.271)+.079*haze.rb);
    n=normalize(n+(vec3f(haze.x-.5,.2*satin.g-.1,streak.g-.5))*.157);
    r=.201+.119*satin.r+.034*streak.g;
    m=.244;
    a*=.743+.187*streak.g+.311*haze.b;
 }
 if(tag==168.){
    let phase=c.eye.w;
    let windUV=p.xz*mat2x2f(vec2f(.021,.069),vec2f(.049,-.041));
    let motion=phase*vec2f(.097,-.061);
    let flow=tex(windUV*.268-.061*motion);
    let pulse=tex(windUV-.33*motion+.064*flow.gb);
    let undertow=tex(windUV*2.347+motion.yx+.079*pulse.bg);
    let chip=tex(windUV*4.273-motion*1.711+.077*undertow.br);
    let fineWave=.707*pulse.gr+.532*undertow.rb+.319*chip.gr-.779;
    n=normalize(n+vec3f(fineWave.x,.0,fineWave.y)*(.357+.36*flow.r));
    let facing=1.-sat(dot(v,n));
    let fres=.051+.767*p5(facing);
    a=mix(vec3f(.004,.012,.017),vec3f(.017,.046,.078),fres);
    r=.127+.151*undertow.g;
    m=.069;
    // Broken light from a bank of smoke above the reflected skyline.
    let toSky=reflect(-v,n);
    let flicker=.88+.093*sin(12.37*phase);
    for(var i=1;i<=4;i++){
        let hearth=c.aux[i];
        let ahead=normalize(hearth.xyz+vec3f(9.,37.,.0)-p);
        let stretch=vec3f(1.,.616,1.)*(ahead-toSky);
        let glare=exp(-19.*dot(stretch,stretch));
        let flash=exp(-2.87*max(.0,hearth.w));
        radiance+=vec3f(.516,.121,.043)*(.196+.681*flash)*glare*fres*flicker*smoothstep(-.017,.09,hearth.w);
    }
    radiance+=vec3f(.029,.049,.093)*fres;
 }
 if(tag==169.){
    let rain=survey(p*.354,s.n,basis,11);
    let stones=survey(p*1.711+vec3f(.614,.22,.79),s.n,basis,13);
    let drainage=tex(p.xz*.052);
    let patchy=tex(p.xz*vec2f(.221,.063)+.11*drainage.rg);
    let pools=smoothstep(.363,.767,.46*drainage.g+.43*patchy.r+.103*rain.z);
    let track=1.-smoothstep(.043,.218,abs(abs(p.x-37.72)-3.36)-.031*rain.g);
    n=normalize(n+rain.d*.347+stones.d*.094);
    a*=.916+.61*rain.z+.262*stones.z-.284*pools-.125*track;
    r=clamp(.613+.16*rain.g-.34*pools-.067*track,.219,.821);
 }
