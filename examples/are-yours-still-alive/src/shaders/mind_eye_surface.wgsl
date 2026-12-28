// The corneal dome is actual geometry. Refract the view ray at its outer
// surface and intersect the pigmented stroma behind it. The pupil looks
// deeper than the iris, with its own rotation and parallax.
fn mindCornealNormal(x:vec3f)->vec3f{
    let b=smoothstep(.401,.549,length(x.xy));
    return normalize(mix(normalize(x-vec3f(.0,.0,.429)),normalize(x),b));
}

fn mindOcularSky(x:vec3f)->vec3f{
    let amber=vec3f(1.,.51,.161);
    let ice=vec3f(.351,.691,1.);
    let pearl=vec3f(.751,.864,1.);
    let key=spin(-.483)*(x.xy-vec2f(-.514,.512));
    let rect=pow(abs(key)/vec2f(.173,.109),vec2f(4.));
    let lamp=exp(-rect.x-rect.y);
    let shutter=.42+.58*smoothstep(-.927,-.61,cos(71.*key.x-3.1*key.y));
    let glow=exp(-s2(length(key)*4.1));
    let edge=exp(-s2((x.x-.862)*26.)-s2((x.y-.117)*3.41));
    let longbox=exp(-s2((x.y+.751)*27.)-s2((x.x-.274)*2.1));
    let iris=exp(-s2((length(x.xy-vec2f(-.016,.134))-.832)*143.));
    let angle=atan2(x.y,x.x+.00001);
    let ribs=smoothstep(.261,.93,sin(49.*angle));
    let room=mix(amber,ice,smoothstep(-.31,.41,x.x));
    let ring=room*iris*(.719+2.613*ribs);
    if(c.fx.w==656.){
        // The studio light is gone. The star beyond the visor crosses
        // the opposite side of the glass to the projected woman.
        let sun=normalize(vec3f(-.836,.223,.521));
        let delta=x-sun;
        let disk=exp(-dot(delta,delta)/.00471);
        let r=length(delta);
        let glint=exp(-68.*abs(delta.y)-4.31*r)+.61*exp(-71.*abs(delta.x)-8.14*r);
        let corona=exp(-5.4*r);
        let daylight=mix(amber,pearl,.39)*disk*97.;
        let glow=amber*(corona*21.+glint*37.);
        return daylight+glow+ice*longbox*4.74+ring*.547;
    }
    let flare=ice*edge*23.4+amber*longbox*11.41;
    let vault=pearl*lamp*shutter*41.+ice*glow*4.4;
    if(c.fx.w==706.){
        // The last thing the unlinked pilot sees is the sunlit arc of
        // Earth, already reflected in his eye before we cut to orbit.
        let signal=smoothstep(89.656,90.434,c.eye.w);
        let filament=spin(.137)*x.xy-vec2f(-.168,.171);
        let glowF=exp(-dot(filament,filament)*13.);
        let core=exp(-s2(21.*length(filament)));
        let aperture=spin(.21)*(x.xy-vec2f(-.287,.127));
        let reflective=exp(-s2(aperture.x*9.)-s2(aperture.y*18.));
        let arc=x.y+.361+.163*s2(x.x-.171);
        let horizon=exp(-s2(arc*23.))+.317*exp(-s2(arc*8.));
        let dusk=smoothstep(-.341,.49,x.x);
        let rim=mix(ice,amber,dusk)*horizon;
        let shore=exp(-s2(7.43*(arc+.171)));
        let light=textureSampleLevel(field,smoothRep,x.xy*.91,.0);
        let second=shore*pow(light.r,5.67);
        let glint=pearl*(36.*core+34.*reflective)+ice*3.47*glowF+rim*7.31+amber*39.17*second;
        return (.36*ring+.13*flare+.21*vault+glint*signal)*smoothstep(-.57,.14,x.z);
    }
    return (ring+flare+vault)*smoothstep(-.57,.14,x.z);
}

