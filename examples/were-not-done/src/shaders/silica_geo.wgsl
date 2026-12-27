// Begin with the metallisation submerged below the passivation. Its
// 32-micrometre relief emerges at the leading edge of the dose transition.
// Local +Z points out of each star.
// BODY
 if(tag==208.){
    let delta=.007*ob.motion.y;
    let rise=smoothstep(.047+delta,.205+delta,c.tick.x);
    p.z-=1.476*(1.-rise);
 }
