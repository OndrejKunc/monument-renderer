// ATLAS_IN_LIGHT
@group(0) @binding(6) var atlas:texture_2d<f32>;
@group(0) @binding(7) var linearAtlas:sampler;

fn turbulent(p:vec3f)->vec3f{
    let slow=veil(p*.31);
    let swirl=veil(p*.71+.147*slow.gbr);
    let storm=veil(p*1.71+.121*swirl.bgr+.147*slow.rgb);
    let edge=veil(p*4.76+.167*swirl.gbr+.091*storm.brg);
    return .43*slow.rgb+.271*swirl.rgb+.19*storm.rgb+.109*edge.rgb;
}
fn cloudsOfHydrogen(ray:vec3f,jitter:f32,background:vec3f)->vec3f{
    let src=c.aux[3];
    let obs=(c.eye.xyz-src.xyz)/src.w;
    let chord=ballHit(obs,ray,1.37);
    if chord.y<.0{return background;}
    let start=max(0.,chord.x);
    let dist=chord.y-start;
    let travel=c.fx.w==301.;
    let density=select(.61,.43,travel);
    let dt=dist/35.;
    var result=ZERO;
    var trans=WHITE;
    for(var i=0;i<35;i++){
        let t=start+dt*(f32(i)+fract(jitter+.61803399*f32(i)));
        let p=obs+ray*t;
        let r=length(p);
        let boundary=(1.-smoothstep(.31,1.37,r))*(.16+.84*smoothstep(.04,.31,r));
        let g=vec3f(.7*p.x-.31*p.y,.31*p.x+p.y,p.z);
        let h=turbulent(g*vec3f(.97,1.39,.813)+vec3f(.31,.741,.19));
        let ridge=p.y+.14-.47*(h.b-.5)-.196*p.x+.47*(h.g-.54);
        let mass=sat((.713*h.r+.387*h.b-.367)*3.11);
        let bridge=exp(-s2(ridge*5.31));
        let detail=veil(7.31*g+.237*h.rgb);
        let gap=smoothstep(.441,.757,.317*detail.r+.74*h.g);
        let fil=exp(-s2((mass-.53+.09*detail.b)*7.41))*(.17+.83*gap);
        let edge1=mass+.57*bridge+.19*(detail.r-.5);
        let dust=pow(sat(.81*edge1),3.11)*boundary;
        let haze=boundary*(.043+.81*dust);
        let shadow=exp(-dt*density*(.63*haze+10.91*dust)*vec3f(.86,1.,1.21));
        let color=mix(c.aux[1].rgb,c.aux[2].rgb,smoothstep(.31,.671,h.g+.43*p.x+.31*ridge));
        let hot=mix(color,vec3f(.531,.79,1.47),gap*.36);
        let stars=hot*(.177+2.17*fil)*(haze+.417*boundary*gap);
        let edge=exp(-s2((mass-.631)*19.))*pow(detail.g,3.41);
        let rim=exp(-s2((edge1-.817)*8.71));
        let bright=exp(-s2((edge1-.731)*27.71));
        let pillar=vec3f(1.,.317,.074)*(rim*1.13+bright*.41)*bridge*boundary;
        let backLight=exp(-length(p-vec3f(.11,.03,.13))*4.371);
        let light=(stars+edge*color*1.31*boundary+pillar+color*backLight*boundary)*.83/(.31+r*r*1.67);
        result+=trans*dt*light;
        trans*=shadow;
    }
    let centre=normalize(c.aux[0].xyz-c.eye.xyz);
    let angle=length(centre-ray);
    let glow=exp(-angle*13.)*.36+exp(-angle*71.)*2.7;
    let key=glow*mix(ICE,DAWN,select(.243,.147,travel));
    return trans*background+(result+.671*key*sqrt(trans))*c.aux[1].a;
}
// The transmission of the nearer gas sheets falls away on the last
// stretch of the flight. The star itself stays in the clearing between
// the ionization fronts. Each field is tilted in world space.
fn messageRift(rd:vec3f,background:vec3f)->vec3f{
    let src=c.aux[3];
    let eye=(c.eye.xyz-src.xyz)/src.w;
    var radiance=background;
    for(var i=0;i<6;i++){
        let j=f32(i);
        let side=select(-1.,1.,i%2==1);
        let tilt=.241*vec2f(cos(j*1.41),sin(.61+j*1.91));
        let t=(eye.z+.27-j*.273+dot(eye.xy,tilt))/max(.01,-rd.z-dot(rd.xy,tilt));
        if t<.0{continue;}
        let p=eye+rd*t;
        let scale=.31+.089*j;
        let q=roll2(p.xy,.31+.19*sin(j*4.77));
        let st=q*scale+vec2f(.357,.117)*j;
        let lod=clamp(log2(4096.*max(t,.011)*scale/c.lens.x)-.77,.0,5.);
        let a=textureSampleLevel(atlas,linearAtlas,fract(st),lod)-.5;
        let b=textureSampleLevel(atlas,linearAtlas,fract(2.793*st+.013*a.rb),lod+1.411)-.5;
        let curve=.69*a.r+.37*a.a+.29*b.r+.119*b.a;
        let x=q.x*side;
        let y=side*q.y-.241-.029*j+.131*sin(3.91*x+.73*j)+.291*curve;
        let lane=exp(-s2(4.713*y));
        let high=exp(-s2(9.71*(y+.123+.13*a.b)));
        let fil=exp(-11.1*abs(curve+.141*b.b-.131));
        let edge=pow(sat(.39+1.41*a.g+.713*b.g+.47*a.b),2.);
        let column=smoothstep(-.171,.341,curve+.29*a.b);
        let fade=smoothstep(.031,.271,t)*(1.-smoothstep(.831,1.71,length(p.xy)));
        let optical=(.049+1.37*s2(column))*lane*fade;
        let attenuation=exp(-vec3f(.87,1.11,1.47)*optical);
        let hot=mix(vec3f(.731,.107,.041),vec3f(1.,.51,.173),sat(.41+1.41*a.g));
        let cold=mix(vec3f(.093,.257,.679),vec3f(.617,.793,1.),sat(.371+1.41*a.b));
        let colour=mix(cold,hot,smoothstep(-.43,.611,p.x+.43*p.y+.417*a.a));
        let ion=(.029+.317*edge+.211*fil)*(.47+1.13*column);
        let plume=ion*(.271*lane+.691*high);
        radiance=radiance*attenuation+sqrt(attenuation)*colour*plume*fade;
    }
    return radiance;
}

