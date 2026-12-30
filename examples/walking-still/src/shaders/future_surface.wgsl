// City surface shaders. Puddle phases are locked to foot contact, not frames.
// All optical positions below are in metres in the station's rest frame.
fn fsDimple(uv:vec2f,clock:f32)->vec2f{
 let cell=floor(uv);
 let j=h2(cell);
 let u=fract(.93*clock+j*7.496);
 let st=fract(uv)-.28-.44*vec2f(hash(j*5.),hash(j*14.23));
 let rho=length(st);
 let x=rho-.236*sqrt(u);
 return st/max(.003,rho)*sin(143.*x)*exp(-s2(41.*x))*(1.-u)*smoothstep(.0,.11,u);
}
fn fsSteps(road:vec2f)->vec3f{
 let serial=floor(c.aux[0].y);
 var rip=ZERO;
 for(var j=0;j<3;j++){
   let step=serial-f32(j);
   let age=c.aux[0].y-step;
   let offset=road-vec2f(.353-.68*age,.082*cos(PI*step));
   let st=offset*vec2f(.67,1.);
   let rho=length(st);
   let d=rho-.333*sqrt(age);
   let envelope=(1.-smoothstep(.16,2.44,age))*smoothstep(-.033,.099,age);
   let wave=(sin(94.*d)*exp(-s2(16.4*d))+.46*sin(129.*d)*exp(-s2((d+.073)*26.)))*envelope;
   let wet=1.-smoothstep(.073,.131,rho);
   rip+=vec3f(st/max(.011,rho)*wave,wet*(1.-smoothstep(.341,2.67,age)));
 }
 return rip;
}
fn fsStripe(p:vec2f,fuzz:f32)->f32{
 let st=p+vec2f(.027,.047)*fuzz;
 let flank=abs(fract((st.x-.067)/.882)-.5);
 let crosswalk=(1.-smoothstep(.246,.274,flank))*(1.-smoothstep(2.023,2.041,abs(st.y)))
         *smoothstep(.016,.11,st.x)*(1.-smoothstep(15.,15.133,st.x));
 let trough=abs(st.x-7.604);
 let dead=(1.-smoothstep(.091,.11,abs(st.y+3.073)))*(1.-smoothstep(7.316,7.36,trough));
 let left=abs(trough-3.806);
 let dash=(1.-smoothstep(.042,.073,left))*(1.-smoothstep(.18,.19,abs(fract(st.y*.136)-.5)));
 let gold=(1.-smoothstep(.041,.058,abs(trough-.123)));
 return max(crosswalk,max(dead,max(dash,gold)*smoothstep(2.937,3.05,abs(st.y))));
}
// Broad streak of a wet luminaire at the mirror angle. Compare projected
// horizontal and vertical angles independently to mimic water in the grain.
fn fsGlint(st:vec2f,v:vec3f,src:vec3f,blur:f32,n:vec3f)->f32{
 let u=normalize(src-vec3f(st.x,0.,st.y));
 let r=reflect(-v,n);
 let ax=normalize(vec3f(-u.z,.00001,u.x));
 let ay=cross(ax,u);
 let d=r-u;
 let lat=dot(d,ax);
 let vert=dot(d,ay);
 let oz=exp(-s2(vert/(.156+blur*2.7)));
 let edge=exp(-s2(lat/(.019+blur)));
 return edge*oz*smoothstep(.35,.8,dot(u,r))*(.294+.706*exp(-s2(vert/(.048+blur))));
}
fn fsInterior(uv:vec2f,seed:f32,dist:f32)->vec3f{
 let pane=uv+vec2f(.013*sin(uv.y*4.+seed*11.),0.);
 let shade=smoothstep(.0,.04,min(pane.x,1.-pane.x))*smoothstep(.0,.054,min(uv.y,1.-uv.y));
 let blind=.8+.2*sin(46.*uv.x+seed*3.)*smoothstep(.09,.31,abs(uv.x-.5));
 let shelf=1.-smoothstep(.013,.029,abs(uv.y-.688));
 let floor=.25+.75*smoothstep(.02,.52,uv.y);
 let ceiling=smoothstep(.746,.931,uv.y);
 let silhouette=length((uv-vec2f(.23+.53*seed,.372))*vec2f(1.17,.73));
 let sitter=1.-smoothstep(.054,.081,silhouette);
 let shoulders=(1.-smoothstep(.075,.143,abs(uv.x-(.23+.53*seed))))*(1.-smoothstep(.163,.341,uv.y));
 let b=shade*floor*blind*(1.-.52*shelf)*(1.-.81*max(sitter,shoulders)*smoothstep(.17,.43,seed));
 return vec3f(.217,.125,.061)+vec3f(1.,.61,.326)*(b+.94*ceiling);
}
fn fsTower(x:vec2f,st:vec2f,power:f32,seed:f32,dist:f32)->vec3f{
 let room=floor(x);
 let id=h2(room+seed);
 let a=h2(floor(x*vec2f(.341,.953))+seed*4.);
 let q=fract(x);
 let s=abs(q-.5);
 let shade=(1.-smoothstep(.39,.482,s.x))*(1.-smoothstep(.314,.387,s.y));
 let bar=1.-smoothstep(.011,.026,s.x);
 let color=mix(vec3f(.114,.466,.866),vec3f(1.,.41,.106),smoothstep(.417,.53,a));
 let office=step(1.-power,.56*id+.44*a)*(.364+.457*id+.276*a);
 let fade=smoothstep(.21,.41,st.y);
 let lower=1.-smoothstep(3.21,4.58,st.y);
 let furniture=.484+.516*smoothstep(.0,.33,q.y);
 var glow=color*office*shade*(1.-.54*bar)*furniture;
 glow+=vec3f(.217,.316,.436)*.22*shade;
 glow+=vec3f(1.,.586,.248)*lower*shade*fade*.29;
 return glow;
}
// Solar fins, roof louvres and mirrored glass. Smooth out mullions before
// they become sub-pixel. The rows recede at a real 3.18 m storey height.
fn fsPane(uv:vec2f,seed:f32,n:vec3f,v:vec3f,rough:f32)->vec4f{
 let window=floor(uv);
 let loft=floor(uv*vec2f(.199,.861));
 let id=h2(window+seed);
 let hall=h2(loft+seed);
 let live=h2(vec2f(window.y,seed));
 let u=fract(uv);
 let aa=clamp(fwidth(uv),vec2f(.01),vec2f(.58));
 let f=abs(u-.5);
 let span=vec2f(.461,.417);
 let edge=smoothstep(span-.69*aa,span+.69*aa,f);
 let pane=(1.-edge.x)*(1.-edge.y);
 let light=1.-smoothstep(.032,.055+aa.y,abs(u.y-.794));
 let rail=1.-smoothstep(.011,.013+.64*aa.y,abs(u.y-.28));
 let slab=smoothstep(.367,.426,f.y);
 let strip=1.-smoothstep(.0,.034+aa.x,abs(u.x-.027));
 let trim=max(rail*.37,max(.23*strip,.47*slab));
 let shutter=1.-smoothstep(.044,.109,abs(u.y-.87+.55*hall*id));
 let lamps=light*(.27+.73*hall)+.166*shutter;
 let rent=step(.657,.77*hall+.23*live);
 let glowing=rent*(.187+.813*id)*(.338+.671*lamps)*pane;
 let tint=mix(vec3f(1.,.384,.104),vec3f(1.,.923,.794),step(.56,live));
 let reflectSky=reflect(-v,n);
 let above=smoothstep(-.136,.817,reflectSky.y);
 let sun=pow(sat(dot(normalize(reflectSky),c.sun.xyz)),61.);
 let daylight=vec3f(.074,.21,.286)*(.162+.76*above)*(.3+.657*hall);
 let night=tint*glowing*1.173;
 let rib=vec3f(.62,.44,.28)*trim*.22;
 let fres=s2(1.-abs(dot(n,v)));
 let edgeTone=.841+.101*live+.118*id;
 return vec4f(night+daylight*pane+rib+(.13*sun+.022*fres)*c.key.rgb*edgeTone,
              (.54+.46*pane)*(.66+.26*id+.163*live)*(.63+.347*hall));
}
fn fsWake(at:vec2f,craft:vec3f,rough:f32)->f32{
   let st=at-vec2f(craft.x,craft.y+craft.z*(c.eye.w-118.36));
   let downstream=-st.y*sign(craft.z);
   let wake=abs(st.x)-.311*downstream;
   let noise=(rough-.5)*1.276;
   let edge=exp(-s2((wake-.417+noise)/.841));
   let wash=exp(-s2((wake-.883+noise)/(.367+.039*max(.0,downstream))));
   let gate=smoothstep(-1.,4.91,downstream)*(1.-smoothstep(8.7,23.1,downstream));
   let stern=exp(-s2(st.x*.793)-s2((downstream-5.31)*.267));
   return (.41*edge+.673*wash)*gate+.731*stern;
}
fn fsTide(q:vec2f)->vec3f{
 let k=array<vec3f,6>(vec3f(.31,.41,.137),vec3f(-.19,.73,.081),vec3f(.73,.34,.101),
      vec3f(.97,.71,.041),vec3f(1.37,-1.59,.023),vec3f(2.94,1.897,.013));
 var slope=vec2f(.0);
 for(var j=0;j<6;j++){
    let f=k[j];
    let phi=dot(f.xy,q)-sqrt(9.81*length(f.xy))*c.eye.w;
    slope+=cos(phi)*f.xy*f.z;
 }
 return normalize(vec3f(-slope.x,1.,-slope.y));
}
// BODY
 if(tag==354.){
    let cloth=textile(uv*vec2f(2.71,1.41),8);
    let st=(uv-vec2f(.391,.5))*vec2f(1.84,1.);
    let d=length(st);
    let theta=atan2(st.y,st.x);
    let sun=1.-smoothstep(.097,.107,d);
    let ray=1.-smoothstep(.161,.176,d);
    let stroke=smoothstep(.741,.894,cos(16.*theta));
    let trim=1.-smoothstep(.017,.041,min(uv.y,1.-uv.y));
    let border=1.-smoothstep(.003,.013,abs(min(uv.y,1.-uv.y)-.06));
    let ink=max(sun,max(ray*stroke,max(trim,border)));
    let dark=step(.51,a.r)*step(.45,a.g);
    let gold=mix(vec3f(.947,.531,.131),vec3f(.33,.096,.037),dark);
    a=mix(a,gold,ink)*max(.31,1.+cloth.z*.397);
    n=normalize(n+vec3f(cloth.r,cloth.g,.0)*.131);
    radiance+=a*(.11+.31*pow(sat(dot(-v,c.sun.xyz)),2.));
 }
 if(tag>=350.&&tag<=353.){
    let cloth=textile(q.xy*1.673+.783*q.zy,9);
    let sheen=s2(1.-sat(dot(v,n)));
    a*=max(.173,1.+1.14*cloth.z)*(1.-.226*prm.x);
    n=normalize(n+vec3f(cloth.r,.0,cloth.g)*.261);
    r=clamp(r+cloth.a*.091,.163,.761);
    if(prm.x>.5){
        let tilt=q.y+.033*sin(q.x*27.+q.z*17.)+.127*q.z;
        let fold=sin(tilt*97.+.616*cos(tilt*71.));
        ao*=.91+.091*fold;
        n=normalize(n+vec3f(.0,.116*fold,.0));
    }
    if(tag==350.){
        ao*=.47+.53*smoothstep(1.476,1.718,q.y)+.41*(1.-smoothstep(1.236,1.427,q.y));
    }
    if(tag==353.){
        let spots=tex(2.17*q.xz);
        let rain=smoothstep(.66,.83,spots.r);
        n=normalize(n+rain*vec3f(spots.gb-.5,.0)*.46);
        radiance+=a*(.27+.54*sheen);
        r-=.11*rain;
    }
 }
 if(tag==300.){
    let z=-sign(ob.m[3].z)*42.*smoothstep(105.12,107.18,c.eye.w);
    let st=p.xz+vec2f(c.aux[5].x,z);
    let far=smoothstep(8.,49.,length(p-c.eye.xyz));
    let asphalt=textile(st*.472,11);
    let track=textile(st*2.417,11);
    let cinder=textile(st*.916,2);
    let coarse=tex(st*.208+vec2f(.645,.863));
    let flecks=tex(st*4.167);
    let rut=tex(st*vec2f(.557,.088));
    let chip=tex(st*.884);
    let bit=asphalt.b*.46+track.b*.24+cinder.b*.18+.12*(flecks.g-.5);
    let water=smoothstep(.394,.654,coarse.r*.48+rut.b*.26+chip.g*.174+.147*flecks.g-.296*bit);
    let mark=fsStripe(st,bit*2.+flecks.r-.5)*(1.-smoothstep(.047,.231,-bit-.061*flecks.b));
    let splash=fsSteps(p.xz);
    let drop=fsDimple(st*1.179,c.eye.w*1.283)+.76*fsDimple(st*2.943,c.eye.w*2.08);
    let tram=(1.-smoothstep(.031,.043,abs(abs(st.y+23.76)-.786)));
    let puddle=exp(-s2(1.43*(st.x-.483))-s2(st.y*2.9));
    let fill=sat(.076+.861*water+.237*splash.z+.784*puddle);
    let cracks=1.-smoothstep(.002,.021,coarse.a+.043*bit);
    a=mix(vec3f(.049,.053,.062),vec3f(.564,.594,.582),mark);
    a*=max(.13,1.+2.73*bit+.265*(chip.g-.5))*(1.-.47*cracks)*(1.-.37*fill);
    let bumps=(asphalt.xy+track.xy*.53+cinder.xy*.124)*mix(.867,.031,fill);
    let wave=(rut.bg-.5)*.032+drop*.036+splash.xy*.163;
    let perturb=(bumps+wave)*(1.-.817*far);
    n=normalize(vec3f(perturb.x,1.,perturb.y));
    m=.217+.287*fill+.36*tram;
    r=clamp(.431-.337*fill+.216*bit+.056*mark,.106,.639);
    let reflected=normalize(vec3f(perturb.x*.241,1.,perturb.y*.24));
    let blur=.019+.084*r+.081*bit;
    let lamp1=fsGlint(st,v,vec3f(1.037,.622,-3.73),blur,reflected)
             +fsGlint(st,v,vec3f(2.341,.622,-3.73),blur,reflected);
    let lamp2=fsGlint(st,v,vec3f(5.186,.622,-4.43),blur,reflected)
             +fsGlint(st,v,vec3f(6.488,.622,-4.43),blur,reflected);
    let arc=fsGlint(st,v,vec3f(15.27,3.56,-2.36),blur*1.37,reflected);
    let blue=fsGlint(st,v,vec3f(-1.17,6.42,-7.21),blur*2.86,reflected);
    let gold=fsGlint(st,v,vec3f(16.33,4.36,-6.11),blur*2.23,reflected);
    let wet=.183+.817*fill;
    let mirror=vec3f(.577,.862,1.)*lamp1+vec3f(1.,.586,.21)*lamp2;
    let delta0=abs(st-vec2f(1.69,-5.95));
    let delta1=abs(st-vec2f(5.837,-6.62));
    let chassis=min(length(delta0*vec2f(.94,.479)),length(delta1*vec2f(.94,.479)));
    let cars=smoothstep(.832,1.483,chassis);
    radiance+=wet*cars*(mirror*3.243+vec3f(.933,.067,.039)*arc
           +vec3f(.116,.616,.827)*blue+vec3f(.773,.361,.131)*gold);
    ao*=.136+.864*cars;
    ao*=1.-.632*splash.z;
    let dt=c.eye.w-90.8;
    let a0=st-vec2f(8.19-1.293*dt,-1.37);
    let a1=st-vec2f(10.74-1.148*dt,-1.719);
    let crowd=min(length(a0*vec2f(1.7,3.8)),length(a1*vec2f(1.7,3.8)));
    ao*=.264+.736*smoothstep(.0,1.26,crowd);
 }
 if(tag==301.){
    let z=-sign(ob.m[3].z)*42.*smoothstep(105.12,107.18,c.eye.w);
    let st=(p.xz+vec2f(c.aux[5].x,z))*vec2f(1.437,1.92);
    let g=fract(st+vec2f(.5*floor(st.y),.0));
    let q=min(g,1.-g);
    let groove=1.-smoothstep(.008,.025,min(q.x,q.y));
    let tile=textile(st*.381,2);
    let grain=textile(st*1.487,1);
    let seed=h2(floor(st));
    a*=max(.14,.83+.27*seed+tile.b*1.61+grain.b*.411)*(1.-.74*groove);
    n=normalize(n+vec3f(tile.r,.0,tile.g)*.479+vec3f(grain.r,.0,grain.g)*.391);
    r=.314+groove*.319+tile.w*.173;
    m=.173;
 }
 if(tag==302.||tag==303.){
    let g=survey(spatial*.574,n,basis,select(1,4,tag==303.));
    n=normalize(n+g.d*select(.371,.177,tag==303.));
    a*=max(.116,1.+g.z*1.327);
    let level=1.-smoothstep(.27,2.893,p.y);
    a*=1.-.33*level;
    r=clamp(r-.143*level+.21*g.g,.163,.816);
 }
 if(tag==304.||tag==305.){
    let f=reflect(-v,n);
    let above=smoothstep(-.15,.42,f.y);
    let st=q.xy+.29*q.z;
    let droplets=tex(st*3.707+.117*q.xz);
    let wet=smoothstep(.692,.778,droplets.r);
    let rib=textureSampleLevel(field,smoothRep,vec2f(f.x*1.8-f.z,1.4*f.y),2.);
    let side=abs(f.x);
    let strip=1.-smoothstep(.0,.173,abs(f.y-.154));
    let sign=1.-smoothstep(.0,.181,abs(f.x+f.z*.237));
    radiance+=(vec3f(.21,.489,.677)*(above*(.02+.31*rib.r)+.213*strip)
              +vec3f(.94,.317,.113)*sign*(.063+.713*rib.g)*above)
              *(.247+.753*smoothstep(.14,.76,m));
    n=normalize(n+wet*vec3f(droplets.g-.5,.0,droplets.b-.5)*.547);
    r=max(.123,r-.061*wet);
    if(tag==305.){
        let divider=1.-smoothstep(.208,.278,abs(q.x-.317));
        let crown=(1.-smoothstep(.121,.173,length((q.xy-vec2f(.336,1.134))*vec2f(1.,.83))));
        let person=max(crown,divider*(1.-smoothstep(.951,1.107,q.y)));
        let cockpit=(1.-person*.86)*smoothstep(.812,.967,q.y);
        radiance+=cockpit*vec3f(.124,.063,.029)*(.16+.886*rib.b);
    }
 }
 if(tag==307.){
    emission*=.74+.33*sat(dot(n,v));
 }
 if(tag==308.||tag==309.){
    let tram=f32(abs(ob.m[3].z+23.76)<.01);
    let id=h2(floor((ob.m[3].xz+vec2f(c.aux[5].x-6.721*(c.eye.w-92.7)*tram,ob.m[3].y))*3.664));
    let room=fsInterior(uv,id,length(c.eye.xyz-p));
    if(tag==308.){
       a*=room;
    }else{
       let slat=.862+.138*sin(uv.y*176.);
       a*=mix(vec3f(.172),room,smoothstep(.0,1.2,prm.x))*slat;
       m+=.137;
    }
 }
 if(tag==310.){
    let front=abs(n.z)>abs(n.x);
    let st=vec2f(select(p.z,p.x+c.aux[5].x,front),p.y);
    let office=fsTower(st*vec2f(.59,.273),st,prm.x,prm.y,length(p-c.eye.xyz));
    let face=1.-abs(n.y);
    radiance+=office*face;
    a*=.631+.264*tex(st*.087).r;
 }
 if(tag==311.){
    let st=p.xz+vec2f(c.aux[5].x,.0);
    let seam=tex(st*vec2f(.141,.223)+.094*detail.rg);
    let stain=textile(st*.137,12);
    let rim=sat(dot(n,normalize(vec3f(.161,.477,.831))));
    let dusk=smoothstep(99.14,103.67,c.eye.w);
    if(prm.x<2.5){
        let verge=smoothstep(.02,.77,n.y);
        let ridgeRock=rock(q*.43,n,3);
        n=normalize(n+.371*ridgeRock.d);
        a*=max(.173,.916+1.692*stain.b+1.34*ridgeRock.z+.86*(seam.b-.5));
        let umber=vec3f(.139,.061,.021)*(.23+.79*rim)*(.66+seam.r);
        let air=vec3f(.193,.137,.144)*prm.x*(.52+.37*seam.g);
        let foot=1.-smoothstep(.241,3.719,q.y);
        radiance+=dusk*(air+umber*(.28+verge)+foot*vec3f(.107,.073,.064));
    }
    if(prm.x==3.){
        let tip=smoothstep(.216,1.,q.y);
        let sunbelt=smoothstep(2.1,5.7,p.y);
        let rimLight=vec3f(.429,.177,.056)*(.047+tip*rim)*(.147+.71*sunbelt);
        let dawnHaze=1.-smoothstep(.0,4.31,p.y);
        let slope=smoothstep(56.,71.,st.x);
        radiance+=dusk*(rimLight+(.031+(.026+.171*dawnHaze)*slope)*vec3f(.81,.573,.546));
    }
    if(prm.x>=4.&&prm.x<=5.){emission*=.25+.75*dusk;}
 }
 if(tag==312.||tag==313.){
    let k=select(.497,.176,tag==313.);
    let rim=1.-sat(dot(n,v));
    let light=mix(vec3f(.317,.73,1.),vec3f(1.,.51,.19),smoothstep(2.4,5.1,c.aux[5].x));
    let bright=k*(.111+1.43*pow(rim,2.1));
    radiance+=light*bright;
    ao*=.89;
 }
 if(tag==320.||tag==321.||tag==328.){
    let press=survey(spatial*.746,n,basis,5);
    let enamel=tag==321.;
    let oxide=survey(spatial*2.347,n,basis,select(4,14,enamel));
    let body=select(.363,.222,enamel);
    let grain=(press.z*.683+oxide.z*.317)*body;
    a*=max(.13,1.+grain*3.13);
    n=normalize(n+(press.d*.61+oxide.d*.23)*body);
    r=clamp(r+.044*press.g+.041*oxide.g,.117,.863);
    let seam=1.-smoothstep(.0,.017,abs(fract(spatial.y*.467)-.5));
    let long=max(abs(spatial.x),abs(spatial.z));
    let line=1.-smoothstep(.003,.021,abs(fract(long*.167+.173)-.5));
    let grainBond=smoothstep(.86,4.,long+.61*abs(spatial.y));
    let cut=max(seam,line)*grainBond;
    ao*=1.-.56*cut;
    let deep=1.-smoothstep(-52.,8.,p.y);
    a=mix(a,a*vec3f(.27,.44,.53),.73*deep);
    if(tag==328.){
        let ray=reflect(-v,n);
        radiance+=vec3f(.123,.254,.293)*smoothstep(-.123,.351,ray.y);
    }
 }
 if(tag==322.||tag==323.){
    let far=tag==323.;
    let unitX=length(ob.m[0].xyz);
    let unitY=length(ob.m[1].xyz);
    let unitZ=length(ob.m[2].xyz);
    let count=round(PI*(unitX+unitZ)/1.723);
    let rows=select(vec2f(max(5.,count),unitY*.317),mo.xy,mo.x>1.);
    let st=select(uv*rows,
                  uv*vec2f(select(unitX,unitZ,abs(n.x)>.47)*.621,unitY*.317),far);
    let seed=ob.m[3].z*.971+ob.m[3].y*.193;
    let pane=fsPane(st,seed,n,v,r);
    let cutoff=smoothstep(-54.,4.7,p.y);
    let foot=(1.-cutoff)*vec3f(.012,.036,.055);
    radiance+=pane.rgb*(.43+.56*cutoff)+foot;
    let live=h2(floor(st)+seed);
    a*=pane.w*(.61+.39*cutoff);
    m=select(.837,.46,far);
    n=normalize(n+vec3f(.019*(live-.5),.016*(live-.3),-.01*(live-.6)));
    r=select(.159,.321,far)+.033*live;
    ao*=.56+.44*cutoff;
 }
 if(tag==324.){
    let ivy=textile(spatial.xz+spatial.y*.51,12);
    a*=max(.116,1.+ivy.b*2.3);
    n=normalize(n+vec3f(ivy.g,ivy.b,ivy.r)*.481);
    radiance+=vec3f(.016,.043,.018);
 }
 if(tag==325.){
    let st=q.xz;
    let swell=fsTide(st);
    let small=textile(st*.246+vec2f(.0,.111)*c.eye.w,12);
    let grain=textile(st*.569+vec2f(.061,.084)*c.eye.w,1);
    let rays=tex(st*.012+small.xy*.027);
    let breakage=tex(st*.043+small.xy*.047);
    let ripple=small.xy*.246+grain.xy*.169;
    n=normalize(swell+vec3f(ripple.x,.0,ripple.y));
    let f=reflect(-v,n);
    let rough=.561*breakage.r+.248*rays.g+.191*rays.b;
    let crest=smoothstep(.571,.734,rough);
    let wake=1.-smoothstep(.014,.071,abs(breakage.a+.083*small.b));
    let sun=pow(sat(dot(normalize(f),c.sun.xyz)),167.);
    let river=exp(-s2((st.x-19.+4.*sin(.057*st.y))*.044));
    let tint=vec3f(.013,.18,.227)*(.671+.741*river);
    a=tint*(.48+.92*rough);
    m=.321;
    r=.16+.093*small.z;
    radiance+=tint*.317+vec3f(.42,.678,.619)*wake*(.023+.113*crest)
               +c.key.rgb*sun*.917;
    if(c.eye.w>108.){
        let churn=fsWake(st,vec3f(18.91,-98.37,5.67),rough)
                 +fsWake(st,vec3f(29.67,-116.21,3.86),rough)
                 +fsWake(st,vec3f(11.71,-89.13,-3.41),rough);
        radiance+=vec3f(.529,.873,.891)*churn*(.491+.831*rough);
    }
 }
 if(tag==326.){
    let turf=survey(spatial*.217,n,basis,12);
    let grain=survey(spatial*1.126,n,basis,1);
    let dapple=tex(q.xz*.63+.51*turf.d.xz);
    n=normalize(n+turf.d*.38+grain.d*.614);
    a*=max(.17,1.+turf.z*1.41+grain.z*1.31);
    a=mix(a,a*vec3f(.26,.497,.267),smoothstep(.33,.56,dapple.g));
    ao*=.42+.54*smoothstep(-.217,.1,turf.z);
    r=.77;
 }
 if(tag==327.){
    let seed=h2(vec2f(ob.m[3].x+c.aux[1].x,ob.m[3].z));
    a*=.52+.71*seed;
    let tip=smoothstep(.18,1.,q.y);
    a=mix(a*vec3f(.417,.36,.19),a,tip);
    let shine=pow(sat(dot(-v,c.sun.xyz)),3.);
    radiance+=a*(.21+1.23*shine)*tip;
 }
 if(tag==329.){
    let st=p.xz+vec2f(c.aux[1].x,.0);
    let ceramic=textile(st*.314,0);
    let haze=textile(st*2.381,5);
    let cut=1.-smoothstep(.002,.011,abs(fract(st.x*1.4493)-.103));
    n=normalize(n+vec3f(ceramic.r+haze.r*.47,.0,ceramic.g+haze.g*.47)*.147);
    a*=max(.26,1.+.417*ceramic.b+.284*haze.b);
    ao*=1.-.41*cut;
    ao*=.75+.25*smoothstep(.0,.181,abs(abs(st.y)-1.21));
    r=clamp(.318+.084*haze.a+.113*ceramic.w,.163,.561);
 }
 if(tag==332.){
    emission*=.849+.119*sin(c.eye.w*3.41+q.y*2.01);
 }
 if(tag==333.){
    let f=abs(p.x-.771);
    let heat=exp(-s2(f*2.41));
    let pulse=.5+.5*cos(24.61*c.eye.w-5.31*p.x);
    emission*=.517+heat*(1.71+2.791*pulse)+.076*pulse;
    radiance+=vec3f(.143,.376,.639)*heat;
 }
 if(tag==334.||tag==335.){
    let steel=survey(spatial*2.41,n,basis,5);
    let iron=survey(spatial*4.631,n,basis,4);
    let weave=tag==335.;
    let st=q.xz*vec2f(67.31,73.43);
    let dark=(.5+.5*cos(st.x+st.y))*(.5+.5*cos(st.x-st.y));
    let inner=1.-smoothstep(.005,.011,abs(abs(q.x)-.303));
    let strip=smoothstep(.061,.134,abs(q.z));
    a*=max(.163,1.+steel.z*.573+iron.z*.287);
    n=normalize(n+steel.d*.149+iron.d*.058);
    r=clamp(r+steel.g*.124+iron.g*.071,.136,.611);
    if(weave){
        a*=.664+.393*dark;
        r+=.083*dark;
    }else{
        a*=1.-.411*inner*strip;
        let edge=1.-smoothstep(.001,.003,abs(abs(q.x)-.281));
        let glow=exp(-s2((p.x-.747)*2.87));
        radiance+=vec3f(.116,.472,.631)*glow*(.113+edge);
    }
 }
 if(tag==337.){
    emission*=.541+1.671*mo.w;
 }
 if(tag==338.||tag==339.){
    // Axial scuffing and circumferential turning marks on the bronze.
    // The optical seam lights in both directions as the palm passes.
    let theta=atan2(q.z+.447,q.y-.93);
    let st=vec2f(q.x,.021*theta);
    let press=textile(st*vec2f(2.813,24.7),5);
    let rub=textile(st*vec2f(37.31,7.91),4);
    let polish=tex(st*vec2f(1.43,19.936));
    let h=length((p-c.palmL.xyz)*vec3f(.683,1.,1.));
    let palm=1.-smoothstep(.027,.084,h);
    let azimuth=vec3f(.0,-sin(theta),cos(theta));
    let e=exp(-s2((h-.119)*18.))*smoothstep(120.9,121.43,c.eye.w)
            *(1.-smoothstep(122.49,123.1,c.eye.w));
    if(tag==338.){
        let grooves=.5+.5*cos(q.x*4381.+press.b*4.);
        let cut=grooves*(1.-smoothstep(.00041,.00129,fwidth(q.x)));
        a*=max(.173,.896+1.63*press.z+.47*rub.z+.141*polish.g+.049*cut);
        n=normalize(n+azimuth*(.236*press.g+.116*rub.g)
                     +vec3f(.212*rub.r+.087*press.r,.0,.0));
        r=clamp(r+.112*(polish.r-.5)+.113*press.a+.061*rub.a-.027*cut,.127,.483);
        let f=reflect(-v,n);
        let cool=exp(-s2((f.y-.27)*12.));
        let hot=exp(-s2((f.y-.691)*14.));
        let rim=vec3f(.26,.497,.61)*cool+vec3f(.97,.413,.086)*hot;
        radiance+=rim*(.596+prm.x*.377)+vec3f(.079,.234,.33)*e;
    }else{
        emission*=.57+3.46*e;
    }
    ao*=1.-.841*palm;
 }
 if(tag==340.){
    let phase=length(p-c.lamps[6].xyz);
    let shock=exp(-s2(phase*.029));
    let crest=exp(-s2(phase*.067));
    let pulse=.5+.5*cos(.3*p.y-2.27*c.eye.w);
    let activated=smoothstep(129.4,130.3,c.eye.w);
    emission*=.146+.063*pulse+activated*(.031+1.316*shock+3.161*crest);
    radiance+=vec3f(.161,.546,.674)*crest*activated;
 }
 if(tag==341.||tag==342.){
    let sheet=survey(spatial*.391,n,basis,5);
    a*=max(.07,1.+sheet.z*1.07);
    let near=length(p-c.lamps[6].xyz);
    let charge=exp(-s2(near*.051))*smoothstep(129.4,130.3,c.eye.w);
    radiance+=vec3f(.816,.554,.207)*charge;
    n=normalize(n+sheet.d*.217);
    if(tag==342.){
       let st=spatial.xy*vec2f(.417,.676);
       let trace=1.-smoothstep(.0,.071,min(abs(fract(st.x)-.5),abs(fract(st.y)-.5)));
       a*=.37+trace*.617;
       let f=reflect(-v,n);
       let rim=pow(sat(dot(normalize(f),c.sun.xyz)),86.);
       radiance+=vec3f(.076,.097,.213)*trace+c.key.rgb*rim*.337;
       r=.19;
    }
 }
 if(tag==451.){radiance+=a*vec3f(.379,.236,.064)*sat(dot(-v,sun));}
 // Engraved bronze around a luminous enamel field. Concentric arcs
 // separate into real strips as the shutter winds up into the lintel.
 if(tag==357.){
    let h=3.29*smoothstep(125.41,126.49,c.eye.w)-5.3*(1.-smoothstep(124.37,125.26,c.eye.w));
    let delta=vec2f(p.x+c.aux[5].z,p.y-h-1.42);
    let extent=length(delta);
    let cut=1.-smoothstep(.006,.011,abs(extent-1.284));
    let trim=1.-smoothstep(.013,.018,abs(extent-1.217));
    let stripe=max(cut,trim);
    let frost=tex(delta*.311);
    let core=exp(-.471*extent*extent);
    a=mix(a,vec3f(.673,.41,.136),stripe);
    m=mix(m,.763,stripe);
    radiance+=vec3f(.407,.736,.831)*(.133+.397*core)*(.89+.41*frost.r)*(1.-stripe)
              +vec3f(1.,.51,.19)*(.873*cut+.17*trim);
 }
