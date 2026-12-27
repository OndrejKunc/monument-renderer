if(tag==71.){
    let brush=tex(q.xz*1.11+q.y*vec2f(.21,.76));
    let foliage=tex(q.xy*3.437+vec2f(prm.x,.671*q.z));
    let tip=.42+.41*smoothstep(.144,1.,q.y)+.38*brush.r;
    let sunlit=pow(sat(dot(normalize(-sun-.31*n),v)),4.);
    let value=.481+.92*foliage.g+.27*brush.b+.147*sin(uv.x*9.);
    if(prm.y<.5){
        a*=mix(vec3f(.683,.811,.873),vec3f(1.33,1.37,.943),uv.y);
        a*=tip*value*1.27;
        radiance+=a*sunlit*c.key.rgb*.272;
    }else{
        a*=tip*value*mix(.416,1.017,foliage.r);
        let fuzz=tex(q.yz*4.137+q.x*.373);
        n=normalize(n+vec3f(fuzz.gb-.5,foliage.b-.5)*1.817);
    }
    r=.757+.274*foliage.y;
 }
 if(tag==72.){
   // Cut limestone bay fronts. Mortar recesses, shutters, cornice shadow and
   // individual changes in colour temperature behind the windows.
   let x=q.x*mo.x+q.z*mo.z;
   let y=q.y*mo.y+mo.y*.5;
   let bay=vec2f(x/3.494,y/3.247);
   let pos=fract(bay)-.5;
   let row=floor(bay);
   let u=abs(pos.x);
   let up=pos.y;
   let s0=h2(row+.073*mo.w);
   let s1=h2(row*12.61+mo.w);
   let s2a=h2(vec2f(row.x+.2,mo.w));
   let grid=abs(pos);
   let scalar=vec2f(x,y);
   let stone=tex(scalar*vec2f(.012,.036)+mo.w);
   let seal=tex(scalar*.31);
   let shadow=smoothstep(.0,.13,y);
   let rowsY=y*2.7;
   let cells=vec2f(.81*x+.5*(floor(rowsY)%2.),rowsY);
   let block=abs(fract(cells)-.5);
   let wall=1.-.254*smoothstep(.466,.499,max(block.x,block.y));
   let margin=step(.24,up)*step(.25,u);
   let box=max(grid.x*1.43,grid.y*.953);
   let window=(1.-smoothstep(.261,.282,box));
   let surround=(1.-smoothstep(.29,.335,box));
   let pane=smoothstep(.008,.025,u)*smoothstep(.007,.019,abs(up-.112));
   let edge=smoothstep(.192,.287,box);
   let shadowEdge=smoothstep(.135,.28,box);
   let blinds=smoothstep(.3,.34,s2a);
   let curtain=1.-smoothstep(.071+.07*s1,.167,u)*blinds;
   let strip=1.-smoothstep(-.368,-.259,up);
   let sunk=1.-.57*window*shadowEdge;
   let vertical=step(.17,u)*step(u,.293)*step(grid.y,.261)*step(.712,s2a);
   let venetian=.87+.13*cos(y*48.);
   let chalk=mix(vec3f(.81,.727,.547),vec3f(.635,.51,.376),s2a);
   let exposure=smoothstep(.367,.772,s1);
   let color=vec3f(1.,.559,.181)*(.427+1.764*s1);
   let emit=mix(color,vec3f(.647,.81,.97),step(.893,s0));
   let glass=mix(vec3f(.018,.033,.049),vec3f(.112,.101,.091),smoothstep(.13,.96,s1));
   let frame=mix(vec3f(.086,.054,.038),glass,pane);
   a=mix(a*wall*mix(.67,1.147,stone.r),chalk,surround);
   a=mix(a,vec3f(.114,.162,.13)*venetian,vertical);
   a=mix(a,frame,window)*sunk;
   a*=mix(.53,1.12,seal.r)*(.84+.097*strip+.126*margin);
   m=mix(m,.583,window*pane);
   r=mix(r,.253,window*pane);
   radiance+=emit*exposure*window*pane*sunk*(.247+.72*curtain)*c.aux[1].x;
   ao*=mix(.713,1.,smoothstep(.0,4.27,y));
 }
 if(tag==73.){
    // Slate cut to the mansard, zinc battens, different tiles on adjacent roofs.
    let st=vec2f(spatial.x+spatial.z,spatial.y)*vec2f(2.49,3.051);
    let tile=st+vec2f(floor(st.y)*.5,.0);
    let cell=fract(tile);
    let grain=tex(.047*tile);
    let grey=h2(floor(tile));
    let glint=1.-smoothstep(.0,.077,cell.y);
    let joint=smoothstep(.907,.997,cell.x);
    let zinc=1.-smoothstep(.023,.054,abs(fract(st.x*.25)-.5));
    a*=.47+.628*grey+.51*grain.b-.427*joint+.241*glint+.437*zinc;
    r=clamp(.441+grey*.178-glint*.092-zinc*.197,.243,.866);
    n=normalize(n+vec3f(.0,.076*glint-.038*joint,.0));
 }
 if(tag==74.){
    // Slowly disturbed river surface. Directional wavelets break up the starboard lights.
    let u=p.xz*vec2f(.026,.061);
    let A=tex(u*.331+c.eye.w*vec2f(.018,.001));
    let B=tex(u*vec2f(2.16,.981)-c.eye.w*vec2f(.032,.048)+.04*A.rb);
    n=normalize(n+vec3f((A.g+B.r-1.)*.191,.0,(B.g+A.r-1.)*.377));
    a*=.37+.53*A.b;
    let banks=abs(p.z-192.);
    let light=p.x*.0578+sin(p.z*.12)*.064+.214*(A.b-.47);
    let curve=pow(sat(1.-abs(fract(light)-.5)*5.9),2.);
    radiance+=vec3f(.963,.463,.137)*curve*smoothstep(1.,53.,banks)*smoothstep(.21,.76,B.g);
    r=.163+.199*B.r;
 }
 if(tag==75.){
    let wet=tex(p.xz*.0117);
    let shine=tex(p.xz*.137);
    let rain=tex(p.xz*.676);
    let sides=vec2f(.476,.539)*p.xz;
    let mortar=abs(fract(sides+vec2f(.5*floor(sides.y),.0))-.5);
    let valley=smoothstep(.447,.507,max(mortar.x,mortar.y));
    let small=tex(p.xz*.377);
    let damp=smoothstep(.431,.685,.61*wet.g+.39*shine.r);
    r=clamp(.578-.392*damp+.156*(rain.g-.5),.136,.737);
    n=normalize(n+vec3f(small.g-.5,.0,rain.b-.5)*(.061+.181*valley));
    m=.14+.46*damp;
    a*=.625+wet.g*.466+.473*shine.r-.51*valley;
    let lo=vec2f(1.47,.53)*p.xz;
    let dist=vec2f(abs(abs(p.x)-53.),abs(abs(p.z)-53.));
    let gradient=.19+1.94*exp(-.027*length(dist));
    let spec=pow(sat(1.-abs(fract((p.x+.41)*.074)-.5)*6.52),2.)*rain.r;
    radiance+=vec3f(1.,.47,.164)*gradient*spec*damp*.169;
 }
 if(tag==76.){
    let st=p.xy*.71+p.z;
    let seed=h2(floor(st*3.21));
    let flicker=sin(9.58*c.eye.w+37.89*seed-.0113*floor(p.y*2.7));
    let flash=smoothstep(.767,1.,flicker);
    emission=.231+38.*flash*(.31+.679*seed);
 }
 if(tag==78.){
    let axis=p.xz*vec2f(.77,1.437);
    let wave=tex(.41*axis);
    let grain=tex(.097*p.xz);
    let row=vec2f(axis.x+.47*floor(axis.y),axis.y)+(wave.rg-.5)*.045;
    let corner=abs(fract(row)-.5);
    let joint=max(corner.x+.005,corner.y);
    let gap=smoothstep(.467,.501,joint);
    let shard=h2(floor(row));
    let cut=survey(p*.218,normalize(s.n),basis,3);
    n=normalize(n+cut.d*.732+vec3f((fract(row.x)-.5)*smoothstep(.451,.488,corner.x),.0,(fract(row.y)-.5)*smoothstep(.446,.489,corner.y))*.584);
    a*=max(.049,.54+.523*shard+cut.z*1.17+.47*grain.r-.398*gap);
    ao*=.97-.493*gap;
    r=clamp(.434+.283*shard+.197*grain.g+.33*cut.g,.214,.919);
 }
 // SCENE_MATERIALS
