// Drifting banks of low cloud, lit from behind and occluded by the relief.
fn nordHaze(ray:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
    let theta=min(1.,dot(ray,c.sun.xyz));
    let shaft=exp2((theta-1.)*7.);
    let ro=c.eye.xyz;
    let length0=min(lim,1121.);
    let end=min(length0,112./max(.001,ray.y));
    let t=c.eye.w;
    var mist=.0;
    let glint=exp2((theta-1.)*182.);
    let radiance=c.key.xyz*(.073*glint+.052*exp2((theta-1.)*1337.));
    if(end>55.){
       let ds=(end-55.)/17.;
       for(var i=0;i<17;i++){
           let d=55.+(f32(i)+rand)*ds;
           let p=ro+ray*d;
           let q=(p-vec3f(-2.87*t,1.31,2.1*t))*vec3f(.00271,.0147,.00231);
           let f=vapour(q);
           let g=vapour(q*3.71+.261*f.bgr);
           let cloud=.741*f.r+.259*g.r;
           let h=max(.0,p.y-4.);
           let veil=(1.-smoothstep(17.,71.,h))*smoothstep(.533,.751,cloud);
           let vapor=.166*exp2(-h*.091);
           mist+=ds*.00113*(veil+vapor);
       }
    }
    let air=c.horizon.rgb*.581+c.key.xyz*(.011+.057*shaft);
    return mix(under,air,1.-exp(-mist))+radiance*smoothstep(123.,581.,lim);
}

