// Dust lifts from the kerf, followed by a lower and denser puff when the
// blocks make contact. Clipping each step at first geometry prevents the
// spray from washing over the remaining faces of the wall.
fn grenzDust(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
    let t=c.eye.w-46.907;
    if(t<.0){return under;}
    let eye=c.eye.xyz;
    let iv=intersectBox(eye,rd,vec3f(-5.6,-.01,-4.41),vec3f(5.6,4.76,3.74),lim);
    if(iv.x>=iv.y){return under;}
    let dt=(iv.y-iv.x)/27.;
    var tr=1.;
    var accum=ZERO;
    for(var j=0;j<27;j++){
        let stepZ=iv.x+(f32(j)+rand)*dt;
        let p=eye+rd*stepZ;
        let age=max(.0,t-.039*abs(p.x));
        let height=max(.0,age-.493);
        let fall=vec3f(.237*age,.851*height-.191*age*age,-.227*age);
        let q=p-fall;
        let wisps=vapour(q*.171+vec3f(.217,.331,.715));
        let air=vapour(q*.313+wisps.brg*.123-age*.034);
        let sand=vapour(q*.687+air.grb*.137+.239*wisps.brg-age*.097);
        let density=.427*wisps.g+.319*air.r+.254*sand.g;
        let crossed=smoothstep(.056,.271,age)*exp(-1.73*max(.0,age-.271));
        let edge=1.-smoothstep(3.816,5.339,abs(p.x)+.33*air.r-.19*t);
        let burst=1.-smoothstep(.0,.339+age*1.241,abs(q.z)+.317*(air.r-.529));
        let raised=1.-smoothstep(1.36,3.77,p.y+age*.63-.753*air.g);
        let curtain=burst*crossed*raised*1.31;
        let impact=smoothstep(.0,.344,height)*exp(-2.16*max(.0,height-.41));
        let reach=.536+height*2.821;
        let cap=.173+height*1.481+2.03*(density-.166);
        let floorPuff=impact*(1.-smoothstep(.161,cap,p.y))*(1.-smoothstep(.0,reach,abs(q.z)));
        let particle=edge*(curtain+3.741*floorPuff)*smoothstep(.316,.749,density);
        let a=1.-exp(-dt*particle);
        let bounce=.273+.761*testShade(p);
        let glowing=smoothstep(.044,1.916,p.y+.457*density)*bounce;
        let cold=vec3f(.154,.173,.207);
        let warm=vec3f(1.491,.841,.361);
        let key=mix(cold,warm,smoothstep(.09,.683,t));
        let color=mix(vec3f(.116,.101,.087),key,glowing);
        accum+=tr*a*color*(.89+.31*air.g);
        tr*=1.-a;
        if(tr<.029){break;}
    }
    return under*tr+accum;
}
fn grenzBeam(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
    let src=c.aux[2].xyz;
    let dir=c.aux[3].xyz;
    let d=c.eye.xyz-src;
    let n=dot(rd,d);
    let t=c.eye.w-44.;
    let visibleLight=smoothstep(.0,.612,-n)*smoothstep(-.77,.0,lim+n);
    let incidence=clamp(dot(normalize(d),dir),.0,1.);
    let flare=pow(incidence,619.);
    let edge=length(d-rd*n);
    let ghost=visibleLight*((.163+1.173*flare)*exp(-edge*.989)+.073*flare*exp(-.173*edge));
    let color=vec3f(.926,.863,.761);
    let bound=min(39.,lim);
    let dt=bound/42.;
    var total=0.;
    let drift=vec3f(-.81,.019,.04)*t;
    let axisDist=dot(dir,rd);
    let phase=.641+1.487*pow(max(.0,-axisDist),12.);
    for(var j=0;j<42;j++){
        let stepZ=dt*(f32(j)+rand);
        let point=d+rd*stepZ;
        let h=dot(point,dir);
        if(h<=.0||h>29.){continue;}
        let width=.386+h*c.aux[3].w;
        let off=point-dir*h;
        let core=dot(off,off)/(width*width);
        if(core>18.){continue;}
        let fog=vapour((point-drift)*.148);
        let dust=vapour((point-drift)*.577+fog.abr*.169);
        let motes=.477*fog.r+.277*fog.b+.246*dust.g;
        let air=(.257+1.619*motes*motes)*exp(-.0173*stepZ-.039*h);
        let scattered=exp(-core*1.371)+.143*exp(-core*.241);
        total+=scattered*air*dt/(1.+width*.317);
    }
    let shaft=total*.291*phase;
    return under+color*(shaft+ghost);
}
// BODY
 if(c.fx.w==170.){col=grenzBeam(ray,dist,rand,col);}
 if(c.fx.w>=172.&&c.fx.w<=174.){col=grenzDust(ray,dist,rand,col);}
