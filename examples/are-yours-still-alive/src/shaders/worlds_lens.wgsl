// ATLAS_IN_LIGHT
@group(0) @binding(6) var terrain:texture_2d<f32>;
@group(0) @binding(7) var chartSampler:sampler;

fn chart(st:vec2f,lod:f32)->vec4f {
    return textureSampleLevel(terrain,chartSampler,st,lod);
}
fn territory(n:vec3f)->vec2f {
    let a=yturn(n,c.aux[5].z);
    return .5+.45*a.xy*inverseSqrt(max(.05,1.+a.z));
}
fn lampGrid(st:vec2f,lod:f32,power:f32,grain:vec4f)->vec3f {
    // At low altitude the same chart resolves into individual city blocks,
    // curving tram lines and several circular boulevards at the capital.
    let ward=etch(st*7.31,lod+.41);
    let plaza=etch(st*27.1+.013*ward.rg,lod+1.79);
    let core=etch(st*127.,lod+3.57);
    let local=st+(.00037*ward.bg+.000074*grain.br);
    let a=graticule(roll2(local,.33)*vec2f(6217.,9317.),.061);
    let b=graticule(roll2(local,-.781)*vec2f(8511.,5511.),.067);
    let blocks=mix(max(a.x,a.y),max(b.x,b.y),smoothstep(.41,.597,ward.g));
    let tram=exp(-s2(14.*plaza.a));
    let junction=pow(sat(1.71*core.g-.46),5.);
    let lamps=(.063+.49*blocks+1.17*tram+2.17*junction)*(.31+1.31*grain.g);
    let radiant=chart(st,lod+3.27).g;
    let warmth=smoothstep(.57,.831,ward.b+.23*(plaza.r-.5));
    var tint=mix(vec3f(1.,.391,.079),vec3f(.514,.841,1.),warmth*.87);
    var circuit=.0;
    if c.fx.w<=522. {
        let q=(st-vec2f(.50036,.53821))*4096.;
        let radius=length(q)+.37*(ward.r-.5)+.19*(plaza.g-.5);
        let ring=min(min(abs(radius-9.17),abs(radius-18.27)),abs(radius-33.41));
        let hoop=exp(-s2(4.1*ring));
        let a=atan2(q.y,q.x)+.003*radius;
        let road=abs(sin(7.*a))*radius;
        let spurs=exp(-s2(.79*road))*(1.-smoothstep(21.,51.,radius));
        let hubs=pow(sat(.69+.31*cos(14.*a)),19.);
        let circuitPower=.23+.77*smoothstep(.147,.593,plaza.g);
        circuit=(hoop*(.53+.71*hubs)+.36*spurs)*circuitPower;
    }
    if c.fx.w==523. {tint=mix(DAWN,vec3f(1.,.261,.047),.43+warmth*.5);}
    if c.fx.w==524. {tint=mix(vec3f(.27,.71,1.),DAWN,.11+warmth*.67);}
    return tint*(.17*radiant+1.91*lamps*power)+DAWN*circuit;
}

fn crags(st:vec2f,lod:f32,n:vec3f,roughness:f32,rock:vec3f)->vec3f {
    // Relief from both the crater walls and distant weathered slopes.
    let d=exp2(lod)/4096.;
    let dx=vec2f(d,0.);
    let dy=dx.yx;
    let sx=chart(st+dx,lod).r-chart(st-dx,lod).r;
    let sy=chart(st+dy,lod).r-chart(st-dy,lod).r;
    let broad=vec2f(chart(st+5.*dx,lod+1.).r-chart(st-5.*dx,lod+1.).r,
                    chart(st+5.*dy,lod+1.).r-chart(st-5.*dy,lod+1.).r);
    let slope=(vec2f(sx,sy)+.37*broad)*roughness*exp2(-.59*lod);
    let g=yturn(vec3f(slope,0.),-c.aux[5].z)+.17*(rock-.5);
    return normalize(n-g+dot(g,n)*n);
}
fn hotLight(axis:f32)->vec3f {
    return mix(vec3f(1.,.371,.101),vec3f(1.,.907,.779),smoothstep(-.037,.29,axis));
}
fn gale(n:vec3f,lod:f32,drift:f32)->vec2f {
    let h=territory(yturn(n,drift));
    let front=chart(h,lod).b;
    let eddy=etch(h*7.31,lod+.417);
    let detail=veil(n*9.3+.017*eddy.bgr);
    let puff=etch(h*27.1+.043*detail.gr,lod+1.71);
    let wisps=.111*(detail.g-.5)+.14*(eddy.b-.5)+.19*(puff.r-.5);
    let water=front+wisps+.17*(puff.b-.5);
    return vec2f(smoothstep(.207,.927,water),smoothstep(.437,.91,water));
}

