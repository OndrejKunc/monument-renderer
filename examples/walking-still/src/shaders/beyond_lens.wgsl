// The last step into air is still the opening shot. Everything here has
// parallax from the live lens, including the cloud shadows and the spiral.
fn wsYaw(q:vec3f,a:f32)->vec3f{
 let xz=spin(a)*q.xz;
 return vec3f(xz.x,q.y,xz.y);
}
fn wsTilt(q:vec3f,a:f32)->vec3f{
 return vec3f(q.x,spin(a)*q.yz);
}
// The swathe of desert visible beyond the gate is north Africa. Cloud
// shadows are displaced along the key from a shell above the surface.
// Like the opening moon shot this uses the original Blue Marble atlas.
fn swEarthUV(n:vec3f,t:f32)->vec2f{
 let st=spin(-.093)*n.xy;
 let p=normalize(vec3f(st.x,spin(.819)*vec2f(st.y,n.z)));
 return vec2f(fract(.482+atan2(p.x,p.z)/TAU+.00031*t),
              clamp(.5-asin(clamp(p.y,-1.,1.))/PI,.00027,.99973));
}
fn swWeather(uv:vec2f,lod:f32)->vec3f{
 let front=textureSampleLevel(atlas,linearAtlas,uv,lod).a;
 let uvw=uv*vec2f(2.,1.);
 let air=wsTissue(uvw*.971+vec2f(.77,.513),lod);
 let vapor=wsTissue(uvw*3.93+.131*(air.rg-.5),lod+.41);
 let eddy=wsTissue(uvw*17.64+.093*(vapor.bg-.5),lod+.77);
 let fiber=wsTissue(uvw*61.3+.094*eddy.gr,lod+1.3);
 let detail=.293*(eddy.r-.5)+.331*(fiber.g-.5);
 let water=.419*air.g+.437*vapor.b+.151*eddy.g;
 let column=front+.89*smoothstep(.554,.743,water)+detail;
 let coverage=smoothstep(.094,.821,column);
 let storm=smoothstep(.637,.883,column);
 return vec3f(coverage,storm,sat(.5+detail));
}
fn swMarble(rd:vec3f,center:vec3f,radius:f32,sun:vec3f,t:f32,background:vec3f)->vec3f{
 let along=dot(rd,center);
 if(along<=.0){return background;}
 let local=(rd*along-center)/radius;
 let q=length(local);
 if(q>1.31){return background;}
 let radial=sqrt(sat(1.-q*q));
 let n=normalize(local-radial*rd);
 let day=dot(n,sun);
 let dawn=smoothstep(-.097,.443,day);
 let rim=exp(-116.*max(.0,q-1.))+.16*exp(-41.*max(.0,q-1.));
 let edge=smoothstep(.01,.21,along);
 let blue=vec3f(.041,.286,1.193)*(.33+.81*dawn);
 let ion=vec3f(.096,.577,1.43)*(.33+.76*dawn);
 let gold=vec3f(1.34,.409,.136)*pow(sat(dot(rd,sun)),5.);
 let shell=edge*(blue*rim+ion*exp(-246.*abs(q-1.))+gold*rim*.561);
 if(q>1.){return background+shell;}
 let uv=swEarthUV(n,t);
 let lod=clamp(log2(428./max(1.,radius*c.lens.x*(.237+.76*radial))),.0,4.);
 let map=textureSampleLevel(atlas,linearAtlas,uv,lod);
 let sea=1.-smoothstep(.043,.194,map.r);
 let mountains=wsTissue(uv*31.,lod+.4);
 let valley=wsTissue(uv*104.+.073*mountains.rg,lod+.7);
 let stone=wsTissue(uv*351.+.047*valley.rb,lod+.93);
 let folds=1.+.353*(mountains.r-.5)+.331*(valley.g-.5)+.371*(stone.r-.5);
 let ground=pow(map.rgb,vec3f(2.07))*vec3f(.793,.737,.69)*folds;
 let deep=mix(vec3f(.003,.019,.071),vec3f(.014,.129,.229),smoothstep(.073,.52,map.b));
 let glint=pow(sat(dot(normalize(sun-rd),n)),147.)*sea;
 let land=mix(ground,deep,sea)+vec3f(1.37,.943,.617)*glint;
 let d=(.0047+.0017*wsTissue(uv*311.,lod+.47).g)/max(.21,day+.137);
 let shadow=swWeather(swEarthUV(normalize(n+sun*d),t),lod);
 let high=swWeather(swEarthUV(normalize(n-.0041*rd/max(.21,radial)),t),lod);
 let cumulus=vec3f(.881,.911,1.11)*(.63+.367*high.y+.237*high.z);
 let clouds=clamp(high.x*(1.07-.113*high.z),.0,1.);
 let cover=mix(land*(1.-shadow.x*.64),cumulus,clouds);
 let tint=mix(vec3f(1.13,.377,.123),vec3f(1.28,1.361,1.49),smoothstep(-.013,.217,day));
 let diff=pow(sat(.847*day+.143),.87);
 let scatter=blue*(.037+.124*p5(1.-radial));
 let air=ion*.157*exp(-radial*6.);
 let body=cover*(diff*tint+.027)+scatter+air+shell*exp(-9.71*radial);
 let aa=.667*max(.14,sqrt(1.-radius*radius))/(radius*c.lens.x);
 return mix(body,background+shell,smoothstep(1.-aa,1.,q));
}
fn wsOrbit(rd:vec3f,t:f32)->vec3f{
 let peel=smoothstep(155.1,164.4,t);
 let stars=wsStars(rd,vec3f(-.29,.87,-.015));
 let back=vec3f(.0013,.003,.0097)+stars*1.68;
 if(t>166.71){return back;}
 // Climb until the blue limb drops below the lens. Avoid an opacity
 // animation: the solid Earth continues occulting the background.
 let drift=smoothstep(163.17,166.61,t);
 let radius=mix(.993,.643,peel)-.174*drift;
 let center=normalize(vec3f(-.157-.49*peel,-1.-.913*drift,-.093-.54*peel));
 let sun=normalize(vec3f(.831,.153,-.539));
 let pitch=dot(rd,center);
 let limb=abs(length(rd*pitch-center)-radius);
 let shafts=pow(sat(dot(rd,sun)),24.)*smoothstep(-.21,.06,pitch);
 let scatter=exp(-61.*limb)*smoothstep(.0,.13,pitch);
 let glow=.871*exp(-s2(8.7*(rd.y+.089+peel*.67+drift*.51)));
 let world=swMarble(rd,center,radius,sun,t,back+vec3f(.007,.032,.12)*glow);
 let horizon=vec3f(.077,.297,.739)*scatter+vec3f(1.43,.731,.471)*shafts;
 return world+horizon*(1.-drift);
}

