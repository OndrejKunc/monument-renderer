// The moving heads share their bearings and centres with the fitted yokes
// beside the podium. Each sweep is occluded at the actual ray depth.
fn etoileSearchLights(ray:vec3f,lim:f32)->vec3f{
    let t=c.eye.w-76.771;
    let locations=array<vec2f,6>(vec2f(-30.913,-11.417),vec2f(-26.461,-19.294),
        vec2f(-13.31,-28.217),vec2f(16.741,-27.181),vec2f(26.461,-19.294),
        vec2f(30.813,-8.737));
    var total=ZERO;
    let peak=smoothstep(.817,1.763,t)+.631*smoothstep(3.191,5.917,t);
    let scale=1.-smoothstep(68.,124.,c.eye.y);
    for(var i=0;i<6;i++){
        let n=f32(min(i,5-i));
        let side=select(-1.,1.,i>=3);
        let xz=locations[i];
        let axis=normalize(vec3f(side*(.383-.171*n+.283*sin(t*1.173+n*.971)),1.,
                                -.153+.217*cos(t*.861+n*.941)));
        let position=vec3f(xz.x,1.04,xz.y)+.453*axis;
        let start=position-c.eye.xyz;
        let fog=exp(-length(start)*.00531);
        let g=dot(axis,ray);
        let along=(dot(start,ray)-g*dot(start,axis))/max(.0001,1.-g*g);
        let approach=c.eye.xyz+ray*clamp(along,.0,min(lim,277.));
        let motes=cloud((approach.xy+approach.zz*.37)*.057-vec2f(.053*t,.139*t));
        let tone=mix(vec3f(.161,.417,1.),vec3f(.557,.731,1.),.477*n);
        let radius=.0211+.0041*n;
        let centre=beam(ray,lim,position,axis,radius,153.,.297);
        let pollen=beam(ray,lim,position,axis,radius*2.813,139.,.613);
        let lamp=.416*centre+.197*pollen;
        total+=lamp*tone*fog*(.531+.917*motes);
    }
    return total*peak*scale;
}

// Haze from a bank of silver stage comets. The hot gas column is compact
// during ignition and thins as the plume rises into the prevailing breeze.
fn etoileFumes(ray:vec3f,lim:f32)->vec3f{
    let time=c.eye.w;
    let volley=array<f32,4>(78.491,79.309,81.631,82.937);
    var total=ZERO;
    for(var i=0;i<4;i++){
        let age=time-volley[i];
        if(age<.0 || age>2.171){continue;}
        let h=1.377+15.3*age-3.131*age*age;
        let hot=smoothstep(.0,.091,age)*(1.-smoothstep(.091,.671,age));
        let smoke=smoothstep(.0,.157,age)*(1.-smoothstep(.211,2.171,age));
        let width=1.861+1.717*age;
        for(var j=-1;j<=1;j+=2){
            let side=f32(j);
            let start=vec3f(side*(27.77+.711*age)+1.331*age,h,.619-.77*age);
            let axis=vec3f(.077,1.,.317);
            let direction=normalize(axis);
            let closest=clamp(dot(start-c.eye.xyz,ray),.0,lim);
            let point=c.eye.xyz+ray*closest;
            let col=vec3f(1.,.616,.211)*hot*.531+vec3f(.117,.157,.277)*smoke;
            let dust=cloud(vec2f(point.x+.411*point.z,point.y)*.413-age*vec2f(.117,.933));
            let hit=beam(ray,lim,start-direction*(.53*h),direction,.117,1.213*h,width);
            total+=col*hit*(.37+.97*dust);
        }
    }
    return total;
}
// BODY
 if(c.fx.w==270. && c.eye.y<124.){
    col+=etoileSearchLights(ray,dist);
    if(c.eye.w>=78.491){col+=etoileFumes(ray,dist);}
 }