fn crust(eye:vec3f,ray:vec3f,n:vec3f,t:f32)->vec3f {
    let sun=c.sun.xyz;
    let mu=sat(dot(n,-ray));
    let axis=dot(n,sun);
    let ice=c.fx.w==523.;
    let desert=c.fx.w==524.;
    var st=territory(n);
    let lod=max(-1.51,log2(max(.01,861.*t/(c.lens.x*(.23+.77*mu)))));
    let level=max(.0,lod);
    if ice {
        // Different rafts shear past each other. Short, cross-cutting
        // faults split the long old sutures into fresh and refrozen ice.
        let strain=etch(1.33*st,.0);
        let split=etch(4.7*st+.013*strain.bg,level);
        st+=.0023*(strain.bg-.5)+.00069*(split.rg-.5);
    }
    let map=chart(st,level);
    let broad=etch(st*3.13,lod-.77);
    let fine=etch(st*21.37+.021*broad.br,lod+1.47);
    let micro=etch(st*71.91,lod+3.017);
    let height=map.r+.031*(fine.r-.5)+.017*(micro.b-.5);
    let land=smoothstep(.491,.509,height);
    let shallow=exp(-s2(19.*(height-.49)));
    let veins=map.a+.141*(fine.r-.5)+.11*(micro.g-.5);
    let bare=sat(.731+.39*(fine.b-.5)+.291*(micro.g-.5));
    let albedo=mix(vec3f(.041,.071,.061),vec3f(.263,.167,.089),veins);
    let ocean=mix(vec3f(.002,.021,.051),vec3f(.023,.179,.159),shallow);
    var rock=mix(ocean,albedo*bare,land);
    let hardness=select(1.31*land,select(5.41,3.83,ice),ice||desert);
    let normal=crags(st,level,n,hardness,micro.rgb);
    var water=1.-land;
    var brightness=1.;
    var inhabited=land+.061*(1.-land);
    var night=vec3f(.047,.079,.17);
    if ice {
        let frost=smoothstep(.19,.763,veins+.23*(broad.b-.5));
        let snow=mix(vec3f(.051,.163,.239),vec3f(.791,.871,.861),frost);
        let salt=chart(st,level+3.).b;
        let upwelling=smoothstep(.039,.419,salt)*smoothstep(.247,.79,broad.b);
        let sulphates=mix(snow,vec3f(.369,.174,.071),upwelling);
        rock=mix(sulphates,vec3f(.023,.11,.14),.87*map.b)*bare;
        brightness=2.61;
        night=vec3f(.021,.039,.081);
        inhabited=1.;
        water=0.;
    }
    if desert {
        let oxide=mix(vec3f(.027,.016,.017),vec3f(.634,.157,.063),smoothstep(.21,.79,veins));
        let salt=1.-smoothstep(.191,.327,height+.21*(broad.r-.5));
        let terraces=sin(103.*height+31.*broad.b+7.*fine.r);
        let playa=vec3f(.731,.569,.413)*(.87+.09*terraces+.13*(fine.b-.5));
        let crater=mix(oxide,playa,salt);
        let scar=exp(-s2(37.*(height-.274)));
        rock=crater*(bare+.11*scar)*(.61+height);
        brightness=1.61;
        night=vec3f(.064,.061,.113);
        inhabited=1.;
        water=0.;
    }
    let facing=sat(dot(normal,sun));
    let shift=sun-n*axis;
    let projected=st+territory(normalize(n+shift*.009))-territory(n);
    let wall=chart(projected,level+.7).r;
    let crest=chart(mix(st,projected,.23),level).r;
    let cliff=chart(mix(st,projected,2.47),level+1.3).r;
    let slope=max(.0,max(.61*(cliff-height),max(wall-height,1.7*(crest-height))));
    let obstruction=select(.13,1.37,ice||desert)*slope;
    let exposure=smoothstep(-.053,.091,axis-obstruction);
    let bounce=smoothstep(-.139,.251,axis)*.049;
    let daylight=select(hotLight(axis),vec3f(.91,.967,1.),ice);
    let glitter=pow(sat(dot(reflect(ray,n),sun)),157.)*water;
    let nightPower=1.-smoothstep(-.073,.161,axis);
    let towns=lampGrid(st,lod,map.g,micro)*inhabited*brightness*nightPower;
    let rays=daylight*(1.71*rock*facing+glitter*1.21)*exposure;
    var ground=rays+rock*(night+bounce)+towns*smoothstep(.007,.167,mu);
    if ice {
        let slopeLight=sat(dot(normal,normalize(c.aux[4].xyz))+.13);
        let reflected=vec3f(.371,.21,.157)*slopeLight;
        let pale=smoothstep(.29,.77,veins);
        let sheen=pow(sat(dot(normal,normalize(sun-ray))),53.)*exposure;
        let lip=chart(st,level+1.79).b;
        let broken=(.47*map.b+.73*lip)*smoothstep(.34,.741,broad.g+.41*(fine.r-.5));
        let blueIce=vec3f(.037,.193,.279)*broken*(.37+.73*exposure);
        let frost=vec3f(.457,.717,.793)*pale*(.27*sheen+.073*exposure*p5(1.-mu));
        ground+=rock*reflected+blueIce+frost;
    }
    if !ice {
        // An elevated cloud shadow is displaced along the solar direction;
        // the eye sees the cloud over a different patch of ground entirely.
        let drift=.19*c.aux[5].z;
        let ceiling=select(.0033,.0061,desert);
        let shell=ballHit(eye,ray,1.+ceiling);
        let point=normalize(eye+ray*shell.x);
        let air=gale(point,lod,drift);
        let deck=gale(normalize(n+shift*(ceiling/max(.097,axis))),lod,drift);
        let high=normalize(eye+ray*ballHit(eye,ray,1.+ceiling*1.77).x);
        let cirrus=gale(high,lod+.29,drift+.0037);
        let shadow=exposure*deck.x*select(.79,.57,desert);
        let clouds=sat(.73*air.x+.41*cirrus.y+select(.0,.39*cirrus.x,desert));
        let nearSun=smoothstep(-.111,.29,dot(point,sun));
        let ambient=select(vec3f(.041,.064,.091),vec3f(.084,.071,.091),desert);
        let cover=select(vec3f(.73,.827,.91),vec3f(.916,.669,.441),desert);
        // A cloud tower sees light over the horizon while its foot still
        // looks down on the sleeping cities. The sunward wall casts its
        // own shadow through the thinner, higher veil.
        let sunward=normalize(point+shift*ceiling*.79/max(.123,axis));
        let ridge=gale(sunward,lod+.71,drift);
        let billow=.87-.61*ridge.x+.54*air.y;
        let silver=sat(air.x-ridge.x)*(.41+.71*nearSun);
        let skyGlow=chart(territory(point),lod+4.3).g;
        let glow=select(DAWN,vec3f(.31,.67,1.),desert)*skyGlow*nightPower*.49;
        let lit=ambient*(.61+.67*billow)+glow+cover*daylight*nearSun*((.233+1.03*facing)*billow+silver);
        ground=mix(ground*(1.-shadow),lit,clouds);
    }
    return ground;
}

