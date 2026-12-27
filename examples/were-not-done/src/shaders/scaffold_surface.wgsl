// Salt air, weathered enamel, steel decking and firebrick.
fn deckLines(st:vec2f,gap:vec2f)->f32{
 let x=abs(fract(st+.5)-.5);
 let aa=fwidth(st)*.55+.0001;
 let line=(1.-smoothstep(gap,gap+aa,x))*gap/(gap+.48*aa);
 return max(line.x,line.y);
}
// BODY
if(tag==451.||tag==452.||tag==457.){
 let steel=survey(spatial*.576,normalize(s.n),basis,5);
 let rust=survey(spatial*.437,normalize(s.n),basis,4);
 let oxidation=smoothstep(.57,.801,.32*weather+.41*mask.g+.27*detail.b+.56*rust.z);
 let tread=select(.3,.55,tag==452.);
 let discolor=select(.227,.367,tag==452.);
 let abrasions=smoothstep(.577,.799,mask.g*.5+detail.g*.5+.71*steel.z);
 if(tag==457.){
   let u=spatial.x+spatial.y*.467+spatial.z*.62;
   let line=fract(u*2.176);
   let warned=smoothstep(.438,.486,line)*(1.-smoothstep(.963,1.,line));
   a=mix(vec3f(.021,.017,.013),vec3f(.667,.381,.097),warned);
 }
 n=normalize(n+tread*steel.d+.64*oxidation*rust.d);
 a=mix(a,vec3f(.244,.102,.049),oxidation*.623);
 a=mix(a,vec3f(.454,.409,.354),abrasions*.46);
 a*=.964+.69*steel.z+rust.z*discolor;
 r+=.3*rust.g+.31*steel.g+.147*oxidation+.131*abrasions;
}
if(tag==453.){
 let cement=survey(spatial*.187,normalize(s.n),basis,2);
 let dirt=survey(spatial*.341+.31,normalize(s.n),basis,11);
 let pos=p.xz+.531*p.xy-.293*p.zy;
 let patina=tex(pos*vec2f(.057,.014)+.127);
 let upward=smoothstep(.39,.891,abs(n.y));
 let tile=mix(vec2f(p.x+p.z,p.y),p.xz,upward);
 let grid=tile*vec2f(.2777,.3983);
 let groove=deckLines(grid,vec2f(.0031,.0051));
 let x=abs(fract(grid)-.5);
 let holes=1.-smoothstep(.015,.021,length(abs(x-vec2f(.389,.312))));
 let scale=smoothstep(.016,.11,fwidth(grid.x)+fwidth(grid.y));
 let soot=exp(-max(.0,length(p.xz)-7.7)*.177)*.527;
 n=normalize(n+.681*cement.d+.262*dirt.d);
 a*=.813+.898*cement.z+.513*dirt.z+.374*patina.r-.462*groove-.78*holes*(1.-scale)-soot;
 a*=.931+.185*tex(floor(grid)*.06).b;
 r+=.33*dirt.g+.35*cement.g+.091*groove;
}
if(tag==454.){
 let refractory=survey(spatial*.243,normalize(s.n),basis,3);
 let burn=survey(spatial*.61+.21,normalize(s.n),basis,6);
 var plane=vec2f(p.x,select(p.y,p.z,abs(n.y)>.57));
 plane+=refractory.g*.014;
 var uvb=plane*vec2f(1.39,2.841);
 uvb.x+=floor(uvb.y)*.5;
 let stone=deckLines(uvb,vec2f(.0081,.016));
 let fired=tex(vec2f(plane.x*.034,plane.y*.178));
 let rim=pow(sat(abs(dot(v,n))),3.);
 n=normalize(n+refractory.d*.381+burn.d*.193);
 a*=.643+refractory.z*.668+burn.z*.614+.372*tex(floor(uvb)*.131).g-.433*stone;
 a+=vec3f(.041,.032,.027)*fired.g*(1.-rim);
 r+=.277*burn.g+.311*refractory.g+.141*stone;
}
if(tag==455.){
 let cycle=fract(c.eye.w*1.127+.061*floor(p.y*.111));
 let doubleFlash=exp(-s2(29.*(cycle-.227)))+.711*exp(-s2(31.*(cycle-.409)));
 let light=select(doubleFlash,1.,prm.x>.0);
 radiance+=a*light*17.;
}
if(tag==456.){
 let plate=survey(spatial*.63,normalize(s.n),basis,5);
 let grit=survey(spatial*.589,normalize(s.n),basis,4);
 let st=spatial.xz*1.166;
 let seam=deckLines(st,vec2f(.007));
 let rib=deckLines(vec2f(st.x+st.y,st.x-st.y)*11.,vec2f(.073));
 a*=.946+.74*plate.z+.472*grit.z-.73*seam-.071*max(.0,rib);
 n=normalize(n+.334*plate.d+.279*grit.d);
 r+=plate.g*.33+grit.g*.377-.093*rib;
}
// Put the windscreen into the air-reflection pass without giving up
// its real normals or its existing blue antireflection coating.
if(tag==333. && c.fx.w==445.){
 r=.0823;
 radiance*=.639;
}
