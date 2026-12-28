// A low, dusty boundary layer. When the shot clears, the ripples of
// the second hemisphere and the harvest dust catch the same low sun.
fn rakingSun(ray:vec3f)->f32{
    return pow(sat(dot(normalize(c.sun.xyz),ray)),23.);
}
fn gasGiant(sky:vec3f,ray:vec3f)->vec3f{
    let whereTo=normalize(c.aux[3].xyz);
    let r=c.aux[3].w;
    let hit=ballHit(-whereTo,ray,r);
    let pole=normalize(vec3f(.413,.903,.119));
    let orbit=dot(whereTo,pole)/dot(ray,pole);
    let local=(orbit*ray-whereTo)/r;
    let rho=length(local);
    var result=sky;
    let transmission=smoothstep(.03,.241,ray.y);
    if hit.y>.0 {
        let n=normalize(ray*hit.x-whereTo);
        let y=dot(n,pole);
        let cyclone=veil(n*.31+.17);
        let st=vec2f(n.x*.16,y+.037*(cyclone.g-.5));
        let fibres=etch(st,.671);
        let ripples=.47+.117*sin(64.*st.y)+.07*sin(147.*st.y)+.119*fibres.b;
        let lit=sat(dot(n,normalize(vec3f(-.831,-.27,-.23))));
        let limb=pow(sat(1.+dot(ray,n)),2.);
        let colour=mix(vec3f(.217,.193,.227),vec3f(1.,.839,.537),s2(ripples));
        let glow=colour*(.113+lit*1.41)+ICE*limb*(.19+.57*lit);
        result=mix(sky,glow+.431*sky,.661*transmission);
    }
    if orbit>.0 && orbit<hit.x && rho>1.17 && rho<2.64{
        let d=orbit*ray-whereTo;
        let tier=etch(vec2f(.36,rho*.413),.61);
        let gradient=1.-smoothstep(2.07,2.64,rho);
        let gap=smoothstep(.011,.026,abs(rho-1.771));
        let wave=.76+.13*sin(147.*rho)*exp(-s2(61.*fwidth(rho)));
        let sun=mix(.41,1.,smoothstep(-.17,.071,-d.x));
        let ring=vec3f(.867,.711,.516)*wave*(.31+.841*tier.r)*sun;
        result=mix(result,ring+.31*sky,gap*gradient*.441*transmission);
    }
    return result;
}
fn foreignSky(rd:vec3f,storm:f32)->vec3f{
    let up=max(.0,rd.y);
    let sun=rakingSun(rd);
    let warm=vec3f(.941,.571,.213);
    let expAt=pow(sat(dot(rd,c.sun.xyz)),1517.);
    let horizon=exp(-up*4.417);
    let high=mix(vec3f(.034,.137,.219),vec3f(.047,.079,.149),storm);
    let low=mix(vec3f(1.03,.717,.351),vec3f(.937,.427,.141),storm);
    let clear=mix(high,low,pow(horizon,1.377));
    let albedo=clear+sun*DAWN*1.71+7.13*expAt*DAWN;
    let globe=gasGiant(albedo,rd);
    let q=rd/(abs(rd.y)+.211)+vec3f(.019*c.aux[0].x,.0,.0);
    let mass=veil(.19*q+vec3f(.91,.34,.47));
    let fluffs=veil(.673*q+.077*mass.gbr);
    let detail=veil(q*1.713+.047*fluffs.rrg);
    let clouds=.57*mass.r+.317*fluffs.g+.113*detail.b;
    let clumps=smoothstep(.516-.103*storm,.686,clouds);
    let shade=smoothstep(.421,.641,.36*mass.b+.53*fluffs.r+.11*detail.r);
    let dusk=mix(vec3f(.091,.123,.164),vec3f(.673,.227,.086),shade);
    let tint=mix(vec3f(.71,.667,.59),dusk,storm);
    let bright=tint*(.31+sun*1.831+1.17*horizon);
    return mix(globe,bright,clumps*mix(.67,.914,storm));
}
fn airborne(eye:vec3f,rd:vec3f,dist:f32,storm:f32,pixel:vec2f)->vec4f{
    let len=min(dist,137.);
    let shift=.317+.43*ign(pixel+c.resolution.w*vec2f(2.11,4.91));
    let phase=rakingSun(rd);
    let key=vec3f(.681,.293,.117)*storm+vec3f(.907,.519,.219)*(1.-storm);
    var energy=vec4f(.0,.0,.0,1.);
    for(var i=0;i<11;i++){
        let s=(f32(i)+shift)/11.;
        let pos=eye+rd*(s*s*len);
        let q=(pos-vec3f(3.41,.331,.17)*c.aux[0].x)*vec3f(.023,.037,.021);
        let a=veil(q+vec3f(.731,.079,.713));
        let b=veil(q*3.171+.127*a.gbr);
        let detail=.741*a.g+.259*b.r;
        var density=.017+smoothstep(.407,.724,detail);
        if storm<.5 {
            // Light picks out the husks thrown up behind the cutting head.
            let lane=round((pos.x-c.aux[1].x)/c.aux[1].y);
            let tr=pos-vec3f(c.aux[1].x+lane*c.aux[1].y,2.117,c.aux[1].z-abs(lane)*c.aux[1].w);
            let rise=sat(1.-tr.z*.127);
            let halo=exp(-s2((tr.y-.79*rise)*.59)-s2((tr.x-1.11*rise)*.177));
            let tail=smoothstep(-9.,-3.,tr.z)*(1.-smoothstep(4.611,6.17,tr.z));
            density+=halo*tail*(1.71+3.113*b.g);
        }
        let h=exp(-abs(pos.y-1.039)*mix(.479,.394,storm));
        let swirl=veil(q*7.91+.127*a.gbr+vec3f(0.,-.073*c.aux[0].x,.037));
        let turbulence=.173+.977*swirl.g+.263*b.b;
        let alpha=1.-exp(-density*h*turbulence*mix(.051,.091,storm)*2.*len*s/11.);
        let dusty=key*(.13+phase*1.071+.271*detail);
        let dust=mix(dusty,vec3f(.041,.087,.147),.331*(1.-phase));
        energy=vec4f(energy.rgb+energy.a*alpha*dust,energy.a*(1.-alpha));
    }
    return energy;
}
// Small gaps between the fork, chuck, gantries and floor lie below the
// shadow atlas texel size. Sample in metres so contact shading follows
// focus through the pull back. The normal bias rejects the flat surface.
fn millContact(pixel:vec2f,p:vec3f,dist:f32,shift:f32)->f32{
    let normal=normalize(textureLoad(normalsTex,vec2i(pixel),0).rgb*2.-1.);
    let r=min(91.,.197*c.resolution.y/max(.31,dist));
    var shadow=.0;
    for(var i=0;i<11;i++){
        let angle=shift*TAU+2.39996*f32(i);
        let radius=1.73+r*s2((f32(i)+shift)*.091);
        let px=vec2i(pixel+radius*vec2f(cos(angle),sin(angle)));
        if any(px<vec2i(0)) || any(px>=vec2i(c.resolution.xy)) {continue;}
        let hit=textureLoad(distanceTex,px,0);
        let delta=world((vec2f(px)+.5)/c.resolution.xy,hit)-p;
        let d2=dot(delta,delta);
        let bias=max(.00021,.00011*dist);
        let face=(dot(normal,delta)-bias)*inverseSqrt(d2+.0000001);
        shadow+=max(.0,face-.089)*(.961/(1.+29.*d2));
    }
    return exp(-.317*shadow);
}
// Trace the weld fume along the ray, terminating at the first piece of
// solid metal. The plume is released at earlier positions of the moving
// contact and then carried upward and back by the extraction draft.
fn weldFume(idx:i32,eye:vec3f,rd:vec3f,dist:f32,shift:f32)->vec3f{
    let arc=c.aux[idx+1];
    let delta=arc.xyz-eye;
    let t=dot(rd,delta);
    if t<.0 || t>dist+1.619 {return ZERO;}
    let path=rd*t-delta;
    if abs(path.x)>1.71 || path.y>2.317 || path.y<-.713 {return ZERO;}
    let r2=dot(path,path);
    let rel=arc.xz+vec2f(.0,c.aux[0].z*f32(idx));
    let velocity=vec2f(rel.y,-rel.x)*c.aux[5][idx];
    let heat=arc.w;
    let now=c.aux[0].x;
    let ignition=select(select(-3.,.713,idx==1),1.651,idx==3);
    let release=select(0.,max(.0,now-1.107),idx==2);
    let uv=c.aux[0].x*vec3f(.061,-1.471,.307);
    var result=ZERO;
    if t<dist+.157 {
        let hot=exp(-641.*r2);
        let halo=exp(-33.7*r2);
        let glow=.153*exp(-7.31*r2);
        let star=exp(-s2(113.7*(path.y+.017*path.x))-1.73*r2);
        let aperture=smoothstep(-.157,.0,dist-t);
        result+=aperture*heat*(vec3f(6.7,9.,11.)*hot+
            vec3f(.187,.631,1.34)*(halo+glow+.331*star));
    }
    let near=max(.0,t-1.11);
    let far=min(dist,t+1.31);
    let stepLen=(far-near)/14.;
    let tint=vec3f(.137,.461,.931)*(.471+.549*heat);
    if stepLen>.0 && release<1.17 && ignition<now {
        for(var i=0;i<14;i++){
            let d=near+stepLen*(f32(i)+shift);
            let p=rd*d-delta;
            let h=p.y;
            if h<.0 || h>1.737 {continue;}
            let age=h*.617;
            let lag=smoothstep(release-.111,release+.111,age)
                   *(1.-smoothstep(now-ignition,now-ignition+.163,age));
            let radial=p.xz+age*(velocity+vec2f(.31,.117));
            let radius=.047+.267*h;
            if dot(radial,radial)>17.7*radius*radius {continue;}
            let q=(rd*d+eye+uv);
            let billow=veil(q*.379);
            let roll=veil(q*.817+.341*billow.gbr);
            let axis=radial+(.107+.73*h)*(billow.rg-.5)
                          +(.133+.241*h)*(roll.bg-.5);
            let edge=dot(axis,axis)/(radius*radius);
            let wisp=smoothstep(.377,.691,billow.b*.519+roll.r*.481);
            let mass=exp(-edge)*wisp*(1.-smoothstep(.557,1.741,h))*lag;
            let ember=veil(q*1.713+.473*roll.bgr);
            let density=.481+2.071*ember.g;
            let lumens=.291/(.017+dot(p,p));
            let sky=vec3f(.617,.717,.811)+.317*roll.g;
            result+=(tint*lumens+sky)*mass*density*stepLen;
        }
    }
    return result;
}
// A bank of high windows throws broken bands through dust above the rail.
fn factoryAir(eye:vec3f,rd:vec3f,dist:f32,shift:f32)->vec3f{
    let span=min(dist,28.);
    var dust=.0;
    for(var i=0;i<11;i++){
        let d=span*(f32(i)+shift)/11.;
        let pos=eye+rd*d;
        let roof=pos.xz+(7.71-pos.y)*vec2f(.813,-1.049);
        let gate=smoothstep(2.07,2.77,roof.x)*(1.-smoothstep(5.77,6.419,roof.x));
        if gate>.0 {
            let frame=1.-smoothstep(.067,.277,abs(fract(roof.y/5.417)-.5));
            let grime=veil(vec3f(.073,.131,.073)*pos-c.aux[0].x*vec3f(.017,.041,.013));
            let mist=.167+.83*smoothstep(.341,.741,grime.g);
            dust+=gate*frame*mist*exp(-.073*d);
        }
    }
    let sun=pow(sat(dot(normalize(vec3f(.811,.473,-1.)),rd)),4.);
    return vec3f(.241,.467,.717)*dust*span/11.*(.021+.077*sun);
}
// Short reflections on the keytops. March in centimetres through the
// resolved scene with a different point on the specular lobe on each
// lens sample. Discard gaps at the silhouette and fade off the display.
fn keyImage(subject:vec3f,eyeRay:vec3f,pnt:vec2i,shift:f32,colour:vec3f)->vec3f{
    let normal=textureLoad(normalsTex,pnt,0);
    let n=normalize(normal.xyz*2.-1.+vec3f(.00001));
    if n.y<.767 {return colour;}
    let y=ign(vec2f(pnt)+vec2f(4.713,1.31)*c.resolution.w);
    let angle=TAU*shift;
    let scatter=normal.w*normal.w*sqrt(y)*.671;
    let r=reflect(eyeRay,normalize(n+vec3f(cos(angle),.0,sin(angle))*scatter));
    if r.y<.041 {return colour;}
    let nv=sat(dot(n,-eyeRay));
    let dark=1.-smoothstep(.043,.231,lum(colour));
    let fresnel=.073+.72*p5(1.-nv)+.133*dark;
    for(var i=0;i<24;i++){
        let q=(f32(i)+y)/24.;
        let t=.037+.771*q+9.711*q*q;
        let h=subject+r*t;
        let clip=c.vp*vec4f(h,1.);
        let uv=clip.xy/clip.w*vec2f(.5,-.5)+vec2f(.5);
        if any(uv<vec2f(.0)) || any(uv>=vec2f(1.)){break;}
        let pt=vec2i(uv*c.resolution.xy);
        let d=textureLoad(distanceTex,pt,0);
        let dist=depth(d);
        let push=clip.w-dist;
        if push>.002 && push<.29+.137*t {
            let at=world((vec2f(pt)+.5)/c.resolution.xy,d);
            if dot(at-subject,n)>.031 {
                let sampled=textureLoad(directTex,pt,0).rgb;
                let edge=smoothstep(.0,.07,min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)));
                let tint=min(1.,exp(-t*.081)*edge);
                return mix(colour,min(sampled,vec3f(4.31)),fresnel*tint);
            }
        }
    }
    return colour;
}
// The tyres release dust into the wake while the pickup tears fine chaff
// away from the cutter bar. Terminate each ray at the nearest opaque face.
fn harvestDust(eye:vec3f,rd:vec3f,dist:f32,pixel:vec2f)->vec4f{
    let span=min(dist,61.);
    let jitter=ign(pixel+c.resolution.w*vec2f(6.7,2.1));
    let dt=span/17.;
    let t=c.aux[0].x;
    let sun=pow(sat(dot(c.sun.xyz,rd)),5.);
    let light=mix(vec3f(.733,.389,.137),vec3f(2.71,1.471,.519),sun);
    var out=vec4f(.0,.0,.0,1.);
    for(var i=0;i<17;i++){
        let at=eye+rd*(dt*(f32(i)+jitter));
        if at.y>6. || at.y<.0 {continue;}
        let group=c.aux[1];
        let lane=round((at.x-group.x)/group.y);
        let x=abs(at.x-group.x-lane*group.y);
        let z=at.z-group.z+abs(lane)*group.w;
        if z>8.41 || z< -23. {continue;}
        let depth=max(.0,-z);
        let column=exp(-s2((x-2.617)/(.881+.19*depth))-s2((z+4.397)/9.77));
        let height=exp(-s2((at.y-.787-.133*depth)/(.861+.127*depth)));
        let aft=column*height*(1.-smoothstep(.0,4.217,z));
        let intake=exp(-s2((z-5.719)/1.271)-s2((at.y-1.17)/.74));
        let dust=veil(at*.139-vec3f(.91,.611,1.03)*t*.177);
        let curls=veil(.479*at+.27*dust.rgb-vec3f(.113,.173,.317)*t);
        let film=smoothstep(.211,.773,dust.g*.59+curls.b*.41);
        let density=.091*aft+.071*intake;
        let opacity=1.-exp(-density*film*dt);
        let tint=light*(.471+1.23*curls.g);
        out=vec4f(out.rgb+out.w*opacity*tint,out.w*(1.-opacity));
    }
    return out;
}
// BODY
    let dist=select(distance(c.eye.xyz,p),c.optics.w,z>=1.);
    if c.fx.w<=512. {
        let storm=select(0.,1.,c.fx.w==511.);
        let sun=rakingSun(sight);
        let atmosphere=foreignSky(sight,storm);
        let depthFog=1.-exp(-dist*mix(.00387,.00661,storm));
        let sky=mix(vec3f(.271,.316,.391),vec3f(.177,.159,.147),storm);
        if z<1. {
            let jitter=ign(px.clip.xy+c.resolution.w*vec2f(4.713,.98));
            let ao=millContact(px.clip.xy,p,dist,jitter);
            col*=.291+.709*ao;
        }
        let low=mix(DAWN,vec3f(1.,.413,.177),storm)*sun*.561;
        col=select(mix(col,sky+low,depthFog),atmosphere,z>=1.);
        let light=airborne(c.eye.xyz,sight,dist,storm,px.clip.xy);
        col=light.rgb+light.w*col;
        let loc=c.vp*vec4f(c.eye.xyz+c.sun.xyz*10.,1.);
        let delta=sensor-loc.xy*(.5/loc.w)*vec2f(c.resolution.z,1.);
        let filmTint=mix(DAWN,vec3f(1.,.411,.136),storm);
        col+=filmTint*sun*.041+lensStar(delta,filmTint,.949);
        if c.fx.w==512. {
            let straw=harvestDust(c.eye.xyz,sight,dist,px.clip.xy);
            if z<1. {
                let blown=smoothstep(.0,7.3,dist)*(1.-smoothstep(19.,69.,dist));
                let mud=vec3f(.711,.387,.141);
                let shade=vec3f(.081,.147,.219);
                let selected=mix(shade,mud,sun*.883);
                let air=1.-exp(-dist*.0047);
                let raw=textureLoad(directTex,at,0).rgb;
                let ambient=mix(raw,selected,air);
                col=mix(col,ambient,.651*blown);
            }
            col=col*straw.w+straw.rgb;
            let lift=smoothstep(.037,.41,sight.y);
            let blue=vec3f(.137,.337,.561);
            let haze=vec3f(1.071,.79,.53);
            let sunrise=mix(haze,blue,lift)+vec3f(1.37,.79,.317)*sun;
            if z>=1. {col=mix(col,sunrise,.313*lift);}
            col*=mix(vec3f(1.,.959,.913),vec3f(.843,.937,1.113),lift);
        }
    }
    if c.fx.w==513.{
        let shift=ign(px.clip.xy+c.resolution.w*vec2f(2.11,4.91));
        if z<1. {
            let ao=millContact(px.clip.xy,p,dist,shift);
            col*=mix(ao,1.,smoothstep(.81,3.713,vmax(col)));
        }
        col+=factoryAir(c.eye.xyz,sight,dist,shift);
        for(var i=0;i<4;i++){
            col+=weldFume(i,c.eye.xyz,sight,dist,shift);
        }
    }
    if c.fx.w>=514. && z>=1. {col=vec3f(.003,.011,.026);}
    if c.fx.w>=514. && z<1. {
        let jitter=ign(px.clip.xy+c.resolution.w*vec2f(1.13,3.713));
        let nearContact=millContact(px.clip.xy,p,dist,jitter);
        col*=mix(.231+.769*nearContact,1.,smoothstep(.81,3.37,vmax(col)));
        if c.fx.w==514. && p.y<1.311 && p.y>-1.231 && p.z> -10.817 && p.z<6.57 {
            col=keyImage(p,sight,at,jitter,col);
        }
    }
    if c.fx.w==514. {
        let door=exp(-s2(sight.z*1.871)-s2((sight.y+.361)*2.71));
        let mist=veil(sight*1.71+vec3f(.317,.49,.711));
        let dusk=vec3f(.011,.026,.057)*(.331+.53*mist.r);
        let amber=vec3f(.056,.026,.013)*door*(.437+.417*mist.r);
        if z>=1. {col=dusk+amber;}
        col+=(amber+dusk)*(.051+.147*smoothstep(21.,71.,dist));
    }
    if c.fx.w==515. {
        let sun=normalize(vec3f(-.733,.631,-.71));
        let height=sat(.41+.69*sight.y-.37*sight.x);
        let edge=pow(sat(dot(sight,sun)),3.);
        let dusk=mix(vec3f(.001,.002,.006),vec3f(.011,.013,.021),height);
        let plaza=vec3f(.013,.029,.053)*(.411+.53*veil(sight*.317).g)
                 +vec3f(.371,.191,.043)*edge*edge;
        let amber=vec3f(.733,.31,.093)*pow(sat(dot(normalize(vec3f(-.51,.017,-1.)),sight)),16.);
        col+=amber*(.013+.217*smoothstep(37.,113.,dist));
        if z>=1. {col=dusk+plaza+.491*amber;}
        col+=plaza*(.057+.117*smoothstep(29.,131.,dist));
    }
