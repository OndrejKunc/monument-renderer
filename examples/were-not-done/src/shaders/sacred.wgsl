fn brazier(ro:vec3f,ray:vec3f,dist:f32,center:vec3f,seed:f32,rand:f32,base:vec3f)->vec3f{
 let x=ro-center;
 let cut=intersectBox(x,ray,vec3f(-1.48,-.114,-1.34),vec3f(2.03,4.76,1.34),dist);
 if(cut.y<=cut.x){return base;}
 let d=(cut.y-cut.x)/31.;
 var vis=1.;
 var col=ZERO;
 let t=c.eye.w;
 for(var j=0;j<31;j++){
    let p=x+(cut.x+(f32(j)+rand)*d)*ray;
    let h=p.y;
    let wobble=.113*sin(4.7*h-9.17*t+seed)*h;
    let pos=p-vec3f(.161*h+wobble,2.13*t,.11*h);
    let wave=vapour(pos*vec3f(.386,.241,.413)+seed);
    let knot=vapour(pos*vec3f(.83,.372,.92)+.191*wave.yzx+vec3f(-t*.079,t*.33,seed));
    let flick=vapour((pos+wave.xyz*.158)*1.671+vec3f(seed,-t*.47,.041));
    let fuel=dot(wave.rgb,vec3f(.36,.14,.12))+.297*knot.r+.083*flick.r;
    let r=length((p.xz-vec2f(.191*h+wobble,.103*h)+.24*(knot.rb-.5))*vec2f(1.11,1.24));
    let density=1.44*fuel-.37-.142*h-.449*r;
    let hot=smoothstep(.014,.328,density)*smoothstep(-.116,.019,h);
    let gold=vec3f(1.17,.71,.297);
    let warm=vec3f(1.23,.144,.011);
    let b=mix(vec3f(.34,.037,.002),warm,smoothstep(.011,.386,hot));
    let flame=mix(b,gold,smoothstep(.34,.96,hot));
    let soot=smoothstep(.4,.69,fuel)*smoothstep(.831,2.87,h)*(1.-smoothstep(3.21,4.76,h))*(1.-smoothstep(.0,1.1,r));
    let depth=exp(-d*(hot*4.29+soot*.316));
    col+=mix(vec3f(.094,.067,.042),flame*(.731+6.6*hot+9.*hot*hot),smoothstep(.0,.038,hot))*(1.-depth)*vis;
    vis*=depth;
    if(vis<.013){break;}
 }
 return col+base*vis;
}
fn altarLight(ray:vec3f,dist:f32,rand:f32,base:vec3f)->vec3f{
 let west=brazier(c.eye.xyz,ray,dist,vec3f(-7.9,3.456,35.06),.516,rand,base);
 return brazier(c.eye.xyz,ray,dist,vec3f(7.9,3.456,35.06),.711,rand,west);
}
