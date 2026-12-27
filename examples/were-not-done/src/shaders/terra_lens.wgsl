// ATLAS_IN_LIGHT
// Spherical Earth in kilometres. The first three rows of c.vp retain the
// camera shift and aperture sample. Reconstruct the ray without subtracting
// nearby points in the foreground scene's coordinate system.
const TERRA_R=6371.;
const TERRA_SKY=120.;
const TERRA_RAY=vec3f(.005802,.013558,.033100);
const TERRA_OZONE=vec3f(.000650,.001881,.000085);
const TERRA_MOON=vec3f(.366,.888,.281);
const TERRA_SOLAR=vec3f(13.13,12.41,11.67);

fn terraRay(uv:vec2f)->vec3f {
    let v=transpose(c.vp);
    let forward=v[3].xyz;
    let skew=vec2f(dot(v[0].xyz,forward),dot(v[1].xyz,forward));
    let axisX=v[0].xyz-skew.x*forward;
    let axisY=v[1].xyz-skew.y*forward;
    let a=uv*vec2f(2.,-2.)+vec2f(-1.,1.)-skew;
    return normalize(forward+axisX*(a.x/dot(axisX,axisX))+axisY*(a.y/dot(axisY,axisY)));
}
fn terraBasis()->mat3x3f {
    let p=c.aux[4].xy;
    let cs=cos(p);
    let sn=sin(p);
    return mat3x3f(vec3f(-sn.y,cs.y,0.), vec3f(cs.y*cs.x,sn.y*cs.x,sn.x),
                   vec3f(cs.y*sn.x,sn.y*sn.x,-cs.x));
}
fn terraLonLat(n:vec3f)->vec2f {
    return vec2f(atan2(n.y,n.x),asin(clamp(n.z,-1.,1.)))*(180./PI);
}
fn terraEurope(ll:vec2f)->vec2f {
    return (ll-vec2f(-27.,76.))*vec2f(1./84.,-1./48.);
}
fn terraWorld(ll:vec2f)->vec2f {
    return ll*vec2f(1./360.,-1./180.)+.5;
}
fn terraIn(uv:vec2f)->f32 {
    let a=.5-abs(uv-.5);
    return smoothstep(.0012,.024,min(a.x,a.y));
}
fn terraTile(uv:vec2f,base:vec2f,wh:vec2f,mip:f32)->vec4f {
    let lod=clamp(mip,0.,7.);
    let guard=vec2f(.5005*exp2(ceil(lod)));
    let xy=clamp(uv*wh,guard,wh-guard);
    return textureSampleLevel(atlas,linearAtlas,(base+xy)/8192.,lod);
}
fn terraField(ll:vec2f,foot:f32)->vec4f {
    let uv=terraEurope(ll);
    let strength=terraIn(uv);
    var a=vec4f(0.);
    if(strength>0.){
        a=terraTile(uv,vec2f(0.),vec2f(8192.,4096.),log2(max(.01,foot))-.43);
    }
    if(strength<1.){
        let b=terraTile(terraWorld(ll),vec2f(0.,4096.),vec2f(4096.,2048.),log2(max(.01,foot)) - 3.36);
        a=mix(b,a,strength);
    }
    return a;
}
fn terraAlbedo(ll:vec2f,foot:f32)->vec4f {
    let uv=terraEurope(ll);
    let strength=terraIn(uv);
    var a=vec4f(0.);
    if(strength>0.){
        a=terraTile(uv,vec2f(0.,6144.),vec2f(4096.,2048.),log2(max(.01,foot))-1.53);
    }
    if(strength<1.){
        let b=terraTile(terraWorld(ll),vec2f(4096.),vec2f(4096.,2048.),log2(max(.01,foot))-3.52);
        a=mix(b,a,strength);
    }
    return a;
}
fn terraQuad(xy:vec2i,origin:vec2i)->f32 {
    let sample4=textureLoad(atlas,origin+xy/2,0);
    return sample4[(xy.x&1)+2*(xy.y&1)];
}
fn terraParcel(p:vec2f,base:vec2i,size:vec2f,weight:f32,orig:f32)->f32 {
    let a=min(p,size-2.-p);
    let fade=weight*smoothstep(1.,67.,min(a.x,a.y));
    if(fade<=0.){return orig;}
    let i=vec2i(floor(p));
    let f=fract(p);
    let q=mix(mix(terraQuad(i,base),terraQuad(i+vec2i(1,0),base),f.x),
              mix(terraQuad(i+vec2i(0,1),base),terraQuad(i+vec2i(1),base),f.x),f.y);
    return mix(orig,q,fade);
}
fn terraHigh(ll:vec2f,foot:f32,orig:f32)->f32 {
    if(foot>=1.76){return orig;}
    let v=ll*vec2f(1.,-1.);
    let p=(v+vec2f(9.5,54.05))*240.-.5;
    let a=terraParcel(p,vec2i(4096,6656),vec2f(8192.,3072.),1.-smoothstep(.42,1.76,foot),orig);
    if(foot>.52){return a;}
    let weight=1.-smoothstep(.14,.52,foot);
    let b=terraParcel((v-vec2f(.70,-49.70))*600.-.5,vec2i(5376,6144),vec2f(2048.,1024.),weight,a);
    let d=terraParcel((v-vec2f(-1.44,-52.33))*600.-.5,vec2i(6400,6144),vec2f(1536.,1024.),weight,b);
    return terraParcel((v-vec2f(7.25,-46.33))*576.-.5,vec2i(7168,6144),vec2f(2048.,1024.),weight,d);
}

