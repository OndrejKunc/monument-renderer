@group(0) @binding(2) var shade:texture_depth_2d;
@group(0) @binding(3) var compare:sampler_comparison;
@group(0) @binding(4) var field:texture_2d<f32>;
@group(0) @binding(5) var smoothRep:sampler;
fn tex(p:vec2f)->vec4f{return textureSample(field,smoothRep,p);}
 // SURFACE_LIBRARY
fn shadow(p:vec3f,n:vec3f,rand:f32)->f32{
 let scale=1./f32(textureDimensions(shade).x);
 let st=sunuv(p+n*scale*c.optics.y*1.65);
 let edge=1.-smoothstep(.456,.5,max(abs(st.x-.5),abs(st.y-.5)));
 if(edge<=0.||st.z>=1.||st.z<=0.){return 1.;}
 var d=vec2f(cos(rand*TAU),sin(rand*TAU))*scale;
 var result=0.;
 for(var i=0;i<5;i++){
    result+=textureSampleCompareLevel(shade,compare,st.xy+d*(.5+.25*f32(i)),st.z-.32*scale);
    d=mat2x2f(-.73737,.67549,-.67549,-.73737)*d;
 }
 return mix(1.,result*.2,edge);
}
fn testShade(p:vec3f)->f32{
 let q=sunuv(p);
 if(min(q.x,q.y)<0.||max(q.x,q.y)>1.||q.z<0.||q.z>1.){return 1.;}
 return textureSampleCompareLevel(shade,compare,q.xy,q.z);
}
fn brdf(v:vec3f,l:vec3f,n:vec3f,a:vec3f,m:f32,r:f32)->vec3f{
 let nl=sat(dot(n,l));let nv=max(.025,dot(n,v));let h=normalize(l+v);
 let nh=sat(dot(n,h));let lh=sat(dot(l,h));
 let g=s2(r);let g2=g*g;
 let nd=g2/(PI*s2(nh*nh*(g2-1.)+1.));
 let vis=.5/max(.001,nl*(nv*(1.-g)+g)+nv*(nl*(1.-g)+g));
 let fr=mix(mix(vec3f(.041),a,m),WHITE,p5(1.-lh));
 return ((1.-m)*a*(1.-fr)/PI+fr*nd*vis)*nl;
}
fn softbox(r:vec3f,dir:vec3f,width:f32,rough:f32)->f32{
 return exp2((dot(r,normalize(dir))-1.)/(width+.38*rough*rough))*(width/(width+.38*rough*rough));
}
fn studio(r:vec3f,rough:f32,hot:vec3f)->vec3f{
 let dusk=mix(c.sky.rgb,c.horizon.rgb,pow(1.-abs(r.y),3.));
 var col=dusk*(.23+.77*smoothstep(-.35,.24,r.y));
 let key=softbox(r,vec3f(-.65,.83,.5),.05,rough);
 let kick=softbox(r,vec3f(1.,.55,-.7),.09,rough);
 col+=key*vec3f(1.75,2.,2.34)+kick*vec3f(.87,1.3,1.9);
 col+=softbox(r,vec3f(-.7,.12,-.91),.015,rough)*hot;
 let band=exp2(-s2((r.y-.112)/(.034+rough*.43)));
 col+=band*mix(vec3f(.73,1.12,1.5),hot*.6,smoothstep(.35,1.,r.x))*(1.-rough);
 return col;
}
fn star(q:vec2f)->f32{
 let angle=atan2(q.x,q.y);
 let a=abs(fract(.5+angle*5./TAU)-.5)*TAU/5.;
 return (1.-length(q)*(cos(a)+3.07768*sin(a)));
}
fn eur(uv:vec2f)->f32{
 let p=(uv-.5)*vec2f(1.5,1.);
 let idx=round(atan2(p.x,p.y)*12./TAU)*TAU/12.;
 return star((p-vec2f(sin(idx),cos(idx))/3.)*18.);
}
fn radial(p:vec2f)->f32{return atan2(p.y,p.x)/TAU+.5;}
struct GBuffer{@location(0) hdr:vec4f,@location(1) angles:vec4f}
@fragment fn paint(s:Surf)->GBuffer{
 let ob=things[s.id];let tag=ob.detail.w;let prm=ob.params;let mo=ob.motion;
 var a=ob.pigment.rgb;var m=ob.pigment.w;var r=ob.detail.x;var emission=ob.detail.y;
 let wear=ob.detail.z;
 let p=s.p;let q=s.local;
 let v=normalize(c.eye.xyz-p);
 var n=normalize(s.n);
 if(dot(v,n)<0.){n=-n;}
 let rand=ign(s.clip.xy+c.resolution.w*7.);
 var uv=s.uv;
 // Fixed object-space texture coordinates remain glued to fast-moving parts.
 let local=q*vec3f(1.,1.02,1.04);
 let l0=local.xy+local.z*vec2f(-.51,.39);
 let l1=local.zy+local.x*vec2f(-.48,.61);
 let mask=tex(l0*.87+.3);
 let detail=tex(l1*5.61-.37);
 let fine=tex(l0*23.79);
 let fine2=tex(l1*14.77);
 let weather=mask.r*.50+detail.r*.35+fine.r*.15;
 let scuff=detail.g*.6+fine.g*.4;
 let pits=smoothstep(.59,.82,fine2.r*.75+detail.b*.25);
 let d=vec3f(fine.g,fine2.g,fine.b)-.5;
 n=normalize(n+wear*(d*(.132+.22*r)+vec3f(mask.b-.5,detail.b-.5,mask.g-.5)*.11));
 r=clamp(r+wear*((scuff-.5)*.32+(weather-.5)*.54+pits*.22),.125,.96);
 a*=max(.05,1.+wear*(2.5*(weather-.5)+(scuff-.5)*.35-.7*pits));
 let sun=c.sun.xyz;
 var radiance=ZERO;
 var ao=s.ao;
 let basis=materialScale(ob);
 let spatial=scaledPoint(ob,q);
 let pbrLayer=materialType(tag,m,r,a);
 if(wear>.0 && tag!=19. && tag!=59. && tag<62.){
    let scale=select(.497,.176,tag==11.||tag==24.||tag==31.);
    let strength=(.181+.763*wear)*c.lens.w;
    let base=survey(spatial*scale,normalize(s.n),basis,pbrLayer);
    let tangent=survey(spatial*scale*4.631+vec3f(.341,.617,.742),normalize(s.n),basis,pbrLayer);
    let patina=(base.z*.71+tangent.z*.29);
    let factor=select(.647,.267,m>.54);
    a*=max(.136,1.+patina*strength*2.186);
    n=normalize(n+(base.d*.81+tangent.d*.277)*factor*strength);
    r=clamp(r+(base.g*.641+tangent.g*.237)*strength,.103,.971);
    ao*=mix(1.,.634,1.-smoothstep(-.421,-.182,base.z));
 }
 if(tag==1.||tag==2.){
    // Gilding and patina. A rolling front of heat deposits metal along the fissures.
    let pat=.31+.69*smoothstep(.09,.5,.75*mask.r+.25*detail.r+.35*(ao-.7));
    let dark=vec3f(.009,.024,.027);
    if(tag==1.){a=mix(dark,a,pat);r+=.10*(1.-pat);}
    else{a=mix(ob.pigment.rgb,a,.42);}
    let fineVein=1.-smoothstep(.013,.029,detail.a*.88+.025*(fine.r-.5));
    let vein=(1.-smoothstep(.012,.036,mask.a+.034*(fine2.r-.5)))*(.76+.24*detail.r)+fineVein*(.19+.23*fine.r);
    let border=dot(q,vec3f(.76,.38,-.29))+.095*(detail.r-.5)+.12*(mask.r-.5)-c.aux[0].x;
    let material=smoothstep(-.014,.06,border);
    let warm=vec3f(.9,.48,.12);
    let wave=exp(-abs(border)*64.);
    a=mix(a,warm*(.65+.6*detail.g),vein*.74*(1.-material)*sat(c.aux[0].y*7.));
    radiance+=vec3f(1.,.34,.039)*c.aux[0].y*(wave*(.31+vein*9.)+vein*(1.-material)*1.45);
    r=mix(r,.35,vein*(1.-material)*sat(c.aux[0].y*3.));m=mix(m,.93,vein*(1.-material)*sat(c.aux[0].y*3.));
 }
 if(tag==7.){
   var starfield=eur(uv);
   if(prm.x==1.){
      let z=(uv-.5)*vec2f(1.5,1.);
      let hem=abs(abs(z.y)-.412);
      starfield=max(eur(uv),(.006-hem)*78.);
      a=vec3f(.047,.036,.083)*(.78+.36*mask.g);
   }
   if(prm.x>=2.){starfield=-1.;}
   if(prm.x==2.){
      a=select(select(vec3f(.926,.48,.012),vec3f(.778,.006,.003),uv.y>1./3.),vec3f(.006,.006,.008),uv.y>2./3.);
      radiance+=a*.29;
   }
   if(prm.x>=3.){
      // A street of hand-stitched national flags. UV (0,0) is at the lower hoist.
      let j=u32(prm.x);
      let red=vec3f(.741,.006,.029);let blue=vec3f(.002,.047,.259);
      let deep=vec3f(.003,.018,.123);let green=vec3f(.006,.357,.161);
      let orange=vec3f(.993,.279,.026);let gold=vec3f(.993,.628,.008);
      let white=vec3f(.913,.928,.916);
      let d=uv.x;let y=uv.y;let x=d*1.6;
      a=white;
      switch(j){
        case 3u:{a=select(select(deep,white,d>1./3.),red,d>2./3.);}
        case 4u:{a=select(select(green,white,d>1./3.),red,d>2./3.);}
        case 5u:{a=select(red,white,y>.5);}
        case 6u:{a=select(vec3f(.002,.144,.364),gold,abs(x-.6)<.1||abs(y-.5)<.1);}
        case 7u:{a=select(white,blue,abs(d*18.-6.5)<1.5||abs(y*11.-5.5)<1.5);}
        case 8u:{a=select(select(red,white,y>.5),blue,d<min(y,1.-y));}
        case 9u:{a=select(red,white,abs(d*37.-14.)<2.||abs(y*22.-11.)<2.);}
        case 10u:{a=select(select(green,white,d>1./3.),orange,d>2./3.);}
        case 11u:{a=select(select(blue,white,y>1./3.),red,y>2./3.);}
        case 12u:{a=select(red,white,abs(y-.5)<1./6.);}
        case 13u:{a=select(red,gold,abs(y-.5)<.25);}
        case 14u:{a=select(select(blue,gold,d>1./3.),red,d>2./3.);}
        case 15u:{a=select(select(green,white,y>1./3.),red,y>2./3.);}
        case 16u:{
           a=select(blue,white,u32(y*9.)%2u==1u);
           if(d*1.5<5./9.&&y>4./9.){a=select(blue,white,abs(d*1.5*9.-2.5)<.5||abs(y*9.-6.5)<.5);}
        }
        default:{a=select(select(vec3f(.004),gold,d>1./3.),red,d>2./3.);}
      }
      radiance+=a*.214;
   }
   let sfield=smoothstep(-.032,.032,starfield);
   let dist=min(min(uv.y,1.-uv.y),min(uv.x,1.-uv.x));
   let hem=1.-smoothstep(.007,.009,dist);
   let seam=1.-smoothstep(.00057,.00144,abs(dist-.012));
   let hem2=1.-smoothstep(.00037,.00127,abs(dist-.009));
   let fiber=textile(uv*vec2f(3.21,2.14),9);
   let canvas=textile(uv*vec2f(1.47,.98),15);
   let fuzz=textile(uv*vec2f(6.41,4.27),8);
   let dy=abs(starfield)-.074;
   let stitch=1.-smoothstep(.0,.017,abs(dy));
   a=mix(a,vec3f(.887,.555,.008),sfield);
   let vis=1.-smoothstep(.00079,.00149,length(fwidth(uv)));
   let twill=sin(uv.x*3280.+cos(uv.y*2191.))*sin(uv.y*2213.)*vis;
   let selvedge=seam+hem2*.68;
   let tooth=cos(1486.*(uv.y+uv.x))*vis;
   let embroidery=selvedge*(.41+.34*tooth)+stitch*.343*(.5+.32*tooth);
   let weaving=clamp(.967+.47*fiber.z+.307*canvas.z+.249*fuzz.z+.143*twill,.516,1.53);
   let shade=1.-.24*hem+.42*embroidery;
   a*=weaving*shade;
   let nk=normalize(n+vec3f(fiber.rg*.311+fuzz.rg*.186+canvas.rg*.157,.0)+
                        vec3f(.0,.024,.0)*twill);
   let rim=pow(1.-sat(dot(nk,v)),3.);
   let silver=pow(1.-sat(dot(normalize(v+sun),nk)),4.);
   let warp=normalize(dpdx(p)*dpdy(uv.y)-dpdy(p)*dpdx(uv.y)+vec3f(1.e-9,0.,0.));
   let glisten=.52+.48*cos(dot(nk,warp)*6.8);
   let soft=.41*rim+.17*silver;
   let trans=max(0.,dot(-n,sun));
   let backlight=.048+.096*trans;
   let sheen=vec3f(.101,.189,.347)*glisten*soft*weaving;
   n=nk;
   r=clamp(.599+.29*fiber.w+.083*hem-.17*sfield,.321,.84);
   m=mix(.019,.271,sfield);
   radiance+=sheen*(.717+.37*dot(n,normalize(vec3f(-1.,1.,.0))));
   radiance+=sfield*vec3f(.563,.287,.021)*(.837+.197*stitch)*weaving;
   radiance+=backlight*a*c.key.rgb*shade;
 }
 if(tag==9.){
   let phase=sin(uv.y*22.+p.y+c.eye.w*3.+uv.x*13.);
   emission*=.87+.28*(mask.x-.5)+.15*phase;
 }
 if(tag==3.||tag==5.){
    let st=p.xy;
    let dist=length(st);
    let wave=c.aux[1].x;
    let tip=.92*exp(-abs(dist-wave)*7.);
    let swirl=radial(st)*320.;
    let ridge=sin(543.*dist+3.*sin(swirl))*cos(2.*PI*swirl);
    let engrave=tex(st*vec2f(.049,.067)).r;
    let l=engrave+.16*tex(st*.26).b+.04*tex(st*.93).r;
    if(tag==3.){
       a*=.68+.21*ridge+.18*sin(348.*dist)+.35*engrave;
       r+=.062*ridge+.079*engrave;
       let strands=radial(st)*264.+.547*sin(dist*22.3);
       let deco=sin(TAU*strands+cos(dist*146.)*.371);
       let fac=1.-smoothstep(.14,.83,fwidth(strands));
       a*=1.+.113*deco*fac;
       n=normalize(n+vec3f(normalize(st+vec2f(.0001))*ridge*.044,.0));
       radiance+=vec3f(.09,.24,.46)*tip*(.4+.4*ridge);
    }else{
       let rise=smoothstep(.076,.224,q.z);
       let terrace=fract((q.z-.076)*92.+.006*engrave);
       let rings=1.-smoothstep(.0,.147,min(terrace,1.-terrace));
       let vis=1.-smoothstep(.002,.011,fwidth(q.z));
       let chisel=tex(uv.yy*.318+st*2.7);
       let seam=sat(.941-abs(s.n.z));
       a*=.916+.45*rise-.297*rings*vis-.56*seam;
       a=mix(a,vec3f(.893,.655,.289),rise*rise*.491);
       r=clamp(.431+.32*chisel.w-.266*rise-rings*vis*.132,.242,.617);
       m=.86+.102*rise;
       radiance+=vec3f(1.,.51,.087)*(.033+.32*tip)*(seam*1.72+.671*rise+.25);
       if(q.z>.071){
         n=normalize(n+vec3f(.166*(chisel.r-.5),.126*(chisel.b-.5),.0));
       }
    }
 }
 if(tag==4.){
    let shock=max(0.,c.eye.w-.127-ob.params.x*.027);
    let hit=exp(-6.*shock)*step(.127+ob.params.x*.027,c.eye.w);
    radiance+=vec3f(1.,.29,.033)*hit*(3.25+weather*1.6);
    radiance+=vec3f(.27,.151,.032)*(.22+c.tick.y*.19);
    let st=q.xy;
    let ribs=tex(st*vec2f(2.718,13.153));
    let burnish=tex(vec2f(.363,1.614)*st);
    let edge=smoothstep(.694,.916,length(st));
    let irregular=(burnish.r-.5)+.52*(ribs.r-.5);
    a*=.916+1.031*irregular-.287*edge;
    n=normalize(n+vec3f(.17*(ribs.gb-.5)+.136*(burnish.bg-.5),0.));
    r=clamp(r+.194*irregular+.041*edge,.134,.61);
 }
 if(tag==10.){
   let wall=vec2f(q.x*mo.x+q.z*mo.z,q.y*mo.y);
   let bay=wall*vec2f(.292,.329)+mo.w*11.;
   let seed=h2(floor(bay)+mo.w);
   let win=abs(fract(bay)-.5);
   let glass=(1.-smoothstep(.19,.235,win.x))*(1.-smoothstep(.302,.318,win.y));
   let vertical=1.-smoothstep(.023,.037,win.x);
   let horizontal=1.-smoothstep(.021,.038,abs(win.y-.11));
   let glow=step(.73,seed)*select(c.aux[1].x,.037,c.fx.w==26.)*(seed+.49)*2.;
   let pane=glass*(.98-.43*vertical-.38*horizontal);
   let facing=1.-smoothstep(.64,.81,abs(n.y));
   let cornice=1.-smoothstep(.02,.025,abs(q.y-.414));
   let shadeWall=tex(wall*.013);
   a=mix(a*(.67+.51*shadeWall.r+.21*cornice),vec3f(.047,.063,.078),pane*facing);
   r=mix(.76,.27,pane);
   radiance+=vec3f(1.,.51,.171)*glow*facing*pane;
 }
 if(tag==11.){
   let grout=abs(fract(p.xz*.21)-.5);
   let grid=1.-smoothstep(.483,.497,max(grout.x,grout.y));
   let cobble=tex(p.xz*.025);
   a*=.42+.59*grid+.43*cobble.r;
   r+=.27*(cobble.b-.5);
   n=normalize(n+vec3f(cobble.g-.5,0.,cobble.b-.5)*.064);
 }
 if(tag==12.){
   let l=fract(p.y*.067);
   let glow=(.76+.15*mask.b+.19*pow(1.-l,3.))*(.84+.16*abs(n.y));
   radiance+=a*vec3f(1.38,.82,.39)*prm.x*glow*c.aux[1].x*1.82;
 }
 if(tag==6.){
   let st=vec2f(p.x*.75+.83*p.z,p.y+.13*(p.x+p.z));
   let chisel=tex(st*.042);
   let oc=tex(st*.251);
   let crack=1.-smoothstep(.004,.012,chisel.a+.018*(oc.b-.5));
   let aged=tex(st*1.497);
   a=mix(a,ob.pigment.rgb,.42);
   a*=.68+.54*chisel.b+.19*oc.g-.52*crack-.36*smoothstep(.72,.89,aged.r);
   n=normalize(n+vec3f(oc.g-.5,chisel.g-.5,aged.b-.5)*.084);
   if(prm.x>0.){
     var xy=vec2f(p.x+.41*p.z,p.y*2.);
     if(abs(n.y)>.62){xy=vec2f(p.x,p.z*1.7);}
     xy.x+=.5*floor(xy.y);
     let cell=abs(fract(xy)-.5);
     let joint=smoothstep(.476,.496,max(cell.x,cell.y));
     a*=.85+.22*h2(floor(xy))-.42*joint;
   }
 }
 if(tag==13.){
   let twill=tex(uv*vec2f(56.82,42.4)).gb;
   let fibre=.67+.56*twill.y+.09*twill.x;
   a*=fibre;
   radiance+=a*.124*pow(1.-abs(dot(n,v)),2.);
 }
 if(tag==14.){
    if(prm.y>12.){
      emission=prm.y*(.32+.68*smoothstep(-.4,.85,sin(prm.x+c.eye.w*3.1)))*c.aux[1].z;
    }else if(q.y>=1.97){
      radiance+=vec3f(.28,.183,.043)*prm.z*c.aux[1].z;
    }
 }
 if(tag==15.){emission=(emission+prm.y)*c.aux[1].z;}
 if(tag==16.){
    let st=vec2f(.37*atan2(p.x,p.z)+.018*p.y,p.y*.19+c.eye.w*.78);
    let alt=vec2f(p.x*.39,p.z*.28)+vec2f(c.eye.w*.029,-c.eye.w*.21);
    let z=mix(st,alt,prm.x);
    let f=tex(z*.78);
    let flow=tex(z*2.23+f.bg*.045);
    let iron=clamp(f.r*.66+flow.r*.34,.02,.99);
    let slag=smoothstep(.55,.78,iron);
    let body=vec3f(1.,.068,.003)+vec3f(.04,.365,.035)*smoothstep(.13,.74,iron);
    a=mix(body,vec3f(.38,.022,.004),slag*prm.x);
    emission*=.36+.84*iron;
    n=normalize(n+vec3f(flow.b-.5,.0,f.g-.5)*.51);
 }
 if(tag==17.){
    let scorch=tex(l0*.3).b*.7+.3*tex(l1*.98).g;
    a=mix(a,vec3f(.096,.028,.009),smoothstep(.48,.83,scorch)*.75);
    r=mix(r,.68,smoothstep(.46,.79,scorch));
 }
 if(tag==18.){
    let st=(p.xy+vec2f(-.51,.062)*p.z)*.412;
    let wet=tex(st);
    let dent=tex(st*1.737);
    let s0=sin(st.x*154.+4.*wet.b+1.6*dent.r);
    let scuffs=tex(st*vec2f(2.04,.186));
    let weathering=tex(st*vec2f(3.1,.011)).g;
    a=mix(a,a*.51,pow(weathering,3.));
    n=normalize(n+vec3f(scuffs.g-.5,.2*(scuffs.b-.5),dent.b-.5)*.117);
    let pat=wet.g*.52+dent.g*.48;
    r=clamp(r-.083*pat,.19,.57);
    a*=.68+.46*pat;
    n=normalize(n+vec3f(.021*s0,.013*(dent.b-.5),0.));
 }
 if(tag==19.){
    let st=q.xz;
    let time=c.eye.w;
    let a0=tex(st*vec2f(.066,.14)+time*vec2f(-.113,.086));
    let a1=tex(st*vec2f(.195,.44)-.034*a0.bg+time*vec2f(.064,.061));
    let a2=tex(st*vec2f(.575,.86)+time*vec2f(.167,-.131));
    let ripple=(a0.rb-.5)*.51+(a1.rb-.5)*.34+(a2.gb-.5)*.188;
    let small=pow(max(.004,prm.x),.64);
    if(c.aux[3].w==1.){
       let broad=tex(st*vec2f(.00174,.00371)+time*vec2f(.0033,.0043)).rb;
       let chop=tex(st*vec2f(.0164,.0246)+time*vec2f(.014,.027)).rg;
       let swellSlope=(broad-.5)*.24+(chop-.5)*.22;
       let normal=normalize(vec3f(swellSlope.x,1.,swellSlope.y));
       n=normalize(mix(n,normal,.32+.65*smoothstep(60.,285.,length(p.xz))));
    }
    n=normalize(n+vec3f(ripple.y,.0,ripple.x)*small*.68);
    if(c.aux[4].x==1.){
        let t=c.eye.w;
        let flick=tex(st*vec2f(.0137,.0623)+vec2f(-t*.012,t*.034)).gb;
        let pattern=tex(st*vec2f(.064,.411)+flick*.041+t*.071).rg;
        n=normalize(n+vec3f(flick.r+pattern.g-1.,.0,pattern.r+flick.g-1.)*.26);
    }
    let light=normalize(reflect(-v,n));
    let sunlit=shadow(p,n,rand);
    let mu=sat(dot(v,n));
    let f=.027+.91*p5(1.-mu);
    let facing=sat(dot(light,c.sun.xyz));
    let skyline=mix(c.sky.xyz,c.horizon.xyz,exp(-abs(light.y)*6.91));
    let flash=exp2((facing-1.)*280.)*2.6+exp2((facing-1.)*1801.)*14.5;
    let reflected=skyline*(.54+.46*smoothstep(-.1,.19,light.y))+c.key.xyz*(flash*sunlit+.13*exp2((facing-1.)*38.));
    let caustic=.85*smoothstep(-.41,.84,p.y)*pow(1.-mu,1.5);
    let water=a*(.39+.29*sat(dot(n,c.sun.xyz))+.43*caustic);
    let facingEdge=sat(dot(-v,c.sun.xyz));
    let sub=vec3f(.012,.067,.064)*caustic*pow(facingEdge,4.)*sunlit*c.key.xyz;
    let cap=small*smoothstep(.57,1.12,p.y+(a0.r-.5)*.32+(a1.b-.5)*.83+.42*(a2.r-.5));
    var foam=smoothstep(.14,.81,cap)*smoothstep(.27,.58,a1.g);
    if(c.aux[2].w>0.){
        let diff=p.xz-c.aux[2].xy;
        let wakeA=abs(diff.x);
        let side=c.aux[2].z-diff.y;
        let trailDist=side/28.;
        let wavefront=abs(wakeA-.282*side-.28-(a0.r-.5)*2.);
        let band=exp2(-s2(wavefront)/(.54+3.*sat(trailDist)));
        let tail=exp2(-s2(wakeA*.23))*smoothstep(8.,16.,side);
        let froth=(.25+.94*a1.b)*(band+.66*tail)*smoothstep(-2.,1.,side)*(1.-smoothstep(11.,52.,side));
        foam=max(foam,sat(froth*c.aux[2].w));
    }
    let surf=mix(water,reflected,f)+sub;
    let spume=(c.horizon.rgb*.77+vec3f(.197,.266,.32)+.15*c.key.rgb*sunlit*sat(dot(n,c.sun.xyz)));
    var out=mix(surf*(.44+.56*sunlit),spume,foam);
    if(c.fx.w==53.){
        let v0=c.aux[0];let v1=c.aux[1];
        let delta=p-v0.xyz;
        let z=dot(delta,v1.xyz);
        let reach=v0.w+z*v1.w;
        let q0=length(delta-z*v1.xyz)/max(.001,reach);
        let cone=s2(1.-smoothstep(.311,1.67,q0))*step(.0,z);
        let aim=max(.0,dot(n,-normalize(delta)));
        let glimmer=pow(max(.0,dot(reflect(-v,n),-normalize(delta))),187.);
        out*=vec3f(.274,.536,1.2)*.62;
        out+=vec3f(.58,.773,.911)*(aim*.53+glimmer*6.4)*cone;
        let spot=c.aux[4].yzw;
        let v2=normalize(spot-p);
        let glint=pow(max(.0,dot(reflect(-v,n),v2)),77.);
        out+=vec3f(.914,.493,.171)*glint*.81*pow(.978,length(spot-p));
    }
    return GBuffer(vec4f(out,1.),vec4f(.5+.5*n,1.));
 }
 if(tag==20.){
    let st=uv*vec2f(1.,.72);
    let rel=fract(uv.x*11.);
    let seams=1.-smoothstep(.007,.03,min(rel,1.-rel));
    let weave=tex(st*vec2f(8.7,1.9));
    let band=floor(uv.x*11.)%2.;
    let rope=1.-smoothstep(.004,.006,abs(uv.y-.025));
    let canvas=vec3f(.572,.45,.316);
    let stripe=mix(vec3f(.115,.029,.017),vec3f(.012,.036,.059),step(.5,prm.y));
    let panelColor=mix(stripe,canvas,band);
    let grime=tex(uv*.12).b;
    a=mix(panelColor,canvas,sat(prm.x))*(.17+.59*weave.b+.25*mask.r-.12*seams-.26*rope+.43*grime);
    a*=.54+.43*smoothstep(-.044,.54,uv.y+.2*(weave.b-.5));
    let trans=pow(sat(dot(v,-sun)),3.);
    radiance+=a*(.09+.18*trans)*c.key.xyz;
 }
 if(tag==21.){
   let grain=tex(uv*vec2f(1.71,48.22));
   let grain2=tex(uv*vec2f(.44,5.));
   a*=.52+.58*grain.g+.43*grain2.b;
   r=clamp(r-.29*grain2.r,.24,.68);
 }
 if(tag==23.){
    let st=(q.xz+q.y*vec2f(.47,-.553));
    let scree=tex(st*.000163);
    let rock=tex(st*.00124);
    let cracks=tex(st*.0037+.05*scree.rb);
    let d1=scree.rb-.5;
    let d2=rock.bg-.5;
    let d3=cracks.gb-.5;
    let elev=q.y+161.*scree.r+41.*cracks.g;
    let slope=n.y+.186*(scree.r-.5)+.113*(rock.r-.5);
    let glacier=smoothstep(.646,.717,slope+.000047*(elev-3160.)+.38*(cracks.r-.5)-.38*(1.-ao));
    let frost=smoothstep(2270.,3180.,elev)*glacier;
    let forest=mix(vec3f(.041,.055,.039),vec3f(.071,.064,.06),smoothstep(1530.,2380.,elev));
    let rockcolor=forest*(.58+.76*rock.b+.21*scree.r);
    let ice=mix(vec3f(.31,.44,.53),vec3f(.737,.802,.859),smoothstep(.24,.83,slope));
    a=mix(rockcolor,ice*(.83+.18*rock.r+.21*scree.g),frost);
    let nm=(.47*d1+.71*d2+.84*d3)*(.97-.54*frost);
    n=normalize(n+vec3f(nm.x,.0,nm.y));
    let vsky=smoothstep(.27,.76,n.y);
    let ambientSky=mix(vec3f(.061,.108,.216),vec3f(.164,.226,.398),vsky);
    let halfvector=normalize(sun+v);
    let alpine=pow(sat(dot(n,halfvector)),32.)*(.09+.18*rock.r)*frost;
    let rim=pow(sat(dot(sun,-v)),8.);
    let hillside=(a/PI+alpine)*c.key.xyz*sat(dot(n,sun))*mix(.175,1.,ao);
    let out=hillside+a*ambientSky*ao+vec3f(.082,.064,.043)*rim;
    return GBuffer(vec4f(out,1.),vec4f(.5+.5*n,1.));
 }
 if(tag==22.){
   let az=atan2(q.x,q.y);
   let d=abs(fract(q.z*.35)-.5);
   let groove=smoothstep(.494,.5,d)*(1.-smoothstep(.007,.037,fwidth(q.z)));
   let stripe=1.-smoothstep(-1.57,-1.54,q.y+.013*q.z+.042*max(0.,q.z-22.));
   a=mix(a,vec3f(.007,.025,.088),stripe);
   a=mix(a,vec3f(.64,.39,.099),smoothstep(.986,1.,cos(q.y*4.+.09*q.z))*.14*stripe);
   a*=1.-.24*groove;
   a*=1.+.013*cos(az*31.);
 }
 if(tag==24.){
    let st=p.xz+vec2f(.36*p.y,.494*p.y);
    let wood=tex(st*.00263);
    let stone=tex(st*.01122);
    let moss=smoothstep(.561,.927,n.y+.29*(wood.r-.5));
    let white=smoothstep(129.,294.,p.y+wood.r*104.-36.);
    a=mix(vec3f(.125,.109,.089),mix(vec3f(.043,.061,.034),vec3f(.619,.719,.867),white),moss);
    a*=.47+.897*stone.r+.12*wood.b;
    n=normalize(n+vec3f(wood.r-.5,.0,stone.b-.5)*.381);
 }
 if(tag==25.){
    emission=1.61*c.aux[0].x;
    a=mix(vec3f(.061,.098,.139),a,c.aux[0].x);
 }
 if(tag==27.){
    let st=q.xy;
    // Overpaint, drips and the three colours daubed across several panels.
    let streak=tex(st*vec2f(.47,.043));
    let sand=tex(st*.714);
    let hair=tex(st*.087+.036*sand.xy);
    let tide=tex(st*vec2f(.076,.631));
    let gravel=tex(st*5.87);
    let brush=tex(st*vec2f(.018,1.31));
    let patina=(.61*streak.g+.48*gravel.g+.36*sand.g-.69);
    let wall=smoothstep(.04,.081,q.z);
    let centred=st.y-1.833-.159*st.x+.232*sin(st.x*1.63)-.102*cos(st.x*3.26)+.047*(sand.g-.5)+.1*(tide.r-.47);
    let inc=fract(st.x*1.7+.36);
    let bb=(st.x*.119+.013*sin(9.*st.x));
    let height=abs(centred)-.94+.28*(streak.r-.43)+.13*(sand.r-.67)+.243*patina;
    let layer=1.-smoothstep(-.006,.030,height+.107*brush.r+abs(.212*bb*bb*bb));
    let paint=mix(vec3f(.624,.31,.033),vec3f(.573,.024,.016),smoothstep(-.374,-.317,centred+.211*patina));
    let pigment=mix(paint,vec3f(.013,.014,.017),smoothstep(.286,.345,centred+.193*patina));
    let chipped=smoothstep(.186,.278,.34*gravel.r+.29*sand.g+.31*hair.b+.127*streak.r-.151);
    let holes=smoothstep(.019,.051,gravel.a*.9+sand.a*.1);
    a*=.47+.351*sand.r+.46*streak.g+.34*tide.b;
    let mark=.44+.49*smoothstep(.35,.68,hair.r);
    let xx=st+vec2f(18.,-1.6);
    let swathe=abs(length((vec2f(fract(xx.x*.393)-.5,.51*xx.y)+.062*sand.rb))-.375);
    let paintline=1.-smoothstep(.007,.112,swathe+.066*patina);
    a=mix(a,mix(vec3f(.187,.215,.334),vec3f(.491,.134,.097),tide.b),paintline*wall*chipped*smoothstep(5.,9.,abs(st.x)));
    let gap=smoothstep(.316,.63,.410+sand.g*.225+.107*brush.r-.221*cos(6.6*st.x-3.1*centred));
    let tint=mix(a,pigment*(.49+.54*gravel.r+.27*brush.r),layer*wall*chipped*mark*gap);
    a=tint*(.61+.28*holes+.147*gravel.r+.31*brush.r);
    a*=.54+.46*smoothstep(.0,.44,st.y+patina*.23);
    let micro=tex(st*.166+streak.rb*.018);
    let crack=1.-smoothstep(.0008,.009,micro.a+.006*patina);
    a*=1.-.44*crack;
    n=normalize(n+vec3f(gravel.r-.5,sand.g-.5,gravel.b-.5)*.49);
 }
 // SCENE_MATERIALS
 let nv=sat(dot(n,v));let refl=reflect(-v,n);
 let shadingN=normalize(s.n)*select(-1.,1.,dot(s.n,n)>=0.);
 let direct=shadow(p,shadingN,rand);
 var shadeA=1.;
 var shadeB=1.;
 if(c.casters.x>=0.){shadeA=penumbra(keyA,p,shadingN,rand,0);}
 if(c.casters.y>=0.){shadeB=penumbra(keyB,p,shadingN,rand,1);}
 let skyWeight=clamp(.3+.54*n.y,.12,.92);
 let env=mix(c.horizon.xyz,c.sky.xyz,skyWeight);
 let amb=env*(.21+.53*skyWeight)+vec3f(.021,.024,.035);
 let diffuseEnv=levelProbe(n);
 var out=(amb*.736+diffuseEnv)*a*c.key.w*(1.-m)*ao;
 let fres=mix(mix(vec3f(.034),a,m),vec3f(1.-r*.56),p5(1.-nv));
 let lightWrap=sat(.6+.4*dot(n,sun));
 let ibl=microfacetSpec(refl,r)+studio(refl,r,c.key.rgb)*.371;
 let roughFresnel=mix(fres,a,(1.-m)*.023);
 out+=ibl*c.tick.w*roughFresnel*(1.-r*.61)*ao;
 out+=brdf(v,sun,n,a,m,r)*c.key.rgb*direct;
 out+=(.035*lightWrap+.21*pow(1.-nv,3.))*a*c.key.rgb*(1.-m)*direct;
 for(var i=0;i<6;i++){
    let L=c.lamps[2*i];let energy=c.lamps[2*i+1];
    if(L.w>0.){
        let diff=L.xyz-p;
        let sq=dot(diff,diff);
        let l=diff*inverseSqrt(sq+.0000001);
        let att=1./(sq+L.w*L.w);
        let modR=min(.97,r+.32*L.w*sqrt(att));
        let vis=select(select(1.,shadeB,c.casters.y==f32(i)),shadeA,c.casters.x==f32(i));
        out+=brdf(v,l,n,a,m,modR)*energy.rgb*att*vis;
        out+=a*.034*(1.-m)*att*energy.rgb*(.43+.57*vis);
    }
 }
 out=out*mix(.44,1.,ao)+emission*a+radiance;
 if(c.fx.w==44. && p.y<.024 && p.y>-.025){
    for(var i=1;i<=3;i++){
       let b=c.aux[i];
       let dp=p.xz-b.xy;
       let d=vec2f(dot(vec2f(b.z,-b.w),dp),dot(b.wz,dp));
       let base=1.-smoothstep(.59,1.37,length(d*vec2f(1.23,.426)));
       let wheel0=length((abs(d-vec2f(.0,-.082))-vec2f(.83,1.79))*vec2f(4.38,3.56));
       let contact=1.-smoothstep(.287,1.637,wheel0);
       let chassis=(1.-smoothstep(.433,1.47,abs(d.x)))*(1.-smoothstep(1.18,3.,abs(d.y)));
       out*=1.-clamp(max(contact*.936,base*.591+chassis*.284),.0,.934);
    }
 }
 return GBuffer(vec4f(min(out,vec3f(95.)),max(m,select(.0,.91,tag==19.))),vec4f(n*.5+.5,r));
}
