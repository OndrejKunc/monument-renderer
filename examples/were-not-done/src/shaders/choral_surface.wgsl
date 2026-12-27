fn choralStands(gaze:vec3f)->vec3f{
    // Reflected pin lights. Each row has a different azimuth and pitch.
    // The phone's surface, not a screen overlay, controls the reflection.
    let phi=atan2(gaze.x,-gaze.z);
    let st=vec2f(phi*69.,gaze.y*129.);
    let box=floor(st);
    let rnd=h2(box+vec2f(53.,9.));
    let offset=fract(st)-vec2f(.21+.57*rnd,.17+.63*fract(17.39*rnd));
    let d=length(offset);
    let row=1.-smoothstep(.107,.227,abs(gaze.y-.136));
    let lamp=smoothstep(.991-.194*smoothstep(120.99,121.697,c.eye.w),1.,rnd);
    let tint=mix(vec3f(.117,.299,.877),vec3f(1.,.573,.191),fract(11.7*rnd));
    return tint*lamp*row*(.731*exp(-83.*d*d)+.117*exp(-9.1*d*d));
}
// BODY
 if(tag==350.){
    let optics=prm.x>.5;
    let reflected=reflect(-v,n);
    let grain=tex(q.xy*18.31+vec2f(.117,.71));
    let oil=tex(q.xy*113.17+.051*grain.gr);
    let dust=tex(q.xy*391.4+.171*grain.rg);
    let grit=tex(q.xy*1197.41+.97*oil.rb);
    let scattered=1.-smoothstep(.013,.091,dust.g*.497+grit.r*.371+oil.r*.167);
    let finger=smoothstep(.441,.731,.67*grain.r+.331*oil.g);
    let mist=pow(sat(1.-abs(dot(v,n))),2.17);
    let tint=mix(vec3f(.011,.026,.057),vec3f(.071,.117,.211),mist);
    let coat=vec3f(.216,.337,.591)*sat(reflected.y)*(.079+.197*finger);
    let glass=mix(vec3f(.131,.531,.991),vec3f(.71,.291,.473),sat(reflected.y*2.+.17));
    let sky=choralStands(reflected);
    n=normalize(n+vec3f(grit.rg-.5,.0)*.001171);
    a*=.631+.293*grain.r;
    r=.117+.043*oil.g+.073*finger;
    m=.599;
    radiance+=tint*.167+coat+sky;
    if(optics){
        let ring=pow(sat(1.-abs(dot(v,n))),.731);
        let glint=pow(sat(dot(normalize(vec3f(-.611,.33,.717)),reflected)),31.);
        radiance+=glass*(ring*.431+.731*glint);
        r=.071;
    }
    radiance+=vec3f(.117,.191,.417)*scattered;
 }
 if(tag==351.){
    let mill=survey(spatial*93.71,s.n,basis,5);
    n=normalize(n+.057*mill.d);
    a*=.923+.217*mill.z;
    r=clamp(r+.051*mill.g,.151,.811);
    let sheen=sat(dot(n,normalize(vec3f(-.431,.451,-.711))));
    radiance+=a*(.113+.471*sheen);
 }
 if(tag==352.){
    let light=smoothstep(121.739,121.791,c.eye.w);
    let power=exp(-13.7*max(.0,c.eye.w-121.791));
    a=mix(vec3f(.367,.331,.277),vec3f(1.,.837,.577),light);
    emission=light*(19.731+27.1*power);
    r=.191;
 }
 if(tag==353.){
    let tag0=prm.x;
    let glove=tag0<3.;
    let leather=tag0==2.;
    let canvas=survey(spatial*7.931,s.n,basis,9);
    let suede=survey(spatial*17.331,s.n,basis,15);
    let twill=seamJacquard(uv);
    let fibers=survey(spatial*33.711,s.n,basis,8);
    let nap=pow(sat(1.-abs(dot(v,n))),2.131);
    let gold=pow(sat(dot(n,normalize(vec3f(.711,.11,.73)))),1.23);
    let daylight=vec3f(.157,.277,.53);
    let edge=mix(daylight,vec3f(1.,.531,.191),gold);
    let spec=select(.276,.113,leather);
    let pigment=clamp(.97+.813*canvas.z+.319*suede.z+.547*fibers.z,.331,1.547);
    a*=pigment*(1.+.037*twill.x+.041*twill.y);
    n=normalize(n+spec*canvas.d+.141*suede.d+.241*fibers.d+basis*(.031*twill));
    r=clamp(r+.149*fibers.g+.119*canvas.g+.097*suede.g,.373,.919);
    radiance+=edge*nap*ao*select(.109,.041,glove)*pigment;
    radiance+=a*.067;
 }
 if(tag==354.||tag==358.){
    let structure=prm.x;
    let wall=tag==354. && structure==.0;
    let pillar=tag==354. && structure==1.;
    let seat=tag==358.;
    let stone=rock(p*.413,n,2);
    let coat=rock(p*2.731,n,5);
    let mineral=rock(p*1.173,n,11);
    let age=tex(p.xy*.131+p.xz*.163+.119*mineral.z);
    let pigment=select(coat.z,stone.z,wall)+.149*mineral.z+.071*(age.r-.5);
    let mixdown=select(.617,1.311,wall);
    a*=clamp(.967+mixdown*pigment,.419,1.471);
    let grain=select(coat.d*.137,stone.d*.393+.317*mineral.d,wall);
    n=normalize(n+grain);
    r=clamp(r+select(.137*coat.g,.197*stone.g,wall),.219,.867);
    let rise=smoothstep(121.71,129.117,c.eye.w);
    let lamp=smoothstep(129.6,129.731,c.eye.w);
    let rim=pow(sat(1.-abs(dot(n,v))),2.61);
    let reflected=reflect(-v,n);
    let gold=pow(sat(dot(normalize(vec3f(-.773,.591,-.311)),reflected)),17.);
    let kick=vec3f(.161,.317,.711)*rim+vec3f(.961,.537,.231)*gold;
    let bank=exp(-.371*abs(p.y-14.));
    radiance+=a*(.021+.137*rise+.127*lamp+.371*bank);
    if(pillar){radiance+=kick*(.027+.277*rise+.411*lamp);}
    if(seat){radiance+=vec3f(.017,.041,.14)*rim*(.137+.431*rise+.773*lamp);}
 }
 if(tag==355.){
    let t=c.eye.w;
    let rise=smoothstep(121.731,128.731,t);
    let impact=smoothstep(129.61,129.73,t);
    let flash=exp(-4.171*max(.0,t-129.731))*impact;
    let end=smoothstep(132.617,133.13,t);
    let polar=atan2(p.x,p.z);
    let age=t-123.97-9.717*abs(fract(polar/TAU-.0263+.5)-.5);
    let glow=exp(-5.731*age*age);
    let gold=vec3f(1.,.513,.109);
    let blue=vec3f(.019,.151,.891);
    let silver=vec3f(.479,.661,1.);
    let hue=select(gold,blue,prm.x==3.);
    let floor=.013+.127*rise;
    let trim=2.771*glow+1.317*impact+2.17*flash;
    if(prm.x==1.){
        emission=.187+.137*rise;
    }else if(prm.x==2.||prm.x==3.){
        a=hue;emission=floor+trim+.771*end;
    }else if(prm.x==4.){
        a=gold;emission=.357+rise+.771*glow+impact*.513;
    }else if(prm.x==5.){
        a=silver;emission=.093+.471*rise+1.411*impact;
    }else if(prm.x==6.){
        let pane=tex(p.xz*.059+vec2f(.0,p.y*.31));
        let halo=smoothstep(.417,.783,pane.b);
        let source=.6+.35*sin(p.y*11.+p.x*1.117-p.z*.661);
        let edge=pow(sat(1.-abs(dot(n,v))),2.);
        let window=mix(silver,gold,pane.g);
        radiance+=window*(.037+.317*rise)*(source*halo+.157*edge);
        radiance+=blue*impact*(.187+.391*pane.g);
        r=.237;
    }else if(prm.x==8.){
        a=mix(silver,vec3f(1.,.693,.331),.571+.417*cos(11.*polar));
        emission=1.417*rise+1.711*glow+6.117*impact+11.73*flash;
    }else if(prm.x==7.){
        let on=smoothstep(129.611,129.781,t-.041*sin(13.*polar));
        let pulse=on*exp(-3.71*max(.0,t-129.831));
        let front=sat(dot(v,n));
        a=mix(silver,vec3f(1.,.873,.713),.461+.417*cos(11.*polar));
        emission=(.091+.421*rise+2.791*glow+7.61*on+11.31*pulse+2.717*end)*(.371+.629*front);
    }
 }
 if(tag==356.){
    let linen=textile(uv*vec2f(.877,6.311),15);
    let chalk=rock(p*.167,n,3);
    let rib=abs(fract(uv.x+.5)-.5);
    let seam=1.-smoothstep(.013,.031,rib);
    let light=smoothstep(122.37,129.,c.eye.w);
    let release=smoothstep(129.671,129.793,c.eye.w);
    let lip=1.-smoothstep(.0,.417,uv.y);
    let highlight=pow(sat(.47+.53*cos(TAU*uv.x)),2.);
    let glaze=.473+.227*highlight+.411*lip;
    n=normalize(n+.277*chalk.d+.117*vec3f(linen.rg,.0));
    a*=clamp(.911+.617*linen.z+.317*chalk.z-.397*seam,.411,1.277);
    let navy=vec3f(.137,.279,.691);
    let steel=vec3f(.371,.473,.571);
    let fan=1.-smoothstep(.031,.271,abs(fract(uv.x*.5)-.5));
    let spill=mix(navy,steel,.31+.217*highlight);
    radiance+=a*spill*glaze*(.011+.14*light+.407*release);
    radiance+=vec3f(.371,.191,.063)*lip*fan*release*.31;
 }
 if(tag==357.){
    let cue=choralCue(prm);
    let t=c.eye.w;
    let d=length(p-c.eye.xyz);
    let role=round(uv.y);
    let seed=prm.z;
    let warm=vec3f(1.,.571,.167);
    let cold=vec3f(.537,.719,1.);
    let cobalt=vec3f(.0093,.0671,.697);
    let hat=role==1.||role==2.;
    let skin=role==4.;
    let hair=role==5.;
    let steps=smoothstep(.0,.897,q.y);
    let surge=cue.z*exp(-4.21*max(.0,t-129.797));
    let bright=.743+.237*cos(9.71*seed+1.243*t+.471*cos(t*5.31+seed*3.71));
    let gold=mo.w*cue.w;
    let white=1.-.861*cue.w;
    let dusk=1.-.876*smoothstep(129.119,129.471,t)*(1.-cue.z);
    let response=mix(cold,warm,.093+.593*prm.w+.261*cue.y);
    let distanceMix=smoothstep(13.,63.,d);
    let lamp=mix(response,warm,cue.y);
    let wave=mix(lamp,cobalt,cue.z*.613);
    if(hat){a=mo.rgb;}
    if(role==3.){a*=.617;}
    if(skin){a=mix(vec3f(.391,.176,.091),vec3f(.756,.446,.317),prm.w);}
    if(hair){a=mix(vec3f(.029,.013,.011),vec3f(.337,.17,.047),seed*seed);}
    if(role==6.){a=mix(vec3f(.014,.019,.027),a*.511,.41);}
    if(role==7.){a=vec3f(.011,.013,.017);m=.673;r=.291;}
    if(role==11.){a=mix(vec3f(.019,.017,.021),vec3f(.091,.059,.041),seed);r=.573;}
    if(role==9.){a=vec3f(.023,.031,.053);m=.613;r=.229;}
    if(role==10.||role==8.){
        // Keep the apparent area of the little torch stable as the
        // sampled lens passes the borders between the seating blocks.
        let phone=role==10.;
        let torch=select(.79,mix(27.137,11.31,distanceMix),phone);
        let dim=smoothstep(.013,.117,prm.z);
        a=mix(wave,warm,gold);
        let power=cue.x*bright*torch*dusk*(.157+1.297*dim);
        emission=power*(white+1.617*cue.y+.29*cue.z+1.417*gold);
        if(!phone){
            // The owner sees a dark concert preview on the screen. The
            // tiny bright point on the opposite face is its actual torch.
            let st=vec2f(s.ao,(uv.y-8.)/.81+.5);
            let xy=(st-.5)*vec2f(1.,2.);
            let filterWidth=max(.001,fwidth(st.x));
            let rim=1.-smoothstep(.42,.51,abs(st.x-.5));
            let deck=1.-smoothstep(.21,.41,abs(st.y-.531));
            let wide=smoothstep(.071,.317,filterWidth);
            let top=smoothstep(.611,.711,st.y);
            let dome=pow(sat(1.-abs(st.y-.63+.17*xy.x*xy.x)*9.73),2.);
            let light=pow(sat(1.-length(xy-vec2f(.0,-.071))*1.41),2.71);
            let arc=abs(length(xy+vec2f(.0,.781))-.081);
            let record=1.-smoothstep(.017,.041+filterWidth*.71,arc);
            let amber=mix(vec3f(1.,.317,.173),vec3f(.933,.731,.471),seed);
            let image=vec3f(.039,.081,.217)+dome*amber*1.173+vec3f(.373,.53,1.)*light;
            let preview=(image*deck+record*amber+vec3f(.011,.019,.037))*(1.-top*.37);
            let standby=mix(vec3f(.271,.497,.911),vec3f(.917,.671,.391),prm.z);
            let capture=smoothstep(.19,.317,prm.z);
            a=mix(standby,mix(preview,standby*.541,wide),capture)*(.71+.291*rim);
            emission=.017+cue.x*(.917+.717*prm.w)*dusk*(1.-.617*cue.w);
        }
        m=.017;r=.671;ao=1.;
    }else{
        let face=normalize(vec3f(-p.x*.009,.714,-p.z*.009));
        let rim=pow(sat(1.-abs(dot(v,n))),2.67);
        let spread=sat(dot(n,face));
        let day=.271+.76*sat(n.y);
        let outside=.29+.771*spread;
        let energy=(cue.x*(.137+.717*cue.y)+.11*cue.z)*dusk;
        let upper=smoothstep(1.071,1.491,q.y);
        let shade=.19+.811*upper;
        let gleam=cue.x*(.041+.711*cue.y)*bright*dusk;
        let rimlight=lamp*(gleam+.061*cue.z);
        let field=mix(cobalt,vec3f(1.,.527,.053),gold);
        let planet=cue.z*(.139+.267*surge)+cue.w*(.719+2.91*gold);
        radiance+=a*(.021+.811*energy+1.071*cue.z)*outside;
        let reach=.019+.981*distanceMix;
        let edge=pow(rim,2.1)*(.171+.311*upper);
        let contour=vec3f(.019,.041,.087)*(rim+.31*day)*cue.x;
        radiance+=shade*rimlight*mix(edge,.117+rim,reach)*outside;
        radiance+=contour*(1.-distanceMix)*(.517+.23*bright);
        radiance+=steps*field*planet*bright*(.291+.341*day+.411*upper);
        radiance+=steps*warm*cue.y*.527*day*bright*reach;
        if(d<27.731){
            let fiber=survey(spatial*2.13,s.n,basis,select(9,10,skin||hair));
            let twill=survey(spatial*5.217+.17,s.n,basis,8);
            let gathering=sin(26.11*q.y+9.441*q.z+.71*cos(13.71*q.x));
            n=normalize(n+.341*fiber.d+.167*twill.d);
            a*=clamp(.967+.977*fiber.z+.417*twill.z,.431,1.687);
            r=clamp(r+.191*fiber.g+.137*twill.g-.117*seed,.317,.911);
            if(hat){a*=1.+.093*gathering;}
            let weighted=sat(1.-abs(dot(v,n)));
            radiance+=a*warm*energy*(.137+.311*upper)*weighted;
            // A muted key on the backs of hands and on the knitwear,
            // falling off with distance from the neighbouring handsets.
            let signedX=select(-1.,1.,q.x>.0);
            let localLight=vec3f(.311*signedX,1.971,-.177)-q;
            let source=(ob.m*vec4f(localLight,.0)).xyz;
            let path=dot(source,source);
            let lightAngle=sat(dot(n,normalize(source+vec3f(.0001))));
            let taper=1.-smoothstep(11.,27.,d);
            let nearby=(.237+.763*lightAngle)*cue.x*taper/(.071+path);
            let illumination=mix(vec3f(.241,.491,.973),warm,cue.y*.41);
            radiance+=(a*.231+vec3f(.017,.011,.013))*illumination*nearby*shade;
        }
        // In the moving close-up only the edge of a face is legible.
        // Keep the distant crowd in silhouette until the golden crest.
        if(skin){
            let faceLight=.109+.651*smoothstep(9.,37.,d);
            a*=faceLight; radiance*=faceLight;
        }
        ao*=.341+.659*steps;
    }
 }
 if(tag==360.){
    let t=c.eye.w;
    let dawn=smoothstep(127.73,128.817,t);
    let hold=smoothstep(129.041,129.531,t);
    let impact=smoothstep(129.614,129.733,t);
    let flash=exp(-4.37*max(.0,t-129.717))*impact;
    let chorus=smoothstep(132.617,133.07,t);
    let fill=.019+.129*dawn-.127*hold+.873*impact+.471*flash+.267*chorus;
    let st=(uv-.5)*vec2f(85.2,56.8);
    let field=eur(uv);
    let w=max(.00001,fwidth(field));
    let inside=smoothstep(-.519*w,.519*w,field);
    let bound=abs(field)*.971;
    let hem=min(42.6-abs(st.x),28.4-abs(st.y));
    let tooth=1.-smoothstep(.017,.041+.711*w,bound);
    let border=1.-smoothstep(.141,.174,hem);
    let stitch=1.-smoothstep(.003,.011,abs(hem-.127));
    // Parallel cloth widths have a narrow lapped seam. Its filtering
    // tracks the actual projected warp, even when viewed from beneath.
    let repeat=st.x/2.13;
    let panelWidth=max(.0001,fwidth(repeat));
    let crease=abs(fract(repeat+.5)-.5);
    let seam=1.-smoothstep(.0031-.51*panelWidth,.0071+.51*panelWidth,crease);
    let visible=1.-smoothstep(.017,.173,panelWidth);
    let warp=textile(st*.437+vec2f(.233,.117),9);
    let weft=textile(st*2.731+vec2f(.611,.377),8);
    let roll=textile(st*.137,15);
    let grain=clamp(.967+.633*warp.z+.441*weft.z+.471*roll.z,.491,1.473);
    let dark=.217*border+.113*visible*seam;
    let highlight=.217*tooth+.29*stitch;
    let tone=grain*(1.+highlight-dark);
    let kn=normalize(n+vec3f(.097*weft.rg+.177*warp.rg+.117*roll.rg,.0));
    let sunward=normalize(vec3f(-.67,.53,.317));
    let back=normalize(vec3f(.51,.361,-.73));
    let bend=pow(sat(1.-abs(dot(kn,v))),1.73);
    let silver=pow(abs(dot(kn,sunward)),2.73);
    let cobalt=pow(abs(dot(kn,back)),2.37);
    let side=pow(sat(1.-abs(kn.y)),1.413);
    let transmission=smoothstep(-.71,.411,p.y-c.eye.y);
    let light=pow(abs(dot(normalize(vec3f(-v.x,.37,-v.z)),sunward)),4.);
    let lamp=silver*.411+cobalt*.21+.271*light;
    let blue=vec3f(.005,.033,.371);
    let gold=vec3f(.99,.559,.041);
    let hue=mix(blue,gold,inside);
    let glint=mix(vec3f(.093,.239,.557),vec3f(1.,.693,.157),inside);
    // A broad reflected bank and three crossing strips of stadium lights.
    // The transmitted side falls into deep blue between soft gold folds.
    let north=normalize(vec3f(-21.,37.,-61.)-p);
    let east=normalize(vec3f(59.,33.,-37.)-p);
    let west=normalize(vec3f(-51.,37.,34.)-p);
    let opposite=normalize(vec3f(1.,38.,61.)-p);
    let g1=abs(dot(kn,north));
    let g2=abs(dot(kn,east));
    let g3=abs(dot(kn,west));
    let g4=abs(dot(kn,opposite));
    let lobe=pow(g1,3.271)+.27*pow(g4,4.71)+.491*pow(g3,4.11);
    let amber=pow(g2,4.71)+.417*pow(g4,3.731);
    let reflected=reflect(-v,kn);
    let broad=pow(sat(dot(reflected,north)),13.711)+.51*pow(sat(dot(reflected,west)),19.11);
    let beam=pow(sat(dot(reflected,east)),21.31)+.671*pow(sat(dot(reflected,opposite)),17.71);
    let thread=pow(sat(dot(normalize(north+v),kn)),31.71);
    let sparkle=pow(sat(dot(normalize(east+v),kn)),61.71);
    let scatter=pow(sat(dot(v,-north)),5.71)+.373*pow(sat(dot(v,-west)),7.13);
    let folds=.157+.771*lobe+.371*amber+.173*side;
    let backing=.21+.417*scatter+.397*lamp+.137*g2+.411*pow(g1,6.);
    let illuminate=mix(folds,backing,transmission);
    let lit=fill*illuminate;
    let cool=vec3f(.271,.417,.857);
    let warm=vec3f(.971,.57,.197);
    n=kn;a=hue*tone*(.11+.611*impact);
    r=clamp(.511-.117*inside+.13*weft.w+.177*warp.w,.271,.771);
    m=.021+.31*inside;
    radiance+=hue*tone*lit*(.673+1.073*inside+.411*transmission);
    radiance+=glint*tone*fill*(.051+.173*bend+.117*tooth)*(.371+lobe+amber);
    radiance+=fill*tone*(cool*(.171*broad+.111*thread)+warm*(.119*beam+.117*sparkle));
    radiance+=vec3f(.037,.081,.197)*bend*fill*(.241+lamp);
    if(prm.x<1.5 && p.y>c.eye.y+.071){
        // Transmitted floodlight. A lapped join contains two layers of
        // cloth and a lockstitch, with a much darker, narrow fold behind it.
        let ray=-v;
        let ring=normalize(vec3f(3.13,39.,-61.)-p);
        let rim=normalize(vec3f(61.,39.,-3.1)-p);
        let keyA=sat(dot(ray,north));
        let keyB=sat(dot(ray,east));
        let keyC=sat(dot(ray,ring));
        let keyD=sat(dot(ray,rim));
        let columns=.53*pow(keyA,27.)+.69*pow(keyB,30.)
                  +.51*pow(keyC,39.)+.29*pow(keyD,23.);
        let glows=pow(keyA,111.)+.413*pow(keyB,171.)
                  +.83*pow(keyC,137.)+.59*pow(keyD,147.);
        let through=pow(sat(abs(dot(v,kn))),.71);
        let weaveShadow=1.-.411*visible*seam;
        let stitch0=1.-smoothstep(.0,.0013+.639*panelWidth,abs(crease-.0093));
        let tooth0=1.-smoothstep(.0,.0073+.493*w,bound);
        let stitchWidth=stitch0*visible*(.31+.69*seamRib(st.y*77.1));
        let ripple=sin(21.3*st.x+1.79*sin(st.y*2.7)+3.7*roll.z);
        let grain0=clamp(1.0+.81*warp.z+.47*weft.z+.49*roll.z+.019*ripple,.57,1.31);
        let scatter0=vec3f(.061,.191,.611)*(columns+.891*glows);
        let glow=vec3f(.51,.719,1.00)*(.417*glows+.041*stitchWidth);
        let veil=vec3f(.027,.043,.071)*pow(bend,.71);
        let silk=mix(vec3f(.004,.023,.237),vec3f(.917,.479,.061),inside);
        let shade=.111+.517*through+.131*g1+.471*g2*g2+.191*bend;
        let flare=.571*columns+1.017*glows+.911*pow(g1,7.)+.717*pow(g2,5.);
        let pocket=grain0*weaveShadow;
        let direct=silk*(shade+flare)*(.671+inside*.511);
        let halo=glow+scatter0+veil+vec3f(.473,.337,.117)*tooth0*(.171+flare);
        let radiance0=(direct+halo)*pocket*fill;
        let side=smoothstep(.071,.471,p.y-c.eye.y);
        radiance=mix(radiance,radiance0,side);
        a*=mix(1.,.317,side);
    }
    if(hem<.637 && prm.x<1.5){
        let near=1.-smoothstep(.0,.617,hem);
        let turn=1.-smoothstep(.0,.013,abs(hem-.187));
        let thread=sin(TAU*st.x*97.)*seamRib(167.*hem);
        let textile0=seamJacquard(st);
        n=normalize(n+basis*(.09*textile0));
        let side=mix(vec3f(.019,.059,.173),vec3f(.491,.261,.071),turn);
        a+=side*(.671+.27*thread)*near*grain;
        radiance+=side*near*(.241+.471*bend);
    }
    if(prm.x>1.5){
        let rope=prm.x==2. || prm.x==4.;
        let xx=abs(q.z)>28.371;
        let edge=select(abs(q.x)-42.696,abs(q.z)-28.496,xx);
        let lengthways=select(q.z,q.x,xx);
        let axis=select(vec3f(.0,.0,1.),vec3f(1.,.0,.0),xx);
        let angle=atan2(q.y,edge);
        let winding=angle*3.0+TAU*lengthways*17.717;
        let fiber=.5+.5*cos(winding);
        let twill=seamRib(lengthways*177.+.37*sin(17.37*angle));
        let ochre=vec3f(.213,.117,.037);
        let yellow=vec3f(.681,.491,.179);
        let strands=smoothstep(.071,.973,fiber);
        let filament=.5+.5*sin(angle*17.+TAU*lengthways*97.71);
        let strand=mix(ochre,yellow,.07+.713*strands+.173*filament);
        a=select(vec3f(.017,.041,.14),strand,rope)*grain;
        let along=normalize(cross(n,axis)+vec3f(.00011));
        let bump=select(.017,select(.297,.091,prm.x>3.5),rope);
        n=normalize(n+along*bump*sin(winding)+axis*(.13*twill-.097*sin(winding)));
        m=.071;r=.617;
        radiance=a*(.053+.271*fill+.097*bend);
    }
 }
 if(tag==361.){
    let role=round(uv.y);
    let phase=prm.x;
    let release=smoothstep(129.591,129.731,c.eye.w);
    let glove=role==1.||role==2.;
    if(glove){a=mix(vec3f(.011,.013,.017),vec3f(.021,.067,.137),phase);}
    if(role==3.){a*=.431;}
    if(role==4.){a=mix(vec3f(.191,.081,.047),vec3f(.391,.227,.141),prm.y);}
    if(role==5.){a=mix(vec3f(.031,.017,.013),vec3f(.371,.191,.057),prm.z*prm.z);}
    if(role==6.){a=vec3f(.014,.019,.027);}
    if(role>=11.){
        a=mix(vec3f(.027,.031,.047),vec3f(.079,.041,.021),phase);
        if(role==12.){a*=1.33;}
        if(role==13.){a*=.431;}
        if(role==14.){a=vec3f(.173,.113,.063);}
        if(role==15.){a*=.71;}
        r=.471;m=.053;
    }
    let rim=pow(sat(1.-abs(dot(v,n))),2.17);
    let spill=vec3f(.193,.361,.871);
    let gold=vec3f(1.,.471,.073);
    let hue=mix(spill,gold,prm.y*.73);
    let approach=smoothstep(127.731,128.331,c.eye.w);
    let flash=exp(-5.3*max(.0,c.eye.w-129.717))*release;
    let bounce=pow(sat(dot(normalize(vec3f(-.773,.571,-.337)),n)),2.73);
    radiance+=hue*rim*(.079+.107*approach+.27*release+.17*flash);
    let seams=1.-smoothstep(.0,.017,abs(fract((q.y+.041)*9.317)-.5));
    let weaveCuff=1.-smoothstep(.001,.007,abs(q.y-.091));
    let forearm=role==.0 && abs(uv.x)>=3.;
    if(forearm&&prm.w>.731){
        a=mix(a,vec3f(.311,.179,.057),weaveCuff*.731);
    }
    if(forearm && abs(uv.x)<4.){a*=1.-.317*seams;}
    radiance+=a*(.173+.343*approach+.571*release+.67*bounce);
    let weave=survey(spatial*2.731,s.n,basis,9);
    let canvas=survey(spatial*5.61,s.n,basis,15);
    n=normalize(n+.277*weave.d+.173*canvas.d);
    a*=clamp(.917+.731*weave.z+.311*canvas.z,.411,1.371);
    r=clamp(r+.191*weave.g+.113*canvas.g,.411,.871);
 }
 if(tag==359.){
    let st=p.xz*vec2f(.47,.371);
    let dst=abs(fract(st+.5)-.5);
    let width=max(vec2f(.00001),fwidth(st));
    let channel=1.-smoothstep(vec2f(.0),.014+width*.51,dst);
    let edge=max(channel.x,channel.y);
    let grain=rock(p*.817,n,11);
    let canvas=rock(p*.217,n,2);
    let tile=tex(st*.071+.037*canvas.z);
    let broad=tex(st*.017+.073*tile.rb);
    let bead=smoothstep(.417,.731,.59*tile.g+.471*broad.g);
    let core=1.-smoothstep(.0,1.117,max(abs(p.x)-42.6,abs(p.z)-28.4));
    a*=clamp(.931+.931*grain.z+.317*canvas.z-.41*edge,.411,1.391);
    n=normalize(n+grain.d*.173+canvas.d*.179);
    r=clamp(.417+.147*grain.g-.237*bead+.107*edge,.161,.631);
    ao*=1.-.711*core;
    let rise=smoothstep(129.591,129.741,c.eye.w);
    // The compressed light at ground level is occluded by both feet.
    // Pitch matches the intervals between slings on the four canvas sides.
    let boundary=abs(p.xz)-vec2f(43.013,28.813);
    let stride=vec2f(84.166/106.,55.766/70.);
    let shoes=abs(fract(p.xz/stride+.5)-.5)*stride;
    let centre=exp(-s2(boundary.y/.317))*(1.-smoothstep(42.317,42.71,abs(p.x)));
    let flank=exp(-s2(boundary.x/.317))*(1.-smoothstep(28.111,28.417,abs(p.z)));
    let shadeX=centre*(.347+.63*exp(-s2((shoes.x-.109)/.141)));
    let shadeZ=flank*(.347+.63*exp(-s2((shoes.y-.109)/.141)));
    let shade=max(shadeX,shadeZ);
    ao*=1.-.897*shade;
    a*=1.-.451*shade;
    let along=min(abs(abs(p.x)-46.3),abs(abs(p.z)-32.671));
    let halo=exp(-.311*along);
    radiance+=vec3f(.0093,.0671,.411)*halo*(.071+.337*bead)*rise;
    radiance+=a*(.11+.317*rise)*(1.-.671*core);
 }
 if(tag==363.){
    let lamp=normalize(vec3f(-.417,.717,-.511));
    let flash=pow(sat(dot(normalize(lamp+v),n)),17.31);
    let rim=pow(sat(1.-abs(dot(v,n))),2.1);
    let gleam=pow(abs(dot(n,lamp)),3.31);
    let glint=.167+.417*rim+1.173*gleam+7.13*flash;
    radiance+=a*glint;
    r=.277;m=.531;
 }
