// Etched thin film and anodised metrology surfaces. The reticle texture
// contains four scalar fields. Neither colour nor illumination is baked.
fn silicaReticle(uv0:vec2f)->vec4f {
    // At the grazing angle of the insert, a single isotropic lookup would
    // erase all the routing layers. Integrate along the long screen axis in
    // reticle coordinates. Wrapping must happen after the derivatives.
    let x=dpdx(uv0);
    let y=dpdy(uv0);
    let test=dot(x,x)>dot(y,y);
    let major=select(y,x,test);
    let minor=select(x,y,test);
    let q=major*.25;
    if(dot(major,major)>2.47*dot(minor,minor)){
        let a=textureSampleGrad(atlas,linearAtlas,fract(uv0-1.5*q),q,minor);
        let b=textureSampleGrad(atlas,linearAtlas,fract(uv0-.5*q),q,minor);
        let c0=textureSampleGrad(atlas,linearAtlas,fract(uv0+.5*q),q,minor);
        let d0=textureSampleGrad(atlas,linearAtlas,fract(uv0+1.5*q),q,minor);
        return (a+b+c0+d0)*.25;
    }
    return textureSampleGrad(atlas,linearAtlas,fract(uv0),x,y);
}

fn silicaFilm(nv:f32,thickness:f32)->vec3f {
    let n=1.469;
    let transmitted=sqrt(1.-(1.-nv*nv)/(n*n));
    let path=2.*n*thickness*transmitted;
    return .5+.5*cos(TAU*path/vec3f(624.,539.,460.));
}

fn silicaDiffraction(grating:vec2f,dir:f32)->vec3f {
    let a=c.aux[0];
    let axes=vec2f(dot(grating,vec2f(a.z,-a.w)),dot(grating,a.wz));
    let scale=vec2f(913.,1079.);
    let wavelength=abs(axes)*scale;
    let centre=vec3f(638.,535.,453.);
    let x=(wavelength.x-centre)/vec3f(61.,49.,41.);
    let y=(wavelength.y-centre)/vec3f(54.,46.,47.);
    return mix(exp2(-x*x-5.77*s2(axes.y)),exp2(-y*y-6.49*s2(axes.x)),dir);
}

fn silicaBand(x:f32,w:f32)->f32 {
    return exp2(-s2(x/max(.0000001,w)));
}

fn silicaCylinder(p:vec3f,l:vec3f,r:f32,h:f32,t:f32)->f32 {
    // Front image of a polished lower cylindrical section. The height
    // interval clips both entry and exit, retaining the annular end faces.
    let a=max(.00001,dot(l.xz,l.xz));
    let b=dot(p.xz,l.xz);
    let d=b*b-a*(dot(p.xz,p.xz)-r*r);
    let e=sqrt(max(d,.0));
    let nearT=max((-b-e)/a,(h-p.y)/max(.0001,l.y));
    let farT=min((-b+e)/a,(t-p.y)/max(.0001,l.y));
    return select(100.,nearT,nearT<=farT&&d>=0.);
}

