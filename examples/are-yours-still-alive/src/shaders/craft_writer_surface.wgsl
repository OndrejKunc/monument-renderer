// The same local grain follows the skin through the stroke. Local distance
// in this scene is measured in decimetres, including the hinge locations.
fn writerBump(n:vec3f,p:vec3f,height:f32)->vec3f{
    let sx=dpdx(p);
    let sy=dpdy(p);
    let u=cross(sy,n);
    let v=cross(n,sx);
    let metric=dot(sx,u);
    let slope=dpdx(height)*u+dpdy(height)*v;
    let delta=slope*sign(metric)/max(1.e-10,abs(metric));
    return normalize(n-delta*min(1.,.317/max(.001,length(delta))));
}

fn writerSpots(st:vec2f)->f32{
    let cell=floor(st);
    var seed=fract(vec3f(cell.xyx)*vec3f(.1171,.3131,.9137));
    seed+=dot(seed,seed.zyx+31.7);
    let offset=fract((seed.xxy+seed.yzz)*seed.zxy);
    let point=fract(st)-(.24+.52*offset.xy);
    let radius=.031+.13*offset.z;
    let shape=length(point*vec2f(1.,1.24));
    return (1.-smoothstep(.41,1.31,shape/radius))*smoothstep(.54,.91,offset.z);
}

