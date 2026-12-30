// BODY
 if tag==577. {
    let vug=rock(q*length(ob.m[0].xyz)*3.11,n,3);
    let stone=tex(q.xz*.19+.211*q.y);
    let strata=rock(q*vec3f(.413,1.96,.417),n,13);
    let bed=cos(37.*q.y+13.*q.z+4.71*q.x+8.81*strata.z);
    n=normalize(n+.613*vug.d+.31*strata.d);
    a*=max(.043,1.+vug.z*1.27+.39*strata.z+.134*bed+.361*(stone.r-.5));
    r=.571+.161*stone.a;
    ao*=.53+.47*smoothstep(-.23,.52,q.y);
 }
 if tag==578. {
    let leaf=uv.x;
    let tint=uv.y;
    let tip=smoothstep(.71,1.,leaf);
    let side=pow(sat(dot(-v,sun)),4.);
    let flare=sat(abs(dot(sun,n))+.13);
    a*=.68+.289*tint+.18*tip;
    radiance+=vec3f(1.31,.557,.131)*(.014+.256*side)*ao*flare*
              (.33+.71*tint+.417*tip+1.61*smoothstep(1.,1.074,leaf));
 }
 if tag==410. && c.eye.w>222. {
    let right=p.xz+vec2f(c.aux[1].y,.0);
    // Her first independent heel strike lights the seams in the rock,
    // tapering into the nearest roads before the valley answers.
    let delta=right-vec2f(.809,-.84);
    let radius=length(delta);
    let rockNoise=tex(right*.197+vec2f(.31,.194));
    let veins=tex(right*vec2f(.251,2.07)+rockNoise.gb*.41);
    let lane=1.-smoothstep(.032,.84,abs(sin(13.*right.y+2.67*veins.r+8.*rockNoise.g)));
    let bank=smoothstep(.016,.54,radius)*(1.-smoothstep(1.25,2.66,abs(right.y+.319)));
    let t=max(.0,c.eye.w-222.067);
    let front=2.69*t+5.73*t*t;
    let seam=exp(-s2((radius-front)*2.59/(1.+front*.284)))*smoothstep(.073,.26,t);
    let trace=smoothstep(-.047,.17,front-radius)*(.18+.69*exp(-s2((radius-front)*.937)));
    let red=mix(vec3f(1.,.317,.036),vec3f(.743,.947,1.),exp(-radius*3.1));
    radiance+=red*bank*(.173*seam+lane*(trace*.69+seam*.52))*smoothstep(.212,.717,veins.b);
    let dry=smoothstep(222.73,224.12,c.eye.w)*smoothstep(.741,2.37,abs(right.y+.319));
    r=mix(r,.644,dry);
    a*=1.-dry*.17;
    ao*=1.-dry*.37;
 }
