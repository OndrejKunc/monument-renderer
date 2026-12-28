// Chromatic extinction over the high desert, a broken cloud deck and
// the sun reappearing around the lip of the nearest telescope.
fn twilight(d:vec3f,k:f32)->vec3f{
    let y=max(.001,d.y);
    let horiz=exp(-y*7.713);
    let cold=mix(vec3f(.061,.141,.217),vec3f(.006,.021,.051),smoothstep(.0,.47,y));
    let west=pow(sat(dot(normalize(vec3f(-.66,.111,-.76)),d)),6.);
    let hue=mix(vec3f(.741,.211,.079),vec3f(.781,.411,.167),sat(west));
    let edge=hue*exp(-s2(8.7*(y-.016)))*(.29+west);
    let gold=exp(-y*4.371)*vec3f(.211,.061,.041);
    let cloud=mix(cold*.46,edge+gold,horiz);
    let low=vec3f(.066,.043,.081)*exp(-s2(4.37*y));
    let horizon=cloud+gold*.413+low*.37;
    let night=vec3f(.013,.031,.067)*exp(-y*3.1)+.67*edge+vec3f(.001,.003,.009);
    return mix(horizon,night,k);
}
fn stratus(ray:vec3f,k:f32)->vec4f{
    let dir=ray.xz/(max(.033,ray.y)+.11);
    let st=dir*vec2f(.074,.141)+vec2f(c.eye.w*.0017,.157);
    let a=etch(st,.3);
    let b=etch(.571*st+.049*a.rg+.53,.17);
    let e=etch(1.71*st+.034*a.gb,.416);
    let density=.391*a.r+.37*b.b+.181*e.b+.058*a.g;
    let high=1.-smoothstep(.0,.57,ray.y);
    let field=smoothstep(.537,.763,density)*high;
    let edge=exp(-s2(14.1*(density-.593)));
    let warm=mix(AMBER,vec3f(.41,.211,.13),k)*edge*.416;
    let base=mix(vec3f(.049,.021,.051),vec3f(.017,.036,.071),k);
    return vec4f((base+warm*high)*(.39+.61*high),field*(.671-.29*k));
}
fn nightWay(dir:vec3f,k:f32)->vec3f{
    let p=zturn(xturn(dir,-.471),.136);
    let gal=dustBand(p);
    let thin=veil(p*.64);
    let frost=veil(p*2.7+.047*thin.bgr);
    let filament=veil(p*7.91+.14*thin.rbg);
    let plume=pow(sat(.47*thin.g+.41*frost.r+.24*filament.b),3.7);
    let cloud=mix(vec3f(.161,.47,.77),vec3f(.89,.349,.127),.57*thin.r+.31*frost.b);
    let sky=gal.rgb*(1.71+.767*frost.r)+plume*cloud*.081;
    return sky*mix(.571,1.617,k);
}
// Integrate over the sun's angular diameter. As it passes behind a
// member of the feed truss only the covered portion of the source is lost.
fn dishSun(sensorPos:vec2f,jitter:f32)->vec3f{
    let sun=c.aux[2].xyz;
    let clip=c.vp*vec4f(sun,.0);
    if clip.w<.137 {return ZERO;}
    let pivot=vec2f(.5)+vec2f(.5,-.5)*clip.xy/clip.w;
    let extent=min(pivot,1.-pivot);
    let framing=smoothstep(-.037,.041,min(extent.x,extent.y));
    if framing<=.0 {return ZERO;}
    let trail=c.lens.x*.0073;
    let arm=jitter*TAU;
    let center=pivot*c.resolution.xy;
    var coverage=.0;
    for(var i=0;i<7;i++){
        let angle=arm+f32(i)*2.399963;
        let r=trail*sqrt((f32(i)+.33)/7.);
        let atSun=vec2i(clamp(center+r*vec2f(cos(angle),sin(angle)),vec2f(.0),c.resolution.xy-1.));
        let zSun=textureLoad(distanceTex,atSun,0);
        coverage+=step(.999997,zSun);
    }
    let visible=coverage*(1./7.)*framing;
    let xy=(pivot-.5)*vec2f(c.resolution.z,-1.);
    let d=sensorPos-xy;
    let r=length(d);
    let amber=vec3f(1.,.451,.139);
    let gold=vec3f(1.,.773,.481);
    let ray=pow(sat(.47+.53*cos(10.*atan2(d.x,d.y))),19.);
    let diffraction=ray*exp(-r*28.)+.073*exp(-abs(d.y)*229.-abs(d.x)*7.41);
    let flare=exp(-r*21.31)+.071*exp(-r*4.11);
    let prism=length(sensorPos+xy*.691);
    let ghost=exp(-s2(71.*(prism-.044)))+.27*exp(-s2(13.*prism));
    let spot=ICE*.019*ghost+gold*.671*diffraction;
    return visible*(spot+amber*.73*flare+lensStar(d,amber,.31));
}
fn dishMotes(rd:vec3f,far:f32,jitter:f32)->vec3f{
    let reach=min(91.,far);
    let wind=vec3f(.031,.0,-.013)*c.eye.w;
    let alignment=sat(dot(rd,c.aux[2].xyz));
    let fwd=.019+.19*pow(alignment,6.)+1.23*pow(alignment,31.);
    let ds=reach/9.;
    var total=.0;
    for(var k=0;k<9;k++){
        let t=ds*(jitter+f32(k));
        let p=c.eye.xyz+rd*t;
        if p.y>21. {continue;}
        let dust=veil(p*vec3f(.014,.049,.011)-wind);
        let shreds=veil(.031*p+.173*dust.gbr-wind*.31);
        let density=smoothstep(.317,.791,.69*dust.r+.31*shreds.g);
        let low=exp(-max(.0,p.y)*.161);
        // Intersect a sun ray with the moving aperture. This cast lives
        // in world space even if the light is outside the camera gate.
        let axis=c.aux[3].xyz;
        let centre=c.aux[0].xyz-axis*2.023;
        let incoming=dot(c.aux[2].xyz,axis);
        let s=dot(centre-p,axis)/select(incoming,.0001,abs(incoming)<.0001);
        let cut=distance(p+c.aux[2].xyz*s,centre);
        let shadow=select(1.,smoothstep(7.31,8.231,cut),s>.0);
        total+=density*low*(.19+.81*shadow)*exp(-t*.0117);
    }
    return vec3f(1.,.419,.121)*(.0131*fwd*total*ds);
}
fn arrayContact(at:vec2i,point:vec3f,len:f32,jitter:f32)->f32{
    let n=normalize(textureLoad(normalsTex,at,0).xyz*2.-1.+vec3f(.00001));
    let range=min(1.17,.23+.017*len);
    let disk=min(111.,c.lens.x*range/max(.417,len));
    var sum=.0;
    var direction=vec2f(cos(jitter*TAU),sin(jitter*TAU));
    for(var i=0;i<8;i++){
        direction=spin(2.399963)*direction;
        let t=(f32(i)+fract(11.13*jitter)+.317)/8.71;
        let screen=vec2f(at)+.5+direction*(1.171+disk*t*t);
        if any(screen<vec2f(.0)) || any(screen>=c.resolution.xy) {continue;}
        let pixel=vec2i(screen);
        let z0=textureLoad(distanceTex,pixel,0);
        if z0>=1. {continue;}
        let p=world((vec2f(pixel)+.5)/c.resolution.xy,z0);
        let v=p-point;
        let d=length(v);
        let side=max(.0,dot(n,v)/max(.0001,d)-.079);
        sum+=side*(1.-smoothstep(.011,1.173,d/range));
    }
    return 1.-min(.671,sum*.233)*(1.-smoothstep(41.,103.,len));
}
fn warningHead(rd:vec3f,len:f32)->vec3f{
    let light=c.aux[0].xyz+c.aux[3].xyz*.963;
    let v=light-c.eye.xyz;
    let reach=dot(v,rd);
    let delta=v-reach*rd;
    let r=length(delta);
    let power=.31+.69*pow(.5+.5*cos(c.eye.w*6.37+.03*light.x),3.7);
    let halo=.31*exp(-r*6.413)+.237*exp(-r*19.7);
    let line=.111*exp(-abs(delta.y)*71.31-r*2.7);
    return vec3f(1.,.073,.011)*power*(halo+line)*(1.-smoothstep(.191,.347,reach-len));
}
// BODY
if c.fx.w==321. || c.fx.w==322. {
    let light=c.aux[2].xyz;
    let night=select(.16,.76,c.fx.w==322.);
    let skyTone=twilight(sight,night);
    let streak=stratus(sight,night);
    let jitter=ign(px.clip.xy+vec2f(11.13,18.447)*c.resolution.w);
    let len=select(distance(c.eye.xyz,p),c.optics.w,z>=1.);
    let toward=sat(dot(light,sight));
    let glare=pow(toward,9.);
    if z>=1. {
        let start=select(.41,.19,c.fx.w==322.);
        let stars=col*smoothstep(.071,start,sight.y)*(.63+.27*night);
        let cloud=nightWay(sight,night)*smoothstep(.097,.471,sight.y);
        col=mix(skyTone+cloud+stars,streak.rgb,streak.a);
        if c.fx.w==321. {
            let rad=length(sight-light);
            let disc=1.-smoothstep(.0069,.0077,rad);
            let solar=vec3f(1.,.49,.171);
            let core=solar*(disc*47.7+3.717*exp(-rad*41.7));
            let sky=solar*(.137*glare+.447*pow(toward,93.));
            col+=(core+sky)*(1.-.77*streak.a);
        } else {
            let beacon=normalize(vec3f(-.094,.59,-.76));
            let offset=sight-beacon;
            let strength=.31+5.71*smoothstep(.08,.91,c.tick.x);
            let view=c.vp*vec4f(beacon,.0);
            let spot=sensor-.5*view.xy/view.w*vec2f(c.resolution.z,1.);
            let r=length(spot);
            let core=9.1*exp(-s2(r/.0039))+.571*exp(-s2(r/.0087));
            let lens=abs(roll2(spot,.314));
            let petal=min(lens.y,abs(.8660254*lens.x-.5*lens.y));
            let ice=ICE*(core+.08*exp(-petal*1393.-r*27.)+.461*exp(-r*96.));
            col+=strength*(ice+ICE*.073*exp(-length(offset)*14.31));
        }
    } else {
        let density=c.fog.w*mix(1.,.49,smoothstep(7.,97.,p.y));
        let vis=exp(-density*len);
        let glow=vec3f(.491,.213,.096)*glare*(1.-night);
        let scattering=skyTone*.291+vec3f(.023,.043,.071)+glow;
        let local=textureLoad(directTex,at,0).rgb;
        if len<103. {
            let ao=arrayContact(at,p,len,jitter);
            col=mix(scattering,local*ao,vis);
        } else {
            col=mix(scattering,local,vis);
        }
        if len>41. && p.y<39. {
            // A second veil of windblown dust gathers at the foot of
            // the range. Sample at its crossing with the sight line so
            // the low streaks slide across distant towers in parallax.
            let crossPoint=c.eye.xyz+min(len,113.)*sight;
            let wind=vec3f(-.031*c.eye.w,.03,.17);
            let striae=veil(crossPoint*vec3f(.007,.039,.013)+wind);
            let streaks=veil(crossPoint*vec3f(.017,.061,.031)+.147*striae.gbr+wind*.71);
            let field=smoothstep(.43,.831,.67*striae.g+.33*streaks.r);
            let belt=exp(-s2((crossPoint.y-3.1)/13.71))*(1.-smoothstep(17.,39.,p.y));
            let beam=vec3f(.169,.117,.127)+vec3f(.911,.417,.093)*glare;
            col+=beam*field*belt*smoothstep(41.,137.,len)*.591;
        }
        if len>237. {
            let normal=textureLoad(normalsTex,at,0).rgb*2.-1.;
            let stones=veil(.089*p);
            let ridges=veil(.017*p+.069*stones.rgb);
            let snow=smoothstep(.641,.993,.47*normal.y+.31*ridges.r+.371*stones.g);
            let duskEdge=sat(dot(normal,normalize(vec3f(-.746,.461,.273))));
            let hill=(.061+.171*snow)*(.31+.69*ridges.b)*duskEdge;
            col+=hill*mix(DAWN,vec3f(.34,.436,.671),.63)*exp(-.00076*len);
        }
    }
    if c.fx.w==321. {
        col+=dishSun(sensor,jitter)+dishMotes(sight,len,jitter);
    }
    col+=warningHead(sight,len);
}
