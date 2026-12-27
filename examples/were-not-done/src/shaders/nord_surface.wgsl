// Deep-water highlights, mixed directional spectra and persistent whitecaps.
// No imagery is projected onto the film plane. The atlas holds wave vectors.
fn nordMip(foot:f32,density:f32)->f32{
   return clamp(log2(max(.001,foot*density))-.424,.0,3.8);
}
// Follow the oblique contact on both sides of the launch, then carry
// bubbles astern in the moving water instead of painting a fixed stern oval.
fn nordLaunchWake(q:vec2f,force:f32,clock:f32,noise:vec2f,band:vec2f)->vec3f{
    let d=nordLaunchFront(q);
    let x=d.x;let run=d.y;
    let s=max(.0,run);
    let t=clock-103.142;
    let st=vec2f(q.x,q.y+8.07*t);
    let sw=tex(st*vec2f(.079,.049)+vec2f(.41,.718));
    let braid=tex(st*vec2f(.251,.148)-.067*sw.rb);
    let fleck=tex(st*vec2f(.77,.439)+.113*braid.br);
    let distort=vec2f(.671,.546)*(sw.br-.5)+.57*(braid.rb-.5)+.47*noise;
    let activity=smoothstep(.246,.721,.37*braid.b+.417*fleck.r+.213*sw.g);
    let pocked=.317+.993*activity+.219*noise.x;
    // The thin line at the stem opens along the two sides. Vertical wave
    // motion and planing chop modulate each edge independently.
    let surf=clamp(dot(band,vec2f(.36,.19)),-.27,.27);
    let ahead=run-1.071*x+.721*distort.y+surf;
    let head=smoothstep(-.069,.846,ahead);
    let edge=x-d.z+distort.x*(.318+.17*min(4.,s))-.291*surf;
    let lip=exp2(-s2(edge/(.143+.127*min(4.21,s))));
    let near=exp2(-s2((run-1.397)*.397));
    let streak=lip*(.667+.793*near)*(.61+.526*pocked);
    let core=head*streak*(1.-smoothstep(6.63,9.117,run));
    let pocket=1.-smoothstep(-.329,.223,edge);
    let hold=(1.-smoothstep(7.43,8.647,run))*smoothstep(-.137,.197,ahead);
    // Diverging whitecaps, with a second, less coherent shoulder on the
    // inside of the wake. Each side picks up disturbances from its own sea.
    let dist=x-d.w+distort.y*(.299+.091*min(8.,s))+.31*surf;
    let wing=exp2(-s2(dist/(.241+.081*s)));
    let body=exp2(-s2((dist+.529+.127*s)/(.21+.11*s)));
    let outward=(.551*wing+.262*body)*pocked*smoothstep(.117,1.71,ahead)*exp(-s*.073);
    let age=max(.0,-q.y-3.617);
    let u=abs(q.x+distort.x*(.263+.067*min(9.,age))+.139*surf);
    let jet=exp2(-s2((u-.527-.061*age)/(.361+.139*age)));
    let wash=exp2(-s2(u/(.731+.173*age)));
    let stern=smoothstep(.0,.981,age-.229*distort.y)*exp(-age*.109);
    let churn=(jet*(1.231+.691*pocked)+wash*(.661+.471*activity))*stern;
    // A broken ribbon of spray catches the searchlight at the entry point
    // before the broader, aerated fan rolls off the chine.
    let entry=.083+.816*s/(1.+.219*s)+.29*distort.x+.206*surf;
    let ridge=exp2(-s2((x-entry)/(.116+.051*s))-s2((run-.84)*1.103));
    let cut=ridge*smoothstep(-.067,.399,run+.314*distort.y)*(.441+.641*pocked);
    return vec3f(force*(core+outward+churn+cut),pocket*hold,near*head*lip+.523*cut);
}
fn nordPatrolWake(d:vec4f,track:vec4f,clock:f32,noise:vec2f)->vec3f{
    let bow=track.z;let x=d.x;let y=d.y;
    let beam=c.aux[3].y;
    let wing=smoothstep(.031,.37,y)*exp2(-s2((y-1.163)*.254));
    let vx=x+(.171+.117*beam)*(noise.x+.41*noise.y);
    let wiggle=sin(10.3*y+3.1*x+4.71*clock)*.041;
    let edge=exp2(-s2((vx-d.z+wiggle)/(.453+.18*beam)));
    let parallel=edge*smoothstep(-.02,.089,y)*(1.-smoothstep(1.71,2.77,y));
    let fan=exp2(-s2((vx-d.w+wiggle)/(.217+.132*beam+.078*bow*max(.0,y))));
    let nearBow=exp2(-s2((y-.37)*1.39));
    let fender=nordNightSection(y,bow,beam);
    let pocket=1.-smoothstep(fender-.09,fender+.29,x);
    let hold=smoothstep(-.051,.114,y)*(1.-smoothstep(2.07,2.364,y));
    // The pair of screw races blend to a wider trail astern.
    let wakeHead=select(1.909,2.139,bow<6.);
    let age=max(.0,y-wakeHead);
    let drive=smoothstep(wakeHead-.171,wakeHead+.521,y)*exp(-age*.51);
    let screw=abs(vx-.417*beam-.071*bow*age);
    let tail=exp2(-s2(screw/(.27+.257*beam+.14*age*bow)));
    let froth=(.721+noise.y*.467)*wing*fan+parallel*(.726+.837*nearBow)+2.71*drive*tail;
    return vec3f(froth*track.w,pocket*hold,parallel*nearBow);
}
fn nordWakeMask(xz:vec2f,track:vec4f,clock:f32,noise:vec2f)->vec3f{
   let bow=max(track.z,.1);
   let w=nordWakeCoords(xz,track.xy,bow);
   let offset=(noise.x+.41*noise.y)*bow*.122;
   let y=w.y;
   let ny=y+noise.x*.136;
   let u=w.x+offset;
   let foam1=exp2(-s2((u-w.z)/(.058*bow+.284)));
   let foam2=exp2(-s2((u-w.w)/(.018*bow*(y+1.414)+.296)));
   let trail=exp2(-s2(w.x/((.197+.055*sin(.723*y+clock))*bow+.498)));
   let aft=smoothstep(.86,2.,ny)*(1.-smoothstep(2.9,6.6,y));
   let run=smoothstep(-.024,.112,ny)*(1.-smoothstep(1.47,2.77,y));
   let wing=smoothstep(.0,.56,y)*exp2(-s2((y-1.6)*.344));
   let jet=foam1*run+foam2*wing*.714+aft*trail*.616;
   let edge=s2(1.-smoothstep(w.z*.9,w.z+.22*bow,w.x));
   let pocket=smoothstep(-.14,.11,y)*(1.-smoothstep(1.86,2.41,y))*edge;
   let bowHigh=exp2(-s2((y-.314)*2.87))*foam1;
   let streak=sin(.4*clock+13.76*y+.97*w.x);
   return vec3f(jet*track.w,pocket,bowHigh*run*(.81+.16*streak));
}
fn nordRise(xz:vec2f,track:vec4f)->vec2f{
    let sx=vec2f(.071,.0);
    return vec2f(nordWakeY(xz+sx,track)-nordWakeY(xz-sx,track),
                 nordWakeY(xz+sx.yx,track)-nordWakeY(xz-sx.yx,track))*7.04225;
}
fn nordOcean(q:vec3f,p:vec3f,v:vec3f,prm:vec4f,rand:f32)->GBuffer{
   let k=prm.x;
   let fjord=c.fx.w==100.;
   let night=c.fx.w==102.;
   let harbor=k<.218;
   let farm=prm.y>.5;
   let t=c.eye.w;
   let uv=q.xz;
   let dx=dpdx(uv);
   let dz=dpdy(uv);
   let footprint=clamp(sqrt((dot(dx,dx)+dot(dz,dz))*.5),.00019,17.);
   let ml=nordMip(footprint,1.3658);
   let mm=nordMip(footprint,9.069);
   let mh=nordMip(footprint,70.662);
   let l=nordScalar(nordField(uv/164.,t*.125,1,ml))*vec4f(.982,.982,1.,.647);
   let m=nordScalar(nordField(uv/24.7,t*.25,3,mm))*vec4f(.971,.971,1.,.647);
   let h=nordScalar(nordField(uv/3.17,t*.5,5,mh))*vec4f(.841,.841,1.,.647);
   let sea=nordField(uv/164.,t*.125,0,ml);
   let chop=nordField(uv/24.7,t*.25,2,mm);
   let scale=max(k,.01);
   let softA=1.-smoothstep(.067,.81,footprint);
   let softB=1.-smoothstep(.312,3.47,footprint);
   let softC=1.-smoothstep(2.7,21.36,footprint);
   let amplitude=mix(pow(scale,.367),sqrt(scale),step(.51,k));
   let bandSlope=(l*(scale*softC)+m*(pow(scale,.731)*softB)+h*amplitude*softA);
   let broad=tex(uv*vec2f(.00117,.00263)+vec2f(-.0021,.00124)*t).rg;
   let cap0=tex(uv*vec2f(.321,.212)+t*vec2f(.029,-.141));
   let cap1=tex(uv*vec2f(1.871,1.78)+t*vec2f(.161,-.317)+.089*cap0.gb);
   let cap2=tex(uv*vec2f(5.486,6.931)+t*vec2f(.272,-.147)+.11*cap1.rg);
   let scalar=vec2f((sea.g*255.-128.)*(1.92/127.),(chop.g*255.-128.)*(.266/127.));
   let trace=clamp((-.39*scalar.x-2.681*scalar.y)*scale,-.77,1.27);
   let xx=.5*(trace+bandSlope.z);
   let zz=.5*(trace-bandSlope.z);
   let xz=bandSlope.w;
   let det=max(.291,(1.+xx)*(1.+zz)-xz*xz);
   var slope=vec2f(bandSlope.x*(1.+zz)-bandSlope.y*xz,bandSlope.y*(1.+xx)-bandSlope.x*xz)/det;
   let smallWind=(cap1.rb-.5)*.117+(cap2.gb-.5)*.081;
   slope+=amplitude*.891*smallWind;
   if(harbor){
      let longR=tex(uv*vec2f(.068,.613)+vec2f(-.017,.126)*t).gb;
      slope+=(longR-.5)*.273;
   }
   if(farm){
      let storm=tex(uv*vec2f(.0137,.0171)-.059*broad+t*vec2f(.021,-.078)).rb;
      slope+=(broad-.5)*.134+(storm-.5)*.176;
   }
   let noise=cap0.rb+.341*cap1.gb-.67;
   var collision=vec3f(.0);
   if(c.aux[2].w>.01){
      let source=c.aux[2];
      if(night){
         if(source.z<6.){
            collision=nordLaunchWake(p.xz-source.xy,source.w,t,noise,slope);
         }else{
            collision=nordPatrolWake(nordPlaningCoordinates(p.xz,source),source,t,noise);
         }
         let sx=vec2f(.071,.0);
         slope+=vec2f(nordPlaningY(p.xz+sx,source)-nordPlaningY(p.xz-sx,source),
                      nordPlaningY(p.xz+sx.yx,source)-nordPlaningY(p.xz-sx.yx,source))*7.04225;
      }else{
         collision=nordWakeMask(p.xz,source,t,noise);
         slope+=nordRise(p.xz,source);
      }
      if(fjord){
         let stern=nordWakeMask(p.xz,c.aux[0],t,noise);
         let port=nordWakeMask(p.xz,c.aux[1],t,noise);
         let aft=nordWakeMask(p.xz,c.aux[4],t,noise);
         collision=max(collision,.83*max(max(stern,port),aft));
      }
   }
   if(farm){
      let ship=c.aux[3];
      let spec=c.aux[4];
      if(ship.w>2.&&spec.y>.001){
         let d=p.xz-ship.xy;
         let fwd=vec2f(sin(ship.z),cos(ship.z));
         let right=vec2f(fwd.y,-fwd.x);
         let coord=vec2f(dot(d,right),dot(d,fwd));
         // Two propeller races, with foam advected in the water frame.
         // A camera at hub height is hundreds of metres away: wavelengths
         // of a few metres must survive the pixel footprint out there.
         let y=ship.w*.5-coord.y;
         let along=y/ship.w;
         let axis=max(.31,spec.x*.358);
         let age=max(.0,y-ship.w)/max(.1,spec.y);
         let drift=y-t*spec.y*.836;
         let st=vec2f(coord.x*.0347,drift*.0191);
         let swell=tex(st+vec2f(.217,.261));
         let eddy=tex(st*3.017-.116*swell.rb);
         let fleck=tex(st*6.413-.164*eddy.rg);
         let curl=clamp(.731*swell.r+.51*eddy.b+.38*fleck.g-.81,-.38,.38);
         let broken=smoothstep(.259,.744,.327*eddy.r+.24*swell.b+.317*fleck.b+.116*cap0.r);
         let flecks=sat(.09+1.079*broken+.267*noise.y);
         let u=abs(coord.x+(.66+min(4.,age)*.843)*curl);
         let race=abs(u-axis-.041*age*spec.y);
         let width=.783+axis*.243+age*.337;
         let jet=exp2(-s2(race/width));
         let hull=smoothstep(-.043,.18,along)*(1.-smoothstep(.698,1.161,along));
         let wash=smoothstep(.814,1.089,along)*exp(-age*.176);
         let weave=exp2(-s2(u/(axis*1.166+.617*age)))*smoothstep(.061,1.417,age);
         let stern=wash*(1.019*jet+.521*weave)*(.691+.73*flecks+.35*curl);
         // The surface outside the exhaust is a succession of diverging
         // crests. The narrow, coherent bow shoulder falls away rapidly.
         let outer=u-axis-.323*y;
         let fronts=sin(.63*y-.417*u+3.26*curl);
         let head=exp2(-s2((outer+.89*fronts)/(1.137+.031*max(.0,y))));
         let kelvin=smoothstep(-.021,.17,along)*exp(-age*.215);
         let brokenCrests=(.376+.36*flecks+.183*fronts)*head*kelvin;
         let pad=1.-smoothstep(-.02,.08,max(abs(coord.x)/spec.x,abs(coord.y)/ship.w)-.5);
         let gain=smoothstep(.0,5.,spec.y);
         let froth=1.13*hull*jet+stern+brokenCrests;
         collision=gain*vec3f(max(.0,froth),pad,.31*hull*jet);
         let bands=exp2(-s2((outer+1.43)/(2.17+.051*max(.0,y))));
         let ripples=.047*bands*cos(1.71*outer+1.946*fronts)*kelvin;
         slope+=right*(.121*head*kelvin*fronts+ripples+.106*wash*jet*curl)*sign(coord.x)*gain;
      }
      let spacing=vec2f(431.,459.);
      let cell=round(p.xz/spacing);
      if(abs(cell.x)<=4.&&cell.y>=-5.&&cell.y<=1.&&(cell.y<1.||abs(cell.x)>1.)){
         let local=p.xz-cell*spacing;
         let rad=length(local);
         let taper=exp(-max(.0,rad-5.)*.46);
         collision+=vec3f(taper*.881,exp(-max(.0,rad-5.)*.43)*.67,.0);
         slope+=normalize(local+vec2f(.001))*taper*.12*cos(3.9*rad-4.62*t);
      }
   }
   if(night && c.aux[3].w>3.5){
      let rim=nordBreakers(p.xz);
      let offset=vec2f(.073,.0);
      slope+=vec2f(nordBreakers(p.xz+offset).x-rim.x,nordBreakers(p.xz+offset.yx).x-rim.x)/.073;
      let surf=tex(p.xz*.069+vec2f(.019,.213)*t+cap0.br*.149);
      let white=smoothstep(.23,.749,.257*cap0.r+.417*surf.r+.327*cap1.b);
      collision=vec3f(rim.y*(.719+.741*white),.0,rim.z*.631);
   }
   let n=normalize(vec3f(-slope.x,1.,-slope.y));
   let vis=sat(dot(v,n));
   let sun=c.sun.xyz;
   let key=max(c.key.xyz,vec3f(.001));
   let sourceLight=shadow(p,n,rand);
   let L=reflect(-v,n);
   let facing=sat(dot(L,sun));
   let mu=sat(dot(n,sun));
   let fw=.02037+.97963*p5(1.-vis);
   let air=mix(c.sky.xyz,c.horizon.xyz,exp(-max(.0,L.y)*5.48));
   let skyidx=select(6,5,c.sky.b<.116);
   let skyHdr=probe(L,skyidx,.1-atan2(c.sun.x,c.sun.z)/TAU,3.267+1.6*mm);
   let skyTerm=air*(.577+.663*skyHdr/(1.+skyHdr*.241));
   let skyGlare=key*(.052*exp2((facing-1.)*39.)+.32*exp2((facing-1.)*273.));
   let rim=mix(.147,1.,smoothstep(-.091,.082,L.y));
   var specular=(skyTerm+skyGlare)*rim;
   let footprintRough=smoothstep(.009,.663,footprint);
   let specWidth=mix(2111.,108.,footprintRough);
   let focus=clamp(specWidth*.0127,1.,23.);
   let gleam=exp2((facing-1.)*specWidth)*focus;
   let glints=(.69+.739*cap2.r)*gleam*sourceLight*mu;
   specular+=key*glints;
   let towardSun=sat(dot(-v,sun));
   let lit=smoothstep(-.348,.788,p.y/max(.1,scale)+.33*(cap0.g-.5));
   let crest=lit*(.5+.54*sat(.89+.41*slope.y))*(.36+.84*towardSun);
   let trans=pow(towardSun,3.)*crest*sourceLight;
   var floorColor=mix(vec3f(.0019,.0097,.0143),vec3f(.014,.067,.089),.29+crest*.48);
   let iris=mix(vec3f(.052,.211,.183),vec3f(.047,.154,.173),sat(1.37*(1.-scale)));
   let veil=mix(1.,.293,step(.0,.54-k));
   let opal=iris*trans*key/(1.3+key)*veil;
   let dark=mix(.349,1.,sourceLight);
   if(harbor){floorColor=mix(floorColor,vec3f(.026,.093,.117),.68);}
   let under=floorColor*(.441+.51*mu+.285*broad.r)*dark+opal;
   var out=mix(under,specular,fw)*(.82+.21*sourceLight);
   out+=.018*key*glints;
   let bubble=tex(uv*.169-.123*cap0.bg+vec2f(.017,-.071)*t);
   let traceFoam=tex(uv*.597-.146*bubble.rg+.046*cap1.gb+vec2f(.02,-.058)*t);
   let swash=tex(uv*1.173+vec2f(.041,-.028)*t-.158*traceFoam.br);
   let gaps=1.-smoothstep(.009,.166,traceFoam.a);
   let lace=1.-smoothstep(.023,.132,swash.a);
   let cells=.341*traceFoam.r+.213*traceFoam.b+.211*swash.g+.214*cap2.b;
   let crestFoam=(1.471*sea.a+.738*chop.a+.166*(1.-smoothstep(.22,.48,det)))*smoothstep(.25,1.04,k);
   let rifts=smoothstep(.22,.72,cap1.g*.22+.56*traceFoam.r+.22*bubble.b);
   let trails=collision.x*(.58+.21*rifts+.697*(bubble.r-.48))+.119*collision.z;
   let density=max(crestFoam,trails);
   let visible=smoothstep(.216,.732,density+.151*(bubble.b-.5));
   let f=visible*(.257+.743*smoothstep(.347,.556,cells+.137*gaps));
   let fizz=smoothstep(.031,.61,density)*(.095+.642*gaps+.51*lace)*(.81+.26*noise.y);
   let foam=sat(f+fizz*(1.-.33*f));
   let foamSurf=(c.horizon.rgb*.614+vec3f(.139,.176,.241)+key*(.083+.093*mu)*sourceLight);
   let diffuse=foamSurf*(.531+.529*cells+.053*lace)*mix(.63,1.,sourceLight);
   out=mix(out*(1.-.411*collision.y),diffuse,foam);
   if(night){
      let search=c.aux[0];let beamAxis=c.aux[1];
      let delta=p-search.xyz;
      let along=dot(delta,beamAxis.xyz);
      let range0=search.w+along*beamAxis.w;
      let q0=length(delta-along*beamAxis.xyz)/max(.001,range0);
      let cone=s2(1.-smoothstep(.277,1.486,q0))*step(.0,along);
      let aim=max(.0,dot(n,-normalize(delta)));
      let gleam=pow(max(.0,dot(L,-normalize(delta))),221.);
      let moonColor=vec3f(.489,.789,.927);
      let deepColor=vec3f(.328,.476,.538);
      let current=vec3f(.03,.121,.147)*min(.313,crest*.123)*sat(.317+p.y*.63);
      out=out*mix(deepColor,moonColor,foam*.72)+current*(1.-foam);
      out+=vec3f(.761,.849,.881)*(aim*.517+gleam*4.97+.39*foam)*cone;
      let spot=c.aux[4].yzw;
      let glint=pow(max(.0,dot(L,normalize(spot-p))),143.);
      let tone=select(vec3f(.275,.438,.527),vec3f(.826,.39,.117),c.aux[3].w>3.5);
      let gain=select(.075,.816,c.aux[3].w>3.5);
      out+=tone*glint*gain*exp(-.027*length(spot-p))*(1.-foam);
   }
   let gloss=mix(.183+.117*footprintRough,.696,foam);
   return GBuffer(vec4f(min(vec3f(92.),max(out,ZERO)),mix(.64,.066,foam)),vec4f(.5+.5*n,gloss));
}

