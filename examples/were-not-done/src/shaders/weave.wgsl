if(tag==64.){
   let style=prm.x;
   let area=select(9,8,style>=2.);
   let first=survey(spatial*4.517,s.n,basis,area);
   let second=survey(spatial*1.153,s.n,basis,15);
   let fleece=survey(spatial*7.61+vec3f(.028,.198,.499),s.n,basis,8);
   let nap=smoothstep(.376,.881,1.-abs(dot(v,n)));
   let fleck=first.z*.81+.42*second.z;
   let ribK=uv.x*106.+.18*first.z+.07*fleece.z;
   let nyquist=1.-smoothstep(.17,.61,fwidth(ribK));
   let rib=sin(TAU*ribK)*nyquist;
   let strand=cos(TAU*ribK)*nyquist;
   let detailShade=select(.0,.22,style>=2.);
   let cable=select(.0,.266,style>=2.);
   n=normalize(n+first.d*.693+fleece.d*.341+second.d*.38+rib*detailShade*normalize(vec3f(n.z,.0051,-n.x)));
   a*=clamp(.967+fleck*2.568+.74*fleece.z+strand*cable,.416,1.694);
   let drift=.03*cos(7.7*q.x+18.74*q.z+9.43*q.y+prm.y*2.166);
   if(style==3.&&prm.y>.5){
     let size=uv.y+.027*sin(q.x*51.);
     let hem=.79*smoothstep(.189,.211,size)*(1.-smoothstep(.331,.35,size));
     let selvage=.751*smoothstep(.418,.439,size)*(1.-smoothstep(.47,.491,size));
     a=mix(a,vec3f(.427,.281,.11)*(1.+fleck+strand*cable),max(hem,selvage)*.946);
   }
   let glint=sat(dot(v,normalize(vec3f(.77,-.32,.81))));
   let satin=nap*(.021+.147*abs(glint))*(.63+.46*first.z+.44*fleece.z);
   r=clamp(.764+fleck*.167+drift+first.g*.321,.488,.957);
   if(style==0.){r-=.18;}
   a+=satin*(.24*sqrt(a)+vec3f(.032,.076,.187));
   ao*=.97-.19*max(.0,-fleck);
 }
 if(tag==65.){
   let derm=survey(spatial*7.42,s.n,basis,10);
   let pores=survey(spatial*22.48+.541,s.n,basis,8);
   let polish=.247*derm.g+.091*pores.z;
   a*=.867+derm.z*.986+.49*pores.z+.281*prm.x;
   n=normalize(n+derm.d*.582+pores.d*.163);
   r=.447+polish+.082*prm.x;
   if(q.y< -.01){
      let t=atan2(q.z,q.x)*9.;
      let rib=sin(t)*.5+.5;
      r=.74;a*=.41+.34*rib;
   }
 }
 if(tag==66.||tag==67.){
    let st=uv*vec2f(5.18,1.);
    let wool=textile(st*1.871+vec2f(.357,.681),8);
    let ply=textile(st*.391,9);
    let thread=textile(st*4.36,8);
    var face=0.;
    let main=abs(uv.x-.5);
    let localU=main*2.;
    let edge=abs(uv.y-.5);
    let stitch=vec2f(uv.x*353.7,uv.y*63.);
    let nyquist=1.-smoothstep(.25,1.23,max(fwidth(stitch.x),fwidth(stitch.y)));
    let chain=stitch.x*TAU+.79*cos(stitch.y*TAU+1.23);
    let yarn=cos(chain)*nyquist;
    let purl=cos(stitch.y*TAU+2.6*abs(fract(stitch.x)-.5))*nyquist;
    if(tag==66.){
      let tf=textureSample(atlas,linearAtlas,clamp(uv,vec2f(.0),vec2f(1.)));
      let gold=vec3f(.843,.536,.129);
      let white=vec3f(.971,.861,.593);
      let selvedge=1.-smoothstep(.014,.028,abs(edge-.419));
      let selvedge2=1.-smoothstep(.002,.011,abs(edge-.35));
      let fringe=1.-smoothstep(.011,.026,abs(main-.944));
      let fringe2=1.-smoothstep(.005,.017,abs(main-.91));
      let side=step(.51,main);
      let indic=vec2f((main-.366)*5.18,uv.y-.5);
      let point=star(indic/.197);
      let arc=smoothstep(-.031,.037,point);
      let alt=vec2f((fract(7.*uv.x)-.5)*.771,uv.y-.5);
      let jac=smoothstep(-.034,.036,star(alt/.193));
      let stripe=mix(max(selvedge,selvedge2),max(fringe,fringe2),side);
      let embl=select(jac*(1.-side),arc,prm.x>.5);
      let caps=select(.0,tf.x,prm.x>.5&&main<.328);
      a=mix(a,gold,max(stripe,embl));
      a=mix(a,white,caps);
      face=max(caps,max(embl,stripe));
      let relief=tf.y-.5;
      let edgeMask=exp(-s2(relief/.357));
      n=normalize(n+.367*vec3f(dpdx(relief),-dpdy(relief),.0)*edgeMask);
      let hem=smoothstep(.47,.489,edge)*(.17+.49*yarn);
      a*=1.-hem;
    }
    let seed=wool.z+.56*ply.z+.27*thread.z;
    let fiber=clamp(1.023+seed*1.917+.277*yarn+.194*purl,.351,1.687);
    let yarnB=vec2f(sin(chain),sin(stitch.y*TAU+abs(fract(stitch.x)-.5)))*nyquist;
    let relief=vec3f(.57*wool.rg+.31*ply.rg+.24*thread.rg+.27*yarnB,.003);
    n=normalize(n+basis*relief);
    r=.782+.36*ply.w-.076*face;
    a*=fiber;
    ao*=.97-.114*abs(seed);
    emission=.072+face*.252;
    radiance+=a*(.21+.53*face)*p5(1.-sat(dot(v,n)));
 }
 if(tag==68.||tag==69.){
    let fiber=survey(spatial*6.124,s.n,basis,select(10,9,tag==69.));
    n=normalize(n+.377*fiber.d);
    a*=.74+.84*fiber.z;
    if(tag==69.){
        let filament=sin(q.x*4321.+q.y*127.+q.z*3651.);
        a*=.564+.166*filament;
        r=.691+.178*fiber.g;
    }
 }
 // SCENE_MATERIALS