fn silicaMirror(p:vec3f,reflectDir:vec3f,power:f32)->vec4f {
    // Reflection traced into the stepped objective, including off-screen
    // faces that cannot be found by a screen-space glossy bounce.
    let l=reflectDir;
    if(l.y<=.001){return vec4f(0.);}
    var t=silicaCylinder(p,l,.133,.056,.084);
    t=min(t,silicaCylinder(p,l,.161,.078,.099));
    t=min(t,silicaCylinder(p,l,.224,.098,.126));
    t=min(t,silicaCylinder(p,l,.251,.122,.152));
    t=min(t,silicaCylinder(p,l,.315,.144,.209));
    t=min(t,silicaCylinder(p,l,.336,.203,.236));
    t=min(t,silicaCylinder(p,l,.417,.235,.475));
    t=min(t,silicaCylinder(p,l,.547,.477,.835));
    t=min(t,silicaCylinder(p,l,.656,.835,1.341));
    t=min(t,silicaCylinder(p,l,.843,1.34,1.8));
    if(t>26.){return vec4f(0.);}
    let pt=p+l*t;
    let d=length(pt.xz);
    let h=pt.y;
    let raydir=normalize(pt.xz+vec2f(.000001));
    let f=(.72+.29*raydir.x+.64*silicaBand(raydir.x+.57,.247)+.74*silicaBand(raydir.y-.84,.084));
    var base=vec3f(.027,.043,.076)*f;
    base+=vec3f(.088,.114,.137)*f*silicaBand(h-.267,.0277);
    base+=vec3f(.429,.489,.607)*f*(silicaBand(h-.205,.0037)+silicaBand(h-.091,.0027));
    base+=vec3f(.297,.131,.037)*(silicaBand(h-.309,.0063)+silicaBand(h-.119,.0037));
    base+=vec3f(.173,.281,.511)*silicaBand(h-.137,.0021);
    base+=vec3f(.111,.179,.314)*silicaBand(d-.126,.0039);
    if(h<.063){
       let pupil=abs(pt.xz);
       let width=1.-smoothstep(.067,.093,pupil.y);
       base+=vec3f(.046,.025,.113)*silicaBand(d-.091,.027);
       base+=vec3f(.097,.154,.412)*power*width*silicaBand(pupil.x,.034);
       base+=vec3f(2.317,1.844,4.633)*power*width*silicaBand(pupil.x,.009);
    }
    return vec4f(base,1.);
}

fn silicaWafer(p:vec3f,q:vec3f,n:vec3f,v:vec3f,spacing:f32)->vec3f {
    let cell=q.xz/spacing+.5;
    let mark=silicaReticle(cell);
    let d=abs(fract(cell)-.5);
    let edge=.5-max(d.x,d.y);
    let aa=clamp(.511*max(fwidth(cell.x),fwidth(cell.y)),.00013,.0321);
    let scribe=1.-smoothstep(.0021-aa,.00254+aa,edge);
    let border=1.-smoothstep(.011-aa,.014+aa,edge);
    let rr=length(q.xz);
    let outer=smoothstep(1.46,1.48,rr);
    let nv=sat(dot(v,n));
    let rho=reflect(-v,n);
    let shift=h2(floor(cell)+14.61)-.5;
    let ot=302.+88.*(mark.b-.35)+15.*shift+7.13*(rr-.73);
    let film=silicaFilm(nv,ot);
    let direction=mix(.077,.922,mark.g);
    let objectDir=normalize(c.aux[3].xyz-p);
    let diff=silicaDiffraction(objectDir.xz+v.xz,direction);
    let d2=silicaDiffraction(normalize(c.aux[2].xyz-p).xz+v.xz,1.-direction);
    let nearField=1.-smoothstep(.43,1.53,length(p.xz));
    let logic=smoothstep(.226,.557,mark.r);
    let fillThr=vec3f(.041,.122,.261);
    let tuning=vec3f(.613,.749,.989);
    let shade=sat(2.71*(mark.b-.311)+.476);
    let fig=clamp(.113+logic*.688+mark.a*.391+.13*shade+shift*.169,.163,1.03);
    let fold=.671+.27*nv;
    var ink=vec3f(.004,.012,.029)+fillThr*fig*.661;
    ink+=film*(.041+.126*fig)*tuning*fold;
    ink+=mix(vec3f(.019,.074,.137),vec3f(.092,.044,.035),shade)*logic;
    ink+=smoothstep(.415,.742,mark.a)*vec3f(.373,.163,.061);
    ink+=(diff*.741+d2*.319)*(.068+.463*fig)*(.759+.241*nv);
    var col=ink;
    col*=.969-.851*border;
    col+=scribe*vec3f(.166,.153,.127);
    let delta=p.xz+rho.xz*c.aux[3].y/max(.04,rho.y)-c.aux[3].xz;
    let rail=delta.x+.323*delta.y;
    let soft=silicaBand(rail,.089)*silicaBand(delta.y,1.347);
    let cold=silicaBand(rail-.178,.033)*silicaBand(delta.y,1.68);
    let reflectedRim=silicaBand(rho.y-.33,.107)*silicaBand(rho.x-.41,.215);
    let stripe=vec3f(1.428,1.579,1.674)*soft+vec3f(.277,.576,.937)*cold;
    let glitter=vec3f(2.387,1.02,.264)*reflectedRim;
    let key=vec3f(2.137,1.562,.999)*softbox(rho,c.aux[4].xyz-p,.0043,.048);
    let pwr=c.aux[1].z;
    let tool=silicaMirror(p-vec3f(.0,c.aux[1].x-.055,.0),rho,pwr);
    let skylight=.041+microfacetSpec(rho,.097);
    let top=mix(stripe+glitter+key+skylight,tool.rgb,tool.a);
    col=mix(col,vec3f(.038,.061,.099),outer);
    col*=1.-nearField*.348;
    let fres=.107+.447*p5(1.-nv);
    col+=top*fres*(.521+.677*mark.a)*(.814+.45*logic);
    col+=(1.-tool.a)*(.387+fig)*vec3f(.034,.072,.149)*silicaBand(rho.y-.146,.127)*silicaBand(rho.x-.238,.291);
    col+=tool.a*silicaBand(length(p.xz),.147)*vec3f(.024,.012,.007);
    col+=.317*stripe*(1.-tool.a)*(.54*logic+.719);
    let area=abs(p.xz);
    let line=1.-smoothstep(.079,.093,area.y);
    let core=1.-smoothstep(.0041,.0084,area.x);
    let halo=exp2(-dot(p.xz,p.xz*vec2f(143.76,62.88)));
    let glint=silicaBand(area.x,.017)*silicaBand(area.y,.079);
    let glow=vec3f(.097,.361,1.642)*glint+vec3f(.251,.134,.826)*halo*(.417+mark.a);
    col+=pwr*(line*core*vec3f(6.964,7.23,11.413)+glow*.711);
    return col;
}