// Front-to-back transport in a moving bank of stratocumulus. Wide scale cells
// shape the tops, small erosion filaments cut the illuminated edges. The
// cloud floor catches two real, separately rigged shadow casters.
// The first step beyond the point. Soft collisions of weather fronts
// under the character open a path through backlit anvils on the horizon.
fn wsHead(p:vec3f)->f32{
 let eddies=vapour(p*vec3f(.0187,.0268,.0224)+vec3f(.303,.151,.289));
 let s=(p+1.97*(eddies.arg-.5))*vec3f(.0067,.0069,.0049)+vec3f(.331,.154,.748);
 let a=vapour(s);
 let q=p+4.1*(a.gbr-.5);
 let wall=smoothstep(3.,16.,abs(q.x+.52*q.z));
 let nearBank=smoothstep(8.,23.,length(q.xz));
 let rise=(.617*wall+.362*nearBank)*nearBank;
 let cell=vapour(s*2.83+.054*a.rgb);
 let lift=.072*(eddies.b-.48)+(a.r-.468)*.831+.527*(a.b-.471)+.42*(cell.g-.491);
 let swell=(.83+rise*4.74)*lift;
 let base=-3.49+rise*7.93+2.54*swell;
 return base-p.y;
}
fn wsStormLight(p:vec3f,light:vec3f)->f32{
 let a=smoothstep(-.83,1.04,wsHead(p+light*.61));
 let b=smoothstep(-1.16,1.64,wsHead(p+light*2.07));
 let c0=smoothstep(-1.86,2.4,wsHead(p+light*6.24));
 return exp(-.83*a-1.6*b-3.23*c0);
}
fn wsCloudsAtDusk(rd:vec3f,rand:f32,t:f32)->vec3f{
 let light=c.sun.xyz;
 let mu=sat(dot(rd,light));
 let sep=length(rd-light);
 let disk=1.-smoothstep(.0354,.0369,sep);
 let copper=vec3f(1.,.273,.041);
 let honey=vec3f(1.,.524,.182);
 let blue=vec3f(.021,.027,.063);
 let belt=exp(-s2(7.84*(rd.y-.032)));
 let fringe=exp(-s2(13.41*(rd.y-.071)));
 let turn=smoothstep(147.77,150.93,t);
 let sunset=mix(vec3f(.481,.141,.064),vec3f(.187,.284,.57),turn);
 let milk=exp2((mu-1.)*7.);
 let blaze=exp2((mu-1.)*49.);
 let flare=.019/(.018+s2(sep));
 let radiance=copper*(.044+.317*milk+.449*blaze+flare);
 let deep=mix(blue,vec3f(.016,.039,.127),turn);
 var sky=deep+sunset*(.88*belt+.48*fringe)+radiance*(.144+.721*milk);
 let vault=smoothstep(.138,.49,rd.y);
 sky=mix(sky,deep+vec3f(.028,.017,.041),vault*.91);
 let wisps=vapour((rd+vec3f(.0,.0,.072))*vec3f(.37,2.64,.346));
 let curls=vapour(rd*vec3f(.23,1.31,.24)+.139*wisps.bra);
 let high=vapour(.237+rd*vec3f(1.09,4.3,.942)+.073*wisps.bga+.078*curls.arb);
 let frost=smoothstep(.43,.88,.72*wisps.g+.316*high.b+.17*curls.r);
 sky=mix(sky,vec3f(.203,.09,.133)+honey*(.53+1.23*blaze),frost*(.287-.169*vault));
 sky+=wsStars(rd,vec3f(-.29,.87,-.015))*1.93*smoothstep(.182,.493,rd.y)*(1.-frost);
 let limb=1.-.33*pow(sat(sep/.0369),5.);
 sky+=vec3f(31.,18.,6.1)*disk*limb+honey*.96*exp(-24.17*sep);
 // A veil of broken cirrus crosses just the lower edge of the disc.
 let silk=vapour(rd*vec3f(.829,5.13,.97)+.037*high.grb+vec3f(.016*t,.0,.0));
 let puff=smoothstep(.46,.79,.713*silk.r+.424*high.g);
 let sheet=exp(-s2((rd.y-.103+.027*(curls.r-.5)+.011*(wisps.g-.5))/.01));
 sky=mix(sky,vec3f(.231,.057,.032)+honey*blaze*1.6,puff*sheet*.87);
 let ro=c.eye.xyz+vec3f(1.17*(t-147.),.0,.0);
 let cut=intersectBox(ro,rd,vec3f(-53.,-8.6,-53.),vec3f(57.,14.,61.),71.);
 if(cut.x>=cut.y){return sky;}
 // Visible shafts come from the shadows of distant towers in the mist.
 var hazeRay=0.;
 if(milk>.015){
    for(var k=0;k<8;k++){
       let s=(rand+f32(k))*2.18;
       let p=ro+s*rd;
       let q=p+light*31.;
       let e=wsHead(q)+1.14*(vapour(.08*q).g-.5);
       let occ=smoothstep(-.73,.54,e);
       let open=smoothstep(.0,.5,-wsHead(p+light*19.7));
       hazeRay+=.125*open*(1.-occ);
    }
 }
 let stride=(cut.y-cut.x)/52.;
 var tr=1.;
 var result=ZERO;
 for(var j=0;j<52;j++){
    let d=cut.x+(f32(j)+rand)*stride;
    let p=ro+d*rd;
    let base=wsHead(p);
    if(base< -1.72){continue;}
    let cell=(p+.37*vec3f(.78*p.y,-.35*p.x,.5*p.z))*vec3f(.047,.054,.047)+vec3f(.319,-.013,.493);
    let wave=vapour(cell);
    let edge=vapour(cell*2.82+.087*wave.gbr);
    let fray=vapour(cell*6.66+.11*edge.rba-.096*wave.rbg);
    let u=base+.36*(fray.g-.5)+2.17*(wave.r-.5)+.732*(wave.g-.5)+1.08*(edge.b-.5)+.347*(edge.g-.5);
    let mass=smoothstep(-.27,.68,u)*smoothstep(1.73,5.17,d);
    if(mass<.002){continue;}
    let back=wsStormLight(p,light);
    let occlusion=exp(-.267*max(.0,u));
    let powder=.62+.63*(1.-exp(-mass*3.44));
    let crest=exp(-1.09*abs(u));
    let silver=.791*back+.413*crest*sqrt(back);
    let glow=powder*(.53+1.976*milk+6.6*blaze+flare*3.86);
    let direct=glow*silver*honey;
    let ambient=mix(vec3f(.021,.031,.071),vec3f(.146,.224,.375),turn);
    let bounce=ambient*(.77+.89*occlusion+.91*crest)+vec3f(.068,.032,.031)*crest;
    let depth=1.-exp(-.0093*d);
    let haze=deep+.244*sunset+.611*radiance;
    let col=mix(direct+bounce,haze,depth);
    let a=1.-exp(-1.67*stride*mass);
    result+=tr*a*col;
    tr*=1.-a;
    if(tr<.009){break;}
 }
 let rays=hazeRay*milk*vec3f(.285,.135,.027)*(1.-.941*vault);
 return result+tr*sky+rays*(.467+.531*tr);
}

