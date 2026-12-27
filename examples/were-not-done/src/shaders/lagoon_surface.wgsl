// Fine directional chop, wind streaks, dappled sun. The second pass
// integrates architecture and hull reflections with the surface normal.
fn bacinoWake(p:vec2f,craft:vec4f,velocity:f32,noise:vec2f)->vec4f{
    let side=vec2f(craft.w,-craft.z);
    let coord=p-craft.xy;
    let y=5.81-dot(coord,craft.zw);
    if(y<-.731||y>131.){return vec4f(.0);}
    let age=max(.0,y-11.69)/max(.01,velocity);
    let x=dot(coord,side);
    let u=abs(x+(.377+.156*age)*noise.x);
    let wrap=.17*y;
    let edge=min(1.59,1.37*sqrt(max(.0,y*.331)))+.27;
    let lead=smoothstep(-.237,2.14,y)*(1.-smoothstep(8.61,14.31,y));
    let entry=lead*exp2(-s2((u-edge)/.481));
    let exhaust=exp2(-s2((u-.384)/(.941+.397*age)))*smoothstep(9.61,13.71,y)*exp(-age*.231);
    let wake=u-y*.311;
    let phase=sin(.891*y-.519*u+1.361*noise.y);
    let wavefront=smoothstep(.71,7.11,y)*exp(-age*.313);
    let spread=wavefront*exp2(-s2((wake+.43*phase)/(.721+.078*y)));
    let slopes=.104*spread*sin(3.147*wake+.719*phase)*side*sign(x);
    let foam=(.914*entry+1.411*exhaust+spread*(.252+.167*phase));
    let ao=1.-smoothstep(.87,1.271,length(vec2f(u*.547,(y-6.871)*.174)));
    return vec4f(foam,ao,slopes);
}
fn bacinoWater(p:vec3f,q:vec3f,v:vec3f,k:f32,rand:f32)->GBuffer{
    let st=q.xz;
    let t=c.eye.w;
    let footprint=clamp(length(vec2f(length(dpdx(st)),length(dpdy(st))))*.706,.00014,28.);
    let ml=nordMip(footprint,1.3658);
    let mm=nordMip(footprint,9.069);
    let mh=nordMip(footprint,70.662);
    let a=nordScalar(nordField(st/164.,t*.125,1,ml)).xy*.982;
    let b=nordScalar(nordField(st/24.7,t*.25,3,mm)).xy*.971;
    let h=nordScalar(nordField(st/3.17,t*.5,5,mh)).xy*.841;
    let subtle=1.-smoothstep(.117,1.11,footprint);
    let scale=tex(st*vec2f(.021,.017)+t*vec2f(.006,-.0031));
    let swirl=tex(st*.247+scale.gb*.237+vec2f(.061,-.023)*t);
    let seam=tex(st*vec2f(.114,.561)+vec2f(.031,-.017)*t+scale.rb*.104);
    let glitter=tex(st*vec2f(2.71,1.76)+vec2f(.187,-.621)*t+.111*seam.rb);
    let patches=tex(st*vec2f(.0024,.00159)+vec2f(.0021,-.00089)*t);
    let breeze=clamp(.576*scale.r+.561*patches.b-.06,.06,.93);
    let drift=swirl.rb+seam.gb*.417+glitter.gr*.44-.9285;
    var slope=a*k+b*mix(.19,.331,breeze)+h*subtle*.588;
    slope+=(.104*seam.gb+.096*glitter.rb-.10)*(.372+1.06*breeze);
    var flow=vec4f(.0);
    for(var j=0;j<4;j++){
        let speed=c.aux[0][j];
        if(speed>.0){flow+=bacinoWake(p.xz,c.aux[j+1],speed,drift);}
    }
    slope+=flow.zw;
    let n=normalize(vec3f(-slope.x,1.,-slope.y));
    let source=shadow(p,n,rand);
    let horizon=reflect(-v,n);
    let facing=sat(dot(horizon,c.sun.xyz));
    let width=mix(1867.,117.,smoothstep(.013,1.113,footprint));
    let sun=exp2((facing-1.)*width)*clamp(width*.0271,1.,43.);
    let glint=sun*source*max(.047,dot(n,c.sun.xyz))*(.483+.947*glitter.g);
    let swell=sat(p.y*1.637+.297*breeze+.73*patches.r);
    let deep=mix(vec3f(.012,.053,.064),vec3f(.037,.135,.141),swell);
    let stain=1.-smoothstep(.0,24.,abs(p.z-5.));
    let jade=deep*vec3f(1.+.117*stain,1.-.16*stain,1.-.237*stain);
    let foam=smoothstep(.061,.976,flow.x*(.72+1.607*drift.x+.48*drift.y));
    let froth=(.216+.629*swirl.g+.563*glitter.b)*(c.horizon.rgb*.443+c.key.rgb*.118+vec3f(.118,.133,.153));
    let trans=pow(sat(dot(-v,c.sun.xyz)),3.);
    let under=jade*(.719+.343*source+.834*trans)*(1.-sat(flow.y)*.71);
    let shallow=mix(under,froth,foam);
    let fres=.023+.977*p5(1.-sat(dot(v,n)));
    let direct=shallow+c.key.rgb*glint*(fres+.027)*(1.-.82*foam);
    return GBuffer(vec4f(min(vec3f(77.),direct),.875),vec4f(.5+.5*n,.51+.169*foam));
}

