// Orbiter and integration building. All fabrication detail on the airframe
// is carried in local coordinates so it stays registered in orbital flight.
fn aeroAA(x:f32,w:f32)->f32{
    return 1.-smoothstep(w-.57*max(.000001,fwidth(x)),w+.57*max(.000001,fwidth(x)),abs(x));
}
fn aeroCurve(x:f32,w:f32)->f32{
    return exp2(-s2(x/max(1e-7,w)));
}
fn aeroChart(p:vec3f,n:vec3f,st:vec2f)->mat3x3f{
    let dx=dpdx(p);
    let dy=dpdy(p);
    let a=dpdx(st);
    let b=dpdy(st);
    let k=sign(a.x*b.y-b.x*a.y);
    let x=(dx*b.y-dy*a.y)*k;
    let y=(dy*a.x-dx*b.x)*k;
    return mat3x3f(x*inverseSqrt(dot(x,x)+1.e-23),y*inverseSqrt(dot(y,y)+1.e-23),n);
}
fn aeroGrid(x:f32,width:f32)->f32{
    let footprint=fwidth(x);
    let dist=abs(fract(x+.5)-.5);
    return aeroAA(dist,width)*(1.-smoothstep(.31,.719,footprint));
}
// Orbital panes see the same geometric horizon as the Earth passage.
// Read the shared orbit altitude only when that view is actually active.
fn aeroGlint(rd:vec3f)->vec3f{
    let nv=clamp(rd.y,-1.,1.);
    let heat=aeroCurve(1.-sat(dot(rd,c.sun.xyz)),.0037);
    if(c.fx.w>=310.&&c.fx.w<330.&&c.aux[4].w==310.){
        let R=6371./(6371.+max(.0,c.aux[4].z));
        let ground=-nv-sqrt(max(.0,1.-R*R));
        let disk=smoothstep(-.037,.041,ground);
        let sunSide=sat(.71+(c.sun.y-.437*min(.0,nv))*1.43+.647*dot(c.sun.xyz,rd));
        let limb=vec3f(.161,.517,.991)*aeroCurve(ground,.061);
        let albedo=vec3f(.151,.236,.361)*disk;
        let planetside=(limb+albedo)*(.147+.937*sunSide);
        let dielectric=vec3f(.027,.057,.091)*(.55+.41*sat(dot(c.sun.xyz,rd)+.5));
        return dielectric+planetside+heat*.153*c.key.rgb;
    }
    let air=vec3f(.127,.241,.413)*(.71+.841*aeroCurve(nv,.37));
    return air*smoothstep(-.33,.034,nv)+heat*.171*c.key.rgb+vec3f(.031,.041,.067);
}