fn wsCanopy(rd:vec3f,rand:f32,background:vec3f,t:f32)->vec3f{
 let dawn=1.-smoothstep(145.3,154.84,t);
 let through=smoothstep(144.29,146.83,t)*(1.-smoothstep(154.17,156.93,t));
 let platform=smoothstep(150.3,152.38,t)*(1.-smoothstep(155.02,156.54,t));
 let cloudLevel=-.397-1.7*(1.-platform);
 let origin=c.eye.xyz;
 let horizon=sat(dot(rd,c.sun.xyz));
 let horizonBand=exp(-s2(rd.y*6.13));
 let gold=mix(vec3f(.413,.743,1.04),vec3f(1.87,.651,.194),dawn);
 let ambient=mix(vec3f(.032,.086,.173),vec3f(.113,.049,.112),dawn);
 let z=pow(horizon,8.);
 let rayleigh=(.023+.251*horizonBand+.041*horizon)*gold;
 let distanceFog=mix(vec3f(.167,.319,.561),vec3f(.983,.341,.21),dawn);
 var sky=mix(background,ambient+rayleigh+gold*z*.413+distanceFog*horizonBand*.513,
             through*(.73+.27*smoothstep(-.27,.0,rd.y)));
 let sunGlory=exp(-11.*length(rd-c.sun.xyz));
 sky+=gold*through*(sunGlory*2.7+.3*z);
 if(through<.001){return sky;}
 let interval=intersectBox(origin,rd,vec3f(-47.,-7.9,-51.),vec3f(47.,3.,41.),54.);
 if(interval.y<=interval.x){return sky;}
 var light=ZERO;
 var tr=1.;
 let steps=28;
 let ds=(interval.y-interval.x)/f32(steps);
 let motion=vec3f(1.26*(t-152.),.0,.0);
 for(var i=0;i<steps;i++){
   let stepT=interval.x+(f32(i)+rand)*ds;
   let p=origin+rd*stepT;
   let section=length(p.xz);
   let flow=(p+motion)*vec3f(.031,.037,.031);
   let wall=smoothstep(3.,16.,section);
   let level=cloudLevel-1.06+wall*1.93;
   let height=p.y-level;
   if(height>3.9 || height< -6.){continue;}
   let rolls=vapour(flow*.7+vec3f(.27,.46,.17));
   let detail=vapour(.37+.491*flow+.075*rolls.gra);
   let curve=vapour(1.34*flow+.129*rolls.bgr+.076*detail.grb);
   let billow=1.34*rolls.g+.83*detail.b+.611*curve.r-1.287;
   let cap=mix(.57+billow*.75,3.8*billow,wall);
   var up=cap-height;
   if(up<-.53){continue;}
   let small=vapour(flow*5.36+.127*curve.brg);
   up+=.547*(small.g-.5)+.19*(small.r-.5);
   let sigma=smoothstep(-.36,.63,up)*smoothstep(-5.3,-1.25,height);
   let weight=1.-exp(-ds*sigma*1.31);
   let peek=vapour((flow+c.sun.xyz*.044)*.7+vec3f(.27,.46,.17));
   let cover=sat(.57+1.61*(rolls.g-peek.g)+.37*(curve.r-.5));
   let lit=exp(-max(.0,up)*1.14)*(.31+.87*cover);
   let powder=.28+.94*(1.-exp(-4.81*sigma));
   let sun=gold*(.117+lit*.83+z*(.29+1.04*lit))*powder;
   let shaded=ambient*(1.68+.54*cover);
   let glow=mix(shaded+sun,distanceFog,1.-exp(-.027*stepT));
   light+=tr*weight*glow;
   tr*=1.-weight;
   if(tr<.01){break;}
 }
 sky=mix(sky,light+sky*tr,through);
 if(rd.y<-.01 && platform>.0){
    let u=(cloudLevel-origin.y)/rd.y;
    let surface=origin+u*rd;
    let veils=wsTissue((surface.xz+motion.xz)*.071,.0);
    let extent=1.-smoothstep(4.3,8.,length(surface.xz));
    let offset=(veils.br-.5)*.045;
    let coord=surface+vec3f(offset.x,.0,offset.y);
    let alpha=platform*extent*step(.0,u);
    let tint=vec3f(.47,.67,.91)*(.537+.306*veils.r+.08*veils.b);
    let cloud=mix(sky,tint,.67);
    let occlusion=(testShade(coord)+testShade(coord+vec3f(.014,.0,-.013))+
      testShade(coord+vec3f(-.016,.002,.006)))*.33333;
    let occluded=mix(vec3f(.134,.197,.33),WHITE,occlusion);
    sky=mix(sky,cloud*occluded,alpha);
 }
 return sky;
}

