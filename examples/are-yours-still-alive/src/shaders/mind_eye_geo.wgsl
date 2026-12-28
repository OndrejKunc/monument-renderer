// The reflection is mounted just above the sphere. Depth within that
// very thin layer preserves occlusion of the profile, hair and eyelids.
// BODY
 if(tag==798.){
    let t=c.eye.w;
    let activeEye=c.aux[5].x==7627.;
    let gaze=c.aux[5].z;
    let listening=c.fx.w==706.;
    let r=select(.158,c.aux[4].y,listening);
    if(ob.params.x<2.5||ob.params.x==5.){
        // Undo the corneal layout just long enough to articulate the
        // projected woman in her original coordinate system.
        let turn=mat3x3f(vec3f(.38972595,-.03242174,.92035997),
                        vec3f(.02683654,.9993555,.02384062),
                        vec3f(-.9205398,.01540797,.3903449));
        let raw=transpose(turn)*p;
        p+=turn*(mindArticulate(raw,ob.motion,ob.params.zw)-raw);
        // All six vertices agree on the lip they belong to. Only spread
        // a light grain across the lens after that centre has moved.
        if(ob.params.x==1.){
            p.x+=cos(v.uv.x)*v.uv.y*1.3;
            p.y+=sin(v.uv.x)*v.uv.y*1.3;
        }
    }
    let eye=normalize(transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*(c.eye.xyz-ob.m[3].xyz));
    let wave=.007*sin(t*1.467-9.17*p.y+5.73*p.x);
    var xy=r*(p.xy+vec2f(.0,wave));
    if(listening){
        xy=vec2f(-xy.x,xy.y)+c.aux[4].zw+.052*eye.xy;
    }else{
        xy+=vec2f(.154+.021*(1.-gaze),.009)+.115*eye.xy;
    }
    if(ob.params.x==3.||ob.params.x==4.){
        xy.y+=.014*v.uv.x*sin(1.37*t+2.71*p.x+21.74*v.uv.y);
    }
    let dome=.429+sqrt(max(.0,.4356-dot(xy,xy)));
    p=vec3f(xy,dome+.0021+.0017*p.z);
    let reflected=select(c.aux[5].y,c.aux[4].x,listening);
    if(!activeEye||reflected<=.001||length(xy)>.54){p=vec3f(.0,.0,.773);}
 }
 if((tag==795.||tag==797.)&&c.aux[5].x==7627.){
    let xx=abs(p.x+2.7419)-2.7419;
    let focus=sin(PI*sat(c.aux[5].z));
    let motion=exp(-s2(xx*.971))*exp(-s2((p.y-.34)*2.46))*smoothstep(.41,.886,p.z);
    let response=(.061*focus+.009*sin(2.146*c.eye.w))*motion;
    if(c.fx.w==706.||c.fx.w==707.){
        p.y-=response*.45;
        let awake=smoothstep(89.757,90.259,c.eye.w);
        let openLid=.18-.109*awake;
        // Move the upper margin down over the clear corneal dome.
        // Cubics in the eye's local X follow the two sculpted lid edges.
        let listeningBlink=smoothstep(89.617,89.732,c.eye.w)*(1.-smoothstep(89.773,89.944,c.eye.w));
        let blink=select(listeningBlink,c.aux[4].x,c.fx.w==707.);
        let upper=.307+.06*xx-.4849*xx*xx+.0567*xx*xx*xx;
        let lower=-.5019-.1116*xx+.2325*xx*xx+.1062*xx*xx*xx;
        let height=max(.0,upper-lower);
        let closure=blink*smoothstep(-.26,.31,p.z)*smoothstep(.0,.13,height);
        let top=smoothstep(.43*height+lower,.57*height+lower+.0001,p.y);
        let fall=mix(exp(-s2(4.6*(p.y-lower))),exp(-s2(2.37*(p.y-upper))),top);
        let lash=tag==797.&&ob.params.x<.5;
        let rooted=mix(fall,1.,select(.0,smoothstep(.0,.37,v.uv.x),lash));
        let ratio=select(mix(-.113,.941,top),mix(-.131,.979,top),c.fx.w==706.);
        let slide=ratio*height*closure*rooted;
        let delta=p.y;
        p.y-=motion*openLid*(1.-blink)+slide;
        if(slide>.0001){
            let path=sqrt(max(.0,1.163-xx*xx-p.y*p.y));
            let cornea=.451+sqrt(max(.0,.44-xx*xx-p.y*p.y));
            let thick=p.z-sqrt(max(.0,1.07-xx*xx-delta*delta));
            let margin=.073*smoothstep(-.053,.217,thick)+.031*smoothstep(.0,.49,slide);
            let dome=max(path,cornea)+margin;
            let fitted=mix(max(dome,p.z-.181*slide),dome,.47);
            let sweep=smoothstep(.0,.27,slide)*smoothstep(.0,.48,p.z);
            // Preserve the order of the two skin layers at the fold. A
            // closed lid should never lift its own lining through the brow.
            let fold=smoothstep(upper+.143,upper+.229,delta);
            let keep=smoothstep(.187,.334,thick);
            let bias=select(.0,(.073*keep-.017)*fold+.114*min(.0,thick),c.fx.w==706.);
            p.z=mix(p.z,fitted+bias,sweep);
        }
        if(lash){
            p.y-=v.uv.x*.293*closure*top;
            p.z-=v.uv.x*.13*closure*top;
            if(c.fx.w==706.){
                p.y+=mix(.031,-.018,top)*(1.-.56*closure);
                p.z-=.026*(1.-smoothstep(.0,.287,v.uv.x));
            }
        }
        let brow=exp(-s2(xx*.837)-s2((p.y-1.42)*1.473))*smoothstep(.41,.886,p.z);
        p.y+=brow*(.181*awake-.074);
        p.z+=brow*.039*awake;
        p.z+=motion*(.021-.013*awake);
    }else{
        p.y-=response;
    }
    p.z+=.059*response;
 }