fn silicaCore(p:vec3f,n:vec3f,v:vec3f)->vec3f {
    // At the cut both coordinate systems land on the same scribe marks.
    let world=p.xz*.1;
    let u=world/c.aux[1].y+.5;
    let sub=silicaReticle(u);
    let nv=sat(dot(n,v));
    let rho=reflect(-v,n);
    let distance0=length(p.xz);
    let dep=c.aux[5];
    let bias=sat((sub.b-.197)*3.81);
    let logic=smoothstep(.183,.587,sub.r);
    let fill=clamp(.17+.441*sub.r+.481*sub.a+.264*logic+.159*bias,.0,1.31);
    let wave=dep.y-distance0;
    let edge=max(abs(p.x),abs(p.z));
    let fence=1.-smoothstep(.817,.903,edge);
    let bus=smoothstep(.564,.865,sub.r);
    let highlight=silicaBand(wave,.117)*(.15+.417*bias+.441*logic+.361*bus);
    let glint=silicaBand(wave-.229,.029);
    let film=silicaFilm(nv,327.+58.*(sub.b-.35));
    let tuning=vec3f(.147,.329,.714)*film;
    let deep=vec3f(.0017,.0086,.071)+fill*vec3f(.013,.034,.127);
    let engraved=vec3f(.71,.389,.137)*(.084+.749*(1.-fence))*bus;
    let metallic=vec3f(.013,.037,.103)*smoothstep(.633,.828,sub.a);
    let activeLayer=deep+.024*tuning+engraved+metallic;
    let lateral=silicaBand(edge-.807,.0019);
    var col=activeLayer;
    col+=.081*lateral*vec3f(.813,.594,.336);
    col+=highlight*vec3f(.073,.193,.591)+glint*vec3f(.143,.081,.017);
    let panelX=p.x+.54*p.z+1.673-3.271*c.tick.x;
    let panel=silicaBand(panelX,.317)+.41*silicaBand(panelX+.37,.037);
    col+=microfacetSpec(rho,.166)*(.093+.613*p5(1.-nv));
    col+=panel*vec3f(.127,.163,.223)*(.211+fill);
    col+=vec3f(.027,.051,.081)*silicaBand(rho.x-.131,.047);
    if(dep.z<.99999){
        let s=vec3f(world.x,.0,world.y);
        let q0=vec3f(world.x+3.*c.aux[1].y,.0,world.y);
        let exposure0=silicaWafer(s,q0,n,v,c.aux[1].y);
        let amount=sat(dep.z*1.553-.437*min(1.11,distance0));
        col=mix(exposure0,col,amount);
    }
    return col;
}