fn nordSpume(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
    let ship=c.aux[2];
    let bow=ship.z;
    let centre=vec3f(ship.x,c.aux[3].x,ship.y);
    let ro=c.eye.xyz-centre;
    let wide=c.fx.w==101.;
    let reach=select(5.4,9.3,wide);
    let box=intersectBox(ro,rd,vec3f(-reach,-1.23,.26*bow),vec3f(reach,2.77,bow+.11),lim);
    if(box.y<=box.x){return under;}
    let dt=(box.y-box.x)/15.;
    let t=c.eye.w;
    let forward=pow(sat(dot(rd,c.sun.xyz)),7.);
    let zone=c.horizon.rgb*.614+c.key.xyz*(.039+.091*forward);
    var total=.0;
    for(var i=0;i<15;i++){
        let p=ro+rd*(box.x+(rand+f32(i))*dt);
        let y=bow-p.z;
        let x=abs(p.x);
        let h=p.y;
        let near=.037+select(2.331,c.aux[3].y,wide)*pow(sat(1.-s2(p.z/bow)),select(.78,.654,wide));
        let drift=(x-near);
        let phase=p.z+t*5.73;
        let band=.23*sin(phase*2.08+p.x*1.35);
        let rise=(.46+.42*ship.w+band)*smoothstep(-.32,1.63,y)*(1.-smoothstep(3.311,select(9.,17.,wide),y));
        let curl=exp(-s2((drift-.527)*1.13)-s2((h-rise*.621)*1.219));
        let curve=curl*rise*(1.-smoothstep(1.34,2.66,h))*smoothstep(-.77,.061,h);
        let st=vec3f(drift*sign(p.x)-.27*t,p.y-.781*t,phase);
        let cloud=vapour(st*vec3f(.413,.41,.329));
        let fine=vapour(st*vec3f(1.19,1.71,.89)+.241*cloud.bgr);
        let cut=cloud.r*.717+fine.g*.283;
        let amount=smoothstep(.327,.744,cut)*curve;
        total+=dt*amount;
    }
    return mix(under,zone,1.-exp(-total*.39));
}
fn nordDrift(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
    let edge=max(.0,min(lim,161.)-21.);
    if(edge<.001){return under;}
    let t=c.eye.w;
    let forward=pow(sat(dot(rd,c.sun.xyz)),4.);
    let radiance=c.horizon.rgb*.423+c.key.xyz*(.014+.037*forward);
    let dt=edge/7.;
    var total=.0;
    for(var i=0;i<7;i++){
        let p=c.eye.xyz+rd*(21.+(rand+f32(i))*dt);
        let h=max(.0,p.y);
        let st=p*vec3f(.027,.121,.037)+vec3f(.018*t,.0,-.076*t);
        let cloud=vapour(st).r;
        let density=exp2(-h*.161)*(.53+.81*cloud)*(.63+.81*smoothstep(.573,.774,cloud));
        total+=dt*density;
    }
    return mix(under,radiance,1.-exp(-.00761*total));
}
fn nordMarineAir(ray:vec3f,lim:f32,col:vec3f)->vec3f{
    // At sea level, forward scattering from salt haze grows along shallow rays.
    let night=c.fx.w==102.;
    let rw=select(.017,.036,night);
    let far=smoothstep(select(126.,49.,night),select(637.,267.,night),lim);
    let coast=vapour(vec3f(ray.x*1.14,ray.z*1.14,ray.y*7.13)+vec3f(.017,.011,.0)*c.eye.w);
    let scatter=exp2(-s2(ray.y/rw))*far*(.713+.197*coast.r);
    let horizon=select(vec3f(.378,.397,.419),vec3f(.103,.134,.167),night);
    let sky=select(.517,.743,night);
    let tint=horizon*(.786+.47*coast.r+.214*coast.b);
    let base=mix(col,tint,scatter*sky);
    if(night){
        let squall=vapour(vec3f((ray.x-.16*ray.y)*.71,ray.y*.49,ray.z*.69)-.013*c.eye.w);
        let streak=vapour(vec3f((ray.x-.16*ray.y)*3.31,ray.y*.89,ray.z*2.613)-.051*c.eye.w);
        let vapor=smoothstep(.373,.767,.631*squall.r+.369*streak.g);
        let layer=far*exp2(-s2(ray.y/.139));
        let bank=far*exp2(-s2(ray.y/.023));
        let rain=mix(vec3f(.041,.077,.101),vec3f(.151,.181,.214),vapor);
        return mix(base,rain,sat(.597*bank+.361*vapor*layer));
    }
    return base;
}
// A finite search cone sampled along the camera ray, clipped by the actual
// bridge, the mast or the sea. Forward scattering peaks for a few frames as
// the reflector turns into the lens, rather than washing the deck in blue.
fn nordSearch(rd:vec3f,lim:f32,rand:f32)->vec3f{
    let source=c.aux[0];let aim=c.aux[1];
    let reach=c.aux[3].z;let mode=c.aux[3].w;
    let beacon=mode>3.5;
    let start=c.eye.xyz-source.xyz;
    let axis=aim.xyz;
    let sun=dot(rd,axis);
    let b=dot(start,axis);
    let z=-dot(start,rd);
    let offset=sqrt(max(.003,1.-sun*sun));
    let crossing=clamp((b*sun+z)/s2(offset),.0,lim);
    let near=clamp(b+crossing*sun,.0,reach);
    let center=clamp(z+sun*near,.0,lim);
    let width=max(.001,source.w+aim.w*near);
    let miss=length(start+rd*center-axis*near);
    let tint=select(vec3f(.527,.751,.873),vec3f(1.,.51,.173),beacon);
    let scatter=exp(-length(start)*c.fog.w*.491);
    let into=pow(sat(-sun),33.);
    let visible=smoothstep(-1.6*source.w,1.31*source.w,lim-z);
    let flare=pow(sat(-dot(rd,normalize(start))),select(271.,527.,beacon));
    var total=flare*(.031+.171*into)*scatter*visible;
    if(miss<3.41*width){
        let half=width*(2.93/offset);
        let t0=max(.0,center-half);let t1=min(lim,center+half);
        let dist=max(.0,t1-t0)/9.;
        let d0=start+t0*rd;
        let flow=vec3f(.724,-.377,1.193)*c.eye.w;
        let backscatter=pow(sat(sun),14.);
        let scale=select(select(.773,1.237,mode>1.5),2.417,beacon);
        let side=1.-pow(abs(sun),9.);
        let phase=.231+.031*into+.143*backscatter+.433*side;
        let power=scale*phase*smoothstep(.327,1.016,3.41-miss/width);
        for(var i=0;i<9;i++){
            let d=dist*(rand+f32(i));
            let p=d0+d*rd;
            let h=dot(p,axis);
            let diameter=max(.001,source.w+h*aim.w);
            let st=(p-axis*h)/diameter;
            let rr=dot(st,st);
            let envelope=.779*exp2(-rr*2.347)+.221*exp2(-rr*.657);
            let cut=smoothstep(-.037,.447,h)*(1.-smoothstep(.59,1.,h/reach));
            let motes=vapour((p+flow)*select(.341,.107,beacon)).r;
            let air=.37+1.2*motes;
            let transport=exp(-c.fog.w*(h+t0+d));
            let gain=source.w/(diameter*diameter+.17*s2(source.w));
            total+=power*envelope*cut*min(gain,6.)*transport*air*dist;
        }
    }
    return tint*min(1.37,total)*select(1.,.717,mode==3.);
}

