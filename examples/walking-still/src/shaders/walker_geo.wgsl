// Monument's ordinary instances form a tiny, contiguous bone palette. A
// zero-area mesh stores the matrices, emitted before the dressed submeshes.
// Both packed attributes are exact 24-bit numbers (2 joints and weights).
fn walkerMatrix(vertex:Vertex, item:Object)->mat4x4f {
    let base = vertex.index - u32(item.motion.w);
    let uvw = vec2u(vertex.uv);
    let index = vec4u(uvw.x>>19u,(uvw.x>>14u)&31u,uvw.y>>19u,(uvw.y>>14u)&31u);
    let weight = vec4f(vec4u((uvw.x>>7u)&127u,uvw.x&127u,(uvw.y>>7u)&127u,uvw.y&127u));
    let a = things[base+index.x].m;
    // @closeup
    if weight.y==0. || (uvw.x>>14u)==156u || (uvw.x>>14u)==155u {return a;}
    // @solo
    if weight.y==0. {return a;}
    // @end
    var m = a*weight.x + things[base+index.y].m*weight.y;
    if weight.z>0. {
        m += things[base+index.z].m*weight.z;
        if weight.w>0. { m += things[base+index.w].m*weight.w; }
    }
    m*=1./dot(weight,vec4f(1.));
    let lo=min(index.x,index.y);
    let hi=max(index.x,index.y);
    if weight.z==0. && (lo==10u || lo==21u) && hi==lo+1u {
        // Restore soft tissue on the outside of a bent elbow. The two
        // bones share a pivot. Their linear blend contracts two radii
        // by the same factor d while the hinge axis stays at full scale.
        // Remove that contraction with the polar part of the blend.
        let q=mat3x3f(m[0].xyz,m[1].xyz,m[2].xyz);
        let sc=length(a[0].xyz);
        let area=mat3x3f(cross(q[1],q[2]),cross(q[2],q[0]),cross(q[0],q[1]));
        let d=sqrt(max(.012,dot(q[0],area[0])/(sc*sc*sc)));
        let rot=(q+area*(1./(d*sc)))*(1./(1.+d));
        let side=select(1.,-1.,lo==21u);
        let centre=select(vec3f(-.009,1.074,.289*side),
                          vec3f(-.029,1.06,.233*side),item.params.z== -91.);
        // Leave the short fold inside the joint compressible. The long
        // back of the forearm should keep a round elbow in silhouette.
        let inner=smoothstep(-.032,.043,vertex.pos.x-centre.x);
        let amount=mix(.949,.334,inner)*(1.-smoothstep(.838,.979,d));
        let correction=(rot-q)*amount;
        let delta=correction*centre;
        m+=mat4x4f(vec4f(correction[0],0.),vec4f(correction[1],0.),
                   vec4f(correction[2],0.),vec4f(-delta,0.));
    }
    return m;
}
// Lid skin follows the curvature of the cornea so the eye closes
// instead of sinking through the face.
fn walkerClosing(female:f32)->f32 {
    let blink=mix(c.aux[4].x,c.aux[4].y,female);
    // A downward saccade carries the upper eyelid with the pupil.
    let follow=smoothstep(.0012,.0048,-mix(c.aux[2].y,c.aux[3].y,female));
    let down=.239*follow*smoothstep(211.97,212.25,c.eye.w);
    // At rest the upper rim already covers part of the limbus.
    let rest=mix(.092,.018,female);
    return mix(rest,1.,min(1.,blink+.049*c.aux[2].w+down));
}
// The same knee and calf stations guide both the under-tunic and its loose
// hem. The ellipse sweeps continuously along the support line between them.
fn walkerHemBase(base:u32,side:u32,h:f32)->vec3f {
    let sideSign=select(1.,-1.,side>0u);
    let ankle=vec3f(-.052,.075,.176*sideSign);
    let knee=vec3f(-.012,.458,.133*sideSign);
    let hip=vec3f(.007,.875,.091*sideSign);
    let upper=hip+(knee-hip)*((hip.y-h)/.417);
    let lower=knee+(ankle-knee)*((knee.y-h)/.383);
    let a=(things[base+side+5u].m*vec4f(upper,1.)).xyz;
    let b=(things[base+side+6u].m*vec4f(lower,1.)).xyz;
    return mix(b,a,smoothstep(.367,.543,h));
}
fn walkerHem(q:vec3f,p:vec3f,base:u32,length0:f32)->vec3f {
    let u=sat((.942-q.y)/length0);
    let a=walkerHemBase(base,0u,q.y);
    let b=walkerHemBase(base,11u,q.y);
    let d=.5*(a.xz-b.xz);
    let mid=.5*(a+b);
    let r=vec2f((.151+.041*sin(1.48*u))*(1.+.249*u),.201+.036*sin(1.4*u));
    let st=(q.xz-vec2f(.017,.0))/r;
    let dir=normalize(st);
    let crimp=(length(st)-1.)*.188;
    let phase=19.*q.x-14.*q.y+17.*q.z+3.1*c.eye.w;
    let ripple=sin(phase)+.44*sin(phase*1.72-1.6*c.eye.w);
    let offset=d*tanh(15.1*dot(d,dir));
    let radius=.126+.034*(1.-u)+.042*u*u+crimp+.009*ripple*u;
    let drift=vec2f((-.059+.017*ripple)*u*u*max(.0,-dir.x),.009*u*sin(phase*.46));
    let foot=mid.xz+offset+dir*radius+drift;
    let lifted=mid.y+u*(.011*ripple-.033);
    return mix(p,vec3f(foot.x,lifted,foot.y),smoothstep(.0,.298,u));
// @closeup
}

