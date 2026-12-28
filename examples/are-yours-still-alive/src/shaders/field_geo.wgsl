// BODY
    let time=c.aux[0].x;
    if ob.detail.w==456. || ob.detail.w==457.{
        let stem=ob.m[3].xz;
        let v0=c.aux[1];
        let lane=round((stem.x-v0.x)/v0.y);
        let x=abs(stem.x-(v0.x+lane*v0.y));
        let z=stem.y-v0.z+abs(lane)*v0.w;
        let laneMask=1.-smoothstep(5.613,5.937,x);
        let shear=laneMask*(1.-smoothstep(5.917,6.771,z));
        let flex=smoothstep(6.17,6.83,z)*(1.-smoothstep(6.83,7.311,z));
        let wave=sin(.91*stem.x+.593*stem.y-time*3.13);
        let gust=.717*wave+.161*sin(2.713*stem.x+1.79*stem.y-time*6.71)
                   +.143*sin(7.*stem.y+time*8.371+ob.motion.x);
        let height=sat(p.y*1.07);
        let breeze=vec2f(.079+.137*gust+.039*ob.motion.x,.029+.067*wave);
        let sweep=vec2f(.0,-.131*flex-.236*shear)*laneMask;
        let bend=height*height*(breeze*(1.-shear)+sweep);
        p.x+=dot(bend,ob.m[0].xz);
        p.z+=dot(bend,ob.m[2].xz);
        p.y-=dot(bend,bend)*.73;
        let stump=select(min(.19+.067*height,p.y),.071+.011*height,ob.detail.w==456.);
        p.y=mix(p.y,stump,shear);
        let remain=1.-.841*shear;
        p.x*=remain;
        p.z*=remain;
    }
    if c.fx.w==512. && ob.detail.w==544. {
        // Flatten the rotating tread against the terrace. Project back
        // down the rigid tyre's axis so the footprint stays on the soil.
        let up=vec3f(ob.m[0].y,ob.m[1].y,ob.m[2].y);
        let y=ob.m[3].y+dot(up,p);
        p+=max(.0,.059-y)*up/max(.00001,dot(up,up));
    }
    if c.fx.w==512. && ob.detail.w==548. {
        let q=ob.motion;
        let progress=fract(time*(1.17+.157*q.x)+q.y);
        let scale=smoothstep(.0,.117,progress)*(1.-smoothstep(.87,1.,progress));
        let turn=sin(q.w*19.+progress*3.11);
        let reach=sign(ob.m[3].x);
        let d=p.z;
        p.x+=d*turn*.39-.41*reach*smoothstep(.67,1.,progress);
        p.y+=.029*turn+.171*pow(1.-progress,4.)+q.z*.049;
        p.z-=2.14*progress;
        p.y=mix(-.11,p.y,scale);
    }
    if ob.detail.w==462. && ob.motion.x>=0. && ob.motion.x<8. {
        let on=c.aux[2u+u32(ob.motion.x)/4u][u32(ob.motion.x)%4u];
        p.x+=2.16*on*abs(sin(v.pos.y*PI+1.571))*sin(169.*time+4.71*ob.motion.x);
    }