fn nordNightSpray(rd:vec3f,lim:f32,rand:f32,col:vec3f)->vec3f{
    let ship=c.aux[2];
    let beam=c.aux[3].y;
    let bow=ship.z;
    let launch=bow<6.;
    let reach=beam+select(3.1,2.4,launch);
    let centre=vec3f(ship.x,c.aux[3].x,ship.y);
    let ro=c.eye.xyz-centre;
    let cut=intersectBox(ro,rd,vec3f(-reach,-1.23,-1.11*bow),vec3f(reach,2.37,bow+.27),lim);
    if(cut.y<=cut.x){return col;}
    let extent=sqrt(.24+.061*bow);
    let t=c.eye.w;
    let dt=(cut.y-cut.x)/13.;
    let forward=pow(sat(dot(rd,c.sun.xyz)),7.);
    let tone=c.horizon.rgb*.872+c.key.xyz*(.093+.101*forward);
    var total=.0;
    for(var i=0;i<13;i++){
        let p=ro+rd*(cut.x+(rand+f32(i))*dt);
        let y=1.-p.z/bow;
        let hull=beam*pow(sat(1.-s2(1.-sat(y))),select(.727,.497,launch));
        let lateral=(abs(p.x)-hull)/extent;
        let phase=p.z+t*9.471;
        let plume=.533+.431*ship.w+.331*sin(4.861*p.x+phase*1.41);
        let run=smoothstep(-.03,.319,y)*(1.-smoothstep(.481,1.41,y));
        let rise=plume*run;
        let curl=exp2(-s2((lateral-.739)*1.13)-s2((p.y/extent-rise*.49)*1.443));
        let amp=curl*rise*(1.-smoothstep(1.36,2.41,p.y))*smoothstep(-.61,.17,p.y);
        let st=vec3f(lateral*sign(p.x)-.27*t,p.y-1.189*t,phase);
        let cloud=vapour(st*vec3f(.481,.716,.327));
        let fine=vapour(st*vec3f(1.439,1.97,.927)+.139*cloud.bgr);
        let mask=smoothstep(.317,.76,.696*cloud.r+.304*fine.g);
        total+=dt*amp*mask;
    }
    return mix(col,tone,1.-exp(-total*.823));
}
// Raymarch the wind-shredded water between the individual droplets.
// The falloff is a distribution of ballistic heights rather than smoke
// expanding towards the roof. Jets are clipped against the solid skerry.
fn nordBurst(p:vec3f,t:f32,src:vec4f,wind:f32)->f32{
    let age=max(.0,t-src.z);
    let y=.46+age*(src.w-4.905*age);
    let h=sat(p.y/max(.117,y));
    let local=p.xz-src.xy;
    let centre=local-vec2f(wind*pow(h,1.33)*age+.673*s2(age),-1.43*age);
    let horizontal=select(5.91,3.17,src.w>16.);
    let width=vec2f(horizontal,2.13)+vec2f(.119,.067)*p.y+age*vec2f(1.13,.97);
    let xy=centre/width;
    let depth=dot(xy,xy);
    let head=y*(1.-.271*min(depth,2.))+.317*centre.x;
    let energy=smoothstep(.0,.347,age)*(1.-smoothstep(1.09,2.21,age));
    let jet=exp2(-1.637*depth)*(1.-smoothstep(head*.673,head+1.47,p.y));
    let cone=exp2(-.786*depth)*(1.-smoothstep(.0,.67*y+1.,p.y));
    return (jet+.371*cone)*energy;
}

