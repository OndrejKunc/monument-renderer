// The last couple of seconds are the first time the projection meets us.
// The same coordinate drives the emissive lid curves and all three scales
// of linework. The narrower lower-lid arc gives the gaze a little weight.
fn lookSeam(x:f32)->f32{
    return -.058+.041*exp(-s2((x-.46)/.11))+.031*exp(-s2((x-.144)/.061));
}
// The single common seam closes to machine precision. Signed material
// distance is monotone from there to the fixed orbital bone on both sides.
// The inset row below zero folds back underneath the lip to meet the globe.
fn awakeSkin(x:f32,d:f32,z0:f32,side:f32)->vec3f{
    let t=sign(x)*mix(abs(x),1.173,smoothstep(1.001,1.34,abs(x)));
    let seam=-.419-.035*t+.211*t*t+.066*t*t*t-.068*exp(-s2((t+.995)*5.31));
    let gap=max(0.,1.-s2((x+.005)/.981));
    let arch=gap*pow(gap+.027,-.26-.109*t);
    let blink=c.aux[4].x;
    let twitch=.027*sin(PI*sat(c.aux[5].z))+.004*sin(2.146*c.eye.w);
    let width=select(-.099-.079*t,.654+.079*t-.126*t*t-twitch,side>0.);
    let outside=max(0.,d);
    let below=max(0.,-d)*(1.-smoothstep(.98,1.016,abs(x)));
    let fixed=select(-.562,.263,side>0.);
    let edge=seam+arch*width*(1.-blink);
    let y=mix(edge,fixed,smoothstep(.061,.523,outside))+side*(outside+.071*below);
    // Draped skin over the sclera, the projecting lens and the orbital
    // rim. The upper fold settles behind the tarsus as the eye opens.
    let nasal=exp(-s2((x+.851)*4.81));
    let orbit=s2(x/1.19)+s2((y+.056)/.731);
    let blend=smoothstep(.64,1.38,orbit)*smoothstep(.061,.307,d);
    let weight=(1.-blend)*(1.-smoothstep(.988,1.273,abs(x)));
    let broad=t*t;
    let dome=1.161-.066*t-.622*broad-.081*t*broad
                 -(.62-.41*broad)*y*y+(.079+.18*t*broad)*y-.047*s2(y*y);
    let upper=1.054-.17*t-.17*broad-.041*broad*broad+.37*(y-.4);
    let lower=.931-.05*t-.32*broad-.098*broad*t-.056*broad*broad-.112*(y+.6);
    let socket=mix(dome,upper,smoothstep(.266,.607,y+.209*broad));
    let contour=mix(socket,lower,smoothstep(.342,.673,-y+.23*broad));
    let mouth=exp(-s2(outside*58.));
    let groove=.413+.056*t-.261*broad-.064*blink;
    let fold=(.032-.025*blink)*exp(-s2((y-groove)/(.034+.048*blink)));
    let trough=.022*exp(-s2((y-groove-.017)/.141));
    let brow=exp(-s2(x*.837)-s2((y-1.42)*1.473))*smoothstep(.41,.886,z0);
    let corner=nasal*exp(-s2((y+.237)*4.));
    var z=mix(z0,contour,weight)-(1.-smoothstep(.741,1.163,abs(x)))*(fold+trough)-.057*corner;
    let margin=1.-smoothstep(.903,1.036,abs(x));
    z-=.023*margin*mouth+.886*below+7.61*below*below;
    let bag=exp(-s2((y+.697-.187*t*t+.029*t)*31.));
    z-=.007*bag*exp(-s2((x-.173)*1.416));
    let raised=.094*brow*smoothstep(.417,.938,y);
    return vec3f(x,y+raised,z+.36*raised);
}