// The last exchange is spoken. Three controls follow the two short
// waveform envelopes: jaw opening, lip rounding and lateral extension.
fn syllable(t:f32, onset:f32, centre:f32, release:f32)->f32 {
    return smoothstep(onset,centre,t)*(1.-smoothstep(centre,release,t));
}
fn replyShape(t:f32)->vec3f {
    if t<208. {
        let first=syllable(t,207.001,207.083,207.192);
        let nasal=syllable(t,207.099,207.18,207.268);
        let end=syllable(t,207.16,207.258,207.405);
        return vec3f(.83*first+.13*nasal+.596*end,
                     .96*syllable(t,207.181,207.31,207.482),.38*first);
    }
    let b=syllable(t,211.005,211.056,211.139);
    let cause=syllable(t,211.092,211.185,211.287);
    let hiss=syllable(t,211.208,211.277,211.346);
    let i=syllable(t,211.268,211.342,211.455);
    let w=syllable(t,211.344,211.435,211.553);
    let want=syllable(t,211.41,211.52,211.685);
    let to=syllable(t,211.649,211.778,212.034);
    return vec3f(.375*b+.969*cause+.221*hiss+.783*i+.246*w+.84*want+.449*to,
                 .896*w+.65*to,.473*i+.44*hiss+.113*b);
}
fn reply(q:vec3f, lower:bool)->vec3f {
    let v=replyShape(c.eye.w);
    let h=q.y-1.501;
    let z=abs(q.z);
    let skin=smoothstep(.062,.121,q.x)*(1.-smoothstep(.032,.068,z));
    let chin=smoothstep(-.062,-.031,h)*(1.-smoothstep(-.023,-.003,h));
    let lip=(1.-smoothstep(.016,.03,z))*(1.-smoothstep(.009,.022,abs(h)));
    let open=v.x*(1.-.139*v.y);
    // Rotate the lower jaw about a hinge just inside the ear. Occlusion
    // between lip rolls is tagged from mesh connectivity before skinning.
    let below=select(.0,1.,lower);
    let fall=max(chin,below*lip);
    let turn=open*.046*fall;
    let protrusion=.00378*v.y-.00153*v.z;
    let accent=1.+.037*tanh(84.*q.z);
    let dx=turn*(q.y-1.534)+protrusion*lip;
    let dy=-turn*(q.x-.033)+open*lip*mix(.00129,-.00126,below);
    let dz=tanh(98.*q.z)*(.00235*v.z-.0036*v.y)*lip;
    return skin*vec3f(dx,dy*accent,dz);
}