fn nordWall(p:vec3f,n:vec3f,v:vec3f,uv:vec2f,scale:f32)->GBuffer{
   let point=p/scale;
   let rockA=rock(point*vec3f(.0059,.0038,.0047),n,13);
   let rockB=rock(point*vec3f(.0239,.0163,.0317),n,12);
   let st=point.xy+.617*point.zy;
   let color=tex(st*vec2f(.00147,.00214));
   let detail=tex(st*vec2f(.0097,.0049)+.027*color.rb);
   let scree=tex(st*vec2f(.0317,.0219)+.017*detail.bg);
   let dust=tex(st*vec2f(.162,.091)+.013*scree.gb);
   let height=point.y+54.*(color.b-.5)+25.*(detail.g-.5);
   let face=normalize(n+1.371*rockA.d+1.271*rockB.d);
   let slope=n.y+rockA.d.y*.64+.169*(detail.b-.5);
   let meadow=(1.-smoothstep(329.,661.,height))*(.21+.79*smoothstep(.331,.941,slope));
   let thickets=smoothstep(.132,.711,.633*scree.r+.231*dust.b+.126*detail.b);
   let pine=vec3f(.053,.081,.071)*(.45+.93*thickets);
   let seam=.657+.69*color.g+.991*rockA.z+.61*rockB.z;
   let slate=mix(vec3f(.109,.108,.107),vec3f(.227,.194,.164),color.b)*clamp(seam,.31,1.8);
   let stone=mix(slate,pine,sat(meadow*1.17));
   // Spring snow hangs in the upper gullies and on shelves, not bare faces.
   let snowH=height+133.*(.46-uv.x)+161.*(.53-detail.b)+78.*(.54-scree.g);
   let snowLine=.126+.516*(1.-smoothstep(321.,991.,height));
   let flakes=.247*(dust.b-.5)+.163*(scree.r-.5)-.36*rockA.z;
   let catchment=smoothstep(snowLine-.081,snowLine+.073,slope+flakes);
   let snow=smoothstep(286.,516.,snowH)*catchment;
   let crest=mix(stone,vec3f(.698,.771,.817),snow);
   let cut=(.031+.979*uv.y)*sat(dot(face,c.sun.xyz));
   let bounce=mix(c.horizon.xyz,c.sky.xyz,.27+.471*face.y);
   let blueLight=vec3f(.061,.112,.187)+bounce*.361;
   let radiance=crest*(.313*c.key.xyz*cut+blueLight)*(.307+.93*uv.x);
   return GBuffer(vec4f(radiance,.0),vec4f(.5+.5*face,.917));
}

