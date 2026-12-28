// The fronts that awaken each branch use cumulative distance from the same
// root, not world height. A lower twig cannot detach from its parent.
// BODY
 if(tag==786.||tag==787.||tag==788.){
    let t=c.eye.w;
    let extent=c.aux[0].z;
    let sap=smoothstep(.193,7.681,extent);
    if(tag==787.){
        let hinge=vec3f(v.uv.x,v.ao,v.uv.y);
        let seed=fract(v.uv.x*69.37+v.uv.y*41.917);
        let life=smoothstep(-.131,.721,extent-length(v.n));
        let leaf=p-hinge;
        let s=sin(7.7*t+2.7*hinge.x+15.481*seed);
        p=hinge+leaf*life;
        p.y+=.341*s*life*length(leaf);
        p.x+=.174*cos(5.3*t+p.y+11.17*seed)*life*length(leaf);
        // A few of the earliest leaves let go in the first gust of autumn.
        let autumn=max(.0,t-128.807-fract(71.37*seed)*.894);
        let drift=autumn*smoothstep(.909,.976,seed)*life;
        p.y-=1.31*drift*drift;
        p.x+=drift*(.617+.23*sin(4.31*t+31.1*seed));
        p.z+=drift*.431*cos(2.487*t+33.961*seed);
    }else{
        let width=select(1.714,.381,tag==788.);
        let age=smoothstep(-.031,width,extent-v.uv.x);
        p-=v.n*v.ao*(1.-age);
    }
    let leaf=smoothstep(1.63,6.91,p.y);
    let wave=(.047+.132*leaf)*sin(.61*p.y-.714*p.x+1.516*t)*leaf;
    p.x+=wave;
    p.z+=.634*wave;
    let spread=.116+.884*smoothstep(.074,5.313,extent);
    p.x*=spread;
    p.z*=spread;
    p.y*=.607+.393*sap;
    if(extent<.0){p=vec3f(.0);}
 }