// Separate the unresolved hot core, the coloured Moffat wing and the
// much wider diffusion of the brightest lights against the cold gas.
fn stellarImage(d:vec2f,kelvin:vec3f,size:f32,watts:f32)->vec3f{
    let aa=.416/c.resolution.y;
    let spot=s2(size)+s2(aa);
    let r=length(d);let rho=r*inverseSqrt(spot);
    let energy=s2(size)/spot;
    let core=16.3*exp(-s2(rho))+.717/s2(1.+s2(.316*rho));
    let flare=.181*exp(-.169*rho)+.027*exp(-.051*rho)+.0017*exp(-.017*rho);
    let air=exp(-s2(rho*.271))*.173;
    let shoulder=mix(kelvin,WHITE,.219*exp(-s2(rho*.51)));
    return watts*energy*(shoulder*core+kelvin*flare+vec3f(.473,.519,.713)*air);
}

fn hunter(st:vec2f,background:vec3f)->vec3f{
    // Match each pen stroke, then see the seven actual lights at their
    // different depths. The near stars pass individually beyond the gate.
    let points=array<vec3f,9>(vec3f(-.029,.012,.043),vec3f(-.144,-.174,.347),
        vec3f(.106,-.138,.19),vec3f(.037,-.014,-.15),vec3f(.142,.203,.091),
        vec3f(-.096,.167,-.179),vec3f(-.029,.012,.043),
        vec3f(.006,.0,-.074),vec3f(.037,-.014,-.15));
    let flux=array<f32,9>(1.76,2.74,2.07,1.93,2.937,1.347,.0,2.11,.0);
    let size=array<f32,9>(1.86,2.471,1.93,1.671,2.416,1.627,0.,1.61,0.);
    let k=c.aux[0].w;
    var glows=ZERO;var closest=2.;var old=vec2f(2.);
    var fibre=.0;
    for(var i=0;i<9;i++){
        let xyz=points[i];
        let h=xyz.z/1.547;
        let pos=vec3f(xyz.xy*vec2f(1.,-1.)*(1.-h)+vec2f(0.,.021*h),xyz.z);
        let q=c.vp*vec4f(pos,1.);
        if q.w<=.017 { continue; }
        let at=.5*q.xy/q.w*vec2f(c.resolution.z,1.);
        let d=st-at;
        let shade=select(mix(vec3f(.219,.491,1.),vec3f(.771,.914,1.),.54*hash(f32(i)*7.31)),
                         vec3f(1.,.303,.071),i==1);
        let s=min(8.7,pow(1.47/q.w,.83));
        if i!=6 && i!=8 {
            let footprint=size[i]*.00096*s;
            glows+=stellarImage(d,shade,footprint,flux[i])*smoothstep(.017,.106,q.w);
        }
        if i>0 {
            let dist=segment(st,old,at);
            closest=min(closest,dist);
            fibre+=exp(-217.*dist)*.117;
        }
        old=at;
    }
    // Young blue stars, seen between the warm clouds as we approach
    // the sword. Their internal scale is independent of the belt.
    let cluster=array<vec3f,6>(vec3f(.0137,-.0711,-.293),
              vec3f(.024,-.089,-.439),vec3f(.017,-.093,-.429),
              vec3f(.0324,-.094,-.435),vec3f(.0247,-.081,-.467),vec3f(.0411,-.1091,-.598));
    for(var i=0;i<6;i++){
        let q=c.vp*vec4f(cluster[i],1.);
        if q.w<=.017{continue;}
        let delta=st-.5*q.xy/q.w*vec2f(c.resolution.z,1.);
        let flux0=select(.793,1.871,i==1);
        let size0=select(.00113,.00231,i==1);
        let f=.11+.93*smoothstep(.57,.991,k);
        let r=size0*pow(1.047/q.w,.891);
        let hue=select(vec3f(.257,.651,1.),vec3f(1.,.616,.381),i==0||i==4);
        glows+=f*stellarImage(delta,hue,r,flux0);
    }
    let width=max(.00047,.461/c.resolution.y);
    let lines=exp(-s2(closest/width))*.591+.51*fibre;
    let ink=DAWN*(.379+1.31*exp(-s2(k*19.)))*lines*(1.-smoothstep(.043,.211,k));
    return glows+background+ink;
}

