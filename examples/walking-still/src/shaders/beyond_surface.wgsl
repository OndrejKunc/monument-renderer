// A soft impression of toe, heel and five individual digits in the tidal
// band. The impression stays at rest in shore space after the foot rises.
fn castPrint(delta:vec2f,side:f32,pressure:f32)->f32{
 let x=delta.x;
 let y=delta.y*side-.076*x;
 let heel=length(vec2f((x-.009)*22.13,y*27.47));
 let arch=length(vec2f((x-.077)*13.66,(y-.014)*36.46));
 let outer=length(vec2f((x-.136)*19.51,(y+.003)*19.41));
 let inside=length(vec2f((x-.069)*21.7,(y+.051)*16.91));
 var radius=max(1.04-inside,min(min(heel,arch),outer));
 for(var j=0;j<5;j++){
   let k=f32(j);
   let pos=vec2f(.199-.0019*k*k,-.036+.021*k);
   let size=vec2f(.021,.014)*(.993-.114*k);
   let toe=length((vec2f(x,y)-pos)/size);
   radius=min(radius,toe);
 }
 let weight=smoothstep(.04,.31,pressure-.63*sat(x/.213));
 return weight*(1.-smoothstep(.691,1.116,radius));
}
fn tidalTrace(uv:vec2f)->f32{
 if(uv.x>.79 || uv.x< -6. || uv.y< -1.121 || uv.y>.253 || c.eye.w<194.42){return .0;}
 let marks=array<f32,8>(c.soleR.w,c.soleL.w,c.heelR.w,c.heelL.w,
                         c.companionR.w,c.companionL.w,c.palmR.w,c.palmL.w);
 let st=uv+vec2f(c.aux[1].x,.0);
 let second=uv.y<-.331;
 var w=.0;
 let first=select(0,4,second);
 let sole=select(1.,.913,second);
 for(var i=first;i<first+4;i++){
    let word=bitcast<u32>(marks[i]);
    let pressure=f32((word>>24u)&31u)/31.;
    let side=select(1.,-1.,(word&8388608u)!=0u);
    let anchor=vec2f(f32(word&8191u),f32((word>>13u)&1023u))/512.-vec2f(.0,1.25);
    let x=fract((st.x-anchor.x)/16.+.5)*16.-8.;
    let d=vec2f(x,st.y-anchor.y)/sole;
    if(pressure>.0 && abs(d.y)<.091 && d.x<.241 && d.x>-.047){
       w=max(w,castPrint(d,side,pressure));
    }
 }
 // The distant end of the trail is already on the regular part of each
 // stride. Keep it in shot during the high turn above the two walkers.
 if(uv.x< -1.94){
    let beat=c.aux[0].y;
    let offset=select(.303,-.316,second);
    let k=floor(beat+(uv.x-offset-.073)/.68+.5);
    let start=select(366.,400.,second);
    if(k>=start){
       let side=select(1.,-1.,fract(k*.5)>.01);
       let lane=select(.0,-.781,second);
       let d=(uv-vec2f(offset+.68*(k-beat),lane+.065*side))/sole;
       let distal=castPrint(d,side,1.);
       w=mix(w,distal,1.-smoothstep(-2.141,-1.94,uv.x));
    }
 }
 return w*smoothstep(-6.,-3.1,uv.x);
}
// BODY
 if(tag>=481. && tag<=483.){
    let dt=c.eye.w-157.719;
    let live=smoothstep(-3.1,-.317,dt)*(1.-smoothstep(.451,2.1,dt));
    let spark=exp(-s2(dt*4.63));
    let g=p-vec3f(.378+.68*(296.083-c.aux[0].y),1.091,.0);
    let angle=atan2(g.z,g.y);
    let glint=pow(.5+.5*cos(angle*8.+dt*4.8),6.);
    let grain=tex(.311*vec2f(g.x+.38*g.z,g.y-.77*g.z));
    let scuff=tex(vec2f(g.y+g.z,g.x-g.z)*vec2f(11.,137.));
    r=mix(r,clamp(.19+.38*scuff.r,.153,.617),.45);
    emission*=.018+live*(.617+.77*glint+spark);
    let sky=vec3f(.061,.191,.286)*(1.09+.73*n.y);
    let inner=vec3f(.131,.619,.957);
    let streak=pow(sat(dot(reflect(-v,n),normalize(vec3f(-.56,.31,.674)))),12.);
    radiance+=a*(.113+grain.r)*sky+streak*vec3f(1.81,1.43,.611);
    radiance+=(.014+live)*inner*(.115+.391*glint+1.93*spark)*
        (.61+.76*scuff.b)*sat(dot(n,-normalize(g)));
 }
 if(tag==468.){
    let t=c.eye.w;
    let id=prm.x;
    let slip=smoothstep(prm.y-.41,prm.y,t);
    let tip=uv.x-slip;
    if(tip<0.){discard;}
    let front=exp(-134.*tip)+.47*exp(-21.*tip);
    let glint=pow(.5+.5*cos(14.364*uv.x-17.21*t+75.*id),16.);
    let tint=vec3f(2.97,1.27,.291);
    radiance=tint*(.067+front*10.18+glint*2.35+.13*id);
    a*=.061;
 }
 if(c.fx.w==46. && tag>=100. && tag<190. && prm.z==-91. && c.eye.w<214.15){
    // At first only the right fingers break the surface. The action radiates
    // back along the body like the incised bands in the coastal headland.
    let t=c.eye.w;
    let st=q.zy+.73*q.x;
    let grit=tex(st*14.37);
    let flow=tex(st*1.6);
    let radius=length((p-c.palmR.xyz)*vec3f(.77,.951,1.));
    let path=.94*radius+.063*q.y+.033*(grit.b-.51)+.061*(flow.r-.51);
    let beat=.062+1.16*(t-212.41);
    let d=beat-path;
    let gold=vec3f(2.07,.931,.331);
    let ice=vec3f(.276,1.37,2.117);
    if(d<-.006){
        // The airborne iris traces the complete volume before the first
        // solid arm, so there is never a disembodied sleeve in the sand.
        let forming=smoothstep(212.293,212.733,t);
        let rim=pow(1.-sat(dot(v,n)),2.84);
        let coil=fract(98.*p.y+11.67*radius+.13*grit.b-2.27*t);
        let line=pow(1.-abs(coil*2.-1.),3.);
        let thread=fract(31.*p.z+46.31*p.x+1.63*flow.g);
        let net=pow(1.-abs(thread*2.-1.),11.);
        let draw=.074+.531*rim+.831*line+.441*net+.37*exp(8.*d);
        if(forming*draw<.285){discard;}
        let silk=mix(vec3f(.061,.551,1.317),gold,.47*net);
        let tone=silk*(.17+.689*rim+line*.537)+vec3f(.071,.11,.231);
        return GBuffer(vec4f(tone,.041),vec4f(n*.5+.5,.414));
    }
    let wake=exp(-19.*abs(d));
    let line=vec3f(.63,.891,1.13)*(.67+grit.r);
    let impression=exp(-2.71*max(.0,d))*sat(.14+.76*grit.b);
    let gleam=pow(sat(dot(n,v)),.46);
    let sheen=mix(gold,ice,.29+.57*flow.r);
    let band=pow(.5+.5*cos(177.*p.y+11.31*t+.66*flow.g),9.);
    radiance+=sheen*(1.34*wake+(.113+.143*band)*impression)*(.714+.54*gleam)+.049*line*impression;
 }
 if(tag==451.){
    radiance+=a*vec3f(.379,.236,.064)*sat(dot(-v,sun));
 }
 if(tag==452.){
   let stone=vec3f(p.x+c.aux[1].x,q.y*length(ob.m[1].xyz),p.z);
   let c1=rock(stone*.731,n,13);
   let c2=rock(3.21*stone,n,0);
   let stain=tex(stone.xz*.161+stone.y*vec2f(.013,.077));
   let band=tex(stone.zy*vec2f(.13,1.41)+stone.x*.143+.131*stain.gr);
   let high=smoothstep(-.36,-.09,p.y+.13*(band.r-.5));
   let vein=abs(fract(stone.y*1.843+.461*stain.g+.13*band.b+.343*c1.z)-.5);
   let joint=1.-smoothstep(.007,.039,vein);
   let lichen=smoothstep(.57,.913,stain.r+.31*c2.z+.243*n.y);
   a*=max(.093,.946+2.7*c1.z+1.43*c2.z+1.23*(band.r-.5));
   a=mix(a*vec3f(.217,.43,.647),a,high)*(.671+.51*stain.g-.247*joint);
   a=mix(a,a*vec3f(1.71,1.413,.694),lichen);
   n=normalize(n+c1.d*.474+c2.d*.241);
   r=clamp(.116+.545*high+.21*c1.g,.112,.87);
   ao*=.694+.306*high;
 }
 if((tag==452. || (tag==411. && prm.x>.5)) && p.z<-.73){
   // A narrow bright collar climbs the windward faces of the same rocks
   // that refract the wave. Carry a darker stain up to the spray line.
   let st=vec2f(p.x+c.aux[1].x,p.z);
   let bore=swBore(st,c.eye.w-191.);
   let dt=max(.0,194.64-c.eye.w);
   let down=.16*dt*dt+.0107*pow(dt,9.);
   let stone=vec3f(st.x,p.y+down,st.y);
   let flow=tex(stone.xz*.431+stone.y*vec2f(-.153,.67));
   let wash=tex(stone.xz*.817+stone.y*vec2f(.371,1.56)-.033*c.eye.w);
   let spray=stone.y+.158-.551*swSetup(st.y)+.31*(flow.r-.5)+.113*(wash.b-.5);
   let lee=smoothstep(.0,.68,-n.z);
   let gap=stone.y-bore.x+.059*(flow.g-.5)+.094*(wash.r-.5);
   let collar=.096+.157*lee*sat(bore.y+.37*bore.z);
   let zone=1.-smoothstep(-1.41,-.73,p.z);
   let lift=(1.-smoothstep(.007,collar,gap))*zone;
   let damp=(1.-smoothstep(-.097,.157,spray))*zone;
   let salt=(1.-smoothstep(.0,.047,abs(spray-.057)))*zone;
   let bleached=mix(vec3f(.139,.201,.237),vec3f(.716,.83,.816),wash.r);
   let froth=smoothstep(.14,.57,wash.b+.29*(wash.g-.5)-.38*wash.a);
   a=mix(a,a*vec3f(.287,.492,.591),damp);
   a+=.093*salt*wash.r*vec3f(.674,.61,.41);
   let patina=tex((stone.xy+vec2f(.71,-.19)*stone.z)*vec2f(.193,.814));
   let rack=smoothstep(.43,.827,patina.r+.43*(flow.r-.5));
   let grain=pow(sat(.69*wash.g+.41*patina.b),2.);
   a*=1.+zone*(.51*rack-.16);
   a=mix(a,bleached,lift*froth);
   r=mix(r,.147+.13*flow.g,damp*(1.-lift*froth));
   m=mix(m,.146,damp);
   let fres=pow(1.-sat(dot(v,n)),2.);
   radiance+=damp*(.017+.17*fres+.087*grain)*c.sky.rgb;
   radiance+=(.133+.411*froth)*lift*bleached;
 }
 if(tag==410. && prm.y>.5){
   let st=vec2f(p.x+c.aux[1].x,p.z);
   let stone=wsTissue(st*.39,.3);
   let ripple=wsTissue(st*vec2f(.24,.86),.27).b;
   let shell=wsTissue(st*vec2f(2.27,3.8),.54);
   let wave=sin(187.*st.y+11.*ripple+3.*sin(4.31*st.x));
   let shore=1.-smoothstep(-2.01,-.33,st.y+.194*(ripple-.5));
   let wet=.27+.41*smoothstep(.328,.77,stone.r)+.31*shore;
   // Ebb leaves a mirror-thin sheet, stranded pools and two interrupted
   // rows of bubbles farther up the bank. All marks are in island space.
   let bore=swBore(st,c.eye.w-191.);
   let streams=tex(st*vec2f(.713,.124)+.041*stone.gb);
   let stream=(streams.r-.5)+.37*(streams.g-.5);
   let gate=1.-smoothstep(-1.43,-.93,st.y);
   let wash=(q.y-bore.x)*1.38+.06*stream+.038*(stone.b-.5)+.029*(shell.r-.5);
   let swash=(1.-smoothstep(.0,.087,wash))*gate;
   let ebb=.5-.5*bore.z;
   let flood=q.y+.109+.041*(stone.r-.5)+.021*stream;
   let pools=smoothstep(.41,.72,streams.r+.32*stone.g);
   let soak=(1.-smoothstep(-.017,.093,flood))*gate;
   let film=max(swash,soak*(.57+.36*pools));
   let fizz=tex(st*1.471+streams.rb*.061);
   let air=smoothstep(.14,.63,fizz.b+.16*fizz.g-.43*fizz.a+.143*stream);
   let droplet=1.-smoothstep(.07,.53,fizz.a);
   let curl=exp(-92.*abs(wash-.039-.043*stream));
   let fall=exp(-71.*abs(wash-.105-.061*stream));
   let ridges=exp(-117.*abs(flood))+.46*exp(-151.*abs(flood-.039));
   let suds=(.64*swash+.71*curl+.39*fall*ebb)*(.23+.91*air+.31*droplet);
   let flecks=sat(suds+.29*ridges*mix(air,droplet,.33))*gate;
   let grainShift=.0091*(shell.rg-.5)+.0047*(stone.bg-.5);
   let impression=tidalTrace(p.xz+grainShift);
   let edge=4.*impression*(1.-impression);
   let printHeight=.0029*impression-.00061*edge;
   let dx=dpdx(st);
   let dy=dpdy(st);
   let gradient=dpdx(printHeight)*vec2f(dy.y,-dy.x)+dpdy(printHeight)*vec2f(-dx.y,dx.x);
   let jac=dx.x*dy.y-dx.y*dy.x;
   let slope=clamp(gradient*sign(jac)/max(.0000001,abs(jac)),vec2f(-.37),vec2f(.37));
   let grain=rock(q*8.13,n,11);
   let speck=1.-smoothstep(.026,.067,abs(shell.b-.843));
   a=vec3f(.411,.261,.146)*max(.31,1.15+.917*grain.z+.34*(stone.r-.5)+.28*(shell.g-.5)+.041*wave);
   a=mix(a,a*vec3f(.487,.429,.534),wet);
   a*=1.-film*.584;
   a=mix(a,vec3f(.51,.61,.614),flecks*.84);
   a*=1.-.33*impression+.17*edge;
   let dune=smoothstep(3.,9.,st.y)+smoothstep(34.,41.,st.x);
   let terrain=normalize(mix(vec3f(0.,1.,0.),n,sat(dune+.57*soak)));
   n=normalize(terrain+vec3f(.0,.0,.017*wave)+grain.d*.276+
                 vec3f(slope.x,.0,slope.y));
   r=clamp(.723-.631*wet+.137*grain.g+.47*dune,.102,.89);
   r=mix(r,.087+.32*flecks,film);
   m=.071+.071*wet;
   ao*=1.-.317*impression;
   let intensity=(1.-smoothstep(196.5,204.34,c.eye.w));
   radiance+=vec3f(.14,.83,1.437)*impression*(.13+.84*speck)*intensity;
   let sheen=pow(1.-sat(dot(v,n)),2.);
   let reflection=mix(vec3f(.084,.181,.321),c.horizon.rgb,sat(dot(-v,sun)));
   radiance+=film*reflection*(.184+.73*sheen)*(.48+.64*pools);
   radiance+=flecks*vec3f(.362,.502,.59)*(.47+.46*streams.r);
   radiance+=ridges*(.084+.073*air)*soak*vec3f(.544,.529,.51);
   let dp=p.xz-c.aux[5].xz;
   let dist=length(dp);
   let age=c.eye.w-212.55;
   let caustic=exp(-s2(29.*(dist-age*.796)))+.42*exp(-s2(51.*(dist+.104-age*.796)));
   radiance+=c.aux[1].z*vec3f(.367,.76,1.17)*(speck*exp(-dist*2.413)+.86*caustic);
 }
 // In the last few millimetres the solid water gives way to a sheet
 // flowing on sand. Share the phase, aeration and normals across the
 // geometric intersection, including the raised lips around basalt.
 if(tag==453. || (tag==410. && prm.y>.5 && q.z<-.83 && q.y<-.009)){
   let t=c.eye.w-191.;
   let st=q.xz;
   let bore=swBore(st,t);
   let run=swFree(bore,uv.y);
   let bedGap=run-select(uv.x,q.y,tag==410.);
   let tidal=smoothstep(-9.,-2.,q.z);
   let uvw=st*vec2f(.127,.278);
   let churn=wsTissue(uvw*.173+vec2f(.0,t*.011),.61);
   let ripple=wsTissue(uvw+vec2f(.003*t,-.041*t)+.12*churn.rg,.31);
   let chop=tex(uvw*3.1-.064*ripple.rg+.057*t);
   let surge=sin(q.z*3.11-1.81*t+.377*q.x+.71*sin(q.x*.68)+2.36*(ripple.r-.5));
   let white=smoothstep(.72,.93,.527*ripple.g+.73*churn.b+.36*(chop.g-.5)+.1*surge);
   // Foam rides the surface then shreds along the direction of the ebb.
   // The fourth noise channel stores distances between warped cells.
   let drift=st+vec2f(.041*t,-.217*t-.21*bore.y+.114*bore.z);
   let roll=tex(drift*vec2f(.183,.29)+.103*(ripple.rb-.5));
   let fizz=tex(drift*vec2f(.83,1.31)-.079*roll.gr+.033*chop.bb);
   let wake=tex((st+vec2f(.027*t,-.089*t))*vec2f(.524,.197)+.053*roll.rb);
   let riffle=.134*(roll.r-.5)+.067*(chop.b-.5)+.047*(fizz.g-.5);
   let bubble=1.-smoothstep(.027,.417,fizz.a);
   let cells=1.-smoothstep(.033,.377,roll.a);
   let lace=smoothstep(.26,.64,.741*roll.r+.399*fizz.r+.073*fizz.g-.287*fizz.a+.316*cells);
   let veins=exp(-19.*abs(roll.b-.46))+.64*exp(-23.*abs(wake.r-.61));
   let shoal=bedGap*1.43+riffle;
   let shingle=1.-smoothstep(.048,.273,shoal);
   let lip=1.-smoothstep(.012,.082,shoal);
   let backwash=exp(-24.*abs(shoal-.122))+.64*exp(-28.*abs(shoal-.19));
   let distance=max(.0,uv.y+.194*(ripple.r-.5)-.06*surge+riffle);
   let toe=exp(-3.71*distance)*(.671+.297*bore.y+.24*bore.z);
   let drag=exp(-1.54*distance)*(.36+.31*surge+.24*churn.g);
   let breakers=smoothstep(.74,.936,bore.y+.43*riffle+.07*bore.z);
   let wet=sat(lip*.58+shingle*.29+backwash*.34+toe*.79+.51*drag);
   let caps=sat(white*.49+breakers*(.19+.41*tidal)+.23*shingle+.49*drag);
   let foam=sat(wet*(.169+.677*lace+.683*bubble+.673*veins)
              +caps*(.027+.451*lace+.294*veins+.271*cells));
   let front=.067+.023*bore.z+.027*(lace-.5);
   let thin=(1.-smoothstep(-1.29,-.83,q.z))*(1.-smoothstep(-.043,-.009,q.y));
   let cover=select(1.,thin*(1.-smoothstep(.009,front,-bedGap-.21*riffle)),tag==410.);
   let tri=cross(dpdx(p),dpdy(p));
   let slope=clamp(tri.xz*sign(tri.y)/max(.0000001,abs(tri.y)),vec2f(-.37),vec2f(.37));
   let winds=vec2f(.264*(ripple.g-.5)+.081*(chop.r-.5),
                   .29*(ripple.b-.5)+.196*(churn.g-.5)+.073*surge);
   let surfaceN=winds*(1.-.43*foam)+(.14+.24*tidal)*slope*smoothstep(.0,.117,bedGap);
   n=normalize(mix(n,vec3f(surfaceN.x,1.,surfaceN.y),cover));
   let sea=mix(vec3f(.009,.051,.097),vec3f(.016,.131,.162),sat(.37*drag+tidal));
   let base=mix(sea,vec3f(.091,.067,.07),.74*lip);
   let saline=mix(vec3f(.317,.491,.593),vec3f(.846,.88,.867),sat(.17+.71*fizz.g+.22*roll.r));
   a=mix(a,mix(base,saline,foam),cover);
   m=mix(m,.071,cover);
   r=mix(r,.128+.47*foam,cover);
   ao=mix(ao,1.,cover);
   let sunGlint=pow(sat(dot(reflect(-v,n),sun)),157.);
   let band=pow(1.-sat(dot(v,n)),3.);
   radiance=mix(radiance,(1.-.81*foam)*(sunGlint*vec3f(2.74,1.078,.28)+c.sky.xyz*band*.51),cover);
   radiance+=vec3f(.121,.191,.23)*foam*(.47+.31*lace+.73*wet)*cover;
   if(c.fx.w==46.){
      // Rivulets follow the lip of the ledge. Time of flight under
      // gravity stretches each breaking filament as it accelerates.
      let down=max(.0,-.213-p.y);
      let stage=smoothstep(-1.,1.61,p.x+c.aux[1].y);
      let fall=smoothstep(.163,.671,down)*stage;
      let path=sqrt((down+.114)*.204)-t;
      let groove=vec2f(p.z,.731*path);
      let water=tex(groove*vec2f(.441,.137));
      let train=tex(groove*vec2f(2.11,.457)+water.rg*.061);
      let comb=tex(groove*vec2f(5.383,1.43)+train.ba*.054);
      let stream=tex(vec2f(.109*p.z+.013*water.b,.037*path));
      let streamlets=sin(p.z*15.3+1.3*stream.r+1.97*water.b+.49*comb.a);
      let thread=smoothstep(.573,.964,water.b*.37+train.g*.461+comb.a*.391+.13*streamlets);
      let whitewater=.449*thread+.71*stream.r+.524*train.a+.387*comb.g-.457;
      let surface=normalize(tri*sign(dot(tri,v))+vec3f(.0,.000000000001,.0));
      let streak=vec3f(.17*(train.b-.5),.0,.38*(comb.r-.5));
      n=normalize(mix(n,surface+streak,fall));
      let steam=mix(vec3f(.013,.079,.114),vec3f(.413,.556,.614),sat(whitewater));
      a=mix(a,steam*(.51+.31*thread),fall);
      r=mix(r,.29+.411*thread,fall);
      radiance=mix(radiance,steam*(.23+thread*.39),fall);
   }
 }
 if(tag==455.){
   let root=ob.m[3].xz+vec2f(c.aux[1].x,.0);
   let tissue=tex(root*.394+q.xz*1.73+.611*q.y);
   let mineral=tex(root*.073);
   let tip=sat(uv.x);
   let kind=floor(uv.y);
   let rib=abs(fract(uv.y)*2.-1.);
   let edge=smoothstep(.72,.96,rib);
   let mid=1.-smoothstep(.0,.091,rib);
   let lines=sin(49.*rib+18.*tip+3.1*tissue.b);
   let color=sat(.596*mineral.r+.677*prm.x+.31*(tissue.r-.5));
   let bronze=smoothstep(.438,.861,color+.141*tip);
   let stem=mix(vec3f(.021,.071,.061),vec3f(.131,.061,.041),bronze);
   let wax=mix(vec3f(.047,.231,.217),vec3f(.483,.141,.047),bronze);
   let copper=mix(vec3f(.341,.051,.041),vec3f(.627,.23,.076),color);
   let gold=mix(vec3f(.71,.304,.083),vec3f(.903,.711,.403),color);
   let backlight=pow(sat(dot(-v,sun)),2.);
   var trans=.047+backlight*.27;
   a=mix(stem,wax,smoothstep(.06,.89,tip));
   if(kind==1.){a=mix(copper,gold,tip*.73);}
   if(kind==2.){a=mix(stem,copper,.57*tip);}
   if(kind==3.){
      a=mix(copper,gold,smoothstep(.03,.7,tip));
      let frost=smoothstep(.59,.87,mineral.g+.19*prm.x);
      a=mix(a,vec3f(.614,.716,.584),frost*tip*.713);
      trans=.126+.47*backlight;
   }
   if(kind==4.){
      a=vec3f(.073,.491,.579);
      radiance+=vec3f(.071,.376,.533)*(.61+.47*mineral.g);
      trans=.131;
   }
   a*=.69+.477*tissue.r+.12*tissue.g+.096*lines;
   a=mix(a,gold,(.23*mid+.41*edge)*tip);
   n=normalize(n+vec3f(.043*lines,.13*mid,.027*tissue.b));
   m=.073;
   r=.349+.29*tissue.r;
   radiance+=a*(.41+.63*tip)*trans*c.key.rgb;
   radiance+=gold*vec3f(.217,.193,.146)*edge*tip;
 }
 if(tag==465. || tag==466.){
    let t=c.eye.w;
    let shift=.043*sin(uv.x*9.74+uv.y*8.41-t*3.71);
    let z=shift-.41*uv.y;
    let edge=smoothstep(204.38,205.97,t+z)*(1.-smoothstep(206.96,207.51,t-.37*z));
    if(edge<.013 || (tag==465. && abs(uv.x)>.81+edge*.18)){discard;}
    let light=smoothstep(.16,.42,ao);
    let stripe=.58+.42*pow(cos(uv.y*25.6-t*2.1)*.5+.5,4.);
    let air=vec3f(.073,.516,1.36)*(1.+2.71*ao);
    let crest=vec3f(2.94,1.61,.327);
    let signal=mix(air,crest,light);
    radiance=edge*select(signal*stripe,5.47*crest,tag==466.);
    a=vec3f(.0);
    r=.96;
 }
 if(tag==463. || tag==464.){
    let t=c.eye.w;
    let point=tag==464.;
    let rail=select(uv.x,mo.x,point);
    let seed=select(uv.y,mo.y,point);
    // The step at 180.23 sends a pair of waves out along the two rails.
    // Thin the wires through stochastic coverage. Reducing only emissive
    // energy would lay opaque black lines across the heart of the galaxy.
    let lane=fract(37.19*seed);
    let span=min(1.,abs(p.x-.28)*.099);
    let wave=180.217+.91*span+.316*lane+.146*step(1.7,abs(rail));
    let weave=smoothstep(wave,wave+.617,t);
    let close=1.-smoothstep(185.26+.89*lane-.61*span,187.33,t);
    let near=smoothstep(1.15,1.71,length(p-c.eye.xyz));
    let along=p.x+c.aux[0].x;
    let tail=smoothstep(-5.9,-1.3,along)*(1.-smoothstep(24.,41.,along));
    let high=select(step(1.7,abs(rail)),step(.63,mo.w),point);
    let wavelet=fract(77.39*seed+11.73*rail);
    let ripple=sin(along*(1.71+lane)+seed*31.4-.76*t)*.5+.5;
    let taper=1.-.94*high*smoothstep(183.91+lane*.44,185.64,t);
    let sheen=mix(1.,.34+.5*ripple+.22*lane,high*(select(1.,.4,point)));
    let coverage=weave*close*near*tail*taper*sheen;
    if(coverage<.016){discard;}
    let crest=16.*s2(weave*(1.-weave));
    let pulse=.16+.84*pow(sat(.51+.49*sin(1.71*p.x-3.74*t+6.*seed)),4.);
    let dawn=mix(vec3f(1.21,.38,.087),vec3f(2.84,1.71,.84),wavelet);
    let dusk=mix(vec3f(.138,.511,.937),vec3f(.837,1.12,1.27),wavelet);
    let tint=select(dusk,dawn,rail>0.);
    let distance=abs(p.x-.24);
    let echo=exp(-s2((t-181.81-.071*distance-.12*lane)/.134))
            +exp(-s2((t-183.415-.105*distance-.12*lane)/.153));
    let strength=select(.788,3.51,point)*ao*(.32+.86*pulse+.26*crest+.41*echo)
                *mix(1.,.37+1.12*ripple*ripple,high);
    let falloff=select(1.,.017+1.11*pow(abs(dot(v,n)),3.),point);
    let gain=select(1.34,.677,point);
    let wavefront=vec3f(1.13,.77,.45)*crest*select(.71,2.38,point);
    let energy=(tint*strength+wavefront)*gain*coverage*falloff;
    return GBuffer(vec4f(energy,-.987),vec4f(.5,1.,.5,.96));
 }
