// Transmitted colour. Every spoke and pane shares the same position in the glass plane.
fn panes(c0:vec2f,rose:f32)->vec3f{
 let r=length(c0);
 let count=select(select(48.,24.,r<.61),12.,r<.28);
 let phi=atan2(c0.x,c0.y);
 let a=(fract(phi*count/TAU+.5)-.5)*TAU/count;
 let p=vec2f(sin(a),cos(a))*r;
 let z=p-vec2f(.0,select(select(.814,.432,r<.609),.205,r<.28));
 let distort=textureSampleLevel(field,smoothRep,c0*2.7,.0).gb-.5;
 let uv=z*vec2f(1.,.51)+distort*.002;
 let flower=length(uv);
 let alpha=atan2(uv.x,uv.y);
 let petals=sin(alpha*5.+PI*.5);
 let core=flower+.008*petals;
 let etch=abs(fract(core*55.)-.5);
 let blue=vec3f(.021,.065,.69);
 let red=vec3f(.69,.021,.033);
 let amber=vec3f(1.,.56,.082);
 let ice=vec3f(.107,.549,.94);
 let ivory=vec3f(1.,.771,.45);
 let stem=select(blue,red,cos(phi*count*.5)<.0);
 let surround=select(blue,red,cos(phi*count*.5)>.0);
 var hue=select(stem,surround,core>.037);
 if(etch<.055){hue=amber;}
 if(flower<.014){hue=ivory;}
 if(core>.062){hue=mix(blue,ice,.61);}
 if(abs(r-.607)<.023||abs(r-.967)<.021||abs(r-.288)<.019){
     hue=select(red,amber,cos(81.*phi)>-.343);
 }
 if(r<.148){
     let g=cos(phi*12.);
     hue=select(red,amber,g>.31);
     if(r<.082){hue=blue;}
     if(r<.043){hue=ivory;}
 }
 if(rose<.5){
     let d=abs(fract(c0*vec2f(4.5,2.1)+.5)-.5);
     hue=select(mix(red,blue,.36),blue,d.y<.39);
     if(d.x+d.y<.3){hue=ice;}
     if(abs(d.x+d.y-.34)<.061||d.x>.412){hue=amber;}
 }
 return hue;
}
fn glass(p:vec2f,rose:f32)->vec3f{
 let pattern=tex(p*1.41);
 let pigment=tex(p*9.32);
 let w=tex(p*.714);
 let lead=1.-smoothstep(.021,.052,pattern.a);
 let bars=max(abs(fract(p.x*7.5)-.5),abs(fract(p.y*8.6)-.5));
 let cracks=max(.955*lead,.91*smoothstep(.477,.498,bars));
 let hue=panes(p,rose);
 let fracture=.36+1.14*w.r+.28*pigment.g+1.18*pattern.g;
 let glint=.4+smoothstep(.14,.83,s2(w.g+pattern.b*.3))*1.81;
 return hue*(1.-cracks)*fracture*glint;
}
fn roseShafts(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
 let ro=c.eye.xyz;
 let cut=intersectBox(ro,rd,vec3f(-11.,.0,.03),vec3f(11.,33.,66.),lim);
 if(cut.x>=cut.y){return under;}
 let step=(cut.y-cut.x)/33.;
 var sum=ZERO;
 let axis=c.sun.xyz;
 for(var j=0;j<33;j++){
    let p=ro+rd*(cut.x+step*(f32(j)+rand));
    let st=(p.xy-axis.xy*p.z/axis.z-vec2f(.0,20.))*.14;
    let r=length(st);
    if(r<1.){
        let t=c.eye.w;
        let v=vapour(p*.067-vec3f(.021,.024,.01)*t);
        let dust=.36+1.47*v.g;
        let light=s2(1.-smoothstep(.094,.909,r));
        let petals=smoothstep(.109,.86,abs(sin(12.*atan2(st.y,st.x))));
        let shade=exp(-p.z*.074)*dust*(.17+.83*petals);
        sum+=shade*(vec3f(.012,.009,.006)*light*15.+panes(st,1.)*.109);
    }
 }
 let look=pow(max(.0,dot(axis,rd)),21.);
 return under+sum*step*(.073+.519*look);
}