fn rialtoBox(p:vec2f,b:vec2f)->f32{
    let d=abs(p)-b;
    return length(max(d,vec2f(.0)))+min(.0,max(d.x,d.y));
}
// BODY
if(tag==210.){return bacinoWater(p,q,v,prm.x,rand);}
if(tag==220.){
    let st=vec2f(max(1.,mo.x)*uv.x,(p.y-1.32)*mo.y/max(.1,mo.w-1.32));
    let dudv=length(fwidth(st));
    let sharp=max(.012,.47*dudv);
    let corner=vec2f(fract(st.x)-.5,fract(st.y)-.516);
    let key=vec2f(mo.z*617.31,mo.w*7.53);
    let index=floor(st)+key;
    let choice=h2(index);
    let rift=tex(p.xy*.034+p.z*vec2f(.033,-.006));
    let grime=tex(st*vec2f(.267,.069)+.157*rift.bg);
    let wear0=textile(p.xy*.096+p.z*vec2f(.11,-.03),14);
    let foot=smoothstep(.17,4.14,p.y+.638*(rift.r-.5));
    let bay=mo.x>.5 && p.y>1.17;
    let width=mix(.162,.207,mo.z);
    let top=select(.276,.338,st.y<1.);
    let arch=length(vec2f(corner.x,(corner.y-.134)*1.21))-width;
    let square=rialtoBox(corner,vec2f(width,top));
    let vaulted=select(square,max(square,arch),corner.y>.134&&mo.z>.457);
    let glass=1.-smoothstep(-sharp,sharp,vaulted);
    let lintel=1.-smoothstep(-sharp,sharp,abs(vaulted-.026)-.025);
    let waver=choice*.069+.022;
    let shutter=rialtoBox(vec2f(abs(corner.x)-width-.108,corner.y),vec2f(.073,.277));
    let shades=(1.-smoothstep(-sharp,sharp,shutter))*step(.38,choice);
    let balustrade=rialtoBox(corner+vec2f(.0,.253),vec2f(width+.041,.076));
    let metal=1.-smoothstep(-sharp,sharp,balustrade);
    let rail=step(.73,choice)*(1.-smoothstep(.004,.033,abs(corner.y+.182)))*step(abs(corner.x),width+.041);
    let limestone=vec3f(.614,.511,.392)*(.83+.271*grime.g);
    let feather=(.43+.73*rift.b+.347*(grime.r-.5));
    a*=max(.181,feather+wear0.z*.461)*mix(.44,1.,foot);
    n=normalize(n+vec3f(1.,.51,.131)*wear0.x*.19);
    if(bay){
        let hinge=smoothstep(.24,.42,choice);
        let bar=1.-smoothstep(.0,sharp+.015,min(abs(corner.x),abs(corner.y-.113)));
        let frame=vec3f(.119,.093,.069);
        let blind=mix(vec3f(.061,.093,.063),vec3f(.131,.072,.061),hash(mo.z*311.));
        let cavity=mix(vec3f(.007,.012,.014),vec3f(.039,.061,.071),choice*.93);
        let shuttered=select(cavity,blind*.713,choice<.233);
        let lead=mix(shuttered,frame,bar*.817);
        let facade=mix(mix(a,limestone,lintel),lead,glass);
        let detail0=mix(facade,blind,shades*hinge);
        let resolved=1.-smoothstep(.57,2.1,dudv);
        a=mix(a*.781,mix(detail0,frame,max(.55*metal,rail)),resolved);
        let lamps=smoothstep(.813,.934,choice)*glass*(1.-bar);
        radiance+=vec3f(1.128,.553,.181)*lamps*c.aux[5].x*(1.-.83*shades);
        r=mix(r,.27,glass*.73*resolved);
    }
    ao*=mix(.53,1.,smoothstep(.0,4.3,p.y));
}
if(tag==221.){
    // Curved terracotta pantiles. Average the ridges at subpixel scale.
    let coords=uv*vec2f(4.683,2.438);
    let mip=length(fwidth(coords));
    let fade0=1.-smoothstep(.164,1.06,mip);
    let st=coords+vec2f(.0,.13*hash(floor(coords.x)*6.81));
    let theta=st.x*TAU;
    let vein=tex(p.xz*.114);
    let age=tex(p.xz*.0117);
    let stone=tex(uv*.763);
    let edge=smoothstep(.81,.986,fract(st.y));
    let tile=h2(floor(st));
    let pitch=vec3f(n.z,.0,-n.x);
    a*=mix(vec3f(.691,.574,.531),vec3f(1.211,1.093,.926),sat(ao*2.9-1.68));
    a*=max(.33,.51+.663*age.r+.317*vein.r+.187*(stone.g-.5));
    a*=max(.136,1.+fade0*(.423*(tile-.5)+.113*cos(theta)-.361*edge));
    n=normalize(n+fade0*(pitch*sin(theta)*.641+vec3f(.0,.141*edge,.0)));
    ao=.95;
}
if(tag==222.){
    let t=p.xz*vec2f(.919,1.411);
    let stone=tex(t*.067+p.y*.081);
    let spots=tex(t*.283);
    let tide=1.-smoothstep(.23,.947,p.y+.37*(spots.r-.5));
    let joint=abs(fract(t+vec2f(.517*floor(t.y),.0))-.5);
    let lines=smoothstep(.452,.5,max(joint.x,joint.y))*(1.-smoothstep(.161,.823,length(fwidth(t))));
    a*=.631+.524*stone.g+.211*spots.b-.32*lines;
    a=mix(a,a*vec3f(.31,.43,.341),tide);
    r-=tide*.297;
}
if(tag==223.){
    let a0=tex(p.xz*.167+p.y*.073);
    let a1=tex(p.xy*.49+p.z*.146);
    let h=smoothstep(1.3,9.,p.y);
    a*=.37+.679*a0.g+.571*a1.r;
    a=mix(a,vec3f(.122,.124,.053),smoothstep(.63,.861,a0.b)*.54);
    n=normalize(n+vec3f(a1.r-.5,a0.b-.5,a1.g-.5)*.873);
    ao*=.53+.47*h;
}

