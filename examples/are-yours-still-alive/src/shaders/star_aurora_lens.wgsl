// Polaris and the foreground curtains, shared by the sea and the glass.
fn tideNoise(uv:vec2f,lod:f32) -> vec3f {
    return textureSampleLevel(field,smoothRep,uv,lod).rgb-.5;
}

fn tideStars(ray:vec3f)->vec3f{
    var glow=ZERO;
    let fwd=dot(ray,vec3f(.0,.6,.8));
    let u=vec2f(ray.x,.8*ray.y-.6*ray.z)*2./max(.271,1.+fwd);
    for(var k=0;k<3;k++){
        let f=f32(k);
        let coord=u*(74.+f*82.4)+f*.367;
        let b=floor(coord);
        let seed=h2(b+17.6);
        if(seed>.961){
            let h=h2(b-3.13);
            let d=fract(coord)-(.19+.62*vec2f(h,h2(b+9.22)));
            let z=dot(d,d)*s2(74./(74.+f*82.4));
            let w=(.57+.47*h)*max(.032,21./c.lens.x);
            let v=exp2(-z/(w*w))+.024*exp2(-z/(15.*w*w));
            glow+=v*mix(vec3f(.57,.72,1.),vec3f(1.,.836,.63),h*h)*s2((seed-.941)*17.)*.871;
        }
    }
    return glow;
}

// The galactic equator is fixed to the stars. A broad unresolved halo shines
// through the molecular clouds and resolves into sharp stars at the edges.
fn tideDust(rd:vec3f)->vec3f{
    let pole=normalize(vec3f(.571,-.491,.537));
    let offset=dot(rd,pole);
    let tangent=normalize(cross(pole,vec3f(.0,1.,.0)));
    let bearing=atan2(dot(rd,tangent),dot(rd,cross(tangent,pole)));
    let st=vec2f(bearing*.871,offset);
    let fil=tideNoise(st*vec2f(.231,.413),1.31);
    let cloud=tideNoise(st*vec2f(.671,1.117)+.041*fil.gb,1.31);
    let knot=tideNoise(st*vec2f(2.31,3.717)+.117*cloud.rb,1.27);
    let grain=tideNoise(st*vec2f(5.41,8.793)+.117*knot.rb,1.17);
    let density=.531*fil.b+.261*fil.r+.247*cloud.g+.213*knot.b+.147*grain.g;
    let core=offset+.093*fil.b+.041*cloud.b+.014*knot.r+.009*grain.g;
    let shell=exp2(-s2(core/.174));
    let obscured=exp2(-s2(core/.056));
    let bank=smoothstep(-.217,.341,density+.113);
    let paint=mix(vec3f(.397,.537,.873),vec3f(.917,.617,.491),smoothstep(.0,.317,fil.g+.641*cloud.b));
    let cloudLight=.094*shell*bank*(1.-.871*obscured);
    let haze=vec3f(.007,.011,.036)*exp2(-s2(offset/.371));
    return paint*cloudLight+haze;
}