fn wsVoyager(rd:vec3f,rand:f32,t:f32)->vec3f{
 // The traveller crosses one spiral. Its arms have the same physical
 // span before they enter the lens, underfoot, and as we leave the core.
 let crossArm=smoothstep(177.25,180.44,t);
 let bend=smoothstep(180.12,184.72,t);
 let slide=smoothstep(181.,189.46,t);
 let approach=max(.0,180.38-t);
 let run=max(.0,t-184.);
 let x=1.27+.613*(180.38-t)+.471*approach*approach-.193*run*run;
 let z=mix(1.71,-1.84,smoothstep(177.1,180.47,t))-.371*slide;
 let side=-.095+.317*slide;
 let tilt=-.073-.473*crossArm+.371*bend;
 let plane=-.033+tan(tilt)*(cos(side)*z+sin(side)*x);
 let center=vec3f(x,mix(plane,.077,smoothstep(178.59,180.34,t))+.261*bend,z);
 let angle=-.271+.081*(t-177.);
 let localEye=wsYaw(wsTilt(wsYaw((c.eye.xyz-center)/5.39,side),tilt),angle);
 let dir=wsYaw(wsTilt(wsYaw(rd,side),tilt),angle);
 let field=wsStars(rd,vec3f(-.29,.87,-.015));
 let bg=vec3f(.0013,.003,.0097)+field*(1.68-.957*crossArm);
 if(t>189.87){return bg;}
 return swGalaxy(localEye,dir,rand,bg);
}
// The shore belongs to the lower world, not to the ringed planet.
// Work in lunar radii. The ship approaches the limb obliquely, cresting
// before it descends. Both sets share the exact same sphere and weather.
fn swArchipelago(n:vec3f)->vec3f{
 let basin=vapour(n*.091+vec3f(.241,.539,.714));
 let mass=vapour(n*.169+.067*basin.bgr);
 let islands=vapour(n*.433+.171*mass.rgb);
 let rock=vapour(n*1.783+.127*islands.brg);
 let crests=vapour(n*6.831+.139*rock.agr);
 let silt=vapour(n*21.91+.237*crests.brg);
 // The mountain chain ends at a polar gulf. This long sea is the
 // underside of the closing arc as we pass over the archipelago.
 let inlet=length(n.xz-vec2f(-.13,.061)+.231*(islands.rb-.5));
 let gulf=exp(-s2(inlet*2.41))*smoothstep(.34,.81,n.y);
 let soil=.419*basin.r+.297*mass.g+.159*islands.r+.116*rock.g+
          .061*crests.b+.028*silt.r-.213*gulf;
 let fault=abs(2.*rock.b-1.);
 let ribs=.341*crests.r+.217*silt.g+.231*islands.b+.171*fault;
 return vec3f(soil,ribs,.66*mass.r+.34*basin.b);
}
fn swMoonCloud(n:vec3f)->vec2f{
 // Sheared cirrus belts and a spiral of open water under a cyclone.
 let pole=normalize(vec3f(-.481,.817,.417));
 let polar=dot(pole,n);
 let ring=n-pole*polar;
 let radius=length(n-pole);
 let turn=4.3*exp(-s2(4.14*radius));
 let wind=pole*polar+ring*cos(turn)+cross(pole,ring)*sin(turn);
 let flow=wsYaw(wind,.747*wind.y+.213*sin(3.41*wind.y));
 let air=vapour(flow*.117+vec3f(.71,.291,.514));
 let wake=vapour(flow*vec3f(.291,.73,.331)+.136*air.bgr);
 let spiral=vapour(flow*vec3f(.91,2.13,.731)+.231*wake.gbr);
 let plumes=vapour(n*3.13+.117*spiral.rba);
 let grain=vapour(n*13.97+.123*plumes.bgr);
 let veil=.171*air.r+.387*wake.r+.263*spiral.g+.159*plumes.b+.084*grain.r;
 let storm=.087*exp(-s2((radius-.137)*9.31))-.373*exp(-s2(31.*radius));
 return vec2f(smoothstep(.551,.713,veil+storm),smoothstep(.613,.761,veil+storm));
}
fn wsCoast(rd:vec3f,t:f32,background:vec3f)->vec3f{
 // The last sweep is the tangent of the shore at sea level. The long
 // blue arc is visible below the giant long before we enter the air.
 let tilt=smoothstep(187.81,194.11,t);
 let follow=smoothstep(185.84,188.41,t)*(1.-smoothstep(191.07,193.66,t));
 let bearing=.836*(1.-smoothstep(184.43,187.61,t))+1.193-1.029*tilt+.215*follow;
 let tall=select(.0,1.,c.resolution.x<c.resolution.y);
 let gate=tall*(1.-smoothstep(189.47,192.34,t));
 let phase=bearing-1.506+.107*smoothstep(187.14,189.2,t)-.197*smoothstep(189.21,191.6,t)+.041*gate;
 let low=smoothstep(190.17,192.61,t);
 let deep=smoothstep(191.31,192.67,t);
 let h=.000031+5.73*pow(max(.0,(192.71-t)/3.73),4.17);
 let d=1.+h;
 let radius=asin(1./d);
 let edge=-.053-.041*smoothstep(188.38,189.97,t)+.089*low-.121*gate
          -.041*smoothstep(190.17,191.61,t)*(1.-smoothstep(191.71,192.34,t));
 let down=radius-edge;
 let center=d*vec3f(cos(phase)*cos(down),-sin(down),sin(phase)*cos(down));
 let along=dot(rd,center);
 if(along<=.0){return background;}
 let tangent=rd*along-center;
 let q=length(tangent);
 let aa=.61*max(.003,sqrt(h*(2.+h)))/c.lens.x;
 let rimScale=max(.00001,.018*min(1.,h*1.67));
 if(q>1.+7.*rimScale+aa){return background;}
 let height=sqrt(max(.0,1.-q*q));
 let hit=h*(2.+h)/max(.000001,along+height);
 let n=normalize(hit*rd-center);
 let sun=normalize(mix(vec3f(-.241,.653,.719),vec3f(.743,.266,-.693),low));
 let daylight=dot(n,sun);
 let dawn=smoothstep(-.097,.231,daylight);
 let light=mix(vec3f(.017,.041,.107),vec3f(1.17,.837,.541),dawn);
 let ion=mix(vec3f(.023,.361,1.39),vec3f(.57,1.17,1.93),dawn);
 let sunset=vec3f(1.14,.531,.267);
 let upper=mix(ion,sunset,low)*(.127+.779*dawn)*(1.-smoothstep(191.23,192.09,t));
 let limb=upper*exp(-abs(q-1.)/rimScale*1.17);
 let exterior=background+limb;
 if(q>=1.+aa){return exterior;}
 let terrain=swArchipelago(n);
 let coast=smoothstep(.553,.566,terrain.x);
 let reef=smoothstep(.517,.554,terrain.x);
 let peaks=smoothstep(.573,.671,terrain.x+terrain.y*.041);
 let shallows=mix(vec3f(.014,.079,.243),vec3f(.041,.407,.551),reef);
 let sea=shallows*(.57+terrain.z*.79);
 let sand=mix(vec3f(1.01,.687,.341),vec3f(.541,.193,.069),peaks);
 let rock=sand*(.13+1.81*terrain.y);
 let glint=pow(sat(dot(normalize(sun-rd),n)),117.);
 let earth=mix(sea+glint*terrain.y*vec3f(1.14,.86,.716),rock,coast);
 let shadow=swMoonCloud(normalize(n+.012*sun));
 let cloud=swMoonCloud(normalize(n-.0047*rd/max(.16,height)));
 let cloudColor=vec3f(1.14,1.24,1.31)*(.631+.416*cloud.y);
 let body=mix(earth*(1.-.714*shadow.x),cloudColor,.913*cloud.x);
 let sunlight=(.091+.947*pow(sat(daylight),.73))*light+vec3f(.046,.063,.093);
 let mantle=body*sunlight+ion*(.047+.24*p5(1.-height));
 let fog=mix(vec3f(.397,.249,.293),vec3f(.557,.383,.369),deep);
 let air=mix(mantle,fog,(.861+.136*deep)*smoothstep(190.81,192.07,t));
 return mix(air+limb,exterior,smoothstep(1.-aa,1.+aa,q));
}
fn wsPlanetRay(rd:vec3f,t:f32)->vec3f{
 let turn=smoothstep(187.81,194.11,t);
 let follow=smoothstep(185.84,188.41,t)*(1.-smoothstep(191.07,193.66,t));
 let east=-.836*(1.-smoothstep(184.43,187.61,t));
 return wsTilt(wsYaw(rd,east-1.193+1.029*turn-.215*follow),.17-.095*turn);
}
fn wsLanding(rd:vec3f,t:f32)->vec3f{
 let mist=smoothstep(190.17,196.71,t);
 let warm=smoothstep(212.55,225.71,t);
 let h=sat(rd.y);
 let horizon=exp(-h*7.13);
 let scattered=pow(sat(dot(rd,normalize(vec3f(.751,.149,-.697)))),8.);
 let nights=1.-smoothstep(.0,.53,mist)*(1.-h*.93);
 let silvery=vec3f(.006,.036,.096)+.61*wsStars(rd,vec3f(.361,.807,-.21))*nights;
 let climate=mix(vec3f(.031,.067,.196),vec3f(.077,.22,.441),warm);
 let sky=mix(silvery,climate,mist*.91);
 let light=mix(vec3f(1.61,.617,.294),vec3f(1.84,.937,.387),warm);
 let advance=smoothstep(187.13,192.34,t);
 let base=wsFirstLight(wsPlanetRay(rd,t),sky,advance,mist*.63);
 let sunset=mix(vec3f(.911,.509,.421),vec3f(1.31,.86,.491),warm);
 let air=1.-exp(-.229*mist/(.117+2.01*h));
 var col=mix(base,sunset*(.117+horizon)+climate*.37,air);
 let st=rd.xz/(h+.123)+.073*rd.xy+vec2f(.0071*t,.003*t);
 let warp=wsTissue(st*.054,.67);
 let high=wsTissue(st*vec2f(.313,.147)+.19*warp.gb,.86);
 let haze=wsTissue(st*.49+.161*warp.br+.18*high.rg,.184);
 let depth=warp.r*.43+high.r*.31+haze.b*.26;
 let w=smoothstep(.573,.739,depth)*(.61-.493*smoothstep(.04,.23,h));
 let cloud=light*(.081+.97*scattered+.393*horizon)*(.47+.57*high.g);
 col=mix(col,cloud,w*mist*smoothstep(.0,.056,h));
 col+=light*scattered*(.03+.177*mist);
 col+=smoothstep(192.38,193.64,t)*voyageCorona(rd,normalize(vec3f(.738,.146,-.656)),.023,light);
 col+=smoothstep(192.38,193.64,t)*voyageCorona(rd,normalize(vec3f(.821,.233,-.632)),.0097,vec3f(.39,.67,1.17));
 return mix(col,vec3f(.557,.383,.369),.86*mist*(1.-smoothstep(-.19,.041,rd.y)));
}
// BODY
 let ghostSample=textureLoad(directTex,xy,0);
 let echoRay=ghostSample.w<-.00001 && d<.99999995;
 if(c.fx.w>=42. && (d>=.99999995 || echoRay)){
   let t=c.eye.w;
   if(c.fx.w==42.){
      let hi=wsOrbit(ray,t);
      let lift=smoothstep(144.29,145.92,t);
      let cold=smoothstep(149.51,152.38,t);
      var upper=hi;
      if(cold<1. && lift>0.){upper=wsCloudsAtDusk(ray,rand,t);}
      if(cold>0.){upper=mix(upper,wsCanopy(ray,rand,hi,t),cold);}
      col=mix(col,upper,lift);
   }else if(c.fx.w==43.){
      let solar=c.aux[1].y;
      let star=normalize(vec3f(.813,.226,-.584));
      let radius=.062+.201*solar;
      let background=wsOrbit(ray,t);
      col=background;
      if(solar>.0){
         col=mix(background,voyageGiant(ray,star,radius,background),smoothstep(.0,.617,solar));
      }
   }else if(c.fx.w==44.){
      col=wsVoyager(ray,rand,t);
      if(t>184.){
        col=wsFirstLight(wsPlanetRay(ray,t),col,smoothstep(187.13,192.34,t),.0);
      }
      if(t>189.87){
        let air=wsLanding(ray,t);
        col=mix(col,air,smoothstep(189.87,191.48,t));
      }
   }else{
      col=wsLanding(ray,t);
   }
   if(t>185.37 && t<193.38 && (c.fx.w==44. || c.fx.w==45.)){
      col=wsCoast(ray,t,col);
   }
   if(echoRay){
      let a=textureLoad(normalsTex,xy,0).rgb*2.-1.;
      let r=ray-.071*a;
      let scattered=wsStars(normalize(r),vec3f(-.29,.87,-.015));
      let optic=-ghostSample.w;
      let streak=step(.931,optic);
      let sunlit=1.+.94*smoothstep(167.3,170.1,c.eye.w)*(1.-smoothstep(174.,176.,c.eye.w));
      let vault=col/(1.+col*.913*sunlit*(1.-streak));
      col=ghostSample.rgb/sunlit+optic*(vault+.174*scattered*(1.-streak));
   }
 }
 if((c.fx.w==42. || c.fx.w==43.) && c.eye.w>154. && c.eye.w<160.43){
    let t=c.eye.w;
    let drum=vec3f(.378+.68*(296.083-c.aux[0].y),1.091,.0);
    let axis=vec3f(.906,.0,-.423);
    let direct=dot(ray,axis);
    let posRay=dot(drum-c.eye.xyz,axis)/direct;
    if(posRay>.0 && posRay<dist+.017){
       let p=c.eye.xyz+ray*posRay-drum;
       let st=vec2f(.423*p.x+.906*p.z,p.y);
       let trigger=smoothstep(154.7,157.41,t)*(1.-smoothstep(158.11,159.84,t));
       let h=length(st);
       let angle=atan2(st.y,st.x);
       let ripple=.5+.5*cos(angle*97.+t*11.3);
       let scan=.5+.5*sin(st.y*318.-13.41*t+st.x*1.1);
       let edge=1.-smoothstep(1.19,1.321,h);
       let heat=exp(-s2((t-157.719)*3.76));
       let trail=exp(-s2(9.1*(h-1.27*smoothstep(157.49,158.066,t))));
       let burst=.61*exp(-s2(4.72*h))+.341*trail;
       let cold=vec3f(.093,.769,1.634);
       let warm=vec3f(2.21,1.14,.391);
       let glow=exp(-9.01*abs(h-1.32));
       let arc=glow*(.17+.157*ripple+.063*cos(31.73*angle-.93*t));
       let focus=pow(.5+.5*cos(angle*39.-.83*t),17.);
       let energy=exp(-s2(11.*(st.y+1.23-2.36*smoothstep(157.16,158.37,t))));
       let trace=.013+.016*scan+.04*focus+.127*energy;
       col+=trigger*(cold*(arc+trace*edge)+warm*heat*edge*(burst+.106+.196*energy));
    }
 }
 if(c.fx.w>=45. && d<.99999995 && pos.z<-1.24 && pos.y<-.147 && (c.fx.w==45. || pos.y>-.874)){
   let n=normalize(textureLoad(normalsTex,xy,0).xyz*2.-1.);
   if(n.y>.74){
      let reflected=reflect(ray,n);
      let rd=normalize(mix(reflected,vec3f(ray.x,-ray.y,ray.z),.39));
      let glints=wsFirstLight(wsPlanetRay(rd,c.eye.w),ZERO,1.,1.);
      let fresnel=pow(1.-sat(dot(n,-ray)),3.);
      col+=glints*(.11+.47*fresnel)*exp(-.016*dist);
   }
 }
 if(c.fx.w==45. && dist>2.36){
   // The projected hill casts a shadow across the water. As he closes
   // the image with his palm the real reflected sunshine comes back.
   let dusk=smoothstep(204.38,205.81,c.eye.w)*(1.-smoothstep(207.31,208.26,c.eye.w));
   let dark=col*vec3f(.061,.154,.353)/(1.+col*.64);
   col=mix(col,dark,dusk*smoothstep(2.36,3.8,dist));
 }
