// Dominant bending mode of the two outer wing panels. Supports, beacons
// and flap housings share the same deflection and slope in airframe.flex.
fn alpsWing(x:f32)->vec2f{
    let t=c.eye.w-29.;
    let peak=.353*sin(t*3.13)+.154*sin(t*5.31+.621)+sign(x)*.074*sin(t*4.29);
    let u=max(.0,abs(x)-11.1)/21.4;
    return vec2f(peak*u*u,sign(x)*2.*u*peak/21.4);
}
// First mode in a gust. Clockwise rotation changes the height and therefore
// the loading along a blade. The derivative yields the local normal correction.
fn alpsFlutter(span:f32,ob:Object)->vec2f{
    let t=max(.0,(span-4.12)/81.84);
    let response=-.913-.43*sin(c.eye.w*1.691+ob.m[3].x*.00137)-.27*ob.m[1].y;
    return vec2f(response*t*t,response*2.*t/81.84);
}
// BODY
 if(tag==146.&&ob.params.x==0.){p.y+=alpsWing(p.x).x;}
 if(tag==153.){
    let windPoint=ob.m[3].xz;
    let gust=sin((c.eye.w-32.)*2.381+dot(windPoint,vec2f(.217,.116)));
    let amp=select(.0051,.071,ob.params.x>0.);
    p.x+=amp*gust*s2(max(.0,p.y));
 }
 if(tag==154.){
    let x=p.x-4.883*(c.eye.w-32.);
    p.y+=.087*sin(.711*x+.193*p.z)+.037*cos(x*1.681-.451*p.z);
 }
 if(tag==156.){p.z+=alpsFlutter(p.y,ob).x;}
// NORMAL
 if(ob.detail.w==146.&&ob.params.x==0.){n.x-=n.y*alpsWing(local.x).y;}
 if(ob.detail.w==156.){n.y-=n.z*alpsFlutter(local.y,ob).y;}
