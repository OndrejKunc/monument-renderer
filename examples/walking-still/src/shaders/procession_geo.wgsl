// Translate the final world-space surface back into each instance's frame.
// A tilted stone, palm frond and gold roof tile all rise along gravity.
fn historyShift(ob:Object,travel:vec3f)->vec3f{
    let x=ob.m[0].xyz;
    let y=ob.m[1].xyz;
    let z=ob.m[2].xyz;
    let n=cross(y,z);
    let det=dot(x,n);
    if(abs(det)<1.e-14){return ZERO;}
    return vec3f(dot(n,travel),dot(cross(z,x),travel),dot(cross(x,y),travel))/det;
}

// BODY
 if(ob.params.w<= -81. && ob.params.w>= -85.){
    let t=c.eye.w;
    let court=ob.params.w== -82.;
    if((court && t<63.47) || (!court && t>65.38)){return ZERO;}
    if(tag==246.){p=(processionPose(v,ob)*vec4f(v.pos,1.)).xyz;}
    let po=(ob.m*vec4f(p,1.)).xyz;
    let at=select(ob.m[3].xyz,vec3f(ob.motion.y,-.003,ob.motion.z),ob.motion.w== -77.);
    let px=at.x+c.aux[0].x-c.aux[5].x;
    let id=fract(sin(53.3*px+7.82*at.z+39.24*at.y)*84.147);
    let far=smoothstep(3.,21.,-at.z);
    let advance=clamp(px*.062,-.357,.357);
    let height=max(.0,at.y);
    let arch=tag==200. || tag==201. || tag==202. || tag==0. || tag==221. || tag==243.;
    let courtDate=64.37-advance-.173*far+.029*min(11.,height)+.053*id;
    let join=64.33-advance+.096*id;
    let vanish=65.053-advance-.17*far-.008*min(26.,height);
    var displacement=ZERO;
    if(!court){
       // The three stone mountains grow course by course. Each block
       // settles into the course beneath it on a shallow inward arc.
       if(ob.params.w== -83.){
           let finish=60.16+.065*at.y+.136*id;
           let build=smoothstep(finish-.426,finish,t);
           if(build<=0.){return ZERO;}
           displacement+=vec3f((id-.5)*1.71,-2.61,.71)*(1.-build);
           displacement.y+=.27*sin(PI*build);
           p*=.17+.83*build;
       }
       if(ob.params.w== -84.){
           // The unbroken inner core never shows above the last laid course.
           p.y*=sat((t-60.61)/(.065*ob.params.z));
       }
       if(tag==243.){
           let crown=smoothstep(61.72,62.43,t);
           displacement.y+=3.31*(1.-crown);
           p*=crown;
       }
       if(tag==205.){
           let sand=smoothstep(64.416,64.742,t+.091*po.x);
           displacement.y-=.271*sand;
       }else{
           var leave=smoothstep(vanish-.54,vanish,t);
           var sink=select(4.79+height,13.+height,arch);
           // Both cables, the sled and its pullers travel as a unit.
           if(ob.motion.w== -76. || (tag==246. && ob.params.x==4.)){
              leave=smoothstep(64.291,64.864,t);
              sink=4.79;
           }
           if(ob.params.w<= -83.){
              leave=smoothstep(64.225,65.343,t);
              sink=ob.params.z+1.031;
           }
           displacement.y-=sink*leave;
           if(leave>=1.){return ZERO;}
       }
    }else{
       // A staggered front lifts each tier and opens both wings. Distant
       // standards precede the near guard, as if we overtook a parade.
       let finish=select(64.947-advance-.41*far,courtDate+.43,arch);
       let rise=smoothstep(finish-.691,finish,t);
       let tile=arch && (abs(at.z)<9. || (tag==200. && abs(at.y+.143)<.001)) && abs(at.y)<.519;
       if(rise<=0. && !tile){return ZERO;}
       let depth=select(3.84+height,7.19+height,arch);
       displacement.y-=depth*(1.-rise);
       if(tile){
          let settle=smoothstep(join-.132,join+.29,t);
          displacement.y=-.396*(1.-settle)+.029*sin(PI*settle);
       }
       if(arch && at.y>1.){
          displacement.x+=.234*(id-.5)*sin(PI*rise);
       }
    }
    p+=historyShift(ob,displacement);
 }
 if((ob.params.z== -63. && c.eye.w>65.27) || (ob.params.z== -64. && c.eye.w<63.81)){
    return ZERO;
 }