fn nordSeam(t:f32,w:f32,g:f32)->f32{
    return 1.-smoothstep(w-.48*g,w+.55*g,abs(t));
}
fn nordDye(style:f32,x:f32)->vec3f{
    let dx=max(.0001,fwidth(x));
    let cream=vec3f(.791,.631,.391);
    let madder=vec3f(.294,.031,.013);
    let woad=vec3f(.032,.076,.104);
    let ochre=vec3f(.437,.227,.072);
    if(style<.5){
        // Three broad bolts of madder wool, separated by lighter undyed yarn.
        let stripe=nordSeam(abs(x)-.299,.079,dx);
        let edge=nordSeam(abs(x)-.453,.009,dx);
        return mix(madder,cream,max(stripe,edge));
    }
    if(style<1.5){
        let border=nordSeam(abs(x)-.343,.081,dx);
        let line=nordSeam(abs(x)-.232,.008,dx);
        return mix(mix(woad,cream,.041),cream*.531,max(line,border));
    }
    if(style<2.5){
        let border=nordSeam(abs(x)-.296,.151,dx);
        let line=nordSeam(abs(x)-.114,.011,dx);
        return mix(mix(ochre,madder,.573),cream*.62,max(line,border));
    }
    let bands=select(7.,5.,style>3.);
    let strip=nordSeam(fract(x*bands)-.5,.216,dx*bands);
    let dye=select(mix(woad,ochre,.067),mix(ochre,madder,.421),style>3.5);
    let tint=select(dye,mix(cream,ochre,.591),style>3.5);
    return mix(tint,cream*.811,strip);
}

