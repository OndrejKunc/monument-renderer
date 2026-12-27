// The glass and the background share the same geography and instantaneous
// Earth lighting. The reflector sends real rays through Terra's atmosphere
// and elevation model, from each of the six moving pressure panes.
fn orbiterCanopy(ray:vec3f,hit:vec3f,G:vec3f,base:vec4f,rand:f32)->vec3f{
    let n=normalize(2.*G-1.+(base.rgb*128.-.5)*(2./255.));
    let r=reflect(ray,n);
    let facing=sat(-dot(ray,n));
    let scene=terraSight(hit,r,rand);
    let fres=.371+.56*p5(1.-facing);
    let heat=.5+.5*cos(vec3f(7.87,8.17,8.93)*facing+vec3f(1.13,.77,.31));
    let tint=vec3f(.753,.897,1.083)+.047*heat;
    let angle=length(r-c.sun.xyz);
    let scattering=exp(-angle*25.)*.211+exp(-angle*166.)*.577;
    let hot=vec3f(1.0,.831,.593)*scattering;
    let clear=sat(8.*(base.w-.8125));
    return (scene*tint*fres+hot)*clear+vec3f(.002,.004,.009);
}
// Impulsive rockets in vacuum. Work in units of exit radius. Clip each
// view ray to a finite expanding cone before integrating the gas column.
// There is no shock train, smoke or buoyancy. The two actuator bells
// have enough flare that rays can see several metres into the free jet.
fn orbiterBounds(p:vec3f,d:vec3f,z:f32,dz:f32,slope:f32,limit:f32,far:f32)->vec2f{
    var t0=.0;
    var t1=far;
    if(abs(dz)<.00001){
        if(z<.0||z>limit){return vec2f(.0);}
    }else{
        let cuts=vec2f(-z,limit-z)/dz;
        t0=max(.0,min(cuts.x,cuts.y));
        t1=min(far,max(cuts.x,cuts.y));
    }
    if(t0>=t1){return vec2f(.0);}
    let w=1.+slope*z;
    let rate=slope*dz;
    let a=dot(d,d)-rate*rate;
    let b=dot(p,d)-w*rate;
    let c0=dot(p,p)-w*w;
    if(abs(a)<.000001){
        if(abs(b)<.000001 && c0>.0){return vec2f(.0);}
        if(b>.0){t1=min(t1,-.5*c0/b);}
        if(b<.0){t0=max(t0,-.5*c0/b);}
    }else{
        let square=b*b-a*c0;
        if(square<=.0){
            if(a>.0){return vec2f(.0);}
        }else{
            let h=sqrt(square);
            // The converging nappe is eliminated by the axial clip.
            // Positive a has two roots in order; negative a keeps
            // only the axial interval on the near side of the apex.
            if(a>.0){t0=max(t0,(-b-h)/a);t1=min(t1,(-b+h)/a);}
            else if(dz>.0){t0=max(t0,(-b-h)/a);}
            else{t1=min(t1,(-b+h)/a);}
        }
    }
    return vec2f(t0,t1);
}
fn orbiterPlume(eye:vec3f,ray:vec3f,lim:f32,origin:vec3f,axis:vec3f,
                 radius:f32,throttle:f32,seed:f32,rand:f32)->vec3f{
    if(throttle<.001){return ZERO;}
    let trim=radius<.1;
    let slope=select(.391,.543,trim);
    let extent=select(31.,23.,trim);
    let p=(eye-origin)/radius;
    let z=dot(p,axis);
    let dz=dot(ray,axis);
    let sideP=p-z*axis;
    let sideD=ray-dz*axis;
    let hit=orbiterBounds(sideP,sideD,z,dz,slope,extent,lim/radius);
    if(hit.y<=hit.x){return ZERO;}
    let weight=select(.719,.871,trim);
    var result=ZERO;
    let span=hit.y-hit.x;
    let n=clamp(i32(12.+span*.773),14,33);
    let t=c.aux[2].w;
    let eyeX=normalize(cross(axis,vec3f(.0,1.,.0)));
    let eyeY=cross(axis,eyeX);
    let heat=.941+.037*sin(seed+t*71.37)+.024*sin(seed*2.7+t*141.13);
    for(var i=0;i<n;i++){
        let f=(rand+f32(i))/f32(n);
        // Slightly more samples near the injector and the nozzle rim.
        let skew=.71*dz;
        let s=hit.x+span*(f+skew*f*(f-1.));
        let step=span*(1.+skew*(2.*f-1.))/f32(n);
        let x=max(.0,z+s*dz);
        let q=sideP+s*sideD;
        let radial=length(q);
        let spread=1.+slope*x;
        let u=radial/spread;
        let r=radial/(.89+x*slope*.611);
        let k=1./(1.+.331*x);
        let theta=atan2(dot(q,eyeY),dot(q,eyeX));
        let f1=vec2f(dot(q,eyeX),dot(q,eyeY))/(.817+spread*.514);
        let smoke=vapour(vec3f(f1*.217+seed,x*.047-t*1.713));
        let mixFlow=.49+1.43*smoke.r;
        let veins=.73+.247*sin(13.*theta+seed+.093*x)+.027*sin(31.*theta-.413*x);
        let core=exp2(-4.77*r*r)*(.87+.22*smoke.g);
        let sheet=exp2(-s2((r-.797)/(.093+.0047*x)))*veins;
        let ring=exp2(-s2((r-.573)/(.183+.0071*x)))*mixFlow;
        let mantle=(1.-smoothstep(.17,1.,u))*(1.-smoothstep(.33*extent,extent,x));
        let expansion=1.-exp2(-x*.797);
        let jet=vec3f(.513,.821,1.)*core;
        let plume=vec3f(.127,.419,1.137)*sheet;
        let shockless=vec3f(.121,.191,.619)*ring;
        let fan=vec3f(.191,.183,.417)*(.107+.31*smoke.b);
        let solar=vec3f(.891,.477,.194)*(.13+.869*core);
        var col=mix(jet*3.771+plume*1.113+shockless*1.341+solar,
                    jet*1.13+.817*plume+shockless*.619+fan,expansion);
        if(trim){col=mix(col,vec3f(.911,.873,.793)*lum(col),.473);}
        result+=col*mantle*step*k*k*(.517+.483*k);
    }
    return result*throttle*heat*weight;
}
fn orbiterManeuver(ray:vec3f,lim:f32,rand:f32)->vec3f{
    let b=transpose(mat3x3f(c.aux[0].xyz,c.aux[1].xyz,c.aux[2].xyz));
    let eye=b*c.eye.xyz;
    let rd=b*ray;
    let drift=c.aux[0].w;
    let thrust=c.aux[1].w;
    var light=ZERO;
    if(drift>.001){
        light+=orbiterPlume(eye,rd,lim,vec3f(-.662738,.881408,8.113122),
                vec3f(-.309967,.881298,.356699),.0671,drift,13.7,rand);
        light+=orbiterPlume(eye,rd,lim,vec3f(2.126482,1.524723,-7.396),
                vec3f(.45021,.892923,.0),.049,drift,11.3,rand);
    }
    let check=c.aux[3].x;
    if(check>.001){
        light+=orbiterPlume(eye,rd,lim,vec3f(-2.45137,.89056,-7.846),
                vec3f(-.996897,.078715,.0),.049,check,19.77,rand);
    }
    if(thrust>.001){
        for(var j=-1;j<=1;j+=2){
            let side=f32(j);
            let origin=vec3f(side*1.826,.881,-9.167);
            let axis=vec3f(side*.10225095,.06353457,-.99272764);
            light+=orbiterPlume(eye,rd,lim,origin,axis,.291,thrust,side*3.17,rand);
        }
    }
    return light;
}
// BODY
 if(c.fx.w>=316. && c.fx.w<320. && c.aux[4].w==310.){
    if(d<.99999995){
        let glassG=textureLoad(normalsTex,xy,0);
        if(abs(glassG.w-8./255.)<.001){
            let baseG=textureLoad(directTex,xy,0);
            if(baseG.w>=.5){
                col=orbiterCanopy(terraRay(uv),pos,glassG.xyz,baseG,rand);
            }
        }
    }
    let plume=orbiterManeuver(terraRay(uv),dist,rand);
    col+=plume;
 }