// Integrate an inhomogeneous participating medium in world space.
// Old cool dust lies in front of a curved, externally excited shell.
// The four densities are sampled in the local frames of the shock,
// radial flow and scarred contact area, each at a different depth.
fn greatCloud(ray:vec3f,jitter:f32,background:vec3f)->vec3f{
    let origin=c.eye.xyz;
    let src=c.aux[0].xyz;
    let axis=normalize(src-origin);
    let k=c.aux[0].w;
    let start=max(.0,(origin.z-.333)/max(.01,-ray.z));
    let end=(origin.z+1.07)/max(.01,-ray.z);
    let dt=(end-start)/32.;
    var transmission=WHITE;
    var fog=ZERO;
    for(var i=0;i<32;i++){
        let t=start+dt*(f32(i)+fract(jitter+.61803399*f32(i)));
        let p=origin+t*ray;
        let q=p-src;
        let loc=p.xy+vec2f(-.027,.073);
        let v=vec3f(roll2(q.xy,.413),q.z);
        let n=veil(v*.75+vec3f(.63,.9,.51));
        let w=veil(v*1.97+.19*n.brg);
        let a=veil(5.4*v+.123*w.rgb);
        let turb=n.rgb*.576+w.brg*.28+a.gbr*.144-.5;
        let gap=smoothstep(.0,.13,length(q));
        let arm=p.y-.413*p.x+.046-.186*turb.g;
        let depth=.317*q.z+.617*p.y-.27*p.x+.024;
        let cloud=exp(-s2(depth*5.61)-s2((q.z-.113)*2.141));
        let r=length(v*vec3f(.931,1.093,.71));
        let shell=.83*exp(-s2((r-.257-.191*turb.r)*17.));
        let mass=sat(.487+1.49*turb.g+1.24*turb.b-.93*turb.r);
        let energy=(.017+.687*cloud+.36*shell)*(.064+1.371*s2(mass));
        let density=(1.87+16.9*smoothstep(.391,.94,mass))*energy*gap;
        let tau=exp(-vec3f(.721,1.01,1.363)*density*dt);
        let colour=mix(vec3f(1.,.166,.109),vec3f(.109,.479,1.),smoothstep(-.043,.121,arm+.133*turb.r));
        let hII=(.043+shell)*colour*(1.-gap*.413);
        let bright=vec3f(.237,.773,1.)*s2(1.-smoothstep(.017,.33,r))*(.331+.843*w.b);
        let cascade=(hII+bright*1.561)*energy+.036*vec3f(.68,.524,.489)*shell;
        fog+=dt*transmission*cascade*sqrt(tau);
        transmission*=tau;
    }
    var col=background*transmission+fog;
    // Star-forming fronts have much more high-frequency detail than
    // the enclosing volume. Resolve them at tilted, widely separated
    // optical-depth surfaces rather than blurring them across the ray.
    for(var j=0;j<7;j++){
        let i=f32(6-j);
        let tilt=vec2f(.191*cos(9.4*i),.397*sin(11.02*i));
        let t=(origin.z-.139+i*.133+dot(origin.xy,tilt))/(-ray.z-dot(ray.xy,tilt));
        if t<.0 { continue; }
        let p=origin+ray*t;
        let d=p.xy-src.xy;
        let w=length(d);
        let z=p.z-src.z;
        let fogDepth=smoothstep(.003,.084,t);
        let mask=exp(-s2(z*2.37));
        let turn=roll2(d,.417+.241*sin(i));
        let scale=.611+.297*abs(i-2.);
        let st=turn*scale+vec2f(.611,.271)*i+vec2f(.383,.482);
        let lod=clamp(log2(4096.*max(t,.011)*scale/c.lens.x)-.836,0.,4.);
        let g=textureSampleLevel(atlas,linearAtlas,fract(st),lod)-.5;
        let eddy=textureSampleLevel(atlas,linearAtlas,fract(st*2.61+g.ba*.006),lod+1.19)-.5;
        let curve=g.r+.391*eddy.r+.23*eddy.b;
        let ridge=d.y-.34*d.x+.014+.047*g.g+.061*curve;
        let rim=length(vec2f(.87*d.x,d.y-.093))-.269+.034*g.g+.021*curve;
        let e=exp(-s2(ridge*10.)); let barnard=exp(-s2(rim*46.));
        let shade=exp(-s2(w*4.74));
        let lane=exp(-s2((turn.y+.027*curve+.11*turn.x+.007)*47.));
        let dense=smoothstep(-.117,.391,curve+.21*g.b);
        let absorption=(.12+.831*lane+.571*e+1.79*shade)*(.077+3.1*s2(dense));
        let alpha=exp(-vec3f(.751,.953,1.173)*absorption*fogDepth*mask*.936);
        let flow=sat(.49+1.47*g.b+.471*eddy.b+.83*curve);
        let crack=exp(-abs(curve+.107*g.b-.179)*33.)*(.451+.76*flow);
        let ion=sat(.5+1.41*g.g+.38*eddy.g);
        let feature=.043+.191*flow+1.73*s2(ion)*flow+.61*crack;
        let warmth=vec3f(.937,.174,.071)*exp(-s2((ridge+.048)*17.));
        let h2=vec3f(.611,.071,.091)*barnard*smoothstep(-.133,.26,-p.x+.119);
        let front=exp(-s2((w-.072-.041*g.b-.023*curve)*57.));
        let cool=mix(vec3f(.151,.364,.969),vec3f(.693,.879,1.),flow);
        let hot=mix(vec3f(.891,.133,.071),vec3f(.97,.639,.261),ion);
        let delta=d.y-.347*d.x+.011+.027*g.g;
        let complex=mix(hot,cool,smoothstep(-.071,.043,delta))*(.734*front+.102)*shade;
        let shock=exp(-s2((ridge+.019+.031*g.b)*79.))*s2(ion);
        let sulphur=vec3f(.73,.137,.057)*shock*(.043+.173*shade);
        let plasma=feature*((.137*warmth+.317*h2)*.49+complex*1.01)+sulphur;
        let crinkle=(.047+.137*shade)*(.37*flow+.261*crack)*e*cool;
        col=col*alpha+sqrt(alpha)*(plasma+crinkle)*(.113+mask)*fogDepth;
    }
    let sep=length(axis-ray);
    let lum=1.031-.43*smoothstep(.73,.987,k);
    let light=vec3f(.321,.671,1.)*lum*(.713*exp(-37.*sep)+.071*exp(-9.71*sep));
    // Cold foreground veil, placed between the seven main points
    // and the much denser luminous gas behind Orion's belt.
    let nearT=(origin.z-.056)/max(.01,-ray.z);
    let farP=origin+nearT*ray;
    let f0=textureSampleLevel(atlas,linearAtlas,fract(.673*farP.xy+vec2f(.796,.146)),.14)-.5;
    let f1=textureSampleLevel(atlas,linearAtlas,fract(1.37*farP.xy+vec2f(.281,.371)),.27)-.5;
    let haze=farP.y-.36*farP.x-.011+.047*f0.b+.041*f1.g+.019*f0.r;
    let embers=exp(-s2((haze+.054)*53.));
    let spire=f0.r+.54*f0.b+.587*f1.r;
    let blade=exp(-s2(haze*10.9)-s2(farP.x*4.32));
    let dense=smoothstep(-.217,.392,spire);
    let column=exp(-s2(farP.y/.16)-s2(farP.x/.217));
    let gap=smoothstep(.0,.317,nearT);
    let veilDepth=(.439+(.519+1.476*dense)*column+(1.09+2.49*dense)*blade)*gap;
    let burst=vec3f(.236,.043,.013)*embers*gap*blade*(1.-dense);
    let clear=exp(-vec3f(1.19,1.03,.879)*veilDepth);
    return (col+light+burst)*clear;
}

