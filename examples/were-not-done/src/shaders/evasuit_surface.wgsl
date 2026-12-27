// Thread-scale cues are in metres and rotate with the arm and the station.
// Suppress each family separately at its own pixel limit. The wide restraint
// braid is still visible when the smaller glass threads are subpixel.
fn evaSample(x:f32)->vec2f{
    let w=1.-smoothstep(.187,.644,fwidth(x));
    return vec2f(sin(x*TAU),cos(x*TAU))*w;
}
fn evaTangent(p:vec3f,st:vec2f,n:vec3f)->mat3x3f{
    let sx=dpdx(st);let sy=dpdy(st);
    let dx=dpdx(p);let dy=dpdy(p);
    let axis=select(vec3f(0.,1.,0.),vec3f(1.,0.,0.),abs(n.y)>.959);
    let orient=select(-1.,1.,sx.x*sy.y>sx.y*sy.x);
    let u0=orient*(dx*sy.y-dy*sx.y);
    let u1=u0-n*dot(u0,n);
    let u=normalize(select(cross(axis,n),u1,dot(u1,u1)>1.e-26));
    let v0=cross(n,u);
    let v=v0*select(-1.,1.,dot(v0,orient*(dy*sx.x-dx*sy.x))>.0);
    return mat3x3f(u,v,n);
}
fn evaWeave(st:vec2f,pitch:f32,tw:f32)->vec4f{
    let q=st*vec2f(1.,.934)/pitch;
    let warp=evaSample(q.x);
    let weft=evaSample(q.y);
    let pair=evaSample(.5*(q.x+q.y));
    let twill=evaSample((q.x-q.y)*.3333);
    let top=.5+.327*mix(pair.y,twill.y,tw);
    let slope=mix(weft.x,warp.x,top);
    let groove=mix(weft.y,warp.y,top);
    let variation=groove*.147+.062*pair.y+.119*twill.y+.031*warp.y*weft.y;
    let dx=.232*warp.x*top+.057*pair.x+.097*twill.x;
    let dy=.221*weft.x*(1.-top)+.047*pair.x-.098*twill.x;
    return vec4f(dx,dy,variation,slope);
}
fn evaTape(st:vec2f,pitch:f32)->vec3f{
    let a=evaSample(st.x/pitch);
    let b=evaSample(st.y/pitch);
    let c=evaSample(st.x/pitch*2.);
    let d=evaSample(st.y/pitch*2.);
    let lineA=s2(.5+.5*a.y);let lineB=s2(.5+.5*b.y);
    let seamA=s2(lineA)*(.5+.5*c.y);
    let seamB=s2(lineB)*(.5+.5*d.y);
    return vec3f(.043*a.x*lineA+.019*c.x,.043*b.x*lineB+.019*d.x,
                .087*(seamA+seamB)-.018*(lineA+lineB));
}
fn evaNeedle(st:vec2f)->f32{
    let cell=round(atan2(st.x,st.y+1.e-10)*12./TAU)*TAU/12.;
    let pt=st-vec2f(sin(cell),cos(cell))*(.088/3.);
    let turn=abs(fract(.5+atan2(pt.x,pt.y+1.e-10)*5./TAU)-.5)*TAU/5.;
    let azimuth=length(pt)*vec2f(sin(turn),cos(turn));
    let root=vec2f(.0,.088/18.);
    let edge=vec2f(.224513988,-.690983006)*(.088/18.);
    let h=sat(dot(azimuth-root,edge)/dot(edge,edge));
    return length(azimuth-root-h*edge);
}
// BODY
 if(tag==520. || tag==521. || tag==526.){
    let shoulder=select(.0,1.,tag==526.);
    let tape=select(.0,1.,tag==521.);
    let shell=1.-max(tape,shoulder);
    let g=tex(uv*vec2f(7.21,6.41)+vec2f(.711,.049));
    let h=tex(uv*vec2f(21.79,22.17)+vec2f(.117,.627));
    let loom=uv+vec2f(.00084,.00061)*(g.rb-.5)+.0000473*(h.gr-.5);
    let pitch=prm.x;
    let jacquard=loom*mix(vec2f(1.),vec2f(.789,1.076),shoulder);
    let mesh=evaWeave(jacquard,pitch,max(shoulder,tape));
    let braid=evaTape(loom,pitch*12.77);
    let line=evaSample(dot(loom,vec2f(.934,-.817))/(pitch*4.371));
    let cloth=textile(uv*2.941+vec2f(.017,.441),9);
    let fibre=textile(uv*6.72+vec2f(.713,.167)+g.rg*.00061,9);
    let thread=tex(loom*71.43+g.rg*.004);
    let f0=evaTangent(p,uv,n);
    let sheen=s2(1.-sat(dot(v,n)));
    let grain=(cloth.xy*.311+fibre.xy*.217)+.044*(g.rb-.5)+.031*(h.gb-.5);
    let ripstop=mix(vec2f(.041*line.x,-.039*line.x),braid.xy,shell);
    let mic=grain+mesh.xy*(.657+.473*shoulder)+ripstop;
    n=normalize(n+f0[0]*mic.x+f0[1]*mic.y);
    let twill=mesh.z*(.533+.636*shoulder+.294*tape)+mix((.051-.029*shoulder)*line.y,braid.z,shell);
    let pickup=.096*(g.r-.5)+.088*(h.r-.5)+.057*(thread.g-.5);
    a*=clamp(1.038+.574*cloth.z+.369*fibre.z+pickup+twill,.57,1.71);
    r=clamp(r+.113*(g.g-.5)+.16*fibre.w-.087*mesh.w-.051*twill,.48,.932);
    m=.011;
    a+=vec3f(.027,.033,.049)*sheen*(.361+.611*shoulder);
    if(tag==526.){
        // Depress the navy cloth as the needle enters it around each point.
        let pen=evaNeedle(uv);
        let edge=exp(-s2(pen/.000471));
        let twist=evaSample((jacquard.x+2.134*jacquard.y)/.000197+thread.g*.117);
        let fineLay=.047*twist.y+.081*(thread.g-.5);
        n=normalize(n+(f0[0]+f0[1])*.046*twist.x);
        a*=1.+fineLay+.047*(fibre.r-fibre.b);
        r=clamp(r-.087*twist.x-.014*thread.g,.449,.921);
        let hem=1.-smoothstep(.00091,.00731,min(.05-abs(uv.y),.072-abs(uv.x)));
        let track=exp(-s2((min(.05-abs(uv.y),.072-abs(uv.x))-.0042)*1771.));
        a*=1.-.244*edge-.257*hem-.301*track;
        ao*=.99-.137*edge-.147*hem;
        // The glancing blue reflection of the yarn is weaker than its colour.
        let grazing=pow(sat(1.-abs(dot(v,n))),3.);
        a+=vec3f(.0023,.005,.014)*grazing;
        r+=.041*edge;
    }
 }
 if(tag==522.){
    let q=uv/prm.x;
    let cellA=evaSample(q.x);
    let cellB=evaSample(q.y);
    let tyre=evaSample((q.x+q.y)*.5);
    let knob=s2(sat(.25*(cellA.y+cellB.y)+.5));
    let grain=textile(uv*4.931,9);
    let tbn=evaTangent(p,uv,n);
    let delta=.173*vec2f(cellA.x,cellB.x)*knob+.0261*tyre.x+.213*grain.xy;
    n=normalize(n+tbn[0]*delta.x+tbn[1]*delta.y);
    a*=.917+.179*knob+.23*grain.z+.043*tyre.y;
    r=clamp(r+.071-.061*knob+.113*grain.w,.47,.86);
 }
 if(tag==523. || tag==524. || tag==525.){
    let baked=select(.0,1.,tag==523.);
    let turned=select(.0,1.,tag==524.);
    let seal=select(.0,1.,tag==525.);
    let st0=spatial.xy+spatial.z*vec2f(.327,-.54);
    let st1=spatial.zy+spatial.x*vec2f(-.517,.71);
    let frost=tex(st0*5.017+vec2f(.161,.95));
    let bead=tex(st1*16.33+vec2f(.071,.576));
    let chip=tex(st0*39.13+bead.gb*.00361);
    let milled=tex(vec2f(st1.x*4.41,spatial.y*67.3)+vec2f(.313,.77));
    let cut=evaSample(spatial.y/.000266+chip.b*.141);
    let tool=(milled.g-.5)*.381+.097*cut.x;
    let g0=.091*(bead.r-.5)+.064*(frost.r-.5)+.047*(chip.g-.5);
    let tooth=vec3f(bead.g,chip.r,frost.b)-.5;
    let striation=basis*vec3f(.031*tool,tool,.044*tool);
    n=normalize(n+(basis*tooth)*(.029+.073*seal+.011*baked)+striation*.541*turned);
    r=clamp(r+g0+.279*turned*tool+.039*seal*(bead.g-.5),.133,.819);
    a*=1.+(.73+.44*seal)*g0+.064*turned*tool;
    ao*=1.-.051*seal*(1.-sat(dot(n,v)));
 }
 if(tag==527. || tag==528. || tag==529.){
    let yellow=select(.0,1.,tag==527.);
    let rim=select(.0,1.,tag==528.);
    let nap=tex((spatial.xy+spatial.z*vec2f(-.731,.313))*39.77);
    let fleck=tex((spatial.zy+spatial.x*vec2f(-.327,.721))*107.91);
    let subtle=vec3f(nap.g,nap.b,fleck.r)-.5;
    n=normalize(n+basis*subtle*(.147+.094*yellow));
    let filament=evaSample((spatial.x+.46*spatial.y-.781*spatial.z)/.000119);
    let streak=.193*(nap.g-.5)+.071*filament.y+(.113+.197*yellow)*(fleck.b-.5);
    a*=1.071+streak+yellow*.102*prm.y;
    r=clamp(r+.093*(nap.r-.5)+.077*streak-.102*yellow*prm.y,.361,.757);
    let bright=s2(1.-sat(dot(n,v)));
    let fibreTint=mix(vec3f(.021,.031,.051),vec3f(.116,.059,.014),yellow);
    a+=fibreTint*bright*(.377+.627*rim+.37*yellow);
    m=.013+.087*yellow;
 }
 if(tag==531.){
    let weave=survey(spatial*6.11,n,basis,9);
    let cord=tex((spatial.xy+spatial.z*vec2f(.731,-.441))*6.71);
    n=normalize(n+.711*weave.d);
    a*=1.037+.657*weave.z+.19*(cord.g-.5);
    r=clamp(r+.171*weave.g+.113*(cord.b-.5),.417,.717);
 }
