// Orbital materials. Geometric panels and the foil relief move with the
// vehicle. Incidence, Fresnel tint and reflected limb remain in world space.
fn satcomPeriod(x:f32,w:f32)->f32{
    return floor(x+.5)*(2.*w)+clamp(fract(x+.5)-.5+w,.0,2.*w);
}
fn satcomLine(x:f32,w:f32,foot:f32)->f32{
    let reach=max(.00001,foot);
    return (satcomPeriod(x+.5*reach,w)-satcomPeriod(x-.5*reach,w))/reach;
}
fn satcomSpot(v:f32,sigma:f32)->f32{
    return exp2(-s2(v/max(.000001,sigma)));
}
// Reflections use the same geodetic origin as the orbital camera. On a
// polished cover the reflected French and Italian night lights move past
// the cells, while rough metals integrate a wider footprint of the atlas.
fn satcomCities(ray:vec3f,height:f32,rough:f32)->vec3f{
    let distance=6371.+height;
    let B=ray.y*distance;
    let q=B*B-height*(12742.+height);
    if(q<=.0||ray.y>=.0){return ZERO;}
    let d=max(.0,-B-sqrt(q));
    let local=normalize(vec3f(.0,distance,.0)+ray*d);
    let st=c.aux[4].xy;
    let s=sin(st.x);
    let co=cos(st.x);
    let latitude=asin(clamp(s*local.y-co*local.z,-1.,1.));
    let longitude=st.y+atan2(local.x,co*local.y+s*local.z);
    let ll=vec2f(longitude,latitude)*(180./PI);
    let uv=(ll-vec2f(-27.,76.))*vec2f(1./84.,-1./48.);
    if(any(uv<vec2f(.019))||any(uv>vec2f(.981))){return ZERO;}
    let lod=clamp(log2(.016*d*(.53+17.33*rough*rough)),1.57,6.37);
    let features=textureSampleLevel(atlas,linearAtlas,uv*vec2f(1.,.5),lod);
    let watts=features.g*.751+features.a*.29;
    let tint=vec3f(.917,.437,.131);
    let lit=watts*(.371+.629*features.b)*c.aux[5].y;
    return tint*lit*(1.-smoothstep(.31,.77,rough));
}
fn satcomReflect(ray:vec3f,rough:f32)->vec3f{
    let elevation=max(.0,c.aux[4].z);
    let radius=6371./(6371.+elevation);
    let horizon=sqrt(max(.0,1.-radius*radius));
    let delta=-ray.y-horizon;
    let width=.019+.33*s2(rough);
    let disk=smoothstep(-width,width,delta);
    let align=sat(dot(ray,c.sun.xyz));
    let daylight=smoothstep(.22,.96,align);
    let falloff=exp2((align-1.)/.021);
    let edge=satcomSpot(delta,width+.014);
    let small=pow(max(.0,align),8.);
    let sky=vec3f(.007,.013,.031);
    let land=mix(vec3f(.036,.054,.083),vec3f(.284,.343,.42),daylight);
    let blue=vec3f(.21,.611,1.317)*(.379+.641*small);
    let hot=vec3f(1.37,.717,.277);
    let limb=blue*edge+hot*falloff*satcomSpot(delta,width*.73);
    let reflected=satcomCities(ray,elevation,rough);
    return mix(sky,land,disk)+limb+hot*(.177*small+1.11*falloff)+reflected*1.891;
}
fn satcomCoat(view:f32,variation:f32)->vec3f{
    // Effective optical thickness on a sapphire front sheet. Suppress
    // high orders of interference away from grazing light.
    let phase=sqrt(max(.0,1.-.421*(1.-view*view)));
    let optical=TAU*(phase*1.779+.027*variation);
    let rainbow=.5+.5*cos(vec3f(.876,1.051,1.223)*optical+vec3f(.843,.317,.771));
    let blue=mix(vec3f(.009,.021,.077),vec3f(.023,.043,.137),view);
    let tint=vec3f(.041,.017,.043)*rainbow+vec3f(.031,.007,.038)*(1.-view);
    return (blue+tint)*vec3f(1.0+.531*variation,1.+.267*variation,1.-.171*variation);
}
fn satcomJunction(st:vec2f,foot:vec2f)->vec4f{
    // Each solar cell has bevelled corners, two current collectors,
    // a pair of soldered links and fine front fingers. Integrate their
    // widths over the pixel footprint so the grid recedes into the glass.
    let cell=fract(st)-.5;
    let p=abs(cell);
    let w=max(.00001,length(foot));
    let sx=satcomLine(st.x,.013,foot.x);
    let sy=satcomLine(st.y,.016,foot.y);
    let ga=.893-p.x-p.y;
    let corner=(1.-smoothstep(-.5*w,.5*w,ga))*(1.-smoothstep(.173,.649,w));
    let shape=(1.-corner)*(1.-sx)*(1.-sy);
    let ring=1.-smoothstep(.0,.017+.34*w,abs(ga));
    let border=max(satcomLine(st.x,.023,foot.x),satcomLine(st.y,.027,foot.y));
    let copper=satcomLine(st.x*2.,.009,foot.x*2.);
    let fine=satcomLine(st.y*13.,.017,foot.y*13.);
    let rib=copper*shape+fine*.267*shape;
    let tabs=satcomLine(st.x*2.,.061,foot.x*2.)*satcomLine(st.y,.063,foot.y);
    let edge=max(border*(1.-sx)*(1.-sy),ring*corner)*(1.-smoothstep(.121,.5,w));
    return vec4f(shape,rib,tabs,edge);
}
fn satcomHalf(n:vec3f,v:vec3f,axis:vec3f,width:f32)->f32{
    let d=n-normalize(v+axis+vec3f(1.e-6));
    let q=dot(d,d);
    return exp2(-q/s2(width))*smoothstep(-.01,.077,dot(n,axis));
}
// BODY
 if(tag==400.){
    let st=uv*prm.xy;
    let cell=floor(st);
    let foot=fwidth(st);
    let vis=1.-smoothstep(.473,1.091,max(foot.x,foot.y));
    let maskPV=satcomJunction(st,foot);
    let seed=cell+vec2f(17.37,43.89)*mo.y;
    let scatter=(vec2f(h2(seed+.137),h2(seed+62.19))-.5)*vis;
    let micro=tex(spatial.xy*1.47+.013*scatter);
    let broad=tex(spatial.xy*vec2f(.419,.039));
    let vary=dot(scatter,vec2f(.91,.793));
    let slope=.014*scatter+.006*(micro.gb-.5)+.011*(broad.gb-.5);
    n=normalize(n+basis[0]*slope.x+basis[1]*slope.y);
    let look=sat(dot(v,n));
    let cover=satcomCoat(look,vary)*(.837+.191*vary+.071*broad.r);
    let glass=mix(vec3f(.007,.012,.021),cover,maskPV.x);
    let fingers=vec3f(.739,.784,.843);
    let rivets=vec3f(.417,.341,.231);
    a=mix(glass,fingers,sat(maskPV.y*.817+maskPV.z*.69));
    a=mix(a,rivets,.347*maskPV.w);
    let frame=1.-maskPV.x;
    m=clamp(.467+.121*frame+.337*(maskPV.y+maskPV.z),.27,.93);
    r=.143+.021*scatter.y+.103*frame;
    let axis=reflect(-v,n);
    let light=satcomReflect(axis,r);
    let fres=.051+.537*p5(1.-look);
    let side=mix(vec3f(.413,.647,1.),vec3f(.813,.611,.943),1.-look);
    radiance+=light*fres*side;
    let back=sat(-dot(n,c.sun.xyz));
    let glare=exp2((dot(-v,c.sun.xyz)-1.)/.071);
    radiance+=cover*maskPV.x*(.337+.261*back+.113*glare);
    radiance+=vec3f(.147,.163,.189)*(maskPV.y+maskPV.w*.19)*(.379+glare*.641);
    // Reflection from the cover glass and the steep metal cell facets.
    let director=c.sun.xyz;
    let directSun=satcomHalf(n,v,director,.091);
    let halfDir=normalize(v+director+vec3f(.00001));
    let edgeNormal=normalize(n+basis[0]*sign(dot(halfDir,basis[0]))*.814);
    let flare=satcomHalf(edgeNormal,v,director,.171);
    let lightLeak=satcomSpot(dot(halfDir,basis[1]),.149);
    let foil=max(.0,.11*maskPV.y+.391*maskPV.z+.243*maskPV.w);
    if(directSun+flare+lightLeak*foil>.001){
        let lit=testShade(p+.019*director);
        radiance+=c.key.rgb*lit*(.914*directSun+.359*flare*foil+lightLeak*foil*.047);
    }
    ao*=.79+.21*maskPV.x;
 }
 if(tag==401.){
    let al=prm.x;
    let p0=spatial.xy+vec2f(.383,-.613)*spatial.z;
    let crimp=tex(p0*.497);
    let foil=tex(p0*1.473+(crimp.gb-.5)*.043);
    let peel=tex(p0*4.143+foil.rg*.031);
    let ridge=1.-smoothstep(.017,.113,crimp.a);
    let arch=1.-smoothstep(.013,.091,foil.a);
    let strain=vec3f(crimp.r,crimp.g,crimp.b)-.5;
    let bend=(foil.gbr-.5)*.479+(peel.bgr-.5)*.261;
    let fold=(.541+.37*ridge)*strain+bend*(.791+.471*arch);
    n=normalize(n+basis*fold*.687);
    let reflectivity=sat(dot(n,v));
    let h=satcomReflect(reflect(-v,n),r);
    let amber=al>1.5;
    let copperShift=vec3f(1.137,.849,.391);
    let silverShift=vec3f(.793,.873,.989);
    let tint=select(silverShift,copperShift,amber);
    let weathering=.861+.161*crimp.r+.11*foil.r+.093*peel.b;
    let roll=satcomHalf(n,v,c.sun.xyz,.217);
    a*=weathering;
    r=clamp(.271-.071*strain.r-.107*bend.g+.023*arch,.143,.447);
    m=select(.773,.737,amber);
    let clear=.191+.547*p5(1.-reflectivity);
    radiance+=h*tint*clear*(.847+.473*foil.r);
    radiance+=a*(.063+.031*foil.b)*(.91+.073*ridge);
    if(roll>.003){
        radiance+=c.key.rgb*tint*roll*.511*testShade(p+.019*c.sun.xyz);
    }
 }
 if(tag==402.){
    let scrape=survey(spatial*.391,n,basis,5);
    let t=spatial.xy+spatial.z*vec2f(-.417,.617);
    let brushed=tex(t*vec2f(.153,8.337));
    let polish=prm.x==1.;
    let wire=vec3f(brushed.b,brushed.g,brushed.r)-.5;
    let veil=select(.087,.054,polish);
    n=normalize(n+scrape.d*.113+veil*basis*wire);
    a*=clamp(.948+.211*scrape.z+.061*wire.r,.641,1.174);
    r=clamp(r+.177*scrape.g+.083*wire.b,.127,.771);
    let room=satcomReflect(reflect(-v,n),r);
    let view=sat(dot(n,v));
    let tint=mix(vec3f(.271,.317,.417),a,.67);
    radiance+=room*tint*(.137+.431*p5(1.-view))*m;
 }
 if(tag==403.){
    let st=(spatial.xy+vec2f(.637,.469)*spatial.z)*141.;
    let cloth=vec2f(st.x+st.y,st.x-st.y)*.71;
    let strands=satcomLine(cloth.x,.213,fwidth(cloth.x))*satcomLine(cloth.y,.271,fwidth(cloth.y));
    let weave=textile(spatial.xy*1.173,9);
    n=normalize(n+basis*.057*vec3f(weave.x, weave.y, .0));
    a*=.947+.137*weave.z+.19*strands;
    r+=.057*(weave.w-.091);
 }
 if(tag==404.){
    let radius=length(q.xz);
    let phi=radial(q.xz);
    let fold=satcomLine(phi*18.,.0041,fwidth(phi)*18.)*smoothstep(.169,.861,radius);
    let annulus=satcomLine(radius*4.,.0043,fwidth(radius)*4.);
    let dots=tex(q.xz*1.727);
    let shadeAngle=sat(dot(v,n));
    n=normalize(n+basis*(vec3f(dots.r,.5,dots.g)-.5)*.037);
    let tint=mix(vec3f(.753,.817,.911),vec3f(1.,.876,.741),smoothstep(.1,.937,q.x+.37));
    a*=tint*(1.-.327*fold-.217*annulus+.041*(dots.r-.5));
    r=.249+.053*dots.r;
    let reflection=satcomReflect(reflect(-v,n),.23);
    radiance+=reflection*(.146+.416*p5(1.-shadeAngle));
    let rim=smoothstep(.743,.917,radius);
    let edgeGlow=sat(dot(-v,c.sun.xyz));
    let halfDir=normalize(v+c.sun.xyz+vec3f(.000001));
    let edgeRay=normalize(basis*vec3f(q.x,.000001,q.z));
    let direction=sat(dot(halfDir,edgeRay));
    let brush=pow(direction,8.);
    let radial=exp2((edgeGlow-1.)/.043);
    radiance+=a*(.041+rim*.119);
    radiance+=rim*(vec3f(.219,.123,.071)+brush*vec3f(1.194,.671,.257))*radial;
    // The thin rolled edge picks up a bright line that moves around
    // the dish as the camera clears the opposite side of the feed horn.
    let annular=smoothstep(.807,.913,radius);
    let tangent=pow(direction,31.)*radial;
    let metal=vec3f(1.81,1.311,.789);
    radiance+=metal*tangent*(.131*rim+1.191*annular);
 }
 if(tag==405.){
    let radius=length(q.xz);
    let edge=1.-smoothstep(.217,.356,radius);
    let incidence=sat(dot(v,n));
    let view=reflect(-v,n);
    let light=satcomReflect(view,.081);
    let shift=.5+.5*cos(vec3f(6.71,8.51,11.73)*incidence+12.*radius);
    let tone=mix(vec3f(.171,.473,.691),shift,.617);
    a*=tone*(.071+.117*edge);
    radiance+=light*tone*(.373+.517*p5(1.-incidence));
    radiance+=tone*edge*(.011+.014*shift.b);
    if(radius<.347){
        // A faint double reflection in the coated primary. Both
        // apparent pupils follow the angle of incidence.
        let localView=transpose(basis)*v;
        let delta=localView.xz;
        let pupil=q.xz-.291*delta;
        let optic=satcomSpot(length(pupil)-.291,.027);
        let cone=normalize(view-basis*vec3f(pupil.x,.0,pupil.y)*2.71);
        let bounced=satcomReflect(cone,.086);
        let iris=1.-smoothstep(.243,.35,radius);
        radiance+=iris*(bounced*tone*.237+vec3f(.017,.039,.093)*optic);
    }
    r=.109;
    m=.661;
 }
 if(tag==406.){
    let beat=satcomSpot(fract((c.eye.w-155.667)*1.79)-.17,.094);
    if(prm.x==1.){emission*=.147+.841*beat;}
 }
 if(tag==409.){
    let crystal=tex(spatial.xy*1.481);
    let tint=mix(vec3f(.407,.671,.911),vec3f(.947,.891,.813),crystal.g);
    a*=tint;
    n=normalize(n+.027*basis*(crystal.rgb-.5));
    r=.231+.081*crystal.b;
    radiance+=satcomReflect(reflect(-v,n),.173)*.137;
 }
 if(tag==411.){
    // Derivatives of the nearest angular sector jump between stars.
    // Instead take the footprint upstream, on the enamel plane, and
    // change to an equal-area dot below a few pixels of coverage.
    let st=(uv-.5)*vec2f(1.5,1.);
    let d=eur(uv);
    let foot=max(.00001,.7071*length(fwidth(st)));
    let fine=smoothstep(-26.*foot,26.*foot,d);
    let sector=round(atan2(st.x,st.y)*12./TAU)*TAU/12.;
    let sep=length(st-vec2f(sin(sector),cos(sector))/3.);
    let coarse=(1.-smoothstep(.0332-.59*foot,.0332+.59*foot,sep))*min(1.,.049/foot);
    let star=mix(fine,coarse,smoothstep(.017,.051,foot));
    a=mix(a,vec3f(.991,.613,.077),star);
    emission+=star*.297;
    n=normalize(n+basis*(detail.gbr-.5)*.017);
 }
 if(tag==412.){
    a*=.927+.13*detail.r;
    r=.397+.071*mask.r;
 }
 if(tag==407.){
    let circuit=satcomLine(uv.y*8.,.271,fwidth(uv.y)*8.);
    let laminate=tex(uv*vec2f(.791,.043));
    let guards=1.-smoothstep(.0,.091,min(uv.y,1.-uv.y));
    let stripe=mix(vec3f(.161,.069,.021),vec3f(.787,.429,.117),circuit);
    a=mix(stripe,vec3f(.031,.041,.067),guards)*(.89+.227*laminate.g);
    m=.579+.217*circuit;
    r=.261+.093*laminate.r;
    radiance+=satcomReflect(reflect(-v,n),r)*a*.257;
 }
 if(tag==413.){
    let axis=normalize(basis*vec3f(q.x,.000001,q.z));
    let reflected=normalize(v+c.sun.xyz+vec3f(.000001));
    let warm=sat(dot(axis,reflected));
    let incidence=exp2((dot(-v,c.sun.xyz)-1.)/.061);
    let sunlit=pow(warm,17.)*incidence;
    let rim=pow(sat(dot(reflected,n)),21.)*incidence;
    a=vec3f(.691,.713,.731);
    m=.881;
    r=.173;
    let spike=pow(warm,101.)*incidence;
    let thin=exp2((dot(-v,c.sun.xyz)-1.)/.000391);
    radiance+=vec3f(2.917,2.117,1.123)*(sunlit+.681*rim+spike*3.47);
    radiance+=vec3f(5.441,3.737,1.911)*thin;
    radiance+=satcomReflect(reflect(-v,n),.091)*.391;
 }
