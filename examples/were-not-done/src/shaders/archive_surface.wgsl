// Film of cut shellac, brass petals and ancient vellum.
// BODY
if(tag==420.){
   let oak=spatial;
   let pos=mix(oak.xz+.82*oak.yx,oak.yx+oak.zx*.57,prm.x);
   let knots=tex(pos*vec2f(.126,.096));
   let veins=tex(pos*vec2f(.073,.816)+knots.r*.338);
   let flecks=tex(pos*vec2f(.211,2.411)+knots.g*.211);
   a*=.61+.181*knots.g+.55*veins.r+.22*flecks.g;
   let polish=sin(68.7*pos.y+6.6*knots.r+1.91*veins.b);
   n=normalize(n+vec3f(.061*(veins.g-.5),.016*polish,.064*(flecks.g-.5)));
   r+=.116*(veins.b-.367)+.073*(knots.g-.5);
}
if(tag==421.){
   let plate=tex(q.xy*.611+q.zx*.78);
   let buff=tex(uv*vec2f(3.127,9.37));
   let tarnish=smoothstep(.561,.817,plate.r*.761+buff.g*.239);
   a*=.903+.164*plate.g;
   a=mix(a,vec3f(.103,.116,.067),.376*tarnish);
   r+=.124*tarnish+.057*(buff.g-.47);
   n=normalize(n+vec3f(plate.g-.5,plate.b-.5,buff.b-.5)*.069);
}
if(tag==422.){
   let st=q.xz;
   let dist=length(st);
   let ang=atan2(st.y,st.x);
   let track=dist*402.71+ang/TAU;
   let cut=smoothstep(.487,.611,dist)*(1.-smoothstep(1.411,1.457,dist));
   let groove=sin(track*TAU)*(1.-smoothstep(.187,.826,fwidth(track)))*cut;
   let bars=(1.-smoothstep(.182,.58,abs(fract(dist*4.411)-.5)));
   let shape=abs(sin(ang*3.+.183));
   let warp=tex(st*1.72);
   let mark=tex(vec2f(ang*.11,dist*1.3));
   let ridge=sin(171.*dist+warp.b*.787);
   let spec=.8*pow(shape,12.);
   let tangent=normalize(vec3f(p.x,.000001,p.z-61.78));
   let bead=sin(88.*ang+1.719*dist)*.5+.5;
   let fineDust=.21*pow(bead,32.)*smoothstep(.671,.79,warp.g);
   n=normalize(n+tangent*cut*(groove*.111+ridge*.008+bead*.002));
   a=vec3f(.0087,.007,.0081)*(.81+.33*bars+.327*ridge+.854*warp.g+2.6*fineDust);
   r=.126+.026*bars+.016*ridge+.051*warp.r+.076*groove+.061*cut;
   m=.632;
   let dtip=length(p.xz-vec2f(.643,62.553));
   ao*=.641+.359*smoothstep(.001,.022,dtip);
   let highlight=pow(1.-abs(dot(tangent,normalize(v+normalize(vec3f(1.,.181,-1.13))))),3.7);
   radiance+=vec3f(.041,.032,.026)*highlight*(.26+.54*cut+1.47*mark.b+groove*.7);
}
if(tag==423.||tag==424.){
   let trim=tex(uv*vec2f(2.414,1.317)+q.xz*.87);
   let dust=tex(q.xy*3.1+q.zx*5.2);
   let fold=pow(2.*abs(uv.x-.5),9.);
   a*=.618+.636*trim.r+.193*dust.g;
   a+=.107*vec3f(.36,.176,.059)*fold*select(.2,1.0,tag==424.);
   r+=.185*(trim.g-.47);
   n=normalize(n+.152*(dust.rbg-.5));
}
if(tag==425.){
    // Binder's fillets, raised spine bands, title block and signature stamp.
    let x=abs(2.*uv.x-1.);let y=uv.y;let h=1.+floor(mo.x*3.);
    let striation=abs(fract(h*(y-.15))-.5);
    let st=tex(uv*vec2f(.471,1.3)+mo.w);
    let label=1.-smoothstep(.085,.108,abs(y-.763));
    let frame=1.-smoothstep(.008,.019,abs(abs(y-.758)-.107));
    let line=1.-smoothstep(.004,.012,abs(min(abs(y-.12),abs(y-.937))-.011));
    let glyphs=step(.49,fract(y*79.))*label*(1.-smoothstep(.37,.52,x))*step(.227,st.g);
    let medal=step(.648,mo.y)*(1.-smoothstep(.091,.143,abs(length(vec2f(1.71*x,13.7*(y-.424)))-.571)));
    let gold=(.673*glyphs+.881*frame+.716*line+medal)*(.26+.76*st.b)*(1.-smoothstep(.717,.989,x));
    a*=.76+.2*st.b+.37*st.g-.584*label;
    a=mix(a,vec3f(.726,.383,.119),gold);
    a*=1.-.264*smoothstep(.467,.5,striation);
    m=mix(m,.837,gold);
    r=mix(r,.294,gold);
    n=normalize(n+vec3f(st.r-.5,(striation-.37)*.16,st.g-.5)*.084);
}
if(tag==427.){
   let grid=tex(q.xy*3.35);
   radiance+=a*(.48+grid.b)*c.aux[1].y*2.7;
   emission*=c.aux[1].y;
   a*=.031;
}
if(tag==428.){
   let edge=.156+.846*pow(abs(dot(n,v)),.67);
   a=vec3f(1.,.51,.123)*edge;
   radiance+=a*6.616;
}
if(tag==429.){
   let edge=pow(abs(dot(n,v)),.73);
   let gas=smoothstep(.137,.681,edge);
   let sequence=fract(abs(p.z)*.0157);
   let alive=c.aux[1].x*(1.-smoothstep(c.aux[1].x+.13,c.aux[1].x+.42,sequence*.54));
   a=vec3f(.727,.313,.087);
   radiance+=a*(2.188+2.787*gas)*alive;
}
if(tag==430.){
   let pos=vec2f(abs(p.x),p.z);
   let thread=tex(pos*2.81);
   let silk=tex(pos*vec2f(.21,.113));
   let band=abs(pos.x-7.914);
   let shape=abs(sin(1.29*pos.x)-cos(1.24*pos.y)+.41*sin(4.037*pos.x));
   let gold=(1.-smoothstep(.12,.449,shape))*(1.-smoothstep(.317,.852,band));
   a=mix(vec3f(.077,.006,.003)*(.62+thread.g+silk.r),vec3f(.373,.156,.033),gold);
   r=.636;m=.033;
}