// The lenticular neighbour has a tidal filament on the near side.
// Intersect its strands at their true depths. Otherwise integrating
// the whole diameter averages out every turbulent detail of the lane.
fn tidalFilament(uv:vec2f,dir:vec2f,height:f32,inc:f32,lod:f32,background:vec3f)->vec3f{
    let across=normalize(vec2f(.903,.429));
    let along=vec2f(-across.y,across.x);
    let angle=dot(dir,along);
    if angle<=.43{return background;}
    let weight=smoothstep(.43,.88,angle)*(1.-smoothstep(.19,.317,abs(inc)));
    var radiance=background;
    for(var i=0;i<4;i++){
        let j=f32(i);
        let depth=-.143-.149*j;
        let t=(depth-dot(uv,along))/angle;
        let p=uv+dir*t;
        let x=dot(p,across);
        let r=length(p);
        let y=height+inc*t;
        let fade=(1.-smoothstep(.711,.957,r))*(1.-smoothstep(.047,.079,abs(y)));
        if fade<=.0{continue;}
        let q=vec2f(x*.741,y*1.873)+vec2f(.371,.177)*j;
        let twist=etch(.617*q,lod-.671);
        let cut=etch(q*1.41+.051*twist.br,lod+.19);
        let ash=etch(q*3.13+.037*cut.bg,lod+1.19);
        let ripple=.0071*sin(6.7*x-2.73*j)+.031*(twist.r-.5);
        let h=y-ripple-.019*(cut.g-.5);
        let cloud=smoothstep(.247,.793,.49*twist.g+.31*cut.r+.29*ash.r);
        let dust=exp(-s2(h/.013))*fade*s2(cloud)*weight;
        let rim=exp(-s2((h-.0119)/.009))*fade*weight;
        let knots=pow(sat(.891*twist.b+.737*ash.g+.531*cut.b-.511),6.1);
        let colour=mix(vec3f(.791,.131,.089),vec3f(.19,.411,.813),cut.b);
        let sky=colour*knots*rim*(.17+.77*cloud);
        radiance=radiance*exp(-vec3f(.361,.517,.63)*dust)+sky;
    }
    return radiance;
}