// A family of folded sheets. Magnetic inclination puts the vanishing point
// above the frame. The bright green lower edge, higher violet fringe and thin
// shafts all share a single field coordinate even during the upward tilt.
fn tideCurtain(st:vec2f,t:f32,j:i32)->vec3f{
    let f=f32(j);
    let field=(st.x+.049*st.y)/(1.-.196*st.y)+.261;
    let u=field+.147*f+.017*sin(t*.71+.31*f);
    let slow=tideNoise(vec2f(.119*u+.0061*t,.361*f+.00371*t),1.61);
    let folds=tideNoise(vec2f(.417*u-.0073*t,.173*f+.0047*t),1.23);
    let knot=tideNoise(vec2f(.877*u-.011*t,.67*f+.0047*t),1.43);
    let flow=.231*slow.r+.077*folds.b+.019*knot.g;
    let base=vec3f(.331,.621,1.173)[j];
    let slope=vec3f(.193,-.243,-.137)[j];
    let phase=vec3f(.317,-.441,.531)[j]*t+.513*f;
    let swing=vec3f(.123,.127,.096)[j]*sin((4.641+.743*f)*u+phase);
    let bend=vec3f(.037,.053,.027)[j]*sin((8.317+f*2.761)*u-phase+.371*f);
    let ripple=.0137*cos((27.17+f*3.37)*u-.733*t+3.41*slow.b);
    let line=base+slope*field+swing+bend+ripple+flow;
    let size=vec3f(.213,.231,.341)[j]*(1.+.73*slow.b+.336*folds.g);
    let altitude=(st.y-line)/size;
    if(altitude<-.49 || altitude>4.1){return ZERO;}
    let glint=tideNoise(vec2f(2.316*u+.047*t,.67*f+.011*t+.00317*altitude),.817);
    let blade=tideNoise(vec2f(4.713*u-.034*t,.91*f+.011*t-.0037*altitude),1.17);
    let rays=sat(.451+.597*folds.r+.673*knot.g+.419*glint.g+.23*blade.r);
    let gap=smoothstep(-.241,.291,.71*slow.g+.296*folds.b);
    let pale=.31+.247*gap+.113*folds.b+.131*glint.g;
    let spray=pow(rays,1.47);
    let edge=smoothstep(-.181,.037,altitude);
    let fringe=exp2(-s2((altitude+.056)/.106));
    let oxygen=exp2(-max(.0,altitude)*2.917);
    let upper=exp2(-max(.0,altitude)*1.473)*smoothstep(.031,.37,altitude);
    let scarlet=smoothstep(.563,1.673,altitude);
    let tail=1.-smoothstep(2.71,4.1,altitude);
    let sour=vec3f(.197,1.137,.681);
    let jade=vec3f(.041,.827,.527);
    let top=mix(vec3f(.011,.371,.483),vec3f(.461,.086,.371),scarlet);
    let narrow=sour*fringe*.17+edge*jade*oxygen;
    let broad=top*upper*tail;
    let haze=exp2(-s2((altitude-.17)/.447));
    let light=narrow*(.574+.613*spray)+broad*(.117+1.26*spray)+.113*haze*jade;
    let fade=vec3f(.317,.627,.217)[j];
    let gaps=vec3f(1.,.93,1.-exp2(-s2((field+.061)/.391)))[j];
    return max(.013,pale)*fade*gaps*light;
}

fn tideAurora(rd:vec3f)->vec3f{
    let t=c.eye.w-55.71;
    let sky=vec3f(.0023,.0071,.0273);
    let h=exp2(-max(.0,rd.y)*7.63);
    let st=vec2f(rd.x,rd.y-.061*rd.z)/(.46+.49*rd.z);
    let alpha=smoothstep(-.017,.317,rd.y);
    var out=mix(sky,vec3f(.063,.107,.194),h);
    let dust=tideDust(rd);
    out+=alpha*dust;
    out+=tideStars(rd)*(.914+11.7*dust.g);
    var emission=ZERO;
    for(var j=0;j<3;j++){
        emission+=tideCurtain(st,t,j);
    }
    out+=alpha*emission;
    let pole=c.aux[5].xyz;
    let d=length(rd-pole);
    let star=vec3f(1.,.839,.586);
    let pulse=smoothstep(56.41,57.23,c.eye.w);
    let bloom=exp(-d*149.)+.018*exp(-d*34.);
    let flareAxis=normalize(cross(pole,vec3f(.0,1.,.0)));
    let q=vec2f(dot(rd,flareAxis),dot(rd,cross(pole,flareAxis)));
    let rays=exp2(-s2(min(abs(q.x),abs(q.y))/.00061))*exp(-d*(81.-21.*pulse));
    let fire=exp2(-s2(d/(.00149+.00023*pulse)));
    out+=star*(21.*fire+.84*rays+.16*bloom)*(1.+pulse*.713);
    return out;
}

// BODY