// BODY
if(tag==842.){
    let st=q.xz+q.y*vec2f(.413,-.237);
    let tone=tex(.497*st+.147);
    let tissue=tex(1.37*st+.016*tone.rb);
    let paper=tex(5.31*st+.013*tissue.rb);
    let pore=tex(12.7*st+.003*paper.rg);
    let resting=prm.x<.0;
    let fingertip=prm.x!=.0;
    let d=uv.y;
    let side=select(uv.x,n.y,resting);
    let dorsal=select(.57,smoothstep(-.36,.71,side),fingertip);
    let pigment=writerSpots(17.37*st+.24*(tissue.rb-.5));
    let age=pigment*(.397+.613*dorsal)*(.647+.611*paper.r);
    let pits=smoothstep(.647,.916,pore.g);
    let mottled=.447*(tone.b-.5)+.277*(tissue.r-.5)+.116*(paper.g-.5);
    let h0=d-abs(prm.x)+.009*sin(side*3.1)+.007*(tissue.g-.5);
    let h1=d-prm.y+.011*cos(5.7*side)+.009*(tissue.b-.5);
    let knuckle=select(.0,exp(-s2(h0*11.71))+.73*exp(-s2(h1*14.77)),fingertip);
    let valley=exp(-s2((h0-.004)*276.))+.67*exp(-s2((h0+.013)*297.));
    let minor=exp(-s2((h1-.001)*237.))+.43*exp(-s2((h1+.016)*296.));
    let split=exp(-s2((h0-.031-.013*sin(side*2.7))*446.));
    let fold=select(.0,valley+.64*minor+.461*split,fingertip)*(.47+.671*tissue.g);
    let lines=tex(vec2f(1.43*st.x,3.31*d+.537*st.y)+.031*tissue.rb);
    let wrinkles=pow(sat(.47+1.174*(lines.b-.39)),4.)*(.33+.67*knuckle);
    let ridge=sin(1281.*(d+.057*side+.008*tissue.g)+1.71*paper.r);
    let prints=select(.0,(1.-dorsal)*(1.-smoothstep(.171,.243,d)),fingertip);
    let fineFade=1.-smoothstep(.0013,.0057,length(fwidth(q)));
    let raised=.00021*(paper.b-.5)+.00013*(pore.r-.5)-.00009*pits;
    let tooth=raised-.00031*wrinkles+.000061*prints*ridge;
    let cut=.00047*fold;
    n=writerBump(n,p,tooth*fineFade-cut);
    let stain=.281*age+.184*wrinkles+.217*fold+.139*pits*fineFade;
    let base=mix(a,vec3f(.391,.091,.053),.29*knuckle+.08*(1.-dorsal));
    a=base*vec3f(.937,1.037,1.147)*(.967+mottled)*max(.23,1.-stain);
    let vein=smoothstep(.741,.973,tone.g+.21*(tissue.b-.5));
    a*=mix(vec3f(1.),vec3f(.733,.917,.959),vein*dorsal);
    let curve=pow(sat(1.-dot(v,n)),2.373);
    let warmth=vec3f(1.,.243,.096);
    let bounce=sat(.27-.73*n.y);
    radiance+=a*(.129+.271*bounce)*vec3f(1.,.713,.416);
    radiance+=warmth*(.009+.086*curve+.014*knuckle);
    r=clamp(.507+.173*(paper.r-.5)+.161*wrinkles+.081*fold,.397,.794);
    ao*=1.-.171*fold;
    if(resting){
        let axis=(d-.084)/.074;
        let width=uv.x*(1.-.047*axis);
        let zone=pow(abs(width),3.12)+pow(abs(axis),2.61);
        let bed=(1.-smoothstep(.831,1.031,zone))*smoothstep(.056,.364,n.y);
        let edge=1.-smoothstep(.019,.043,d);
        let root=smoothstep(.109,.157,d);
        let warm=mix(vec3f(.393,.162,.113),vec3f(.587,.363,.221),edge+.317*root);
        a=mix(a,warm,bed);
        r=mix(r,.347,bed);
    }
}
if(tag==843.){
    let x=2.*uv.x-1.;
    let t=uv.y;
    let fibre=tex(vec2f(uv.x*2.41,.039*t)+.079);
    let grain=tex(uv*.37);
    let channel=sin(164.*x+.617*t+2.7*fibre.r);
    let wear=.971+.093*(fibre.r-.5)+.094*(grain.g-.5)+.024*channel;
    let edge=smoothstep(.73,.996,abs(x));
    let moon=1.-smoothstep(.07,.17,t+.166*x*x+.016*grain.b);
    let border=.934+.031*x*x+.016*(grain.b-.5);
    let free=smoothstep(border-.017,border+.013,t);
    let root=exp(-s2(t*29.));
    let bed=mix(vec3f(.377,.154,.139),vec3f(.481,.247,.179),.31+.616*grain.g);
    let pale=vec3f(.581,.397,.291);
    let rim=vec3f(.491,.211,.157);
    let bright=mix(bed,pale,.347*moon+.674*free);
    a=mix(bright,rim,.327*edge)*wear*(1.-.227*root-.13*edge);
    r=.314+.113*grain.r+.074*edge;
    if(prm.x>.5){
        a=select(rim*.73,pale,prm.x>1.5);
        r=.443;
    }else{
        let forward=dpdy(p)*dpdx(uv.x)-dpdx(p)*dpdy(uv.x);
        let tangent=forward*inverseSqrt(max(1.e-20,dot(forward,forward)));
        let bitangent=cross(tangent,n);
        let light=normalize(vec3f(-4.33,2.967,-3.318)-p);
        let halfAngle=normalize(v+light);
        let film=exp(-s2(dot(tangent,halfAngle)*10.)-s2(dot(bitangent,halfAngle)*3.47));
        let sheen=.217*film*(.413+.547*fibre.b);
        radiance+=vec3f(1.,.773,.551)*(sheen+.047*free);
        n=writerBump(n,p,.000031*channel+.00006*fibre.g);
    }
    radiance+=a*vec3f(.114,.071,.047);
}
if(tag==844.){
    let t=prm.x;
    let st=q.xy+q.z*vec2f(.31,.41);
    let wear=tex(2.768*st);
    let grain=tex(14.71*st);
    if(t<.5){
        let x=abs(q.x);
        let rise=smoothstep(.029,.073,q.y);
        let slit=1.-smoothstep(.00114,.00237,x);
        let vent=length(vec2f(x,q.y-.124));
        let ring=exp(-s2((vent-.0121)*923.));
        let groove=exp(-s2((uv.x-.851)*43.7))+.67*exp(-s2((uv.x-.764)*63.7));
        let scribe=exp(-s2((x-.0137-.637*abs(q.y-.123))*911.));
        let line=sat(ring+rise*(.697*groove+.943*scribe));
        let face=mix(vec3f(.739,.429,.117),vec3f(.876,.713,.416),uv.x);
        let patina=vec3f(.114,.038,.007);
        let tip=1.-smoothstep(.007,.036,q.y);
        a=mix(face,patina,line)*(.86+.239*wear.r);
        let ink=sat(slit*(1.-smoothstep(.119,.133,q.y))+.843*tip);
        a=mix(a,vec3f(.013,.009,.011),ink);
        n=writerBump(n,p,-.00056*line+.000093*(grain.r-.5));
        r=.183+.137*line+.073*wear.b;
        radiance+=a*(.18+.31*pow(1.-sat(dot(v,n)),3.));
    }else if(t==2.){
        let radial=atan2(q.z,q.x);
        let wood=sin(47.*radial+6.57*wear.b+14.*q.y);
        a*=.917+.117*wood+.327*(grain.b-.5);
        n=normalize(n+(grain.rbg-.5)*.043);
        r=.231+.071*wear.g;
    }else{
        let patina=smoothstep(.536,.893,wear.g);
        a*=.873-.27*patina+.193*grain.b;
        n=normalize(n+(grain.bgr-.5)*.076);
        r+=.113*patina;
    }
}