// Two optical scale heights. At grazing incidence the Chapman factor
// limits the sun path through an exponential layer on a curved horizon.
fn airChord(rgb:vec3f,eye:vec3f,rd:vec3f,far:f32,seed:f32)->vec3f {
    if c.fx.w==523. {return rgb;}
    let desert=c.fx.w==524.;
    let h=select(.00237,.00381,desert);
    let tint=select(vec3f(.026,.083,.194),vec3f(.079,.029,.017),desert);
    let chord=ballHit(eye,rd,1.+8.*h);
    if chord.y<0. || chord.x>far {return rgb;}
    let enter=max(0.,chord.x);
    let width=max(.0,(min(chord.y,far)-enter)/11.);
    let cosine=sat(dot(rd,c.sun.xyz));
    let phase=.61+.37*s2(cosine);
    let forward=pow(cosine,41.);
    var scatter=ZERO;
    var through=WHITE;
    for (var i=0;i<11;i++) {
        let pt=eye+rd*(enter+(f32(i)+seed)*width);
        let r=length(pt);
        let altitude=max(.0,r-1.);
        let density=exp(-altitude/h);
        let axis=dot(pt,c.sun.xyz)/r;
        let day=smoothstep(-.031,.057,axis+sqrt(2.*altitude));
        let secant=2./(max(.0,axis)+sqrt(s2(max(.0,axis))+2.51*h));
        let rayDepth=tint*density;
        let mie=select(.033,.017,desert)*density*density;
        let solar=exp(-(rayDepth+.5*mie)*secant);
        let horizon=smoothstep(-.209,.011,axis);
        var shade=mix(vec3f(.016,.047,.137),vec3f(.062,.177,.417),horizon);
        if desert {
            shade=mix(vec3f(.027,.029,.059),vec3f(.167,.129,.137),horizon);
        }
        let trans=exp(-(rayDepth+mie)*width/h);
        let disk=solar*day*phase*1.51;
        let mist=(.11+forward*4.3)*day*solar*DAWN;
        let dawn=exp(-s2(19.*(axis+.031)))*density*vec3f(.97,.157,.021);
        let light=shade*.31+disk+mist+dawn;
        scatter+=through*(WHITE-trans)*light;
        through*=trans;
    }
    return rgb*through+scatter;
}

