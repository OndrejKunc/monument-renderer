// BODY
if(tag==849.){
    // Gilt cord woven into crimson damask. Filter it before the crane out.
    let warp=uv.x*TAU;
    let v0=uv.y;
    let border=(v0-.881)*13.36;
    let angle=warp*81.;
    let thread=tex(q.xy*.897+q.z*.565);
    let plait=abs(border-.741*cos(angle));
    let braid=abs(border+.741*cos(angle));
    let blur=max(.019,.41*fwidth(angle));
    let width=max(.181,blur);
    let cord=(1.-smoothstep(.0,width,min(plait,braid)))*min(1.,.19/width);
    let knots=(1.-smoothstep(.0,.43+blur,sqrt(s2(border)+s2(1.38*sin(angle)))))*min(1.,.49/width);
    let diamond=abs(abs(sin(warp*32.1))-.5+.5*cos(v0*41.4));
    let epaulet=(1.-smoothstep(.066,.14+blur,diamond))*min(1.,.34/width);
    let mask=smoothstep(.57,.72,v0)*(1.-smoothstep(.94,.99,v0));
    let glint=sat(1.37*cord+knots+.031*epaulet)*mask;
    let felt=.5+.5*sin(warp*451.+19.2*v0)*cos(88.*v0);
    let shine=pow(1.-sat(dot(v,n)),2.814);
    let gold=vec3f(.843,.464,.154);
    a=mix(a*(.71+.561*thread.r+.064*felt+.134*epaulet),gold,glint);
    r=mix(.491+.156*thread.g,.296,glint);
    n=normalize(n+(thread.gbr-.5)*.167);
    radiance+=a*(.087+.43*shine)+glint*gold*.16;
}
