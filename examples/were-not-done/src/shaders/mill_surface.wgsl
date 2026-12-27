// BODY
if(tag==246.){
    let st=spatial;
    let q0=survey(st*1.276,normalize(s.n),basis,6);
    let q1=survey(st*5.916,normalize(s.n),basis,4);
    let noise=tex(st.xy*vec2f(2.16,4.114)+st.z*vec2f(-.92,1.684));
    let chipped=smoothstep(.676,.794,noise.r*.72+.393*detail.b+q1.z*.341);
    let bruised=smoothstep(.582,.811,mask.g*.667+.384*noise.b+.306*q0.z);
    let castWear=sat(chipped+bruised*.35);
    let base=q0.z*.78+q1.z*.54;
    let antique=vec3f(.134,.073,.043)*(.89+.673*noise.g);
    let rubbed=vec3f(.39,.331,.267);
    a=mix(a*max(.239,1.+base*1.766),mix(antique,rubbed,chipped*.316),castWear);
    r=clamp(r+q0.g*.454+q1.g*.33+castWear*.281,.179,.618);
    m=mix(m,.837,castWear);
    n=normalize(n+q0.d*.168+q1.d*.201+vec3f(noise.rbg-.5)*.069);
}
if(tag==247.){
    let dp=p.zy*vec2f(2.18,1.761);
    let bd=abs(fract(dp)-.5);
    let opacity=smoothstep(.379,.486,max(bd.x,bd.y));
    let g=textureSampleLevel(field,smoothRep,p.zy*.146,.0);
    let seed=h2(floor(dp));
    a*=.69+.611*seed;
    r=.61;
    emission=(.097+1.94*pow(seed,2.1)+.718*g.b)*(1.-opacity);
}
if(tag==248.){
    let st=p.xz*vec2f(1.238,1.637);
    let line=vec2f(st.x+.5*floor(st.y),st.y);
    let grout=abs(fract(line)-.5);
    let grid=1.-smoothstep(.481,.495,max(grout.x,grout.y));
    let cobble=tex(p.xz*.07);
    let width=tex(p.xz*.741);
    let aged=survey(p*.467,vec3f(.0,1.,.0),basis,2);
    a*=max(.141,.28+.44*grid+.43*cobble.r+1.421*aged.z+.211*h2(floor(line)));
    let oil=smoothstep(.417,.64,cobble.g*.828+.26*width.r);
    r=clamp(r+.316*aged.g-.216*oil+.064*(1.-grid),.16,.94);
    m=.197+.31*oil;
    n=normalize(n+aged.d*.31+vec3f(width.g-.5,0.,width.b-.5)*.096);
    let curb=abs(p.x+.41);
    let falloff=abs(fract((p.z-.45)/5.43+.5)-.5)*5.43;
    ao*=.38+.62*smoothstep(.877,1.593,falloff+.281*max(.0,curb-6.871));
}
if(c.fx.w==246.){
    // Colour of the side windows falling through the truss work.
    let z=p.z-.383*p.x;
    let y=p.y+.366*p.x;
    let u=abs(fract(z*.176+.5)-.5);
    let w=abs(fract(y*.151+.41)-.5);
    let frames=(1.-smoothstep(.268,.384,u))*(1.-smoothstep(.163,.341,w));
    let direction=normalize(vec3f(-1.,.47,-.27));
    let at=max(.0,dot(n,direction));
    radiance+=vec3f(.97,.883,.66)*frames*(a*at*.519+pow(max(.0,dot(reflect(-v,n),direction)),64.1)*.719);
}
