// A wave of warmth travels out from each nucleus in turn. Its arrival
// across the bridge coincides with the next cell's first firing.
fn mindPulse(age:f32)->f32{
    return exp(-s2(age*8.6))+.291*exp(-s2((age-.276)*8.1));
}
fn mindCore(q:vec3f,view:vec3f,age:f32)->vec3f{
    let seed=q-view*dot(view,q);
    let r=length(seed);
    let small=textureSampleLevel(field,smoothRep,.227*seed.xy+.183*seed.zx+.041*age,1.);
    let grain=textureSampleLevel(field,smoothRep,.37*seed.zy+.24*seed.xy+small.bg*.018,1.3);
    let drift=.023*sin(age*4.116);
    let d=r+.071*(small.b-.5)+.043*(grain.r-.5)+drift;
    let membrane=exp(-s2((d-.363)*52.));
    let strands=exp(-s2((grain.r+.312*small.b-.616)*22.73));
    let veins=exp(-s2((small.r-.466)*17.21));
    let fine=1.3*exp(-s2((d-.287)*31.));
    let pulse=mindPulse(age);
    let pearl=vec3f(1.,.876,.623);
    let flame=vec3f(1.,.249,.013);
    let cold=vec3f(.061,.471,1.);
    let center=exp(-s2(d*4.16));
    let energy=mix(flame,pearl,sat(center*.783+.163+pulse*.141));
    let ignition=(.603+5.33*pulse)*center*(.471+1.246*small.g);
    let skin=(.041+.774*strands+.31*veins+.994*membrane+.447*fine);
    let size=1.-smoothstep(.336,.571,d);
    let haze=exp(-s2(d*1.643));
    // The projected nucleus has a second, deeper membrane. Its inner
    // lamellae turn a little more slowly than the shell facing the eye.
    let x=seed.xy+.31*seed.zy;
    let whorl=spin(age*.493+1.23*sin(d*7.61))*x;
    let bed=textureSampleLevel(field,smoothRep,.431*whorl+.093*seed.xz,.0);
    let rib=textureSampleLevel(field,smoothRep,.916*whorl+.019*bed.rb,.0);
    let pigment=smoothstep(.29,.773,bed.b+.243*grain.r);
    let arch=exp(-s2(29.13*(bed.r+.193*rib.b-.637)));
    let glint=mindStars(whorl*18.13,age,7.3*length(fwidth(x)));
    let corona=exp(-s2((d-.426)*18.71));
    let copper=vec3f(1.,.421,.073);
    let sun=copper*(.163+1.277*pulse)*pigment*(.213+.863*arch);
    let pearls=glint*(.437+.963*pulse);
    let shell=cold*(.247+.661*arch)*corona;
    return energy*(ignition+skin*size*(.177+.739*pulse))+cold*haze*(.051+.143*veins)
           +shell+(sun+pearls)*size;
}
// BODY
 if(tag==780.||tag==781.||tag==782.||tag==783.){
    let t=c.eye.w;
    let age=t-prm.x;
    let cyan=vec3f(.023,.361,1.);
    let teal=vec3f(.163,.823,1.);
    let gold=vec3f(1.,.249,.022);
    let cream=vec3f(1.,.843,.472);
    let nv0=sat(dot(n,v));
    let rim=pow(1.-nv0,2.351);
    let micro=textureSampleLevel(field,smoothRep,.081*q.xy+.094*q.zx,2.);
    let branch=smoothstep(.327,.733,micro.b+.161*micro.a);
    if(tag==780.||tag==781.||tag==782.){
        let distance0=length(q);
        let packet=mindPulse(age-max(.0,distance0-.331)*.087);
        let heart=1.-smoothstep(.614,1.107,distance0);
        let packet2=mindPulse(age-.124*distance0-.291);
        let detail=textureSampleLevel(field,smoothRep,.291*q.xy-.121*q.zy+micro.bg*.073,1.);
        let wave=exp(-s2((detail.g+.244*micro.b-.634)*26.));
        let sheen=.071+.243*branch+.133*wave;
        let tint=mix(cyan,teal,.341+.579*branch);
        let vein=tint*(.017+.174*wave+.051*branch+rim*(.847+.427*micro.b));
        let pulseTint=mix(gold,cream,packet*.521);
        let raised=packet*(.073+1.296*rim+.189*branch+.257*wave);
        let secondary=packet2*(.073+.161*rim);
        let cilia=select(1.,.423,tag==782.);
        let base=vein*(.357+sheen)+pulseTint*(raised+secondary);
        radiance+=base*prm.y*cilia;
        if(tag==780.){
            let view0=normalize(transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*v);
            let normal0=normalize(transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*n);
            let transmitted=-refract(-view0,normal0,.942);
            let core=mindCore(q,transmitted,age);
            let plasma=mindPlasma(7.21*q+.034*t);
            let microvein=exp(-s2(41.7*(plasma+.164*detail.r-.541)));
            let pearl=textureSampleLevel(field,smoothRep,.537*q.xy+.143*q.zy,.0);
            let facet=.179+.781*pearl.r;
            let capillary=tint*microvein*facet*(.074+.277*rim);
            radiance+=prm.y*(core*heart+capillary);
        }
        let aurora=exp(-s2((nv0-.274)*13.41))*.174;
        radiance+=tint*aurora*prm.y;
        n=normalize(n+(micro.brg-.5)*.084);
        a=vec3f(.001,.007,.013);
        m=.21;
        r=.293;
    }
    if(tag==783.){
        let nearby=mindPulse(t-mix(prm.x,prm.y,uv.x)-.136*uv.y);
        let shimmer=.77+.226*sin(27.231*uv.x+17.452*uv.y-t*7.1);
        let hue=mix(gold,cream,nearby*.683);
        let charge=.224*smoothstep(-.4,.136,t-mix(prm.x,prm.y,uv.x));
        radiance+=shimmer*(teal*.244+hue*(charge+nearby*4.386));
        a=vec3f(.0);m=.95;r=.947;n=v;
    }
 }
 if(tag==784.){
    let u=ao;
    let seed=fract(uv.y*11781.16);
    let age=c.eye.w-mix(prm.x,prm.y,u)-.139*seed;
    let pulse=mindPulse(age);
    let warmth=mix(vec3f(1.,.417,.043),vec3f(1.,.893,.716),seed);
    let shade=mix(vec3f(.073,.533,1.),warmth,smoothstep(-.213,.014,age));
    let wave=.53+.47*sin(17.37*u+c.eye.w*3.47+21.187*seed);
    radiance+=shade*(.341+3.717*pulse)*(.293+1.113*wave);
    a=vec3f(.0);m=.951;r=.93;ao=1.;
 }