// Optical-depth lookup. Zenith angle is displaced by the depression of the
// geometric horizon, giving more resolution to the solar terminator.
fn terraDirect(h:f32,mu:f32)->vec3f {
    let y=clamp(h,0.,TERRA_SKY);
    let dip=sqrt(y*(2.*TERRA_R+y))/(TERRA_R+y);
    let uv=sqrt(vec2f(sat((mu+dip+.012)/1.22),y/TERRA_SKY));
    let q=textureSampleLevel(atlas,linearAtlas,(vec2f(4096.5,6144.5)+vec2f(1023.,255.)*uv)/8192.,0.).rgb;
    return (q*q)*(q*q);
}
fn terraDiffuse(h:f32,mu:f32)->vec3f {
    let uv=vec2f(sat((mu+.34)/1.34),sqrt(sat(h/TERRA_SKY)));
    let q=textureSampleLevel(atlas,linearAtlas,(vec2f(5120.5,6144.5)+vec2f(255.,127.)*uv)/8192.,0.).rgb;
    return (q*q)*(q*q)*.0625;
}
fn terraSpan(r:f32,impact:f32)->f32 {
    return sqrt(max(0.,(r-impact)*(r+impact)));
}
fn terraH(x:f32,impact:f32)->f32 {
    let a=x*x+(impact-TERRA_R)*(impact+TERRA_R);
    return a/(sqrt(a+TERRA_R*TERRA_R)+TERRA_R);
}
fn terraFoot(p:vec3f,rd:vec3f,dx:f32)->f32 {
    let angle=abs(dot(normalize(p),rd));
    return max(.008,dx/c.lens.x*min(5.,inverseSqrt(max(.01,angle))));
}
fn terraElev(n:vec3f,foot:f32)->f32 {
    let data=terraField(terraLonLat(n),foot);
    return data.r*6.265*data.b;
}
// x is distance along the ray relative to its nearest approach. This keeps
// the precision of the mountain intersection above a dim, faraway limb.
fn terraIntersect(P:vec3f,rd:vec3f,impact:f32,eyeX:f32)->f32 {
    let R=TERRA_R;
    if(impact>R+6.32 || eyeX>=0.){return 1e8;}
    let high=terraSpan(R+6.32,impact);
    let first=max(-high,eyeX);
    let last=select(high,-terraSpan(R,impact),impact<=R);
    let count=select(6,15,impact>R-120.);
    var a=first;
    var fa=terraH(first,impact);
    for(var j=1;j<=count;j++){
        let b=mix(first,last,f32(j)/f32(count));
        let p=P+b*rd;
        let foot=terraFoot(p,rd,b-eyeX);
        let fb=terraH(b,impact)-terraElev(normalize(p),foot);
        if(fb<=.00064){
            if(j==count && abs(fb)<.00064){return last;}
            var lo=a;
            var hi=b;
            var upper=fb;
            for(var k=0;k<3;k++){
                let x=mix(lo,hi,clamp(fa/max(.0001,fa-upper),.027,.973));
                let gap=terraH(x,impact)-terraElev(normalize(P+x*rd),foot);
                if(gap>0.){lo=x;fa=gap;}else{hi=x;upper=gap;}
            }
            return mix(lo,hi,sat(fa/max(.0001,fa-upper)));
        }
        a=b;
        fa=fb;
    }
    return select(1e8,last,impact<R);
}

