@group(0) @binding(8) var directTex:texture_2d<f32>;
@group(0) @binding(9) var normalsTex:texture_2d<f32>;
@group(0) @binding(10) var distanceTex:texture_depth_2d;
fn cloud(q:vec2f)->f32{
 let a=textureSampleLevel(field,smoothRep,.067*q,0.);
 let b=textureSampleLevel(field,smoothRep,.223*q+.48*a.rb,1.);
 return a.r*.50+.18*a.b+.24*b.r+.08*b.b;
}
fn skyColor(ray:vec3f,rand:f32)->vec3f{
 let y=ray.y;
 let s=dot(ray,c.sun.xyz);
 if(c.fx.z>0.){
    let st=ray.xy/(.48+abs(ray.z))+.29*ray.zx;
    let mist=cloud(st*1.6+vec2f(c.eye.w*.035,0.));
    let beam=sat(s);
    return c.sky.rgb*.36+c.horizon.rgb*(.18+1.6*pow(beam,6.))*mist+c.key.rgb*c.sun.w*exp(-16.*(1.-s));
 }
 let t=c.eye.w;
 var sky=mix(c.sky.xyz,c.horizon.xyz,exp(-max(.0,y)*5.85));
 let blendSky=smoothstep(-.07,.21,y);
 let shift=.1-atan2(c.sun.x,c.sun.z)/TAU;
 let index=select(6,5,c.sky.b<.116);
 let data=probe(ray,index,shift+t*.000317,1.017);
 let envLight=mix(c.horizon.xyz,c.sky.xyz,smoothstep(.03,.61,y));
 let phaseLuma=max(1.,vmax(data)*.28);
 let photographic=(data*.77/phaseLuma+vec3f(.22))*envLight*1.863;
 sky=mix(sky,photographic,blendSky*.547);
 sky*=.28+.72*smoothstep(-.2,.01,y);
 let theta=acos(clamp(s,-1.,1.));
 if(c.horizon.w>0.){
    let uv=ray.xy/(.25+abs(ray.z));
    for(var k=0;k<3;k++){
       let jitter=uv*(180.+f32(k)*229.);
       let seed=h2(floor(jitter));
       let lt=pow(1.-min(1.,length(fract(jitter)-.5)*1.8),6.);
       sky+=vec3f(.7,.82,.97)*step(.98,seed)*lt*1.35*c.horizon.w;
    }
 }
 let bright=c.key.rgb;
 let glow=exp(-theta*8.6);
 sky+=bright*(.08*glow+.26*exp(-theta*43.))*c.sun.w;
 sky+=bright*max(.0,c.sun.w)*4.3*(1.-smoothstep(.009,.010,theta/max(.0001,c.sun.w)));
 if(c.sky.w>1.10){return overcast(ray,rand,sky);}
 if(c.sky.w>0.){
    let st=ray.xz/(.079+max(.0,y))+.1*ray.xy+vec2f(.009*t,.002*t);
    let cl=cloud(st);
    let weight=smoothstep(.615-.155*c.sky.w,.874-.28*c.sky.w,cl)*smoothstep(-.025,.11,y);
    let warm=bright*(1.-smoothstep(.36,.79,cl))*(.023+.3*glow);
    sky=mix(sky,(c.horizon.rgb*.79+c.sky.rgb*.44)*(1.33-cl)+warm,weight*.87);
 }
 return sky;
}
fn air(p:vec3f,dir:vec3f,len:f32,rand:f32)->vec3f{
 let reach=min(len,1.9/max(.00001,c.fog.w));
 let mu=dot(c.sun.xyz,dir);
 var scatter=ZERO;
 if (c.fx.y>0.){
    let stepLen=reach/14.;
    var total=0.;
    let phase=.035+.65*pow(max(0.,mu),8.);
    for(var j=0;j<14;j++){
        let dx=(f32(j)+rand)*stepLen;
        let x=c.eye.xyz+dx*dir;
        let illum=testShade(x);
        total+=illum*exp(-1.25*dx*c.fog.w);
    }
    scatter=total*stepLen*c.fog.w*phase*c.fx.y*c.key.rgb;
 }
 for(var k=0;k<6;k++){
   let point=c.lamps[2*k];
   let energy=c.lamps[2*k+1];
   if(energy.w>0.){
     let along=clamp(dot(point.xyz-c.eye.xyz,dir),0.,len);
     let closest=c.eye.xyz+dir*along-point.xyz;
     let dd=dot(closest,closest);
     let rad=point.w;
     scatter+=energy.xyz*(energy.w*rad)*exp(-along*c.fog.w)*(.1/(dd+s2(rad)*1.35)+.052/(dd+s2(rad)*.06));
   }
 }
 return scatter;
}
fn beam(ray:vec3f,lim:f32,src:vec3f,axis:vec3f,angle:f32,lengthMax:f32,base:f32)->f32{
 let c0=dot(axis,ray);
 let sign0=src-c.eye.xyz;
 let x=dot(sign0,ray);
 let y=dot(sign0,axis);
 let rayTime=clamp((x-y*c0)/max(.0001,1.-c0*c0),.0,lim);
 let h=clamp(rayTime*c0-y,0.,lengthMax);
 let r=h*angle+base;
 let p=sign0+axis*h;
 let q=dot(p,ray);
 let dd=dot(p,p)-q*q;
 let f=clamp((lim-q+r*.7)/(r*1.4),0.,1.)*smoothstep(.0,2.*r,q);
 return f*max(.0,1.-h/lengthMax)*(.82*exp(-dd/(r*r))+.18*exp(-dd/(5.2*r*r)))/(.73+r*.22);
}
fn floodlights(ray:vec3f,lim:f32)->vec3f{
 var out=ZERO;
 let t=c.eye.w;
 for(var j=0;j<12;j++){
    let angle=f32(j)*TAU/12.;
    let st=vec2f(sin(angle),cos(angle));
    let p=vec3f(st.x*65.,.12,st.y*49.);
    let b=angle+.41*sin(2.35*t+angle*3.);
    let tilt=.38+.25*cos(1.33*t+angle*4.);
    let dir=normalize(vec3f(-sin(b)*tilt,1.,-cos(b)*tilt));
    let w=beam(ray,lim,p,dir,.048,117.,.51);
    let col=select(vec3f(.15,.43,1.),vec3f(1.,.62,.24),j%3==0);
    let lim0=length(c.eye.xyz-p);
    let sc=exp(-.009*lim0);
    out+=col*w*.39*sc;
    let hit=beam(ray,lim,vec3f(16.9*st.x,1.24,16.9*st.y),normalize(vec3f(st.x*.526,.91,st.y*.526)),.0135,96.,.149);
    out+=mix(col,vec3f(.57,.631,.89),.267)*hit*.076;
 }
 return out*c.aux[1].w*c.aux[1].z;
}

