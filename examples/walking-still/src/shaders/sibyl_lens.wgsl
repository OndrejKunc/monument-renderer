// Light scattered in air. The winged core is real, including its shadow.
// BODY
 if(c.backR.w>.0 && c.fx.w<46.){
    let offset=c.backR.xyz-c.eye.xyz;
    let depth=dot(offset,ray);
    let size=c.backR.w;
    if(depth>.0 && depth<dist+.157*size){
        let d0=ray*depth-offset;
        let x=length(d0)/max(.001,size);
        let voice=c.backL.w;
        let arm=exp(-s2(4.31*x));
        let gel=exp(-s2(9.63*x));
        let lens=exp(-s2(27.4*x));
        let aura=vec3f(.026,.517,1.273)*(.133*arm+.093*gel);
        let hot=vec3f(1.723,.737,.111)*(.103*lens+.027*gel);
        let note=exp(-s2((x-.133-.064*voice)/.009))*voice;
        col+=(aura+hot)*(1.+voice*1.343)+note*vec3f(.056,.267,.403);
    }
 }
