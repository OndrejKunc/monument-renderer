// Turned brass, nickel, steel. Circumferential lines stay on the face even when
// the spindle is rotating. Pale enamel gets a separate, much smaller crackle.
fn honing(st:vec3f)->vec3f{
    let rad=length(st.xz);
    let angle=atan2(st.z,st.x);
    let tool=tex(vec2f(rad*57.17,angle*.127));
    let hair=tex(vec2f(st.y*13.1,angle*2.42));
    let grooves=(.34+.42*hair.r)*cos(TAU*(rad*246.31+.051*hair.g));
    return vec3f(.5*(tool.x+hair.x)-.5,.5*(hair.b+tool.b)-.5,grooves);
}
// BODY
if(tag==240.||tag==242.||tag==243.){
    let st=spatial;
    let honed=tag==240.;
    let castIron=tag==243.;
    let amplitude=select(select(.63,.139,honed),1.11,castIron);
    let pitsA=survey(st*3.834,normalize(s.n),basis,6);
    let pitsB=survey(st*12.761,normalize(s.n),basis,4);
    let hatch=honing(st);
    let localPoint=st.xy+vec2f(.274,.481)*st.z;
    let sheen=tex(localPoint*7.713);
    let chips=smoothstep(.601,.783,sheen.r*.59+.33*pitsA.z+detail.b*.417);
    let dirt=tex(localPoint*.841);
    let tint=clamp(2.83*pitsA.z+1.123*pitsB.z+.56*(sheen.g-.5),-.489,1.017);
    let rubbed=dot(hatch,vec3f(.341,.146,.041));
    let cut=clamp(.318+.612*sheen.r+chips*.29,.171,1.);
    let height=select(pitsA.d*.327+pitsB.d*.271,(pitsA.d*.71+pitsB.d*.33),castIron);
    n=normalize(n+amplitude*height+vec3f(sheen.grb-.5)*select(.117,.035,honed));
    let edgeHue=max(.264,1.+rubbed+tint*amplitude+.21*(dirt.b-.5));
    a*=edgeHue;
    let verdigris=smoothstep(.64,.817,dirt.r*.818+sheen.b*.234+pitsA.z*.174);
    let oxideTone=select(vec3f(.116,.051,.016),vec3f(.031,.127,.106),a.r>a.b*2.34);
    a=mix(a,oxideTone*(.41+sheen.r),verdigris*.78*amplitude);
    r=clamp(r+rubbed*.806+amplitude*(.33*pitsB.g+.36*pitsA.g+.166*chips+.18*(dirt.b-.5)),.107,.855);
    if(tag==242. && prm.x>.5){
        let fineCondensation=droplet(st,normalize(s.n),113.,.737);
        let largeDrop=droplet(st+.89,normalize(s.n),47.,.862);
        let dew=max(largeDrop.w,fineCondensation.w);
        n=normalize(n+(largeDrop.xyz+fineCondensation.xyz)*.834);
        a*=1.-dew*.341;
        r=mix(r,.091,dew);
    }
}
if(tag==241.){
    let st=p.xy;
    let grain=tex(st*4.371);
    let fleck=tex(st*1.336);
    let age=tex(st*.631+.513);
    let hair=tex(st*.371+.019*fleck.rb);
    let faded=.21+.743*smoothstep(.391,.546,length(st)+.041*(fleck.r-.5));
    let craze=1.-smoothstep(.00037,.009,hair.a+.017*(grain.r-.5));
    let dots=smoothstep(.731,.914,grain.r*.633+fleck.g*.456);
    let brown=vec3f(.15,.077,.039);
    let surfaceWear=faded*(.083+2.01*dots+.337*craze+.309*smoothstep(.447,.689,age.g));
    a=mix(a,brown,clamp(surfaceWear,.0,.785));
    n=normalize(n+vec3f(grain.rb-.5,.0)*.023);
    ao*=.287+.713*(1.-smoothstep(.486,.536,length(st)));
    ao*=.66+.34*smoothstep(.052,.109,length(st));
    r=.464+.081*grain.g;
}
if(tag==244.){
    let st=p*4.426+mo.xyz;
    let ash=tex(st.xy+vec2f(.643,-.292)*st.z);
    let seam=tex(st.xz*.327+st.y*.171+ash.rb*.006);
    let pitted=survey(spatial*6.811,normalize(s.n),basis,12);
    let fissure=1.-smoothstep(.007,.046,seam.a+.057*pitted.z-(ash.g-.51)*.036);
    let hot=.51*ash.r+.641*seam.r+.31*mo.z+.17*pitted.z+.161*prm.x;
    let glow=pow(smoothstep(.639,1.134,hot),3.)*(.16+.84*mo.x);
    let pulse=.837+.154*sin(dot(p,vec3f(32.,14.1,-.971))+c.eye.w*24.);
    let bank=exp(-max(.0,p.y+.22)*3.);
    let base=(.186+fissure*.731)*max(.0,hot-.291);
    n=normalize(n+pitted.d*.719);
    a*=max(.047,.683+1.71*pitted.z+.413*(ash.g-.5));
    emission=.0;
    radiance+=vec3f(8.61,.62,.017)*base*base*bank*pulse+vec3f(11.71,2.5,.137)*glow*bank*pulse;
}