if(tag==211.){
    // Gently crowned, burnished brass and nickel silver. Mirror the
    // boatyard arches through the local polish. Minute water spotting
    // stays fixed to the stamp as the hull heels under it.
    let st=spatial.xy+spatial.z*vec2f(.133,.38);
    let sweep=tex(st*vec2f(.93,1.81));
    let blot=tex(st*4.131+.061*sweep.rb);
    let scratch=tex(st*vec2f(18.171,.631)+.051*sweep.rb);
    let wet=textile(st*2.365,5);
    let patina=tex(st*vec2f(.661,.91));
    let clear=1.-smoothstep(.37,.79,blot.g*.613+.38*sweep.r+.16*scratch.g-.11);
    let lines=tex(vec2f(.917*st.x+.013*st.y,96.*st.y+4.*st.x));
    let age=.327*smoothstep(.621,.893,.407*patina.r+.467*blot.r+.237*scratch.b);
    let damp=smoothstep(.63,.91,.467*blot.r+.57*scratch.b);
    let groove=1.-smoothstep(.002,.021,blot.a);
    let tone=mix(vec3f(.28,.183,.127),vec3f(.181,.133,.081),prm.x);
    a*=max(.11,.719+.154*clear+.276*(scratch.r-.5)+.17*(lines.b-.5)+.191*wet.z-.127*groove);
    a=mix(a,tone,age*.87);
    r=clamp(r-.063+.172*age+.09*wet.w+.034*groove+.051*damp,.097,.613);
    let hammered=basis*vec3f(.031*(sweep.r-.5)+.023*(scratch.g-.5),.041*(sweep.b-.5)+.019*wet.x,.0);
    let curve=basis*vec3f(-.137*st.x,.091*(st.y-1.),.0);
    let plate=step(.994,abs(dot(n,basis[2])))*smoothstep(.187,.76,st.y);
    n=normalize(n+curve*plate+hammered);
    let refl=reflect(-v,n);
    let harbour=probe(refl,2,c.probe.y,1.47+10.*r);
    let edge=pow(1.-sat(dot(n,v)),3.);
    let sheen=s2(sat(1.-abs(n.y)))*max(.0,.11+.31*clear-.251*age);
    radiance+=a*min(harbour,vec3f(4.61))*(.21+edge*.69+sheen)*c.probe.z;
}
if(tag==212.){
    let st=spatial*vec3f(5.3,1.216,.181);
    let grain=survey(st,n,basis,7);
    let film=tex(spatial.xy*vec2f(1.37,4.76)+spatial.z*vec2f(.181,.217));
    let beads=tex(spatial.xy*vec2f(7.7,12.41)+spatial.z*vec2f(1.561,3.717));
    let wet=1.-smoothstep(.171,.593,p.y+.13*(film.g-.5));
    let drops=smoothstep(.731,.833,beads.r+.28*(film.r-.5))*wet;
    let streak=tex(st.yz*vec2f(4.176,.497));
    a*=clamp(.839+.279*film.b+.21*(streak.r-.5)+grain.z*(.373+.626*prm.x),.29,1.34);
    a=mix(a,a*vec3f(.72,.79,.917),wet);
    n=normalize(n+grain.d*(.021+.076*prm.x)+drops*vec3f(beads.r-.5,beads.b-.5,beads.g-.5)*.381);
    let eta=reflect(-v,n);
    let fres=pow(1.-sat(dot(n,v)),4.);
    radiance+=microfacetSpec(eta,.137)*(.013+.107*fres)*(.746+.373*film.g);
    r=clamp(r+.117*grain.g-.067*wet+.063*(streak.r-.5),.101,.463);
}
if(tag==213.){
    let fabric=survey(spatial*2.7,n,basis,9);
    a*=max(.214,1.+1.417*fabric.z);
    r=clamp(.71+.186*fabric.g,.361,.897);
    n=normalize(n+fabric.d*.34);
    radiance+=a*pow(1.-sat(dot(v,n)),3.)*.271;
}
if(tag==214.){
    let timber=rock(p*vec3f(1.37,.171,1.37),n,7);
    let bark=tex(p.xz*.381+p.y*vec2f(.029,.013));
    let rough=tex(p.xz*.719+p.y*vec2f(.171,.718));
    let dry=smoothstep(.049,.413,p.y+.261*(rough.r-.5));
    a*=clamp(.681+.533*bark.g+1.153*timber.z+.67*(rough.b-.5),.114,1.381);
    a=mix(a*vec3f(.203,.37,.391),a,dry);
    n=normalize(n+timber.d*.691);
    r=clamp(.29+.461*dry+.177*timber.g,.157,.91);
}