fn nordFroth(p:vec3f,v:vec3f,n:vec3f,bubbles:f32,rand:f32,gloss:f32)->GBuffer{
    let sun=c.sun.xyz;let key=c.key.rgb;
    let lit=shadow(p,n,rand);
    let toward=sat(dot(-v,sun));
    let transmission=.061+.127*toward;
    let diffuse=(sat(dot(n,sun))*.106+transmission)*lit*key;
    let bright=c.horizon.rgb*.617+vec3f(.083,.121,.133)+diffuse;
    let crest=bright*(.591+.626*bubbles)*(.641+.358*lit);
    var out=crest;
    if(c.fx.w==102.){
        let lamp=c.aux[0];let aim=c.aux[1];
        let path=p-lamp.xyz;
        let y=dot(path,aim.xyz);
        let width=lamp.w+y*aim.w;
        let u=length(path-y*aim.xyz)/max(.001,width);
        let hit=s2(1.-smoothstep(.0,1.614,u))*step(.0,y);
        let gleam=select(.0,.093,gloss>.31);
        out*=vec3f(.713,.948,1.121)*1.163;
        out+=vec3f(.547,.713,.825)*gleam*(.269+.731*bubbles);
        out+=vec3f(.597,.717,.806)*hit*(.417+.289*bubbles);
    }
    return GBuffer(vec4f(out,.017),vec4f(.5+.5*n,gloss));
}
fn nordLace(p:vec3f,st:vec2f,v:vec3f,rand:f32,key:vec4f,lane:f32)->GBuffer{
    var n=normalize(cross(dpdx(p),dpdy(p)));
    if(dot(n,v)<0.){n=-n;}
    let t=c.eye.w;
    let uv=vec2f(st.x*key.x*.71-t*key.z*.91,st.y*1.617-t*.777+lane*.327);
    let roll=tex(uv*vec2f(.396,.461));
    let q=uv+.136*roll.br;
    let foam=tex(q*vec2f(1.09,1.21));
    let split=tex(q*vec2f(2.917,2.77)-.093*foam.rg);
    let heads=tex(q*vec2f(6.32,7.21)+.13*split.rb);
    let lace=.364*foam.g+.38*split.r+.256*heads.b;
    let bubbles=1.-smoothstep(.028,.231,split.a);
    let power=.23*roll.b+.66*lace+.18*bubbles;
    let broken=.041*(1.-smoothstep(.061,.191,foam.a));
    let opacity=smoothstep(.363,.662,power+broken-.033*lane-.115*st.y);
    let coverage=.341+.831*opacity;
    let alpha=coverage*(1.-smoothstep(.34,.99,st.y)*.511)*smoothstep(.0,.17,st.x);
    let windage=select(.0,.071-.012*lane+.013*st.y,c.fx.w==102.);
    if(.076*rand+.42*heads.g+.504*foam.b>alpha+windage){discard;}
    n=normalize(n+.446*(split.rgb-.5)+.46*(heads.brg-.5));
    let density=sat(.174+.489*opacity+.346*lace+.224*bubbles-.071*lane);
    return nordFroth(p,v,n,density,rand,.429);
}
// BODY
if(tag==108.){return nordLace(p,uv,v,rand,mo,prm.y);}
if(tag==109.){return nordFroth(p,v,n,.14+.72*s.ao,rand,.193);}
if(tag==110.){
   let thread=textile(spatial.zx*vec2f(.271,.61),7);
   let bright=max(.13,dot(n,c.sun.xyz))*shadow(p,n,rand);
   let direct=c.horizon.rgb*.21+bright*c.key.xyz*.127;
   let coat=a*direct*max(.31,1.+thread.z);
   return GBuffer(vec4f(coat,.0),vec4f(.5+.5*n,.879));
}
if(tag==103.){
   let j=prm.x;
   let t=uv+vec2f(j*.227,j*.19);
   let warp=tex(t*vec2f(.067,.041));
   let grain=nordSeam(uv.y,.039,.037);
   let line=vec2f(t.x+.731*t.y+.713*warp.b,t.y+.087*warp.r);
   let wood=textile(line*vec2f(.358,.273),7);
   let vein=tex(line*vec2f(.427,.791));
   let fleck=tex(line*vec2f(.593,2.733)+.019*vein.rg);
   let rich=.77+.333*warp.g+.798*wood.z+.39*(vein.g-.5)+.271*(fleck.r-.5);
   let tar=vec3f(.029,.019,.016);
   let bare=mix(vec3f(.217,.086,.036),vec3f(.061,.026,.014),sat(.42+.35*cos(j*2.7)));
   let ochre=vec3f(.441,.227,.051);
   let bluewood=vec3f(.021,.048,.067);
   var dye=bare;
   if(j==9.||j==13.){dye=ochre;}
   if(j==10.||j==12.||j==14.){dye=bluewood;}
   if(j==11.){dye=vec3f(.241,.036,.014);}
   let scratch=smoothstep(.633,.831,.431*vein.r+.41*fleck.g+.164*warp.b);
   let worn=mix(dye,bare,scratch);
   let shadowed=sat(.58+uv.y*.451);
   let broad=1.-smoothstep(.82,1.,uv.y);
   ao*=mix(.53,1.,broad)*mix(.71,1.,shadowed);
   let pressure=nordDisplace(p.xz,1.21,.167,c.eye.w);
   let tide=pressure.y+.277+warp.g*.137;
   let wet=1.-smoothstep(-.191,.298,p.y-tide-.137*fleck.r);
   a=mix(tar,worn,smoothstep(.016,.043,uv.y))*clamp(rich,.28,1.72)*(1.-wet*.44);
   n=normalize(n+basis*vec3f(.0,.158*wood.x+.057*(fleck.g-.5),.179*wood.y+.033*(vein.b-.5)));
   r=clamp(.489+.247*wood.w-.244*wet+.08*(fleck.g-.5),.164,.81);
   m=.048+.043*wet;
}
if(tag==104.){
   let style=prm.x;
   let st=q.xz;
   let wood=textile(st*vec2f(.371,.594)+style*.213,7);
   let grunge=tex(st*vec2f(.967,.714)+style*.313);
   let rr=length(st);
   let width=max(.0001,fwidth(rr));
   let band=max(nordSeam(rr-.794,.015,width),nordSeam(rr-.837,.009,width));
   let polar=atan2(st.x,st.y)+.248*style;
   let braid=nordSeam(rr-.421-.079*cos(5.*polar),.006,width);
   let tint=mix(a,vec3f(.553,.347,.137),max(band,braid)*.76);
   let grain=smoothstep(.712,.891,grunge.g+.193*wood.z);
   a=mix(tint,vec3f(.161,.069,.021),grain)*(.817+.351*grunge.b+.714*wood.z);
   n=normalize(n+basis*vec3f(wood.x,.0,wood.y)*.267);
   r=.62+.16*wood.w;
   ao*=mix(.45,1.,smoothstep(.32,.54,rr));
}
if(tag==106.){
   let style=prm.x;let phase=prm.y;
   let x=uv.x-.5;let u=abs(x);let y=uv.y;
   let grain=textile(uv*vec2f(5.383,4.811)+phase*.17,8);
   let fiber=textile(uv*vec2f(17.321,12.41)+phase*.21,9);
   let warm=tex(uv*vec2f(2.07,1.46)+phase*.261);
   let wool=tex(uv*vec2f(9.133,3.567)+phase*.316);
   let clothPatch=tex(uv*vec2f(4.139,7.77)+warm.rg*.031);
   let dx=max(.0001,fwidth(x));
   let dy=max(.0001,fwidth(y));
   let edge=min(min(y,1.-y)*.741,.5-u);
   let edge0=nordSeam(edge,.007,dx);
   let edge1=nordSeam(edge-.018,.0018,dx);
   let stain=1.-smoothstep(.012,.188,edge+.028*(wool.b-.5));
   let seams=15.*x+.033*(warm.g-.5);
   let cut=fract(seams)-.5;
   let flange=nordSeam(cut,.037,dx*15.);
   let seam=nordSeam(abs(cut)-.043,.009,dx*15.);
   let horizontal=nordSeam(fract(4.61*y+.153)-.5,.007,dy*4.61);
   let closeScale=1.-smoothstep(.0012,.012,dx);
   let stitches=sin(y*1844.7+seams*6.283)*closeScale;
   let bias=clamp(.991+.174*(warm.r-.5)+.23*(wool.b-.5)+.143*(clothPatch.g-.5)
                         +.342*grain.z+.412*fiber.z,.43,1.62);
   let weathering=clamp(.065+.083*(warm.b-.5)+.097*(wool.r-.5)+.089*grain.z,.0,.58);
   let tint=nordDye(style,x);
   let linen=vec3f(.636,.477,.316);
   let seal=max(edge0,edge1*.749);
   let selvedge=vec3f(.107,.064,.039);
   let dye=mix(mix(tint,linen,weathering),selvedge,seal*.76);
   let belt=nordSeam(y-.078,.015,dy);
   let motif=nordSeam(abs(y-.078)-.012*abs(cos(79.*x)),.0031,dy);
   let stripe=mix(vec3f(.093,.026,.007),vec3f(.419,.239,.064),motif);
   let isHero=style<.5;
   let area=vec2f(11.,4.7);
   let wovenGrid=vec2f(x,y+.008*sin(17.39*x)+.0017*warm.r)*area;
   let cord0=fract(wovenGrid)-.5;
   let cord1=cord0+vec2f(.083*cord0.y,.122);
   let uvWidth=area*vec2f(dx,dy);
   let ties=nordSeam(cord1.x,.013,uvWidth.x)*nordSeam(cord1.y,.123,uvWidth.y);
   let eyelet=nordSeam(length(cord0*vec2f(.617,1.)),.023,uvWidth.y);
   let reef=sat(ties+eyelet)*smoothstep(.096,.168,y)*(1.-smoothstep(.816,.912,y));
   let sailLine=abs(x)*.791;
   let cringle=nordSeam(y-sailLine-.18,.0021,dy);
   let clews=nordSeam(1.-y-.65*abs(x),.0028,dy);
   let thread=sat(.41*reef+.16*cringle+.17*clews);
   let foot=.847+.154*smoothstep(.0,.42,y);
   let tintShift=select(.793,1.,isHero);
   let color=mix(dye,stripe,belt*select(.82,.22,style>.5))*(1.-thread)*foot*tintShift;
   a=color*bias*(1.-.221*stain-.157*flange-.226*seam-.137*horizontal+.045*flange*stitches);
   let raised=sign(cut)*seam;
   let d0=.221*grain.xy+.167*fiber.xy+vec2f(.16*raised,.0)*closeScale;
   n=normalize(n+basis*vec3f(d0,.0));
   let light=sat(-dot(sun,n));
   let thin=.090+.028*(wool.r-.5)+.019*(warm.b-.5);
   let back=thin*(.567+.58*light)*(1.-.317*flange-.547*seal);
   let trans=shadow(p,-n,rand);
   radiance+=a*c.key.rgb*back*(.27+.73*trans);
   r=.837;m=.012;
}
if(tag==107.){
   let stripe=nordSeam(uv.y-.499,.113,max(.001,fwidth(uv.y)));
   a=mix(a,vec3f(.623,.427,.167),stripe);
   radiance+=a*c.key.rgb*.117;
}

