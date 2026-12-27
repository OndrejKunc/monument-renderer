@group(0) @binding(11) var turbulence:texture_3d<f32>;
fn vapour(p:vec3f)->vec4f{return textureSampleLevel(turbulence,smoothRep,fract(p),0.);}
fn intersectBox(ro:vec3f,rd:vec3f,low:vec3f,high:vec3f,lim:f32)->vec2f{
 let inv=vec3f(1.)/rd;
 let a=(low-ro)*inv;let b=(high-ro)*inv;
 let start=max(.0,vmax(min(a,b)));
 let end=min(lim,-vmax(-max(a,b)));
 return vec2f(start,end);
}
fn smelt(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
 let ro=c.eye.xyz;
 let cut=intersectBox(ro,rd,vec3f(-3.,.15,-3.),vec3f(5.,9.,3.),lim);
 let t=c.eye.w;
 var sum=ZERO;
 if(cut.x>=cut.y){return under;}
 let stepLen=(cut.y-cut.x)/37.;
 var trans=1.;
 for(var j=0;j<37;j++){
    let p=ro+rd*(cut.x+stepLen*(f32(j)+rand));
    let y=p.y-.336;
    let r=max(0.,y*.26+.39);
    let st=p-vec3f(.55+.16*y+.24*sin(.62*y+t*1.52),2.06*t,-.28);
    let rr=length(st.xz);
    if(rr<r*2.35){
        let s=vapour(st*.22);
        let b=vapour(st*.67+s.gbr*.061+vec3f(.0,-t*.19,t*.1));
        let f=.74*s.r+.26*b.g;
        let taper=(1.-smoothstep(.15,.77,rr/(r*2.35)));
        let density=smoothstep(.15,.82,f)*taper*(1.-smoothstep(3.,8.,y));
        let temp=exp(-max(.0,y)*.72)*(.32+.68*f);
        let burn=exp(-rr*2.8)*exp(-max(0.,y)*2.12)*smoothstep(.44,.8,f);
        let da=1.-exp(-density*stepLen*1.53);
        let metal=vec3f(1.,.165,.009);
        let col=vec3f(.022,.025,.052)+metal*temp*2.74+vec3f(1.,.52,.127)*burn*9.;
        sum+=trans*da*col;
        trans*=1.-da;
    }
 }
 return sum+trans*under;
}
fn anvilDensity(p:vec3f)->f32{
 let s=vapour(p*.43);
 let d=vapour(p*1.72+s.bgr*.043);
 let fall=abs(p.y-.52);
 let depth=.59*s.r+.22*s.g+.14*d.r+.05*d.a;
 let taper=smoothstep(.04,.31,fall);
 return sat((depth-.51-.234*taper+.36*(c.sky.w-1.11))*4.3)*(1.-taper);
}
fn overcast(ray:vec3f,rand:f32,background:vec3f)->vec3f{
 let y=ray.y;
 if(y<.003){return background;}
 let origin=vec3f(.33+c.eye.w*.0061+c.eye.x*.0001,0.,.39-.0011*c.eye.w+c.eye.z*.0001);
 let sun=c.sun.xyz;
 let dir=normalize(ray+vec3f(0.,.07,0.));
 let mu=max(.0,dot(ray,sun));
 let scatter=exp2((mu-1.)*7.);
 let peak=exp2((mu-1.)*39.);
 let stepLength=.585/(dir.y*26.);
 var begin=.226/dir.y;
 var tr=1.;
 var result=ZERO;
 for(var j=0;j<26;j++){
   let x=begin+(f32(j)+rand)*stepLength;
   let p=origin+x*dir;
   let density=anvilDensity(p);
   if(density>.0001){
     let ss=anvilDensity(p+sun*.048)*.94+anvilDensity(p+sun*.137)*1.22+anvilDensity(p+sun*.298)*1.74;
     let light=exp(-ss*1.39);
     let ambient=(.61*pow(p.y,.92)+.079)*mix(c.sky.xyz*1.51,c.horizon.xyz,.57);
     let rim=(.021+scatter*.12+peak*.394)*(.26+.74*light);
     let col=ambient*(1.-density*.3)+c.key.xyz*(light*.052+rim);
     let delta=1.-exp(-density*8.15*stepLength);
     result+=col*delta*tr;
     tr*=1.-delta;
   }
   if(tr<.017){break;}
 }
 return mix(background,background*tr+result,smoothstep(.006,.16,y));
}
fn columnOfSmoke(ro:vec3f,ray:vec3f,lim:f32,orig:vec3f,r:f32,heat:f32,seed:f32,rand:f32,base:vec3f)->vec3f{
 let center=ro-orig;
 let t=c.eye.w;
 let cut=intersectBox(center,ray,vec3f(-5.4,-.14,-4.)*r,vec3f(9.3,15.,4.)*r,lim);
 if(cut.x>=cut.y){return base;}
 let stepLen=(cut.y-cut.x)/33.;
 var trans=1.;
 var result=ZERO;
 for(var j=0;j<33;j++){
    let p=(center+ray*(cut.x+(f32(j)+rand)*stepLen))/r;
    let h=p.y;
    let wind=vec2f(.28*h+.015*h*h,-.094*h);
    let st=p-vec3f(wind.x,1.05*t,wind.y);
    let a=vapour(st*.11+seed);
    let b=vapour(st*.37+a.brg*.067);
    let f=a.r*.63+a.b*.19+b.r*.18;
    let rr=length(st.xz+(a.bg-.5)*.51);
    let taper=1.-smoothstep(.021,.91,rr/(1.37+.31*h));
    let column=smoothstep(.15,.83,taper*(.17+.58*f+1.18*f*f));
    let density=column*(1.-smoothstep(8.,14.,h));
    let temp=exp(-h*.476)*(.72+.68*f);
    let flames=smoothstep(.485,.78,f-.072*h)*taper*heat;
    let da=1.-exp(-density*stepLen*1.72/r);
    let sky=vec3f(.017,.026,.057)*(1.43-density);
    let flameColor=vec3f(1.,.139,.027)*temp*heat*(.84+8.3*flames)+vec3f(1.,.67,.147)*flames*3.1;
    let color=mix(sky+flameColor,c.fog.rgb,1.-exp(-cut.x*c.fog.w*.76));
    result+=trans*da*color;
    trans*=1.-da;
    if(trans<.011){break;}
 }
 return result+trans*base;
}
