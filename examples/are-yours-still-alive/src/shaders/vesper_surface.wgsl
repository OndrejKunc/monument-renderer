// Vesper's architecture has just three scales of light. Recessed windows
// belong to the inhabitants, copper light wells to the district, and the
// street lamps have their own clock. Only the first ever goes dark.
const HONEY=vec3f(1.,.423,.096);
const QUARTZ=vec3f(.161,.579,1.);
fn lampEpoch(index:f32)->f32{
    let wave=max(.49,12.27-2.27*log2(1.+max(0.,index))-.031*index);
    let onset=c.aux[0].z-wave;
    // The light front passes through the row once. A brief hot strike
    // settles back to the running temperature of the glass.
    let strike=1.+.87*exp(-s2(3.21*(onset-.291)));
    let row=step(-1.,index)*step(index,16.);
    return row*strike*smoothstep(-.61,.46,onset);
}
fn emitter(a:vec3f,q:vec3f,n:vec3f,V:vec3f,f:vec3f,m:vec3f,r:f32)->vec3f{
    let dir=a-q;
    let d=max(.021,dot(dir,dir));
    let beam=1.-.77*smoothstep(-.4,.51,-dir.y*inverseSqrt(d));
    return brdf(normalize(dir),V,n,f,r+.071/d,m)*beam/(d+.071);
}
fn goldShift(a:f32)->vec3f{
    return mix(vec3f(1.,.34,.067),vec3f(1.,.836,.546),a);
}
// The warm reflection on each return and the light behind its curtain
// must share a clock, including the last room in the centre of frame.
fn bay(key:vec2f)->vec4f {
    return vec4f(rnd(key+11.87),rnd(13.13-key.yx).z);
}
fn windowTint(key:vec2f)->vec3f {
    let a=bay(key);
    let anchor=key*vec2f(4.79,4.317)+vec2f(.0,18.41);
    let group=.19*a.y+.273*a.x+.279*sat((48.-anchor.y)/31.)+.107*sat(.5-anchor.x/69.);
    let last=key.x==.0 && key.y==5.;
    let sequence=select(group,.843,last);
    let dim=smoothstep(sequence,sequence+select(.047,.081,last),c.aux[4].x);
    let occupied=select(1.-step(.89,a.z),1.,last);
    let tint=mix(goldShift(a.z),vec3f(.377,.694,1.),step(.917,a.w)*.71);
    return tint*occupied*(1.-dim)*select(.519+a.w*2.19,2.733,last);
}
fn windowMask(x:vec2f,rad:vec2f)->f32{
    let w=.54*fwidth(x)+.0001;
    let inside=1.-smoothstep(rad-w,rad+w,abs(fract(x)-.5));
    return inside.x*inside.y;
}
// Behind the glass a true view ray intersects a room in local bay
// coordinates. As the crane passes a tower, sidewalls slide over blinds,
// and the last of the sunrise runs along its glazed surface.
fn litCell(x:vec2f,salt:vec2f,contrast:f32,view:vec3f,n:vec3f)->vec3f{
    let cell=floor(x);
    let dice=rnd(cell+salt);
    let floorPlan=rnd(floor(x*vec2f(.333333,1.))-.71*salt);
    let turn=rnd(vec2f(.173,7.117)+cell.yx+salt.yx);
    let living=(1.-smoothstep(.493,.611,dice.x))*
                    (1.-smoothstep(.021+.847*dice.y,.126+.871*dice.y,c.aux[4].x));
    let population=step(.153,dice.x)*(.317+.691*dice.z);
    let light=mix(goldShift(dice.z),vec3f(.276,.531,.836),step(.71,floorPlan.y));
    let occupied=light*living*population;
    let patrol=step(.947,dice.x)*(.41+.71*dice.z)*mix(QUARTZ,DAWN,step(.67,dice.z));
    let panes=select(3.,4.,floorPlan.x>.371);
    let bars=graticule(vec2f(panes,1.)*x,.034).x;
    let division=graticule(vec2f(1.,3.)*x+.161,.037).y;
    let frame=(1.-.813*bars)*(1.-.671*division);
    let local=fract(x)-.5;
    let tall=.71+.267*floorPlan.z;
    let arch=1.-smoothstep(.173,.221,local.y+.639*pow(abs(local.x),2.3)-.119*tall);
    let mask=windowMask(x,vec2f(.401,.337*tall))*arch;
    let facing=max(.139,abs(dot(n,view)));
    let across=normalize(vec3f(-n.z,.00021,n.x));
    let ret=vec2f(-dot(across,view),-view.y)*vec2f(1.013,.573)/facing;
    let ray=ret+vec2f(.00001);
    let slab=(sign(ray)*vec2f(.427,.347)-local)/ray;
    let depth=.539+.419*turn.z;
    let dist=max(.0,min(min(slab.x,slab.y),depth));
    let end=local+dist*ray;
    let sideWall=1.-smoothstep(.001,.043,depth-dist);
    let ledge=1.-smoothstep(.0,.11,.343-abs(end.y));
    let span=select(end.x,dist,slab.x<depth);
    let drop=graticule(vec2f(span*7.,1.),.043).x;
    let inner=.491+.617*sideWall+.27*smoothstep(-.27,.23,end.y);
    let shut=.31+.69*smoothstep(.047,.16,abs(span+.277-.539*turn.y));
    let recess=inner*(1.-.53*ledge)*(1.-.39*drop)*shut;
    let slats=1.-.561*graticule(11.*x+ret*.037,.119).y;
    let blind=select(1.,slats,step(.416,turn.x)>.5 && local.y>turn.z-.539);
    let lamp=vec2f((turn.x-.5)*.371,.216);
    let glint=exp(-s2(13.71*distance(lamp,end)));
    let illumination=.241+.69*recess+1.733*glint;
    let resolve=1.-smoothstep(.081,.29,length(fwidth(x)));
    let finish=mix(.763,illumination*blind*frame,resolve);
    return (occupied+patrol)*(.27+1.191*dice.y*dice.y)*mask*finish*contrast;
}
// Calibrated 2k material scans from the local Monument studio. RG holds
// tangent slope, B is diffuse deviation and A is gloss deviation. All maps
// use their own derivatives before lighting so that relief filters at depth.
@group(0) @binding(12) var weaves:texture_2d_array<f32>;
@group(0) @binding(13) var radianceField:texture_2d_array<f32>;
fn fabricSample(st:vec2f,layer:i32)->vec4f{
    return textureSample(weaves,periodic,st,layer)-.5;
}
fn streetProbe(d:vec3f,mip:f32,layer:i32)->vec3f{
    let uv=vec2f(.5+atan2(d.x,d.z)/TAU+.617,clamp(acos(clamp(d.y,-1.,1.))/PI,.002,.998));
    return textureSampleLevel(radianceField,periodic,uv,layer,mip).xyz;
}
fn canyonLight(r:vec3f,q:vec3f,rough:f32,late:f32)->vec3f{
    let mip=clamp(1.47+log2(1.+319.*rough*rough),.0,9.);
    let sky=streetProbe(r,mip,2);
    let lamp=streetProbe(r,mip,1);
    let high=smoothstep(.03,.94,r.y);
    let horizon=exp(-s2(7.7*(r.y-.109)));
    let depthBlend=smoothstep(7.,49.,q.y);
    let viewSky=max(depthBlend,smoothstep(.141,.619,abs(r.z)-abs(r.x)*1.61));
    let inside=lamp*vec3f(.061,.077,.113)*(.61+.671*high);
    let ambient=mix(inside,.13*sky,viewSky);
    let opening=.53*viewSky+.47*high;
    let edge=pow(sat(dot(c.sun.xyz,r)),11.+113.*s2(1.-rough));
    let gold=(.91+.19*horizon)*sky*(.093+opening*.317);
    return mix(gold,ambient,late)+edge*c.key.xyz*(.11+.597*opening);
}
struct StoneRelief { slope:vec3f,tint:f32,gloss:f32 }
fn stoneSample(p:vec3f,n:vec3f,layer:i32)->StoneRelief{
    let a=n*n;
    let strength=a*a/max(.001,dot(a,a));
    let x=fabricSample(p.zy,layer);
    let y=fabricSample(p.xz,layer);
    let z=fabricSample(p.xy,layer);
    let m=x*strength.x+y*strength.y+z*strength.z;
    let d=vec3f(0.,x.y,x.x)*strength.x+vec3f(y.x,0.,y.y)*strength.y+vec3f(z.x,z.y,0.)*strength.z;
    return StoneRelief(d-n*dot(n,d),m.z,m.w);
}
fn fabricNormal(st:vec2f,pos:vec3f,n:vec3f,bump:vec2f)->vec3f{
    let u=dpdx(st);let v=dpdy(st);
    let a=cross(dpdy(pos),n);let b=cross(n,dpdx(pos));
    let tangent=a*u.x+b*v.x;
    let bitangent=a*u.y+b*v.y;
    let size=max(dot(tangent,tangent),dot(bitangent,bitangent));
    let slope=(bump.x*tangent-bump.y*bitangent)*inverseSqrt(max(1.e-16,size));
    return normalize(n+slope);
}
fn robe(variant:f32)->vec3f{
    // Dyed, nearly black wools between the two lead mantles.
    var cloth=vec3f(.041,.059,.069);
    if variant<.83{cloth=vec3f(.211,.083,.024);}
    if variant<.72{cloth=vec3f(.016,.054,.049);}
    if variant<.56{cloth=vec3f(.091,.027,.023);}
    if variant<.36{cloth=vec3f(.027,.039,.081);}
    if variant<.16{cloth=vec3f(.173,.113,.067);}
    return cloth;
}