if(tag==102.){return GBuffer(vec4f(a*.31,.0),vec4f(.5+.5*n,.941));}
if(tag==101.){return nordWall(p,n,v,uv,prm.x);}
if(tag==100.){return nordOcean(q,p,v,prm,rand);}
if(tag==111.){
    // Weathered bolts of flax. Seams, reef bands and hanging reef points
    // are tied to the moving cloth, including the two triangular jibs.
    let x=uv.x;let y=uv.y;let h=1.-y;
    let dimensions=mo.xy;
    let texCoord=uv*dimensions;
    let wave=tex(texCoord*vec2f(.117,.173)+prm.y*.218);
    let weather0=tex(texCoord*vec2f(.046,.089)+prm.y*.141);
    let broad=tex(texCoord*vec2f(.373,.214)+.17*wave.rg);
    let canvas=textile(texCoord*.471,8);
    let fineLinen=textile(texCoord*1.79,9);
    let x0=select(texCoord.x/.564,dot(q.yz,vec2f(.567,.826))/.731,mo.w>.5);
    let seam0=fract(x0+.018*weather0.b)-.5;
    let dx=max(.0001,fwidth(x0));
    let dy=max(.0001,fwidth(y));
    let seam=nordSeam(seam0,.023,dx);
    let selvedge=nordSeam(min(min(x,1.-x)*1.61,min(y,1.-y)),.016,dy);
    let cringle=nordSeam(abs(x-.5)-(.537-.127*h),.009,dx*.026);
    let cordage=fract(vec2f(.711*texCoord.x,y*4.137+.033));
    let segment=nordSeam(abs(cordage.x-.517)-.063*(1.-cordage.y),.016,fwidth(cordage.x));
    let short=nordSeam(cordage.y-.429,.112,fwidth(cordage.y));
    let tab=nordSeam(length(cordage-.526),.041,fwidth(y)*4.137);
    let reef=select(.0,sat(tab+short*segment),mo.w<.5&&y>.21&&y<.83);
    let horizontal=nordSeam(cordage.y-.546,.021,fwidth(y)*4.137)*select(.0,1.,y>.21&&y<.83);
    let aged=1.-smoothstep(.0,.22,y+.074*(wave.r-.5)+.021*(broad.g-.5));
    let warmShade=weather0.r*.067+(wave.g-.5)*.084+(broad.b-.5)*.063;
    let dye=mix(vec3f(.741,.637,.496),vec3f(.321,.237,.148),.139*aged+.21*selvedge);
    let stain=.967+warmShade+.11*canvas.z+.122*fineLinen.z;
    let layer=clamp(.19*seam+.29*cringle+.31*selvedge+.43*reef+.143*horizontal,.0,.76);
    a=dye*stain*(1.-layer);
    let fibre=.173*canvas.xy+.092*fineLinen.xy;
    n=normalize(n+basis*vec3f(fibre.x+.042*sign(seam0)*seam,fibre.y,.0));
    let t=sat(-dot(n,sun));
    let transmission=shadow(p,-n,rand);
    let bright=select(.079*(.36+.73*t),.112*(.71+.637*t),mo.w>.5);
    let through=(.431+.569*transmission)*bright;
    radiance+=a*c.key.xyz*through*(1.-.52*layer);
    m=.031;r=.786+.124*fineLinen.w;
}
if(tag==112.){
    if(prm.x>=2.5){
        // Oxide in the recesses of the turned brass, a brushed polished face.
        let brass=survey(spatial*2.347,n,basis,5);
        let patina=survey(spatial*5.721,n,basis,4);
        let spot=tex((spatial.xz+spatial.y*vec2f(.5,1.21))*4.41+patina.z*.013);
        let oxide=smoothstep(.637,.856,.71*spot.b+.251*spot.r+.287*patina.z);
        n=normalize(n+.161*brass.d+.116*patina.d);
        a=clamp(a*(1.+.448*brass.z+.137*patina.z),vec3f(.041),vec3f(.932));
        a=mix(a,vec3f(.042,.065,.037),oxide*.72);
        r=clamp(r+.25*brass.g+.093*patina.g+.171*oxide,.187,.644);
    }else{
        let plank=prm.x>.5&&prm.x<1.5;
        let outer=prm.x>1.5;
        var line=vec2f(q.y,q.x+.219*q.z);
        if(plank){line=spatial.zx;}
        if(outer){line=vec2f(atan2(q.z,q.x),length(q.xz)+.21*spatial.y);}
        line+=vec2f(.731*mo.x,.359*mo.x);
        let knots=tex(line*vec2f(.318,.749)+.271);
        line.y+=.091*knots.g+.047*knots.r;
        let cut=tex(line*vec2f(.691,4.717)+.037*knots.rb);
        let pores=textile(line*vec2f(.717,1.621)+cut.gb*.021,7);
        let grain=tex(line*vec2f(1.43,11.632)+.053*cut.bg);
        let rough=tex(line*vec2f(2.437,36.371)+grain.rg*.011);
        let grainY=.367*(grain.g-.5)+.37*(rough.r-.5)+.421*(cut.b-.5);
        let dis=select(.837,1.286,plank);
        let contour=grainY+dis*pores.z;
        let treatment=select(.318,.547,plank);
        a*=clamp(.983+contour,.24,1.692);
        r=clamp(treatment+.164*pores.w+.23*(knots.b-.5),.179,.816);
        var tangent=vec3f(.113*(rough.b-.5)+pores.x*.151,pores.y*.073,.041*(grain.b-.5));
        if(plank){tangent=tangent.xzy*1.527;}
        if(outer){
            let elbow=fract(line.x*1.909859+.239)-.5;
            let gap=nordSeam(elbow,.0041,max(.001,fwidth(line.x))*1.91);
            a*=1.-.53*gap;
            tangent+=vec3f(.063*q.z,.0,-.063*q.x)*sign(elbow)*gap;
        }
        let bump=basis*tangent;
        n=normalize(n+bump-n*dot(n,bump));
    }
}
if(tag==117.){
    // Weathered, curved courses. Quantised angular sectors close exactly
    // around each course of granite and the dressed stone frieze.
    let steep=smoothstep(.031,.731,length(q.xz));
    let rough=survey(spatial*.397,n,basis,2);
    let grain=survey(spatial*1.897,n,basis,13);
    let whitewash=survey(spatial*.273,n,basis,14);
    let p0=atan2(q.z,q.x);
    let row=p.y/.514;
    let i=floor(row);
    let phase=select(.0,.5,fract(.5*i)>.1);
    let k=round(mix(23.,31.,sat(1.-p.y/31.)));
    let st=vec2f(p0*k/TAU+phase,row);
    let u=fract(st)-.5;
    let edge=abs(abs(u)-.5);
    let w=nordSeam(edge.x,.013,min(.37,fwidth(st.x)));
    let t=nordSeam(edge.y,.024,min(.37,fwidth(st.y)));
    let gap=sat(w+t)*steep;
    let mask=tex(vec2f(p0*2.37,p.y*.0311)+rough.z*.026);
    let hair=tex(vec2f(p0*11.36,p.y*.0631)+mask.rg*.078);
    let worn=smoothstep(.571,.913,.537*mask.r+.371*hair.g-.44*whitewash.z-.39*rough.z);
    let wet=1.-smoothstep(5.47,11.31,p.y+1.93*(hair.g-.497));
    let hue=tex(floor(st)*.307).r;
    let change=.269*(hue-.5)+.43*(hair.b-.5)+.763*rough.z+.614*grain.z+.513*whitewash.z;
    let moss=vec3f(.041,.051,.033);
    let base=mix(a,vec3f(.127,.109,.081),.714*worn);
    a=mix(base,moss,.61*wet)*clamp(.887+change,.19,1.419)*(1.-.276*gap);
    n=normalize(n+prm.x*(.331*rough.d+.31*grain.d+.229*whitewash.d)+
      vec3f(.0,.139*sign(u.y)*t,.0));
    r=clamp(.664+.24*grain.g+.11*rough.g-.36*wet,.181,.819);
    m=.047;
}
if(tag==118.){
    let cliff=survey(spatial*.127,n,basis,13);
    let steep=survey(spatial*.617,n,basis,12);
    let grain=survey(spatial*1.931,n,basis,13);
    let wet=1.-smoothstep(.0,4.637,p.y+cliff.z*2.741);
    let top=smoothstep(.317,.877,n.y+steep.z);
    let salt=smoothstep(.139,.437,cliff.z+.431*grain.z);
    let wear=clamp(.741+1.147*cliff.z+.716*steep.z+.437*grain.z,.197,1.627);
    let moss=smoothstep(.046,.317,steep.z)*top*.413;
    a=mix(a,vec3f(.117,.137,.063),moss)*wear*(1.-.297*wet);
    a+=vec3f(.143,.147,.147)*salt*top;
    n=normalize(n+.837*cliff.d+.719*steep.d+.471*grain.d);
    r=clamp(.714-.221*wet+.166*grain.g+.11*cliff.g,.401,.817);
    m=.071;
}
if(tag==119.){
    let glare=pow(sat(dot(v,reflect(-sun,n))),9.);
    let splash=vec3f(.366,.479,.568)*(.711+.434*s.ao)+.24*glare*c.key.rgb;
    return GBuffer(vec4f(splash,.0),vec4f(.5+.5*n,.343));
}
if(tag==114.){
    // Wet painted metal, with rolled marks in the finish and narrow runnels.
    // Deep rubber and the raingear use the same wet lobe over different bases.
    let rain=spatial.xy+spatial.z*vec2f(.496,.413);
    let st=rain*vec2f(3.127,.37);
    let damp=tex(st+.067*detail.rb);
    let film=tex(st*vec2f(3.791,.91)-.047*damp.rb);
    let dots=tex(rain*11.37+.024*damp.bg);
    let metal=survey(spatial*.391,n,basis,5);
    let pits0=survey(spatial*2.091,n,basis,4);
    let mark=.68*metal.z+.527*pits0.z;
    let gloss=smoothstep(.327,.77,.47*damp.r+.417*film.r+.163*detail.g);
    let beads=smoothstep(.577,.789,dots.r+.18*mark)*smoothstep(.0,.47,gloss);
    let gain=prm.x;
    var dark=clamp(.731+gain*(1.31*mark+.731*(damp.b-.5))+.114*gloss,.217,1.127);
    var bump=.071*metal.d+.049*pits0.d;
    if(prm.y>1.5){
        let oil=survey(spatial*2.34,n,basis,10);
        let wool=survey(spatial*7.113,n,basis,9);
        bump+=.231*oil.d+.237*wool.d;
        dark+=.173*oil.z+.271*wool.z;
    }else if(prm.y>.5){
        let w=spatial.xz*vec2f(17.91,31.11);
        let p0=abs(fract(w)-.5);
        let p1=abs(fract(w+.5)-.5);
        let a0=vec2f(p0.x*.741+p0.y*.336,p0.y*.741-p0.x*.336);
        let a1=vec2f(p1.x*.741-p1.y*.336,p1.y*.741+p1.x*.336);
        let grate=nordSeam(min(length(a0*vec2f(3.,.61)),length(a1*vec2f(.61,3.))),.104,max(.001,fwidth(w.x)));
        bump+=basis*vec3f((p0.x-.25)*grate,.0,(p0.y-.25)*grate);
        dark+=.13*grate;
    }
    let offset=(vec3f(dots.r-.5,.0,dots.b-.5)*.167*beads+vec3f(damp.g-.5,film.g-.5,film.r-.5)*.044);
    n=normalize(n+bump+basis*offset);
    let wet=sat(.164+.687*gloss+.361*beads);
    a*=dark*(1.-.111*wet);
    r=clamp(r-.163*wet+.073*metal.g+.163*pits0.g,.119,.756);
    m=clamp(m+.061*wet,.044,.917);
}
if(tag==115.){
    let st=spatial.xy;
    let pane=q.xy+.5;
    let eye=transpose(basis)*v;
    let depth=eye.xy/max(.243,abs(eye.z));
    let image=pane+depth*.129;
    let haze=tex(st*vec2f(4.391,.19)+.071*mo.x);
    let rain=tex(st*vec2f(11.31,5.417)+.036*haze.rb);
    let distortion=(haze.g-.5)*.069+(rain.r-.5)*.033;
    let run=smoothstep(.647,.823,haze.r+.223*(rain.b-.5));
    let drops=smoothstep(.637,.766,rain.g+.079*haze.b);
    n=normalize(n+basis*vec3f(distortion,.117*(rain.b-.5),.0)*(.33+drops+run));
    let hull=sin(mo.x*3.926)*.5+.5;
    let crest=exp2(-s2((image.y-.931-.067*hull)*8.71));
    let dark=exp2(-s2((image.x-.029-.63*hull)*4.923));
    let cool=exp2(-s2((image.y-.18-.27*hull)*13.71));
    let glow=crest*(1.-dark)*(.327+.29*hull);
    let lit=select(.13,.41,abs(mo.y)>.5);
    let cabin=vec3f(.617,.277,.11)*glow+vec3f(.093,.329,.381)*cool*hull*.247;
    radiance+=lit*cabin*(1.+.117*rain.b);
    a*=vec3f(.237,.37,.417)*(.61+.64*hull);
    r=.121+.121*run+.083*drops;
    m=.311;
}
if(c.fx.w==102. && c.aux[3].w<1.5){
    let source=c.aux[0];let mode=c.aux[1];
    let path=p-source.xyz;
    let along=dot(mode.xyz,path);
    let diameter=source.w+mode.w*along;
    let hit=length(path-mode.xyz*along)/max(.001,diameter);
    let cosTheta=sat(dot(n,-normalize(path)));
    let factor=exp2(-1.36*s2(hit))*step(.0,along);
    let gain=vec3f(.551,.793,.863)*factor;
    radiance+=gain*(a*(.473+1.723*cosTheta)+.046*pow(1.-sat(dot(v,n)),3.)+.027);
}
if(tag==116.){
    // Stepped glass and mirrored reflector. The source overexposes when seen on axis.
    let polar=q.xz;
    let rad=length(polar);
    let axis=normalize(ob.m[1].xyz);
    let front=sat(dot(axis,v));
    let delta=fract(rad*19.7)-.5;
    let ridge=nordSeam(delta,.09,max(.001,19.7*fwidth(rad)));
    let bulb=exp2(-s2(rad*3.1));
    let iris=1.-smoothstep(.873,1.,rad);
    let edge=iris*(1.-ridge*.372);
    let metal=vec3f(.138,.219,.264)*(1.-iris);
    let glow=vec3f(.737,.943,1.0)*(.731+3.717*pow(front,3.)+11.7*pow(front,17.));
    let zone=glow*(.136+.472*edge+bulb);
    return GBuffer(vec4f(zone+metal,.334),vec4f(.5+.5*n,.311));
}
if(tag==113.){
    let grain=textile(q.zy*vec2f(.231,.147),7);
    let worn=tex(q.zy*vec2f(.136,.314));
    let split=tex(q.zy*vec2f(.991,2.77)+.013*worn.bg);
    let salt=smoothstep(.71,.91,.67*split.r+.33*worn.b);
    let wet=1.-smoothstep(.31,1.72,p.y+.36*(split.b-.5));
    a=mix(a,vec3f(.251,.138,.061),salt)*max(.31,1.+grain.z+.34*(worn.r-.5))*(1.-.38*wet);
    n=normalize(n+basis*vec3f(.0,.273*grain.y,.213*grain.x));
    r=clamp(.578+.233*grain.w-.321*wet,.129,.791);
}