fn mindOcularGalaxy(st:vec2f,t:f32)->vec3f{
    let x=spin(.341*t-23.4)*st*vec2f(1.,1.264);
    let r=length(x);
    let theta=atan2(x.y,x.x+.0000001);
    let phase=theta-2.67*log(r+.129)+.37;
    let unwind=spin(-2.51*log(r+.112))*x;
    let cloudbank=textureSampleLevel(field,smoothRep,.311*unwind+.264,.0);
    let gas=textureSampleLevel(field,smoothRep,.48*unwind+.31*cloudbank.rb,.0);
    let filaments=textureSampleLevel(field,smoothRep,1.31*unwind+.19,.0);
    let lane=sin(2.*phase+(cloudbank.r-.5)*1.413+(gas.r-.5)*.371);
    let bright=pow(.5+.5*lane,2.1);
    let density=.361*cloudbank.b+.56*gas.r+.249*filaments.g;
    let rim=pow(sat(.47+lane*.61),4.);
    let dust=smoothstep(.176,.671,density)*(.39+.61*filaments.b);
    let key=vec3f(1.,.556,.237);
    let silver=vec3f(.423,.741,1.);
    let deep=vec3f(.024,.211,.671);
    let light=mix(key,silver,smoothstep(.163,.714,r+.284*(cloudbank.r-.5)));
    let alpha=length(fwidth(st));
    let stars=mindStars(17.91*unwind,t,alpha*7.9);
    let motes=mindStars(51.31*unwind,t*.831,alpha*18.6);
    let haze=exp(-s2(r*1.67));
    let centre=key*.711*exp(-s2(7.43*r))+vec3f(1.,.864,.581)*2.56*exp(-s2(21.3*r));
    let arm=light*(.21+1.79*rim)*dust*haze;
    let fieldLight=(.371*stars+.16*motes)*(.113+bright*dust*1.36);
    let clouds=deep*gas.b*(.073+.471*bright)*haze;
    return centre+arm+fieldLight+clouds;
}

fn mindIris(st:vec2f,dive:vec2f,t:f32,power:f32)->vec3f{
    let radius=length(st);
    let angle=atan2(st.y,st.x+.000001);
    let polar=vec2f(.5+angle/TAU,radius);
    let pupil=select(.391-.044*power+.014*sin(t*1.627),
                     .53-.114*smoothstep(89.887,90.629,t),c.fx.w==706.);
    let u=sat((radius-pupil)/(1.-pupil));
    let warp=textureSampleLevel(field,smoothRep,vec2f(polar.x,polar.y*.093),.0);
    let tissue=textureSampleLevel(field,smoothRep,.276*st+.341,.0);
    let axial=.0046*sin(31.*angle+2.236*radius)+.026*(tissue.r-.5);
    let band=vec2f(polar.x+axial*(.83-u),radius*.037);
    let fibres=textureSampleLevel(field,smoothRep,band,.0);
    let fibre0=textureSampleLevel(field,smoothRep,band*vec2f(3.,1.41),.0);
    let fibre1=textureSampleLevel(field,smoothRep,band*vec2f(2.,.61)+vec2f(.171,.864),.0);
    let radial=warp.b*.29+.319*fibres.g+.147*fibre0.g+.251*fibre1.r;
    let pigment=smoothstep(.213,.796,radial);
    let vessel=smoothstep(.441,.76,fibres.r*.384+fibre1.b*.19+.426*fibre0.g);
    let lacuna=1.-smoothstep(.107,.463,.494*warp.b+.506*tissue.r);
    let border=u-.39+.157*(warp.r-.5)+.18*(tissue.r-.5);
    let ridge=exp(-s2(border*17.));
    let arc=smoothstep(.314,.616,u)*pow(.51+.49*sin(radius*177.+11.*tissue.r),4.);
    let yellow=vec3f(1.,.492,.111);
    let azure=vec3f(.037,.493,1.);
    let lightBlue=vec3f(.261,.739,1.);
    let cold=smoothstep(-.19,.347,border+.28*(fibre1.r-.5)+.093*sin(7.*angle));
    let gold=mix(vec3f(.426,.169,.041),yellow,power);
    let pool=mix(vec3f(.056,.136,.173),mix(azure,lightBlue,tissue.r),power);
    var hue=mix(gold,pool,cold);
    if(c.fx.w==656.){
        let copper=vec3f(1.,.317,.039);
        let honey=vec3f(1.,.692,.263);
        let warmth=mix(copper,honey,tissue.g);
        let glacial=mix(warmth,pool,smoothstep(.71,.967,u)*.73);
        hue=mix(mix(honey,yellow,.29),glacial,cold);
    }
    let flecks=smoothstep(.671,.891,fibre1.g*.271+fibre0.g*.497+tissue.g*.232);
    let fibreLight=(.019+.547*pigment*pigment+.516*vessel+.196*ridge)*(.69+.467*warp.r);
    let scattering=(1.-.691*lacuna)*(1.-.27*arc)*(.261+.739*power);
    let flare=exp(-s2((fract(.17*t+u*.36+.041*warp.g)-.5)*12.));
    let luminous=(.073+.527*power)*vessel*(1.+2.71*flare);
    let limbus=(1.-smoothstep(.713,1.012,radius))*smoothstep(-.01,.113,u);
    let iris=(hue*(fibreLight+luminous)+yellow*flecks*2.813)*scattering*limbus;
    let tip=exp(-s2((radius-pupil-.057)*71.))*(.047+.611*vessel)*power;
    let fog=vec3f(.004,.008,.013)*(1.-smoothstep(.91,1.,radius));
    let base=mix(iris+tip*yellow,fog,.017);
    // In the final approach both pupils open directly on the same
    // volume seen through the visor and beyond the eye. Leave the dark
    // aperture for that ray to be integrated once by voyagePupilRay.
    if(c.fx.w==656.){return base+fog;}
    let celestial=mindOcularGalaxy(dive/pupil,t)*power;
    let fill=1.-smoothstep(pupil-.014,pupil+.009,radius);
    return base+fog+celestial*fill;
}

