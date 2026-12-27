// Ray integrals through the firebox and wet steam. Distances are in metres.
fn firebox(ray:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
 let ro=c.eye.xyz;let cut=intersectBox(ro,ray,vec3f(-1.,-.66,-1.691),vec3f(1.,.952,-.071),lim);
 if(cut.x>=cut.y){return under;}
 let step=(cut.y-cut.x)/56.;
 let t=c.eye.w;
 var sum=ZERO;var tr=1.;
 for(var j=0;j<56;j++){
    let p=ro+ray*(cut.x+step*(f32(j)+rand));
    let y=p.y+.276;
    let st=p*vec3f(1.,.51,1.176)-vec3f(.194*t,1.518*t,.211*t);
    let b=vapour(st*.347+vec3f(.0,-t*.073,.0));
    let a=vapour(st*.834+b.zyx*.198+vec3f(t*.076,-t*.0161,.0));
    let v=vapour(st*2.39+a.grb*.13);
    let v2=vapour(st*4.31+v.gbr*.086+vec3f(.041,.0,-.17)*t);
    let noise=.515*b.r+.263*a.g+.162*v.b+.06*v2.r;
    let shape=smoothstep(-.171,.284,y)*.173;
    let plume=.061*sin(p.x*15.3+2.18*y+.436*sin(14.1*t))-.077*cos(p.z*8.371+3.163*y);
    let intensity=noise-y*.217+.713*plume+shape*.047-.143*max(.0,p.z+.596)-.019;
    let fire=smoothstep(.341,.582,intensity);
    let temperature=smoothstep(.406,.691,intensity);
    let white=smoothstep(.521,.739,intensity);
    let density=mix(.019,.83,fire)*smoothstep(.0,.51,-p.z-.089)*(.417+.64*smoothstep(-.11,.316,y));
    let da=1.-exp(-density*step*4.97);
    let tint=vec3f(.291,.017,.002)+mix(vec3f(2.42,.09,.007),vec3f(18.9,5.97,.347),temperature)*fire;
    let emissive=tint+vec3f(7.81,10.26,3.54)*white*white;
    sum+=tr*emissive*da;
    tr*=1.-da;
 }
 return sum+tr*under;
}

fn jetSteam(ray:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
 let t=c.eye.w-54.31;
 if(t<0.||c.aux[1].x<.001){return under;}
 let ro=c.eye.xyz;
 let cut=intersectBox(ro,ray,vec3f(-1.51,-.467,-.81),vec3f(2.1,2.4,1.31),lim);
 if(cut.x>=cut.y){return under;}
 var sum=ZERO;var trans=1.;
 let step=(cut.y-cut.x)/41.;
 for(var j=0;j<41;j++){
    let p=ro+ray*(cut.x+step*(f32(j)+rand));
    let r=length(p.xz);
    let a=atan2(p.x,p.z);
    let gap=c.aux[1].x;
    let travel=r-5.7*t;
    let profile=gap*.272+.193*max(r-.137,.0)+.0023;
    let st=p*vec3f(1.,1.45,1.)-vec3f(1.43*t,2.2*t,.91*t);
    let n1=vapour(st*.359);
    let n2=vapour(st*.904+n1.bgr*.151-.3*t);
    let n3=vapour(st*2.365+n2.rgb*.134+.783*t);
    let v=.559*n1.g+.315*n2.r+.126*n3.g;
    let path=gap*.423+.691*s2(max(.0,r-.121))+max(.0,r-.136)*(.622*(v-.44)+.151*sin(a*2.-.1));
    let diff=abs(p.y-path)/profile;
    let front=smoothstep(-.48,.06,-travel+v*.328-.25);
    let height=sat((1.55+sin(7.*a)*.329)-diff);
    let toward=sat(.97-1.11*cos(a)+.11*sin(a));
    let fade=front*height*(.13+.87*toward)*(1.-smoothstep(.36,1.527,r))*smoothstep(.067,.212,r);
    let jet=smoothstep(.288,.793,v)*fade*smoothstep(.127,.219,r);
    let core=(1.-smoothstep(.201,.261,r))*smoothstep(.001,.013,p.y)*(1.-smoothstep(gap*.83,gap+.006,p.y));
    let impulse=exp(-s2(t-.226)*39.);
    let density=jet*(4.1+4.16*impulse+3.21*smoothstep(.211,.659,t))+core*front*6.87;
    let illuminate=(1.-density*.059)*(.25+.86*max(.0,p.y))*max(.36,1.-.84*cos(a));
    let liquid=mix(vec3f(.396,.639,.917),vec3f(2.17,2.49,2.86),illuminate);
    let f=exp(-step*density);
    sum+=trans*liquid*(1.-f);
    trans*=f;
 }
 return under*trans+sum;
}