// An irregular, curved mesh of fine ridges. Distances are relative to
// the two closest follicles, not a grid projected onto a moving hand.
fn stipples(st:vec2f)->vec3f{
    let id=floor(st);
    var first=7.;
    var next=7.;
    var colour=.0;
    for(var i=-1;i<=1;i++){
        for(var j=-1;j<=1;j++){
            let cell=id+vec2f(f32(i),f32(j));
            let jitter=rnd(cell+vec2f(.117,3.719));
            let v=st-cell-.5-(jitter.xy-.5)*.711;
            let d=dot(v,v);
            if d<first {
                next=first;
                first=d;
                colour=jitter.z;
            } else if d<next {next=d;}
        }
    }
    let f=fwidth(st);
    let resolve=1.-smoothstep(.31,1.,max(f.x,f.y));
    let seam=1.-smoothstep(.019,.117,sqrt(next)-sqrt(first));
    return vec3f(seam,colour-.5,1.-smoothstep(.0,.244,first))*resolve;
}
fn etchedJade(view:vec3f,n:vec3f,streak:vec4f)->vec3f{
    let inside=1.-sat(dot(view,n));
    let clarity=1.-smoothstep(.0,.27,abs(streak.z+.37*streak.w));
    return vec3f(.013,.083,.061)*(.53+.619*clarity)+vec3f(.033,.137,.111)*inside;
}
// BODY
    if c.fx.w==405. {return votive(s,n,V,base,rough);}
    if tag>350. {
    let flip=select(1.,-1.,s.p.y<0.);
    let pos=s.p*vec3f(1.,flip,1.);
    var nv=n*vec3f(1.,flip,1.);
    let view=V*vec3f(1.,flip,1.);
    let late=c.aux[0].x;
    var selfLit=base*ob.detail.y;
    var occlusion=1.;
    var rimLight=ZERO;
    let roughness=etch(pos.xy*.271+pos.z*.019,1.1);
    let shelves=c.aux[1];
    let lampNo=round((shelves.z-pos.z)/shelves.w);
    let glow=lampEpoch(lampNo);
    let interior=c.aux[2].y;
    let wall=smoothstep(5.,16.,abs(pos.x));
    let daylight=1.-late;
    let stone=tag==351. || tag==380.;
    let hardware=tag==352. || tag==381. || tag==382.;
    var weaveScatter=ZERO;
    if stone || hardware {
        let sid=fract(f32(s.id)*.61803);
        let anchor=pos*.186;
        let cuts=stoneSample(anchor+.87*sid,nv,select(5,3,stone));
        let nearMap=stoneSample(.771*pos-.37*sid,nv,select(4,2,stone));
        let weathering=veil(pos*vec3f(.031,.017,.041)+.137);
        let oldPores=veil(pos*.171+weathering.zyy*.031);
        let streak=fabricSample(vec2f(.971*pos.x+.641*pos.z,.073*pos.y),4);
        let dry=smoothstep(.017,.174,streak.z*.61+.277*(weathering.g-.5)+.28*nearMap.tint);
        let soot=1.-smoothstep(-.17,.23,cuts.tint+.41*nearMap.tint);
        let recess=sat(1.-s.ao);
        let stain=sat(.071+.413*recess+.617*dry+.391*soot);
        let albedo=clamp(1.+1.211*cuts.tint+.79*nearMap.tint,.27,1.77);
        let crown=smoothstep(.113,.913,nv.y);
        let splash=1.-smoothstep(.0,2.411,pos.y);
        if stone {
            // Variation spans pores in cut travertine up to the scale of
            // deposits running down the entire street-facing side of a pier.
            let veins=stoneSample(.069*pos+.031*sid,nv,0);
            let calcite=smoothstep(.079,.227,veins.tint-.19*cuts.tint);
            let weather=.691+.321*weathering.b+.217*oldPores.g+.067*calcite;
            let erosion=sat(.83*recess+.31*soot+.311*splash);
            let sootColour=mix(vec3f(.711,.616,.53),vec3f(.69,.73,.77),oldPores.b);
            base*=albedo*(.86+.253*sid)*weather*mix(WHITE,sootColour,erosion);
            rough=clamp(.19+.721*rough+.319*cuts.gloss+.141*nearMap.gloss-.089*dry,.331,.911);
            nv=normalize(nv+cuts.slope*.964+nearMap.slope*.711+veins.slope*.217);
            if tag==351. {
                let q=select(pos.xy,pos.zy,abs(nv.x)>abs(nv.z));
                let joints=graticule((q+.113)/vec2f(2.07,1.21),.0037);
                base*=1.-max(joints.x,joints.y)*.531;
            }
        } else {
            let aged=select(.73,1.,tag==381.);
            let etchBand=.5+.5*oldPores.b;
            let verdigris=smoothstep(.443,.847,stain*etchBand+.053*sid)*aged;
            let burnish=clamp(albedo*(.617+.73*weathering.g),.3,1.47);
            base*=burnish*(.781+.217*sid);
            base=mix(base,vec3f(.039,.071,.061),.717*verdigris);
            let oxide=.327*verdigris+.096*streak.z+.031*(1.-crown);
            rough=clamp(.91*rough+.27*cuts.gloss+.209*nearMap.gloss+oxide,.141,.763);
            let abrasion=stoneSample(pos*vec3f(1.191,.247,1.191)+.931*sid,nv,6);
            let scratch=smoothstep(.111,.337,abrasion.tint)*(1.-verdigris);
            let patinaBand=sat(.71*dry+.311*weathering.r+.27*soot);
            base=mix(base,vec3f(.041,.071,.061),.24*patinaBand*patinaBand);
            base*=.941+.241*scratch+.451*abrasion.tint;
            rough=clamp(rough+.143*abrasion.gloss-.049*scratch,.141,.83);
            nv=normalize(nv+.311*cuts.slope+(.191+.377*verdigris)*nearMap.slope+.227*abrasion.slope);
        }
        let deposit=sat((.061+1.17*splash)*(.483+.517*dry));
        base*=1.-.39*deposit;
        occlusion=clamp(s.ao*(.937-.187*soot+.071*crown),.097,1.);
        if c.aux[2].z>.03 {
            let runnel=smoothstep(.047,.239,streak.z+.437*streak.w+.31*(weathering.g-.319));
            let exposed=1.-smoothstep(8.167,12.41,abs(pos.x));
            let wet=c.aux[2].z*exposed*sat(.171+.937*crown+.37*splash+.417*runnel);
            let film=smoothstep(.261,.971,wet);
            base*=1.-.39*wet;
            rough=mix(rough,.111+.091*nearMap.gloss,film*.813);
        }
    }
    if tag==383. {
        let q=select(pos.xy,pos.zy,abs(nv.x)>abs(nv.z));
        let slump=fabricSample(q*vec2f(.371,.191),0);
        let scuff=fabricSample(.791*q,5);
        let bend=veil(.413*pos);
        let ribs=graticule(vec2f(5.1*q.x,.717*q.y),.016);
        let pane=smoothstep(.137,.597,abs(nv.x)+abs(nv.z));
        let chisel=.13*slump.xy+.061*scuff.xy+.071*(bend.br-.5);
        let fade=sat(.617+.41*slump.z+.31*scuff.z+.26*bend.g);
        nv=normalize(nv+vec3f(chisel.x,chisel.y,chisel.x));
        rough=.127+.197*abs(scuff.w)+.171*ribs.x;
        base*=.47*fade;
        let interiorOn=1.-smoothstep(.0,.97,c.aux[4].x);
        selfLit+=vec3f(.49,.184,.073)*(.014+.121*daylight+.049*interiorOn)*pane*fade*fade;
        occlusion=s.ao;
    }

    if tag==354. {selfLit*=.17+.31*(1.-late)+.71*glow+.26*interior;}
    if tag==355. {
        let centre=vec3f(sign(pos.x)*shelves.x,shelves.y,shelves.z-lampNo*shelves.w);
        let p=pos-centre;
        let facing=sat(dot(view,nv));
        let axial=sat(1.-s2(p.y*1.471));
        let radial=atan2(-p.z,p.x)-.26*sin(4.3354*(p.y+.692)/1.389)+.21;
        let flute=s2(sin(4.*radial));
        let d=distance(pos,c.eye.xyz);
        let farGlobe=smoothstep(36.,109.,d);
        let winding=vec2f(radial*8./TAU,p.y);
        let filament=graticule(winding*vec2f(3.,31.),.069);
        let ridges=mix(.37+.63*flute-.116*filament.x-.074*filament.y,.83,farGlobe);
        let flecks=etch(winding*vec2f(.27,1.71),.861);
        let glowGlass=(.917+.161*flecks.z+.079*roughness.y)*ridges;
        let core=pow(facing,4.)*s2(axial);
        let light=glowGlass*(.174+axial*(.617+1.861*facing))+core*6.37;
        let heat=mix(vec3f(1.,.317,.059),vec3f(1.,.781,.449),sat(.37*core+.33*axial+.11*(glow-1.)));
        selfLit=heat*(glow*(light+farGlobe*2.67));
        base=mix(vec3f(.041,.094,.133),vec3f(.191,.137,.083),flute)*(.37+.53*facing);
        rough=.093+.091*flecks.r;
    }
    if tag==356. {
        let filament=exp(-s2((pos.y-shelves.y)*1.01));
        selfLit=base*glow*(.347+1.613*filament);
        base*=.21;
    }
    if tag==357. {
        let coord=s.uv*ob.params.xy;
        let salt=ob.m[3].xz*.197;
        let rooms=litCell(coord,salt,ob.params.z,view,nv);
        let mullion=graticule(coord,.043);
        let border=max(mullion.x,mullion.y);
        let deck=graticule(coord/vec2f(4.,5.),.029);
        let mechanical=max(deck.x,deck.y);
        let tint=rnd(salt);
        let stepWall=1.-.43*border-.21*mechanical;
        let steel=mix(vec3f(.049,.136,.181),vec3f(.214,.163,.157),tint.y);
        base=steel*stepWall*(.74+.37*patina.r);
        rough=.157+.16*mechanical+.19*border+.114*tint.z;
        let outdoor=step(10.,abs(ob.m[3].x));
        let security=graticule(coord/vec2f(15.,17.),.004);
        let band=DAWN*security.y*.193*(.17+.481*mechanical);
        let contour=graticule(coord/vec2f(3.,7.),.016);
        let dark=graticule(coord*vec2f(3.,1.),.054);
        let panels=1.-max(.49*contour.x,.41*contour.y);
        base*=panels*(.873+.237*roughness.b)*(1.-.231*max(dark.x,dark.y));
        let copper=step(.491,tint.z)*.187*graticule(coord/vec2f(5.,3.),.011).x;
        base=mix(base,vec3f(.412,.171,.067),copper);
        let patchwork=fabricSample(coord*vec2f(.171,.119),5);
        let glass=fabricSample(coord*vec2f(.217,.531),0);
        let grime=fabricSample(coord*vec2f(.289,.039)+.361,4);
        let glassMask=windowMask(coord,vec2f(.409,.337));
        let mount=windowMask(coord,vec2f(.437,.373))-glassMask;
        let joints=graticule(coord,.0131);
        let clips=graticule(coord*vec2f(2.,5.),.029);
        let accent=graticule(coord/vec2f(2.,4.),.023);
        let shine=sat(mount+.76*(joints.x+joints.y)+clips.x*clips.y+.67*accent.y);
        let seed=rnd(floor(coord)+salt);
        let clad=vec3f(.271,.169,.103)*(.571+tint.z*.437+patchwork.z*.471);
        let reflective=mix(vec3f(.071,.109,.133),vec3f(.169,.146,.131),seed.z);
        base*=clamp(.83+.216*seed.y+.317*patchwork.z+.191*grime.z,.43,1.37);
        base=mix(base,reflective,glassMask*.76);
        base=mix(base,clad,.61*shine);
        rough=mix(rough,.151+.061*seed.z+.107*glass.w,glassMask);
        rough=clamp(rough+.117*shine+.186*patchwork.w+.071*grime.z,.141,.71);
        let slope=(.311*patchwork.xy+.217*grime.xy)*(1.-glassMask)+.057*glass.xy;
        let bend=vec2f(.021*(seed.x-.5),.016*(seed.z-.5))*glassMask;
        nv=fabricNormal(coord,pos,nv,slope+bend);
        selfLit=rooms+band*outdoor;
        occlusion=(.617+.34*smoothstep(0.,47.,pos.y))*(1.-.41*mount);
        if c.fx.w==401. || c.fx.w==408. {
            let facade=graticule(coord/vec2f(4.,3.),.023);
            let kick=graticule(coord/vec2f(7.,4.)+vec2f(.0,.034),.013);
            let terrace=sat(facade.y+.417*kick.y);
            let old=veil(pos*vec3f(.027,.0091,.021)+salt.x);
            let age=smoothstep(.363,.77,.71*old.b+.29*patchwork.z+.13);
            let tintMetal=mix(vec3f(.119,.069,.036),vec3f(.051,.097,.113),tint.x);
            base=mix(base,tintMetal,.613*terrace+.317*facade.x);
            base*=1.-.279*age;
            let facing=sat(dot(nv,view));
            let streak=pow(sat(dot(normalize(reflect(-view,nv)),c.sun.xyz)),21.);
            let edge=s2(1.-facing)*smoothstep(41.,191.,pos.y);
            let glint=streak*(.063+.241*glassMask)*(.31+.69*old.r);
            let reflected=glint*mix(DAWN,vec3f(.163,.341,.611),late);
            let lightShift=vec3f(.773,.911,.997)+vec3f(.331,.073,-.147)*tint.z;
            let favoured=smoothstep(.171,.81,old.r);
            selfLit=rooms*lightShift*(.571+.671*favoured)+band*outdoor+reflected;
            rimLight+=edge*mix(vec3f(.11,.076,.031),vec3f(.026,.068,.107),late);
            rough=clamp(rough-.071*terrace,.127,.71);
            occlusion*=.813+.19*sat(pos.y*.017);
        }
    }
    if tag==358. {
        // This is the crane's rough physical counterpart of the reflective
        // alley below. Its paving gauge and joints match the pedestrian view.
        let lot=pos.xz;
        let rows=lot/vec2f(1.071,.641);
        let half=.5*(floor(rows.y)-2.*floor(.5*rows.y));
        let st=rows+vec2f(half,0.);
        let block=rnd(floor(st));
        let joints=graticule(st,.011);
        let cobble=fabricSample(.431*lot+block.xz,0);
        let sand=fabricSample(.231*lot,1);
        let crack=fabricSample(.677*lot+block.xy,4);
        let weather=veil(.0311*pos);
        let detail=clamp(.719+.813*cobble.z+.771*sand.z+.463*crack.z,.231,1.67);
        let mortar=max(joints.x,joints.y);
        let street=1.-smoothstep(6.7,7.43,abs(pos.x));
        let roughStone=vec3f(.073,.073,.081)*(.31+1.031*weather.r);
        let polished=mix(vec3f(.117,.137,.157),vec3f(.156,.109,.081),block.x);
        let route=mix(roughStone,polished,street);
        let metalband=hairline(abs(pos.x)-6.17,.071)+hairline(abs(pos.x)-5.933,.031);
        base=route*detail*(1.-.671*mortar);
        rough=.403+.267*block.b+.167*cobble.w+.077*crack.w;
        let ripple=.297*cobble.xy+.197*sand.xy+.131*crack.xy;
        nv=normalize(nv+vec3f(ripple.x,.0,ripple.y));
        let near=abs(pos.x)<10.3;
        let axis=(1.-smoothstep(.0,.11,abs(abs(pos.x)-6.17)))*glow;
        let gutter=1.-smoothstep(.19,.317,abs(abs(pos.x)-6.051));
        let track=mix(vec3f(.061,.039,.037),vec3f(.241,.151,.093),metalband);
        base=mix(base,track,gutter*.871);
        let band=graticule(lot/vec2f(37.1,43.7),.002);
        let tiles=floor(lot/vec2f(5.1,4.7));
        let survey=rnd(tiles);
        let service=.119*max(band.x,band.y)*step(.387,survey.z);
        let fringe=(1.-street)*service*(.43+.47*weather.b);
        selfLit=HONEY*.317*axis+fringe*mix(DAWN,QUARTZ,survey.x);
        if near && c.fx.w==408. {
            // From the crane the other city underneath the wet plane
            // would be far beyond the reflection frustum. Trace up to
            // the actual row of lanterns from each surviving paving slab.
            let pool=smoothstep(.19,.81,weather.g+.23*sand.z);
            let localN=normalize(vec3f(ripple.x*.27,1.,ripple.y*.61));
            let ray=reflect(-view,localN);
            let span=shelves.y/max(.014,ray.y);
            let atLight=pos+ray*span;
            let row=round((shelves.z-atLight.z)/shelves.w);
            let axial=vec2f(abs(atLight.x)-shelves.x,atLight.z-(shelves.z-row*shelves.w));
            let cone=vec2f(.249+.017*span,.611+.069*span);
            let q=axial/cone;
            let r2=dot(q,q);
            let core=exp(-r2);
            let glowTube=.139*exp(-r2*.117);
            let energy=lampEpoch(row)*exp(-span*.017);
            let fresh=.07+.51*p5(1.-sat(dot(view,localN)));
            let sheen=energy*(core*4.77+glowTube)*fresh;
            selfLit=selfLit*.41+DAWN*sheen*pool*(1.-.73*mortar)*detail;
            rough=mix(rough,.171+.21*cobble.w,.39+.41*pool);
            base*=.871-.217*pool;
        }
        if near && c.fx.w==401. {
            var visibility=1.;
            for(var i=0;i<2;i++){
                let reach=abs(pos.z-c.lamps[i*2].z);
                let blend=1.-smoothstep(18.,23.71,reach);
                if blend>.0 {
                    let light=lampVisibility(i,pos+vec3f(0.,.0047,0.));
                    visibility*=mix(1.,light,blend);
                }
            }
            occlusion=.141+.859*visibility;
            base*=.43+.57*visibility;
        }
    }
    if tag==359. {
        let key=round((ob.m[3].xy-vec2f(0.,18.41))/vec2f(4.79,4.317));
        let a=bay(key);
        let b=rnd(13.13+key*1.71);
        let uv=s.uv;
        let layer=etch(uv*vec2f(.351,.24)+a.xy,.0).rgb;
        let trim=1.-smoothstep(.931,.991,abs(2.*uv.y-1.));
        // Cast through the window to the reveal, ceiling or back wall,
        // whichever comes first. The louvres and silk are nearer the glass.
        let ray=-view.xy*vec2f(.911,1.013)/max(.187,view.z);
        let p=uv+ray*.034;
        let backDist=.391+.411*a.y;
        let inv=vec2f(1.)/(ray+.00001);
        let span=(step(vec2f(.0),ray)-uv)*inv;
        let d=max(.0,min(backDist,min(span.x,span.y)));
        let roomHit=uv+ray*d;
        let wall=select(roomHit.x,d,span.x<backDist);
        let mould=graticule(vec2f(wall*4.11,roomHit.y*6.),.091);
        let stepBack=smoothstep(.011,.046,backDist-d);
        let sconce=vec2f(.21+.41*b.y,.617+.211*a.x);
        let light=exp(-s2(4.173*(wall-sconce.x))-s2(6.11*(roomHit.y-sconce.y)));
        let lamp=exp(-s2(14.11*(wall-sconce.x))-s2(9.7*(roomHit.y-sconce.y)));
        let hem=1.-smoothstep(.0,.211,roomHit.y);
        let endWall=.411+.339*roomHit.y+.411*stepBack+.947*light+1.53*lamp;
        let panel=endWall*(1.-.281*mould.x-.13*mould.y)*(1.-.69*hem);
        let last=key.x==.0 && key.y==5.;
        let fall=select(b.z*.73,.0,last);
        let slats=graticule(p*vec2f(4.,24.),.117);
        let blinds=step(.49,b.x)*smoothstep(1.-fall-.007,1.-fall+.003,p.y);
        let sunshade=1.-blinds*(.561+.411*slats.y);
        let hanging=1.-.079*slats.x*blinds;
        let veilLeft=.044+.279*a.x+.071*s2(p.y-.347);
        let veilRight=.061+.217*a.z+.116*s2(p.y-.417);
        let lift=.011*sin(7.*p.y+11.7*b.x+c.eye.w*1.61);
        let seam=min(p.x-veilLeft,1.-p.x-veilRight)+lift;
        let folds=.49+.291*cos(seam*127.+.53*sin(p.y*11.41))+.211*cos(267.*seam+.71*p.y);
        let lining=hairline(seam+.019,.006)+.37*hairline(seam+.043,.007);
        let drape=mix(.079+.293*folds,1.,smoothstep(-.007,.014,seam));
        let curtain=mix(drape,.847,lining);
        let pool=exp(-s2(4.17*(uv.x-a.x))-.47*s2(uv.y-.471));
        let silk=.471+.337*uv.y+.31*pool+.611*panel;
        let room=silk*(.67+.697*layer.y)*sunshade*hanging;
        let centre=select(.643,1.367,last);
        selfLit=windowTint(key)*room*trim*curtain*centre;
        // The unlit panes still show the district on the other side of
        // the street. Each pane has a slightly different sag and tarnish.
        let run=fabricSample(uv*vec2f(1.461,.171)+b.xy,4);
        let bloom=fabricSample(uv*.791+a.xw,0);
        let dark=smoothstep(-.071,.141,run.z+.41*bloom.z);
        let bend=(layer.xy-.5)*.013+.017*run.xy+.031*bloom.xy;
        let offset=bend+.017*(a.xy-.5)+.011*(uv-.5);
        nv=normalize(nv+vec3f(offset,.0));
        let rayOut=reflect(-view,nv);
        let across=pos.xy+47.*rayOut.xy/max(.291,rayOut.z);
        let block=across.x/11.73;
        let tower=rnd(vec2f(floor(block),19.71));
        let local=abs(fract(block)-.5);
        let roof=39.+47.*tower.z+14.*exp(-s2(5.31*local));
        let clear=smoothstep(-1.11,2.77,across.y-roof);
        let steel=graticule(across/vec2f(1.97,4.37),.061);
        let color=vec3f(.013,.029,.053)*(1.-.71*steel.x)*(1.-.63*steel.y);
        let rim=exp(-s2((across.y-roof)*.141));
        let sky=vec3f(.043,.079,.139)*(.63+.73*layer.r);
        let reflected=mix(color,sky,clear)+rim*vec3f(.017,.041,.067);
        selfLit+=reflected*(.221+.129*dark)*(.61+.313*curtain);
        base*=.247+.277*curtain+.083*a.w;
        rough=.107+.073*layer.r+.093*dark;
    }
    if isCitizen(tag) {
        let a=ob.motion;
        let role=ob.params.x;
        let style=ob.params.y;
        let uv=s.uv;
        let bone=floor(s.ao);
        let ao=fract(s.ao);
        let wrap=s2(1.-sat(dot(nv,view)));
        let grazing=smoothstep(-.46,.717,nv.y-.36*nv.x);
        let backLight=vec3f(.96,.371,.086)*(1.-late)*.209+ICE*.031;
        rimLight=backLight*wrap*grazing;
        occlusion=ao*(.367+.654*smoothstep(.047,.814,pos.y));
        let umber=vec3f(.167,.074,.047);
        let pearl=vec3f(.071,.117,.123);
        let pigment=select(.19+.63*a.z,select(.796,.241,role<0.),role!=0.);
        let dermis=mix(umber,pearl,pigment);
        if tag==361. || tag==369. {
            // Different pattern pieces have different UV extents. Keep a
            // common twill scale through a flared skirt and narrower sleeves.
            let kirtle=tag==361.;
            let sleeve=bone==6.;
            let sash=bone==12.;
            let mantle=bone==9. || sash;
            let cowl=bone==10.;
            let belt=bone==11.;
            var cut=vec2f(1.43,.731);
            if kirtle {cut=vec2f(2.167,1.19);}
            if sleeve {cut=vec2f(.437,.649);}
            if mantle {cut=vec2f(1.631,1.347);}
            if sash {cut=vec2f(.307,.951);}
            if cowl {cut=vec2f(1.713,.417);}
            if belt {cut=vec2f(1.137,.123);}
            let root=uv*cut;
            let st=root*1.613+a.xz;
            let twill=fabricSample(st,select(9,8,cowl || style==2.));
            let nap=fabricSample(2.491*st.yx-.467*a.y,15);
            let tanning=fabricSample(.53*st,10);
            let colourBleed=fabricSample(.147*st+.233,15);
            let coarse=select(.163,.237,mantle || cowl);
            let weft=select(twill.xy,tanning.xy,belt);
            let grit=clamp(.971+1.191*twill.z+.74*colourBleed.z+nap.z*.647,.47,1.63);
            var dye=robe(a.w);
            if sash {dye=mix(dye*.661,vec3f(.061,.047,.037),.28);}
            if cowl {dye=mix(dye*.663,vec3f(.061,.049,.043),.21);}
            if belt {dye=mix(.53*dye,vec3f(.071,.041,.019),.531);}
            if sleeve {dye*=.741;}
            let edgeV=select(1.-uv.y,uv.y,kirtle)*cut.y;
            let edgeU=select(1.,min(uv.x,1.-uv.x)*cut.x,mantle || cowl);
            let edge=min(edgeU,edgeV);
            let tape=1.-smoothstep(.031,.039,edge);
            let binding=hairline(edge-.0317,.00137)+hairline(edge-.006,.0027);
            let thread=hairline(edge-.0247,.001)*graticule(121.*root,.317).x;
            let selvedge=hairline(edge-.013,.0011)+hairline(edge-.0167,.00067);
            let seam=graticule(vec2f(4.*uv.x,1.),.0027).x;
            let needle=abs(fract(root.x*37.+.5)-.5);
            let sigil=hairline(needle-49.*abs(edgeV-.017),.053)*(1.-smoothstep(.019,.024,edgeV));
            let cuffMark=sat(.49*thread+.27*selvedge+.173*sigil*select(.29,1.,cowl || sleeve));
            let edgeNap=.071*binding+.39*seam;
            let velvet=dye*grit*(1.-.39*tape)*(1.-edgeNap);
            let stitching=mix(dye,vec3f(.351,.197,.09),.427+.34*tanning.z);
            base=mix(velvet,stitching,cuffMark);
            let gloss=select(.811+.364*twill.w+.173*nap.w,.546+.49*tanning.w,belt);
            rough=clamp(gloss-.11*cuffMark,.461,.941);
            let distortion=weft*(coarse*2.39)+.113*nap.yx;
            nv=fabricNormal(st,pos,nv,distortion);
            let sil=sat(1.-dot(view,nv));
            let glowEdge=sil*sil*(.29+.871*grazing);
            let wool=select(1.,.317,belt);
            let napLight=wool*glowEdge*(.741+.571*twill.z+.417*nap.z);
            weaveScatter=(sqrt(base)+vec3f(.041))*(.063+.161*daylight)*napLight;
            rimLight=(vec3f(.137,.069,.034)*daylight+ICE*.019)*napLight;
            if c.fx.w==402. {
                // Light across the nap changes with the fold, even at
                // the dark shoulders on this side of the procession.
                let diagonal=vec2f(.77,.63);
                let shuttle=dot(root,diagonal)+.009*twill.z;
                let overlap=graticule(vec2f(89.*shuttle,171.*root.x),.197);
                let woolTint=mix(vec3f(.831,.673,.491),vec3f(.467,.681,.917),pigment);
                let count=sat(.71+.41*colourBleed.z-.31*tanning.z);
                let threadLight=.37*overlap.x+.43*overlap.y+.19;
                let faced=select(.13,.317,mantle || cowl);
                let loft=pow(sat(dot(normalize(vec3f(-.43,.611,.813)),nv)),3.);
                let skyThread=woolTint*(.41+loft)*faced*count*(.63+.571*threadLight);
                weaveScatter+=skyThread*sqrt(base)*.41;
                base*=.917+.167*threadLight;
                let edgeTint=DAWN*binding+.41*ICE*thread;
                rimLight+=edgeTint*sqrt(base)*.093*count;
            }
            selfLit=ZERO;
        }
        if tag==363. || tag==368. {
            // These coordinates stay attached to the skin from the
            // wrist across each knuckle as the fingers unroll.
            let skin=uv;
            let cells=fabricSample(skin*2.7+a.zz,10);
            let pores=fabricSample(skin*9.671+a.zw,10);
            let salts=fabricSample(skin*1.713+.137,12);
            let x=skin.x;
            let y=skin.y;
            let warm=vec3f(.277,.091,.053);
            let cold=vec3f(.027,.149,.181);
            var tint=mix(warm,cold,pigment);
            var variation=.931+.491*cells.b+.411*salts.z+.231*pores.z;
            var slope=.411*cells.xy+.297*pores.xy;
            var fineness=.423+.173*pores.w+.117*cells.w;
            if tag==363. && ob.params.z>=2. {
                let palm=1.-smoothstep(.079,.119,x);
                let idx=clamp(round((y+.064)/.0512),.0,2.);
                let gy=y+.064-.0512*idx;
                let q=x-2.91*gy*gy+.0004*cells.z;
                let pat=vec2f(1.271*x+.006*cos(49.*y),y-.317*x*x+.007*sin(x*91.));
                let spots=stipples(pat*181.+.173*cells.xy);
                let joint=min(abs(q-.126),abs(q-.163));
                let crease=exp(-s2(611.*joint))+.61*exp(-s2(1141.*(joint-.0037)));
                let fold=crease*exp(-s2(47.*gy))*(1.-palm);
                let nailbed=smoothstep(.163,.201,x);
                let path=abs(y-.057*sin(.497+21.4*x)-.0021*salts.z);
                let vein=exp(-s2(339.*path))*palm;
                let line=hairline(path-.0021,.00023);
                let fleck=smoothstep(.197,.361,spots.y+.33*cells.z+.171*salts.z);
                variation*=1.+.171*spots.y-.133*spots.x+.071*spots.z-.139*fleck;
                variation*=1.-.361*fold-.161*vein+.119*line;
                let blush=mix(vec3f(.347,.149,.057),vec3f(.141,.221,.209),pigment);
                let knuckle=exp(-s2(71.*joint));
                let crest=smoothstep(.03,.111,y);
                let flush=knuckle+.53*crest+.73*nailbed;
                let pale=vec3f(.337,.281,.157);
                tint=mix(tint,blush,.317*flush);
                tint=mix(tint,pale,.473*spots.z*fleck);
                tint*=.873+.191*smoothstep(-.01,.047,x)+.117*salts.z;
                rimLight+=vec3f(.361,.127,.073)*.19*p5(1.-sat(dot(nv,view)))*daylight;
                fineness-=.097*spots.z-.047*spots.x;
                slope+=.173*vec2f(-spots.x,spots.z)*cells.y;
            }
            if tag==368. {
                let nail=metal<.06;
                let tip=smoothstep(.189,.211,x);
                let horn=mix(vec3f(.101,.031,.023),vec3f(.013,.041,.067),pigment);
                let nacre=s2(1.-sat(dot(view,nv)));
                let sheen=mix(vec3f(.279,.181,.073),vec3f(.033,.183,.207),pigment);
                tint=mix(tint,horn,select(.63,.931,nail))+.041*tip+sheen*nacre;
                let grain=graticule(skin*vec2f(471.,619.),.173);
                fineness=.183+.083*grain.y+.091*pores.w;
                variation*=.901+.173*grain.y+.127*grain.x;
                slope*=.139;
            }
            nv=fabricNormal(skin,pos,nv,slope);
            base=tint*max(.31,variation);
            rough=clamp(fineness,.213,.651);
            rimLight+=wrap*(tint*.34+.063*DAWN);
        }
        if tag==362. {
            let aged=fabricSample(uv*vec2f(1.13,.217)+a.z,6);
            if metal>.225 && metal<.26 && (bone==10. || bone==7. || bone==8.) {
                // The deep green stone sits proud of the pin.
                let pear=etchedJade(view,nv,aged);
                base=pear;
                rough=.171+.123*aged.w;
            } else if metal<.3 {
                base*=.927+.671*aged.z;
                rough=.69+.217*aged.w;
            } else {
                base=mix(base,vec3f(.236,.137,.061),.421)*(.789+.611*aged.z+.171*a.w);
                rough=clamp(.286+.491*aged.w,.143,.57);
            }
            nv=fabricNormal(uv,pos,nv,.31*aged.xy);
            if bone==3. && c.fx.w==402. {
                rough=max(rough,.417);
                base*=.811;
            }
        }
        if tag==367. {
            selfLit=mix(HONEY,QUARTZ,pigment)*(.161+.317*wrap);
        }
        if tag==371. || tag==366. {
            // The crest is dark horn with translucent edges. Longitudinal
            // keratin and small pores break a single broad reflected strip.
            let cup=tag==371.;
            let salt=fabricSample(uv*vec2f(.721,.417)+a.zz,10);
            let grain=fabricSample(uv*vec2f(.317,.131)+a.zx,3);
            let helix=uv.x+.017*cos(5.41*uv.y+1.317*style)+.00031*salt.r+.001*grain.b;
            let coarse=graticule(vec2f(helix*21.,5.*uv.y),.071).x;
            let lattice=graticule(vec2f(helix*113.,9.*uv.y),.127).x;
            let tone=mix(vec3f(.119,.067,.041),vec3f(.061,.071,.074),pigment);
            let fibre=mix(vec3f(.21,.127,.073),vec3f(.093,.131,.127),pigment);
            let back=smoothstep(.641,.993,uv.y);
            let pulseBand=.63+.31*cos(41.*uv.y+salt.g);
            let patina=clamp(.841+.713*grain.z+.627*salt.z,.371,1.369);
            base=(tone+fibre*(.173*lattice+.107*coarse+.067*back))*patina;
            rough=clamp(select(.441,.371,cup)+.316*salt.w+.057*coarse,.241,.614);
            nv=fabricNormal(uv,pos,nv,.327*salt.xy+.167*grain.xy);
            rimLight=wrap*(.161*HONEY*daylight+.053*ICE)*pulseBand;
            rimLight+=s2(sat(nv.y+.16*nv.x))*vec3f(.014,.019,.027);
            if c.fx.w==402. || c.fx.w==401. {
                // Narrow growth rings in the shell pick up a silk-like
                // highlight at grazing incidence. Its colour shifts from
                // warm at the nape to green copper across the upper ribs.
                let pattern=uv*vec2f(.419,.239)+a.zx;
                let horn=fabricSample(pattern,12);
                let grainAge=smoothstep(-.19,.17,horn.z+.41*salt.z);
                let glaze=mix(vec3f(.291,.127,.067),vec3f(.053,.169,.179),pigment);
                let exposed=sat(.361+.53*nv.y-.317*nv.x);
                let facing=sat(dot(nv,view));
                let edge=pow(1.-facing,1.63);
                let hue=mix(glaze,vec3f(.116,.151,.117),.419*edge);
                let bands=pulseBand*(.371+.719*grainAge+.59*coarse);
                base=mix(base,hue,.17*grainAge)*(.837+.347*bands);
                let scute=select(.71,1.,bone==3.);
                let shimmer=s2(sat(dot(nv,normalize(vec3f(.61,.391,.53)))));
                let direct=(.041+.231*edge+.211*shimmer)*exposed;
                rimLight+=hue*bands*direct*scute;
                weaveScatter=glaze*(.071+.137*exposed)*(.671+.39*grainAge);
                rough=clamp(rough-.091*grainAge,.291,.681);
            }
        }
    }
    if tag==451. {
        let head=stoneSample(3.47*pos,nv,5);
        let hair=stoneSample(pos*vec3f(.711,7.77,5.87),nv,4);
        let plating=smoothstep(.457,.79,metal);
        let glaze=.917+.361*head.tint+.267*hair.tint;
        let edge=pow(1.-sat(dot(nv,view)),2.);
        let abrasion=smoothstep(.161,.317,head.tint+.31*hair.tint);
        base*=glaze;
        base=mix(base,vec3f(.331,.311,.279),.17*abrasion*(.291+.71*edge));
        nv=normalize(nv+head.slope*(.091+.179*plating)+.113*hair.slope);
        rough=clamp(rough+.216*head.gloss+.129*hair.gloss+.073*abrasion,.143,.771);
        occlusion=smoothstep(-.041,.461,pos.y)*.71+.29;
        let glint=canyonLight(reflect(-view,nv),pos,rough,.0);
        rimLight=.076*glint*plating*(.371+.719*edge);
    }
    if tag==452. {selfLit*=.447;}
    if tag==463. {
        let f=smoothstep(.07,.96,s.uv.y);
        let k=ob.motion;
        let vein=s.uv.x+.017*sin(6.7*s.uv.y+k.z);
        let hair=pow(sat(.51+.49*sin(vein*177.37+3.17*s.uv.y+1.71*patina.r)),5.);
        let capillary=pow(sat(.51+.49*sin(vein*61.73+.71*s.uv.y+patina.g)),7.);
        let tex=.697+.139*patina.r+.191*hair+.161*capillary;
        let scarlet=mix(vec3f(.067,.0009,.003),vec3f(.837,.019,.053),pow(s.uv.y,.63));
        base=mix(scarlet,base*.731,f*.413)*tex*(.273+.886*sat(s.ao));
        let tip=vec3f(.311,.047,.061)*smoothstep(.767,1.,s.uv.y);
        let edge=pow(1.-sat(dot(view,nv)),2.);
        selfLit=base*(.091+.247*edge+.211*f)+.317*tip;
    }
    if tag==465. {selfLit*=.61;}
    let reflectedRay=reflect(-view,nv);
    let lit=occulted(pos,nv);
    let F0=mix(vec3f(select(.041,.019,tag==361. || tag==369.)),base,metal);
    let albedo=base*(1.-metal);
    let spec=F0+(max(vec3f(1.-rough),F0)-F0)*p5(1.-sat(dot(nv,view)));
    let alpha=s2(s2(rough));
    let clear=mix(.341,.891,smoothstep(0.,31.,pos.y))*(1.-.417*interior);
    let skyNormal=sat(nv.y*.61+.37);
    let skyVisible=sat(1.-.63*wall*(1.-smoothstep(5.,68.,pos.y)));
    let streetBounce=mix(vec3f(.073,.051,.041),vec3f(.011,.026,.046),late);
    let skyBounce=mix(streetBounce,c.sky.xyz*1.391,skyNormal)*skyVisible;
    let reflection=canyonLight(reflectedRay,pos,rough,late);
    let studioFloor=streetProbe(nv,9.3,1);
    let warmLight=DAWN*studioFloor*(.173+.413*sat(-nv.z))*daylight;
    let ambient=(skyBounce*(.727+.391*clear)+warmLight)*albedo;
    let environment=reflection*spec;
    let catchLight=weaveScatter*(.371+.871*lit);
    var lux=(environment+ambient+rimLight+catchLight)*occlusion;
    lux+=lit*c.key.xyz*brdf(c.sun.xyz,view,nv,F0,alpha,albedo)*(.447+.553*occlusion);
    if abs(pos.x)<16. && pos.y<27. {
        let lampPos=vec3f(sign(pos.x)*shelves.x,shelves.y,shelves.z-lampNo*shelves.w);
        let main=emitter(lampPos,pos,nv,view,F0,albedo,alpha);
        let diff=pos-lampPos;
        let nearby=smoothstep(.373,2.117,length(diff));
        let arcWeight=1.-smoothstep(4.714,7.286,abs(diff.z));
        let fixture=mix(.071,1.,nearby);
        lux+=HONEY*main*63.*glow*occlusion*fixture*arcWeight;
        if arcWeight<.999 && c.fx.w>=406. {
            let stepToNext=sign(-diff.z);
            let next=lampPos-vec3f(.0,.0,stepToNext*shelves.w);
            let fill=emitter(next,pos,nv,view,F0,albedo,alpha);
            lux+=HONEY*fill*63.*lampEpoch(lampNo+stepToNext)*occlusion*(1.-arcWeight);
        }
        if interior>.5 {
            let hanging=vec3f(.0,13.43,lampPos.z);
            lux+=DAWN*emitter(hanging,pos,nv,view,F0,albedo,alpha)*126.;
            let niche=vec3f(6.23*sign(pos.x),1.31,lampPos.z+.63);
            lux+=HONEY*emitter(niche,pos,nv,view,F0,albedo,alpha)*21.;
            let door=vec3f(.0,2.09,c.aux[4].w+.43);
            let behind=normalize(door-pos);
            let penumbra=pow(sat(1.-dot(view,nv)),3.);
            let back=sat(dot(nv,behind)*.67+.33);
            let tone=mix(vec3f(1.,.441,.183),vec3f(.83,.43,.207),late);
            let bleed=exp(-length(door-pos)*.233);
            lux+=tone*bleed*occlusion*(2.91*back*penumbra+6.143*brdf(behind,view,nv,F0,alpha+.053,albedo));
        }
        let bounce=vec3f(sign(pos.x)*9.14,3.376,lampPos.z-3.1*sign(lampPos.z-pos.z));
        lux+=DAWN*emitter(bounce,pos,nv,view,F0,albedo,alpha)*21.*daylight*occlusion;
    }
    if c.fx.w==404. && tag!=359. {
        // Diffuse bounce from the recessed light on the reveal, plus a
        // narrow grazing reflection along the bowed bronze balustrade.
        let key=round((pos.xy-vec2f(.0,18.41))/vec2f(4.79,4.317));
        let offset=pos-vec3f(key.x*4.79,key.y*4.317+18.41,.616*cos(.81*key.x)-.554);
        let d=length(offset);
        let fromWindow=-offset/max(.01,d);
        let fall=1.-smoothstep(2.077,2.517,d);
        let dark=pow(sat(1.-dot(view,nv)),3.);
        let stain=sat(.21+.817*dot(fromWindow,nv));
        let tint=windowTint(key);
        lux+=tint*fall*(.417*base*stain+spec*.413*dark+.091*stain*dark);
        lux+=ICE*spec*.53*dark*sat(nv.y+.19);
    }
    if tag==353. {selfLit*=.717+.37*late;}
    if isCitizen(tag) || tag>450. {
        // Warm light from the arcades meets the blue gap between towers.
        let k=normalize(vec3f(-.73,.51,.481));
        let j=normalize(vec3f(.81,.021,.41));
        let silk=occlusion*(1.-late*.733);
        lux+=silk*(DAWN*.871*brdf(k,view,nv,F0,alpha+.036,albedo)
                  +ICE*.469*brdf(j,view,nv,F0,alpha+.061,albedo));
        if tag==363. || tag==368. {
            let close=ob.params.x!=0.;
            let grip=floor(s.ao)==8.;
            lux+=silk*base*select(.091+.187*sat(.5+.5*dot(k,nv)),.079,grip);
            let lightCard=normalize(vec3f(-.417,.787,.707));
            let fill=select(.51,1.17,close);
            lux+=fill*occlusion*(DAWN*brdf(lightCard,view,nv,F0,alpha+.14,albedo)
                                +select(.311,.127,grip)*base*(1.-late));
            if grip {
                // Long reflection of the bright street between the two
                // figures. Pick up the shell texture along the dark edge.
                let down=normalize(vec3f(.653,-.467,.559));
                let side=normalize(vec3f(-.871,.031,-.511));
                let glints=brdf(down,view,nv,F0,alpha+.005,albedo);
                let edge=brdf(side,view,nv,F0,alpha+.023,albedo);
                lux+=occlusion*(1.71*DAWN*glints+2.49*DAWN*edge);
                lux*=.29+.71*fract(s.ao);
            }
        }
        lux*=select(.917,.67,isCitizen(tag));
        if c.fx.w==402. {
            let wool=tag==361. || tag==369.;
            lux*=select(.817,1.391,wool);
            if wool {
                let key=normalize(vec3f(-.861,.391,.417));
                let gap=1.-.44*s2(sin((pos.z+.09*pos.x)*.47));
                lux+=gap*occlusion*1.74*DAWN*brdf(key,view,nv,F0,alpha,albedo);
            }
        }
        if tag==362. {lux*=select(1.241,1.671,c.fx.w==403. && floor(s.ao)==8.);}
        if isCitizen(tag) && (c.fx.w==402. || c.fx.w==403.) {
            let fromSky=normalize(c.lamps[10].xyz-pos);
            let lightFraction=lampVisibility(5,pos+.0081*nv);
            let overhead=brdf(fromSky,view,nv,F0,alpha+.013,albedo);
            let room=.689+.311*lightFraction;
            lux=lux*room+overhead*vec3f(.471,.571,.741)*lightFraction*occlusion;
        }
    }
    let energy=lux+selfLit;
    return Buffers(vec4f(energy,1.),vec4f(nv*vec3f(1.,flip,1.)*.5+.5,rough));
    }