// The camera passes through the plane of the blue companion at f7511.
// Work in a volume centred at closest approach. Intersecting a mathematical
// plane here loses the entire near half of the galaxy for a few frames.
fn distantDiscs(ro:vec3f,ray:vec3f,jitter:f32)->vec3f{
    var glow=ZERO;
    let back=normalize(vec3f(.417,.522,.744));
    let x=normalize(cross(vec3f(.0,1.,.0),back));
    let y=cross(back,x);
    for(var i=0;i<6;i++){
        let host=vec4f(c.aux[i].xyz,select(c.aux[i].w,1.937,i==5));
        let index=f32(i);
        let side=host.xyz-ro;
        let depth=dot(side,ray);
        if depth<.1{continue;}
        let d=(ray*depth-side)/host.w;
        let d2=dot(d,d);
        if d2>6.37{continue;}
        let size=sqrt(d2);
        let turn=2.71*index+.7;
        let s=cos(turn)*x-sin(turn)*y;
        let u=cross(back,s);
        let ratio=array<f32,6>(.82,.427,.233,.763,.483,.611);
        let tilt=ratio[i];
        let normal=tilt*back+sqrt(1.-tilt*tilt)*u;
        let east=cross(normal,s);
        let inc=dot(normal,ray);
        let height=dot(normal,d);
        let coord=vec2f(dot(d,s),dot(d,u));
        let ell=length(coord*vec2f(1.,1./(.667+.333*abs(inc))));
        // Vary the ratio of young and old populations and the pitch of
        // their arms. The edge-on companion is a thick lenticular disc.
        let hue=array<vec3f,6>(vec3f(1.,.419,.091),vec3f(.289,.567,1.),
             vec3f(.311,.52,.967),vec3f(.219,.451,1.),vec3f(.619,.611,1.),
             vec3f(.417,.64,.977))[i];
        let shine=array<vec3f,6>(vec3f(1.,.641,.293),vec3f(.843,.811,.977),
             vec3f(1.,.827,.691),vec3f(.967,.819,.797),vec3f(1.,.677,.39),
             vec3f(.931,.877,1.))[i];
        let bulge=array<f32,6>(1.23,.87,1.17,.73,.789,.91)[i];
        let heart=ell/bulge;
        let bulb=exp(-heart*49.)*shine*11.41+exp(-heart*13.4)*hue*.837;
        let lens=.081*exp(-size*6.37)*shine+.023*exp(-size*2.39)*hue;
        let chord=sqrt(max(.0,1.016-d2));
        let first=-height*sign(inc)/max(.00001,abs(inc));
        let spread=.133/max(.00001,abs(inc));
        let low=max(-chord,first-spread);
        let high=min(chord,first+spread);
        var light=ZERO;
        var through=WHITE;
        if high>low{
            let pitch=max(.0,depth/host.w);
            let lod=clamp(log2(2031.*pitch/c.lens.x)-.27,0.,6.);
            let plane=vec2f(dot(d,s),dot(d,east));
            let axis=vec2f(dot(ray,s),dot(ray,east));
            let width=high-low;
            // Enough samples to resolve the midplane when edge-on. The
            // shutter jitter interleaves rays across the same dust lanes.
            let count=clamp(i32(12.+width*21.),16,55);
            let stepLen=width/f32(count);
            let fade=3.63+1.571*abs(inc);
            var transmit=WHITE;
            let density=.447+.553*sqrt(abs(inc));
            let pitchChange=array<f32,6>(.89,-.639,.29,-1.69,1.17,-.87)[i];
            let stretch=array<f32,6>(.17,.03,.019,.113,.211,.059)[i];
            for(var k=0;k<count;k++){
                let t=low+(f32(k)+fract(jitter+.61803399*f32(k)))*stepLen;
                let uv=plane+axis*t;
                let r=length(uv);
                let angle=2.1*index+pitchChange*r+.163*sin(index+5.73*uv.y);
                let bent=uv+stretch*vec2f(uv.y*uv.x,uv.x*uv.x-.43*uv.y);
                let basis=roll2(bent*vec2f(select(-1.,1.,i%2==0),1.),angle);
                let material=textureSampleLevel(atlas,linearAtlas,.5+.5*clamp(basis,vec2f(-.999),vec2f(.999)),lod);
                let m=material*material;
                let clouds=etch(.73*basis+vec2f(.37,.82)*index,.11+lod*.69);
                let knots=etch(2.61*basis+.034*clouds.bg,.47+lod);
                let band=.017*r*sin(4.1*basis.x+1.77*index+8.7*basis.y);
                let z=height+t*inc-band-.039*(clouds.g-.5)-.013*(knots.b-.5);
                let old=12.119*exp(-s2(z/.041));
                let young=41.37*exp(-s2((z-.002)/.013));
                let sheet=44.31*exp(-s2((z+.009*(knots.g-.5))/.0139))*(.051+1.61*knots.r+.37*clouds.r);
                let border=1.-smoothstep(.77,1.,r);
                let extinction=vec3f(.81,1.036,1.283)*(sheet*fade+old*.317)*m.b*border;
                let atten=exp(-extinction*stepLen);
                let clusters=.13+2.71*s2(knots.b);
                let flux=shine*m.r*old*(.37+1.17*clouds.b)+(hue*m.g*2.31+vec3f(1.31,.119,.211)*m.a)*young*clusters;
                light+=transmit*sqrt(atten)*flux*border*stepLen;
                through*=exp(-extinction*clamp(-low-f32(k)*stepLen,0.,stepLen));
                transmit*=atten;
            }
            light*=density*mix(.63,1.32,hash(index+4.19));
        }
        // Halo & nuclear bulge are spheroids, even for an edge-on view.
        var image=light+bulb*(.079+.921*through)+lens;
        if i==2 && high>low {
            let plane=vec2f(dot(d,s),dot(d,east));
            let axis=vec2f(dot(ray,s),dot(ray,east));
            let lod=clamp(log2(2031.*depth/(host.w*c.lens.x))-.27,0.,6.);
            image=tidalFilament(plane,axis,height,inc,lod,image);
        }
        glow+=1.17*image*(1.-smoothstep(1.43,2.52,size));
    }
    return glow;
}