// The mouth is at rest apart from breath and the spoken line at the shore.
fn lifeExpression(v:Vertex, ob:Object, p0:vec3f)->vec3f {
    let woman=ob.params.z== -91.;
    var p=p0;
    let marker=u32(v.uv.x)>>14u;
    if marker==156u || marker==155u {
        if c.fx.w==46. {
            // Light pressure behind closed lips, shared by both rolls.
            let beat=select(2.84,3.271,woman)*c.eye.w;
            let breathe=.49+.51*sin(beat+.247*sin(1.71*beat));
            let held=smoothstep(218.71,219.54,c.eye.w)*(1.-smoothstep(220.29,221.44,c.eye.w));
            let h=v.pos.y-select(1.5018,1.4631,woman);
            let centre=exp(-s2(h/.0097)-s2(v.pos.z/.017));
            let press=.34*breathe+.56*held;
            p.x+=.000441*press*centre;
            p.y-=.000194*press*centre*tanh(h*357.);
        }
        if c.fx.w==45. && c.eye.w>=206.96 && c.eye.w<212.06 {
            p+=reply(v.pos,marker==155u);
        }
    }
    let h=v.pos.y+select(.0,.0405,woman);
    let z=abs(v.pos.z);
    let front=smoothstep(.103,.13,v.pos.x);
    let blink=select(c.aux[4].x,c.aux[4].y,woman);
    if ob.detail.w==100. || ob.detail.w==122. || (ob.detail.w==103. && ob.params.y>.5) {
        let arc=exp(-s2((h-1.591)/.008)-s2((z-.024)/.026));
        // A small brow lift follows the new direction of the gaze.
        let thought=smoothstep(217.06,218.31,c.eye.w)*(1.-smoothstep(218.59,220.06,c.eye.w));
        let glance=smoothstep(220.61,221.17,c.eye.w)*(1.-smoothstep(221.36,222.19,c.eye.w));
        let lift=select(.000623*glance,.000932*thought+.000451*glance,woman);
        p.y+=front*arc*(lift-.0008*blink);
    }
    return p;
// @end
}
// A headpiece grows along its own guides. A single scale from the ear
// would drive the moving arc through the head and hide most of the build.
// The last nine per cent of each guide rolls up into its travelling tip.
fn groomAdvance(growth:f32)->f32 {
    return 1.09*growth;
}

fn groomPressure(station:f32,growth:f32)->f32 {
    return smoothstep(max(.0,station-.197),max(.051,station-.037),groomAdvance(growth));
}

fn groomArch(phi:f32)->f32 {
    let ridge=max(.0,1.-s2((phi-.679)/.484));
    let ear=max(.0,1.-s2((phi-.135)/.15));
    return 1.+.097*ridge*ridge+.018*ear*ear;
}

fn groomLens(p:vec3f,anchor:vec3f,growth:f32)->vec3f {
    // Swing each lens around the cheek as it retracts to its own hinge.
    // An extra six millimetres of throw at mid-arc clears the brow.
    let side=vec2f(1.,sign(anchor.z));
    let pivot=vec2f(.042,.0);
    let radii=vec2f(.117,.091);
    let fromHinge=(anchor.xz*side-pivot)/radii;
    let atEye=(p.xz*side-pivot)/radii;
    let theta=mix(atan2(fromHinge.x,fromHinge.y),atan2(atEye.x,atEye.y),growth);
    let radius=mix(length(fromHinge),length(atEye),growth)+.252*growth*(1.-growth);
    let lens=(pivot+radii*radius*vec2f(sin(theta),cos(theta)))*side;
    return vec3f(lens.x,mix(anchor.y,p.y,growth),lens.y);
}

