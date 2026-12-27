// The foil is a conformal layer over a hard spherical pressure shell.
// BODY
 if(tag==480.){
    let st=q.xy+.27*q.zy;
    let mark=tex(st*vec2f(3.41,.4)+.431);
    let hair=tex(st*vec2f(1.71,93.));
    let scuffK=tex((st*mat2x2f(.643,.766,-.766,.643))*vec2f(.58,17.41)+.171);
    let brush=pow(sat(scuffK.g*1.153),8.)*.23;
    let coating=.004+.061*mark.g+.036*hair.g+brush;
    let sealFade=smoothstep(.937,.98,uv.y);
    let raw=(.5+.5*normalize(n+.00047*(coating-.5)*d))*255.;
    let bin=round(raw);
    let extra=(raw-bin+.5)/128.;
    return GBuffer(vec4f(extra,.611+.28*coating+.221*sealFade),vec4f(bin,7.)/255.);
 }
 if(tag==481.){
    let terrycloth=survey(scaledPoint(ob,q)*8.7,normalize(s.n),basis,15);
    let threads=survey(scaledPoint(ob,q)*6.47,normalize(s.n),basis,9);
    n=normalize(n+terrycloth.d*.641+threads.d*.47);
    a*=max(.054,.946+.61*terrycloth.z+.37*threads.z);
    r=clamp(r+.139*terrycloth.g,.46,.91);
    a+=.074*p5(1.-sat(dot(v,n)));
 }
 if(tag==482.||tag==483.||tag==484.){
    let trim=survey(scaledPoint(ob,q)*4.34,n,basis,5);
    let micro=survey(scaledPoint(ob,q)*47.,n,basis,10);
    let metal=tag==484.;
    let rub=tag==483.;
    let maskK=select(.13,.307,metal);
    n=normalize(n+maskK*trim.d+select(.064,.207,rub)*micro.d);
    a*=max(.061,.974+maskK*trim.z+.061*micro.z);
    r=clamp(r+.091*trim.g+.023*micro.g,.136,.91);
 }
