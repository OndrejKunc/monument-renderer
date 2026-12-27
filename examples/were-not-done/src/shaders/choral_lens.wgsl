// A restrained set of diffraction spikes on the first handset light.
// The source is carried by the rig and is tested against the depth buffer.
fn choralTorch(ray:vec3f,lim:f32)->vec3f{
    let source=c.aux[2].xyz-c.eye.xyz;
    let along=dot(source,ray);
    let width=max(.0001,length(source)*.00391);
    let line=normalize(source);
    let up=normalize(cross(line,vec3f(.0,1.,.0)));
    let t=vec2f(dot(ray,up),dot(ray,cross(line,up)));
    let polar=atan2(t.y,t.x);
    let radius=length(t);
    let star=pow(abs(cos(4.*polar+.333)),19.);
    let pulse=exp(-9.71*max(.0,c.eye.w-121.791));
    let halo=2.731*exp(-63.7*radius)+.141*exp(-8.471*radius);
    let streak=star*.441*exp(-24.13*radius);
    let k=smoothstep(121.739,121.791,c.eye.w)*(.691+2.31*pulse);
    let visibility=smoothstep(along-.019-width,along-.009,lim);
    let attenuation=.937/(.931+.017*dot(source,source));
    return vec3f(1.,.817,.531)*(halo+streak)*k*visibility*attenuation;
}
fn choralSweep(ray:vec3f,lim:f32)->vec3f{
    let t=c.eye.w;
    let rise=smoothstep(124.47,128.917,t);
    let hold=smoothstep(129.117,129.591,t);
    let on=smoothstep(129.591,129.713,t);
    let pulse=on*exp(-4.3*max(.0,t-129.717));
    let end=smoothstep(132.617,133.117,t);
    let scale=.29*rise*(1.-hold)+.77*on+.719*pulse+.317*end;
    var total=ZERO;
    let locations=array<vec2f,3>(vec2f(13.67,36.237),vec2f(37.17,35.917),vec2f(56.791,15.711));
    let phase=t-126.731;
    for(var i=0;i<12;i++){
        let group=i/4;
        let b=f32(group);
        let side=vec2f(select(-1.,1.,i%2==1),select(-1.,1.,i%4>=2));
        let turn=.791+.371*sin(phase*1.871+b*.617);
        let tilt=.531+.237*cos(2.31*phase-.913*b);
        let xz=locations[group]*side;
        let n=normalize(xz);
        let outwards=n*turn+vec2f(n.y,-n.x)*tilt*side.x*side.y;
        let axis=normalize(vec3f(outwards.x,1.,outwards.y));
        let source=vec3f(xz.x,.913,xz.y)+.501*axis;
        let hit=beam(ray,lim,source,axis,.043,58.,.317);
        let haze=beam(ray,lim,source,axis,.117,51.,.417);
        let d=source-c.eye.xyz;
        let g=dot(axis,ray);
        let closest=(dot(d,ray)-g*dot(d,axis))/max(.0001,1.-g*g);
        let p=c.eye.xyz+ray*clamp(closest,.0,min(lim,177.));
        let dust=cloud(p.xy*.131+.097*p.zz-vec2f(.107,.171)*phase);
        let tint=mix(vec3f(.217,.441,1.),vec3f(1.,.593,.211),.53+.47*sin(7.*b+1.11*phase));
        total+=tint*(.637*hit+.167*haze)*(.397+.99*dust)*exp(-length(d)*.0043);
    }
    return total*scale;
}
// Integrate a moving line of luminous gas above the cold spark heads.
fn choralFountains(ray:vec3f,lim:f32)->vec3f{
    let t=c.eye.w;
    let moments=array<f32,4>(129.617,131.091,132.871,133.917);
    var all=ZERO;
    for(var k=0;k<4;k++){
        let delta=t-moments[k];
        if(delta<.0||delta>1.91){continue;}
        for(var j=-1;j<=1;j+=2){
            if(j==1 && k<2){continue;}
            let last=min(lim,length(c.eye.xyz)+117.);
            let a=clamp((34.113*f32(j)-c.eye.z)/(ray.z+.00001),.0,last);
            let world=c.eye.xyz+ray*a;
            let unitX=select(10.25,20.5,k==1||k==3||(k==2&&j==1));
            let origin=select(.0,10.25,k==2&&j==1);
            let x=clamp(round((world.x-origin)/unitX)*unitX+origin,-41.,41.);
            let index=x/10.25;
            let age=max(.0,delta-.027*abs(index));
            let dir=normalize(vec3f(sign(x)*(.73+.841*abs(index)),20.137,f32(j)*.417));
            let height=.917+21.37*age-6.731*age*age;
            let width=.631+1.17*age;
            let axis=vec3f(x,.653,34.113*f32(j))+.241*dir*height;
            let hit=beam(ray,lim,axis,dir,.237,.913*height,width);
            let gas=beam(ray,lim,axis,dir,.411,1.117*height,width*1.917);
            let cup=cloud(world.xy*.179+vec2f(.117,-1.471)*age);
            let cold=vec3f(.197,.317,.631)*gas*.151;
            let glow=vec3f(1.,.511,.117)*(hit*.711+.171*gas);
            let hot=smoothstep(.011,.091,age)*(1.-smoothstep(.277,.937,age));
            let smoke=smoothstep(.117,.391,age)*(1.-smoothstep(.41,1.89,age));
            all+=(cold*smoke+glow*hot)*(.711+.713*cup);
        }
    }
    return all;
}
// One shell in the roof aperture. Its white-hot centre will become the
// welding arc in the following shot. Distances are angular in the lens.
fn choralMatch(ray:vec3f,lim:f32)->vec3f{
    let source=c.aux[4].xyz-c.eye.xyz;
    let axis=normalize(source);
    let side=normalize(cross(axis,vec3f(.0,1.,.0)));
    let st=vec2f(dot(ray,side),dot(ray,cross(axis,side)));
    let age=c.eye.w-134.813;
    let d=length(st);
    let q=smoothstep(.0,.113,age);
    let visibility=smoothstep(length(source)-.31,length(source)+.31,lim);
    let size=.0037+.0147*q;
    let core=exp(-s2(d/size));
    let blue=vec3f(.617,.837,1.);
    let amber=vec3f(1.,.511,.079);
    let halo=exp(-5.317*d/(.217+.331*q));
    let shape=pow(abs(cos(5.*atan2(st.y,st.x)+.717)),21.);
    let flare=exp(-18.*d)*shape;
    let strip=exp(-91.*abs(st.y+.037*st.x)-6.411*abs(st.x));
    let bloom=blue*(17.*core+1.117*halo+.471*flare+.373*strip);
    let fringe=amber*(halo*.341+.061*exp(-3.17*d));
    return q*visibility*(bloom+fringe);
}
// Reflections on the dark rear glass are evaluated after the diffuse
// transport pass. The measured depth on the moving glass masks the light.
fn choralAmber(spot:vec3f,ray:vec3f)->vec3f{
    let normal=normalize(c.aux[4].xyz);
    let offset=spot-c.aux[3].xyz;
    let gap=abs(dot(offset,normal));
    let glass=1.-smoothstep(.000081,.000391,gap);
    let theta=length(reflect(ray,normal)-c.aux[1].xyz);
    let taper=1.-smoothstep(121.031,121.417,c.eye.w);
    let trail=exp(-174.*theta*theta);
    let hot=exp(-4413.*theta*theta);
    let centre=1.-smoothstep(.00671,.00931,theta);
    return vec3f(1.,.543,.117)*(4.73*centre+2.911*hot+.297*trail)*glass*taper;
}
// BODY
 if(c.fx.w==350. && c.eye.w<121.417){col+=choralAmber(pos,ray);}
 if(c.fx.w==350.||c.fx.w==351.){col+=choralTorch(ray,dist);}
 if(c.fx.w>=352. && c.fx.w<=359. && c.eye.w>=124.47){
    col+=choralSweep(ray,dist);
    if(c.eye.w>=129.617){col+=choralFountains(ray,dist);}
    if(c.eye.w>=134.813){col+=choralMatch(ray,dist);}
 }
