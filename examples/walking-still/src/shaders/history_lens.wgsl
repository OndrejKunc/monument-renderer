// Wind sweeps a sheet of grit beneath the feet. Local plumes break away
// downwind from each runner of the hauling sled. Coordinates follow the sled.
fn historyQuarry(rd:vec3f,lim:f32,rand:f32,background:vec3f)->vec3f{
    let t=c.eye.w-c.aux[0].z;
    let origin=vec3f(.078+.737*t-c.aux[0].x,.015,-4.57);
    let ro=c.eye.xyz-origin;
    let cut=intersectBox(ro,rd,vec3f(-18.,-.18,-12.),vec3f(21.,2.31,3.54),lim);
    if(cut.x>=cut.y){return background;}
    let dx=(cut.y-cut.x)/16.;
    var tr=1.;
    var tint=ZERO;
    for(var k=0;k<16;k++){
        let p=ro+rd*(cut.x+(f32(k)+rand)*dx);
        let q=p+vec3f(1.626*t,-.409*t,.071*t);
        let coarse=vapour(q*vec3f(.117,.341,.198));
        let fine=vapour(q*.551+coarse.gbr*.213);
        let streak=.66*coarse.r+.34*fine.g;
        let h=max(.0,p.y);
        let lee=sat(-p.x*.167);
        let edge=1.-smoothstep(1.,3.59,p.z);
        let spread=.31+lee*.633;
        let wake=exp2(-s2((p.x+.732)*.413)-s2(h/spread)-s2((abs(p.z)-.517)/spread));
        let line=exp2(-s2((p.x-3.28)*.274)-s2(h/.237)-s2((abs(p.z)-.491)*2.181));
        let sheet=.141*exp2(-h*1.537);
        // A gust of quarry dust moves with the advancing paving stones.
        // It catches the last runners of the sled and then clears the army.
        let front=c.eye.w-64.506+.083*(p.x+origin.x)+.041*p.z;
        let grit=exp(-s2(front/.266))*exp(-s2(h/(.47+2.36*streak)));
        let tau=dx*edge*((wake*2.17+line*.671+sheet)*smoothstep(.297,.817,streak)
                  +grit*(.117+1.27*smoothstep(.22,.747,streak)));
        let opacity=1.-exp(-tau);
        let dust=mix(vec3f(.583,.273,.126),vec3f(2.091,1.31,.683),smoothstep(.211,.773,streak));
        tint+=tr*opacity*dust;
        tr*=1.-opacity;
    }
    return tint+tr*background;
}
fn historyCenser(rd:vec3f,lim:f32,rand:f32,background:vec3f,at:vec3f)->vec3f{
    let ro=c.eye.xyz+vec3f(c.aux[0].x,.0,.0)-at;
    let cut=intersectBox(ro,rd,vec3f(-1.793,-.053,-.91),vec3f(.94,2.317,.91),lim);
    if(cut.x>=cut.y){return background;}
    let t=c.eye.w-c.aux[0].z;
    let dx=(cut.y-cut.x)/31.;
    var tr=1.;
    var glow=ZERO;
    for(var k=0;k<31;k++){
        let p=ro+rd*(cut.x+(f32(k)+.328+.344*rand)*dx);
        let y=max(.0,p.y);
        let wind=.23+.11*sin(5.3*t-4.1*y+at.x);
        let drift=vec3f(y*wind,.0,.041*y*cos(7.21*y+4.141*t));
        let q=p+drift+vec3f(.0,-1.558*t,at.x);
        let shape=vapour(q*.551);
        let curl=vapour(q*1.111+.241*shape.brg);
        let tongues=vapour(q*2.278+.137*curl.gbr);
        let noise=.487*shape.b+.306*curl.g+.207*tongues.r;
        let r=length((p+drift).xz);
        let amount=sat(.846-1.527*r-1.013*y+1.777*(noise-.49));
        let smog=sat(noise-.34)*exp2(-s2(r/.346))*smoothstep(.392,1.067,y)*(1.-smoothstep(1.156,2.112,y));
        let tau=dx*(.761*smog+19.*amount);
        let opaque=1.-exp(-tau);
        let hot=mix(vec3f(1.913,.207,.007),vec3f(6.191,1.681,.081),smoothstep(.0,.27,amount));
        let flame=mix(hot,vec3f(10.773,6.263,1.311),smoothstep(.213,.596,amount));
        let fire=mix(vec3f(.317,.244,.193),flame,smoothstep(.0,.111,amount));
        glow+=tr*opaque*fire;
        tr*=1.-opaque;
        if(tr<.017){break;}
    }
    return glow+tr*background;
}
// The same window spacing and light angle as the patterned pool on the
// floor. Stone dust catches the beam before it reaches the wrist.
fn historyNave(rd:vec3f,lim:f32,rand:f32,background:vec3f)->vec3f{
    let ro=c.eye.xyz+vec3f(c.aux[0].x,.0,.0);
    let cut=intersectBox(ro,rd,vec3f(-21.,-.1,-16.051),vec3f(22.,11.37,3.8),lim);
    if(cut.x>=cut.y){return background;}
    let dx=(cut.y-cut.x)/23.;
    let t=c.eye.w-c.aux[0].z;
    var scatter=ZERO;
    for(var k=0;k<23;k++){
        let p=ro+rd*(cut.x+(f32(k)+rand)*dx);
        let u=p.xy-vec2f(.0,6.942)-vec2f(.368,-.387)*(p.z+16.058);
        let q=vec2f(fract((u.x+.044)/7.836)*7.836-3.918,u.y)/2.273;
        let radius=length(q);
        let phase=atan2(q.y,q.x)*12.;
        let spoke=.5+.5*cos(phase);
        let light=mix(vec3f(.211,.347,.843),vec3f(.964,.547,.274),spoke);
        let grains=vapour((p+vec3f(.151*t,.184*t,.0))*.124);
        let beam=(1.-smoothstep(.797,1.195,radius))*(.43+.64*grains.g);
        let focus=.33+.47*spoke+.17*sin(21.*radius);
        scatter+=dx*focus*beam*.029*light;
    }
    return background+scatter;
}
// Exhaled water condenses against the muzzle and breaks up in the wind.
fn historyBreath(rd:vec3f,lim:f32,rand:f32,source:vec3f,side:f32)->f32{
    let ro=c.eye.xyz-source;
    let cut=intersectBox(ro,rd,vec3f(-1.631,-.746,-.49),vec3f(.976,.376,.49),lim);
    if(cut.x>=cut.y){return .0;}
    let t=c.eye.w-c.aux[0].z;
    let dx=(cut.y-cut.x)/13.;
    var coverage=.0;
    for(var k=0;k<13;k++){
        let p=ro+rd*(cut.x+(f32(k)+rand)*dx);
        let along=max(.0,dot(p,vec3f(.719*side,-.641,.0)));
        let centre=vec3f(.719*side,-.641,.0)*along-vec3f(.44*along*along,.0,.0);
        let dist=length(p-centre);
        let noise=vapour((p+vec3f(.127-side*.414,.521,.0)*t)*1.046);
        let mist=smoothstep(.23,.817,noise.r+.172*noise.b);
        let amount=smoothstep(-.374,1.,sin(4.137*t-4.047*along+side*2.761));
        let parcel=exp2(-s2(dist/(.053+.273*along))-s2(along/.619));
        coverage+=3.164*dx*mist*amount*parcel;
    }
    return coverage;
}
fn historyFlurries(rd:vec3f,lim:f32,rand:f32,background:vec3f)->vec3f{
    let ro=c.eye.xyz;
    let t=c.eye.w-c.aux[0].z;
    let tail=c.aux[1].x;
    let end=min(43.,lim);
    let dx=end/16.;
    let mist=vec3f(.661,.749,.859)*(.82+.21*sat(rd.y+.18));
    var total=historyBreath(rd,lim,rand,c.aux[1].yzw,1.)+historyBreath(rd,lim,rand,c.aux[5].xyz,-1.);
    for(var k=0;k<16;k++){
        let range=(f32(k)+rand)*dx;
        let p=ro+rd*range+vec3f(c.aux[0].x,.0,.0);
        let q=p+vec3f(3.41*t,1.083*t,.0);
        let layer=vapour(q*vec3f(.073,.151,.093));
        let grains=vapour(q*.427+layer.rgb*.18);
        let streak=smoothstep(.309,.79,.76*layer.r+.24*grains.b);
        let height=exp2(-abs(p.y+.17)*.72);
        total+=streak*height*dx*.043+tail*dx*streak*.094;
    }
    return mix(background,mist,1.-exp(-total));
}
fn historyBoilers(rd:vec3f,lim:f32,rand:f32,background:vec3f)->vec3f{
    let m=c.aux[1];
    let yaw=mat3x3f(vec3f(.97062,-m.w,.24062),vec3f(m.w,1.,.0),vec3f(-.24062,.0,.97062));
    let ro=yaw*(c.eye.xyz-m.xyz);
    let dir=yaw*rd;
    let cut=intersectBox(ro,dir,vec3f(-18.,17.54,-8.),vec3f(88.,39.,14.),lim);
    if(cut.x>=cut.y){return background;}
    let t=c.eye.w-c.aux[0].z;
    let dx=(cut.y-cut.x)/23.;
    var tr=1.;
    var glow=ZERO;
    for(var k=0;k<23;k++){
        let q=ro+dir*(cut.x+(f32(k)+rand)*dx);
        let noise=vapour((q-vec3f(10.731*t,3.24*t,.0))*.044);
        let rough=vapour((q-vec3f(8.13*t,2.117*t,.0))*.147+noise.gbr*.173);
        let f=.67*noise.r+.33*rough.g;
        var amount=.0;
        for(var j=-1;j<2;j++){
            let x=q.x-(16.*f32(j)+.914);
            let r=1.796+.127*max(.0,x);
            let y=18.311+1.383*sqrt(max(.0,x))+.041*x;
            let d=length(vec2f(q.y-y,q.z-.074*x))+.31*r;
            let edge=smoothstep(-2.41,.4,x)*(1.-smoothstep(28.,71.,x));
            amount+=edge*sat(1.-d/r+1.271*f);
        }
        let opacity=1.-exp(-dx*amount*(.311+.691*f));
        let tint=mix(vec3f(.041,.063,.071),vec3f(.346,.316,.231),smoothstep(.26,.834,f));
        let distant=mix(tint,c.fog.rgb,.346);
        glow+=tr*opacity*distant;
        tr*=1.-opacity;
    }
    return glow+tr*background;
}
// The self-shadowing cumulus bank from What Comes After Us. Advection follows
// the camera ship. Two optical-depth samples catch light on the ridges.
fn historyCloud(p:vec3f)->f32{
    let a=vapour(p*.00191);
    let b=vapour(p*.00521+.11*a.gbr);
    let d=vapour(p*.016+.15*b.brg);
    return p.y+64.-((a.r-.47)*101.+(b.r-.51)*38.+(d.g-.38)*13.);
}
fn historyUpdraft(rd:vec3f,lim:f32,rand:f32,background:vec3f)->vec3f{
    let t=c.eye.w-c.aux[0].z;
    let ro=c.eye.xyz+vec3f(197.+7.12*t,-4.+1.7*t,-83.+32.198*t);
    let solar=dot(rd,c.sun.xyz);
    let low=vec3f(.152,.246,.381)+vec3f(1.,.51,.19)*.671*pow(sat(solar),7.);
    var sky=mix(vec3f(.035,.084,.173),background*.67,smoothstep(-.1,.24,rd.y));
    sky=mix(sky,low,.72*exp(-abs(rd.y)*15.));
    sky+=c.key.rgb*(.091*exp(-9.*(1.-solar))+.052*exp(-40.*(1.-solar)));
    if(rd.y>.081){return sky*(1.-c.aux[1].x*.624);}
    let far=min(lim,min(871.,151./max(.031,-rd.y)));
    var ds=rand*.841;
    var tr=1.;
    var color=ZERO;
    let rim=pow(sat(solar),12.);
    for(var k=0;k<96;k++){
        if(ds>=far){break;}
        let p=ro+rd*ds;
        let h=historyCloud(p);
        // A far shell and a silver lining cannot share a uniform, 18 m step.
        // Move quickly in clear air. Resolve the visible outer metres closely.
        let dx=clamp(.373*(h-5.),2.613,21.417);
        if(h<4.){
            let amount=1.-exp(-.147*dx*(1.-smoothstep(-9.,4.,h)));
            let nearLit=historyCloud(p+c.sun.xyz*19.);
            let farLit=historyCloud(p+c.sun.xyz*51.);
            let sun=smoothstep(-9.,17.,nearLit)*.72+.28*smoothstep(-3.,29.,farLit);
            let tint=mix(vec3f(.053,.108,.216),vec3f(.267,.344,.451),smoothstep(-21.,4.,h));
            let light=tint+c.key.rgb*(.119+.246*rim)*sun;
            color+=tr*amount*mix(light,low,1.-exp(-ds*.00237));
            tr*=1.-amount;
            if(tr<.009){break;}
        }
        ds+=dx;
    }
    return (sky*tr+color)*(1.-c.aux[1].x*.624);
}
// BODY
 if(c.fx.w==22. || c.fx.w==23.){
    if(c.eye.w<65.12){
       let dust=historyQuarry(ray,dist,rand,col);
       col=mix(dust,col,smoothstep(64.16,65.12,c.eye.w));
    }
    if(c.eye.w>64.13){
       let x=c.aux[5].x;
       let near=historyCenser(ray,dist,rand,col,vec3f(x-1.846,1.32,-2.631));
       let fire=historyCenser(ray,dist,rand,near,vec3f(7.811+x,1.32,-2.613));
       col=mix(col,fire,smoothstep(64.13,65.15,c.eye.w));
    }
 }
 if(c.fx.w==25.){col=historyNave(ray,dist,rand,col);}
 if(c.fx.w==26.){col=historyFlurries(ray,dist,rand,col);}
 if(c.fx.w==27.){col=historyBoilers(ray,dist,rand,col);}
 if(c.fx.w==28. && d>=.99999995){col=historyUpdraft(ray,dist,rand,col);}
