// The colour, depth, shadow and inverted set sample exactly the same joints.
// Local +Z is the direction of travel. During stance the foot moves through
// the bind frame at -speed, cancelling translation of its owner.
struct CitizenVertex { p:vec3f, n:vec3f }
fn sweep(v:vec3f,a:f32)->vec3f{return vec3f(spin(-a)*v.xz,v.y).xzy;}
fn nod(v:vec3f,a:f32)->vec3f{return vec3f(v.x,spin(a)*v.yz);}
fn bank(v:vec3f,a:f32)->vec3f{return vec3f(spin(a)*v.xy,v.z);}
fn carry(v:vec3f,rot:vec3f)->vec3f{return bank(nod(sweep(v,rot.y),rot.x),rot.z);}
fn pronate(v:vec3f,angle:f32)->vec3f{
    // Rotation about the long axis of the palm. Its tangent through the
    // cuff stays fixed as the hand opens towards the other traveller.
    let axis=vec3f(.596,-.803,0.);
    return v*cos(angle)+cross(axis,v)*sin(angle)+axis*(dot(v,axis)*(1.-cos(angle)));
}
fn stride(t:f32,length:f32)->vec3f{
    let swing=sat((t-.573)/.427);
    let plant=.2865-t+swing*swing*(3.-2.*swing);
    let up=sin(PI*swing);
    return vec3f(plant*length,.084*up*up,.49*up*cos(PI*swing));
}
fn along(a:vec3f,b:vec3f)->mat3x3f{
    let up=normalize(a-b);
    let front=normalize(cross(vec3f(1.,0.,0.),up));
    return mat3x3f(cross(up,front),up,front);
}
fn citizenPose(v:Vertex,ob:Object)->CitizenVertex{
    let bone=i32(floor(v.ao));
    let role=ob.params.x;
    let species=ob.params.y;
    let a=ob.motion;
    let seconds=c.aux[2].x;
    let departure=c.fx.w==403.;
    let principal=role!=0.;
    let leaving=departure && principal;
    let time=select(seconds,c.aux[5].x,leaving);
    let walk=select(1.,c.aux[5].y,leaving);
    // Keep hold of each other if a new camera follows their departure.
    let u=select(c.tick.x,1.,leaving && time>1.91);
    let phase=a.x+time*(4.127+1.009*a.y);
    let side=sign(v.pos.x);
    let beat=phase+select(0.,PI,side<0.);
    let wave=sin(phase);
    let travel=a.y*time;
    let cycle=fract(beat/TAU);
    let stepV=stride(cycle,TAU*a.y/(4.127+1.009*a.y))*vec3f(1.,walk,walk);
    let breath=sin(2.713*seconds+a.x);
    let sway=.026*wave*walk;
    let rise=(.031*s2(wave)-.009)*walk+.004*breath;
    let gait=vec3f(sway,rise,.013*sin(2.*phase)*walk);
    let torsion=.124*cos(phase-.317)*walk+.013*breath;
    let gaze=smoothstep(.041,.237,u+.021*role)*(1.-smoothstep(.396,.593,u+.013*role));
    let lean=select(0.,role*.31*gaze,leaving);
    let rollBody=.043*sin(phase-.31)*walk+.014*breath+select(.0,.051*role*gaze,leaving);
    var p=v.pos;
    var n=v.n;
    if bone==5 {
        // The toe rolls off last. As the heel comes forward the knee
        // bends, softening into the hidden top of the boot under the skirt.
        let w=smoothstep(.171,.951,p.y);
        let turn=stepV.z*(1.-smoothstep(.079,.251,p.y));
        let lift=max(.233*sin(turn),-.086*sin(turn));
        p=nod(p,turn);
        n=nod(n,turn);
        p+=mix(vec3f(.0,stepV.y+lift,stepV.x),gait,w);
        p.z+=.127*sin(PI*w)*sat(stepV.y*13.);
    } else if bone>=6 && bone<=8 {
        let inset=leaving && side==role;
        let shoulder=sweep(bank(vec3f(.274*side,.311,.024),rollBody),torsion+lean)+gait+vec3f(0.,1.18,0.);
        // Use a single transform for both palms, independent of their
        // counter-swinging shoulders. The palm plane turns fractionally
        // as each new foot bears weight. The left hand offers first.
        let pairBeat=phase-select(0.,PI,role<0.);
        let opening=1.-smoothstep(.004,.193,u-.011*side);
        let rot=vec3f(.351+.268*walk+.041*walk*sin(pairBeat+.4),
                      .013+.018*walk+.041*walk*cos(pairBeat+.61),
                      .019-.006*walk+.019*walk*sin(pairBeat-.2));
        let center=vec3f(.013*walk*sin(pairBeat),.923+.021*walk*sin(2.*pairBeat),
                         .015-.078*walk+.063*walk*cos(pairBeat));
        let spread=opening*vec3f(.141*side,-.071+.003*side,.0);
        let wrist0=vec3f(-.087,0.,-.009);
        let mirror=vec3f(-side,1.,-side);
        let flip=vec3f(-1.,1.,-1.);
        let bankOpen=side*(.35*opening);
        // A pendulum at the shoulder and a second, slightly delayed beat
        // at the wrist. Some travellers hold a fold of cloth to the ribs
        // on one side, keeping the other arm free to counterbalance.
        let ease=sin(1.71*seconds+TAU*a.z+1.316*side);
        let swing=-cos(beat-.417-.131*a.z)*walk;
        let turn=smoothstep(.71,.949,fract(4.91*a.z+.253*side));
        let gather=select(turn*(.817+.167*ease),.0,principal);
        let arc=swing*(.211+.076*a.z);
        let swingY=.853+.029*s2(swing)+.057*max(.0,swing);
        let loose=vec3f(side*(.341+.014*ease+.021*sin(beat-.21)*walk),
                        swingY+.009*breath+.011*ease,.089+arc-.036*sin(beat)*walk);
        let held=vec3f(side*(.219+.023*ease),1.133+.027*breath,.216+.039*ease);
        var wrist=mix(loose,held,gather)+gait;
        if inset {
            wrist=vec3f(side*ob.params.w,0.,0.)+flip*(center+carry(mirror*wrist0+spread,rot));
        }
        let axis=normalize(wrist-shoulder);
        let open=.491+.143*ease+.121*sin(beat+.71)*walk;
        // Solve the elbow on the equal-length arm circle. At the clasp
        // use the actual tendon direction through the heel of this hand.
        let axisPalm=flip*carry(bank(mirror*vec3f(.596,-.803,0.),bankOpen),rot);
        let fold=select(vec3f(open*side,.0,-1.),vec3f(.062*side,.0,.0)-axisPalm,inset);
        let bend=normalize(fold-axis*dot(axis,fold));
        let halfArm=.353;
        let elbow=.5*(wrist+shoulder)+bend*sqrt(max(.0011,s2(halfArm)-.25*dot(wrist-shoulder,wrist-shoulder)));
        let lower=along(elbow,wrist);
        if bone==8 {
            // The closed grip is the rest mesh. Bend at the two finger
            // joints then the knuckle. The two thumbs close last.
            let handSide=vec3f(side,1.,side);
            let canonical=(v.pos-vec3f(side*ob.params.w,.93,0.))*handSide;
            let coord=v.uv.x;
            let digit=smoothstep(-.064,.0384,canonical.z);
            let delay=.007*side+.009*digit;
            let thumb=smoothstep(.031,.067,canonical.z)*(1.-smoothstep(.061,.099,coord));
            let thumbFree=1.-smoothstep(.131,.269,u+.011*side);
            let tip=1.-smoothstep(.127,.249,u-delay);
            let mid=1.-smoothstep(.091,.231,u-delay);
            let root=1.-smoothstep(.071,.207,u-delay);
            let a=-.419*tip*smoothstep(.148,.178,coord);
            let b=-.719*mid*smoothstep(.11,.142,coord);
            let d=-.263*root*smoothstep(.057,.092,coord)*(1.-thumb);
            let distal=vec3f(.05+.011*digit,-.1,canonical.z);
            let proximal=vec3f(.017,-.115,canonical.z);
            let metacarpal=vec3f(-.026,-.076,canonical.z);
            var grip=distal+bank(canonical-distal,a);
            grip=proximal+bank(grip-proximal,b);
            grip=metacarpal+bank(grip-metacarpal,d);
            let thumbArc=thumbFree*thumb*(-.41-.037*side)*smoothstep(-.032,.009,canonical.x);
            let turn=a+b+d+thumbArc;
            let saddle=vec3f(-.009,-.064,canonical.z);
            grip=saddle+bank(grip-saddle,thumbArc);
            grip.z+=thumbFree*.021*thumb;
            grip.y+=thumbFree*(.006-.0031*side)*thumb;
            let spreadTip=(v.uv.y-canonical.z)*smoothstep(.121,.147,coord);
            grip.z+=spreadTip*(1.-smoothstep(.143,.212,u-delay));
            grip.z+=opening*.117*(grip.z+.0128)*smoothstep(.094,.207,coord);
            let twist=-.343*side*(1.-smoothstep(.007,.101,u-.003*side));
            let offset=pronate(grip-wrist0,twist);
            let handNormal=pronate(bank(v.n*handSide,turn),twist);
            p=wrist+flip*carry(bank(mirror*offset,bankOpen),rot);
            n=flip*carry(bank(mirror*handNormal,bankOpen),rot);
        } else if bone==7 {
            let fingerWave=.123*walk*sin(beat-.61)+.039*ease;
            let curl=1.-smoothstep(.611,.74,v.pos.y);
            let flex=side*(.161*curl*sin(beat-.841)+.189*ease-.241*gather);
            let palm=v.pos-vec3f(.277*side,.812,.017);
            let fingers=nod(sweep(palm,flex),fingerWave);
            // The relaxed palm hangs closer to vertical when the forearm
            // swings forward. Give it a little clearance over the robe.
            let hang=along(mix(lower[1],vec3f(.0,1.,.0),.43*(1.-gather)),vec3f(.0));
            p=wrist+hang*fingers;
            let hem=1.-smoothstep(.691,.886,p.y);
            p.x+=side*.029*hem*(1.-smoothstep(.124,.297,abs(p.z)));
            n=hang*nod(sweep(n,flex),fingerWave);
        } else {
            // Dual bend through the elbow. Both cuff and hand are attached
            // to the wrist frame, even when reaching across the aisle.
            let upper=along(shoulder,elbow);
            // Inside of the elbow gathers when it flexes. Keep the cuff
            // and the top of the arm pinned in the two local frames.
            let crease=1.-smoothstep(.017,.162,abs(p.y-1.159));
            let inside=smoothstep(-.063,.073,p.z-.017);
            let stress=crease*(.09+.91*inside)*sat(1.-dot(upper[1],lower[1]));
            let ripple=sin(93.*p.y+11.7*p.x+7.13*p.z+.93*wave);
            p.y+=stress*(.0051*ripple+.011);
            let cuff=select(.0,1.-smoothstep(.818,.869,p.y),inset);
            p.y+=.0077*cuff;
            let fullness=1.+stress*(.057+.071*ripple)-.093*cuff;
            let profile=vec3f(p.x-.277*side,.0,p.z-.017)*fullness;
            // A rounded bend with straight tangents at each end. Parallel
            // transport preserves the whole section through a deep flex.
            let d=.111;
            let y=p.y-1.149;
            let f=sat((y+d)/(2.*d));
            let lo=(elbow-wrist)/.337;
            let hi=(shoulder-elbow)/.342;
            let offset=lo*(min(y,-d)+d*f*(2.-f))+hi*(max(.0,y-d)+d*f*f);
            let frame=along(mix(lo,hi,f),vec3f(.0));
            p=elbow+offset+frame*profile;
            n=frame*n;
        }
    } else if bone>=2 && bone<=4 {
        // Look first, then turn the shoulders. The neck and flexible
        // filaments have different pivots and follow-through.
        let arc=sin(.91*seconds+5.73*a.z+1.14*a.x);
        var yaw=.31*arc+.141*sin(1.441*seconds+7.13*a.z);
        var pitch=.117*breath-.051+.043*wave;
        var roll=.046*arc;
        if principal {
            if leaving {
                let together=smoothstep(.107,.263,u+.017*role)*(1.-smoothstep(.406,.563,u+.019*role));
                let dip=smoothstep(.274,.341,u+.027*role)*(1.-smoothstep(.347,.427,u+.027*role));
                yaw=role*(.031+.246*together-.031*smoothstep(.394,.611,u))+.073*sin(1.43*seconds+role*.93);
                pitch=.29*(1.-smoothstep(.119,.254,u))+.119*dip-.069*smoothstep(.417,.65,u);
                roll=-.173*role*together;
            } else {
                let up=smoothstep(.077,.319,u+.047*role)*(1.-smoothstep(.437,.614,u));
                let glance=smoothstep(.441,.659,u+.056*role)*(1.-smoothstep(.714,.947,u));
                yaw=.141*role+.146*up+.316*role*glance+.069*arc;
                pitch=.067-.177*up+.033*wave+.047*role*glance;
                roll=.064*role*glance-.039*arc;
            }
        }
        let w=select(1.,smoothstep(1.587,1.774,p.y),bone==2);
        let axis=vec3f(0.,1.766,.04);
        let drift=(.023+.013*(species-1.4)+.031*(a.z-.5))*w;
        p.y+=drift;
        if bone==4 {
            let trail=smoothstep(.113,.533,-p.z);
            let flex=sin(8.711*p.z+2.01*seconds+a.x);
            p.x+=.026*trail*flex;
            p.y+=.031*trail*breath;
        }
        let twist=mix(torsion+lean,yaw+.031*cos(phase),w);
        p=axis+sweep(nod(bank(p-axis,w*roll),w*pitch),twist)+gait;
        p.x-=rollBody*(.414+.091*w);
        n=sweep(nod(bank(n,w*roll),w*pitch),twist);
    } else {
        let shoulder=bone==10;
        let hips=select(smoothstep(.59,1.529,p.y),1.,shoulder);
        let height=smoothstep(.037,1.016,p.y);
        let weight=select(height,1.,shoulder || bone==11);
        var twist=mix(-.073*cos(phase)*walk,torsion+lean,hips);
        if bone==0 || bone==9 || bone==12 {
            // The skirt picks up at each shin. Blend onto a broader fold
            // over the knee and taper the offset to zero on the centre
            // line. The overskirt rides the same envelope as the lining.
            let leg=1.-smoothstep(.141,.893,p.y);
            let toe=stepV.x*leg+.119*sin(PI*leg)*sat(stepV.y*13.);
            let caught=mix(.381*min(.0,toe),.716*max(.0,toe),smoothstep(-.111,.153,p.z));
            let follows=smoothstep(.0,.13,abs(p.x))*(1.-smoothstep(.149,.369,abs(p.x)));
            let cloth=1.-height;
            let flutter=sin(6.31*p.z+8.41*p.x-3.49*seconds+a.x);
            let flare=.023*sin(11.*p.x+phase*1.71+3.1*p.y);
            p.z+=cloth*flare+leg*follows*caught;
            p.z+=.029*leg*cos(phase-.411)*clamp(p.x*7.,-1.,1.)*walk;
            p.x+=cloth*(.029*flutter+.023*wave);
            p.y+=cloth*(.052*abs(cos(phase))*walk+.013*flutter);
            n=nod(n,cloth*.133*flutter);
            if bone==9 || bone==12 {
                // Mass at the free edge keeps moving after the upper
                // body reverses direction. Short and long capes share
                // this field so an overlapping pair can slide together.
                let free=1.-smoothstep(.231,1.441,p.y);
                let lag=phase-2.139*free-.69;
                let eddy=sin(3.71*seconds+7.13*p.y+9.91*p.x+a.x);
                let drift=sin(2.07*seconds+3.17*p.y+TAU*a.z);
                p.x+=free*(.036*drift+.024*walk*sin(lag));
                p.z-=free*(.031+.023*eddy+.029*walk*cos(lag));
                p.y+=free*(.019*drift+.024*walk*sin(2.*lag)+.071*(a.z-.5));
                twist+=free*(.031*eddy+.043*walk*sin(lag));
                n=nod(n,.153*free*eddy);
                if bone==12 {
                    // This light end trails behind the heavier cloth. Air
                    // gets under it as the wearer moves out of the pause.
                    let lift=free*free;
                    let flag=sin(9.71*p.y+3.83*seconds+a.x);
                    p.x+=lift*(.041*drift+.063*walk*sin(lag-.61));
                    p.z-=lift*(.019+.031*walk+.013*flag);
                    p.y+=lift*(.011+.027*flag);
                    twist+=lift*(.037*flag+.036*drift);
                    n=nod(n,.161*lift*flag);
                }
            }
        } else if shoulder {
            // Let the folded shoulder wrap drop on the arm's backswing.
            let drape=1.-smoothstep(1.331,1.648,p.y);
            let bias=clamp(3.1*p.x,-1.,1.);
            let swing=cos(phase-.311)*walk;
            p.y-=.016*bias*drape*swing;
            p.z-=drape*(.036*bias*swing+.006*breath);
            p.x+=.006*drape*sin(3.31*seconds+a.x);
            if !principal {
                let slack=drape*(1.-smoothstep(.129,.297,abs(v.pos.x)));
                p.y+=slack*(.17*(a.z-.5)+.043*bias);
                p.x+=slack*(.079*(a.w-.5));
            }
            if leaving && side==role {
                // Picking up the near arm lifts the folded cloth above
                // its elbow. Ease the corner back down on the first step.
                let raised=smoothstep(.193,.376,abs(v.pos.x))*(1.-smoothstep(1.411,1.596,p.y));
                let lift=raised*(1.-.713*walk);
                p.y+=.034*lift;
                p.x+=.021*role*lift;
                p.z-=.027*lift;
            }
            n=bank(n,-.031*drape*swing);
        }
        let chest=vec3f(0.,1.18,0.);
        p=chest+sweep(bank(p-chest,rollBody*hips),twist)+weight*gait;
        n=sweep(bank(n,rollBody*hips),twist);
    }
    p.z+=travel;
    return CitizenVertex(p,n);
}
fn isCitizen(t:f32)->bool{return t>=361. && t<=371. && t!=365.;}
// BODY
    let body=ob.detail.w;
    if isCitizen(body){return citizenPose(v,ob).p;}
    if body==614. {
        let q=ob.m[3].xz;
        let key=.5+.5*cos(dot(q,vec2f(17.231,31.71)));
        let onset=97.969-.169*key-.321*clamp((-q.y-1.)*.071,0.,1.)-.0061*abs(q.x);
        let burn=1.-smoothstep(onset-.061,onset,c.aux[4].w);
        p.y=(1.+p.y)*burn-1.;
        p.x*=burn;
        p.z*=burn;
    }
    if body==608. {
        let wind=ob.m[3].xz;
        let y=clamp(p.y*6.,.0,1.31);
        p.x+=y*y*.019*(sin(4.37*c.eye.w+1.3*wind.x+.73*wind.y)+.441*cos(7.31*c.eye.w+.91*wind.x));
    }
    if body==610. {
        let y=clamp(10.*p.y,0.,1.31);
        p.x+=y*y*(.0047*sin(6.1*y+17.71*c.eye.w)+.0031*sin(4.1*y+37.3*c.eye.w));
    }
    if body==365. {
        p.z+=ob.motion.x*c.aux[2].x;
        p.y+=ob.motion.z*sin(1.63*c.aux[2].x+ob.motion.y);
    }
// NORMAL
    if isCitizen(ob.detail.w){n=citizenPose(v,ob).n;}