fn terraWeather(p:vec3f,foot:f32)->vec4f {
    let scroll=vec3f(.010,.012,.002)*c.eye.w;
    let wind=p-scroll;
    let front=vapour(wind*.000159);
    let curl=(front.rgb-.5)*63.;
    let density=terraAlbedo(terraLonLat(normalize(wind+curl*.58)),max(foot,9.)).a;
    let cell=vapour((wind+curl)*.00110);
    let filament=vapour((wind+cell.rgb*8.)*.00491);
    let a=.911*density+.14*(front.g-.5)+.41*(cell.r-.5)+.32*(filament.b-.5);
    var high=.0;
    if(foot<5.){
        high=(vapour((wind+filament.grb*1.1)*.025).a-.5)*.24*(1.-smoothstep(1.,5.,foot));
    }
    return vec4f(a+high,.67*density+.31*cell.b+.25*front.r,filament.r,cell.g);
}
fn terraCloud(p:vec3f,h:f32,foot:f32)->f32 {
    let cover=c.aux[5].x;
    if(h<.71 || h>12.2 || cover<.001){return 0.;}
    let q=terraWeather(p,foot);
    let base=.67+q.z*.22+q.w*.59;
    let value=q.x+.22*(cover-1.);
    let depth=.78+smoothstep(.29,.83,value)*6.92;
    let core=smoothstep(.195,.714,value)*smoothstep(base,base+.5,h)*
             (1.-smoothstep(base+depth*.51,base+depth,h));
    let ice=1.-smoothstep(.15,2.1,abs(h-9.78+.86*q.z));
    let high=ice*smoothstep(.553,.88,q.y)*smoothstep(.07,.46,value+.13*q.z);
    return cover*(core*1.37+high*.233);
}
fn terraShadow(p:vec3f,h:f32,sun:vec3f,mu:f32,foot:f32)->f32 {
    if(c.aux[5].x<.001 || mu<-.035){return 1.;}
    var depth=.0;
    for(var i=0;i<3;i++){
        let delta=vec3f(1.34,3.55,7.51)[i];
        let shift=delta/max(.068,mu);
        let q=p+sun*shift;
        depth+=terraCloud(q,length(q)-TERRA_R,foot+1.)*min(5.5,1.75/max(.07,mu));
    }
    return .17+.83*exp(-depth);
}