// Gently illuminated filaments between distant groups. Each surface lies
// at a fixed depth on the axis of the final view. The camera can fly
// inside the volume and the apparent weave changes with parallax.
fn filaments(ro:vec3f,ray:vec3f)->vec3f{
    let back=normalize(vec3f(.417,.522,.744));
    let right=normalize(cross(vec3f(0.,1.,0.),back));
    let up=cross(back,right);
    let dotV=dot(ray,back);
    if dotV>-.233{return ZERO;}
    let far=smoothstep(3.,30.,length(ro));
    var total=ZERO;
    for(var i=0;i<9;i++){
        let f=f32(i);
        let t=(1.74*f-6.546-dot(ro,back))/dotV;
        if t<.0 { continue; }
        let p=ro+t*ray;
        let x=vec2f(dot(p,right),dot(p,up));
        let shift=vec2f(.372,.926)*f+vec2f(.147,.413);
        let q=roll2(x*.0137,2.117*f)+shift;
        let v=veil(p*.033+.47);
        let u=q+.044*(v.rg-.5);
        let wave=etch(u*1.67,.271);
        let broad=etch(u+.017*(wave.rg-.5),.67);
        let micro=etch(roll2(u,1.71)*5.7,.0);
        let fine=.69*micro.b+.46*wave.r;
        let ridge=exp(-19.*broad.a);
        let branch=exp(-4.9*broad.a);
        let ice=mix(vec3f(.04,.31,.861),vec3f(.691,.807,1.),micro.b);
        let amber=vec3f(.793,.279,.073);
        let colour=mix(ice,amber,smoothstep(.33,.84,v.r));
        let voids=smoothstep(.38,.91,.33*v.g+.29*v.r+.231*wave.b+.15*fine);
        let sculpt=(.11+2.7*pow(sat(fine),3.7))*voids*smoothstep(.1,2.41,t);
        total+=colour*sculpt*(.094*ridge+.074*branch+.0079);
    }
    return far*total*vec3f(.161,.173,.241);
}