fn awakeRotation(side:f32)->mat2x2f{
    let a=select(-.13,-.835,side>0.)*c.aux[4].x;
    return mat2x2f(cos(a),-sin(a),sin(a),cos(a));
}
// BODY
if(c.aux[5].x==7627. && tag==797. && ob.params.x<1.5){
    // Hide the base of each strand just inside the lid. In a macro
    // photograph the free lower lashes curl away before turning down.
    let u=sat(v.uv.x);
    let key=v.uv.y;
    let lash=ob.params.x<.5;
    let lower=1.-smoothstep(-.286,-.162,v.pos.y);
    let head=select(.107,.032+.021*key,lash)*(1.-smoothstep(.0,.331,u));
    p.z-=head;
    if lash {
        let arch=u*(1.-u);
        let spread=smoothstep(-.47,.76,v.pos.x);
        p.y+=mix((-.042+.09*key)*arch+.026*s2(u),.097*arch-.024*u,lower);
        p.y-=.008*(1.-lower)*(1.-smoothstep(.19,.58,u));
        p.z+=.017*arch;
        p.x+=.021*arch*(key-.5);
        p.z+=lower*(.127*arch+.037*u);
        p.x+=lower*(.019+.026*spread)*s2(u)*(.519+.643*key);
    }
}
if(c.aux[5].x==7627. && (tag==795. || (tag==797. && ob.params.x==0.))){
    let side=ob.params.y;
    if((side!=0.)!=(c.fx.w==707.)){
        // The studio macro and waking shot share the same eye rig.
        p=vec3f(0.,0.,-9.);
    }else if side==2. {
        p=v.pos;
    }else if side!=0. {
        if tag==795. {
            p=awakeSkin(v.pos.x,v.n.z,v.pos.z,side);
        }else{
            let root=(v.ao-.84)*10.;
            let base=awakeSkin(root,.026+.026*v.uv.y,1.,side);
            let u=v.uv.x;
            let turn=awakeRotation(side);
            let arc=u*(1.-u);
            let fibre=turn*vec2f(v.pos.y+.043*(v.uv.y-.5)*arc,v.pos.z+.021*arc);
            p=base+vec3f(v.pos.x,fibre.x,fibre.y-.019);
        }
    }
}
if tag==763. {
    // All slip is measured from the side part. Closely adjacent filaments
    // share velocity at the root and separate only below the temples.
    p=v.pos;
    let bead=ob.params.y>2.5;
    let u=select(v.uv.x,v.ao,bead);
    let phase=1.147*c.eye.w-5.649*u+1.54*p.x+.697*p.z;
    let tip=smoothstep(.249,.963,u);
    let wave=(.011*smoothstep(.03,.413,u)+.083*tip)*select(1.,.287,ob.params.y==1. || ob.params.y==2.);
    p.x+=wave*(sin(phase)+.193*cos(phase*1.713+.47*p.z));
    p.y+=wave*.37*cos(1.47*phase+.811*p.x);
    p.z+=wave*(.819*cos(phase)-.231*sin(phase*2.173+.419));
    if bead {
        let eye=c.eye.xyz-ob.m[3].xyz;
        let view=normalize(transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*eye);
        let side=normalize(cross(vec3f(.0,1.,.0),view));
        p+=v.uv.y*(cos(v.uv.x)*side+sin(v.uv.x)*cross(view,side));
    }
}
// All three fibre populations share one local loft. Narrow the paired alae
// and pull the tip away from the taking lens, tapering into the cheek planes.
if(tag==760. || tag==761. || tag==762. || tag==765.){
    let h=v.pos.y;
    let x=abs(v.pos.x);
    let archBand=smoothstep(-.621,-.487,h)*(1.-smoothstep(-.243,-.071,h));
    let bridgeBand=smoothstep(-.577,-.36,h)*(1.-smoothstep(-.15,.087,h));
    let reach=1.-smoothstep(.147,.301,x);
    let thinning=.286*archBand*reach+.067*bridgeBand*exp(-s2(x/.136));
    p.x-=v.pos.x*thinning;
    p.y+=.034*archBand*reach;
    p.z-=.049*exp(-s2((h+.379)/.142)-s2(x/.167))
         +.013*bridgeBand*exp(-s2(x/.093));
}
if(c.aux[3].z>.5 && (tag==760. || tag==761. || tag==762. || tag==799.)){
    let reveal=c.aux[3].y;
    if(tag==799.){
        let s=1.-s2(v.uv.x);
        p.y-=pow(max(s,.0),.878)*(.035+.064*v.uv.y)*(1.-reveal);
        p.z-=.038*(1.-reveal);
        p.z+=.0032*sin(5.1*p.y+7.86*p.x+2.27*c.eye.w);
    }else{
        let x=abs(v.pos.x);
        let y=v.pos.y-lookSeam(x);
        let d=(x-.342)/.183;
        let outer=pow(max(0.,1.-d*d),.878);
        let eyebrow=exp(-s2((v.pos.y-.157)/.091)-s2((x-.376)/.17));
        let height=select(-.029,.099,y>=0. || tag==762.);
        let pull=exp(-s2(y*select(8.7,11.3,y>0.)));
        p.y+=reveal*(height*outer*pull+.026*eyebrow);
        p.z+=reveal*(.009*sign(height)*outer*pull+.011*eyebrow);
    }
}
// NORMAL
if(c.fx.w==707. && c.aux[5].x==7627. && abs(ob.params.y)==1.){
    let side=ob.params.y;
    if ob.detail.w==795. {
        // Differentiate the same posed sheet used in depth and shadow
        // passes. The crease and the lash-bearing rim turn with the skin.
        let x=v.pos.x;
        let z=v.pos.z;
        let d=v.n.z;
        let e=.00071;
        let dx=awakeSkin(x+e,d,z+v.n.x*e,side)-awakeSkin(x-e,d,z-v.n.x*e,side);
        let dt=awakeSkin(x,d+e,z+v.n.y*e,side)-awakeSkin(x,d-e,z-v.n.y*e,side);
        n=normalize(side*cross(dx,dt));
    }
    if ob.detail.w==797. {
        n=vec3f(n.x,awakeRotation(side)*n.yz);
    }
}
