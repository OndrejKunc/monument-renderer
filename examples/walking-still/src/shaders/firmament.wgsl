// Angular spectra for the same strip of the Milky Way, first seen upside
// down. The projection is fixed to a celestial pole, not to the dolly.
fn wsRand(p:vec2f)->vec3f{
 var v=fract(p.xyx*vec3f(.1031,.1030,.0973));
 v+=dot(v,v.yzx+33.33);
 return fract((v.xxy+v.yzz)*v.zyx);
}
fn wsSpectrum(t:f32)->vec3f{
 let ice=mix(vec3f(.36,.571,1.),vec3f(.812,.942,1.),smoothstep(.0,.54,t));
 return mix(ice,vec3f(1.,.51,.19),smoothstep(.57,1.,t));
}
fn wsSalts(plane:vec2f,scale:f32,sigma:f32,f:f32,density:f32)->vec3f{
 let st=plane*scale;
 let id=floor(st);
 let dice=wsRand(id);
 if(dice.z>density){return ZERO;}
 let uv=(fract(st)-.157-.686*dice.xy)/scale;
 let k=hash(dice.x*7.16+dice.y*.411);
 let p=.376+1.23*k+6.46*pow(k,9.)+23.2*pow(k,58.);
 let w=sigma*(.66+.493*k);
 let m=s2(w)+s2(.554/f);
 let r2=dot(uv,uv)/m;
 let flux=s2(w)/m;
 var peak=exp(-r2)+.052/s2(1.+r2*.166);
 if(k>.88 && scale<68.){
    let d=spin(.152)*uv*inverseSqrt(m);
    let r=length(d);
    let edge=min(abs(d.y),abs(.8660254*abs(d.x)-.5*abs(d.y)));
    let glint=.097*exp(-.173*r-2.67*edge);
    let taper=1.-smoothstep(.092,.16,length(uv)*scale);
    peak+=(.034*exp(-.274*r)+.002*exp(-.111*r)+glint)*taper*smoothstep(.88,1.,k);
 }
 return peak*p*flux*wsSpectrum(hash(21.3*dice.y+4.71*dice.z));
}
fn wsPowder(uv:vec2f,f:f32)->vec3f{
 let mag=f/(1.+.25*dot(uv,uv));
 var gems=.953*wsSalts(uv+vec2f(.3,.61),23.,.000633,mag,.38);
 gems+=.83*wsSalts(spin(.531)*uv,61.,.000361,mag,.42);
 gems+=.584*wsSalts(uv-vec2f(.983,.2),127.,.000244,mag,.501);
 gems+=.289*wsSalts(spin(2.13)*uv+vec2f(.527,.143),253.,.000147,mag,.49);
 gems+=.147*wsSalts(spin(1.31)*uv-vec2f(3.21,.721),439.,.000109,mag,.53);
 return gems;
}
fn wsTissue(uv:vec2f,lod:f32)->vec4f{
 return textureSampleLevel(field,smoothRep,uv,lod);
}
fn wsDust(dir:vec3f,pole:vec3f)->vec4f{
 let lat=dot(dir,pole);
 let cloud=vapour(.435*dir+vec3f(.49,.27,.11));
 let warp=dir*.736+.124*(cloud.rgb-.5);
 let mass=vapour(warp+vec3f(.014,.52,.153));
 let soot=vapour(warp*2.347+.061*(mass.rbg-.5));
 let shards=vapour(warp*7.641+.12*cloud.bgr);
 let uv=dir.xy*.617+dir.z*vec2f(-.37,.19)+.047*mass.bg;
 let fine=wsTissue(uv,.13);
 let ridge=lat+.149*(mass.r-.5)+.063*(soot.b-.5);
 let primary=exp(-s2(6.*ridge));
 let envelope=exp(-3.87*abs(lat));
 let stamp=.43*cloud.g+.26*mass.r+.187*soot.b+.083*shards.r+.04*fine.b;
 let fissure=1.-smoothstep(.003,.121,abs(ridge-.12*(cloud.r-.5)));
 let dark=pow(sat(.69*soot.r+.28*cloud.r+.198*shards.b+.171*fine.b),3.1);
 let tr=exp(-dark*(.69+2.67*envelope+6.04*fissure));
 let knots=pow(sat(stamp+.097*shards.g),3.73);
 let region=smoothstep(.32,.68,.57*cloud.r+.43*mass.b);
 let tint=mix(vec3f(.071,.369,.943),vec3f(.987,.303,.094),region);
 let energy=(.026+knots)*(1.13+.117*shards.a+1.11*fine.g);
 let band=(.008*envelope+.231*primary)*energy;
 let light=band*mix(tint,vec3f(1.,.819,.651),primary*.47);
 let glow=knots*tint*(.014+.037*envelope+.064*primary);
 let octave=wsTissue(uv*1.41+.153*mass.rg+.019*shards.gb,.1);
 let down=wsTissue(uv*6.631+.019*octave.br+.078*shards.gr,.6);
 let fibre=.67*octave.r+.21*down.r+.12*down.g-.5;
 let lane=exp(-s2(24.*(ridge+.061*fibre-.044*shards.a)));
 let sootLight=.24+.84*sat(1.-lane*sat(.79+2.3*fibre))+.271*octave.b;
 let h=vec3f(.17,.013,.024)*primary*pow(sat(.25*octave.b+.71*shards.b+.44*fibre),4.);
 let gas=(light+glow)*tr*sootLight*(1.+1.26*fibre)+h*(.17+.59*tr);
 return vec4f(gas,sat((.51+.79*primary+.51*envelope)*(.27+.77*tr)*sootLight));
}
fn wsStars(rd:vec3f,pole:vec3f)->vec3f{
 let uv=2.*rd.xy/max(.063,1.-rd.z);
 let cloud=wsDust(rd,normalize(pole));
 return wsPowder(uv,c.lens.x)*cloud.w+cloud.xyz;
}
fn wsGlare(delta:vec2f)->f32{
 let x=abs(delta.x);let y=abs(delta.y);
 return exp(-34.*length(delta))+.21*exp(-317.*y-10.*x)+.057*exp(-51.*y-3.1*x);
}

