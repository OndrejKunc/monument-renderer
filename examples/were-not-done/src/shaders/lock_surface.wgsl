// Twill, dyed thread and the lacquered engine plate.
// BODY
if(tag==35.){
    let bias=uv.y-.5;
    let tooth=.017*sin(bias*28.19+7.*mo.y)+.011*sin(bias*74.91)+.078*bias+.004*cos(bias*173.);
    let st=vec2f(uv.x*mo.x*mo.w+tooth*exp(-19.*uv.x),mo.z*bias);
    let damask=textureSample(atlas,linearAtlas,st/mo.z*vec2f(.5,-1.)+.5).r;
    let cut=uv.x*mo.w;
    let distH=min(uv.y,1.-uv.y);
    let extent=mo.z*distH;
    let micro=textile(st*.731+mo.y*.381,9);
    let woven=textile(st*.853+mo.y*.718,8);
    let strands=tex(st*vec2f(.533,4.731)+mo.y*.423);
    let dye=tex(st*vec2f(.229,1.164));
    let line=tex(st*vec2f(.169,2.426)+mo.y*.645);
    let hem=1.-smoothstep(.013,.018,extent);
    let seam=1.-smoothstep(.0012,.0038,abs(extent-.016));
    let rib=1.-smoothstep(.0008,.0018,abs(extent-.025));
    let twill=cos(1452.*st.x+986.*st.y)*cos(381.*st.y)*(1.-smoothstep(.001,.006,fwidth(st.x)));
    let dash=cos(st.x*312.)*(1.-smoothstep(.005,.026,fwidth(st.x)));
    let gold=(seam*(.72+.28*dash)+rib*.51)*(.74+.26*strands.r);
    let band=1.-smoothstep(.022,.038,abs(abs(uv.y-.5)-.379));
    let zig=.5+.5*cos((st.x+.39*abs(st.y))*181.);
    let warp=cos(dot(st,vec2f(1627.,247.)))*cos(dot(st,vec2f(67.,1392.)))*(1.-smoothstep(.0008,.0034,fwidth(st.x)));
    let pile=.836+.851*micro.z+.899*woven.z+.33*(strands.g-.5)+.436*(line.r-.5)+.184*twill+.145*warp;
    let du=(.564*micro.rg+.634*woven.rg+vec2f(strands.g-.5,strands.b-.5)*.084);
    let tangent=normalize(basis[0]-n*dot(n,basis[0]));
    let bitangent=normalize(cross(n,tangent));
    n=normalize(n+tangent*du.x+bitangent*du.y);
    a=mix(ob.pigment.rgb*(1.-.41*hem-.17*band*(.71+.29*zig)),vec3f(.59,.218,.048),gold);
    let coat=damask*(.76+.18*line.g+.12*warp);
    a=mix(a,vec3f(.061,.002,.003),coat*.819);
    a*=max(.061,pile*(.823+.293*dye.r));
    let age=c.eye.w-(74.437+(5.-mo.y)*.114+.118*abs(uv.y-.5));
    let seed=tex(st*vec2f(6.6,5.3));
    let heat=smoothstep(-.116,-.024,age)*(1.-smoothstep(.043,.249,age));
    let cutDist=cut+.041*(seed.g-.5)+.01*(strands.r-.5);
    let ember=exp(-abs(cutDist)*108.)*heat*clamp(.24+1.02*seed.g+.48*strands.g,.0,1.1);
    let charred=(1.-smoothstep(.02,.068,cutDist))*smoothstep(-.074,.12,age);
    a=mix(a,vec3f(.009,.004,.002),charred);
    r=clamp(.555+.251*woven.w+.18*strands.g-.24*gold-.193*coat,.241,.88);
    let rim=pow(sat(1.-abs(dot(n,v))),3.);
    let fringe=.054+.052*hem+.371*rim;
    radiance+=vec3f(.41,.028,.021)*fringe*max(.3,pile)*(1.-charred);
    radiance+=vec3f(1.,.165,.013)*ember*(2.12+9.3*seed.g)+vec3f(8.4,4.2,1.21)*ember*ember;
}
if(tag==264.){
    let st=p.xy-vec2f(-1.42,3.54);
    let radius=length(st);
    let angle=atan2(st.y,st.x);
    let grooves=(1.-smoothstep(.002,.006,fwidth(radius)));
    let sunburst=cos(angle*228.+1.72*cos(radius*172.))*(1.-smoothstep(.005,.021,fwidth(st.x)));
    let guilloche=cos((radius+.0037*cos(28.*angle))*962.);
    let worn=tex(st*5.741);
    let fineLines=survey(spatial*9.347,normalize(s.n),basis,5);
    let hatch=sunburst*.049+grooves*.053*guilloche;
    n=normalize(n+fineLines.d*.167+vec3f(worn.gb-.5,.0)*.057);
    a*=max(.34,1.+.255*fineLines.z+.263*(worn.r-.5)+hatch);
    r=clamp(r+.104*fineLines.g+.119*(worn.g-.5)+.147*hatch,.112,.43);
    radiance+=a*vec3f(.027,.113,.171)*(.58+radius*radius);
}