// Normal optical depth of the loose rock, several optically thick ice
// belts, resonance gaps and the last very fine shepherded ring.
fn ringColumn(d:f32)->f32 {
    let inner=smoothstep(1.159,1.451,d)*.134;
    let mid=.487*smoothstep(1.473,1.493,d)+.47*smoothstep(1.619,1.71,d);
    let depth=inner+mid-.71*smoothstep(1.811,1.857,d);
    let gap=smoothstep(.016,.043,abs(d-1.837))*smoothstep(.003,.008,abs(d-2.013));
    let fine=etch(vec2f(.63,d*.979),.79);
    let lines=etch(vec2f(.71,d*.173),.0);
    let broad=etch(vec2f(.341,d*.047),.0);
    let comb=.37*lines.b+.41*fine.r+.37*fine.g+.71*broad.r;
    let small=smoothstep(.007,.013,abs(d-1.531))*smoothstep(.004,.006,abs(d-1.907));
    let edge=1.-smoothstep(2.081,2.107,d);
    let density=depth*(.026+.974*gap*small)*max(.017,comb-.17)*edge;
    let wave=.84+.16*sin(47.*d+1301.*s2(d-1.711));
    return density*wave+.061*exp(-s2(177.*(d-2.169)))+.007*exp(-s2(23.*(d-2.129)));
}
fn eddy(p:vec2f,centre:vec2f,r:vec2f,twist:f32)->vec2f {
    let a=(p-centre)/r;
    return centre+r*roll2(a,twist*exp(-dot(a,a)));
}
fn giantSkin(p:vec3f,n:vec3f,axis:vec3f,rd:vec3f)->vec3f {
    let equator=normalize(cross(axis,vec3f(.19,.071,.971)));
    let meridian=cross(axis,n);
    let q=normalize(n+meridian*.039*c.tick.x);
    let slant=veil(q*.713);
    let phase=vec2f(dot(q,equator),dot(q,axis))+.017*(slant.rb-.5);
    let gyre=eddy(phase,vec2f(-.19,.491),vec2f(.247,.081),4.77);
    let tide=eddy(gyre,vec2f(.39,.21),vec2f(.116,.043),-3.1);
    let front=eddy(tide,vec2f(.24,.633),vec2f(.079,.033),3.7);
    let swirl=eddy(front,vec2f(-.44,-.13),vec2f(.184,.061),-4.1);
    let storm=veil(.71*q+.37);
    let low=etch(swirl*vec2f(.131,.59)+.013*storm.gr,.41);
    let z=swirl.y+.039*(storm.b-.5)+.016*(low.b-.5);
    let next=etch(vec2f(.041*swirl.x,z*1.19)+.011*low.gr,.71);
    let detail=etch(vec2f(.53*swirl.x,z*3.13)+.043*next.br,.13);
    let bands=.47+.171*sin(z*16.+.813)+.093*sin(41.*z)+.061*sin(94.*z);
    let weather=bands+.31*(low.r-.5)+.261*(next.r-.5)+.193*(detail.g-.5);
    let eye=length((phase-vec2f(-.19,.491))/vec2f(.21,.081));
    let cloud=mix(vec3f(.037,.103,.134),vec3f(.479,.183,.081),smoothstep(.117,.477,weather));
    let snow=mix(cloud,vec3f(.937,.791,.57),smoothstep(.39,.947,weather));
    let colour=mix(snow,vec3f(.63,.13,.033),.73*exp(-s2(eye*1.21)));
    let sun=c.sun.xyz;
    let t=-dot(p,axis)/dot(sun,axis);
    var shade=1.;
    if t>.0 {
        let d=length(p+sun*t);
        let penumbra=.0039*t;
        let rings=.5*ringColumn(d)+.25*(ringColumn(d+penumbra)+ringColumn(d-penumbra));
        shade=exp(-rings/abs(dot(sun,axis)));
    }
    let incidence=dot(n,sun);
    let day=sat(incidence+.053)*shade;
    let rim=pow(sat(1.+dot(n,rd)),2.73);
    let polar=smoothstep(.639,1.,abs(phase.y)+.14*(slant.g-.5));
    let haze=mix(vec3f(.331,.537,.691),vec3f(.161,.359,.51),polar);
    let glow=vec3f(.213,.163,.161)*smoothstep(-.11,.17,incidence)*(.061+.21*rim);
    let diffuse=(.013+1.13*day)*(.61+.39*weather);
    let cloudTop=mix(colour,haze,.417*polar+.53*rim);
    return cloudTop*diffuse+haze*rim*(.021+.41*day)+glow;
}
// Trace the rotating giant in a frame which stretches its polar radius
// back to one. The rings stay circular in their own equatorial plane.
fn polarLift(p:vec3f,axis:vec3f)->vec3f {
    return p+.061*axis*dot(axis,p);
}
fn companion(eye:vec3f,rd:vec3f,far:f32,sky:vec3f)->vec3f {
    let giant=c.aux[4];
    let origin=(eye-giant.xyz)/giant.w;
    let axis=normalize(vec3f(-.311,.81,.493));
    let o=polarLift(origin,axis);
    let v=polarLift(rd,axis);
    let hit=ballHit(o,normalize(v),1.)/length(v);
    let ringT=-dot(origin,axis)/min(-.0001,dot(rd,axis));
    let point=origin+rd*ringT;
    let radius=length(point);
    var colour=sky;
    if hit.y>.0 && hit.x*giant.w<far {
        let n=normalize(polarLift(o+hit.x*v,axis));
        colour=giantSkin(origin+hit.x*rd,n,axis,rd);
    }
    if hit.y<.0 && -dot(origin,rd)*giant.w<far {
        let limb=o-v*dot(o,v)/dot(v,v);
        let height=length(limb)-1.;
        let rimLight=sat(dot(normalize(limb),c.sun.xyz));
        colour+=vec3f(.34,.59,.79)*exp(-191.*height)*(.023+.913*rimLight);
    }
    if ringT>.0 && ringT*giant.w<far && ringT<hit.x && radius>1.159 && radius<2.27 {
        let density=ringColumn(radius);
        let view=max(.023,abs(dot(rd,axis)));
        let optical=1.-exp(-density/view);
        let q=polarLift(point,axis);
        let sun=normalize(polarLift(c.sun.xyz,axis));
        let shadow=length(q-sun*min(0.,dot(q,sun)));
        let incidence=smoothstep(.965,1.033,shadow);
        let facing=sat(dot(axis,c.sun.xyz));
        let ice=smoothstep(.037,.981,density);
        let albedo=mix(vec3f(.197,.181,.159),vec3f(.891,.743,.591),ice);
        let bounce=vec3f(.027,.017,.013)/s2(radius);
        let flux=facing/(view+facing)*(1.-exp(-density*(1./view+1./facing)));
        colour=colour*(1.-optical)+albedo*(bounce*optical+.614*incidence*flux);
    }
    return colour;
}
// In the ochre system the lens actually crosses the rubble belt. Resolve
// the fine component between the eye and the first visible surface.
fn ringDust(rgb:vec3f,eye:vec3f,rd:vec3f,far:f32,seed:f32)->vec3f {
    let up=normalize(vec3f(.183,1.,-.026));
    let layer=dot(eye,up);
    let angle=dot(rd,up);
    let halfDepth=.143/max(.0001,abs(angle));
    let centre=-layer*sign(angle)/max(.0001,abs(angle));
    let a=max(.0,centre-halfDepth);
    let b=min(min(centre+halfDepth,far),ballHit(eye,rd,2.84).y);
    if b<=a {return rgb;}
    let stepLen=(b-a)/13.;
    var veilSum=ZERO;
    var transmission=1.;
    let forward=pow(sat(dot(rd,c.sun.xyz)),11.);
    for (var k=0;k<13;k++) {
        let x=eye+rd*(a+(f32(k)+seed)*stepLen);
        let r=length(x);
        let z=dot(x,up);
        let light=length(x-min(.0,dot(x,c.sun.xyz))*c.sun.xyz);
        let gap=smoothstep(.023,.081,abs(r-2.11));
        let lane=.17+.83*exp(-s2(5.11*(r-1.741)))+.87*exp(-s2(9.71*(r-2.31)));
        let rocks=smoothstep(1.31,1.56,r)*(1.-smoothstep(2.51,2.84,r));
        // A broad population of dusty grains and a much cooler strand
        // confined to the midplane. A second family has a small orbital
        // inclination, which we resolve as it crosses the first one.
        let mass=veil(.697*x+vec3f(.0,1.3*z,.0));
        let fines=veil(2.37*x+.081*(mass.gbr-.5));
        let clump=.41*mass.r+.31*mass.b+.28*fines.g;
        let displacement=.027*(mass.g-.5)+.011*(fines.b-.5);
        let height=z+displacement;
        let strand=exp(-s2(81.*height));
        let lean=exp(-s2(57.*(z+.024*x.x-.007*x.z+.37*displacement)));
        let debris=exp(-s2(29.*height))+.27*exp(-s2(14.*z));
        let flow=s2(.071+1.83*clump)*lane*rocks*gap;
        let depth=flow*stepLen*(.151*debris+.143*strand+.091*lean);
        let fade=exp(-depth);
        let colour=mix(vec3f(.217,.117,.063),vec3f(.327,.303,.261),.21*strand+.47*lean);
        let direct=smoothstep(.941,1.033,light)*(1.+2.77*forward);
        veilSum+=transmission*(1.-fade)*colour*(direct+.037);
        transmission*=fade;
    }
    return rgb*transmission+veilSum;
}
// Resolve how much of the solar disc the camera can actually see
// through the debris. Integrate different azimuths across the shutter
// so the broad wing changes smoothly behind a moving silhouette.
fn solarDisc(ndc:vec2f)->f32 {
    let centre=(.5+ndc*vec2f(.5,-.5))*c.resolution.xy;
    let rot=spin(2.399963*c.resolution.w);
    var coverage=0.;
    for (var k=0;k<8;k++) {
        let a=2.399963*f32(k);
        let offset=rot*vec2f(cos(a),sin(a))*sqrt((.5+f32(k))*.125);
        let uv=centre+offset*(.013*c.resolution.y);
        let edge=any(uv<vec2f(.0)) || any(uv>=c.resolution.xy);
        if edge || textureLoad(distanceTex,vec2i(uv),0)>=1. {coverage+=.125;}
    }
    return coverage;
}
// Forward scatter from the beacon. Closest points on the view segment
// and the finite axis of the lamp keep the glow inside the cage at a
// grazing angle, and occlude it as the dry docks pass the lens.
fn harbourBeacon(eye:vec3f,rd:vec3f,far:f32)->vec3f {
    let axis=c.aux[3].xyz;
    let pos=c.aux[4].xyz-eye;
    let t=dot(rd,pos);
    let v=dot(rd,axis);
    let w=clamp((t*v-dot(pos,axis))/max(.001,1.-v*v),-.029,.029);
    let d=length(pos+w*axis-rd*clamp(t+w*v,.0,far));
    let glint=.343*exp(-s2(d*57.))+.043*exp(-s2(d*23.));
    return glint*vec3f(1.,.581,.23);
}
// BODY
    let eye=c.eye.xyz;
    let shell=ballHit(eye,sight,1.);
    let proxy=textureLoad(normalsTex,at,0).w<.001;
    var far=select(distance(eye,p),1.e4,z>=1.||proxy);
    if shell.y>0. && shell.x<far {
        far=shell.x;
        col=crust(eye,sight,normalize(eye+far*sight),far);
    }
    if c.fx.w==523. {
        col=companion(eye,sight,far,col);
    }
    let seed=ign(px.clip.xy+vec2f(17.31,14.61)*c.resolution.w);
    col=airChord(col,eye,sight,far,seed);
    if c.fx.w==522. {col+=harbourBeacon(eye,sight,far);}
    if c.fx.w==524. {col=ringDust(col,eye,sight,far,seed);}
    let sun=c.vp*vec4f(eye+c.sun.xyz*10.,1.);
    if sun.w>0. {
        let impact=length(eye-c.sun.xyz*min(0.,dot(eye,c.sun.xyz)));
        let visible=smoothstep(.996,1.017,impact);
        let d=sensor-sun.xy*(.5/sun.w)*vec2f(c.resolution.z,1.);
        let r=length(d);
        var core=exp(-s2(141.*r));
        var skyLight=1.;
        if c.fx.w==524. {
            core*=select(.0,1.,z>=1.);
            // Most of the broad glow comes from forward scattering off
            // the dust around the sun, still lit during a brief transit.
            skyLight=.737+.263*solarDisc(sun.xy/sun.w);
        }
        let flare=core+.047*skyLight/s2(1.+s2(31.*r));
        let corona=1.19*exp(-23.*r)+.086*exp(-4.3*r);
        col+=visible*DAWN*(skyLight*corona+flare*14.1);
    }
