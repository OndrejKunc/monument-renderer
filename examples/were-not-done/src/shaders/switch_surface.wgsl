// Railway optics and the dark lacquer of the counter case.
// BODY
if(tag==260.){
    let st=spatial;
    let casting=survey(st*3.314,normalize(s.n),basis,6);
    let tiny=survey(st*11.837,normalize(s.n),basis,4);
    let mark=tex((p.xy+p.z*vec2f(.814,-.33))*7.436);
    let wearout=smoothstep(.552,.786,.46*mask.r+.521*mark.b+.147*tiny.z);
    let oxide=smoothstep(.657,.896,wearout*.631+.42*detail.r);
    let wet=tex(p.xy*vec2f(2.911,.32));
    let beads=droplet(p,n,81.,.837);
    let drops=droplet(p,n,232.,.723);
    let cream=smoothstep(.431,.861,casting.z*.174+.48*tiny.z+.36*mark.b+.437*mark.g);
    let aged=vec3f(.062,.041,.019)*(.63+wet.r);
    a*=max(.29,1.+1.286*casting.z+.562*tiny.z-.469*wet.b);
    a=mix(a,mix(aged,vec3f(.28,.29,.26),cream),oxide*.736);
    r=clamp(r+.211*tiny.g+.154*casting.g-.122*wet.g-beads.w*.237-drops.w*.117,.081,.761);
    n=normalize(n+.264*casting.d+.176*tiny.d+.453*beads.xyz+.374*drops.xyz);
}
if(tag==261.){
    let on=select(c.aux[1].z,1.-c.aux[1].z,prm.x>.0);
    let st=spatial.xy/.119;
    let delim=length(st);
    let theta=atan2(st.y,st.x);
    let ridge=delim*19.;
    let normal=normalize(vec3f(st.x*.311,st.y*.311,1.));
    let light=select(vec3f(1.,.026,.006),vec3f(.011,.823,.317),prm.x>.0);
    let dir=refract(-v,normal,.63);
    let depth=st+.193*dir.xy;
    let grooveWidth=fwidth(ridge);
    let ring=cos(6.2831853*ridge+.157*cos(theta*12.))*(1.-smoothstep(.21,.856,grooveWidth));
    let inner=exp(-dot(depth,depth)*2.46);
    let fres=pow(max(.0,cos(ridge*TAU)),16.)*(1.-smoothstep(.17,.703,grooveWidth));
    let fluting=sin(187.*depth.x+.33*depth.y)*cos(141.*depth.y)*(1.-smoothstep(.006,.026,fwidth(depth.y)));
    let fibre=tex(depth*.783);
    let halo=pow(max(.0,cos(theta*24.)),12.)*smoothstep(.81,.914,delim);
    let glow=max(.0,.517+.28*ring+.411*fres+.451*inner+.183*fluting+.413*halo)*(.614+.696*fibre.r);
    let glass=mix(normal,n,.226);
    let bead=droplet(p,normal,174.,.871);
    let drop=droplet(p,normal,61.,.769);
    n=normalize(glass+.031*(fibre.rgb-.5)+.831*bead.xyz+.631*drop.xyz);
    a=light*.073*(.21+glow*1.41);
    m=.236;r=clamp(.142+.066*detail.g-.124*drop.w,.036,.331);
    emission=.0;
    radiance+=light*glow*(.031+on*8.944)*(.264+inner*.733)*(.621+.377*smoothstep(-.2,.6,dot(v,n)));
    radiance+=vec3f(1.,.652,.427)*(.016+.14*on)*exp(-dot(depth,depth)*13.17);
}
// Ink and paper share one relief and UVs, so both bend through the rollers.
if(tag==262.){
    let xy=uv*vec2f(2.1,2.97);
    let lint=tex(xy*vec2f(1.37,16.9));
    let fleck=tex(xy*vec2f(23.1,37.28));
    let cloud=tex(xy*.611+.026*lint.r);
    let patina=tex(xy*vec2f(1.7,1.43));
    let age=cloud.g*.47+.23*patina.b+.3*lint.r;
    let handmade=survey(spatial*2.761,normalize(s.n),basis,14);
    let nap=lint.r*.371+fleck.g*.456+.173*patina.b;
    let ed=min(uv,vec2f(1.)-uv);
    let wearout=smoothstep(.29,.83,age)*(1.-smoothstep(.0,.121,min(ed.x,ed.y)));
    let paperColor=ob.pigment.rgb*(.813+.226*nap+.184*handmade.z+.161*age)*
            mix(vec3f(1.),vec3f(.927,.781,.65),wearout);
    a=paperColor;r=.829+.084*nap;
    n=normalize(n+.173*handmade.d+.064*vec3f(lint.grb-.5)+.113*(fleck.rgb-.5));
    if(prm.y<.5){
        let coord=vec2f(uv.x,1.-uv.y);
        let sep=textureSample(atlas,linearAtlas,coord);
        let fineSep=textureSample(atlas,linearAtlas,coord+.00034*(fleck.rg-.5));
        let ink=mix(sep,fineSep,.29);
        let typed=vec3f(.014,.019,.027)*(.49+nap+1.23*patina.b);
        let drawing=vec3f(.024,.081,.127)*(.71+.773*lint.g);
        let line=sat(ink.g*(1.026-.097*nap)*1.47);
        a=mix(a,drawing,ink.w*.148);
        a=mix(a,drawing,line);
        a=mix(a,typed,ink.r);
        let wet=sat(ink.b*1.092)*c.aux[1].z*select(0.,1.,prm.x>.5);
        let pinhole=smoothstep(.519,.773,.61*fleck.r+.33*patina.r+.14*lint.g);
        let drop=smoothstep(.632,.812,.697*lint.b+.366*fleck.g+.127*handmade.z);
        let redInk=vec3f(.327,.0076,.0062)*(.91+.321*nap+handmade.z);
        a=mix(a,redInk,wet*(max(.0,1.-.247*pinhole-.791*drop)));
        r=mix(r,.573+nap*.13,wet);
    }
}
if(tag==263.){
    let grain=survey(spatial*3.119,normalize(s.n),basis,10);
    let dust=tex(spatial.xy*9.671);
    a*=max(.231,1.+grain.z*1.3+(dust.r-.5)*.417);
    n=normalize(n+.331*grain.d+.17*(fine.rbg-.5));
    r=clamp(r+.276*grain.g,.34,.932);
}