fn cirque(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
 let ro=c.eye.xyz;
 let cut=intersectBox(ro,rd,vec3f(-34000.,-3100.,-34000.),vec3f(34000.,-970.,34000.),lim);
 let cloudiness=c.aux[4].x;
 if(cut.x>=cut.y||cloudiness<=0.){return under;}
 let stepLen=(cut.y-cut.x)/23.;
 var trans=1.;
 var result=ZERO;
 for(var j=0;j<23;j++){
   let x=cut.x+stepLen*(f32(j)+rand);
   let pos=ro+rd*x;
   let y=abs(pos.y+2140.)/1170.;
   let st=(pos+vec3f(9.4*c.eye.w,0.,0.))*.000077;
   let a=vapour(st);
   let b=vapour(st*4.44+a.brg*.042);
   let f=a.r*.54+.24*a.b+.22*b.r-y*y*.28;
   let d=smoothstep(.24,.74,f-.12+cloudiness*.14)*(1.-smoothstep(.39,1.,y));
   if(d>.001){
     let sun=exp(-.415*vapour(st+c.sun.xyz*.044).g);
     let shine=sun*smoothstep(-2600.,-1210.,pos.y);
     let color=mix(c.fog.rgb*.64,vec3f(.57,.631,.756)+.091*c.key.rgb,shine);
     let op=1.-exp(-.0038*stepLen*cloudiness*d);
     result+=trans*color*op;
     trans*=1.-op;
   }
 }
 return result+under*trans;
}
fn raid(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
 let ro=c.eye.xyz;
 let t=c.eye.w;
 var col=under;
 for(var j=0;j<7;j++){
    let ix=f32(j);
    let st=vec3f(-292.+ix*80.,16.,-156.+66.*cos(ix*12.1));
    let sign1=select(-1.,1.,j%2==0);
    let dir=normalize(vec3f(sign1*.65*sin(1.48*t+ix*3.91),.71+.38*sin(ix+1.12*t),.091+.23*cos(ix*5.31+t*1.6)));
    let signal=beam(rd,lim,st,dir,.021,870.,2.);
    col+=vec3f(.311,.494,.827)*signal;
 }
 for(var j=0;j<4;j++){
    let p=c.aux[j+1];
    let dt=p.w;
    let rise=smoothstep(-.044,.147,dt);
    if(dt>-.045){
       let wave=.91+.19*sin(18.*t+f32(j)*7.);
       let heat=(.46+1.38*exp(-1.66*max(.0,dt)))*wave*rise;
       let radius=(11.+4.36*f32(j))*(.14+.86*smoothstep(-.04,1.28,dt));
       col=columnOfSmoke(ro,rd,lim,p.xyz,radius,heat,f32(j)*.1641,rand,col);
    }
 }
 return col;
}
fn billow(ray:vec3f,lim:f32,rand:f32,src:vec3f)->vec3f{
 let t=c.eye.w-47.16;
 if(t<=0.){return src;}
 let ro=c.eye.xyz;let cut=intersectBox(ro,ray,vec3f(-5.3,.0,-3.63),vec3f(5.3,4.4,4.21),lim);
 if(cut.x>=cut.y){return src;}
 let step=(cut.y-cut.x)/23.;
 var trans=1.;var col=ZERO;
 for(var j=0;j<23;j++){
    let p=ro+ray*(cut.x+step*(f32(j)+rand));
    let age=max(.0,t-.058*abs(p.x));
    let noise=vapour((p-vec3f(.89,1.23,.3)*age)*.141);
    let turb=vapour(p*.256+noise.zxy*.13-age*.066);
    let q=noise.r*.66+turb.g*.34;
    let h=1.-smoothstep(.0,.37+.76*age+2.25*q,p.y);
    let front=smoothstep(.02,.471,age)*exp(-1.76*max(.0,age-.57));
    let bulk=(1.-smoothstep(.04,1.3,abs(p.z)/(age*1.62+.54)))*h*front;
    let a=smoothstep(.324,.764,q)*bulk*2.85;
    let fog=exp(-a*step);
    let hot=.613+1.57*testShade(p);
    col+=mix(vec3f(.194,.144,.123),vec3f(1.47,.969,.473),smoothstep(.016,2.1,p.y))*hot*(1.-fog)*trans;
    trans*=fog;
 }
 return src*trans+col;
}



