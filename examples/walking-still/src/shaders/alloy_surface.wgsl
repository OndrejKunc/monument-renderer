// The fourth HDR channel, normally metallic coverage, carries a negative
// transmittance for the traveller. The last pass traces the sky behind him.
fn wsEcho(p:vec3f,q:vec3f,n:vec3f,v:vec3f,tag:f32,ao:f32,noise:vec4f,dust:vec4f)->GBuffer{
 let t=c.eye.w;
 let energy=smoothstep(157.49,158.47,t)*(1.-smoothstep(193.23,200.16,t));
 let arrival=exp(-s2((t-157.811)*3.11));
 let edge=1.-sat(dot(v,n));
 let fresnel=pow(edge,2.7);
 let filament=tag==158.;
 let head=smoothstep(1.37,1.49,q.y);
 let face=head*smoothstep(-.012,.094,q.x);
 let side=abs(q.z);
 let h=q.y;
 let flow=.871*h+.217*q.x+.184*side+.012*sin(h*12.41-6.11*q.x+8.41*side);
 let tide=dot(q,vec3f(-.611,.417,1.83))+.016*sin(h*21.+side*16.)+.013*cos(6.76*flow-t*.47);
 let field=tex(vec2f(.721*tide,flow)*4.+vec2f(.0,-t*.073));
 let w=tex(vec2f(3.127*tide+.171*field.g,flow-t*.044)*vec2f(1.611,3.664));
 let wick=tex(vec2f(flow-.184*t,2.*tide+.031*field.b)*vec2f(3.127,9.17));
 let strip=abs(fract(tide*65.+1.917*w.g+.73*field.b+.33*wick.r)-.5);
 let core=exp(-s2(8.7*strip));
 let line=pow(.5+.5*cos(flow*541.+field.r*14.+wick.g*6.),12.);
 let heart=length((q-vec3f(.041,1.246,.039))*vec3f(4.1,5.3,4.61));
 let pump=.61+.37*sin(t*4.7);
 let electric=exp(-5.41*abs(1.07*field.r+.28*w.g-.743));
 let stream=exp(-s2(3.19*cos(flow*12.16-4.1*t+3.41*field.g)));
 let current=step(.73,wick.r)*(.23+.81*stream);
 let shards=step(.807,dust.b)*step(.633,noise.g);
 let warm=vec3f(1.347,.263,.071);
 let gold=vec3f(1.94,.907,.267);
 let white=vec3f(1.234,1.831,2.13);
 let burn=exp(-s2(1.614*heart))*(.056+.204*pump);
 let key=sat(dot(n,normalize(vec3f(.717,.714,.517))));
 let back=sat(dot(n,normalize(vec3f(-.613,.759,-.343))));
 let sun=sat(dot(n,normalize(vec3f(.81,.227,-.584))));
 let sharp=pow(.41+.586*sun,17.);
 let amber=mix(warm,gold,.19+.51*field.r);
 let luminous=.041+.175*heart/(1.+heart)*field.r+.13*key+.267*back;
 var fog=warm*(.024+.139*key*key+.028*noise.b);
 fog+=vec3f(.023,.026,.067)*(.231+1.12*field.r);
 let cross=pow(sat(electric+.163*shards),3.);
 let trail=core*(.14+.364*stream)+line*(.047+.081*field.g);
 var fire=amber*luminous*(.267+burn)+gold*(.17*fresnel+.133*sharp);
 fire+=warm*(.087*stream+.083*cross+burn);
 fire+=mix(gold,white,.47*key)*(.017+cross*trail+.121*current+.262*shards*stream);
 fire+=gold*fresnel*(.51+.77*wick.g)+white*arrival*(.113+.362*core);
 // Catch the contours of the same stacked laminae that passed through
 // the scanner. Negative spaces between them carry real transmitted stars.
 let layer=flow*57.+.147*cos(17.*q.z+7.*h+1.061*t)+.019*wick.r;
 let interval=fract(layer);
 let layers=abs(interval-.67);
 let slice=1.-smoothstep(.0,.103,layers);
 let sliver=smoothstep(.767,.941,interval);
 let facet=hash(floor(layer)*4.531);
 let rim=pow(edge,3.8);
 let ribbon=mix(vec3f(.047,.239,.417),vec3f(.077,.316,.644),head);
 let print=exp(-s2((t-157.83)*3.47));
 let signal=.16+.72*slice+.13*facet;
 let veining=pow(1.-abs(field.g-.611),16.);
 var col=fire*(.093+.206*signal)+.117*fog;
 col+=ribbon*(.01+.113*key*facet+.247*back+.633*fresnel);
 col+=warm*(.076*slice+.68*veining)*(.139+.863*core)*(.47+.71*stream);
 col+=mix(gold,white,back)*rim*(.421+1.33*facet);
 col+=gold*(.091*current+.089*cross*stream+burn+.057*line*facet+.19*print);
 var transmittance=(.064+.217*energy+.057*(field.r-.51)+sliver*.387)*(1.-.61*fresnel);
 if(head>.0){
    // Leave room for recognition on the brow, mouth and eyelids.
    let flesh=vec3f(.433,.193,.094)*(.047+.71*key+.216*back);
    let shading=flesh*(.734+.337*noise.g)*ao+gold*(.005+.427*fresnel);
    let marrow=gold*(.073*trail+.019*slice)*(.7+.4*field.b)+warm*.047*stream;
    col=mix(col,shading+marrow,.89*face);
    transmittance*=1.-.811*face;
 }
 if(tag==103. || tag==104.){
    col=col*(.071+.214*noise.r)+gold*(.017*core+.006+.147*fresnel);
    transmittance=.071+.126*field.r;
 }
 if(filament){
    let u=fract(ao)/.97;
    let id=floor(ao);
    let phase=hash(id*.61631+1.23);
    let x=fract(u*.83-t*(.437+.281*phase)+phase*11.3);
    let width=.00061+.00137*phase*phase;
    let pixel=.223*length(c.eye.xyz-p)/c.lens.x;
    let coverage=min(1.,width/max(.00001,pixel));
    let wire=smoothstep(.71,.96,phase);
    let hot=exp(-s2((x-.51)*16.));
    let tip=smoothstep(.0,.074,u)*(1.-smoothstep(.73,.981,u));
    let pulse=.57+.43*pow(sat(.47+.53*cos(19.*u-3.63*t+phase*6.)),3.);
    let gleam=hot*(.441+.836*phase)+wire*(.131+.164*phase)+.093*phase;
    let radiance=gleam*tip*pulse*coverage*energy;
    if(radiance<.009){discard;}
    let tint=mix(vec3f(1.31,.383,.103),white,smoothstep(.17,.641,phase));
    col=tint*radiance;
    transmittance=.991;
 }
 return GBuffer(vec4f(col,-max(.001,transmittance)),vec4f(n*.5+.5,.89));
}
// BODY
 if tag>=100. && tag<190. && prm.z!= -92. && c.eye.w>=156.43 && c.eye.w<202.91 {
    let t=c.eye.w;
    if(c.fx.w==43. && t<158.81){
       // The front tracks the actual tilted aperture in world space.
       let gate=p.x+.68*(c.aux[0].y-296.083)-.378;
       let cut=.906*gate-.423*p.z+.023*(detail.g-.5);
       if(t<157.352 || cut<.0){discard;}
    }
    let arrival=195.21+sat(p.y/1.82)*4.76+.167*(detail.g-.5);
    let reform=smoothstep(arrival-.241,arrival+.093,t);
    let grain=fract(ign(s.clip.xy+c.resolution.w*13.)+.31419);
    let cloth=tag==105. || tag==106. || tag==107. || tag==108. || tag==109. || tag==120.;
    let eyebrows=tag==103. || tag==104. || tag==102.;
    if(tag==155. || tag==158.){
       if(reform>grain || t>=201.){discard;}
       return wsEcho(p,q,n,v,tag,s.ao,mask,fine);
    }
    if(eyebrows && reform<grain){
       return wsEcho(p,q,n,v,tag,s.ao,mask,fine);
    }
    if((cloth || tag==100.) && reform<grain){discard;}
 }
 if tag>=100. && tag<190. && prm.z== -92. {
    let slumber=smoothstep(157.49,159.26,c.eye.w);
    emission*=1.-.995*slumber;
    a*=1.-.571*slumber;
    let rim=exp(-s2((c.eye.w-157.417+p.x*.357-.17*p.y)/.068));
    radiance+=vec3f(.93,.39,.082)*rim*pow(1.-sat(dot(v,n)),1.54);
 }