// An analytic reflection of the real assembly hall. Areas are convolved
// in metres at the next hit to keep distant strips at the right brightness.
fn aeroStrip(delta:f32,halfWidth:f32,blur:f32)->f32{
    let q=max(blur,.006);
    return (1.-smoothstep(max(.0,halfWidth-q),halfWidth+q,abs(delta)))*min(1.,1.45*halfWidth/q);
}
fn aeroPeriod(x:f32,L:f32)->f32{
    return abs(fract(x/L+.5)-.5)*L;
}
fn aeroRoom(p:vec3f,rd:vec3f,fuzz:f32)->vec3f{
    let gate=c.aux[0];
    let span=c.aux[2];
    let inv=select(vec3f(-1.),vec3f(1.),rd>=ZERO)/max(abs(rd),vec3f(.000001));
    let dims=vec3f(span.z-.471,14.18,gate.y);
    let far=select(vec3f(-dims.x,gate.w,span.w),dims,rd>=ZERO);
    let t=max(vec3f(.0001),(far-p)*inv);
    let hit=min(t.x,min(t.y,t.z));
    let e=p+hit*rd;
    let blur=.023+hit*fuzz;
    let z=aeroPeriod(e.z-span.y,span.x);
    let x=abs(e.x);
    let y=e.y;
    let valve=c.aux[1];
    let fill=valve.x;
    let cool=vec3f(.447,.741,1.31);
    let warm=vec3f(1.,.486,.117);
    var wall=vec3f(.053,.081,.123)*fill;
    if(hit==t.x){
        let sleeve=aeroStrip(z,.171,blur);
        let bay=aeroStrip(y-5.184,1.17,blur)+aeroStrip(y-10.278,1.17,blur);
        let glass=bay*(1.-aeroStrip(aeroPeriod(z-.213,.90),.0371,blur))*(1.-sleeve);
        let strips=aeroStrip(z,.051,blur)*aeroStrip(y-7.63,3.271,blur);
        let blue=aeroStrip(aeroPeriod(y-1.82,5.123),.051,blur)*aeroStrip(z-.5*span.x,1.873,blur)*aeroStrip(y-4.39,3.631,blur);
        let amber=aeroStrip(y-.23,.041,blur)*aeroStrip(aeroPeriod(z-.471,7.873),1.436,blur);
        let beam=aeroStrip(y-9.97,.34,blur);
        wall*=1.-.531*sleeve-.317*beam;
        wall+=cool*fill*(.147*glass+5.183*strips+2.691*blue)+warm*fill*amber*3.114;
    }else if(hit==t.z && rd.z>.0){
        let seal=aeroStrip(y-.5*(gate.z+gate.w),.5*(gate.z-gate.w),blur);
        let sun=aeroStrip(x,gate.x,blur)*seal;
        let shutter=aeroPeriod(x-gate.x,3.906);
        let column=aeroStrip(shutter,.137,blur);
        let beam=aeroStrip(aeroPeriod(y+2.817,3.435),.073,blur);
        let signal=aeroStrip(x-gate.x-.174,.043,blur)*seal;
        let lamps=aeroStrip(shutter-1.97,1.147,blur)*(aeroStrip(y+2.34,.039,blur)+aeroStrip(y-6.517,.032,blur));
        let lintel=aeroStrip(y-gate.z-.133,.053,blur);
        wall*=1.-.621*column-.271*beam;
        wall+=vec3f(1.,.086,.027)*signal*valve.y*17.31+cool*fill*(lamps*2.83+lintel*4.67);
        let runway=vec3f(.194,.149,.111)+vec3f(1.19,.751,.413)*smoothstep(-.19,.07,rd.y);
        wall=mix(wall,runway,sun);
    }else if(hit==t.z){
        let bay=aeroPeriod(e.x-2.2,4.4);
        let pane=aeroStrip(bay,1.923,blur);
        let rack=(aeroStrip(y-6.18,1.934,blur)+aeroStrip(y-11.497,1.934,blur))*pane;
        let lights=(aeroStrip(y-8.12,.071,blur)+aeroStrip(y-13.437,.071,blur))*aeroStrip(bay,1.163,blur);
        wall+=cool*fill*(.213*rack+3.379*lights)+warm*fill*pane*aeroStrip(y-1.667,.079,blur)*3.726;
    }else if(rd.y>.0){
        let truss=aeroStrip(z,.361,blur);
        let crane=aeroStrip(abs(e.z-9.373)-.843,.331,blur)+aeroStrip(abs(e.z+22.971)-.843,.331,blur);
        wall=vec3f(.069,.10,.18)*fill*(1.-.71*truss)+warm*.244*crane;
    }else{
        wall=vec3f(.073,.111,.149)*fill*(.731+.269*smoothstep(-.83,.0,rd.y));
    }
    // Suspended softboxes intersect the ray before the higher roof.
    if(rd.y>.001){
        let boxTime=(12.092-p.y)*inv.y;
        let q=p+boxTime*rd;
        let ax=abs(q.x);
        let width=.019+fuzz*abs(boxTime);
        let row=aeroPeriod(q.z-span.y-span.x*.5,span.x);
        let delta=min(abs(ax-4.71),min(abs(ax-12.36),abs(ax-17.41)));
        let strip=aeroStrip(delta,.219,width)*aeroStrip(row,1.678,width);
        let casing=aeroStrip(delta,.341,width)*aeroStrip(row,1.831,width);
        let marker=aeroStrip(delta,.341,width)*aeroStrip(row-1.99,.054,width);
        if(boxTime>.0&&boxTime<hit){
            wall=wall*(1.-.67*casing)+fill*(4.741*cool*strip+2.371*warm*marker);
        }
    }
    return wall;
}
// Soft analytical contact and reflections from parts of the orbiter that
// lie outside the current frame or behind a visible screen-space surface.
fn aeroReflectBody(ro:vec3f,rd:vec3f,center:vec3f,radii:vec3f,softness:f32)->f32{
    let leg=rd/radii;
    let offset=(ro-center)/radii;
    let t=max(.0,-dot(leg,offset)/dot(leg,leg));
    let d=length(offset+t*leg);
    let blur=.09+softness*t;
    return 1.-smoothstep(max(.0,1.-blur),1.+blur,d);
}
fn aeroReflectShip(ro:vec3f,rd:vec3f)->f32{
    let main=aeroReflectBody(ro,rd,vec3f(.0,.137,.317),vec3f(2.175,1.847,10.214),.022);
    let port=aeroReflectBody(ro,rd,vec3f(-3.381,-2.607,-2.669),vec3f(.496,.59,.594),.056);
    let starboard=aeroReflectBody(ro,rd,vec3f(3.381,-2.607,-2.669),vec3f(.496,.59,.594),.056);
    let nose=aeroReflectBody(ro,rd,vec3f(.0,-2.792,6.182),vec3f(.337,.389,.39),.057);
    let gear=max(nose,max(port,starboard));
    let t=(-.87-ro.y)/max(.001,rd.y);
    let ray=ro+t*rd;
    let x=abs(ray.x);
    let z=ray.z;
    let lead=max(11.13-3.201*x,4.069-1.303*x);
    let dist=max(max(x-7.477,z-lead),-8.149-z);
    let blur=.23+t*.051;
    let wing=1.-smoothstep(-blur,blur,dist);
    return max(gear,max(main,wing));
}
fn aeroFeet(p:vec2f)->f32{
    let main=vec2f(abs(abs(p.x)-3.381)-.284,p.y+2.669)/vec2f(.191,.287);
    let nose=vec2f(abs(p.x)-.196,p.y-6.182)/vec2f(.116,.169);
    let dist=min(dot(main,main),dot(nose,nose));
    let feet=.693*exp2(-dist)+.227*exp2(-dist*.137);
    let dark=exp2(-s2(p.x/3.2)-s2((p.y+.31)/7.81));
    let base=exp2(-s2(p.x/5.13)-s2((p.y+4.76)/3.17));
    return (1.-.411*dark-.231*base)*(.99-.974*feet);
}