// BODY
 if(tag==203.){
    if(n.y>.981 && q.y>-.00016){
        let col=silicaWafer(p,q,n,v,prm.x);
        return GBuffer(vec4f(col,.317),vec4f(n*.5+.5,.108));
    }
    a=vec3f(.368,.432,.551);
    r=.141;
    m=.94;
 }
 if(tag==204.){
    let st=spatial*prm.y;
    let anisotropy=prm.x==1.||prm.x==2.;
    if(anisotropy){
        let side=abs(dot(n,basis[1]));
        let lathe=mix(st.y,length(st.xz),smoothstep(.42,.83,side));
        let axis=select(st.z+st.y*.413+st.x*.049,lathe,prm.x==1.);
        let pitch=798.*axis;
        let grain=tex(vec2f(axis*1.83,(st.x-st.z+st.y*.613)*.081));
        let visible=1.-smoothstep(.183,.87,fwidth(pitch));
        let grind=.519*(grain.r-.5)+.193*(grain.g-.5)+.211*cos(TAU*pitch)*visible;
        let axis0=normalize(st.xz+vec2f(.0000001));
        let tangent=select(basis[2],basis[0]*axis0.x+basis[2]*axis0.y,prm.x==1.);
        let dn=mix(basis[1],tangent,side);
        n=normalize(n+(dn-n*dot(n,dn))*grind*.144);
        a*=max(.43,1.+grind*.467);
        r=clamp(r+.114*grind,.11,.73);
    }else{
        let g=tex((st.xy+st.z*vec2f(.471,-.551))*2.712);
        let g1=tex((st.zy+st.x*vec2f(-.323,.151))*7.39);
        let wear0=select(.017,.097,prm.x==4.||prm.x==5.);
        n=normalize(n+(basis*(vec3f(g.g,g1.g,g1.b)-.5))*wear0);
        r=clamp(r+wear0*(g.r+g1.b-1.),.132,.82);
        a*=max(.43,1.+wear0*3.1*(g.r+g1.r-1.));
        if(prm.x==6.){
            let woven=textile((st.xz+st.y*vec2f(.557,.813))*2.179,8);
            n=normalize(n+vec3f(woven.x,woven.y,woven.x)*.364);
            a*=.83+.919*woven.z;
        }
    }
 }
 if(tag==205.){
    let nv=sat(dot(v,n));
    let phase=silicaFilm(nv,228.+31.*prm.x);
    a*=.513+.861*phase;
    if(prm.x>1.5){
        radiance+=vec3f(5.193,6.507,12.473)*c.aux[1].z;
    }
 }
 if(tag==206.){
    if(prm.x<.5 && n.y>.914){
        let col=silicaCore(p,n,v);
        return GBuffer(vec4f(col,.541),vec4f(n*.5+.5,.191));
    }
    if(prm.x==1.){
        // Recessed address decoder and row buffers between the memory banks.
        let u=q.xz+.5;
        let bank=u*vec2f(2.,4.);
        let block=floor(bank);
        let f=fract(bank);
        let edge=abs(f-.5);
        let cut=1.-smoothstep(.017,.036,min(min(u.x,u.y),min(1.-u.x,1.-u.y)));
        let bus0=silicaBand(edge.x-.484,.019);
        let bus1=silicaBand(edge.y-.474,.032);
        let etch=silicaReticle(u);
        let direction=fract((block.x+block.y)*.5);
        let grid=mix(sin(f.x*TAU*43.),cos(f.y*TAU*28.),direction);
        let facet=select(fwidth(f.x*43.),fwidth(f.y*28.),direction>.25);
        let rows=.493+.313*grid*(1.-smoothstep(.071,.639,facet));
        let base=vec3f(.019,.047,.089);
        let strips=vec3f(.064,.091,.124)*(rows*.716+etch.r+.191*direction);
        a=base+strips*(.41+.217*h2(block+mo.xx));
        a=mix(a,vec3f(.251,.171,.089),.671*max(bus0,bus1));
        a=mix(a,vec3f(.127,.084,.053),cut*.56);
        let patchDensity=smoothstep(.259,.62,etch.r);
        let blueFilm=silicaFilm(sat(dot(v,n)),311.+etch.b*71.);
        let glint=silicaBand(abs(p.x)-1.331+.126*p.z-.24*(c.tick.x-.612),.165);
        let key=vec3f(.041,.077,.131)*glint+.034*blueFilm;
        let bankLight=.167+.711*patchDensity+.46*etch.b+.12*direction;
        let heat=smoothstep(.553,.791,etch.r);
        let channel=vec3f(.067,.041,.016)*(.937*bus0+.737*bus1+.251*cut);
        let tracks=(key*bankLight+heat*vec3f(.197,.076,.031)+channel)*(.97-.53*cut);
        radiance+=tracks*1.147;
        r=.191+.127*etch.b;
        radiance+=vec3f(.077,.147,.283)*silicaBand(length(p.xz)-c.aux[5].y,.117)*(rows+etch.b);
    }
    if(prm.x==2.){
        let t=silicaReticle(.5+q.xz*vec2f(4.,2.));
        a*=.47+1.14*t.r;
        r=.231+.127*t.b;
        n=normalize(n+vec3f(d.x,.0,d.z)*.077);
        radiance+=vec3f(.017,.041,.046)*t.g;
    }
    if(prm.x==3.){
        let sl=tex(p.xz*.473);
        let patchwork=tex(p.xz*1.415+.173);
        a*=.687+.597*sl.g+.36*(patchwork.b-.5);
        n=normalize(n+vec3f(sl.r-.5,.0,patchwork.g-.5)*.064);
        r=.371+.127*(sl.r-.5);
        let keep=max(abs(p.x)*.704,abs(p.z));
        a*=.419+.581*smoothstep(1.48,1.831,keep);
    }
 }
 if(tag==207.){
    let axis0=sat(q.z+.5);
    let d0=mix(mo.x,mo.y,axis0);
    let d1=d0-c.aux[5].y;
    let inlay=silicaBand(abs(q.x)-.411,.114);
    let pulse=silicaBand(d1,.107+.067*mo.w);
    let tail=silicaBand(d1+.241,.047);
    let ramp=smoothstep(.07,.38,-d1);
    let copper=vec3f(1.375,.466,.083);
    a*=mo.w*(.47+.314*ramp+.149*inlay);
    let accent=select(copper,vec3f(.146,.413,1.184),mo.z<.461);
    radiance+=accent*mo.z*(pulse+.451*tail+.041*ramp)*select(1.,.51,prm.x==2.);
 }
 if(tag==208.){
    let depth0=c.aux[5].y;
    let h=length(p.xz);
    let wave=silicaBand(depth0-h,.163);
    let stripe=silicaBand(p.x+p.z*.521+1.638-3.16*c.tick.x,.373);
    let rim=vec3f(1.,.619,.113);
    let bevel=.116+.887*sat(n.y);
    let hot=smoothstep(.061,.244,c.tick.x-.027*mo.y);
    if(prm.x<.5){
        a*=.716+.284*hot;
        let crease=1.-smoothstep(.021,.116,star(q.xy));
        let sheen=silicaBand(q.x+q.y*.619+.466*sin(p.z*17.+c.tick.x*9.),.344);
        let reflection=silicaBand(p.x+p.z*.537+1.67-3.19*c.tick.x,.069);
        let speckle=tex(p.xz*1.713);
        let abrasion=(speckle.r+speckle.g-1.)*.061;
        let amber=vec3f(.893,.386,.034)*(.149+hot*.281+.433*stripe+wave*.436);
        let polish=vec3f(.873,.631,.223)*(.244*sheen+abrasion+.43*crease+.57*reflection);
        let plate=rim*(.111+hot*.437+stripe*.569+wave*.651);
        radiance+=mix(plate,amber+polish,.91)*bevel;
        r=.211+.03*sin(p.x*283.+p.z*167.);
    }else{
        a=vec3f(.031,.028,.022);
        radiance+=rim*.173*wave;
    }
 }