// Blue Marble. Tilt the globe against the walking axis. The atlas holds
// land and ocean reflectance in RGB and fractional cloud cover in alpha.
// ATLAS_IN_LIGHT
fn wsGlobe(rd:vec3f,centre:vec3f,r:f32,sun:vec3f,atmosphere:f32,background:vec3f)->vec3f{
 let b=dot(centre,rd);
 let z=centre-b*rd;
 let q=length(z)/r;
 if(b<0.||q>1.55){return background;}
 let h=sqrt(sat(1.-q*q));
 let n=normalize(-z/r-rd*h);
 let incidence=dot(n,sun);
 let day=sat(incidence*.86+.17);
 let rayleigh=vec3f(.103,.367,1.10)*(.31+1.1*day);
 let edge=sqrt(max(.0,1.-r*r));
 let altitude=max(.0,edge-b);
 let outer=(exp(-52.*max(.0,q-1.))+.043*exp(-10.*max(.0,q-1.)))*
           exp(-.041*altitude/(edge+.003))*smoothstep(.0,min(.167,.989*edge),b);
 let shell=rayleigh*outer*atmosphere;
 if(q>1.){return background+shell;}
 // Tilt the pole away from the near horizon. Longitude wraps, latitude
 // must never wrap into the opposite cap of the satellite map.
 let orbit=c.fx.w>=42.;
 let st=spin(select(.27,-.093,orbit))*n.xy;
 let p=normalize(vec3f(st.x,spin(select(0.,.819,orbit))*vec2f(st.y,n.z)));
 let uv=vec2f(fract(.482+atan2(p.x,p.z)/TAU+.00031*c.eye.w),
              clamp(.5-asin(clamp(p.y,-1.,1.))/PI,.00027,.99973));
 let shape=textureSampleLevel(atlas,linearAtlas,uv,clamp(log2(368./max(1.,r*c.lens.x)),.0,5.));
 let ground=pow(shape.rgb,vec3f(1.86))*vec3f(1.08,1.18,1.39);
 let water=1.-smoothstep(.018,.138,ground.r);
 let spec=pow(sat(dot(normalize(sun-rd),n)),118.)*water;
 let base=wsTissue(uv*43.2,.43);
 let tufts=wsTissue(uv*137.1+.23*base.rg,.17);
 let high=wsTissue(uv*732.3+.19*tufts.gb,.51);
 let depth=.377*(base.b-.5)+.47*(tufts.g-.5)+.26*(high.r-.5);
 let cloudMap=mix(shape.a,.53,smoothstep(.914,.989,abs(p.y)));
 let clouds=smoothstep(.09,.793,cloudMap+smoothstep(.62,.943,r)*depth);
 let cloudSun=vec3f(.91,.952,1.)*clouds*(1.08+.5*cloudMap+.46*depth);
 let tint=mix(vec3f(1.,.51,.201),vec3f(1.14,1.21,1.33),smoothstep(-.045,.297,incidence));
 let albedo=mix(ground*1.66+vec3f(.0,.024,.081)+vec3f(1.23,.84,.47)*spec,cloudSun,clouds);
 let body=albedo*(day*tint+.018)+rayleigh*(.076+.28*p5(1.-h))*atmosphere;
 return mix(body,background,smoothstep(.996,1.,q))+shell*exp(-4.3*h);
}