// BODY
 if(tag==330.||tag==331.||tag==332.){
    let st=uv/prm.xy;
    let tangent=aeroChart(p,n,uv);
    let woven=tag==330.;
    let rim=tag==332.;
    let dark=lum(a)<.16;
    let wave=floor(st.y);
    let wovenRow=select(.0,.5,h2(vec2f(wave,17.356))<.493);
    let offset=select(select(.0,.5,tag==331.)*wave,wovenRow,woven);
    let indices=st+vec2f(offset,.0);
    let tile=floor(indices);
    let f=fract(indices)-.5;
    let variation=h2(tile+vec2f(171.21,193.64))-.5;
    let pitch=prm.xy;
    let per=abs(f);
    let gap=(.5-per)*pitch;
    let dist=select(min(gap.x,gap.y),gap.x,rim);
    let footprint=max(fwidth(uv.x),fwidth(uv.y));
    let vis=1.-smoothstep(.019,.12,footprint);
    let bias=select(.00143,.00211,woven);
    let seal=(1.-smoothstep(.11*bias,bias+max(.00021,.637*footprint),dist))*vis;
    let one=tex(uv*.241+vec2f(.031,.379));
    let two=tex(uv*1.783+vec2f(.147,.861));
    let fibre=textile(uv*1.097,9);
    let soot=one.r*.467+two.r*.231+one.b*.302-.5;
    let roughTop=select(.273,.319,dark);
    let age=soot*roughTop+variation*select(.123,.292,dark);
    var fall=vec2f(.0);
    if(woven){
        let stitch=vec2f(dot(uv,vec2f(.704,.709)),dot(uv,vec2f(.709,-.704)))*35.1;
        let seam=aeroGrid(stitch.x,.059)+aeroGrid(stitch.y,.059);
        let sel=select(uv.x,uv.y,gap.x<gap.y);
        let seamTape=aeroAA(dist-.0091,.0017)*(1.-smoothstep(.003,.012,footprint));
        let safety=aeroAA(dist-.0153,.0013)*(1.-smoothstep(.004,.016,footprint));
        let thick=tex(uv*vec2f(.41,2.973)+vec2f(.041,.676));
        let warp=tex(uv*vec2f(2.917,.387)+vec2f(.19,.317));
        let localCrease=vec2f(warp.r-.5,thick.g-.5);
        let tuft=sin(TAU*stitch);
        let warpSlope=vec2f(tuft.x+tuft.y,tuft.x-tuft.y)*.019;
        let quilt=1.-smoothstep(.0029,.0081,footprint);
        let stitchAo=seamTape*(.741+.379*sin(sel*TAU*101.))+.57*safety;
        let crease=localCrease*.091+warpSlope*quilt;
        let discolor=vec3f(.061,.007,-.103)*variation;
        let fibres=tex(uv*vec2f(4.291,3.731));
        let near=.027*.76;
        let edge=exp2(-gap*gap/s2(near));
        let hollow=cos(PI*per.x)*cos(PI*per.y);
        let bump=(1.-smoothstep(.0012,.0061,footprint))*(.613+.384*sin(sel*TAU*189.));
        fall=sign(f)*edge*(.124+.113*variation)+f*.041;
        fall+=.081*fibre.xy+.031*(two.gb-.5)+crease;
        a*=1.+discolor+vec3f(.141*variation+.171*(fibres.b-.5));
        a*=max(.41,1.+age+.067*hollow+.211*fibre.z-.126*seam-.177*stitchAo*(.613+.673*bump));
        r+=.031*variation+.047*fibre.w;
    }else{
        let chamfer=exp2(-gap*gap/s2(.0043))*vis;
        let thin=tex(uv*vec2f(.117,2.733));
        let align=select(vec2f(1.,1.),vec2f(1.,.0),rim);
        fall=sign(f)*chamfer*align*.214+vec2f(two.r-.5,two.b-.5)*.064;
        let heat=tex(uv*vec2f(.093,.574));
        let grain=thin.g*.463+heat.g*.337+two.b*.2-.5;
        let darken=select(.0,.17,dark)*smoothstep(.34,.92,one.r+.26*grain);
        a*=clamp(1.+age+grain*.14-darken,.41,1.21);
        if(rim){
            let rib=tex(uv*vec2f(.059,.591));
            a*=vec3f(1.047,.999,.944)*(.81+.361*rib.r);
            r=.461+.076*grain;
        }
    }
    n=normalize(n+tangent[0]*fall.x+tangent[1]*fall.y);
    a*=1.-seal*select(.281,.693,dark);
    r=clamp(r+.09*soot,.237,.793);
    ao*=1.-seal*select(.117,.241,dark);
 }
 if(tag==333.){
    let rim=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
    let coating=.113*vec3f(.057,.111,.094)*smoothstep(.071,.274,rim);
    let nv=sat(dot(v,n));
    let reflected=reflect(-v,n);
    var sky=aeroGlint(reflected);
    if(c.fx.w==330.&&prm.x<.5){
        sky=aeroRoom(p,reflected,.0081);
        let edge=1.-smoothstep(.0,.144,rim);
        let sheen=vec3f(.063,.141,.184)+vec3f(.093,.031,.053)*sin(nv*9.471);
        sky=sky*(.89+.083*detail.r)+sheen*(.97-.461*edge);
    }
    let heat=aeroGrid(uv.y*117.,.027)*.04;
    a*=.47+.461*sat(rim*13.);
    a+=coating;
    r=.121+.03*mask.g;
    m=.489;
    radiance+=sky*(.184+.71*p5(1.-nv))*(.861+.214*detail.r-heat);
 }
 if(tag==334.){
    let weave=tex(l0*1.39);
    if(prm.x==3.){
        let st=eur(uv);
        let star0=smoothstep(-.31*fwidth(st),.31*fwidth(st)+.0001,st);
        a=mix(a,vec3f(.987,.582,.046),star0);
        emission+=.327*star0;
    }
    n=normalize(n+.027*basis*(vec3f(weave.b,weave.g,detail.g)-.5));
    a*=.941+.11*weave.r;
 }
 if(tag==335.){
    let grain=tex((spatial.xy+spatial.z*vec2f(-.571,.431))*prm.y*.856);
    let metalPlate=survey(spatial*prm.y*.317,n,basis,5);
    let scuffs=grain.r*.613+grain.g*.387-.5;
    n=normalize(n+metalPlate.d*.126+(.041*basis)*(vec3f(grain.g,detail.b,grain.b)-.5));
    if(prm.x==1.){
        let line=tex(spatial.xy*vec2f(.109,6.374));
        a*=.92+.176*line.r;
        r+=.04*(line.g-.5);
    }
    a*=max(.43,1.+scuffs*.181+.273*metalPlate.z);
    r=clamp(r+.167*metalPlate.g+.06*scuffs,.119,.791);
 }
 if(tag==338.){
    let t=c.eye.w;
    let beacon=aeroCurve(fract(t*.741)-.249,.053)+.73*aeroCurve(fract(t*.741)-.384,.033);
    if(prm.x==1.){emission*=.13+beacon;}
 }
 if(tag==336.){
    let xy=vec2f(radial(q.xz),q.y);
    let rubberGrain=tex(xy*vec2f(3.783,.579));
    let shoulder=smoothstep(.22,.31,abs(q.y));
    let width=length(q.xz);
    let serial=aeroGrid(xy.x*147.,.217)*aeroCurve(width-.783,.037);
    a*=.813+.373*rubberGrain.g+.13*serial*shoulder;
    n=normalize(n+basis*(rubberGrain.gbr-.5)*.043);
    r=.487+.177*shoulder+.114*rubberGrain.b;
    ao*=.287+.713*smoothstep(-3.181,-3.016,p.y);
 }
 if(tag==337.){
    let h=sat(-q.y/mo.x);
    let u=radial(q.xz);
    let inward=prm.x>.5;
    let quench=tex(vec2f(u*1.117,h*.113));
    let fineJet=tex(vec2f(u*4.83,1.477*h));
    let darken=mix(.437,.974,smoothstep(.07,.947,1.-h));
    let ceramicLayer=vec3f(.174,.089,.057)*aeroCurve(h-.37,.23);
    let rainbow=vec3f(.059,.121,.217)*aeroCurve(h-.613,.141);
    let channels=aeroGrid(u*113.,.151);
    let rings=aeroGrid(h*23.,.067);
    let patina=quench.r*.67+fineJet.g*.33-.5;
    let striation=1.-.413*channels-.097*rings;
    let core=1.-smoothstep(.019,.311,h);
    let stripe=sin(u*TAU*113.)*(1.-smoothstep(.007,.017,fwidth(u)));
    let radialSlope=normalize(vec3f(-q.z,.0,q.x)+vec3f(.0,.0001,.0))*stripe;
    n=normalize(n+basis*radialSlope*.057);
    if(inward){
        a=(a+ceramicLayer*.243+rainbow*.181)*(.97+.361*patina)*striation;
        m=.551;
        r=.351+.261*h;
        ao*=darken*(1.-.83*h);
        radiance+=(vec3f(.036,.054,.083)+core*vec3f(.026,.013,.007))*striation*darken*(1.-h);
        if(c.fx.w==330.){
            let glow=vec3f(.039,.071,.11)*sat(.537+.461*cos(TAU*u+2.631));
            radiance+=glow*striation*sat(1.-1.461*h);
        }
    }else{
        a=(a+ceramicLayer+rainbow)*(.931+.311*patina)*striation;
        r=.317+.149*quench.g;
        ao*=.847-.171*h;
    }
    n=normalize(n+basis*(fineJet.gbr-.5)*.094);
 }
 if(tag==339.){
    let co=spatial.xy+spatial.z*vec2f(.57,-.47);
    let crease=tex(co*.627);
    let foil=tex(co*1.713+.013*crease.gb);
    let ridge=1.-smoothstep(.0,.11,crease.a);
    let fold=(crease.gbr-.5)*.613+(foil.bgr-.5)*.451;
    n=normalize(n+basis*fold*(.671+ridge*.741));
    a*=.73+.43*crease.g+.273*foil.r;
    r=.261+.091*foil.b;
 }
 if(tag==340.){
    let apron=prm.x>.5;
    let st=p.xz;
    let dry=tex(st*.071);
    let sweep=tex(st*vec2f(.021,.284)+.007*dry.gb);
    let resin=tex(st*1.711+.0041*sweep.rg);
    let roughCast=survey(p*.181,n,basis,11);
    let seamX=aeroGrid((st.x+.211)/4.31,.0019);
    let seamY=aeroGrid((st.y-.469)/4.611,.0017);
    let seam=max(seamX,seamY);
    let marble=dry.r*.319+sweep.r*.291+resin.g*.217+resin.b*.173-.5;
    let arc0=length(st-vec2f(4.321,-.671))-4.736;
    let arc1=length(st+vec2f(6.91,7.357))-5.734;
    let wear0=min(abs(abs(arc0)-.821),abs(abs(arc1)-.68));
    let scuffed=1.-smoothstep(.043,.193,wear0+.033*(resin.r-.5));
    let grime=marble+.189*roughCast.z;
    let tyreTrack=scuffed*smoothstep(.417,.627,.713*sweep.r+.287*dry.g);
    let joint=1.-.674*seam;
    let face=normalize(s.n);
    let grain=vec3f(sweep.g+resin.b-1.,.0,sweep.b+resin.g-1.);
    let tint=clamp(1.+grime*.669-.231*tyreTrack,.39,1.29);
    a*=tint*joint;
    ao*=.97-.31*seam;
    if(apron){
        a*=max(.41,1.+roughCast.z*.917);
        r=clamp(.689+.327*roughCast.g+.273*grime,.379,.876);
        n=normalize(n+roughCast.d*.323+grain*.114);
    }else{
        let reflection=reflect(-v,normalize(n+grain*.033));
        let nv=sat(dot(v,n));
        let haze=clamp(.041+.097*grime+.017*tyreTrack,.019,.07);
        let room=aeroRoom(p,reflection,haze);
        let block=aeroReflectShip(p,reflection);
        let contact=aeroFeet(st);
        let f=.079+.437*p5(1.-nv);
        let bright=vec3f(.041,.053,.077)*c.aux[1].x;
        let reflected=mix(room,bright,block);
        radiance+=f*reflected*contact*(.831-.297*tyreTrack-.739*seam);
        a*=contact;
        ao*=contact*(1.-block*.674);
        r=clamp(.316+.117*roughCast.g+.267*grime+.097*tyreTrack,.159,.593);
        n=normalize(n+roughCast.d*.067+grain*.043);
    }
 }
 if(tag==341.||tag==344.){
    let localPoint=spatial*max(.071,prm.y);
    let rib=tex(localPoint.xy*vec2f(.093,2.411)+localPoint.z*vec2f(.069,.223));
    let coat=survey(localPoint*.29,n,basis,5);
    let freckle=tex((localPoint.xy+vec2f(-.417,.617)*localPoint.z)*1.391);
    let scum=tex((localPoint.xy+.437*localPoint.z)*vec2f(.173,.061));
    let grime=.333*scum.r+.217*freckle.g+.271*rib.r+.179*rib.b-.5;
    a*=max(.39,1.+.281*grime+.117*coat.z);
    r=clamp(r+.117*coat.g+.071*grime,.137,.887);
    n=normalize(n+.081*coat.d+.036*basis*(vec3f(freckle.b,scum.g,freckle.r)-.5));
    let foot=smoothstep(.0,.83,p.y-c.aux[0].w);
    if(tag==344.){
        let oil=tex(localPoint.xy*vec2f(.234,.023));
        let run=fract(localPoint.x/.136);
        let peak=1.-smoothstep(.167,.419,abs(run-.5));
        a*=max(.557,.683+.566*oil.g+.081*peak);
        r+=.071*peak;
        n=normalize(n+basis*vec3f(.041*sin(TAU*run),.0,.0));
        let edge=abs(p.x)-c.aux[0].x;
        let beacon=c.aux[1].y*aeroCurve(edge-.167,.797);
        radiance+=vec3f(.067,.009,.004)*beacon;
    }
    if(tag==341.&&prm.x==1.){
        let stripe=tex(localPoint.zy*vec2f(.473,11.021));
        a*=.876+.264*stripe.g;
        n=normalize(n+.074*basis*vec3f(.0,stripe.b-.5,stripe.r-.5));
    }
    ao*=.529+.471*foot;
 }
 if(tag==342.){
    let grit=tex(spatial.xz*1.613);
    let wearMark=tex(spatial.xz*.281+vec2f(.117,.439));
    let chip=1.-smoothstep(.321,.477,.631*grit.b+.369*wearMark.g);
    a*=max(.27,.871+.217*grit.r-.613*chip);
    r=.353+.067*grit.b+.113*chip;
    if(p.y<c.aux[0].w+.031){ao*=aeroFeet(p.xz);}
 }
 if(tag==343.){
    let state=c.aux[1];
    if(prm.x==.0){emission*=state.x;}
    if(prm.x==1.){emission*=.43+.57*state.w;}
    if(prm.x==2.){emission*=state.y;}
    if(prm.x==3.){emission*=.971-.911*state.z;}
    if(prm.x==4.){emission*=.83+.17*step(-.47,sin(2.731*c.eye.w+p.z*.416));}
 }
 if(tag==345.){
    let light=aeroRoom(p,reflect(-v,n),.011);
    let cache=tex(spatial.xy*vec2f(.481,.123)+.361*spatial.z);
    let angle=sat(dot(v,n));
    let occupied=select(.017,.094,prm.x>.5);
    let pigment=vec3f(.061,.227,.341)*occupied*(.7+.61*cache.g);
    radiance+=light*(.117+.59*p5(1.-angle))+pigment;
    r=.117+.043*cache.b;
    a*=.613+.361*cache.g;
    n=normalize(n+basis*(cache.bgr-.5)*.021);
 }