fn daylight(ray:vec3f,lim:f32)->vec3f{
 let t=c.eye.w;
 var sum=ZERO;
 if(c.eye.y>106.){return ZERO;}
 let shine=c.aux[0].y;
 for(var j=0;j<12;j++){
    let angle=f32(j)*TAU/12.;
    let st=vec2f(sin(angle),cos(angle));
    let p=vec3f(st.x*31.25,1.42,st.y*31.25);
    let b=angle+1.19*sin(1.47*t+angle*2.);
    let tilt=.39+.253*cos(1.18*t+angle*3.);
    let dir=normalize(vec3f(sin(b)*tilt,1.,cos(b)*tilt));
    let w=beam(ray,lim,p,dir,.036,172.,.46);
    let col=select(vec3f(.083,.323,.921),vec3f(.808,.64,.331),j%3==0);
    sum+=col*w*.56*exp(-.009*length(c.eye.xyz-p));
 }
 return sum*shine*(1.-smoothstep(68.,106.,c.eye.y));
}
fn lithography(ray:vec3f,lim:f32,rand:f32)->vec3f{
 let ro=c.eye.xyz;
 let cut=intersectBox(ro,ray,vec3f(.083,.0,-.249),vec3f(.309,.119,.249),lim);
 if(cut.y<=cut.x){return ZERO;}
 let d=(cut.y-cut.x)*.0625;
 var value=.0;
 for(var j=0;j<16;j++){
    let p=ro+(cut.x+(f32(j)+rand)*d)*ray;
    let u=(p.x-.196)/(.008+.143*p.y);
    let z=p.z/(.173+.11*p.y);
    let slice=exp(-u*u*1.14)*(1.-smoothstep(.844,1.,abs(z)));
    let bloom=exp(-abs(u)*.391-abs(z)*1.58)*.113;
    let light=(.841+.141*cos(p.z*292.))*slice+bloom;
    value+=d*light;
 }
 return value*vec3f(25.,34.,121.)*c.aux[1].y;
}
fn rescue(ray:vec3f,lim:f32,rand:f32)->vec3f{
 let source=c.aux[0];let aim=c.aux[1];
 let tint=mix(vec3f(.39,.66,1.),vec3f(1.,.597,.267),c.aux[3].y);
 let x=beam(ray,lim,source.xyz,aim.xyz,aim.w,c.aux[3].z,source.w);
 let face=pow(sat(-dot(ray,aim.xyz)),24.);
 let d=length(source.xyz-c.eye.xyz);
 let lobe=pow(sat(dot(normalize(source.xyz-c.eye.xyz),ray)),101.);
 let alpha=exp(-d*c.fog.w*.64);
 let spot=tint*(x*(.556+2.73*face)+lobe*(.075+.28*face))*alpha;
 let a=c.aux[4].yzw;
 let w=normalize(a-c.eye.xyz);
 let soft=exp((dot(ray,w)-1.)*268.);
 return spot+vec3f(1.,.447,.177)*soft*.183*alpha;
}
fn hangarDoor(rd:vec3f,lim:f32,rand:f32,base:vec3f)->vec3f{
 let gap=c.aux[1].w*16.211;
 if(gap<.012){return base;}
 let ro=c.eye.xyz;
 let cut=intersectBox(ro,rd,vec3f(-18.,-3.18,-10.),vec3f(19.,9.67,18.632),lim);
 if(cut.x>=cut.y){return base;}
 let d=(cut.y-cut.x)/16.;
 var sum=.0;
 for(var j=0;j<16;j++){
   let p=ro+rd*(cut.x+d*(rand+f32(j)));
   let z=19.43-p.z;
   let h=p.y+z*.18;
   let x=p.x-z*.127;
   let blur=.061+z*.0371;
   let ray=1.-smoothstep(max(.0,gap-blur),gap+blur,abs(x));
   let roof=1.-smoothstep(8.7,9.71,h);
   let taper=exp(-z*.071);
   let particulate=vapour(p*.083+vec3f(17.,.0,-.071*c.eye.w));
   sum+=ray*roof*taper*particulate.r;
 }
 let into=pow(sat(dot(rd,c.sun.xyz)),12.);
 return base+vec3f(1.,.51,.18)*d*sum*(.011+.058*into);
}
fn beacon(ray:vec3f,lim:f32)->vec3f{
 let theta=(c.eye.w-4.141)*1.091-.317;
 let dir=normalize(vec3f(sin(theta),.076,cos(theta)));
 let src=vec3f(.0,294.5,.0);
 let ratio=length(c.eye.xyz-src);
 let one=beam(ray,lim,src,dir,.044,1857.,2.);
 let two=beam(ray,lim,src,vec3f(-dir.x,dir.y,-dir.z),.044,1817.,2.);
 let spread=pow(sat(abs(dot(dir,ray))),41.);
 let horizon=exp(-abs(ray.y)*13.2);
 let e=exp(-c.fog.w*min(716.,lim));
 let haze=vec3f(.081,.037,.017)*horizon;
 return (vec3f(.557,.761,1.)*(one+two)*(.884+.784*spread)*exp(-.000637*ratio)+haze)*smoothstep(122.,626.,lim)+
        vec3f(.063,.081,.124)*spread*e;
}