// Radiance follows the satellite field at large scales. Resolve progressively
// smaller corridors and parcels around the measured city cores on close passes.
fn terraElectric(ll:vec2f,p:vec3f,g:vec4f,foot:f32,dark:f32)->vec3f {
    if(dark<.001 || c.aux[5].y<=.0){return ZERO;}
    let lit=terraHigh(ll,foot,g.g);
    if(lit+g.a<.0005){return ZERO;}
    let region=vapour(p*.000479);
    let cluster=vapour(p*.00457);
    let filament=vapour(p*.01743+cluster.rgb*.063);
    var temperature=.13+.33*region.b+.34*(cluster.g-.5)+.39*(filament.r-.5);
    var grid=1.;
    if(foot<1.6){
        let dir=ll*vec2f(67.4,110.3);
        let skew=spin(.248)*dir+(cluster.zw-.5)*4.65;
        let main=textureSampleLevel(field,smoothRep,skew*.025,clamp(log2(foot*11.3),0.,4.));
        let side=textureSampleLevel(field,smoothRep,spin(.557)*dir*.083,clamp(log2(foot*25.8),0.,5.));
        let road=1.-smoothstep(.005,.31,main.w);
        let arc=1.-smoothstep(.006,.37,side.w);
        let block=smoothstep(.22,.91,.5*side.g+.5*main.g);
        let bulb=.36+.92*block+1.52*road+.65*arc;
        let sparkle=.34+1.88*pow(max(.0001,filament.g),1.8);
        grid=mix(bulb*sparkle,1.,smoothstep(.19,1.51,foot));
        temperature+=.41*arc+.32*road+.37*(side.g-.5);
    }
    let led=mix(vec3f(1.,.368,.118),vec3f(1.,.731,.413),smoothstep(.12,.68,temperature));
    let lamps=mix(led,vec3f(.782,.854,1.),smoothstep(.681,1.073,temperature));
    let local=mix(.46+1.17*cluster.r,1.,smoothstep(3.,16.,foot));
    let ports=smoothstep(.027,.621,g.b+.091*g.a);
    let focus=.26*lit+.74*pow(max(.0,lit),1.45);
    let glow=.185*g.a*g.a+.034*g.a;
    return dark*c.aux[5].y*(ports*focus*lamps*.753*local*grid+glow*vec3f(1.,.411,.104));
}
fn terraGround(p:vec3f,rd:vec3f,sun:vec3f,dx:f32)->vec3f {
    let n=normalize(p);
    let h=max(.0,length(p)-TERRA_R);
    let foot=terraFoot(p,rd,dx);
    let ll=terraLonLat(n);
    let g=terraField(ll,foot);
    let tint=terraAlbedo(ll,foot).rgb;
    let mu=dot(n,sun);
    let dark=1.-smoothstep(-.095,.079,mu);
    let direct=terraDirect(h,mu);
    let diffuse=terraDiffuse(h,mu);
    let land=g.b;
    let moon=TERRA_MOON;
    let soft=vec3f(.101,.144,.222)*(.43+.57*sat(dot(n,moon)));
    let sunlit=terraShadow(p,h,sun,mu,foot);
    let ambient=soft+TERRA_SOLAR*diffuse;
    let beam=sunlit*TERRA_SOLAR*direct;
    var rock=ZERO;
    var ocean=ZERO;
    let broad=vapour(p*.00074);
    let detail=vapour(p*.00671+broad.rgb*.019);
    if(land>.001){
        // Estimate relief in an orthonormal tangent frame. The heights are
        // sampled on the sphere, including at the boundary between the maps.
        let east=normalize(vec3f(-n.y,n.x,.000001));
        let north=cross(n,east);
        let delta=max(.75,foot*.84);
        let x=terraElev(normalize(p+east*delta),foot)-terraElev(normalize(p-east*delta),foot);
        let y=terraElev(normalize(p+north*delta),foot)-terraElev(normalize(p-north*delta),foot);
        let slope=(x*east+y*north)/delta;
        let normal=normalize(n-.723*slope);
        let cover=smoothstep(2.68,3.39,h+detail.g*.53-1.28*length(slope));
        let minerals=mix(tint*tint*1.14,vec3f(.69,.773,.88),cover);
        let color=max(vec3f(.026,.034,.027),minerals)*(.819+detail.g*.36);
        var shadow=1.;
        if(h>.06 && mu>-.035 && mu<.63){
            for(var k=0;k<4;k++){
                let distance=(2.6+delta)*exp2(f32(k)*1.41);
                let loc=p+distance*sun;
                let rise=terraElev(normalize(loc),foot+.037*distance);
                let gap=length(loc)-TERRA_R-rise;
                shadow=min(shadow,smoothstep(-.046*distance,.029*distance,gap+.032));
            }
        }
        let visible=clamp(dot(normal,sun),0.,1.);
        let ao=.54+.46*sat(1.-length(slope)*.63);
        let nightRock=mix(color,sqrt(color)*.215,.664*dark);
        rock=nightRock*(ambient*ao+visible*shadow*beam/PI);
        rock+=cover*vec3f(.018,.021,.029)*dark;
    }
    if(land<.999){
        let coast=smoothstep(.11,.47,tint.b);
        let water=mix(vec3f(.004,.012,.029),vec3f(.014,.077,.106),coast);
        let depth=(.89+.19*broad.g);
        let hvec=normalize(sun-rd);
        let angle=sat(dot(n,hvec));
        let angle2=max(.002,angle*angle);
        let rough=.016+.019*broad.g;
        let density=exp((angle2-1.)/(rough*angle2))/(PI*rough*angle2*angle2);
        let fresnel=.022+.978*p5(1.-sat(dot(sun,hvec)));
        let glint=.25*fresnel*density/(.083+abs(dot(n,rd)))*smoothstep(.0,.064,mu);
        let stars=.29+1.56*detail.a;
        let horizon=p5(1.-abs(dot(n,rd)));
        ocean=depth*water*(ambient+sat(mu)*beam/PI);
        ocean+=glint*stars*beam+(.19+.39*horizon)*diffuse;
        let lunar=normalize(moon-rd);
        let mh=sat(dot(n,lunar));
        let sheen=.061*exp((mh-1.)/.0055)+.009*exp((mh-1.)/.032);
        let lobe=sheen*stars*(.61+.56*broad.b)*(1.-.53*coast);
        ocean+=dark*(vec3f(.66,.747,.772)*lobe+vec3f(.00064,.00197,.00581)*depth);
    }
    return mix(ocean,rock,land)+terraElectric(ll,p,g,foot,dark);
}