fn groomRail(p:vec3f,anchor:vec3f,epoch:f32,tag:f32,growth:f32)->vec3f {
    // See the matching guides in walker_urban.crown(). All stations are
    // measured in the head's bind space, before the final head turn.
    let advance=groomAdvance(growth);
    let u=sat(advance);
    let side=sign(anchor.z);
    var station=.0;
    var tip=anchor;
    if epoch>112. {
        let phi=1.57079633*u;
        let sn=sin(phi);
        let span=groomArch(phi);
        tip=vec3f(.045-.043*sn,1.565+.131*sn*span,side*.092*cos(phi)*span);
        if tag==133. {
            // The paired copper stops meet at the parting.
            let rise=smoothstep(.0,.074,advance);
            return tip+(p-vec3f(.002,1.696,.0))*rise;
        }
        station=sat(.63661977*atan2((p.y-1.565)/.131,abs(p.z)/.092));
    } else if epoch>111. {
        // The temple forks take a shallower route along the brow.
        station=sat(dot(p.xy-vec2f(.046,1.565),vec2f(9.04,8.15)));
        let bend=u*(.557+.443*u*u*u*u);
        tip=vec3f(.046+.061*u,1.565+.042*u+.013*bend,side*(.087-.023*bend*bend));
    } else {
        let angle=clamp(atan2((.044-p.x)/.114,abs(p.z)/.089),.0,1.564);
        station=angle/1.564;
        let middle=1.567+.052*sin(1.61*angle)-.009*sin(angle);
        let tier=1.-smoothstep(-.004,.004,p.y-middle);
        let phi=1.564*u;
        let sn=sin(phi);
        let rise=sat(min(phi/.106,(.305-phi)/.17));
        let outer=.0099*rise*rise*(3.-2.*rise);
        tip=vec3f(.044-(.113+.002*tier)*sn,
                  1.567+.052*sin(1.61*phi)-.018*tier*sn,
                  side*((.088+.002*tier)*cos(phi)+outer));
    }
    return mix(tip,p,smoothstep(.0,.09,advance-station));
}

