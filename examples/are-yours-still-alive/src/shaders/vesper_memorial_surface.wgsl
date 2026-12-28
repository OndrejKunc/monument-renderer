// Lit by the open sky, its reflected strip in the west and a single
// little flame. Flame position and exposure are evaluated at the same
// sub-frame as the geometry and the lens.
fn votive(s:Surf,n0:vec3f,v:vec3f,colour:vec3f,rough0:f32)->Buffers {
    let ob=things[s.id];
    let tag=ob.detail.w;
    let p=s.p;
    let sec=c.aux[4].w;
    let life=c.aux[4].y;
    let centre=c.aux[5].xyz+vec3f(.005,.037,.0);
    let lamp=vec3f(1.,.361,.076)*life;
    let to=centre-p;
    let r2=dot(to,to);
    let L=to*inverseSqrt(.000001+r2);
    let age=veil(p*.467+.371);
    let wash=veil(p*vec3f(.69,.091,.87)+.791);
    let bark=veil(p*vec3f(2.81,.241,1.971)+wash.rgb*.063);
    let pits=stoneSample(p*.579+.046*age.z,n0,5);
    let sand=stoneSample(p*4.169-.043*bark.y,n0,4);
    let grain=stoneSample(p*16.617,n0,3);
    var n=n0;
    var a=colour;
    var rough=rough0;
    var occlusion=1.;
    let resting=1.-smoothstep(.15,.31,abs(p.z-.391)+.261*abs(p.x));
    let lightPath=lampVisibility(0,p+n0*.00027);
    let touch=lampVisibility(1,p+n0*.00037);
    let groundOcclusion=smoothstep(.15,.191,p.y)*(1.-smoothstep(.199,.217,p.y))*resting;
    var luminous=ZERO;
    let height=sat((p.y+.031)*6.7);
    let weather=smoothstep(.417,.761,.47*age.x+.31*wash.g+.22*bark.z-.141*height);
    let stone=tag==601.;
    let hardware=tag==602. || tag==603.;
    if stone || tag==607. || tag==613. {
        let vein=sin(27.*p.y+9.*p.x+5.73*p.z+age.x*16.+.614*sand.tint);
        let marble=1.-smoothstep(.0,.071,abs(vein));
        let broken=1.-smoothstep(-.23,-.09,pits.tint+.29*sand.tint);
        let thin=smoothstep(.23,.477,pits.tint+.39*sand.tint);
        let fine=.783+.311*age.z+.197*bark.x+.39*pits.tint+.217*sand.tint+.221*grain.tint;
        let patina=vec3f(.103,.087,.033)*(1.+.68*grain.tint+.473*bark.x);
        let mineral=mix(a*max(.24,fine),a*vec3f(.563,.527,.511),sat(.51*broken+.31*marble*age.r));
        a=mix(mineral,patina,weather*.51)+thin*.057;
        let grind=.079+.119*broken+.087*weather;
        let polished=step(.181,p.y)*step(.17,p.z)*step(abs(p.x),.961)*step(p.y,.209);
        n=normalize(n0+(.91-.64*polished)*(grind*pits.slope+.217*sand.slope+.17*grain.slope));
        rough=clamp(rough+.179*pits.gloss+.141*grain.gloss-.31*polished,.137,.891);
        occlusion=(1.-.216*broken)*(.331+.669*height);
        let damp=smoothstep(.713,.879,age.z*.63+.41*bark.x);
        occlusion*=1.-.47*damp;
        occlusion*=1.-.531*smoothstep(.611,.711,abs(p.z)+max(0.,abs(p.x)-.879)*7.);
        if abs(p.x)>.99 {occlusion*=.893;}
        if tag==607. {
            a*=vec3f(.513,.539,.541);
            occlusion=.477;
        }
    }
    if hardware || tag==604. {
        let relic=select(.079,1.,tag==602.);
        let worn=smoothstep(.461,.691,age.g*.279+bark.z*.511+.131*wash.g+.39*pits.tint+.167*grain.gloss);
        a=mix(a*(.91+.241*age.r+.177*grain.tint),vec3f(.047,.079,.063),.91*relic*worn);
        n=normalize(n0+(.033+.097*relic)*sand.slope+.121*relic*grain.slope);
        rough=clamp(rough+.137*relic*worn+.057*sand.gloss,.131,.836);
        if tag==604. {
            let taper=sat(dot(n,v));
            luminous=vec3f(.001,.033,.021)*(.31+.69*taper)*(.54+age.y);
        }
    }
    let incidence=abs(dot(n,v));
    let edge=s2(1.-incidence);
    if tag==605. {
        let t=s.uv.y;
        let f=s.uv.x+.012*cos(4.31*t+.47*ob.motion.z);
        let micro=etch(s.uv*vec2f(3.47,.691),1.);
        let ridge=sin(211.71*f+micro.b*2.7+ob.motion.x);
        let silt=sat(.41+.17*ridge+.56*micro.r-.26*age.x);
        let streaks=smoothstep(.63,.937,silt);
        let bruise=smoothstep(.681,1.,t+.087*micro.g);
        let dye=mix(vec3f(.091,.0017,.003),vec3f(.931,.017,.031),sat(t*1.11));
        a=dye*(.396+.317*silt+.087*streaks);
        a=mix(a,vec3f(.311,.017,.013)*(.577+micro.g),bruise*.63);
        n=normalize(n+.063*grain.slope);
        occlusion=.237+.763*sat(s.ao);
        let transmission=pow(sat(dot(-L,n)),1.63);
        luminous=a*(lamp*(.061+.641*transmission+.143*edge)+.034+.093*edge)*occlusion;
        luminous+=smoothstep(.821,1.,t)*vec3f(.073,.001,.006)*(.377+.617*edge);
    }
    if tag==606. {a*=.59+.47*age.r+.091*sand.tint;}
    if tag==608. {
        a*=.47+.511*bark.z;
        occlusion=.271+.729*smoothstep(-.07,.197,p.y);
        luminous=vec3f(.019,.017,.014)*occlusion;
    }
    if tag==609. {
        luminous=vec3f(2.49,.119,.03)*exp(-max(.0,sec-c.aux[4].z)*4.37);
    }
    if tag==610. {
        let f=sat((p.y-centre.y+.037)/.103);
        let heart=pow(incidence,.63)*smoothstep(.021,.291,f);
        let tip=vec3f(7.87,1.743,.173);
        let plume=mix(tip,vec3f(18.,12.93,5.67),heart);
        let base=vec3f(.61,.911,2.77);
        let heat=mix(base,plume,smoothstep(.0,.23,f));
        return Buffers(vec4f(heat*life,1.),vec4f(.5*n+.5,.8));
    }
    if tag==611. {
        let g=smoothstep(.0,.113,p.y-centre.y+.147);
        luminous=lamp*(.061+.73*g+.389*edge)*(1.-smoothstep(.19,.57,r2));
        a*=1.+.23*grain.tint;
        n=normalize(n+.073*grain.slope);
    }
    if tag==614. {
        let q=ob.m[3].xz;
        let key=rnd(floor(1.71*q));
        let onset=97.969-.169*(.5+.5*cos(dot(q,vec2f(17.231,31.71))))-.321*sat((-q.y-1.)*.071)-.0061*abs(q.x);
        let burn=1.-smoothstep(onset-.061,onset,sec);
        luminous=vec3f(6.7,2.47,.331)*burn*(.73+.16*sin(sec*18.+71.*key.z));
        return Buffers(vec4f(luminous,1.),vec4f(.5*n+.5,.841));
    }
    let albedo=a*(1.-ob.pigment.w);
    let F=mix(vec3f(.039),a,ob.pigment.w);
    let m=s2(s2(rough));
    let sky=sat(.41+.61*n.y);
    let ambient=mix(vec3f(.017,.021,.027),vec3f(.116,.191,.266),sky);
    let back=vec3f(.249,.371,.541);
    let reflected=reflect(-v,n);
    let exterior=streetProbe(reflected,clamp(2.+8.*rough,1.,9.),2);
    let band=exp(-s2(6.31*(reflected.y-.17)));
    let warm=vec3f(.897,.476,.147);
    let env=F+(max(vec3f(1.-rough),F)-F)*p5(1.-incidence);
    var lux=albedo*ambient+env*(.293*exterior+.471*back*sky+.811*band*mix(back,warm,.271*life));
    let lit=occulted(p,n0);
    let sun=brdf(c.sun.xyz,v,n,F,m+.0017,albedo);
    lux+=lit*c.key.xyz*sun;
    let soft=normalize(vec3f(.477,.717,.811));
    lux+=brdf(soft,v,n,F,m+.031,albedo)*vec3f(.171,.313,.541);
    if hardware {
        let free=select(.571,1.831,tag==603.);
        lux+=free*(vec3f(1.,.711,.391)*brdf(normalize(vec3f(-.61,.71,.46)),v,n,F,m+.029,albedo)+.101*a);
    }
    let wattage=.128+.047*life;
    let penumbra=.00171/(.011+r2);
    let local=brdf(L,v,n,F,m+penumbra,albedo);
    lux+=local*lamp*wattage/(.013+r2)*mix(1.,.049+.951*lightPath,resting);
    if stone {occlusion*=1.-.84*groundOcclusion*(1.-touch);}
    if tag==605. || tag==606. {occlusion*=.371+.629*touch;}
    if tag==605. {lux*=.713;}
    return Buffers(vec4f(lux*occlusion+luminous,1.),vec4f(.5*n+.5,rough));
}

// BODY
// This stage is invoked by the main Vesper pass for scene 405.
