// The same light reaches shoulders, hats and the stones between people.
fn etoileProjection(st:vec2f)->vec4f{
    let k=round(atan2(st.x,st.y)*12./TAU);
    let turn=k*TAU/12.;
    let axis=vec2f(sin(turn),cos(turn));
    let offset=st-65.7*axis;
    let field=star(offset*vec2f(1.,-1.)/10.911);
    let delay=.211*abs(abs(k)-3.)+.133*fract(k*.5+.5)+.0117*length(offset);
    let light=smoothstep(83.821+delay,84.137+delay,c.eye.w);
    let all=smoothstep(84.981,85.091,c.eye.w);
    let flash=exp(-4.37*max(.0,c.eye.w-85.12))*all;
    return vec4f(field,.779*light+.221*all+.571*flash,light,length(offset));
}
// BODY
 if(tag==275.){
    // Position around the ring is independent of the upright orientation
    // of each five-pointed star, including when looking at its reverse.
    let st=(uv-.5)*vec2f(1.,1.5);
    let angle=round(atan2(st.x,st.y)*12./TAU)*TAU/12.;
    let field=star((st-vec2f(sin(angle),cos(angle))/3.)*18.);
    let width=max(.0001,fwidth(field));
    let gilt=smoothstep(-.433*width,.433*width,field);
    let fringe=1.-smoothstep(.007,.041+.51*width,abs(field));
    let hemWidth=min((.5-abs(st.x))*12.42,(.75-abs(st.y))*12.42);
    let turn=1.-smoothstep(.051,.057,hemWidth);
    let seam=1.-smoothstep(.003,.011,abs(hemWidth-.061));
    let thread=.5+.5*cos(TAU*dot(st,vec2f(517.,341.)));
    let linen=textile(st*2.917+vec2f(.0,.175),8);
    let yarn=textile(st*12.227+.31,9);
    let pigment=textile(st*.987-.11,15);
    let grain=clamp(.967+1.241*linen.z+.874*yarn.z+.493*pigment.z,.51,1.63);
    let threadNyquist=1.-smoothstep(.21,.571,max(fwidth(st.x),fwidth(st.y))*517.);
    let satin=thread*threadNyquist;
    let embroidery=fringe*(.251+.491*satin)+seam*(.51+.293*satin);
    let toned=grain*(1.+.14*satin-.171*turn+.246*embroidery);
    let warp=normalize(dpdx(p)*dpdy(uv.y)-dpdy(p)*dpdx(uv.y)+vec3f(1.e-9,.0,.0));
    n=normalize(n+vec3f(.331*linen.rg+.174*yarn.rg,.0)+warp*.067*satin);
    let glint=pow(1.-sat(dot(v,n)),2.41);
    let glimmer=.5+.5*sin(dot(n,normalize(vec3f(.531,.697,.483)))*6.8);
    let metal=vec3f(.987,.573,.067);
    a=mix(vec3f(.0031,.021,.167),metal,gilt)*toned;
    m=mix(.081,.481,gilt);
    r=clamp(.511+.167*linen.w+.119*yarn.w-.184*gilt+.041*turn,.291,.831);
    let rebound=sat(dot(n,normalize(vec3f(-.417,-.491,.81))));
    let back=vec3f(.017,.041,.137)*(.7+.9*glimmer);
    let pearly=pow(sat(dot(normalize(vec3f(-.771,.141,.597)),n)),3.31);
    radiance+=a*(.079+.14*rebound+.137*glimmer);
    radiance+=vec3f(.011,.026,.067)*grain*pearly*(1.-gilt);
    radiance+=back*glint*(.719+.373*grain);
    radiance+=gilt*metal*grain*(.397+.171*embroidery+.237*glimmer);
 }
 if(tag==270.||tag==271.||tag==272.){
    let plates=tag==270.;
    let figures=tag==272.;
    let horizontal=abs(n.y)>.71;
    let x=select(p.x,p.z,abs(n.x)>abs(n.z));
    let coord=vec2f(x,select(p.y,p.z,horizontal));
    let block=abbeyMasonry(p,n,vec2f(1.37,.596)*max(vec2f(.237),prm.xy));
    let veins=rock(p*.213+vec3f(.613,.349,.117),n,3);
    let mineral=rock(p*.671+vec3f(.331,.0,.177),n,1);
    let grain=rock(p*2.347,n,14);
    let crust=tex(coord*vec2f(.041,.114)+.161*veins.z);
    let streak=tex(coord*vec2f(.961,.103)+.021*crust.rg+.019*mineral.z);
    let rain=tex(coord*vec2f(2.117,.217)+.037*crust.gr+.061*streak.rb);
    let ledgeA=min(abs(p.y-6.02),abs(p.y-21.81));
    let ledgeB=min(abs(p.y-37.14),abs(p.y-47.16));
    let drip=exp(-.614*min(ledgeA,ledgeB))*(1.-abs(n.y));
    let base=1.-smoothstep(.0,2.973,p.y);
    let trace=.481*streak.r+.273*streak.g+.341*rain.b-.127*veins.z;
    let soot=1.-smoothstep(.176,.553,trace);
    let patina=drip*(.227+.753*soot)+base*(.427+.531*soot)+.413*soot;
    let joint=select(.0,block.x,plates);
    let stain=clamp(1.013+.547*veins.z+.416*mineral.z+.311*grain.z+.134*(crust.g-.52)
                      +select(.0,.196*block.y,plates),.521,1.561);
    let pigment=mix(vec3f(1.,.991,.948),vec3f(.514,.511,.542),sat(patina*.693));
    a*=stain*pigment*(1.-.267*joint);
    let bump=select(.264,.357,plates);
    n=normalize(n+bump*mineral.d+.17*veins.d+.167*grain.d);
    r=clamp(.731+.244*mineral.g+.116*grain.g-.09*patina,.417,.916);
    let mould=1.-smoothstep(-.191,.191,n.y);
    let reveal=select(.0,.097,plates)*joint;
    ao*=.993-.109*patina-.069*soot-reveal-.073*mould*drip;
    // The handheld shot dedicates two lamps to the people in front.
    // Carry the static crosslight on the upper vault through that cut.
    let warm=vec3f(.967,.639,.351);
    let lamp1=vec3f(-34.171,29.757,34.311)-p;
    let lamp2=vec3f(31.817,34.141,23.771)-p;
    let west=1091.*sat(dot(n,normalize(lamp1)))/(dot(lamp1,lamp1)+35.);
    let east=911.*sat(dot(n,normalize(lamp2)))/(dot(lamp2,lamp2)+29.);
    let breadth=smoothstep(7.,27.,p.y)+.411;
    let rim=vec3f(.141,.231,.517)*pow(sat(dot(n,normalize(vec3f(.331,.49,-.827)))),2.);
    radiance+=a*ao*(warm*.319*(west+east)*breadth*c.aux[1].y+.341*rim);
    if(figures){
        a*=mix(vec3f(.783,.699,.641),vec3f(1.1,1.07,1.),smoothstep(.133,.741,ao));
        ao=pow(max(.043,ao),.693);
        r=clamp(r-.067,.437,.917);
    }
 }
 if(tag==273.){
    let spec=survey(spatial*.391,s.n,basis,5);
    let verdigris=survey(spatial*.927+vec3f(.233,.117,.591),s.n,basis,4);
    let brown=smoothstep(.04,.319,.536*spec.z+.693*verdigris.z);
    a=mix(a,vec3f(.079,.071,.061),.467*brown);
    a*=clamp(.971+.837*spec.z+.547*verdigris.z,.547,1.343);
    n=normalize(n+.291*spec.d+.277*verdigris.d);
    r=clamp(r+.117*spec.g+.163*brown,.173,.814);
 }
 if(tag==276.){
    let st=p.xz;
    let dist=length(st);
    let angle=atan2(st.x,st.y);
    let curve=angle*dist;
    let ring=prm.x==0.;
    let outside=prm.x==6.||prm.x==7.;
    let lawn=prm.x==3.;
    let paved=prm.x==1.||prm.x==2.;
    let bands=select(vec2f(.191,.137),vec2f(.671,.537),paved);
    let around=select(st,vec2f(curve,dist),ring);
    let row=floor(around.y/bands.y);
    let phase=around.x+.5*bands.x*fract(row*.5)*2.;
    let uvp=vec2f(phase,around.y)/bands;
    let toEdge=abs(fract(uvp+.5)-.5);
    let fineWidth=max(vec2f(.001),fwidth(uvp));
    let contact=1.-smoothstep(.017-fineWidth*.53,.037+fineWidth*.53,toEdge);
    let skip=1.-smoothstep(.181,.587,max(fineWidth.x,fineWidth.y));
    let channel=max(contact.x,contact.y)*skip;
    let rain=rock(p*.397,n,11);
    let grain=rock(p*1.517+vec3f(.161,.0,.721),n,2);
    let sediment=tex(st*.091+.14*grain.z);
    let still=tex(st*.039+.177*sediment.rg);
    let pools=smoothstep(.367,.711,.647*sediment.g+.371*still.b+.103*rain.z);
    let tint=select(.0,h2(floor(uvp))-.5,ring||paved)*skip;
    let fine=vec3f(grain.d.x,.0,grain.d.z)*.137;
    n=normalize(n+rain.d*.417+fine+.103*grain.d);
    a*=clamp(.947+.817*rain.z+.341*grain.z+.231*tint-.281*channel,.437,1.411);
    r=clamp(.492+.114*rain.g+.057*grain.g-.261*pools+.111*channel,.179,.777);
    if(lawn){
        let grass=rock(p*.371+vec3f(.0,.617,.131),n,12);
        a*=clamp(.911+.673*grass.z,.331,1.31);
        n=normalize(n+grass.d*.457);
        r=.814+.091*grain.g;
        m=.02;
    }
    let warm=vec3f(1.,.471,.113);
    let cool=vec3f(.071,.267,1.);
    let spill=exp(-1.073*abs(dist-38.791))+exp(-.937*abs(dist-45.47));
    radiance+=cool*(.117+.103*pools)*spill;
    if(ring){
        let projected=etoileProjection(st);
        let width=max(.0001,fwidth(projected.x));
        let core=smoothstep(-.731*width,.731*width,projected.x);
        let edge=exp(-3.17*abs(projected.x));
        let soot=clamp(.967+.371*grain.z+.291*rain.z-.176*channel,.581,1.291);
        let amber=vec3f(1.,.51,.049);
        let reflectance=.327+.673*pools;
        a=mix(a,vec3f(.217,.158,.066)*soot,core*(.227+.773*projected.z));
        radiance+=projected.y*amber*soot*(core*(1.873+1.191*reflectance)+edge*.227*reflectance);
        radiance+=projected.y*warm*exp(-.241*projected.w)*.337;
        let shine=smoothstep(83.071,83.997,c.eye.w);
        let wash=exp(-.041*abs(dist-65.7));
        radiance+=vec3f(.001,.031,.291)*shine*wash*reflectance;
    }
    if(prm.x==7.){
        let spread=max(.0,q.z-1.871);
        let width=.341+.19*spread;
        let tilt=abs(abs(q.x)-.629);
        let edge=1.-smoothstep(1.0,1.57,abs(q.x));
        let high=(1.-smoothstep(.0,3.713,spread))*step(1.761,q.z);
        let rim=exp(-2.31*tilt*tilt/(width*width));
        let light=vec3f(.331,.397,.551)*high*edge*rim;
        let brake=vec3f(.541,.032,.011)*edge*exp(-5.711*abs(q.z+2.17)-4.21*tilt);
        let shadowCar=(1.-smoothstep(.79,1.127,abs(q.x)))*(1.-smoothstep(1.741,2.173,abs(q.z)));
        radiance+=(brake+light)*(.531+.717*pools);
        ao*=1.-.91*shadowCar;
    }
    if(outside||paved||lawn){
        let theta=round(angle*12./TAU)*TAU/12.;
        let xz=vec2f(sin(theta),cos(theta));
        let side=dot(st,vec2f(xz.y,-xz.x));
        let p2=tex(st*.021);
        let lane=exp(-.211*abs(abs(side)-9.));
        radiance+=vec3f(.049,.021,.009)*lane*(.61+.493*p2.g)*(1.+pools);
    }
 }
 if(tag==278.){
    let age=c.eye.w-85.013;
    let dist=length(p.xz);
    let pulse=smoothstep(-.117,.141,age-.0061*(dist-81.));
    let arc=smoothstep(82.841,83.77,c.eye.w);
    if(prm.x==1.){
        a=vec3f(.021,.167,.857);
        emission=1.377+.531*arc+.41*c.tick.y;
    }else{
        let cold=prm.x==3.;
        let warm=vec3f(.941,.447,.079);
        a=select(warm,vec3f(.071,.271,1.),cold);
        emission=1.19+12.113*pulse+.13*c.tick.y;
    }
 }
 if(tag==279.){
    let timer=c.eye.w*.311+1.97*sin(ob.m[3].x*1.877+ob.m[3].z*.14);
    let blink=smoothstep(.03,.31,sin(timer));
    let flasher=.71+.27*smoothstep(-.731,.861,cos(timer*13.));
    emission*=mix(.961,.471+blink*.64*flasher,prm.x);
 }
 if(tag==7. && mo.w==277.){
    let cloth=textile(uv*vec2f(5.117,3.713),9);
    let threads=textile(uv*vec2f(17.117,11.331),8);
    let edge=min((.5-abs(uv.x-.5))*1.5,.5-abs(uv.y-.5));
    let stitch=1.-smoothstep(.0,.003,abs(edge-.021));
    let feet=1.-smoothstep(.0,.041,uv.x);
    let trim=.827+.173*smoothstep(.011,.017,edge);
    if(prm.x==9.){
        let crossX=abs(37.*uv.x-14.)<2.;
        let crossY=abs(28.*uv.y-14.)<2.;
        a=select(vec3f(.673,.017,.041),vec3f(.919,.924,.941),crossX||crossY);
        radiance=a*.193;
    }
    let front=sat(dot(n,normalize(vec3f(.411,.517,.897))));
    let nap=pow(sat(1.-abs(dot(n,v))),2.);
    let spill=vec3f(.411,.531,.967)*pow(sat(-dot(sun,n)),2.);
    let rose=vec3f(.714,.516,.231)*pow(sat(-dot(n,normalize(vec3f(.419,-.761,.331)))),3.);
    n=normalize(n+vec3f(.157*cloth.rg+.117*threads.rg,.0));
    a*=trim*clamp(1.03+.527*cloth.z+.319*threads.z-.217*feet+.217*stitch,.51,1.311);
    r=clamp(.613+.113*cloth.w+.071*threads.w,.403,.891);
    m=.031;
    radiance+=a*(.187*spill+.173*rose+.095*front)+vec3f(.057,.071,.11)*nap;
 }
 if(tag==280.){
    let role=round(uv.y);
    let cap=mo.rgb;
    let wool=role==1.||role==2.;
    let faces=role==4.||role==5.;
    let distance=length(c.eye.xyz-p);
    if(wool){a=cap;}
    if(role==3.){a*=.571;}
    if(role==4.){a=mix(vec3f(.391,.176,.091),vec3f(.756,.446,.317),prm.y);}
    if(role==5.){a=mix(vec3f(.031,.017,.013),vec3f(.371,.191,.057),prm.z*prm.z);}
    if(role==6.){a=mix(vec3f(.014,.019,.027),a*.511,.41);}
    if(role==7.){a=vec3f(.011,.013,.017);m=.673;r=.291;}
    if(role==8.||role==9.){
        let temper=.83+.17*cos(prm.x*6.817+.317*c.eye.w);
        let join=smoothstep(82.841+prm.y*.461,83.781+prm.y*.47,c.eye.w);
        let lamp=vec3f(.519,.737,1.);
        let hue=select(lamp,vec3f(1.,.611,.247),prm.z>.826);
        a=select(hue,lamp,role==9.);
        let dash=select(1.,2.71,role==9.);
        emission=temper*(4.311+5.73*join)*dash;
    }else{
        let face=normalize(vec3f(-p.x*.009,.714,-p.z*.009));
        let rim=pow(sat(1.-abs(dot(v,n))),2.67);
        let spread=sat(dot(n,face));
        let blue=vec3f(.057,.111,.227);
        let hot=vec3f(.241,.129,.041);
        let mixed=mix(blue,hot,smoothstep(.19,.79,.53+.437*sin(.097*p.x+.071*p.z)));
        let glint=smoothstep(83.3,84.79,c.eye.w)*exp(-.037*abs(length(p.xz)-65.7));
        let projected=etoileProjection(p.xz);
        let core=smoothstep(-.117,.113,projected.x);
        let dust=exp(-3.71*abs(projected.x));
        let light=vec3f(1.,.527,.053);
        let mood=vec3f(.003,.051,.327);
        let warm=(.617+.591*prm.y)*(.873+.127*cos(11.13*c.eye.w+33.*prm.z));
        let shadeHat=select(.73,1.49,wool);
        let gleam=projected.y*(.719+2.931*sat(n.y));
        radiance+=light*gleam*warm*(shadeHat*core+.157*dust)*smoothstep(.0,1.131,q.y);
        radiance+=mood*glint*(.071+.811*sat(n.y))*(.417+.611*prm.z);
        let fold=mix(vec3f(.261,.417,.91),vec3f(1.,.417,.031),prm.y);
        let small=pow(sat(.413+.547*n.y),2.71);
        radiance+=mixed*(.171+.61*rim)*(.331+.693*spread);
        radiance+=a*(.11+.317*small)+glint*fold*small*.069;
        if(prm.w>1.5 && distance<25.){
            let fiber=survey(spatial*2.013,s.n,basis,select(9,10,faces));
            let twill=survey(spatial*5.783+.37,s.n,basis,8);
            let nap=select(.363,.127,faces);
            let coat=clamp(.967+.977*fiber.z+.417*twill.z,.431,1.687);
            let gathering=sin(26.11*q.y+9.441*q.z+.71*cos(13.71*q.x));
            n=normalize(n+nap*fiber.d+.167*twill.d);
            a*=mix(coat,1.,select(.0,.537,faces));
            r=clamp(r+.191*fiber.g+.137*twill.g-.117*prm.y,.317,.911);
            if(wool){a*=1.+.093*gathering;}
            radiance+=.117*rim*fold*(.17+.453*spread);
        }
        let shade=smoothstep(-.19,1.513,q.y);
        ao*=.341+.659*shade;
    }
 }