fn nordStorm(rd:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
    let ro=c.eye.xyz;
    let cut=intersectBox(ro,rd,vec3f(-47.,-.73,-13.),vec3f(44.,27.87,26.),lim);
    if(cut.y<=cut.x){return under;}
    let dt=(cut.y-cut.x)/37.;
    let mu=pow(sat(dot(rd,c.sun.xyz)),4.);
    let t=c.eye.w;
    let far=vec3f(.041,.079,.119);
    let bright=c.key.rgb*(.186+.113*mu)+c.horizon.rgb*.733;
    var scatter=ZERO;
    var thru=1.;
    for(var i=0;i<37;i++){
        let at=cut.x+(rand+f32(i))*dt;
        let p=ro+rd*at;
        let drift=max(.0,p.y);
        let run=(t-105.49);
        let speed=select(6.39,11.87,p.x>3.);
        let travel=vec3f(3.719*run,run*(speed-1.397*run),-1.34*run);
        let axis=p-travel;
        let st=vec3f(axis.x-.29*axis.y,axis.y,axis.z)*vec3f(.091,.059,.111);
        let a=vapour(st);
        let b=vapour(st*2.347+.146*(a.grb-.51));
        let jitter=vec3f(10.47,13.71,7.17)*(.69*a.rgb+.31*b.grb-.5);
        let q=p+jitter*(.417+.741*smoothstep(.0,7.3,drift));
        var density=.0;
        if(p.x<.0){
            density+=nordBurst(q,t,vec4f(-19.817,11.217,104.672,13.73),3.21);
        }else{
            density+=nordBurst(q,t,vec4f(9.71,1.431,105.437,26.1),6.17);
        }
        density+=nordBurst(q,t,vec4f(-6.147,14.971,105.693,13.69),3.21);
        let bank=exp2(-s2((length(p.xz)-18.)*.117));
        let mist=exp2(-s2((q.y-.53)*.39))*bank;
        let fringe=exp2(-s2((abs(p.x)-33.)*.091)-s2((p.z+.176*p.x)*.157)-s2(q.y*.461));
        let veil=density+.061*mist+.089*fringe;
        if(veil>.011){
            let streak=vapour(st*6.37+.117*b.bgr);
            let strip=vapour(st*13.97+.16*streak.gbr);
            let mask=.377*a.r+.287*b.g+.217*streak.b+.119*strip.g;
            let crest=smoothstep(.317,.726,mask+veil*.13);
            let water=veil*(.051+.541*crest);
            let stepAlpha=1.-exp2(-water*dt*1.317);
            let top=smoothstep(.0,17.,drift);
            let rim=pow(sat(.47+.73*b.b+.223*strip.r-.39*veil),2.);
            let tone=mix(far,bright,.374+.441*rim+.217*top+.117*mask);
            let power=.557+.67*streak.r+.537*b.r;
            scatter+=thru*stepAlpha*tone*power;
            thru*=1.-stepAlpha;
        }
        if(thru<.013){break;}
    }
    return under*thru+scatter;
}
// BODY
if(c.fx.w==100.){
    col=nordHaze(ray,dist,rand,col);
    col=nordDrift(ray,dist,rand,col);
    col=nordSpume(ray,dist,rand,col);
}
if(c.fx.w==102.){
    col=nordMarineAir(ray,dist,col);
    if(c.aux[2].w>.01){col=nordNightSpray(ray,dist,rand,col);}
    if(c.aux[3].w>3.5){col=nordStorm(ray,dist,rand,col);}
    col+=nordSearch(ray,dist,rand);
}
if(c.fx.w==101.){
   col=nordMarineAir(ray,dist,col);
   col=nordSpume(ray,dist,rand,col);
}