fn mindRetina(q:vec3f,v:vec3f,t:f32,power:f32)->vec3f{
    let normal=mindCornealNormal(q);
    let water=refract(-v,normal,.7485);
    let depth=max(.17,-water.z);
    let st=(q.xy+water.xy*((q.z-.808)/depth))/.483;
    let inner=st+water.xy*.074/depth;
    let iris=mindIris(st,inner,t,power);
    let rho=length(q.xy);
    let vis=sat(c.aux[5].z);
    let yaw=-.164*(1.-vis)+.044*sin(2.42*PI*vis)*(1.-vis);
    let pitch=.054+.036*(1.-vis)-.031*sin(PI*vis);
    let zyx=spin(-yaw)*q.xz;
    let rotated=spin(pitch)*vec2f(q.y,zyx.y);
    let xx=zyx.x;
    let yy=rotated.x;
    let listening=c.fx.w==706.;
    let lid=select(.307,.217,listening)-.361*s2(xx-.113)-yy;
    let crease=.51-.219*s2(xx-.173)+.021*cos(5.97*xx);
    let apron=crease+yy;
    let visible=smoothstep(-.037,.241,lid)*smoothstep(-.061,.193,apron);
    let shade=smoothstep(-.161,.33,lid);
    let age=textureSampleLevel(field,smoothRep,q.xy*.171+.343,.0);
    let white=vec3f(.461,.386,.333)*(.511+.501*age.r);
    let capillary=textureSampleLevel(field,smoothRep,q.xy*vec2f(.233,.414)+.041*age.rb,.0);
    let branch=smoothstep(.563,.897,abs(xx));
    let thread=sin(28.7*yy+13.671*xx+2.17*age.r+.647*capillary.b);
    let vessel=exp(-s2(23.7*capillary.a))*smoothstep(.497,.803,rho)
              +branch*pow(.5+.5*thread,23.1)*pow(age.b,2.1);
    let caruncle=smoothstep(.67,.931,-xx);
    let blush=.783*caruncle+.54*vessel+.316*(1.-visible)+.133*age.b;
    let occlusion=select(1.,.869-.191*smoothstep(.12,.87,xx),listening);
    let sclera=occlusion*mix(white,vec3f(.263,.074,.047),sat(blush))*(.147+.483*shade);
    let rim=smoothstep(.424,.517,rho)*(.191+.537*smoothstep(.517,.576,rho));
    let sel=smoothstep(.964,1.137,length(st));
    let eye=mix(iris,sclera*rim,sel);
    let mirror=select(normal,normalize(q-vec3f(.0,.0,.407)),listening);
    let reflection=mindOcularSky(reflect(-v,mirror))*select(1.,1.-smoothstep(.497,.659,rho),listening);
    let fres=.024+.167*p5(1.-sat(dot(v,normal)));
    let coat=reflection*fres;
    let edge=apron-.017+.011*(age.b-.5);
    let margin=exp(-s2(176.1*edge))+.19*exp(-s2(72.11*edge));
    let tear=pow(age.r,3.41)+.136*age.g;
    let wet=vec3f(.587,.762,.931)*1.14*margin*tear*(.65+.35*cos(17.37*xx+.44*t));
    return eye*(.376+.624*visible)+coat*(.481+.519*visible)+select(wet,.67*wet,listening);
}

