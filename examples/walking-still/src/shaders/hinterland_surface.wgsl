// The last passes see a sun shadow at kilometre scale. The light sweep
// in the ground mesh stores that occlusion independently of the two actors.
// A single advancing ignition. A summit and its streets share a clock
// with the small reflected pool of light beneath them.
fn hlTorch(st:vec2f)->vec2f{
    let reach=sat(log(max(1.,(st.x+8.)/46.))*.318);
    let wave=.071*sin(st.y/(st.x+8.)*13.9+.43*reach)+.041*sin(.087*st.x+.161*st.y);
    let age=c.eye.w-223.133-2.013*pow(reach,1.091)-wave;
    let rise=smoothstep(-.067,.169,age);
    let halo=exp(-s2(6.31*(age-.171)));
    return vec2f(rise,halo);
}
fn hlGold(tint:f32)->vec3f{
    let amber=mix(vec3f(1.0,.173,.027),vec3f(1.,.701,.231),sat(tint));
    return mix(amber,vec3f(.311,.76,1.),smoothstep(1.,1.76,tint));
}


// BODY
 if(tag==571.){
    let shoulder=tex(q.xz*.0087+q.y*vec2f(.021,.013));
    let gneiss=rock(q*.247,n,13);
    let scree=rock(q*.043,n,3);
    let fracture=.74*gneiss.z+.39*scree.z+.141*(shoulder.r-.5);
    let ridge=pow(sat(n.y+.261*shoulder.b),1.571);
    let line=q.y+29.7*(shoulder.g-.5)+17.*scree.z;
    let snow=smoothstep(27.,121.,line)*(.21+.79*ridge);
    let moss=smoothstep(.57,.84,n.y)*(1.-smoothstep(-26.,11.,line));
    let rift=normalize(n+.383*scree.d+.41*gneiss.d);
    let facing=sat(dot(sun,rift));
    let shade=sat(dot(rift,normalize(vec3f(-.37,.734,-.68))));
    let dusk=mix(vec3f(.017,.027,.087),vec3f(.021,.071,.091),moss);
    let ice=vec3f(.211,.331,.546);
    let sky=mix(dusk,ice,snow)*(.337+.641*shade+.184*rift.y);
    let ruby=mix(vec3f(.374,.237,.174),vec3f(.811,.721,.594),snow);
    let flake=tex((q.zy-q.x*vec2f(.51,.69))*vec2f(.051,.371));
    let fracture2=.34*(flake.r-.5)+.19*(flake.b-.5);
    let bed=fracture2*(.33+.67*(1.-n.y));
    let skyward=pow(sat(dot(normalize(vec3f(.15,.83,-.917)),rift)),6.);
    let high=smoothstep(-29.,38.,q.y);
    let key=.67*uv.x*(.037+.861*facing)*(.29+1.013*high);
    let albedo=(sky*.516+ruby*c.key.rgb*key+
                vec3f(.187,.137,.129)*skyward*(.117+.59*snow))
                *max(.147,1.+4.13*fracture+.691*(shoulder.b-.5)+2.41*bed)*ao;
    let front=hlTorch(q.xz);
    let glow=uv.y*front.x*(.51+.65*front.y)*(.63+.731*shoulder.g);
    let spill=vec3f(.714,.217,.041)*glow;
    return GBuffer(vec4f(albedo+spill,.0),vec4f(rift*.5+.5,.859));
 }
 if(tag==572.){
    let front=hlTorch(q.xz);
    let lane=1.-smoothstep(.213,1.031,abs(uv.y));
    let seam=tex(q.xz*.17+.017*q.y);
    let braid=cos(113.37*uv.x+.617*uv.y+1.013*seam.g);
    let flare=pow(sat(.31+.64*seam.r+.241*braid),1.81);
    let brightness=front.x*(.481+.584*front.y)*ao*ao;
    let fire=hlGold(.4*seam.r+.617*front.y);
    let gold=(.23+1.61*flare)*(.17+.837*lane);
    let path=vec3f(.017,.023,.043)+fire*gold*brightness;
    return GBuffer(vec4f(path,.0),vec4f(n*.5+.5,.71));
 }
 if(tag==573.){
    let front=hlTorch(q.xz);
    let life=.941+.061*sin(61.*uv.x+5.73*c.eye.w);
    let glass=.16+1.83*pow(sat(dot(n,v)),4.31);
    let wick=front.x*(1.+.741*front.y)*uv.x*life*glass;
    let lantern=hlGold(uv.y+.431*front.y)*wick*ao*8.74;
    return GBuffer(vec4f(lantern+vec3f(.034,.026,.047),.0),vec4f(n*.5+.5,.64));
 }
 if(tag==574.){
    let front=hlTorch(q.xz);
    let turns=uv.y*39.+ao;
    let hue=fract(uv.y*211.71+.371);
    let tint=select(hue*.73,1.39+.31*uv.y,hue>.914);
    let plaster=mix(vec3f(.021,.027,.059),vec3f(.093,.084,.093),uv.y);
    let shafts=sat(.67+.34*dot(n,normalize(vec3f(.14,.37,-.79))));
    let tier=uv.x*ao*(6.283185/.721);
    let band=pow(sat(.541+.51*cos(tier+.371)),2.41);
    let louvers=.71+.39*cos(9.71*atan2(n.z,n.x)+turns);
    let gold=hlGold(tint+.274*front.y);
    let walls=smoothstep(.04,.31,uv.x)*(1.-smoothstep(.64,.74,uv.x));
    let roof=smoothstep(.82,.996,uv.x)*smoothstep(3.,8.,ao);
    let eaves=walls*(.13+2.94*band*louvers)+roof*1.67;
    let windows=eaves*front.x*(1.+.617*front.y)*(.74+.417*sin(turns));
    let building=shafts*(plaster+gold*windows);
    return GBuffer(vec4f(building,.0),vec4f(n*.5+.5,.631));
 }
 if(tag==575.){
    let front=hlTorch(q.xz);
    let ornate=sat(.5+.47*sin(8.*uv.y+.93*uv.x));
    let splines=pow(sat(.47+.53*cos(6.*uv.y-1.071*uv.x)),4.);
    let amber=hlGold(.731+.184*ornate);
    let face=pow(sat(dot(v,n)),1.731);
    let metal=vec3f(.047,.063,.078)*(.61+1.49*ornate+.511*face);
    var radianceHigh=metal;
    if(ao>.01){
       let tiers=cos(137.117*uv.x*ao);
       let levels=pow(sat(.51+.49*tiers),1.81);
       let lit=smoothstep(.03,.47,front.x-.463*uv.x);
       let shafts=hlGold(1.30+.24*ornate)*splines*(.17+.811*ao)*1.51;
       let beacon=4.31*smoothstep(.89,.97,uv.x);
       let windows=amber*(beacon+levels*(1.41+.97*ornate)*face);
       radianceHigh+=lit*(windows+shafts)*(.69+.47*front.y);
    }else{
       let flame=.17+.83*pow(sat(.5+.5*cos(107.*uv.y)),2.);
       radianceHigh+=front.x*flame*amber*smoothstep(.57,.84,uv.x)*1.97;
    }
    return GBuffer(vec4f(radianceHigh,.0),vec4f(n*.5+.5,.713));
 }
 if(tag==576.){
    let leaf=sat(.71*uv.x+.41*uv.y);
    let spruce=mix(vec3f(.003,.007,.024),vec3f(.017,.041,.067),leaf);
    let needles=spruce*(.371+.77*sat(n.y)+.361*leaf);
    let amber=c.key.rgb*vec3f(.241,.143,.093)*ao;
    let light=amber*leaf*(.031+.371*sat(dot(n,sun))+.097*smoothstep(.71,.98,uv.x));
    return GBuffer(vec4f(needles+light,.0),vec4f(n*.5+.5,.941));
 }