// Rain-cut Istrian limestone, variegated Verona rose marble and deposits
// along the exposed lower edges of the north-facing stonework.
if(tag==215.||tag==216.){
    let st=p.xy+p.z*vec2f(-.879,.021);
    let st0=vec2f(st.x,p.y);
    let sand=rock(p*.211,normalize(s.n),3);
    let marble=rock(p*.79,normalize(s.n),0);
    let wash=tex(st0*vec2f(.079,.025));
    let seep=tex(st0*vec2f(.317,.039)+wash.rb*.11);
    let grain=tex(st0*.91);
    let web=tex(st0*.167+vec2f(.123,.091)*grain.bg);
    let courses=st0*vec2f(.716,1.614);
    let joints=abs(fract(courses+vec2f(.467*floor(courses.y),.0))-.5);
    let crack=smoothstep(.472,.497,max(joints.x,joints.y))*(1.-smoothstep(.056,.496,length(fwidth(courses))));
    let hair=(1.-smoothstep(.0,.041,web.a))*(.124+.717*seep.g);
    let encrust=smoothstep(.573,.797,.361*wash.g+.581*seep.b+.113*grain.r);
    let sheltered=1.-smoothstep(-.67,.831,n.y);
    let salt=sat(sand.z*.62+marble.z*.463+wash.g*.619+.217);
    if(tag==216.){
        // The major lozenges are built from courses of small squares.
        let step=spatial.xy*vec2f(2.81,3.349);
        let b=floor(step)+vec2f(.5);
        let cell=abs(fract(b/8.)-.5);
        let rhombus=abs(cell.x+cell.y-.5);
        let secondary=step.x*.19+step.y*.17;
        let tile=h2(floor(step));
        let dark=1.-smoothstep(.061,.144,rhombus);
        let punch=1.-smoothstep(.113,.241,length(cell));
        let edge=abs(fract(step)-.5);
        let lines=smoothstep(.413,.5,max(edge.x,edge.y))*(1.-smoothstep(.113,.89,length(fwidth(step))));
        let rose=vec3f(.517,.239,.159);
        let pink=vec3f(.691,.436,.317);
        let white=vec3f(.847,.747,.591);
        a=mix(mix(white,pink,.247+.263*tile),rose,max(.913*dark,punch));
        a*=.916+.173*tile-.147*lines;
        n=normalize(n+vec3f(.066,-.019,.011)*(tile-.5));
    }
    let deposit=encrust*(.154+.46*sheltered)+.121*hair;
    a=mix(a,a*vec3f(.271,.239,.196),sat(deposit));
    a*=clamp(.719+.271*salt+.157*(wash.b-.5)+.453*marble.z+.436*sand.z-.241*crack,.317,1.241);
    let veil=vec3f(.21,.143,.071)*hair;
    a=mix(a,veil,.071*hair);
    n=normalize(n+marble.d*.176+sand.d*.186);
    r=clamp(r+.127*marble.g+.153*sand.g+.187*deposit,.317,.911);
}
if(tag==217.){
    let n0=normalize(s.n);
    let align=select(p.z,p.x,abs(n0.z)>abs(n0.x));
    let st=vec2f(align,p.y);
    let trow=st.y*10.61;
    let cell=vec2f(st.x*3.391+.491*floor(trow),trow);
    let q0=abs(fract(cell)-.5);
    let detail0=1.-smoothstep(.48,2.13,length(fwidth(st*vec2f(3.391,10.61))));
    let chip=tex(st*.877);
    let rain=tex(st*vec2f(.117,.031));
    let streak=tex(st*vec2f(.476,.063)+rain.rb*.131);
    let grit=rock(p*.47,n,1);
    let ash=tex(st*.041+.23*rain.rg);
    let edge=(q0+vec2f(.027,.059)+.062*(chip.rb-.5));
    let joints=smoothstep(.469,.532,max(edge.x,edge.y))*detail0;
    let brick=h2(floor(cell));
    let fired=mix(vec3f(.743,.611,.561),vec3f(1.231,1.17,1.074),brick);
    let patina=(.61*rain.b+.47*streak.g+.21*ash.r-.66);
    let soot=smoothstep(.051,.376,patina);
    a*=mix(WHITE,fired,detail0);
    a*=clamp(.931+.61*grit.z+.29*(rain.r-.5)+.24*(streak.b-.5),.361,1.37);
    let lime=mix(vec3f(.177,.119,.086),vec3f(.451,.307,.214),chip.r);
    a=mix(a,lime,joints*.783);
    a=mix(a,a*vec3f(.149,.17,.148),soot*.727);
    let bevel=normalize(vec3f(n.x,n.y+.271*(fract(cell.y)-.5)*joints,n.z));
    n=normalize(bevel+grit.d*.311+vec3f(.059,.089,.059)*(brick-.5)*detail0);
    r=clamp(r+.127*grit.g,.487,.916);
}
if(tag==218.){
    let st=vec2f(p.x-.815*p.z,p.y);
    let wash=tex(st*vec2f(.041,.077));
    let quiet=tex(st*vec2f(.11,.061)+.16*wash.rb);
    let droplets=tex(st*vec2f(.811,.116)+.061*quiet.rb);
    let skin=rock(p*.311,n,6);
    let weld=tex(st*vec2f(1.391,.069));
    let crust=smoothstep(.493,.741,.29*wash.g+.51*quiet.r+.273*droplets.b+.107*skin.z);
    let oxide=vec3f(.074,.236,.191);
    let stain=vec3f(.149,.082,.043);
    a=mix(a,oxide,.681*crust);
    a=mix(a,stain,smoothstep(.641,.838,.381*droplets.g+.591*weld.r+.097*wash.b)*.716);
    a*=clamp(.617+.479*quiet.b+.281*weld.g+.417*skin.z,.327,1.217);
    let crease=.027*sin(11.17*st.x+1.317*st.y+3.341*wash.g);
    n=normalize(n+.17*skin.d+vec3f(crease,.024*(weld.r-.5),.37*crease));
    m*=.91-.373*crust;
    r=clamp(.473+.193*skin.g+.16*crust+.17*(weld.b-.5),.319,.83);
}
if(tag==219.){
    let t=tex(spatial.xy*.341+spatial.z*.071);
    let u=tex(spatial.xy*vec2f(.917,.073)+spatial.z*.021);
    let wash=tex(spatial.xy*vec2f(1.23,.117));
    n=normalize(n+.047*vec3f(t.r-.5,u.g-.5,t.b-.5));
    let low=reflect(-v,n);
    let reflection=mix(c.sky.xyz,c.horizon.xyz,exp(-abs(low.y)*6.31));
    let step=p5(1.-sat(dot(v,n)));
    radiance+=reflection*(.039+.317*step)*(.687+.461*wash.g);
    a*=.473+.561*t.b+.311*wash.g;
    r=clamp(r+.217*(wash.g-.5),.141,.487);
}
if(tag==224.){
    let corrode=rock(p*.714,n,4);
    let polished=rock(p*2.7,n,5);
    let water=tex(spatial.zy*.21+spatial.x*vec2f(.17,.61));
    let oxide=smoothstep(.528,.877,water.b+.41*corrode.z+.291*polished.z);
    a=mix(a,a*vec3f(.173,.614,.537),oxide*.496);
    a*=clamp(.97+.361*corrode.z+.461*polished.z,.536,1.241);
    r=clamp(r+.113*corrode.g+.083*polished.g+.113*oxide,.239,.897);
    n=normalize(n+.081*corrode.d+.061*polished.d);
    let reflectivity=pow(1.-sat(dot(n,v)),3.);
    radiance+=a*(.113+.471*reflectivity)*c.key.rgb/(c.key.r+1.);
}