// BODY
 if(tag==795.){
    var st=q.xy+q.z*vec2f(-.271,.191);
    if(c.fx.w==706.){
        st=vec2f(atan2(q.x+2.74,q.z+5.)*7.83,q.y-.19*q.z);
    }
    let tone=textureSampleLevel(field,smoothRep,.089*st,.0);
    let grains=textureSampleLevel(field,smoothRep,.84*st,.0);
    let pores=textureSampleLevel(field,smoothRep,.16*st,.0);
    let pit=smoothstep(.653,.963,pores.g);
    let x=uv.y;
    let y=q.y;
    let cheek=exp(-s2((y+1.93)*.73)-s2((x-.27)*.73));
    let corner=exp(-s2((x+.917)*6.41)-s2((y+.171)*5.31));
    let lid=exp(-s2(uv.x*4.51));
    let lower=exp(-s2((y+.763)*3.246)-s2(.91*x));
    let brow=exp(-s2((y-1.312)*4.41)-s2(.714*x));
    let edge=exp(-s2(uv.x*23.3));
    let line=y+.83-.174*s2(x-.271)+.079*(tone.b-.5);
    let fold=(.147+.153*pores.r)*exp(-s2(52.6*line))*lower;
    let flush=.161*cheek+.316*lid+.667*corner+.123*lower+.137*(tone.r-.5);
    let skin=vec3f(.376,.169,.094)*(1.-.243*pit+.251*(tone.b-.5)+.123*(grains.g-.5));
    a=mix(skin,vec3f(.41,.084,.067),flush);
    let direction=vec2f(st.x,.973*st.y-.144*st.x);
    let fold0=textureSampleLevel(field,smoothRep,.039*direction*vec2f(1.,2.7),.0);
    let fold1=textureSampleLevel(field,smoothRep,.096*direction*vec2f(1.,.47),.0);
    let poreField=textureSampleLevel(field,smoothRep,.211*direction+.011*fold0.rb,.0);
    let rough=poreField.rgb-.5;
    let darkPit=smoothstep(.59,.893,rough.g+.475);
    let wink=.017*(tone.r-.5)+.011*(fold1.b-.5);
    let bag=exp(-s2((line+.063+wink)*87.))+.67*exp(-s2((line+.21+wink)*131.));
    let crease=(.067+.271*pores.b)*bag*lower;
    let flank=smoothstep(.613,1.39,x)*exp(-s2((y+.279)*1.147));
    let furrow=sin(37.*y+3.41*x+11.17*x*y+5.71*fold0.r);
    let crinkle=pow(sat(.69+.31*furrow),3.)*flank;
    let frost=pow(sat(1.-uv.x*9.),1.56);
    let root=(.271+.211*fold0.b)*exp(-s2((uv.x-.057)*16.71));
    let stain=1.-.377*darkPit-.181*crinkle-.114*(fold1.r-.5);
    a*=stain*(1.-.373*brow-fold-.187*edge-crease-root);
    let detail=.23*(pores.rgb-.5)+.071*(grains.gbr-.5)+.216*rough+.081*(fold1.rgb-.5);
    n=normalize(n+detail*(1.-.73*edge));
    r=mix(.453+.241*(tone.b-.5),.136,sat(edge+.613*corner+.163*frost));
    let grazing=pow(1.-sat(dot(n,v)),2.73);
    let blood=vec3f(1.,.174,.037)*(.024*lid+.076*edge+.029*grazing);
    radiance+=blood+skin*(.039+.061*tone.r);
    let power=select(.0,c.aux[5].y,c.aux[5].x==7627.);
    let age=smoothstep(.0,.631,power);
    let signal=mindConstellation(q*.0217,n,c.eye.w,power)*age;
    let reveal=smoothstep(.41,2.343,length(vec2f(x,y+.13)));
    radiance+=signal*(.146+.937*reveal)*(.81+.44*grazing);
 }
 if(tag==797.){
    let eyebrow=prm.x==1.;
    let hair=normalize(s.n);
    let shade=abs(dot(hair,normalize(v+c.sun.xyz)));
    let peak=exp(-s2(shade*4.11));
    let tip=.036+.973*smoothstep(.271,.961,uv.x);
    let cuticle=mix(vec3f(.023,.011,.006),vec3f(.137,.069,.031),uv.y);
    let silver=vec3f(.321,.411,.576)*(.016+.217*peak);
    a=cuticle*(.333+.436*tip)*select(.817,1.,eyebrow);
    radiance+=silver*tip*(.274+.71*uv.y);
    if(prm.x==2.){
        a=vec3f(.29,.133,.067)*(.64+.681*uv.y);
        radiance+=vec3f(1.,.676,.414)*(.083+peak*.461)*tip;
    }
    n=normalize(v+.089*hair);
    r=.73;m=.39;
 }
 if(tag==796.){
    let basis0=mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz);
    let localView=normalize(transpose(basis0)*v);
    let power=select(.0,c.aux[5].y,c.aux[5].x==7627.);
    radiance+=mindRetina(q,localView,c.eye.w,power);
    if(c.fx.w==705.&&c.eye.w>117.114){
        let enter=smoothstep(117.114,117.44,c.eye.w);
        let st=(s.clip.xy-.5*c.resolution.xy)/c.resolution.y;
        let nebula=mindOcularGalaxy(st*vec2f(1.,-1.),c.eye.w);
        radiance=mix(radiance,nebula,enter);
    }
    a=vec3f(.0);m=.981;r=.93;
 }
 if(tag==798.){
    let basis0=mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz);
    let height=max(1.e-7,length(ob.m[0].xyz));
    let localView=normalize(transpose(basis0)*v);
    let eyeDistance=distance(c.eye.xyz,ob.m[3].xyz)/height;
    let lens=transpose(basis0)*(p-ob.m[3].xyz)/s2(height);
    let power=select(.0,c.aux[5].y,c.aux[5].x==7627.);
    let dome=vec3f(lens.xy,.429+sqrt(max(.0,.4356-dot(lens.xy,lens.xy))));
    let eye=mindRetina(dome,localView,c.eye.w,power);
    let projected=smoothstep(.317,.831,power)*smoothstep(1.311,1.891,eyeDistance);
    let life=select(projected,c.aux[4].x,c.fx.w==706.);
    let edge=1.-smoothstep(.279,.427,length(lens.xy));
    let facing=dot(s.n,normalize(ob.m[2].xyz));
    let soft=smoothstep(-.171,.036,facing);
    let contour=pow(1.-sat(facing),2.71);
    let diffuse=sat(dot(s.n,normalize(-.371*ob.m[0].xyz+.517*ob.m[1].xyz+.113*ob.m[2].xyz)));
    let layer=prm.x;
    let seed=select(uv.y,fract(uv.y*174381.1),layer==1.);
    let flicker=.763+.361*cos(c.eye.w*(1.17+seed)+25.41*seed);
    let sculpt=(.114+.416*diffuse+1.93*contour)*soft*ao;
    var ink=mix(vec3f(.114,.547,1.),vec3f(.74,.936,1.),sat(.111+.486*diffuse+.423*contour));
    var strength=sculpt*(.447+.43*seed)*2.731;
    if(layer==1.){
        strength=sculpt*(.461+2.71*pow(seed,7.61))*flicker*2.7;
    }
    if(layer==2.){
        ink=select(vec3f(1.,.817,.497),vec3f(.611,.906,1.),c.fx.w==706.);
        strength=sin(PI*uv.x)*(.951+1.47*seed);
    }
    if(layer==5.){
        ink=vec3f(.714,.914,1.);
        strength=sin(PI*uv.x)*(.423+.81*seed);
    }
    if(layer==3.||layer==4.){
        let sweep=exp(-s2((fract(1.43*uv.x-.327*c.eye.w+.131*seed)-.5)*38.));
        strength=sin(PI*uv.x)*(.317+1.13*seed)*(.246*flicker+sweep*1.57);
    }
    let mixL=life*edge;
    radiance+=eye*(1.-.361*mixL)+ink*strength*mixL;
    if(c.fx.w==705.&&c.eye.w>117.114){
        let enter=smoothstep(117.114,117.44,c.eye.w);
        let st=(s.clip.xy-.5*c.resolution.xy)/c.resolution.y;
        let nebula=mindOcularGalaxy(st*vec2f(1.,-1.),c.eye.w);
        radiance=mix(radiance,nebula,enter);
    }
    a=vec3f(.0);m=.981;r=.93;
 }
