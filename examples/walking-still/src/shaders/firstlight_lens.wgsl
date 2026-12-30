// The road fires and the setting star share the amber of the first valley.
// High scuds sweep past the star, separate from the inversion below.
fn processionSky(rd:vec3f,t:f32)->vec3f{
    let light=normalize(vec3f(1.,.073,-.16));
    let y=max(rd.y,.0);
    let r=length(rd-light);
    let rim=exp(-6.3*y);
    let near=exp(-3.43*r);
    let amber=vec3f(1.,.447,.127);
    var sky=mix(vec3f(.021,.071,.253),vec3f(.517,.429,.452),rim);
    sky+=vec3f(1.09,.361,.094)*rim*(.342+1.93*near);
    let drift=rd*(.113/(.061+y))+vec3f(.214,.617,.453);
    let wisps=vapour(drift*vec3f(.33,.56,.47));
    let plume=vapour(drift*vec3f(1.19,1.46,1.04)+wisps.rgb*.086);
    let field=.66*wisps.g+.317*wisps.a+.31*plume.r+.17*plume.b;
    let clouds=smoothstep(.689,.917,field)*smoothstep(.0,.109,y);
    let ash=vec3f(.097,.154,.31)+vec3f(.429,.217,.087)*rim;
    let edge=smoothstep(.71,.797,field)*(1.-smoothstep(.783,.893,field));
    sky=mix(sky,ash+near*amber*(1.73*rim+.58*edge),clouds*.941);
    let burn=smoothstep(223.17,224.12,t);
    let hot=exp(-s2(4.76*(t-224.119)));
    let sun=vec3f(1.,.724,.316);
    let halo=.43*exp(-4.81*r)+1.2*exp(-11.31*r)+6.61*exp(-28.14*r);
    let star=1.-smoothstep(.0437,.0447,r);
    let radial=exp(-s2(168.*(r-.0442)));
    sky+=(.31+.69*burn+.19*hot)*(amber*(halo+.91*radial)+sun*star*12.61)
         *(1.-.91*clouds);
    return sky;
}

fn ledgeVapour(p:vec3f)->f32{
    let front=vapour(p*vec3f(.00231,.00312,.00131)+vec3f(.25,.33,.31));
    let cut=vapour(p*vec3f(.00714,.00912,.00471)+front.bga*.111);
    let swell=19.*(front.r-.527)+14.*(front.g-.447)+6.*(cut.a-.5)+3.*(cut.b-.5);
    let leading=8.*exp(-s2(.0192*(p.x-111.)));
    return -38.6+leading+swell-p.y;
}
// BODY
if c.fx.w==46. {
    let light=normalize(vec3f(1.,.073,-.16));
    let strength=smoothstep(223.19,224.126,c.eye.w);
    if d>=.99999995 {
        let east=smoothstep(.287,.733,ray.x);
        col=mix(col,processionSky(ray,c.eye.w),east);
    }
    let lower=ray.y<-.01 && dist>39. && ray.x>.087;
    if lower {
        let start=-(c.eye.y+18.)/ray.y;
        let stop=min(dist,-(c.eye.y+53.)/ray.y);
        let width=(stop-start)/14.;
        if stop>start {
            let origin=c.eye.xyz+vec3f(c.aux[1].y,.0,.0);
            let sheen=pow(max(.0,dot(ray,light)),8.);
            var vap=ZERO;
            var trans=1.;
            for(var i=0;i<14;i++){
                let p=origin+ray*(start+(f32(i)+rand)*width);
                let deck=ledgeVapour(p);
                if deck>-.717 {
                    let density=smoothstep(-.717,3.8,deck);
                    let a=1.-exp(-(.086+.991*smoothstep(42.,51.,-p.y))*width*density);
                    let shade=exp(-.159*max(.0,ledgeVapour(p+light*6.)));
                    let shine=vec3f(.84,.376,.123)*(.17+.37*sheen)*shade*strength;
                    let shadow=mix(vec3f(.296,.21,.291),vec3f(.193,.258,.401),strength);
                    let bank=shadow+shine+vec3f(.096,.126,.137)*shade;
                    vap+=trans*a*bank;
                    trans*=1.-a;
                    if trans<.018 {break;}
                }
            }
            col=vap+trans*col;
        }
    }
    // The high lake feeds a veil of sunlit drizzle. It is carried out
    // above the valley in the pause before she takes the lead. Intersect
    // one band of airborne spray, always in front of the same mountains.
    let haze=1.-smoothstep(216.87,223.78,c.eye.w);
    if haze>.001 && ray.x>.09 && dist>12. {
        let start=vec3f(c.eye.x+c.aux[1].y,c.eye.y,c.eye.z);
        let sampleAt=(13.1-start.x)/max(.1,ray.x);
        let q=start+ray*sampleAt;
        let drift=(c.eye.w-215.5);
        let mist=vapour(vec3f(.014*q.x,.047*q.y+.023*drift,.026*q.z-.027*drift));
        let curl=vapour(.085*q+.123*mist.rgb-vec3f(.0,-.051,.071)*drift);
        let back=start+ray*(sampleAt*1.63);
        let scud=vapour(.033*back+.061*curl.gbr+vec3f(.0,.017,-.029)*drift);
        let distance=smoothstep(.71*sampleAt,1.81*sampleAt,dist);
        let veil=.51*mist.g+.21*curl.b+.28*scud.r;
        let lo=1.986+4.57*(veil-.44);
        let depth=(1.-smoothstep(lo-2.15,lo+2.123,q.y))*(.674+.321*veil);
        let gloss=pow(sat(dot(light,ray)),14.);
        let sky=vec3f(.29,.187,.251)+vec3f(.461,.284,.19)*gloss;
        let brightness=.706+.271*mist.r+.089*curl.g+.133*scud.b;
        let weight=distance*haze*smoothstep(.12,.62,ray.x);
        col=mix(col,sky*brightness,weight*sat(depth));
    }
}
