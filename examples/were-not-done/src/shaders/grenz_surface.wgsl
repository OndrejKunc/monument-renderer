// Pigment coordinates belong to the initial slab. Breakage and motion
// expose the cut surfaces instead of stretching the marks over the rubble.
fn grenzPigment(pos:vec3f,bleed:vec2f)->vec4f{
    var x=pos.x+23.4;
    if(x<.0||x>30.593){x=fract(x/14.4)*14.4;}
    let uv=(vec2f(x,3.302-pos.y)+bleed)/vec2f(33.6,3.302);
    let layer=textureSampleBias(atlas,linearAtlas,clamp(uv,vec2f(.00001),vec2f(.99998)),-.271);
    return vec4f(pow(layer.rgb,vec3f(2.19)),layer.a);
}
// BODY
 if(tag==170.){
    let face=survey(q*.637,s.n,basis,2);
    let grit=survey(q*2.166+vec3f(.451,.106,.718),s.n,basis,3);
    let fines=survey(q*6.317+vec3f(.616,.489,.137),s.n,basis,11);
    let aggregate=tex(q.xy*.721);
    let slurry=tex(q.xy*3.767+.071*aggregate.gr);
    let trail=tex(q.xy*vec2f(.827,.067)+.031*slurry.gr);
    let clouded=tex(q.xy*.139);
    let pores=smoothstep(.71,.91,slurry.b*.66+.187*fines.z+.391*aggregate.a);
    let wet=1.-smoothstep(.0,.676,q.y-.291*aggregate.g+.112*grit.z);
    let weather=face.z*.62+.61*grit.z+.227*fines.z+.214*trail.b+.367*clouded.r-.281;
    let surfaceHue=vec3f(.227,.217,.198)*(1.-.511*wet);
    let defects=grit.z*.372+fines.z*.551+.46*slurry.g+.371*aggregate.a;
    let eroded=.167+.821*smoothstep(.061,.424,defects+.171*weather);
    let jiggle=.0093*(slurry.bg-.5)+.0117*(aggregate.rb-.5)+.0065*face.d.xy;
    let ink=grenzPigment(q,jiggle);
    let strength=ink.a*eroded*smoothstep(.089,.107,q.z);
    let baseColor=mix(surfaceHue,ink.rgb,strength*.938);
    let soot=smoothstep(.63,.91,.371*trail.g+.51*clouded.r+.177*aggregate.g);
    let colorFactor=clamp(1.05+weather*.893-.23*soot-.231*pores,.287,1.687);
    a=baseColor*colorFactor;
    // Open expansion joints and a falling tide mark near the paving.
    let xSeam=abs(fract(q.x/1.2+.5)-.5);
    let w=max(.0001,fwidth(q.x)*.49);
    let dark=(1.-smoothstep(.001-w,.013+w,xSeam))*(1.-smoothstep(.06,.147,w));
    let seamLine=1.-smoothstep(.0,.016+fwidth(q.y),abs(q.y-3.157));
    a*=1.-.516*dark-.142*seamLine;
    ao*=.921-.173*wet-.31*dark;
    n=normalize(n+face.d*.416+grit.d*.348+fines.d*.193);
    r=clamp(.839+.13*grit.g+.19*face.g-.133*wet-.169*strength,.372,.979);
    m=.016;
 }
 if(tag==171.){
    let fines=survey(q*2.216,s.n,basis,11);
    let scree=survey(q*1.091+vec3f(.381,.73,.697),s.n,basis,13);
    let chips=tex(vec2f(q.x+q.z,q.y)*2.814);
    let carbonate=clamp(.937+.279*(chips.b-.417)+1.04*scree.z+.819*fines.z,.29,1.637);
    let pore=1.-smoothstep(.0,.118,chips.a+.094*fines.g);
    let wet=smoothstep(.061,.111,abs(q.z));
    a=vec3f(.34,.32,.294)*carbonate*(1.-.24*wet-.276*pore);
    n=normalize(n+.316*fines.d+.583*scree.d);
    ao*=.867-.12*pore;
    r=clamp(.871+.149*scree.g,.53,.993);
    m=.0;
 }
 if(tag==172.){
    let erosion=survey(spatial*.551,s.n,basis,2);
    let chalk=survey(spatial*1.516+vec3f(.13,.33,.41),s.n,basis,3);
    let rain=tex(p.xy*vec2f(.283,.177)+p.z*.319);
    a*=clamp(.877+erosion.z*.861+.677*chalk.z+.29*rain.g,.36,1.49);
    n=normalize(n+.34*erosion.d+.23*chalk.d);
    r=.755+.117*chalk.g;
    m=.031;
 }
 if(tag==173.){
    let rust=survey(spatial*2.313,s.n,basis,4);
    let grit=survey(spatial*.921+vec3f(.839,.312,.139),s.n,basis,10);
    let burn=smoothstep(.0,.29,.71*rust.z+.417*grit.z+.011);
    a=mix(a,vec3f(.239,.071,.02),burn*.536);
    a*=clamp(.928+.723*rust.z+.611*grit.z,.61,1.45);
    n=normalize(n+.391*rust.d+.217*grit.d);
    r=clamp(r+.117*rust.g+burn*.137,.277,.921);
    m=clamp(m-.371*burn,.077,.736);
 }
 if(tag==174.){
    let face=abbeyMasonry(p,n,vec2f(1.217,.641));
    let tool=survey(spatial*.621,s.n,basis,2);
    let stone=survey(spatial*.759+vec3f(.17,.61,.163),s.n,basis,3);
    let broken=survey(spatial*2.519,s.n,basis,13);
    let flow=tex(vec2f(.386*(p.x+p.z),.0672*p.y)+.11*stone.z);
    let grime=tex(p.xy*.137+p.z*vec2f(.173,.121));
    let dust=smoothstep(.316,.731,.427*grime.r+.471*flow.g+.23*stone.z+.061*tool.z);
    let damp=1.-smoothstep(-.217,1.297,p.y+.141*flow.b);
    let edge=face.x*(1.-.84*prm.y);
    let colour=clamp(.944+.491*stone.z+.344*broken.z+.237*tool.z+.221*face.y-.347*dust-.241*edge,.326,1.394);
    a*=colour;
    a=mix(a,vec3f(.061,.053,.041),damp*.439);
    n=normalize(n+.277*stone.d+.19*broken.d+.131*tool.d);
    ao*=.97-.231*edge-.127*damp;
    r=clamp(.793+.184*stone.g+.211*tool.g-.213*damp,.317,.921);
    m=.017;
 }
 if(tag==175.){
    let stone=survey(spatial*.973,s.n,basis,14);
    let metal=survey(spatial*2.41+vec3f(.477,.31,.141),s.n,basis,10);
    let acid=tex(p.xy*.446+p.z*vec2f(.537,.292));
    let rust=.467*stone.z+.357*metal.z+.427*(acid.r-.5);
    let patina=smoothstep(.043,.281,rust);
    a=mix(a,vec3f(.043,.196,.137),patina*.66);
    a*=clamp(.937+.677*stone.z+.386*metal.z+.339*(acid.g-.5),.44,1.537);
    n=normalize(n+.163*stone.d+.21*metal.d);
    r=clamp(r+.191*stone.g+.237*metal.g+.271*patina,.187,.846);
    m*=1.-.361*patina;
 }
 if(tag==176.){
    let paving=survey(p*.379,s.n,basis,2);
    let stones=survey(p*1.613+vec3f(.123,.14,.67),s.n,basis,3);
    let grit=survey(p*4.616,s.n,basis,11);
    let patches=tex(p.xz*.1632+vec2f(.71,.61));
    let hair=tex(p.xz*1.113+paving.z*.011+patches.br*.337);
    let stain=tex(p.xz*.0561+patches.gb*.112);
    let wet=smoothstep(.467,.621,.471*patches.g+.427*stain.r+.263*paving.z+.184*hair.r);
    let dry=1.-wet;
    let seam=1.-smoothstep(.0,.018,hair.a-.041*patches.g+.026*grit.g);
    let joint=abbeyMasonry(p,n,vec2f(1.11,1.067));
    let dark=clamp(1.076+.621*paving.z+.831*stones.z+.577*grit.z-.311*seam-.381*joint.x*prm.x,.293,1.83);
    a*=dark*(1.-.281*wet);
    n=normalize(n+(.076+.371*dry)*paving.d+(.146+.161*dry)*stones.d+dry*.137*grit.d);
    ao*=.97-.177*seam-.36*joint.x*prm.x;
    r=clamp(.721+.217*stones.g+.241*paving.g-.561*wet,.102,.946);
    m=.049+.207*wet;
    let foot=(p.xz+vec2f(34.4,54.4))*10.;
    let packed=(clamp(foot,vec2f(1.),vec2f(687.,543.))+vec2f(7504.,.0))/vec2f(8192.,2048.);
    let boots=textureSampleLevel(atlas,linearAtlas,packed,.0).rg;
    let contact=sat(.71*boots.r+.29*boots.g);
    ao*=1.-.941*contact;
    a*=1.-.599*contact;
    r=mix(r,.82,contact);
    if(c.fx.w==170.){
        let dir=c.aux[3].xyz;
        let toLamp=c.aux[2].xyz-p;
        let h=-dot(dir,toLamp);
        let b=length(toLamp+dir*h)/(.367+max(.0,h)*c.aux[3].w);
        let top=c.aux[2].xyz-dir*c.aux[2].z/max(.01,dir.z);
        let mask=smoothstep(3.43,3.717,top.y);
        let cone=exp(-b*b)*mask*smoothstep(.0,5.,h);
        radiance+=vec3f(.981,.893,.743)*cone*(.157+.41*wet);
    }
 }
 if(tag==177.){
    let wool=survey(spatial*2.21,s.n,basis,9);
    let weave=survey(spatial*3.414+vec3f(.49,.67,.11),s.n,basis,15);
    let suede=survey(spatial*2.017+vec3f(.23,.41,.81),s.n,basis,10);
    let leather=step(.876,sin(prm.x*6.477))*step(prm.z,.4);
    let knit=step(.5,prm.z)*(1.-step(2.5,prm.z));
    let fibre=.477*wool.z+.261*weave.z+.711*suede.z*leather;
    let nap=pow(sat(1.-abs(dot(v,n))),3.);
    a*=clamp(.97+fibre,.411,1.647);
    n=normalize(n+.277*wool.d+.141*weave.d+.316*suede.d*leather);
    r=clamp(r+.117*wool.g+.19*weave.g+.267*suede.g*leather-.276*leather,.21,.97);
    m=.016;
    let rim=pow(sat(.48+.517*dot(sun,n)),2.);
    radiance+=nap*(.021+.017*knit+.023*leather)*rim*c.key.rgb;
 }
 if(tag==178.){
    let grain=survey(spatial*3.913,s.n,basis,10);
    let nap=pow(sat(1.-abs(dot(v,n))),3.);
    let hair=step(4.5,prm.z);
    let glint=pow(sat(.527+.466*dot(sun,n)),2.);
    let skinEdge=vec3f(.113,.041,.016);
    let hairEdge=vec3f(.073,.057,.044);
    a*=clamp(1.+grain.z*(.117+.54*hair),.531,1.427);
    n=normalize(n+(.127+.127*hair)*grain.d);
    r=clamp(r+.171*grain.g,.376,.896);
    m=.014;
    radiance+=mix(skinEdge,hairEdge,hair)*nap*glint*c.key.rgb;
 }
 if(tag==179.){
    let twill=survey(vec3f(uv*vec2f(3.716,2.117),.37),s.n,basis,9);
    let width=max(.0001,fwidth(uv.y));
    let scarlet=smoothstep(.3333-width*.43,.3333+width*.43,uv.y);
    let charcoal=smoothstep(.66667-width*.43,.66667+width*.43,uv.y);
    let color=mix(mix(vec3f(.847,.414,.021),vec3f(.507,.011,.009),scarlet),
                    vec3f(.0097,.011,.0149),charcoal);
    let seam=min(min(uv.x,1.-uv.x)*1.667,min(uv.y,1.-uv.y));
    let hem=1.-smoothstep(.017-width,.022+width,seam);
    let stitching=1.-smoothstep(.0,.0027+width,abs(seam-.0147));
    let wearBand=1.-smoothstep(.016,.029,uv.x);
    let fres=pow(sat(1.-abs(dot(n,v))),2.);
    let wrap=.169+.849*pow(sat(dot(-sun,n)),2.767);
    let bleed=wrap*(.178-.083*hem);
    a=color*(1.-.196*hem-.13*wearBand+.091*stitching)*clamp(1.+.416*twill.z,.733,1.41);
    n=normalize(n+.164*twill.d);
    r=clamp(.713+.271*twill.g,.476,.94);
    m=.011;
    radiance+=a*bleed*c.key.rgb+.009*fres*c.key.rgb;
 }