// Screen displacement estimated from the refractive-index gradient along a ray
// through the rising hot column. The stream and foreground rails stay sharp.
fn furnaceRefraction(xy:vec2i,ray:vec3f,lim:f32,orig:vec4f)->vec4f{
    let center=vec3f(.261,1.,.0);
    let len=dot(center.xz-c.eye.xz,ray.xz)/max(.001,dot(ray.xz,ray.xz));
    let p=c.eye.xyz+len*ray;
    let a=(1.-smoothstep(.21,1.173,length(p.xz-center.xz)))*smoothstep(.37,.88,p.y)*(1.-smoothstep(3.,5.04,p.y));
    if(a<.003||len<.0||lim<len+.21){return orig;}
    let v0=vapour(vec3f(p.x,.39*p.y-1.812*c.eye.w,p.z)*.73);
    let v1=vapour(vec3f(p.x,p.y-2.61*c.eye.w,p.z)*1.81+.17*v0.bgr);
    let d=(v0.rg*.73+.44*v1.gr-.585)*.0042*a*vec2f(textureDimensions(directTex,0)).y;
    let i=vec2i(floor(d))+xy;
    let f=fract(d);
    let h=mix(textureLoad(directTex,i,0),textureLoad(directTex,i+vec2i(1,0),0),f.x);
    let j=mix(textureLoad(directTex,i+vec2i(0,1),0),textureLoad(directTex,i+vec2i(1,1),0),f.x);
    return mix(h,j,f.y);
}
@fragment fn resolve(px:Pixel)->@location(0) vec4f{
 let uv=px.uv;let xy=vec2i(px.clip.xy);
 let d=textureLoad(distanceTex,xy,0);
 let nearp=world(uv,.7);
 let ray=normalize(nearp-c.eye.xyz);
 var pos=world(uv,d);
 var dist=length(pos-c.eye.xyz);
 let rand=ign(px.clip.xy+c.resolution.w*17.);
 var col=ZERO;
 if (d>=.99999995){
    dist=c.optics.w;
    col=skyColor(ray,rand);
 }else{
    var direct=textureLoad(directTex,xy,0);
    if(c.fx.w==16.){direct=furnaceRefraction(xy,ray,dist,direct);}
    let angles=textureLoad(normalsTex,xy,0);
    let n=normalize(angles.xyz*2.-1.);
    col=diffuseBounce(uv,pos,n,dist,rand,direct.rgb,direct.w);
    col=glossyBounce(pos,n,ray,dist,rand,angles.w,direct.w,col);
    let haze=1.-exp(-dist*c.fog.w);
    col=mix(col,c.fog.rgb,haze);
 }
 col+=air(pos,ray,dist,rand);
 if(c.fx.w==14.){col+=floodlights(ray,dist);}
 if(c.fx.w==16.){col=smelt(ray,dist,rand,col);}
 if(c.fx.w==23.){col=cirque(ray,dist,rand,col);}
 if(c.fx.w==26.){col=raid(ray,dist,rand,col);}
 if(c.fx.w==27.){col=billow(ray,dist,rand,col);}
 if(c.fx.w==28.){col=roseShafts(ray,dist,rand,col);}
 if(c.fx.w==29.){col=firebox(ray,dist,rand,col);}
 if(c.fx.w==30.){col=jetSteam(ray,dist,rand,col);}
 if(c.fx.w==31.){col=trail(ray,dist,rand,col);}
 if(c.fx.w==38.){col+=daylight(ray,dist);}
 if(c.fx.w==46.){col+=lithography(ray,dist,rand);}
 if(c.fx.w==53.){col+=rescue(ray,dist,rand);}
 if(c.fx.w==57.){col=hangarDoor(ray,dist,rand,col);}
 if(c.fx.w==76.){col+=beacon(ray,dist);}
 if(c.fx.w==77.){col=altarLight(ray,dist,rand,col);}
 // SCENE_LIGHT
 return vec4f(min(vec3f(64.),max(ZERO,col))*c.tick.z,1.);
}
