// The last rim of sun reaches the feed from the far side of the array.
// Reflections on the formed aluminium see the pale horizon, the ridges
// and the blue sky. Work lights contribute only to the adjoining station.
fn arraySky(r:vec3f,g:f32,night:f32)->vec3f{
    let h=r.y;
    let high=smoothstep(-.19,.791,h);
    let star=sat(dot(r,c.aux[2].xyz));
    let west=.13+.87*pow(star,4.);
    let amber=vec3f(.497,.207,.097)*(1.-.81*night);
    let dark=vec3f(.027,.043,.071);
    let sky=vec3f(.071,.177,.341)*(1.-.471*night);
    let strip=exp(-s2((h-.119)/(.071+.311*g)));
    let hot=exp(-s2((h-.211)/(.043+.119*g)))*pow(star,19.);
    let horizon=vec3f(.137,.169,.217)+amber*west;
    let air=mix(horizon,sky,high);
    let dust=veil(.71*r+vec3f(.13,.41,.63));
    let band=(.57+.711*dust.g)*west*strip;
    let direct=amber*(1.71*band+3.717*hot);
    let local=mix(dark+amber*.091,air+direct,smoothstep(-.19,.191,h));
    return local*(.61+.47*high);
}
fn arrayFinish(p:vec3f,view:vec3f,nn:vec3f,paint:vec3f,metal:f32,rough:f32,
               cavity:f32,tag:f32)->Buffers{
    let night=select(.0,1.,c.fx.w==322.);
    let panel=tag==311.;
    let hardware=tag==312.;
    let sky=sat(nn.y*.61+.439);
    let axis=reflect(-view,nn);
    let reflectance=mix(vec3f(.041),paint,metal);
    let matte=paint*(1.-metal);
    let k=s2(s2(rough));
    let direct=occulted(p,nn);
    let nV=sat(dot(nn,view));
    let spec=reflectance+(max(vec3f(1.-rough),reflectance)-reflectance)*p5(1.-nV);
    let environment=arraySky(axis,rough,night);
    let uplight=mix(vec3f(.193,.097,.043),vec3f(.043,.027,.039),night);
    let blue=c.sky.xyz*(.43+.77*sky);
    let diffuse=(blue+uplight*(.11+.53*(1.-sky)))*matte;
    let distanceToBase=length(p.xz);
    let bounce=sat(dot(nn,normalize(vec3f(-.66,-.19,.417))));
    let back=vec3f(.147,.061,.021)*bounce*(1.-.833*night);
    let dustLight=mix(vec3f(.071,.119,.201),vec3f(.097,.141,.233),night);
    var reflected=environment*spec;
    if panel {
        // Diffuse sky fill between the petal walls and the return from
        // the opposite side of the reflector, strongest at its centre.
        let dish=s2(sat(dot(nn,c.aux[3].xyz)));
        reflected+=paint*(dustLight*.31+back*.39)*dish;
    } else if hardware {
        let sheen=s2(1.-nV)*sat(nn.y*.57+.61);
        reflected+=vec3f(.09,.154,.241)*sheen*(.31+.69*metal);
    }
    let angularFootprint=smoothstep(23.,71.,distance(p,c.eye.xyz));
    let key=brdf(c.sun.xyz,view,nn,reflectance,k+.016*angularFootprint,matte)*c.key.xyz*direct;
    // At this distance a whole handrail is narrower than one pixel.
    // Conserve its colour while softening unresolved specular peaks.
    let lit=key/(1.+(.014+.09*angularFootprint)*vmax(key));
    var lux=(reflected+diffuse+back*matte*.31)*cavity+lit*(.69+.31*cavity);
    // Lamp positions are tied to the same transverse and elevation
    // stages as their guards, independently of camera position.
    if distanceToBase<21. {
        let fade=1.-smoothstep(11.,21.,distanceToBase);
        for(var i=0;i<6;i++) {
            let bulb=c.lamps[2*i];
            let flux=c.lamps[2*i+1].rgb;
            let delta=bulb.xyz-p;
            let d2=dot(delta,delta)+.0001;
            let l=delta*inverseSqrt(d2);
            let broad=min(1.,k+s2(bulb.w)/d2);
            let local=brdf(l,view,nn,reflectance,broad,matte);
            let heat=flux/(d2+s2(bulb.w));
            lux+=fade*heat*local*(.231+.769*cavity);
        }
    }
    return Buffers(vec4f(lux,1.),vec4f(nn*.5+.5,rough));
}
// BODY
if tag==311.{
    let uv=s.uv;
    let plate=rnd(vec2f(floor(733.*s.ao),31.71));
    let seam=graticule(uv,.004);
    let st=.317*uv+plate.xy;
    let dust=inlay(st);
    let grit=inlay(st*6.37);
    let brushed=inlay(st*vec2f(.571,11.31));
    let edge=min(uv,1.-uv);
    let border=min(edge.x,edge.y);
    let washer=length(edge-vec2f(.051,.049));
    let screw=hairline(washer,.0083);
    let washerRim=hairline(washer-.0137,.0037);
    let lip=hairline(border-.013,.003);
    let edgeShadow=1.-smoothstep(.0,.061,border);
    let seamDark=1.-.417*max(seam.x,seam.y)-.61*screw-.091*edgeShadow+.079*lip+.171*washerRim;
    let buildup=smoothstep(.317,.831,.671*dust.b+.37*brushed.g+.117*plate.y);
    base*=.917+.117*plate.g+.163*(dust.b-.5)+.07*(grit.r-.5);
    base*=.947+.067*brushed.r-.073*buildup;
    n=normalize(n+.013*(plate-.5)+.011*(dust.rgb-.5)+.011*(brushed.rgb-.5));
    rough=.367+.067*plate.r+.046*(dust.r-.5)+.053*buildup;
    // Contact darkening around the feed well and the tangent feet.
    // Fold each quadrant on the local diagonals of the dish. The
    // result stays under its own bracket throughout both rotations.
    let d=s.p-ob.m[3].xyz;
    let bowl=vec2f(dot(d,ob.m[0].xyz),dot(d,ob.m[1].xyz))/dot(ob.m[0].xyz,ob.m[0].xyz);
    let radial=length(bowl);
    let sheet=abs(bowl);
    let stanchion=vec2f(abs(sheet.x-sheet.y),sheet.x+sheet.y)*.70710678;
    let hard=stanchion-vec2f(.559,6.897);
    let brace=stanchion-vec2f(2.169,6.811);
    let gap=.391*exp(-dot(hard,hard)*13.71)+.213*exp(-dot(brace,brace)*18.71);
    let hub=.367*exp(-abs(radial-1.177)*5.273);
    let rim=.217*exp(-abs(radial-7.749)*11.317);
    return arrayFinish(s.p,V,n,base,metal,rough,seamDark*(1.-gap-hub-rim),tag);
}
if tag==312.{
    // Sample in the frame of the piece, including the moving fork and
    // the two surfaces of the bowl. Scratches stay on each bracket.
    let d=s.p-ob.m[3].xyz;
    let local=vec3f(dot(ob.m[0].xyz,d),dot(ob.m[1].xyz,d),dot(ob.m[2].xyz,d));
    let pat=veil(.277*local+.031);
    let grain=inlay(.313*local.xy+.239*local.zy+.171*pat.br);
    let oxide=veil(.041*local+vec3f(.31,.481,.17));
    let tool=inlay(vec2f(.711*local.x+.491*local.z,1.941*local.y+.311*local.z));
    let finish=smoothstep(.47,.91,.371*pat.b+.479*oxide.r+.237*grain.g);
    let metalEdge=.071*hairline(tool.b-.673,.017);
    let runoff=inlay(vec2f(.79*local.x+.741*local.z,.117*local.y)+.034*grain.rg);
    let stain=sat(.071+.571*finish+.471*exp(-abs(s.p.y)*1.473));
    let exposure=1.-.261*stain;
    base*=exposure*(.713+.376*pat.g+.157*grain.r+.119*(tool.r-.5)+.167*(runoff.r-.5));
    base=mix(base,vec3f(.153,.093,.041),stain*.14);
    rough=clamp(rough+.153*stain+.127*(grain.g-.51)-metalEdge,.177,.931);
    let wear=select(.059,.317,rough>.71);
    n=normalize(n+wear*(grain.rgb-.51)+.047*(tool.rgb-.51));
    let sunken=1.-.341*exp(-s2((s.p.y+.11)*1.947));
    return arrayFinish(s.p,V,n,base,metal,rough,sunken,tag);
}
if tag==313. || tag==314.{
    let beat=select(1.,.317+.837*pow(.5+.5*cos(c.eye.w*6.37+.03*ob.m[3].x),3.7),tag==313.);
    let b=ob.pigment.xyz*ob.detail.y*beat*(1.17+.28*c.tick.y);
    let cosine=sat(dot(n,V));
    let glass=.411+.589*cosine;
    if ob.params.x>.5 {
        // The small red collision beacon has a moulded banded lens.
        // Its axis runs with the pointing direction of the dish.
        let grooves=sin(93.7*s.uv.y);
        let prismatic=.613+.271*grooves+.163*cos(42.7*s.uv.y);
        let v=smoothstep(.71,.991,cosine);
        let lamp=b*(.13+.391*prismatic+.73*v)*glass;
        let filament=vec3f(1.,.317,.081)*pow(cosine,17.)*(.711+3.791*beat);
        return Buffers(vec4f(lamp+filament,1.),vec4f(n*.5+.5,.67));
    }
    return Buffers(vec4f(b*glass,1.),vec4f(n*.5+.5,.67));
}
if tag==315. || tag==318.{
    let p=s.p;
    let range=distance(p,c.eye.xyz);
    let plates=veil(p*.013+vec3f(.317,.691,.13));
    let channels=veil(p*.071+.117*plates.rgb);
    let gravel=veil(.291*p+.319*channels.gbr);
    let dirt=roll2(p.xz,.493)+.31*channels.rb;
    let rubble=inlay(dirt*.177+.171*gravel.bg);
    let grit=inlay(roll2(dirt,1.673)*.437+.271*gravel.rg);
    let apron=smoothstep(.26,.671,channels.g*.53+plates.r*.33+gravel.r*.167);
    let sand=mix(vec3f(.103,.083,.061),vec3f(.261,.179,.119),apron);
    let facets=.417*rubble.r+.211*gravel.b+.371*grit.b;
    let fleck=smoothstep(.51,.731,facets+.117*gravel.g);
    base=mix(sand,vec3f(.374,.261,.181),.24*fleck);
    base*=.17+.641*facets+.371*gravel.g+.427*grit.r;
    var occlusion=1.;
    let disturbed=.417*(gravel.rgb-.5)+.467*(rubble.rgb-.5)+.231*(grit.rgb-.5);
    if tag==315.{
        let u=p.z+7.;
        let roadX=9.61+.087*(sqrt(u*u+41.)-u);
        let toward=abs(p.x-roadX);
        let road=(1.-smoothstep(1.619,2.117,toward+gravel.b*.119))*smoothstep(-179.,-142.,p.z);
        let rut=exp(-s2((toward-.947+.047*gravel.b)*3.71));
        let crushed=vec3f(.079,.067,.061)*(.57+.51*grit.g+.23*gravel.b);
        base=mix(base,crushed*(1.-.31*rut),road);
        // Padding under the piers on the other side of the valley
        // remains stable well beyond the near shadow projection.
        let column=clamp(round((p.x+4.71*p.z/27.)/31.),-4.,4.);
        let row=clamp(round((-p.z-3.1*abs(column))/27.),0.,5.);
        let delta=p.xz-vec2f(31.*column+4.71*row,-27.*row-3.1*abs(column));
        let local=delta/(1.-.031*row);
        let approach=1.-smoothstep(3.47,5.891,length(local));
        let foot=1.-smoothstep(3.377,4.173,length(local));
        let power=length(max(vec2f(.0),abs(local+vec2f(4.417,.671))-vec2f(1.047,1.39)));
        let box=select(.0,1.-smoothstep(.0,.79,power),abs(column)+row<=2.);
        occlusion=max(.139,1.-.31*approach-.541*foot-.57*box);
        n=normalize(n+disturbed*(.91-.69*road)*(1.-.63*smoothstep(39.,147.,range)));
        rough=.861-.137*road;
    }else{
        base*=.53+.381*plates.g;
        n=normalize(n+disturbed*.69);
        occlusion=.41+.57*sat(n.y+.247);
    }
    return arrayFinish(p,V,n,base,metal,rough,occlusion,tag);
}
if tag==319.{
    let folds=inlay(s.uv*1.37);
    base*=.771+.39*folds.r;
    n=normalize(n+.096*(folds.rgb-.5));
}
