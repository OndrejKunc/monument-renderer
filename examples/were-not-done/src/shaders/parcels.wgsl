if(tag==79.){
   let id=floor(ao+.5);
   let street=hash(.171*id);
   let hue=hash(1.71*id+1.3);
   let floors=floor(uv);
   let span=fract(uv)-.5;
   let width=max(.004,.34*length(fwidth(uv)));
   let u=abs(span.x);
   let k0=h2(floors+id*.43);
   let k1=h2(floors*vec2f(3.21,1.77)+id*.1782);
   let k2=h2(vec2f(floors.x,id));
   let plaster=tex(vec2f(p.x+p.z,p.y)*vec2f(.032,.077)+hue);
   let front=vec3f(.544,.412,.311)*(.64+.76*hue);
   let wall=mix(front,vec3f(.316,.324,.43),.57*step(.732,street));
   let grain=tex(uv*.632);
   let shop=1.-step(1.,floors.y);
   let board=mix(.19+.067*street,.289,shop);
   let radius=vec2f(board,.328+.072*shop);
   let slope=span.y+.046*pow(sat(u*4.),2.)-.033;
   let z0=max(u-radius.x,abs(slope)-radius.y);
   let entry=step(id,4000.)*step(.0,uv.y);
   let window=(1.-smoothstep(-width,width,z0))*entry;
   let frame=(1.-smoothstep(-width,.038+width,z0-.046))*entry;
   let shutter=smoothstep(.72,.79,k2)*smoothstep(.0,.037,z0)*(1.-smoothstep(.12,.157,z0))*step(abs(slope),radius.y)*entry;
   let bars=smoothstep(.005,.024+width,u)*smoothstep(.004,.016+width,abs(slope-.138));
   let pane=mix(bars,.885,smoothstep(.035,.117,width));
   let rail=(1.-smoothstep(.019,.032+width,abs(span.y+.146)))*window;
   let slab=(1.-smoothstep(.0,.054+width,abs(span.y+.363)));
   let limestone=mix(wall,vec3f(.83,.74,.56),frame*.49+slab*.31);
   let face=mix(limestone,vec3f(.087,.107,.099),shutter*.81);
   let reflec=.52+.31*cos(dot(n,vec3f(2.6,.41,3.8))+street*3.13)+.411*k0;
   let darkGlass=vec3f(.023,.037,.058)*reflec;
   a=mix(face,darkGlass,window)*(.704+.38*plaster.r+.24*grain.g);
   r=mix(.764,.213,window*pane);
   m=mix(.037,.493,window*pane);
   let shade=.37+smoothstep(.11,.54,k1)*.63;
   let lamp=mix(vec3f(1.,.527,.205),vec3f(1.,.741,.453),k1);
   let kelvin=mix(lamp,vec3f(.673,.783,.998),step(.843,k2));
   let room=pow(sat((k0-.278)/.722),3.211)*(.223+2.812*k1)*(.31+.86*hue);
   let net=step(k1,.398)*.61;
   let curtain=smoothstep(.077,.229,u)*net;
   let night=clamp(c.aux[1].x,.487,1.56);
   let floorLight=1.+1.14*shop;
   let interior=(1.-.73*rail)*pane*(1.-curtain)*floorLight*shade;
   let lights=window*interior*room;
   let icing=pow(sat(.87-.124*uv.y),3.)*step(.0,uv.y)*(.7+.5*grain.r);
   let glow=vec3f(1.,.452,.17)*(.28+.476*street)*icing;
   let bounce=.064*vec3f(.982,.56,.248)*(.1+.71*plaster.r)*a;
   let litArcade=step(.667,hue)*pow(sat(.963-.128*uv.y),2.2)*step(.0,uv.y);
   let streetLamp=vec3f(1.,.602,.277)*(.157+.496*pow(sat(1.-u*1.63),4.))*litArcade;
   let cornice=vec3f(1.,.647,.36)*step(.913,k2)*exp(-abs(uv.y-1.11)*4.3);
   radiance+=(kelvin*lights+glow*.574+bounce+streetLamp+cornice*.33)*night;
   ao=mix(.446,.934,smoothstep(.16,4.6,uv.y))*(.876+.21*plaster.b);
   if(id>11200.){
      let westWing=h2(vec2f(floor(uv.x*.27),floors.y)+vec2f(11.,.97*id));
      let eastWing=h2(vec2f(id,floors.y));
      let windowLit=smoothstep(.223,.94,westWing)*smoothstep(.331,.938,eastWing);
      let slot=1.-smoothstep(.243,.428,abs(span.y));
      let fluted=.19+.53*slot;
      let litGlass=mix(vec3f(1.,.706,.333),vec3f(.432,.712,.98),.58+.42*step(.86,k1));
      radiance=(litGlass*windowLit*slot*2.174+.11*vec3f(.116,.17,.242))*fluted;
      a=vec3f(.041,.077,.124)*fluted;m=.713;r=.371;
   }
 }
 if(tag==80.){
    let id=floor(ao+.5);
    let st=p.xz*1.53+vec2f(p.y*.51,p.y*.351);
    let metalRoofs=hash(id*.127);
    let pan=tex(st*.031+metalRoofs);
    let joint=abs(fract(st.x+st.y*.43)-.5);
    let seam=1.-smoothstep(.012,.066,joint);
    let mottled=tex(.271*st+.371*pan.g);
    let zinc=mix(vec3f(.086,.098,.127),vec3f(.37,.412,.459),metalRoofs);
    a=mix(zinc,vec3f(.142,.217,.213),step(.873,metalRoofs))*(.473+.49*pan.b+.21*mottled.r+.241*seam);
    m=.226+.254*metalRoofs;
    r=.481+.23*pan.g-.21*seam;
    n=normalize(n+vec3f(mottled.b-.5,.0,mottled.g-.5)*.216);
    ao=.881;
 }
 if(tag==81.){
    let iron=fract(uv.x*83.);
    if(iron>.414 && abs(uv.y-.514)>.081){discard;}
 }
 if(tag==82.){
    let t=tex(.007*p.xz);
    a*=.578+.61*t.g;
    r=.674;
 }
 if(tag==83.){
    let glow=pow(sat(1.-abs(uv.y-.5)*1.44),1.6);
    let street=smoothstep(.587,.78,fract(uv.x*.043));
    let lane=1.-smoothstep(.0,.037,abs(uv.y-.5));
    let oil=tex(.21*p.xz);
    let paint=step(.49,fract(uv.x*.168))*lane;
    let lamp=vec3f(1.,.39,.096)*(.033+.114*glow+.064*street);
    a=mix(a,vec3f(.64,.573,.414),paint);
    r=.592+.317*oil.r;m=.046;n=normalize(n+vec3f(oil.g-.5,.0,oil.r-.5)*.216);
    radiance+=lamp*(.36+.816*oil.g);
 }
 if(tag==84.){
    let noise=tex(.021*p.xz+vec2f(.013,-.012)*c.eye.w);
    let ripple=tex(vec2f(.056,.274)*p.xz+noise.rg*.18-.024*c.eye.w);
    n=normalize(n+vec3f(ripple.g-.5,.0,ripple.r-.5)*.43);
    let lines=pow(sat(1.-abs(fract(.045*p.x+.13*noise.b+.263*ripple.g)-.5)*6.32),2.);
    radiance+=vec3f(.61,.251,.061)*lines*pow(ripple.g,2.4);
    r=.18+.115*ripple.b;
 }
 if(tag==85.){
    let t=h2(floor(ob.m[3].xz));
    let slats=smoothstep(.018,.051,abs(uv.x-.5))*smoothstep(.013,.031,abs(uv.y-.5));
    radiance+=vec3f(.796,.414,.156)*slats*pow(t,6.);
 }
 // SCENE_MATERIALS
