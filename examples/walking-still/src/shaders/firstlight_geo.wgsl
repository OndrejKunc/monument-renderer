// BODY
 if(tag==430.){
    // Retreat the landfall massif behind the two flanks of the basin.
    let x=(ob.m*vec4f(p,1.)).x+c.aux[1].y;
    let rim=x-max(3.,.423*abs(p.z));
    p.y-=min(2400.,max(.0,rim)*2.1);
 }
 if(tag==410. || tag==411. || tag==452. || tag==453. || tag==455. || tag==577. || tag==578.){
    // A continuation of the same walked-on sand. Carry every stem
    // and piece of scree on its own patch as the edge falls away.
    var anchor=ob.m[3].xz;
    let sheet=tag==410. || tag==453. || tag==578.;
    if(sheet){anchor=(ob.m*vec4f(p,1.)).xz;}
    let x=anchor.x+c.aux[1].y;
    let z=anchor.y+.395;
    let tip=x+.136*sin(2.6*z-.7)+.193*cos(3.4*z)+.039*z*z;
    let wall=abs(z)+.289*sin(1.71*x-.7)+.173*cos(2.31*x-.421*z);
    let shoulder=select(.0,3.396*(1.-smoothstep(1.81,6.364,x)),z>.0);
    let promontory=max(tip-7.16,wall-3.13-shoulder);
    // The foreshore wraps round the back of the spur. A narrow lip at
    // either side of the path opens back out into the two headlands.
    let foreshore=x-.617-.36*max(.0,abs(z)-4.31)+.17*sin(z*1.21+.53);
    let rim=min(promontory,foreshore);
    let drop=1.096*s2(max(.0,rim))+1.071*s2(max(.0,rim-.7))+.219*smoothstep(-.491,.614,rim);
    if(sheet){p.y-=min(2800.,drop);}
    else if(rim>.231){return ZERO;}
    else{p-=vec3f(ob.m[0].y,ob.m[1].y,ob.m[2].y)*drop/
                   max(vec3f(.0000001),vec3f(dot(ob.m[0].xyz,ob.m[0].xyz),dot(ob.m[1].xyz,ob.m[1].xyz),dot(ob.m[2].xyz,ob.m[2].xyz)));}
 }
 if(tag==578.){
    let u=v.uv.x;
    let phase=1.97*c.eye.w+1.73*v.pos.z-.681*v.pos.x;
    let gust=.013*sin(phase)+.011*sin(2.41*phase+.648*v.pos.x);
    p.x-=u*u*(gust+.017*sin(phase*.673));
    p.z+=u*u*(.68*gust+.008*sin(.53*phase+2.139));
 }
