// Seam starts at the same angle as the live torch. Travel is measured
// in turns from the tip. A quenched bead remains all the way around.
// BODY
if(tag==387.){
 let vOrb=pow(abs(dot(n,v)),.71);
 a=vec3f(.061,.381,1.);
 let power=select(c.aux[2].w,c.aux[3].w,p.x>c.aux[4].x);
 radiance+=vec3f(.317,.791,1.141)*(27.*vOrb+14.)*power;
}
if(tag==388.){
 let ctr=vec3f(sign(p.x)*1.627+c.aux[4].x,-2.841,.644);
 let d=p-ctr;
 let t=fract((atan2(d.y,sign(p.x)*d.x)-1.32)/TAU+1.);
 let h=c.aux[4].y-t;
 let cooled=smoothstep(.011,.082,h);
 let fresh=exp(-525.*abs(h));
 let done=step(0.,h);
 let cut=.5+.5*sin(t*TAU*116.+1.471*sin(47.*t));
 r=.29+.13*cut*done;
 a=mix(vec3f(.025,.027,.037),vec3f(.483,.419,.377)*(.8+.41*cut),done);
 radiance+=vec3f(2.71,.343,.031)*(.48+.62*cut)*(1.-cooled)*done*(1.-smoothstep(136.01,136.27,c.eye.w));
 let power=select(c.aux[2].w,c.aux[3].w,p.x>c.aux[4].x);
 radiance+=vec3f(.162,.693,.918)*fresh*power*3.47;
}
