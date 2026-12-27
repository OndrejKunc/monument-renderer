// Double-warp ripstop and combed wool. Thread frequencies are in metres.
// The diagonal twill, stitch relief and the larger yarn bundles are filtered
// separately as a film lens moves from a medium two-shot into a close-up.
fn seamRib(x:f32)->f32{
    return sin(TAU*x)*(1.-smoothstep(.186,.551,abs(fwidth(x))));
}
fn seamJacquard(uv0:vec2f)->vec3f{
    let t=uv0*vec2f(821.,564.);
    let a=t.x+.21*cos(TAU*t.y);
    let b=t.y+.21*cos(TAU*t.x);
    let twill=seamRib(.5*a+.5*b);
    return vec3f(seamRib(a),seamRib(b),twill);
}
// BODY
 if(tag==120.){
    let shape=prm.x;
    let sweater=step(1.5,prm.y);
    let ribbing=step(2.5,shape);
    let angular=vec2f(.615,.68);
    var st=uv*angular;
    if(shape==0.){st=uv*vec2f(.64,1.);}
    if(shape==2.){st=uv*vec2f(.916,.591);}
    if(shape==3.){st=uv*vec2f(.388,.055);}
    if(shape==4.){st=uv*vec2f(.114,.077);}
    let weave=survey(spatial*1.691,s.n,basis,9);
    let grass=survey(spatial*3.494+vec3f(.14,.08,.17),s.n,basis,15);
    let pressure=tex(st*vec2f(.664,.911)+vec2f(.624,.793));
    let brushed=textile(st*2.761+vec2f(.047,.843),9);
    let tangle=seamJacquard(st);
    let stress=tex(st*2.674+vec2f(.143,.716));
    let imp=st*vec2f(179.,181.)+brushed.rg*.141+.071*stress.gb;
    let cellA=seamRib(imp.x);
    let cellB=seamRib(imp.y);
    let edge=pow(sat(.25*(cellA+cellB)+.5),4.);
    let tone=mix(.034,.016,sweater);
    let texture=clamp(1.08+weave.z*.534+grass.z*.354+brushed.z*.571+.821*tone*tangle.z+.078*edge+
                      tone*(cellA+cellB)+.16*(pressure.r-.5),.57,1.62);
    let rim=pow(sat(1.-abs(dot(v,n))),3.);
    let freshet=vec3f(.056,.076,.114);
    let threads=basis*vec3f(.044*cellA+.027*tangle.x,.035*cellB+.026*tangle.y,.019*tangle.z);
    n=normalize(n+weave.d*.446+grass.d*(.193+.23*sweater)+threads);
    let fleck=.137*(pressure.g-.5)+.113*(stress.b-.5);
    r=clamp(.646+.074*sweater+weave.g*.27+grass.g*.223+fleck-.068*edge,.489,.933);
    m=.013;
    a*=texture;
    a+=freshet*rim*.23;
    let satin=pow(sat(.59+.41*n.y),2.1)*pow(sat(1.-abs(dot(v,n))),2.1);
    a=mix(a,a*vec3f(.94,.97,.99),ribbing);
    if(shape==1.){
        let s0=.078+.027*cos(5.41*uv.y+.11*mo.x)+.017*sin(3.*uv.y+.34*prm.y);
        let panel=smoothstep(s0-.0024,s0+.0024,uv.x)*(1.-smoothstep(.322,.329,uv.x));
        a=mix(a,a*vec3f(.59,.62,.676),panel);
        r+=.052*panel;
    }
    if(shape==2.){
        let backing=smoothstep(.649,.691,uv.y);
        a=mix(a,a*vec3f(.316,.357,.411),backing);
        r+=.067*backing;
    }
    ao*=.97-.091*abs(weave.z);
    radiance+=vec3f(.019,.028,.049)*satin*texture;
 }
 if(tag==121.){
    let yarn=survey(spatial*3.897,s.n,basis,8);
    let knit=seamJacquard(uv);
    let canvas=step(3.,prm.x);
    let cutgrain=tex(uv*1.976+.21);
    n=normalize(n+.361*yarn.d+.077*canvas*basis*knit);
    r=.594+.183*yarn.g-.054*step(2.,prm.x);
    a*=clamp(.976+.688*yarn.z+.671*(cutgrain.r-.5)*canvas+.079*knit.z*canvas,.49,1.54);
    m=.023;
 }
 if(tag==122.||tag==124.||tag==125.){
    let skin=survey(spatial*2.691,s.n,basis,10);
    let suede=survey(spatial*4.273+vec3f(.431,.812,.166),s.n,basis,15);
    let grain=tex(q.xy*3.187+q.z*vec2f(.312,2.426));
    let isLiner=select(.0,1.,tag==125.);
    let facing=pow(sat(1.-abs(dot(n,v))),2.);
    n=normalize(n+skin.d*(.39-.191*isLiner)+suede.d*(.143+.39*isLiner));
    a*=clamp(1.01+skin.z*.735+suede.z*(.453+.39*isLiner)+.189*(grain.r-.5),.484,1.701);
    a+=.013*vec3f(.638,.771,1.)*facing;
    r=clamp(.533+skin.g*.296+suede.g*.176+.064*(grain.r-.5)+.171*isLiner,.426,.881);
    m=.014;
 }
 if(tag==123.||tag==126.||tag==127.||tag==128.){
    let cuff=tag==126.;
    let cap=tag==127.;
    let cavity=tag==128.;
    let nx=select(select(114.,106.,cap),57.,cuff);
    let st=uv*vec2f(nx*.007,.174);
    let yarn=textile(st*2.37,8);
    let knit=survey(spatial*1.731,s.n,basis,9);
    let down=survey(spatial*2.85,s.n,basis,15);
    let u=uv.x*nx+.073*yarn.z+.127*knit.z;
    let lower=st.y*421.;
    let gather=seamRib(u+.21);
    let spun=seamRib(lower+abs(fract(u)-.5)*.81);
    let bundle=seamRib(u*2.+.27*cos(TAU*lower));
    let nap=pow(sat(1.-abs(dot(v,n))),1.97);
    let tangent=normalize(vec3f(n.z,.007,-n.x));
    let flecks=.94+.166*gather+.121*spun+.061*bundle+knit.z*.641+yarn.z*.73+.47*down.z;
    n=normalize(n+.37*knit.d+.48*down.d+tangent*.17*seamRib(u));
    r=.791+.19*knit.g+.09*yarn.a;
    a*=clamp(flecks,.486,1.66);
    a+=vec3f(.017,.024,.036)*nap;
    m=.007;
    if(cavity){ao*=.79;}
    if(cap&&prm.x>.5){
        let mark=uv.y-.148+.014*sin(43.2*q.x);
        let hem=smoothstep(.227,.249,mark)*(1.-smoothstep(.349,.362,mark));
        let thread=smoothstep(.418,.434,mark)*(1.-smoothstep(.468,.492,mark));
        a=mix(a,vec3f(.529,.357,.134)*flecks,max(hem,thread)*.961);
    }
 }
 if(tag==129.){
    let spec=pow(sat(1.-abs(dot(v,n))),1.45);
    let ff=clamp(.24+.27*spec+.611*ao,.44,.989);
    m=.093;
    r=.139+.12*abs(n.y);
    let reflected=reflect(-v,n);
    let warm=pow(sat(dot(normalize(c.lamps[10].xyz-p),reflected)),19.);
    let cool=pow(sat(dot(normalize(c.lamps[4].xyz-p),reflected)),29.);
    let scale=smoothstep(.22,1.33,uv.x);
    a*=.81+.416*spec;
    ao=ff;
    // The thin lens returns a soft patch of the fabric colour underneath.
    radiance+=a*(.73+.311*uv.y)+vec3f(.13,.21,.417)*spec*.227;
    radiance+=scale*(vec3f(.617,.496,.327)*warm+vec3f(.318,.456,.711)*cool);
 }

 if(tag==130.||tag==131.){
    let crown=tag==130.;
    let flow=uv.x+.086*uv.y+.014*cos(9.18*uv.y+TAU*uv.x*4.);
    let tuft=seamRib(flow*136.);
    let hair=survey(spatial*4.03,s.n,basis,15);
    let bevel=pow(sat(1.-abs(dot(v,n))),2.389);
    let albedo=select(.414+.557*uv.x+.071*uv.y,.511+.13*tuft,crown);
    a*=albedo*(.937+.84*hair.z);
    a+=vec3f(.013,.01,.008)*bevel;
    n=normalize(n+hair.d*.273);
    r=.686+.092*hair.g-.083*bevel;
    m=.027;
 }

 if(tag==132.){
    let st=uv*vec2f(.648,.851);
    let cotton=survey(spatial*1.93,s.n,basis,9);
    let yarn=survey(spatial*3.267+vec3f(.416,.137,.29),s.n,basis,15);
    let ridges=seamRib(393.*st.x+571.*st.y);
    let crease=tex(spatial.xy*.869+spatial.z*vec2f(.317,.583));
    let wear=smoothstep(.54,.91,crease.r);
    n=normalize(n+.371*cotton.d+.281*yarn.d);
    a*=clamp(.94+.783*cotton.z+.734*yarn.z+.086*ridges+wear*.36,.521,1.53);
    r=.737+.21*cotton.g+.176*yarn.g;
    m=.009;
 }
