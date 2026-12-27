// Weather strips, wet powder coat, work lights and the light spilling off the ceiling.
fn relay(t:f32)->f32{
    return smoothstep(.146,.246,t);
}
// BODY
if(tag==290.||tag==293.||tag==295.){
    let st=p.xy+vec2f(.242,.052)*p.z;
    let up=abs(n.y)>.742;
    let streak=tex(st*vec2f(2.44,.317));
    let hair=tex(st*vec2f(.811,6.821));
    let drops=droplet(p,n,32.7,.638);
    let wetting=droplet(p+1.771,n,65.11,.63);
    let rain=1.-smoothstep(8.,56.,distance(c.eye.xyz,p));
    let roll=survey(spatial*3.411,normalize(s.n),basis,5);
    let scratch=tex(st*vec2f(13.71,.633));
    let stains=.44*streak.g+.321*hair.b+.22*scratch.r-.5;
    let grit=tex(st*3.27);
    let stripe=.034*(.53+cos(st.y*311.67));
    let wiped=smoothstep(.421,.81,streak.g+.63*(scratch.g-.5));
    let drop=rain*(drops.w+.41*wetting.w);
    if(tag==295.){
        let oxides=.18*stains+.126*grit.b;
        a*=.934+oxides+.083*roll.z;
        let edge=pow(1.-sat(dot(n,v)),4.);
        n=normalize(n+rain*(.451*drops.xyz+.372*wetting.xyz)+.082*roll.d);
        r=clamp(r-.044*wiped+.106*grit.g-.067*drop,.114,.362);
        radiance+=vec3f(.061,.098,.147)*(drop*.627+edge*.321);
    }else{
        a*=max(.215,.904+stains*.516+.453*roll.z+.133*wiped);
        r=clamp(r+.112*roll.g-.168*drop+.139*stains-.042*wiped,.117,.679);
        n=normalize(n+.17*roll.d+.022*(grit.rgb-.5)+rain*(.353*drops.xyz+.273*wetting.xyz));
        if(tag==293.){
            let t=c.eye.w-mo.x-.0057*(8.-mo.w);
            let shut=relay(t);
            let edge=smoothstep(.116,.172,abs(q.y));
            let bead=1.-smoothstep(.001,.0035,abs(q.y-.119));
            let brush=tex(vec2f(q.x*.033,q.y*9.137));
            let lip=1.-smoothstep(.002,.011,abs(q.y+.129));
            let kick=exp(-abs(t-.254)*14.31);
            let leak=exp(-abs(mo.w+.67)*1.6)+exp(-abs(mo.w-8.67)*1.6);
            a*=.894+.193*(brush.r-.5)-.227*bead+.391*edge-.31*lip;
            r=mix(r,.151,edge);
            radiance+=vec3f(.86,.033,.004)*(shut*.418*leak+.468*kick*(.487+edge));
            let seal=smoothstep(.176,.181,abs(q.y));
            a*=1.-.711*seal;
            n=normalize(n+basis[1]*.031*(.5-brush.g));
        }
    }
}
if(tag==291.){
    let t=c.eye.w-mo.x;
    let on=relay(t);
    let surge=exp(-abs(.244-t)*16.);
    let milky=tex(p.xy*6.719);
    let filaments=cos(spatial.x*367.)*(1.-smoothstep(.002,.011,fwidth(spatial.x)));
    let red=vec3f(4.347,.029,.003);
    radiance+=mix(vec3f(.377,.452,.537),red*(1.+surge),on)*(.791+.33*milky.b+.174*filaments);
    a*=.132;
    r=.231;
}
if(tag==292.){
    let x=mo.y;
    let off=(1.-smoothstep(.111,.242,c.eye.w-mo.x));
    let warm=mix(vec3f(.48,.641,.967),vec3f(1.,.556,.239),step(.223,x));
    let low=.37+.753*x;
    let st=spatial;
    let strip=1.-smoothstep(.01,.025,abs(fract(st.x*.68)-.5));
    let paint=tex(st.xy+st.z*.37);
    let luminaire=select(1.,.931+.096*cos(st.x*134.),prm.x==3.);
    let main=off*low*(.927+.13*paint.r)*mix(.54,1.,step(.249,x));
    radiance+=warm*a*prm.y*main*luminaire;
    if(prm.x==2.){
        let side=abs(fract(st.z*1.14)-.5);
        let baffle=1.-smoothstep(.004,.012,side);
        radiance+=warm*a*(1.-baffle)*.48*main;
    }
    emission*=off;
    a*=.194+.43*off;
    r=.77;
}
if(tag==294.){
    let uvw=spatial;
    let grime=tex((p.xz+p.y*.121)*.303);
    let beads=droplet(p,n,21.7,.637);
    let reflection=reflect(-v,n);
    let city=probe(reflection,8,.29,2.127);
    let fog=pow(1.-abs(dot(v,n)),4.);
    let brass=vec3f(1.,.58,.29);
    let shine=vec3f(.07,.193,.263);
    let st=vec2f(atan2(p.x,p.z),length(p.xz));
    let stripe=smoothstep(.71,.886,cos(st.x*69.+1.743*floor(st.y*.927)));
    let panel=smoothstep(.37,.73,grime.r+grime.g*.36);
    if(p.y>62.){
        // Pair the light wells with the twelve major ribs, each rib lit from below.
        let u=st.x*12./TAU;
        let radial=abs(fract(u+.5)-.5);
        let rim=exp(-abs(st.y-41.73)*.531);
        let edge=exp(-abs(st.y-20.71)*.691);
        let fillet=exp(-radial*78.);
        let spoke=smoothstep(.03,.44,radial);
        let hub=exp(-abs(st.y-4.)*1.478);
        let glass=mix(vec3f(.009,.051,.07),vec3f(.041,.19,.276),panel);
        let skyTerm=vec3f(.05,.074,.117)*(.49+.55*grime.r);
        let bar=1.-smoothstep(.102,.132,abs(fract(u*4.)-.5));
        radiance+=skyTerm+glass*(.331+.692*spoke)*(.48+.52*bar)
                     +brass*(.331*rim+.032*fillet)+vec3f(.416,.827,.826)*(.163*edge+.37*hub);
        a*=.47;
    }else{
        radiance+=city*(.039+.21*fog)+shine*.28+stripe*brass*.21*panel;
    }
    r=.164+.113*grime.g-.032*beads.w;
    n=normalize(n+.026*(grime.rgb-.5));
}
if(tag==296.){
    let stones=survey(spatial*.327,normalize(s.n),basis,2);
    let grain=tex(p.xz*.537);
    let water=smoothstep(.483,.639,.69*grain.r+.49*mask.g);
    let joint=abs(fract(p.xz*vec2f(.427,.794))-.5);
    let bond=1.-smoothstep(.002,.012,min(joint.x,joint.y));
    a*=max(.17,.91+.573*stones.z+.27*grain.r-.527*bond-.22*water);
    n=normalize(n+stones.d*(.35-.31*water));
    r=mix(.521,.163,water);
    if(p.y<.03){
        let coord=vec2f(atan2(p.x,p.z)/TAU,length(p.xz));
        let az=coord.x*68.;
        let u=(fract(az+.5)-.5)*TAU*coord.y/68.;
        let lamp=vec2f(u,coord.y-95.);
        let u2=(fract(az)-.5)*TAU*coord.y/68.;
        let farLamp=vec2f(u2,coord.y-130.22);
        let apron=(exp(-.039*dot(lamp,lamp))+.76*exp(-.021*dot(farLamp,farLamp)));
        let edge=exp(-abs(coord.y-79.067)*.737)*exp(-abs(u)*.23);
        let ring=exp(-abs(coord.y-96.55)*.519);
        let pavementTerm=vec3f(1.,.51,.236)*(apron*.719+edge*.467+ring*.18);
        let pink=vec3f(.48,.084,.013)*exp(-abs(coord.y-82.17)*.131)*(.341+.36*sin(coord.x*96.));
        radiance+=(pavementTerm+pink)*(.417+.77*water+.454*grain.r);
    }
}
if(tag==297.){
    let st=vec2f(select(spatial.x,spatial.z,abs(dot(n,basis[0]))>.6),spatial.y+mo.y*.5);
    let cell=st/vec2f(1.457,3.463);
    let at=floor(cell);
    let u=fract(cell);
    let envelope=h2(at+mo.w);
    let h=h2(vec2f(floor(at.x*.287+mo.w),at.y)*.369);
    let row=h2(vec2f(mo.w,at.y)*.321);
    let grey=probe(reflect(-v,n),8,-.138,3.);
    let width=max(.021,.319*length(fwidth(cell)));
    let edges=smoothstep(.017-width,.044+width,min(u.x,1.-u.x));
    let air=smoothstep(.141-width,.18+width,u.y)*(1.-smoothstep(.897-width,.918+width,u.y));
    let window=edges*air;
    let above=1.-smoothstep(.029,.071+width,abs(u.y-.867));
    let shade=smoothstep(.057,.163+width,abs(u.x-.5))*.626+.364;
    let ceiling=1.-smoothstep(.024,.084+width,abs(u.y-.796));
    let on=step(.437,h)*smoothstep(.32,.68,row);
    let neon=mix(vec3f(1.,.624,.236),vec3f(.544,.733,.927),step(.726,h));
    let lit=neon*on*(.287+1.079*ceiling+.388*above+.418*envelope)*shade;
    a=mix(vec3f(.084,.114,.131),vec3f(.012,.024,.044),window);
    m=.62;r=.22+.121*(1.-window);
    radiance+=window*(vec3f(.014,.019,.032)+lit+.069*grey);
}
