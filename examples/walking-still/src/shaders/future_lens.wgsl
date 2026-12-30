// Analytic light in the drizzle. The exposed edges of every cone are
// softened by its finite source and are clipped by the actual scene depth.
fn fsPool(ray:vec3f,lim:f32,src:vec3f,axis:vec3f,range0:f32,cone:f32,base:f32)->f32{
 let d=src-c.eye.xyz;
 let b=dot(axis,ray);
 let a=dot(d,axis);
 let closest=dot(d,ray);
 let advance=clamp((closest*b-a)/max(.0001,1.-b*b),0.,range0);
 let q=d+axis*advance;
 let along=clamp(dot(q,ray),0.,lim);
 let w=base+cone*advance;
 let dx=q-ray*along;
 return exp(-dot(dx,dx)/s2(w))*(1.-smoothstep(.0,range0,advance))*base/w;
}
fn fsMist(ray:vec3f,lim:f32)->vec3f{
 let x=c.aux[5].x;
 let cold=vec3f(.391,.691,1.);
 let hot=vec3f(1.,.51,.231);
 let fog=vec3f(.417,.663,.863);
 let tilt=normalize(vec3f(.0,-.081,1.));
 var col=ZERO;
 for(var j=-1;j<2;j+=2){
    let a=f32(j)*.652;
    let u=vec3f(1.69-x+a,.623,-3.711);
    let v=vec3f(5.837-x+a,.623,-4.389);
    col+=.384*cold*fsPool(ray,lim,u,tilt,7.23,.144,.146);
    col+=.342*hot*fsPool(ray,lim,v,tilt,7.97,.181,.143);
 }
 let down=vec3f(.0,-1.,.0);
 col+=.219*hot*fsPool(ray,lim,vec3f(13.77-x,4.81,-2.44),down,5.17,.449,.47);
 col+=.179*cold*fsPool(ray,lim,vec3f(1.451-x,4.83,-2.44),down,5.37,.46,.61);
 // Three showers at different depths in the street. A moving viewing ray
 // gives each drop a parallax track rather than a screen-space rain layer.
 let ro=c.eye.xyz+vec3f(x,.0,.0);
 var silver=.0;
 for(var layer=0;layer<3;layer++){
    let j=f32(layer);
    let rd=vec2f(ray.x*.913+ray.z*.408,ray.z*.913-ray.x*.408);
    let q0=vec2f(ro.x*.913+ro.z*.408,ro.z*.913-ro.x*.408);
    let sampleX=abs(rd.x)>abs(rd.y);
    let q=select(q0.y,q0.x,sampleX);
    let f=select(rd.y,rd.x,sampleX);
    let delta=1.613+j*.962;
    let t=(sign(f)*(1.+j)-fract(q/delta)+.5)*delta/f;
    if(t>lim||t<.31){continue;}
    let p=ro+t*ray;
    let drift=p.y+(5.67+.663*j)*c.eye.w;
    let st=vec2f((p.x+p.z*.719+.131*p.y)*9.1,drift*1.217);
    let id=floor(st);
    let seed=h2(id+13.81*j);
    let jitter=vec2f(hash(seed*149.),hash(seed*894.));
    let local=fract(st)-(.23+.54*jitter);
    let streak=exp(-s2(local.x*43.)-s2(local.y*9.1));
    silver+=step(.893,seed)*streak*(.039+.134*seed)*smoothstep(.0,.357,p.y);
 }
 return col+fog*silver;
}
fn fsMirror(under:vec3f,ray:vec3f,dist:f32)->vec3f{
 if(ray.z>=-.001){return under;}
 let h=(-1.52-c.eye.z)/ray.z;
 if(h<.0||h>dist){return under;}
 let at=c.eye.xyz+h*ray;
 let st=at.xy+vec2f(c.aux[5].z,.0);
 let edge=vec2f(3.936,1.547)-abs(st-vec2f(.0,1.614));
 if(min(edge.x,edge.y)<.0){return under;}
 let shadow=smoothstep(.011,.397,min(edge.x,edge.y));
 let striae=textureSampleLevel(field,smoothRep,st*vec2f(.613,.173),1.3);
 let f=st.x+.617*st.y-.141*c.eye.w;
 let streak=exp(-s2((f+15.316)/.273))+.29*exp(-s2((f+15.859)/.038));
 let gleam=exp(-s2((edge.x-.083)/.012))+.37*exp(-s2((edge.y-.117)/.006));
 let r=reflect(ray,vec3f(.0,.0,1.));
 let luma=pow(sat(dot(normalize(r),normalize(vec3f(.693,.29,1.)))),13.);
 let patina=(striae.b-.5)*.021;
 let sheen=vec3f(.241,.517,.717)*(.097+patina+.117*luma+.086*streak)
          + vec3f(.537,.719,.83)*gleam*.267;
 return (under*vec3f(.373,.566,.729)+sheen)*(.637+.363*shadow);
}
// Adapted from Vesper's small-scale contact occlusion and temperature
// inversion. Here the cloud deck sits below the observer, around the docks.
fn fsContact(at:vec2i,point:vec3f,z:f32,noise:f32)->f32{
 if(z>74.){return 1.;}
 let normal=normalize(textureLoad(normalsTex,at,0).xyz*2.-1.+vec3f(.00001));
 let reach=min(.573,.084+.026*z);
 let width=min(123.,c.lens.x*reach/max(.216,z));
 if(width<1.17){return 1.;}
 var amount=.0;
 var arm=vec2f(cos(noise*TAU),sin(noise*TAU));
 let jitter=fract(noise*17.17);
 for(var j=0;j<8;j++){
    arm=spin(2.39996323)*arm;
    let f=(f32(j)+.471+jitter)/8.77;
    let pixel=vec2f(at)+.5+arm*(1.17+width*f*f);
    if(any(pixel<vec2f(.0))||any(pixel>=c.resolution.xy)){continue;}
    let pt=vec2i(pixel);
    let zz=textureLoad(distanceTex,pt,0);
    if(zz>=1.){continue;}
    let other=world((vec2f(pt)+.5)/c.resolution.xy,zz);
    let delta=other-point;
    let radius=length(delta);
    let cone=max(.0,dot(normal,delta)/(.00017+radius)-.137);
    let falloff=1.-smoothstep(.017,1.77,radius/reach);
    amount+=cone*falloff;
 }
 return 1.-min(.47,amount*.193)*(1.-smoothstep(27.,74.,z));
}
fn fsInversion(cameraRay:vec3f,far:f32,jitter:f32,base:vec3f)->vec3f{
 if(far<10.){return base;}
 let reach=min(479.,far);
 let advect=vec3f(.0031,.0,-.0017)*c.eye.w;
 let mu=sat(dot(cameraRay,c.sun.xyz));
 let sun=pow(mu,14.);
 let edge=pow(mu,83.);
 let eclipse=c.aux[1].w;
 let bright=mix(vec3f(.74,.363,.136),vec3f(.153,.477,.533),eclipse);
 let shade=mix(vec3f(.121,.173,.257),vec3f(.031,.133,.179),eclipse);
 let daylight=shade+bright*sun+c.key.rgb*.068*edge;
 let wind=vec3f(c.aux[1].x,.0,.0);
 var total=ZERO;
 var trans=1.;
 let samples=11;
 for(var i=0;i<samples;i++){
    let f=(jitter+f32(i))/f32(samples);
    let span=reach*f*f;
    let stepLen=2.*f*reach/f32(samples);
    let p=c.eye.xyz+cameraRay*span+wind;
    if(p.y>59.){continue;}
    let st=p*vec3f(.0051,.013,.0047)-advect;
    let storm=vapour(st);
    let drift=vapour(st*vec3f(2.831,2.77,3.54)+.173*storm.brg-.49*advect);
    let depth=.579*storm.g+.273*drift.b+.148*drift.r;
    let broken=smoothstep(.347,.673,depth);
    let haze=exp(-s2((p.y+11.)*.0337));
    let stratus=exp(-s2((p.y+36.-26.*(storm.r-.5))*.087));
    let scud=exp(-s2((p.y+6.-16.*(storm.b-.5))*.141));
    let ambient=.147*haze+.061*scud;
    let layers=.164*haze+3.379*stratus+.731*scud;
    let extinction=.0096*stepLen*(ambient*broken+layers*s2(broken));
    let absorbed=1.-exp(-extinction);
    let rim=mix(vec3f(.421,.341,.317),vec3f(.217,.314,.354),eclipse)
            *stratus*(.39+1.137*sun);
    let scatter=(daylight+rim)*(.36+1.157*drift.g);
    total+=trans*scatter*absorbed;
    // Narrow windows in the deck above project a family of soft shafts.
    // Their axes track the sun and are clipped at every building surface.
    let column=p-c.sun.xyz*dot(c.sun.xyz,p);
    let strand=dot(column,vec3f(.763,.269,.571));
    let slit=abs(fract(strand*.027-.11)-.5);
    let beam=exp(-s2(slit/.114))+.391*exp(-s2((slit-.167)/.053));
    let fire=.00163*(.27+.733*sun)*(.77+.547*broken);
    let padding=smoothstep(8.,34.,span)*(1.-smoothstep(127.,287.,span));
    total+=trans*c.key.rgb*fire*beam*padding*stepLen*(.191+.217*broken);
    trans*=1.-absorbed;
 }
 return total+trans*base;
}
fn fsHighCloud(ray:vec3f,base:vec3f)->vec3f{
 if(ray.y<.021){return base;}
 let p=ray/(.141+ray.y);
 let a=p*vec3f(.116,.431,.147)+vec3f(-.0021,.0,.0013)*c.eye.w;
 let high=vapour(a);
 let st=a*vec3f(2.97,7.23,4.87)+.131*high.brg;
 let rag=vapour(st);
 let wisps=vapour(st*vec3f(2.64,4.19,3.37)+rag.brg*.076);
 let depth=.547*high.r+.274*rag.g+.179*wisps.b;
 let scatter=smoothstep(.331,.697,depth);
 let cloud=smoothstep(.09,.36,ray.y);
 let mu=sat(dot(ray,c.sun.xyz));
 let sun=pow(mu,15.);
 let rim=pow(mu,83.);
 let shade=c.aux[1].w;
 let glory=vec3f(.67,.331,.197)*sun*(1.-shade)+vec3f(.061,.337,.44)*shade;
 let dark=c.sky.rgb*(.34+.983*wisps.g)+glory*.33;
 let bright=c.key.rgb*(.081+.106*sun+.146*rim);
 let crest=exp(-s2((depth-.542)/.067));
 let fibres=.41+.59*wisps.r;
 let tex=mix(dark,bright,crest*fibres);
 let airmass=cloud*(1.-.91*rim)*(.121+.476*scatter);
 return mix(base,tex,airmass)+glory*crest*cloud*.17;
}
fn fsFlypast(ray:vec3f,far:f32,under:vec3f)->vec3f{
 if(c.eye.w<106.1||c.eye.w>110.3||far<14.){return under;}
 // Closest point of each sunbird's exhaust arc to this viewing ray.
 // Optical depth drops as the plume widens. The filaments turn in the
 // wake before being torn apart in high-altitude turbulence.
 let cam=c.eye.xyz+vec3f(c.aux[1].x,.0,.0);
 let right=vec3f(.846,.0,-.533);
 var col=under;
 for(var j=-2;j<=2;j++){
    let k=f32(j);
    let elapsed=c.eye.w-107.57-.226*abs(k)-.079;
    let velocity=vec3f(17.,1.17+.822*elapsed,27.);
    let dir=normalize(velocity);
    let start=vec3f(49.+17.*elapsed,9.91+1.17*elapsed+.411*elapsed*elapsed,-17.+27.*elapsed)
             +k*vec3f(6.068,2.347,-3.823);
    let base=start-cam;
    let a=dot(ray,dir);
    let t=(dot(base,dir)-a*dot(base,ray))/max(.001,1.-a*a);
    if(t<-.11||t>57.){continue;}
    let dt=t/length(velocity);
    let centre=base-dt*velocity+vec3f(.0,.411*dt*dt,.0);
    let along=dot(centre,ray);
    if(along<.0||along>far){continue;}
    let d=ray*along-centre;
    if(dot(d,d)>12.){continue;}
    let u=sat(t/57.);
    let air=centre+cam+vec3f(-.237,.117,.591)*(c.eye.w-107.);
    let weather=vapour(air*.066);
    let streak=vapour(air*.221+weather.brg*.146);
    let drift=(weather.brg-.5)*2.37+.91*(streak.grb-.5);
    let curl=sin(.487*t+.317*k+2.041*c.eye.w)+.34*sin(1.63*t-5.06*c.eye.w);
    let offset=d-u*(.229*curl*right+drift);
    let size=.121+u*(.821+.566*weather.b);
    let width=max(.0,dot(offset,offset)-.81*s2(dot(offset,dir)));
    let core=exp(-width/s2(size));
    let halo=exp(-width/s2(2.31*size));
    let steam=smoothstep(.011,.27,t)*(1.-smoothstep(.21,1.,u))
             *(.414+.586*streak.g)*(1.-.46*u);
    let depth=steam*(.697*core+.154*halo);
    let ice=mix(vec3f(1.081,.617,.316),vec3f(2.17,1.623,1.013),streak.b);
    col=mix(col,ice,depth)+vec3f(1.37,.747,.28)*core*exp(-.311*t);
 }
 return col;
}
// BODY
 if(c.fx.w>=30.&&c.fx.w<=33.){
    let t=c.eye.w;
    let town=1.-smoothstep(131.93,133.29,t);
    if(d<.99999995 && town>.0){
        col*=mix(1.,fsContact(xy,pos,dist,rand),town);
    }
    let air=smoothstep(104.36,106.69,t)*town;
    if(air>.0){
        var vapor=col;
        if(d>=.99999995){vapor=fsHighCloud(ray,col);}
        col=mix(col,fsInversion(ray,dist,rand,vapor),air);
    }
    if(t>106.1 && t<110.3){
        col=fsFlypast(ray,dist,col);
    }
    if(t>125.32 && t<129.64){
        col=fsMirror(col,ray,dist);
    }
    if(t<105.74){
        col+=fsMist(ray,dist)*(1.-smoothstep(99.75,105.74,t));
    }
 }
