// BODY
 if(tag==785.){
    radiance+=vec3f(1.,.667,.261)*c.aux[3].w*12.61;
    a=vec3f(.0);m=.95;r=.93;
 }
 if(tag==786.||tag==787.||tag==788.){
    ao=1.;
    let t=c.eye.w-126.59;
    let gold=vec3f(1.,.427,.053);
    let pearl=vec3f(1.,.846,.449);
    let cold=vec3f(.041,.413,1.);
    let height=q.y+.143*sin(3.2*q.x+q.z);
    let tidal=smoothstep(height-.433,height+.46,(t-1.11)*4.91);
    let christen=exp(-s2(((t-1.11)*4.91-height-.073)*1.47));
    let fres=pow(1.-sat(dot(v,n)),2.41);
    let warm=mix(cold,gold,tidal);
    if(tag==786.){
        let bark=tex(.241*q.xz+.046*q.yx);
        let vein=exp(-s2((bark.r-.641)*37.));
        let grain=textureSampleLevel(field,smoothRep,vec2f(.527,.107)*vec2f(q.x+.671*q.z,q.y)+.123*bark.rb,.0);
        let striae=exp(-s2((grain.r-.646)*37.));
        let pore=smoothstep(.213,.914,grain.g);
        let pulse=exp(-s2((fract(.371*uv.x+.947*uv.y-t*.471)-.5)*11.61));
        let tint=mix(cold,warm,smoothstep(.03,.61,uv.y));
        radiance+=tint*(vein*.133+.186*fres+.026)*(1.+.416*prm.x);
        radiance+=tint*(pulse*.193+christen*.517);
        let tip=exp(-s2((c.aux[0].z-uv.x-.381)*1.811));
        radiance+=vec3f(.241,.671,1.)*tip*(.743+.681*smoothstep(.0,4.71,c.aux[0].z));
        radiance+=warm*striae*(.061+.117*pore);
        a*=(.173+.41*bark.b)*(.326+1.263*pore);
        n=normalize(n+(bark.brg-.5)*.136+(grain.rgb-.5)*.241);
    }
    if(tag==787.){
        let seed=fract(uv.x*69.37+uv.y*41.917);
        let life=.53+.47*sin(2.31*t+.73*q.x+31.7*seed);
        let bright=pow(seed,7.);
        let glint=pow(life,6.)*bright;
        let tint=mix(mix(cold,pearl,.391),mix(gold,pearl,.21+bright*.68),tidal);
        let facet=.576+.424*abs(n.y);
        radiance+=tint*(.166+.637*seed+1.42*bright+3.46*glint)*life*facet;
        radiance+=pearl*(1.46*christen+.094*bright);
        a*=.31*tidal;
    }
    if(tag==788.){
        let current=exp(-s2((fract(uv.x*.163-.416*t+.168*uv.y)-.5)*22.73));
        let tint=mix(cold,warm,smoothstep(.053,.737,uv.y));
        radiance+=tint*(.41+1.533*uv.y+3.76*current+.529*christen);
    }
 }
 if(tag==789.||tag==790.){
    let warm=vec3f(1.,.516,.114);
    let ice=vec3f(.117,.577,1.);
    let hue=mix(warm,ice,prm.x);
    if(tag==789.){
        let beam=sin(4.31*c.aux[0].y+q.x*.186+q.z*.236);
        radiance+=hue*(.331+.271*beam*beam);
    }else{
        let plasma=tex(q.xy*.36+.276*q.zx+.043*c.eye.w);
        radiance+=(hue+vec3f(.73,.7,.5))*(3.74+14.17*plasma.b);
    }
 }
