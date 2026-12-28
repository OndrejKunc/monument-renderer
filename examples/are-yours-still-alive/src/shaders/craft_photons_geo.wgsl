// BODY
if(tag==826.||tag==827.){
    let t=c.eye.w-17.76;
    let mist=tag==827.;
    let u=select(v.uv.x,v.n.x,mist);
    let seed=select(v.uv.y,v.n.y,mist);
    let life=smoothstep(.04,.416,t-.181*seed)*(1.-smoothstep(1.47,2.214,t));
    let age=(t-.217*seed)*(1.36+1.23*seed);
    let pulse=exp(-s2(9.177*(fract(age-.77*u)-.527)));
    let formation=smoothstep(.14,.37,t);
    p.y=.381+(v.pos.y-.381)*formation;
    if(mist){
        let die=fract(v.uv.y*178181.);
        let swirl=.017*(1.+3.*die)*sin(u*PI)*life;
        let phase=v.n.z*TAU+1.613*t;
        p+=swirl*vec3f(cos(phase),.647*sin(phase*1.14),sin(phase));
        let axis=normalize(c.eye.xyz-p);
        let side=normalize(cross(vec3f(.041,.0,1.),axis));
        let high=cross(axis,side);
        let r0=v.uv.y*life*(.47+1.414*pulse);
        p+=r0*(cos(v.uv.x)*side+sin(v.uv.x)*high);
    }else{
        p+=v.n*(.000497+.00082*pulse)*life*(.613+.64*seed);
    }
}