// Grazing incidence resolves the seams of the dark foreground dust
// lanes. Evaluate the contact with concentric, corrugated gas shells
// analytically, in addition to the much softer integrated starlight.
fn dustSpine(o:vec3f,ray:vec3f,source:vec3f)->vec3f{
    let f=max(smoothstep(.058,.136,abs(ray.y)),smoothstep(2.91,4.35,length(o)));
    if f>.999{return source;}
    let a=dot(ray.xz,ray.xz);
    let b=dot(ray.xz,o.xz);
    var col=source;
    let h0=dot(o.xz,o.xz);
    for(var i=0;i<7;i++){
        let j=f32(i);
        let radius=.367+.1021*j;
        let h=b*b-a*(h0-radius*radius);
        if h<=0.{continue;}
        let t=(-b-sqrt(h))/a;
        if t<.0 { continue; }
        let p=o+ray*t;
        let angle=atan2(p.z,p.x);
        let q=vec2f(angle*4.77465,p.y*16.71)+vec2f(.674,.311)*j;
        let ang=textureSampleLevel(atlas,linearAtlas,p.xz*.5+.5,4.1);
        let shade=.411+.589*smoothstep(.0,.47,ang.b);
        let row=etch(q*.371,.167);
        let ink=etch(q*vec2f(1.3,1.71)+.106*row.rb,.136);
        let spot=etch(q*3.761+.119*ink.gr,.464);
        let n=.47*row.r+.26*ink.r+.15*spot.b+.12*spot.g;
        let warp=.0073*radius*sin(7.*angle+1.9*j)+.0031*sin(19.*angle+.7*j);
        let yy=p.y-.0081*radius*sin(4.1*p.z+8.7*p.x)+.051*(n-.5)+warp;
        let dust=exp(-s2(yy/.0127));
        let height=exp(-s2((yy-.0141)/.021));
        let bright=exp(-s2((yy-.0097)/.0027));
        let edge=pow(sat(1.37*ink.b+.43*spot.r-.347),3.1);
        let clump=pow(sat(.71*row.b+.813*spot.r+.527*ink.g-.387),5.);
        let plume=exp(-s2((yy-.021-.014*(row.g-.5))/.013));
        let light=vec3f(.137,.217,.437)*edge*height+vec3f(.437,.109,.069)*bright*spot.g
                 +plume*clump*mix(vec3f(.661,.123,.119),vec3f(.371,.613,.937),spot.b)*.831;
        let edgeFade=1.-smoothstep(.74,1.,radius);
        let envelope=(1.-f)*shade*smoothstep(.0,.081,h)*edgeFade;
        let cloud=exp(-vec3f(.617,.884,1.119)*(.613+1.571*ink.g+.391*row.r)*dust);
        col=mix(col,col*cloud+light*(.136+.397*row.b),envelope);
    }
    return col;
}
// The luminous young stars occupy much thinner layers than the old
// spheroid. Cross their corrugated birth clouds at their true depths.
// Integrating these fine associations as tall columns would smear them
// along the sightline, particularly at the two ends of the major axis.
fn spiralArms(eye:vec3f,ray:vec3f,source:vec3f)->vec3f{
    let incidence=-ray.y;
    if incidence<=.079{return source;}
    let blend=smoothstep(.079,.263,incidence);
    let slope=max(.21,incidence);
    var radiance=source;
    for(var i=0;i<4;i++){
        let j=f32(i);
        let level=(j-1.37)*.0063;
        var t=(eye.y-level)/incidence;
        if t<.0{continue;}
        for(var k=0;k<2;k++){
            let q=eye.xz+ray.xz*t;
            let arch=.0061*length(q)*sin(dot(q,vec2f(8.7,4.1)));
            t=(eye.y-level-arch)/incidence;
        }
        let p=eye.xz+ray.xz*t;
        let r=length(p);
        if r>=1. || t<=.0{continue;}
        let lod=clamp(log2(2048.*max(t,.007)/c.lens.x)-.36,.0,7.);
        let shear=.819*log(.127+r);
        let orbit=roll2(p,-shear);
        let wisp=etch(orbit*.257+vec2f(.19,.31)*j,lod-.713);
        let lace=etch(p*.973+.019*wisp.rb+.119*j,lod-.13);
        let soot=etch(p*4.137+.031*lace.gr+.137*j,lod+1.17);
        let base=roll2(p,(j-1.6)*.027);
        let st=base+.023*(wisp.rg-.5)+.011*(lace.br-.5);
        let m=textureSampleLevel(atlas,linearAtlas,.5+.5*st,lod);
        let q=m*m;
        let window=(1.-smoothstep(.77,1.,r))*smoothstep(.001,.043,t);
        let knots=sat(1.47*wisp.r+1.37*lace.b+.97*soot.g-1.43);
        let lane=sat(1.19*wisp.b+.93*lace.r+.53*soot.r-.754);
        let blue=vec3f(.217,.531,1.247)*q.g*(.23+1.491*s2(knots));
        let young=vec3f(.973,.079,.173)*q.a*(.11+1.71*s2(lace.b));
        let dwarfs=vec3f(1.,.711,.434)*q.r*(.039+.237*soot.b);
        let ridge=exp(-s2(6.91*(lane-.417)));
        let heart=.331*exp(-s2(r/.147))*smoothstep(.0,.049,r);
        let mass=(.11+1.71*lane*lane)*(.079+q.b*2.17+heart);
        let glow=vec3f(.97,.413,.264)*ridge*q.b*(q.g+.071*q.r)*knots;
        let obscured=exp(-vec3f(.691,.917,1.31)*mass*.191*window/slope);
        let weight=select(.119,.537,i==1||i==2);
        let grain=pow(sat(1.17*soot.r+.93*lace.g-.431),3.7);
        let gas=(blue+young+dwarfs+glow)*window*weight*(.57+1.71*grain)/slope;
        radiance=radiance*obscured+sqrt(obscured)*gas;
    }
    return mix(source,radiance,blend);
}
// Filaments in the foreground of the crane move. These follow distinct
// radii in the inner disc. They move across one another as the eye rises
// out of the dust. Fade in by path length at each tangent.
fn featheredLane(eye:vec3f,ray:vec3f,source:vec3f)->vec3f{
    let a=dot(ray.xz,ray.xz);
    let b=dot(eye.xz,ray.xz);
    let c0=dot(eye.xz,eye.xz);
    let blend=1.-smoothstep(.831,1.419,length(eye));
    if b>.0 || a<.01 || blend<=.0 {return source;}
    var radiance=source;
    for(var i=0;i<5;i++){
        let j=f32(i);
        let radius=.131+.0783*j;
        let h=b*b-a*(c0-radius*radius);
        if h<=0.{continue;}
        let t=(-b-sqrt(h))/a;
        if t<=.0{continue;}
        let p=eye+t*ray;
        if abs(p.y)>.117{continue;}
        let az=atan2(p.x,p.z);
        let x=vec2f(az*radius,p.y);
        let lod=log2(max(.01,2048.*t/c.lens.x));
        let buoy=veil(p*.913+.137*j);
        let flow=x*vec2f(1.91,3.763)+vec2f(.373,.917)*j+.061*(buoy.rb-.5);
        let rift=etch(flow,lod);
        let lace=etch(flow*3.141+.031*rift.br,lod+1.63);
        let fine=etch(x*21.17+.049*lace.br+vec2f(.163,.61)*j,lod+3.41);
        let height=.013+(buoy.r-.5)*.043+.0097*sin(az*7.+j);
        let f=.73*rift.b+.371*lace.g+.193*fine.r-.647;
        let y=p.y-height-.029*f;
        let zone=exp(-s2(y/.0167));
        let rim=exp(-s2((y-.0117)/.0069));
        let knot=smoothstep(.39,.91,.67*rift.r+.37*lace.b+.27*fine.g);
        let power=smoothstep(.0,.013,h)*smoothstep(.017,.113,t)*(.147+1.83*knot)*blend;
        let extinction=zone*power*vec3f(.83,1.131,1.39);
        let glow=vec3f(.817,.273,.142)*rim*pow(sat(f+.38),3.)*.331;
        let backlight=vec3f(.071,.151,.277)*zone*s2(1.-knot);
        radiance=radiance*exp(-extinction)+(glow+backlight)*power;
    }
    return radiance;
}
fn luminousDisc(eye:vec3f,ray:vec3f,rand:f32,background:vec3f)->vec3f{
    let centre=-dot(eye,ray);
    if centre<0.{return background;}
    let x=eye+centre*ray;
    let bulge=length(x*vec3f(1.,2.057,1.));
    let far=c.fx.w==307.;
    let reach=smoothstep(1.74,16.,length(eye));
    let warm=vec3f(1.,.691,.397);
    let starLight=select(warm,mix(warm,vec3f(.527,.761,1.),.81*reach),far);
    let nucleus=starLight*(exp(-bulge*173.)*19.7+exp(-bulge*43.)*5.91+exp(-bulge*13.9)*.587);
    let halo=vec3f(.151,.123,.114)*exp(-7.17*bulge);
    let d=max(.00001,abs(ray.y));
    let diskCross=eye.y/d*select(1.,-1.,ray.y>.0);
    // Clip the absorbing galactic layer to a cylinder. Even when looking
    // almost edge-on, a neighbouring line of sight cannot skip a dust lane.
    let a=max(.0000001,dot(ray.xz,ray.xz));
    let b=dot(ray.xz,eye.xz);
    let h=b*b-a*(dot(eye.xz,eye.xz)-1.);
    let root=sqrt(max(h,.0));
    let near=max(.0,(-b-root)/a);
    let end=(-b+root)/a;
    let strength=select(.97,.91+.67*reach,far);
    let low=max(near,diskCross-.093/d);
    let high=min(end,diskCross+.093/d);
    var radiance=ZERO;var trans=WHITE;var through=WHITE;
    let thinDisc=smoothstep(.079,.263,-ray.y);
    if high>low && h>.0{
        let steps=clamp(i32(12.+6.77/d),24,57);
        let focus=mix((low+high)*.5,clamp(diskCross,low,high),smoothstep(.043,.17,d));
        var t0=low;
        for(var i=0;i<steps;i++){
            // Stratify the thin midplane more densely than the halo.
            let v=2.*(f32(i)+1.)/f32(steps)-1.;
            let w=select(focus-low,high-focus,v>0.);
            let t1=focus+v*(1.-.865*(1.-abs(v))*smoothstep(.031,.153,d))*w;
            let ds=max(.0,t1-t0);
            let t=mix(t0,t1,fract(rand+.61803399*f32(i)));
            t0=t1;
            let p=eye+ray*t;
            let r=length(p.xz);
            let lod=clamp(log2(max(59.3*ds,2048.*max(t,.001)/c.lens.x))-.719,.0,7.);
            let bank=veil(p*2.941+vec3f(.31,.53,.9));
            let fine=veil(p*12.67+.091*bank.brg);
            let lace=veil(p*31.41+.101*bank.rgb+.12*fine.grb);
            // A face-on surface density extruded unchanged through all
            // heights introduces straight columns at either tangent.
            // Shear the vertical distribution and let old stars fill
            // a more diffuse envelope than their young associations.
            let shear=roll2(p.xz,p.y*(.59+1.13*bank.b));
            let offset=(.043*bank.br+.013*fine.gb-.028)*(1.-thinDisc);
            let uv=.5+.5*(shear+offset);
            let scale=clamp(lod+.79+2.*thinDisc,.0,7.);
            let base=textureSampleLevel(atlas,linearAtlas,uv,scale);
            let older=textureSampleLevel(atlas,linearAtlas,uv,clamp(lod+2.61,4.71,7.)).r;
            let m=base*base;
            let yy=p.y-.010*r*sin(4.1*p.z+8.7*p.x)-.013*(bank.r-.5);
            let dustH=yy-.001-.0047*(fine.g-.5);
            let old=exp(-s2(yy/.022));
            let young=exp(-s2(yy/.0067));
            let thin=exp(-s2(dustH/.00573));
            let shell=exp(-s2((yy-.0141)/.00916));
            let cloud=.174+bank.g+.63*fine.r;
            let dustDensity=sat(.081+.593*bank.g+.421*fine.r+.163*lace.b);
            let absBase=(347.*thin+9.1*old+26.7*shell)*(.291+3.16*s2(dustDensity));
            let absorp=m.z*absBase*select(1.,.693,far)*(1.-.49*thinDisc);
            let extinction=-vec3f(.731,.991,1.231)*absorp;
            let atten=exp(extinction*ds);
            let star=vec3f(1.,.709,.481)*mix(older*older,m.r,.26+.74*thinDisc)*old*13.97;
            let azure=vec3f(.191,.579,1.587)*m.g*young*127.;
            let hot=vec3f(1.,.114,.316)*m.a*young*114.;
            let dusty=mix(vec3f(.912,.277,.139),ICE,fine.r)*m.g*shell*11.41;
            let spark=smoothstep(.639,.87,bank.r)*m.g*shell*64.1;
            let grain=sat(.629*fine.b+.16*bank.r+.44*lace.g);
            let flux=star*(1.-.31*thinDisc)+cloud*(azure+hot+dusty+DAWN*spark)*(.29+1.671*s2(grain))*(1.-.79*thinDisc);
            radiance+=trans*sqrt(atten)*ds*flux;
            through*=exp(extinction*clamp(centre-(t1-ds),0.,ds));
            trans*=atten;
        }
    }
    let image=spiralArms(eye,ray,radiance+halo+nucleus*through);
    let light=strength*image+trans*background;
    if !far{return featheredLane(eye,ray,light);}
    return light;
}
// BODY
    let jitter=fract(ign(floor(px.clip.xy))+.617*rnd(floor(px.clip.xy)).b+c.resolution.w*.61803399);
    if c.fx.w==302. {
        col=hunter(sensor,greatCloud(sight,jitter,col));
    }
    if c.fx.w==301. {
        if(z>=1.){col=messageRift(sight,cloudsOfHydrogen(sight,jitter,col));}
        let q=c.vp*vec4f(c.aux[0].xyz,1.);
        let d=sensor-.5*q.xy/q.w*vec2f(c.resolution.z,1.);
        let burst=exp(-s2((c.tick.x-.841)*11.));
        col+=stellarImage(d,ICE+burst*DAWN,.0031+.0029*burst,2.1+5.*burst);
        col+=ICE*burst*.311*exp(-s2(length(d)*17.31));
    }
    if c.fx.w==304. || c.fx.w==307.{
        if c.fx.w==307. {col+=distantDiscs(c.eye.xyz*.001,sight,jitter)+filaments(c.eye.xyz*.001,sight);}
        col=luminousDisc(c.eye.xyz*.001,sight,jitter,col);
        if c.fx.w==307. && length(c.eye.xyz)<4361.{col=dustSpine(c.eye.xyz*.001,sight,col);}
    }
