// The shadowed cloud deck below the aircraft is in the same moving frame
// as its bracing. A second scattering lobe catches the low sun on the ridges.
fn craftBank(p: vec3f) -> f32 {
    let a=vapour(p*.00191);
    let b=vapour(p*.00521+.11*a.gbr);
    let d=vapour(p*.016+.15*b.brg);
    return p.y+64.-((a.r-.47)*101.+(b.r-.51)*38.+(d.g-.38)*13.);
}
fn craftClouds(rd: vec3f,rand:f32,background:vec3f,limit:f32)->vec3f{
    let t=c.aux[1].xy;
    let eye=c.eye.xyz+vec3f(t,17.4+.137*t.x).xzy+vec3f(197.,-16.,-83.);
    let solar=dot(rd,c.sun.xyz);
    var sky=mix(vec3f(.022,.069,.112),background*.78,smoothstep(-.1,.24,rd.y));
    let low=vec3f(.137,.209,.286)+vec3f(1.,.51,.19)*.79*pow(sat(solar),7.);
    sky=mix(sky,low,.77*exp(-abs(rd.y)*15.));
    sky+=c.key.rgb*(.039*exp(-9.*(1.-solar))+.052*exp(-40.*(1.-solar)));
    if(limit<3291.){sky=background+low*(.142+pow(sat(solar),19.)*.334)*smoothstep(41.,641.,limit);}
    if(rd.y>.081){return sky;}
    let far=min(limit,min(811.,145./max(.031,-rd.y)));
    let stepLen=far/52.;
    var sum=ZERO;
    var trans=1.;
    let rim=pow(sat(solar),12.);
    for(var i=0;i<52;i++){
        let ds=stepLen*(f32(i)+rand);
        let x=eye+rd*ds;
        let h=craftBank(x);
        if(h<4.){
            let hit=1.-exp(-.15*stepLen*(1.-smoothstep(-9.,4.,h)));
            let obstruction=craftBank(x+c.sun.xyz*19.);
            let sun=smoothstep(-9.,17.,obstruction)*.72+.28*smoothstep(-3.,29.,craftBank(x+c.sun.xyz*51.));
            var color=mix(vec3f(.035,.078,.121),vec3f(.19,.265,.321),smoothstep(-21.,4.,h));
            color+=c.key.rgb*(.073+.246*rim)*sun;
            sum+=hit*trans*mix(color,low,1.-exp(-ds*.00237));
            trans*=1.-hit;
        }
        if(trans<.011){break;}
    }
    return sum+trans*sky;
}
// BODY
if(c.fx.w==801.&&dist>69.){
    col=craftClouds(ray,rand,col,dist);
}
if(c.fx.w==803. && d>=.99999995) {
    // Look down the Earth atlas' local nadir from our stage, with its proper axis.
    let center=normalize(c.aux[1].xyz);
    let right=normalize(cross(center,vec3f(0.,1.,0.)));
    let up=cross(right,center);
    let look=vec3f(dot(ray,right),-dot(ray,center),dot(ray,up));
    col=select(vec3f(.00023,.00037,.00071),terraSight(ZERO,look,rand),look.y<-.9972);
    let st=length(look.xz);
    let phase=smoothstep(-.046,.048,-look.x-.031*look.y);
    let haze=exp(-abs(st-.051791)*176.);
    col+=vec3f(.061,.227,.681)*haze*phase*.271;
    col+=vec3f(.0167,.0417,.0913)*exp(-st*13.4)*phase*.591;
}