// Directional single scattering, a diffuse lookup and two moving cloud
// layers are integrated with the same per-ray extinction as the ground.
fn terraCloudLight(p:vec3f,h:f32,sun:vec3f,mu:f32,view:f32,density:f32,
                   direct:vec3f,diffuse:vec3f,foot:f32)->vec3f {
    var tau=.0;
    if(mu>-.054){
        for(var j=0;j<3;j++){
            let s=vec3f(.77,2.52,6.12)[j];
            let y=h+mu*s+.000078*s*s;
            tau+=terraCloud(p+sun*s,y,foot+.22*s)*(1.+s*.44);
        }
    }
    let multiple=exp(-.395*tau);
    let silver=.19+.42*pow(sat(view),7.)+.6*pow(sat(view),151.);
    let sunward=(.024+.076*multiple+.161*exp(-tau)*silver)*(.71+.33*smoothstep(1.1,5.4,h));
    let top=.37+.63*smoothstep(.9,5.7,h);
    let shine=direct*sunward+diffuse*(.7+.51*top);
    let shadow=smoothstep(.04,.571,density);
    let moon=dot(normalize(p),TERRA_MOON);
    var ambient=vec3f(.042,.057,.091)*(.37+.69*top)*(.98+.19*sat(moon))*(1.-shadow*.405);
    if(mu<.07 && c.aux[5].y>.0){
        let g=terraField(terraLonLat(normalize(p)),max(foot,h*1.8));
        let city=(.33*g.a*g.a+.067*g.g)*exp(-h*.106);
        ambient+=city*c.aux[5].y*vec3f(1.,.38,.096);
    }
    return TERRA_SOLAR*shine+ambient;
}
fn terraStars(ray:vec3f)->vec3f {
    let night=sat(.337-1.7*c.sun.y);
    let sky=vec3f(.000064,.00014,.000401);
    if(c.aux[5].z<=.001){return sky;}
    let st=terraLonLat(ray)*(PI/180.);
    let band=abs(dot(ray,normalize(vec3f(.292,.852,.196))));
    var stars=ZERO;
    for(var i=0;i<3;i++){
        let f=vec3f(32.,96.,183.)[i];
        let q=st*f+vec2f(39.2,38.163);
        let index=floor(q);
        let seed=h2(index);
        let loc=.18+.64*vec2f(h2(index+.915),h2(index.yx+37.12));
        let offset=fract(q)-loc;
        let sigma=clamp(f*(.000137+.391/c.lens.x),.008,.204);
        let fall=exp(-.5*dot(offset,offset)/(sigma*sigma));
        let tint=mix(vec3f(.63,.77,1.),vec3f(1.,.807,.493),h2(index+.2719));
        let shine=smoothstep(.976-.017*exp(-band*4.8),1.,seed);
        let density=vec3f(.42,.087,.038)[i];
        stars+=shine*shine*fall*tint*density;
    }
    return sky+night*(stars+exp(-band*8.)*vec3f(.000385,.00061,.00092))*c.aux[5].z;
}
fn terraSun(rd:vec3f,sun:vec3f)->vec3f {
    let theta=length(rd-sun);
    let blur=.47/c.lens.x;
    let disk=1.-smoothstep(.004655-blur,.004655+blur,theta);
    return vec3f(1.,.917,.779)*(disk*56.);
}
fn terraVeil(uv:vec2f)->vec3f {
    // Each solar direction must clear Earth and the visible foreground
    // geometry before it can feed the camera's point-spread function.
    let row=transpose(c.vp);
    let sun=c.sun.xyz;
    let ahead=dot(row[3].xyz,sun);
    if(ahead<.12){return ZERO;}
    let solar=vec2f(dot(row[0].xyz,sun),dot(row[1].xyz,sun))/ahead;
    let centre=solar*vec2f(.5,-.5)+.5;
    let delta=(uv-centre)*c.resolution.xy/c.lens.x*ahead;
    let r=length(delta);
    if(r>1.15){return ZERO;}
    let O=c.eye.xyz*.001+vec3f(0.,TERRA_R+c.aux[4].z,0.);
    let height=length(O)-TERRA_R;
    let axial=dot(O,sun);
    let chord=length(O-sun*axial);
    let h=select(chord-TERRA_R,height+80.,axial>=0.);
    let radius=max(1.,abs(axial)*.004655);
    let clear=smoothstep(-radius-9.,radius+25.,h);
    if(clear<.0002){return ZERO;}
    let pixel=centre*c.resolution.xy;
    var vis=1.;
    if(all(centre>vec2f(0.)) && all(centre<vec2f(1.))){
        let width=.004655*c.lens.x/ahead;
        for(var i=0;i<9;i++){
            let a=f32(i)*2.399963;
            let loc=pixel+width*sqrt(f32(i)/9.)*vec2f(sin(a),cos(a));
            let hit=textureLoad(distanceTex,vec2i(clamp(loc,vec2f(0.),c.resolution.xy-1.)),0);
            if(hit<.99999995){vis-=1./9.;}
        }
    }
    let peak=mix(vec3f(1.,.372,.064),vec3f(1.,.808,.559),smoothstep(.0,53.,h));
    let dispersion=exp(-r*4.77)*.029+.104*exp(-r*15.)+1.79*exp(-r*94.);
    let flare=pow(abs(cos(5.*atan2(delta.y,delta.x)+.094)),41.)*exp(-r*27.);
    let spectral=.086*flare+.035*exp(-abs(delta.x)*11.-abs(delta.y)*280.);
    let primary=(dispersion+spectral)*peak*clear*max(0.,vis);
    return primary*(1.-smoothstep(.82,1.15,r));
}
fn terraNightglow(impact:f32,eyeX:f32,end:f32)->vec3f {
    // Smooth shells around the sodium and oxygen emission layers. Their
    // path length crests well above the optically dense lower atmosphere.
    var layer=vec2f(.0);
    for(var i=0;i<4;i++){
        let width=(1.34+2.54*f32(i));
        let radius=TERRA_R+vec2f(87.71,97.32);
        let a=radius-vec2f(width);
        let b=radius+vec2f(width);
        let outer=sqrt(max(vec2f(.0),(b-impact)*(b+impact)));
        let inner=sqrt(max(vec2f(.0),(a-impact)*(a+impact)));
        let near=max(vec2f(0.),min(-inner,vec2f(end))-max(-outer,vec2f(eyeX)));
        let far=max(vec2f(0.),min(outer,vec2f(end))-max(inner,vec2f(eyeX)));
        layer+=(near+far)*vec4f(.268,.362,.258,.112)[i];
    }
    return layer.x*vec3f(.0000181,.0000094,.0000041)+layer.y*vec3f(.0000068,.0000224,.0000267);
}

