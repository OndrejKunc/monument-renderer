// BODY
 if(((prm.w== -81. && tag==205.) || (prm.w== -82. && tag==200.))
         && mo.y>.0 && p.y>-.11 && p.y<.066 && p.z< -2. && p.z> -9.49){
    let shade=processionContact(p,u32(mo.x),u32(mo.y));
    ao*=.38+.62*shade;
    a*=shade;
    if(prm.w== -81.){
        // Twin timber runners compress and scour the sand behind the sled.
        let age=c.eye.w-60.2;
        let sled=.078+.734*age+.019*sin(10.646*age-.73)+.007*sin(5.323*age)-c.aux[0].x;
        let delta=p.x-sled;
        let lane=abs(p.z+4.57)-.468;
        let run=1.-smoothstep(1.08,1.51,delta);
        let track=1.-smoothstep(.069,.127,abs(lane)+.011*(detail.r-.5));
        let crush=exp2(-s2(lane/.153)-s2(delta/1.26));
        a*=1.-.216*run*track-.403*crush;
        ao*=1.-.27*crush;
        n=normalize(n+vec3f(.0,.0,run*track*lane*1.713));
    }
 }
 if(prm.z== -63. || prm.z== -64.){
    // A diagonal follows the crimson robe across the old bronze and linen.
    let edge=64.559-.239*p.x-.124*(p.y-.83)+.051*sin(23.*p.y+11.*p.z)+.037*detail.b;
    let age=c.eye.w-edge;
    if((prm.z== -64.) != (age>=0.)){discard;}
    radiance+=vec3f(.64,.193,.022)*(.51+mask.g)*exp(-s2(age/.011));
 }
 if(prm.w== -83.){
    let id=fract(sin(53.3*(ob.m[3].x+c.aux[0].x-c.aux[5].x)+7.82*ob.m[3].z+39.24*ob.m[3].y)*84.147);
    // Resolve the weathering bed in object space. Local q is on the
    // individual block, so physical joints follow the moving courses.
    let quartz=tex(q.xy*.373+vec2f(.093,.011)*ob.m[3].y+.149*ob.m[3].z);
    let st=q.xy+vec2f(.041,.074)*(quartz.rb-.5);
    let horizontal=1.-smoothstep(.0,.163,.5-abs(st.y));
    let end=1.-smoothstep(.0,.109,.5-abs(st.x));
    let shade=sat(horizontal+.494*end);
    let salt=.71+.477*quartz.b+.212*detail.r;
    let grain=.083*(quartz.r-.5);
    let band=smoothstep(.22,.482,st.y+grain);
    let tool=(1.-smoothstep(.0,.197,abs(st.y+.39+grain)));
    let facing=1.-abs(n.y);
    a*=salt*(1.-facing*(.304*shade+.211*tool));
    ao*=1.-.273*shade;
    n=normalize(n+vec3f(.177*grain, (.187*band-.124*tool)*facing,.043*grain));
    // Skylight still reaches the tops of the steps on the lee side.
    let occluded=smoothstep(-.47,.31,-dot(n,c.sun.xyz));
    radiance+=a*occluded*vec3f(.23,.24,.31)*(.248+1.63*band+1.48*sat(n.y));
    let seal=c.eye.w-60.16-.065*ob.m[3].y-.136*id;
    radiance+=vec3f(.596,.265,.074)*exp(-s2(seal/.097))*(.36+id);
 }
 if(prm.w== -85.){
    let h=uv.y;
    let hem=1.-smoothstep(.0,.034,abs(h-.12));
    let edge=min(uv.x-.5*h,1.-.5*h-uv.x);
    let band=1.-smoothstep(.011,.043,edge+.014*(mask.g-.5));
    let day=smoothstep(61.91,62.52,c.eye.w);
    a=mix(a,vec3f(.117,.052,.016),.71*hem);
    radiance+=day*vec3f(.933,.533,.153)*(.37+band)*(.726+.43*mask.r);
 }
