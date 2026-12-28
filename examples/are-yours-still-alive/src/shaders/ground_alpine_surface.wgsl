// BODY
if tag==324.{
    let here=s.p;
    let reflected=here.y<c.aux[2].x;
    let mnt=select(here,vec3f(here.x,2.*c.aux[2].x-here.y,here.z),reflected);
    let stone=veil(mnt*.0102);
    let grain=veil(mnt*.061+.153*stone.rgb);
    let shard=etch(mnt.xy*vec2f(.017,.041)+mnt.z*.019+.034*stone.rg,1.76);
    let norm=normalize(select(n,n*vec3f(1.,-1.,1.),reflected)+
                        (stone.rgb-.5)*.136+(grain.rgb-.5)*.217+(shard.rgb-.5)*.141);
    let shoulder=.73*norm.y+.217*stone.b+.121*grain.g+.143*shard.r;
    let pack=smoothstep(.57,.823,shoulder)*smoothstep(27.,121.,mnt.y+17.*stone.r);
    let direct=sat(dot(norm,c.sun.xyz))*s.uv.x;
    let ambient=mix(vec3f(.0017,.0034,.0071),vec3f(.0093,.0186,.034),norm.y*.41+.591);
    let diffuse=mix(vec3f(.014,.028,.052),vec3f(.181,.251,.383),pack);
    let light=(diffuse*direct+ambient*(1.+2.13*pack))*(.49+.727*s.uv.y);
    let glow=vec3f(1.,.317,.14)*smoothstep(91.,173.,mnt.y)*direct*pack*.039;
    let solar=select(.73,1.71,c.fx.w==321.);
    return Buffers(vec4f((glow+light)*solar,1.),vec4f(norm*.5+.5,1.));
}
if tag==325.{
    let p=vec3f(s.p.x,abs(s.p.y-c.aux[2].x),s.p.z);
    let high=veil(p*.039);
    let leaf=veil(p*.27);
    let tone=mix(vec3f(.0014,.0028,.0063),vec3f(.0047,.0084,.0127),sat(n.y));
    let evening=sat(dot(n,normalize(vec3f(-.67,.43,.237))));
    let tint=vec3f(.011,.016,.027)*evening*sat(.51+high.b-leaf.r);
    return Buffers(vec4f((tone+tint)*(.377+.651*s.ao),1.),vec4f(n*.5+.5,.91));
}
if tag>=326. && tag<=328.{
    let grains=veil(s.p*1.461);
    let pattern=veil(s.p*.577+grains.rgb*.091);
    let fissure=inlay(s.p.xz*.715+s.p.y*.791+pattern.gr*.061);
    let mineral=.71*fissure.r+.29*grains.b;
    let facet=exp(-s2(19.*(mineral-.443)));
    let roughRock=tag==326.;
    n=normalize(n+(grains.rgb-.5)*.433+(fissure.rgb-.5)*.614+facet*(pattern.rgb-.5)*.57);
    base*=.247+.29*pattern.b+.491*mineral+.438*grains.r-.147*facet;
    rough=select(.874,.51+.316*pattern.r,roughRock);
    if tag==328.{ base*=.61+.247*patina.r; }
}
if tag>=329. && tag<=332.{
    // Fractured, carbonised bark. Heat breaks through at split ends and
    // flares propagate through the bed of coals as the updraught pulses.
    let p=s.p-c.aux[1].xyz;
    let bark=veil(s.p*.84);
    let roughness=veil(s.p*4.11+bark.rgb*.116);
    let vein=inlay(s.p.xy*vec2f(.71,.331)+s.p.z*.537+.02*roughness.rb);
    let crevice=.71*vein.r+.16*bark.g+.13*roughness.r;
    let thin=exp(-s2(41.*(crevice-.537)));
    let flicker=veil(vec3f(p.xz*.77,c.eye.w*.311)+.1*bark.brg);
    let firebed=1.-smoothstep(.067,.41,length(p.xz));
    let light=mix(vec3f(.97,.034,.001),vec3f(1.,.467,.047),pow(flicker.g,2.1));
    let ash=vec3f(.074,.05,.04)*(.21+.437*vein.g+.81*roughness.r);
    let hot=(.04+4.3*thin+.781*roughness.b)*(.143+1.42*flicker.b)*firebed;
    let live=select(.771,2.677,tag==332.);
    let col=ash*(.217+.491*firebed)+light*hot*live;
    return Buffers(vec4f(col,1.),vec4f(n*.5+.5,.973));
}

if tag==333. || tag==334.{
    let weave=inlay(s.uv*vec2f(2.71,1.19)+.3*ob.m[3].xz);
    let hair=veil(s.p*4.29);
    let crack=veil(s.p*1.71+.1*hair.gbr);
    let wet=tag==333.;
    base*=.43+.377*weave.g+.411*crack.r+.217*hair.g;
    n=normalize(n+(weave.rgb-.5)*.367+.247*(hair.rgb-.5));
    rough=select(.79,.461,wet)+.179*crack.g;
}
if tag==335.{
    let spot=veil(s.p*3.71);
    let rim=pow(sat(1.-dot(n,V)),3.);
    let ember=sat(dot(n,normalize(c.aux[1].xyz-s.p)));
    base*=.843+.196*spot.r+.11*spot.g;
    n=normalize(n+.063*(spot.rgb-.5));
    base+=rim*ember*vec3f(.041,.011,.002);
}
if tag==336. || tag==337.{
    let fromFire=c.lamps[0].xyz-s.p;
    let key=normalize(fromFire);
    let strand=tag==337.;
    let reach=sat(dot(key,-V));
    let facing=dot(n,key);
    let rim=pow(sat(1.-abs(dot(V,n))),2.17);
    let incidence=select(sat(.23+.71*facing),sqrt(sat(1.-s2(facing))),strand);
    let hot=c.lamps[1].rgb/(.133+dot(fromFire,fromFire));
    let fibre=.33+.73*s.uv.y+.48*pow(s.uv.y,7.);
    let through=lampVisibility(0,s.p+.0017*n);
    let light=(.164+.836*through)*(.571*incidence+.136*reach+rim*.246);
    let amber=base*hot*light*(.217+.227*s.uv.x);
    let frost=base*vec3f(.019,.036,.064)*(.491+.671*sat(n.y));
    let sheen=(.041*reach+rim*.027)*s.uv.x*hot*pow(sat(.861+facing*.117),4.);
    let wool=(amber+frost+sheen)*fibre*mix(.4,1.,sat(s.ao));
    return Buffers(vec4f(wool,1.),vec4f(n*.5+.5,.71));
}