fn terraRender(uv:vec2f,rand:f32)->vec3f {
    return terraSight(c.eye.xyz,terraRay(uv),rand);
}
// eye is in local metres. direction may be a reflected ray in the same frame.
fn terraSight(eye:vec3f,direction:vec3f,rand:f32)->vec3f {
    let E=terraBasis();
    let O=E*(eye*.001+vec3f(0.,TERRA_R+c.aux[4].z,0.));
    let rd=normalize(E*direction);
    let sun=normalize(E*c.sun.xyz);
    let eyeX=dot(O,rd);
    let P=O-eyeX*rd;
    let impact=length(P);
    let outer=terraSpan(TERRA_R+TERRA_SKY,impact);
    let first=max(-outer,eyeX);
    if(outer<=first){return terraSun(rd,sun)+terraStars(rd);}
    let point=terraIntersect(P,rd,impact,eyeX);
    let last=min(point,outer);
    let mu=clamp(dot(rd,sun),-1.,1.);
    let rayleigh=.0596831*(1.+mu*mu);
    let g=.758;
    let mie=.119366*(1.-g*g)*(1.+mu*mu)/((2.+g*g)*pow(max(.0001,1.+g*g-2.*g*mu),1.5));
    let centre=clamp(0.,first,last);
    let a=sqrt(centre-first);
    let b=sqrt(last-centre);
    let count=select(select(30,46,last>0.),22,impact>TERRA_R+12.3);
    let ds=(b+a)/f32(count);
    var x=first;
    var trans=WHITE;
    var light=ZERO;
    let jitter=(rand-.5)*.51;
    for(var k=0;k<count;k++){
        if(vmax(trans)<.00069){break;}
        let s=f32(k+1)*ds-a;
        let y=centre+s*abs(s);
        let width=max(.0,y-x);
        let along=x+(.5+jitter)*width;
        let p=P+along*rd;
        let h=max(.0,terraH(along,impact));
        let muSun=dot(p,sun)/(TERRA_R+h);
        let tr=terraDirect(h,muSun);
        let diff=terraDiffuse(h,muSun);
        let ray=TERRA_RAY*exp(-h/8.);
        let aerosol=exp(-h/1.2);
        let ozone=TERRA_OZONE*sat(1.-abs(h-25.)/15.);
        let foot=max(.011,(along-eyeX)/c.lens.x);
        let vap=terraCloud(p,h,foot);
        let ext=ray+.00444*aerosol+ozone+vap;
        let d=exp(-width*ext);
        let edge=smoothstep(3.,21.,h);
        let moon=mix(vec3f(.0064,.016,.034),vec3f(.016,.043,.126),edge)*
                 (.46+.54*sat(dot(normalize(p),TERRA_MOON)));
        var src=TERRA_SOLAR*((rayleigh*ray+mie*.003996*aerosol)*tr+(ray+.003996*aerosol)*diff)+moon*ray;
        if(vap>.00003){
            src+=terraCloudLight(p,h,sun,muSun,mu,vap,tr,diff,foot)*vap;
        }
        light+=trans*src*(1.-d)/max(vec3f(1e-8),ext);
        trans*=d;
        x=y;
    }
    let night=1.-smoothstep(-.19,.114,c.sun.y);
    light+=night*terraNightglow(impact,eyeX,last);
    if(vmax(trans)>.00068){
        if(point<outer){
            light+=trans*terraGround(P+rd*point,rd,sun,point-eyeX);
        }else{
            light+=trans*(terraSun(rd,sun)+terraStars(rd));
        }
    }
    return light;
}
// BODY
if(c.fx.w>=310. && c.fx.w<330. && c.aux[4].w==310.){
    if(d>=.99999995){col=terraRender(uv,rand)+max(ZERO,col-skyColor(ray,rand));}
    col+=terraVeil(uv);
}