// The temples of the glasses, the two rails and the upper arc press a
// channel into the hair as they unfold. Work in the head's own frame,
// after the loose tip motion, so a moving wisp cannot cross the metal.
fn groomSeat(p:vec3f,t:f32)->vec3f {
    let side=sign(p.z);
    var point=vec3f(p.xy,abs(p.z));
    let glasses=smoothstep(106.05,107.03,t)*(1.-smoothstep(113.76,114.52,t));
    let reach=smoothstep(.004,.023,point.x)*(1.-smoothstep(.082,.109,point.x));
    let arm=reach*(1.-smoothstep(.005,.021,abs(point.y-1.586)))*glasses;
    let hinge=length(point.xy-vec2f(.044,1.565));
    let disc=(1.-smoothstep(.018,.035,hinge))*smoothstep(109.53,110.34,t);
    let u=sat(dot(point.xy-vec2f(.046,1.565),vec2f(9.04,8.15)));
    let growth=smoothstep(111.38,112.28,t);
    let phi=u*(.557+.443*u*u*u*u);
    let centre=vec2f(.046+.061*u,1.565+.042*u+.013*phi);
    let fork=(1.-smoothstep(.006,.023,length(point.xy-centre)))*groomPressure(u,growth);
    let limit=max(max(arm,disc)*max(.0,point.z-.078),
                  fork*max(.0,point.z-(.081-.023*phi*phi)));
    point.z-=.942*limit;
    if t>110.06 {
        let pair=(point.xz-vec2f(.044,.0))/vec2f(.113,.088);
        let r=max(.001,length(pair));
        let sn=sat(-pair.x/r);
        let high=1.567+.052*sin(1.61*asin(sn));
        let gap=abs(point.y-high+.009*sn);
        let pressing=groomPressure(asin(sn)/1.564,smoothstep(110.06,111.05,t));
        let rail=(1.-smoothstep(.006,.022,gap-.009*sn))*(1.-smoothstep(.044,.061,point.x));
        let inset=rail*pressing*.973*max(.0,r-.93);
        point.x-=inset/r*(point.x-.044);
        point.z-=inset/r*point.z;
    }
    if t>112.39 {
        let pair=(point.yz-vec2f(1.565,.0))/vec2f(.131,.092);
        let r=max(.001,length(pair));
        let sn=sat(pair.x/r);
        let phi=asin(sn);
        let pressing=groomPressure(.63661977*phi,smoothstep(112.39,113.52,t));
        let arc=(1.-smoothstep(.006,.021,abs(point.x-.045+.043*sn)))*smoothstep(1.55,1.568,point.y);
        let inset=arc*pressing*.951*max(.0,r-groomArch(phi)+.064);
        point.y-=inset/r*(point.y-1.565);
        point.z-=inset/r*point.z;
    }
    return vec3f(point.xy,side*point.z);
}
// BODY
if ob.detail.w==112. {
    let seed=ob.params.x;
    let u=sat((p.y-.245-.007*seed)/ob.params.y);
    let wave=c.eye.w*11.41+4.71*seed-9.17*u;
    let gust=sin(c.eye.w*5.87+seed*3.94);
    p.x+=u*(.029*sin(wave)+.011*sin(2.61*wave)+.019*gust-.127*u);
    p.z+=u*(.013*cos(1.45*wave)-.018*sin(2.97*seed+9.7*c.eye.w));
    p.y+=u*(.048*gust+.021*sin(wave*.694));
}
if ob.detail.w==113. {
    let u=fract(v.uv.x*.339+c.eye.w*(1.013+v.uv.y*.647));
    p.x+=.053*sin(v.uv.x+u*6.37)*u-.231*u*u;
    p.y+=u*(.14+.31*v.uv.y);
    p.z+=.086*cos(4.79*v.uv.x-4.1*u)*u;
}
if ob.detail.w >= 100. && ob.detail.w < 200. && ob.motion.w > 0. {
    let groomCode=(u32(v.uv.x)>>14u)&31u;
    if ob.detail.w==103. && (groomCode==30u || groomCode==24u || groomCode==25u) {
        // Individual tips are free, roots remain fixed on the scalp. The
        // small secondary wave follows the direction of the same wind as the shawl.
        let u=f32(u32(v.uv.y)&255u)/252.;
        let age=c.eye.w;
        let forward=smoothstep(.011,.126,p.x);
        let loose=select(1.,1.24,ob.params.y>.5);
        let gain=u*u*loose*(.236+.739*smoothstep(2.,5.,ob.params.x));
        let phase=age*3.431+p.z*39.+p.x*34.+p.y*14.64;
        let drift=sin(phase)+.417*sin(age*7.31-43.*p.z+.27*p.y);
        p+=gain*vec3f(-.0021*drift,.0032*drift*(.49+.51*forward),.0031*cos(phase*.673));
        if ob.params.x>=16. && age>106.05 && (age<157. || ob.params.z== -92.) {
            p=groomSeat(p,age);
        }
        // @closeup
        if ob.params.z== -91. && ob.params.x>=6. {
            // The hair is held by the two combs. Below the ears, waves
            // unfurl in the breeze and drag the finer ends behind them.
            let free=(1.-smoothstep(1.379,1.539,p.y))*smoothstep(.26,.86,u);
            let wind=age*3.23-23.*p.y+11.*p.z;
            let flutter=.217*sin(1.89*wind+45.*p.x);
            p+=free*vec3f(-.013+.011*cos(wind),.004*sin(wind+u),
                          .013*sin(wind+.45)+.006*cos(4.23*age)+.008*flutter);
        }
        // @end
    }
    if ob.detail.w==101. {
        // A shallow anterior cap, prominent over the pupil and tangent
        // to the sclera at the limbus. Protect clearance under the lid.
        let eyeX=mix(.12182,.1202,ob.params.y);
        let cone=smoothstep(.00979,.01212,p.x-eyeX);
        let closed=walkerClosing(ob.params.y);
        p.x+=.000613*cone*(1.-closed)-.0038*closed;
        // The moist plica at the inside of the eye continues from the
        // sclera into the tear duct. It flattens under the upper lid.
        let eyeY=mix(1.57371,1.53321,ob.params.y);
        let nasally=mix(.03292,.03283,ob.params.y)-abs(v.pos.z);
        let fold=smoothstep(.0071,.0129,nasally)*(1.-.891*closed)
                *exp(-s2((v.pos.y-eyeY+.00221)/.0067))*(.319+.681*ob.params.y);
        p.z-=.00382*fold*ob.params.x;
        p.x+=.00181*fold;
    }
    if (ob.detail.w==100. || ob.detail.w==122.) && v.pos.y>1.39 && ((u32(v.uv.x)>>14u)&31u)==29u {
        let q0=u32(v.uv.y);
        let x=(f32((q0>>18u)&63u)/64.-.5)*.008;
        let y=(f32((q0>>11u)&127u)/128.-.5)*.022;
        let closed=walkerClosing(ob.params.x);
        p+=vec3f(x,y,0.)*closed;
        if ob.detail.w==122. {
            // Swing the upper lash down over the lower eyelid. Keep
            // curvature in the free tip and the root at the tarsus.
            let reach=f32(q0&2047u)*(.001/128.);
            let tilt=mix(1.146,1.119,ob.params.x)*closed;
            p-=reach*vec3f(.194*closed*closed,tilt,.0);
        }
    }
    // @closeup
    if (ob.detail.w==100. || ob.detail.w==103. || ob.detail.w==122.) && p.y>1.396 {
        p=lifeExpression(v,ob,p);
    }
    // @end
    if c.eye.w<86.65 && p.y>1.414 && (ob.detail.w<=103. || ob.detail.w==122.) {
        // The same face looks up out of the pond. His brow unknits as
        // he recognises a point of light and starts to follow it.
        let age=c.eye.w;
        let wake=1.-smoothstep(7.7,11.02,age);
        let sun=smoothstep(9.18,11.86,age)*(1.-smoothstep(12.41,13.21,age));
        let spark=smoothstep(29.16,30.77,age)*(1.-smoothstep(35.71,37.01,age));
        let brow=smoothstep(.086,.126,p.x)*exp(-s2((p.y-1.592)/.0091)-s2((abs(p.z)-.026)/.023));
        let response=.0029*sun+.0021*spark-.0016*wake;
        p.y+=response*brow*(1.+.21*tanh(p.z*92.));
        p.x+=.0015*wake*brow;
        // A little heat at the lashes, then a short breath in. The lower
        // lip and chin move together, leaving the corners at rest.
        let z=abs(v.pos.z);
        let y=v.pos.y;
        let front=smoothstep(.096,.126,v.pos.x);
        let squint=front*exp(-s2((y-1.566)/.0052)-s2((z-.037)/.013));
        let tense=.00062*wake+.00101*sun+.00084*spark;
        let corner=front*exp(-s2((y-1.502)/.009)-s2((z-.026)/.013));
        let cheek=front*exp(-s2((y-1.542)/.024)-s2((z-.046)/.021));
        let easing=smoothstep(32.87,35.63,age)*(1.-smoothstep(36.18,37.87,age));
        let inhale=spark*(.54+.46*sin(age*2.7+.61));
        let chin=front*(1.-smoothstep(1.492,1.506,y))*(1.-smoothstep(.016,.052,z));
        let lip=front*exp(-s2((y-1.501)/.012)-s2(z/.016));
        let lower=select(0.,1.,(u32(v.uv.x)>>14u)==155u);
        p.y+=tense*squint*(1.-c.aux[4].x)+.00136*cheek*(.61*sun+easing);
        p.y-=.00028*corner*wake;
        p.y+=inhale*(.00061*lip-.00189*max(lower*lip,chin));
        p.x+=.00085*cheek*easing-.00074*chin*inhale;
    }
    let pin=ob.detail.w==109. || (ob.detail.w>=160. && ob.detail.w<=164.);
    if (ob.detail.w==105. || ob.detail.w==108. || pin) && ob.params.x>=2. {
        // The entire fastening travels as one rigid piece. Pin the fabric
        // to that point and let the rest ride up over the moving sleeve.
        let reach=smoothstep(206.39,207.14,c.eye.w)-smoothstep(207.47,208.43,c.eye.w);
        let rise=select(max(c.aux[2].w,.81*reach),c.aux[4].z,ob.params.x>2.5);
        let press=1.-smoothstep(.043,.089,distance(p,ob.motion.xyz));
        let root=mix(p,ob.motion.xyz,select(press,1.,pin));
        let outside=select(root.z,-root.z,ob.params.x>2.5);
        let pull=rise*smoothstep(.082,.221,outside);
        // When he reaches forward the near arm rolls the cloth up the
        // front of the shoulder instead of drawing it across the neck.
        let roll=reach*smoothstep(-.05,.096,root.x);
        p.y+=pull*(.053+.009*reach+.032*roll);
        p.x+=pull*(.024+.013*reach-.048*roll);
        p.z-=select(.063,-.063,ob.params.x>2.5)*pull*(1.-.86*reach);
        if ob.params.x>2.5 {
            // While her hands carry the weight, the elbows point forward.
            // Buckle the wrap above the arms rather than through them.
            let brace=1.-smoothstep(214.14,215.49,c.eye.w);
            let edge=smoothstep(.031,.153,abs(root.z));
            let front=smoothstep(-.094,.036,root.x);
            let gather=brace*edge*front;
            p.y+=gather*(.094-.031*smoothstep(1.293,1.426,root.y));
            p.x-=gather*.014;
            p.z-=gather*sign(root.z)*.061;
        }
    }
    if ob.detail.w==104. && ob.params.y== -47. {
        let span=v.ao;
        let gust=c.eye.w*5.61+7.13*p.z-5.07*p.x-1.72*span;
        let gust2=.65+.23*sin(gust)+.13*sin(1.69*gust-.56);
        p+=span*span*gust2*vec3f(-.036,.013*sin(gust+.87),-.019);
    }
    if ob.detail.w==142. && (ob.params.y== -47. || ob.params.y== -48.) {
        // Cold, heavy hide. No wind pressure at the sewn shoulder.
        // Air travels along the grain and catches the free edge.
        let u=sat((1.313-p.y)/ob.params.x);
        let free=smoothstep(.287,.922,u);
        let phase=c.eye.w*3.46-5.73*u+3.26*p.z;
        let lift=.66*sin(phase)+.27*sin(1.59*phase+5.73*p.z);
        let slack=free*(.3+.7*u);
        p.x-=slack*(.012+.053*lift);
        p.y+=slack*(.012+.036*lift);
        p.z+=slack*(.055*cos(phase*.72)+.013*sin(phase*1.533));
    } else if ob.detail.w==142. {
        let span=sat((1.352-p.y)/ob.params.x);
        let phase=c.eye.w*3.7-7.67*span+3.8*p.z;
        let ripple=sin(phase)+.57*sin(1.72*phase+9.3*p.z);
        p.x+=span*(-.045-.043*ripple+.018*sin(19.*p.z-phase));
        p.z+=span*(.073*cos(phase*.63)+.036*sin(phase*1.246));
        p.y+=span*(.026*ripple+.016*cos(8.*p.z+phase*.93));
    }
    if ob.detail.w==107. {
        let span=smoothstep(.04,.795,ob.params.x-p.y);
        let phase=c.eye.w*3.1+8.8*p.y+5.*p.z;
        p.x-=span*(.035*sin(phase)+.019*cos(2.16*phase));
        p.z+=span*(.032*cos(phase*.74)+.017*sin(phase*1.41));
        p.y+=span*(.046*sin(phase+.39)+.013*sin(9.*p.x+phase*1.54));
    }
    var expansion=1.;
    if ob.params.w!=0. && ob.detail.w<190. {
        let factor=smoothstep(ob.params.z,ob.params.z+abs(ob.params.w),c.eye.w);
        expansion=select(factor,1.-factor,ob.params.w<0.);
        let guide=abs(ob.params.z-110.06)<.001 || abs(ob.params.z-111.38)<.001 || abs(ob.params.z-112.39)<.001;
        if abs(ob.params.z-106.05)<.001 {
            expansion*=1.-smoothstep(113.76,114.52,c.eye.w);
            if expansion<1. {p=groomLens(p,ob.motion.xyz,expansion);}
        } else if guide && ob.detail.w>=130. && ob.detail.w<=134. {
            if expansion<1. {p=groomRail(p,ob.motion.xyz,ob.params.z,ob.detail.w,expansion);}
        } else if ob.params.x==6. && ob.detail.w>=130. && ob.detail.w<=136. {
            // Extend a real bundle from its socket. A rounded tip runs
            // along the full bundle, with the offset tracer following it.
            if expansion<=0. {return ZERO;}
            let dx=p-ob.motion.xyz;
            let station=length(dx)*ob.params.y;
            let leading=1.23*expansion;
            let reach=min(1.,leading/max(.025,station));
            let closed=smoothstep(station-.21,station+.23,leading);
            let deployed=reach*(.861+.139*closed);
            p=ob.motion.xyz+dx*deployed;
        } else {
            p=mix(ob.motion.xyz,p,expansion);
        }
    }
    p = (walkerMatrix(v,ob)*vec4f(p,1.)).xyz;
    // Close the human neckline into the upper half of the bearing. The
    // short transition is weighted to that very socket as the head tips.
    if ob.detail.w==100. && c.eye.w>124.47 && (c.eye.w<157. || ob.params.z== -92.)
            && v.pos.y>1.396 && v.pos.y<1.465 && abs(v.pos.z)<.142 {
        let q=v.pos;
        let radius=q.xz-vec2f(.008,0.);
        let fitted=radius*min(1.,.064/max(.0001,length(radius)));
        let cap=vec3f(fitted.x+.008,max(1.412,q.y),fitted.y);
        let neck=things[v.index-u32(ob.motion.w)+3u].m;
        let narrow=(1.-smoothstep(1.426,1.46,q.y))*smoothstep(124.47,124.722,c.eye.w);
        p=mix(p,(neck*vec4f(cap,1.)).xyz,narrow);
    }
    // Retire each old shadow once its entire surface has gone. This avoids
    // ghost shadows filling the gaps between exposed rods and fingers.
    if c.fx.w==32. && c.eye.w>116.99 {
        let tag=ob.detail.w;
        let oldHand=tag==100. && v.pos.y<1.294;
        let arm=ob.params.y== -61. || oldHand;
        let oldBody=tag==105. || tag==106. || tag==109. || tag==116.;
        let t=select(120.998,118.798,v.pos.z>0.);
        let stop=select(t,select(120.418,118.218,v.pos.z>0.),oldHand);
        if ob.params.y== -63. && v.pos.y>1.039 {
            let q=v.pos;
            let loose=smoothstep(t-.647,t-.151,c.eye.w);
            let edge=smoothstep(.088,.148,abs(q.z))*smoothstep(1.039,1.12,q.y);
            let body=things[v.index-u32(ob.motion.w)+2u].m;
            // The arm socket draws the side seam inwards from the ribs.
            // Never stretch the neckline out to the shoulder bearings.
            let hem=.121+.048*smoothstep(1.09,1.267,q.y);
            let armhole=smoothstep(.094,.159,abs(q.z));
            let fold=smoothstep(.103,.187,abs(q.z));
            let span=mix(abs(q.z),min(abs(q.z),hem),fold);
            let angle=.024*armhole*smoothstep(1.287,1.395,q.y);
            let d=vec2f(q.x+.003,q.y-angle-1.304);
            let outside=smoothstep(.087,.132,length(d));
            let socket=(1.-outside)*smoothstep(.102,.156,abs(q.z));
            let cuff=mix(span,min(.13,span),socket);
            let closed=vec3f(q.x,q.y-angle,cuff*sign(q.z));
            p=mix(p,(body*vec4f(closed,1.)).xyz,edge*loose);
        }
        if arm && c.eye.w>stop {p=vec3f(.0,-50.,.0);}
        if !arm && oldBody && c.eye.w>124.99 {p=vec3f(.0,-50.,.0);}
    }
    if ob.detail.w==140. || ob.detail.w==141. {
        p=walkerHem(v.pos,p,v.index-u32(ob.motion.w),ob.params.x);
    }
    if ob.detail.w==100. && p.y<.015 && p.y>-.08 {
        // The soft pads give against stone and wet sand, but can continue
        // down through the water of the first pool.
        let sand=smoothstep(193.1,197.34,c.eye.w);
        let ground=max(sand,select(.0,.68,v.pos.y<.135));
        let press=1.-smoothstep(-.012,.013,p.y);
        p.y=mix(p.y,max(-.006,.49*p.y),ground*press);
    }
    // @closeup
    // Once he has stepped out of the metal, also retire the shadow caster.
    if c.fx.w==45. && (ob.detail.w==155. || ob.detail.w==156. || ob.detail.w==157.) {
        let late=select(200.273,198.49,ob.detail.w==157.);
        let shrink=smoothstep(late,late+.537,c.eye.w);
        p=mix(p,vec3f(0.,.917,0.),shrink);
    }
    // @end
    if expansion<=0. {p=vec3f(0.,-50.,0.);}
}
// NORMAL
if ob.detail.w >= 100. && ob.detail.w < 200. && ob.motion.w > 0. {
    let bone = walkerMatrix(v,ob);
    if ob.detail.w==100. && v.pos.y>1.39 && ((u32(v.uv.x)>>14u)&31u)==29u {
        let q0=u32(v.uv.y);
        let phi=(f32((q0>>5u)&63u)/64.-.5)*6.2831853;
        let alt=(f32(q0&31u)/32.-.5)*3.14159265;
        let folded=vec3f(cos(phi)*cos(alt),sin(alt),sin(phi)*cos(alt));
        n=normalize(mix(n,folded,walkerClosing(ob.params.x)));
    }
    n = normalize(cross(bone[1].xyz,bone[2].xyz)*n.x +
                  cross(bone[2].xyz,bone[0].xyz)*n.y +
                  cross(bone[0].xyz,bone[1].xyz)*n.z);
}
