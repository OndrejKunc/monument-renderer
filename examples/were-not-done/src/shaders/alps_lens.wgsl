// An inversion below the flight path. A separate light march towards the
// sun sculpts the rising sides; the range test keeps the plumes in front
// of their actual terrain samples and behind nearer portions of the peak.
fn alpsInversion(p:vec3f)->f32{
    let st=p*.000067+vec3f(.041,.183,.072);
    let coarse=vapour(st);
    let loft=vapour(st*3.149+coarse.gbr*.039);
    let band=(p.y+1920.)/1203.;
    let billow=.583*coarse.r+.116*coarse.b+.226*loft.g+.075*loft.r;
    let shape=billow-.337-.306*band*band+(c.aux[4].x-.441)*.32;
    return sat(shape*4.83)*(1.-smoothstep(.648,1.,abs(band)));
}
fn alpsClouds(ro:vec3f,rd:vec3f,lim:f32,rand:f32,sky:vec3f)->vec3f{
    let cut=intersectBox(ro,rd,vec3f(-34300.,-3123.,-34300.),vec3f(34300.,-717.,34300.),lim);
    if(cut.x>=cut.y||c.aux[4].x<=0.){return sky;}
    let sun=c.sun.xyz;
    let mu=dot(sun,rd);
    let forward=exp2((mu-1.)*7.);
    let flare=exp2((mu-1.)*47.);
    let advect=vec3f(18.,-.61,-6.8)*(c.eye.w-28.);
    let stepLen=(cut.y-cut.x)/32.;
    var t=1.;
    var sum=ZERO;
    for(var i=0;i<32;i++){
        let range=cut.x+stepLen*(f32(i)+rand);
        let p=ro+rd*range+advect;
        let f=alpsInversion(p);
        if(f>.001){
            let tatter=vapour(p*.001173);
            let density=max(.0,f+.337*(tatter.r-.514));
            let opacity=1.-exp(-.00379*density*stepLen);
            let shadow=alpsInversion(p+sun*131.)*.638+alpsInversion(p+sun*512.)*1.17+
                       alpsInversion(p+sun*1297.)*1.91;
            let surface=exp(-1.13*shadow);
            let loft=smoothstep(-2749.,-640.,p.y);
            let ambient=vec3f(.186,.287,.467)*(.573+.747*loft)*(.971-.411*f);
            let edge=(.116+.143*forward+.28*flare)*surface+.013+.038*forward;
            let thru=vec3f(.317,.433,.649)+c.key.xyz*(.019+.077*forward);
            let col=ambient+c.key.xyz*edge;
            let fog=1.-exp2(-range*.0000931);
            sum+=mix(col,thru,fog)*t*opacity;
            t*=1.-opacity;
        }
        if(t<.021){break;}
    }
    return sum+sky*t;
}
fn alpsBodySpace(dir:vec3f,w:f32)->vec3f{
    let h=vec4f(dir,w);
    return vec3f(dot(c.aux[0],h),dot(c.aux[1],h),dot(c.aux[2],h));
}
fn alpsCondensation(ro:vec3f,rd:vec3f,lim:f32,incoming:vec3f)->vec3f{
    let o=alpsBodySpace(ro,1.);
    let d=alpsBodySpace(rd,.0);
    let v2=dot(d.xy,d.xy);
    let sun=sat(dot(rd,c.sun.xyz));
    var color=incoming;
    for(var i=0;i<2;i++){
        let k=f32(i)*2.-1.;
        let src=vec2f(k*10.43,-2.36);
        let t=dot(src-o.xy,d.xy)/max(.001,v2);
        if(t>0.&&t<lim){
            let p=o+t*d;
            let dist=-p.z;
            if(dist>6.&&dist<429.){
                let field=vapour((ro+t*rd)*vec3f(.0097,.0097,.00241));
                let haze=vapour((ro+t*rd)*.0219+field.rgb*.032);
                let expand=.361+.0179*dist;
                let shift=vec2f(.000029,-.000031)*s2(dist);
                let st=(p.xy-src-shift)/expand+(field.rb-.5)*.711;
                let thick=exp(-1.328*dot(st,st));
                let tap=smoothstep(10.,49.,dist)*(1.-smoothstep(193.,419.,dist));
                let opacity=tap*thick*smoothstep(.051,.834,field.g*.66+haze.r*.34);
                let col=vec3f(.53,.692,.89)+c.key.xyz*(.067+.341*pow(sun,12.));
                color=mix(color,col,.418*opacity);
            }
        }
    }
    return color;
}
fn alpsSky(ro:vec3f,rd:vec3f,lim:f32,rand:f32,background:vec3f)->vec3f{
    let mu=sat(dot(c.sun.xyz,rd));
    var sky=background;
    let gold=pow(mu,7.);
    if(lim>35000.){
        let nearHorizon=exp(-abs(rd.y)*8.1);
        let mist=mix(vec3f(.279,.396,.624),vec3f(1.117,.573,.241),gold);
        sky=mix(sky,mist,.691*nearHorizon);
        let belt=pow(sat(1.-abs(rd.y-.082)*2.381),2.);
        let veil=vapour(vec3f(rd.xz*.715,rd.y*1.64+ro.z*.000025));
        let fibrous=vapour(vec3f(rd.xz*1.732,rd.y*5.061)+veil.grb*.021);
        let veilOpacity=smoothstep(.52,.814,.71*veil.r+.29*fibrous.g)*belt;
        sky+=vec3f(.261,.361,.583)*(.1+.71*gold)*veilOpacity;
        sky+=c.key.xyz*gold*(.011+.067*veilOpacity+.017*belt);
    }
    let valley=alpsClouds(ro,rd,lim,rand,sky);
    let gleam=exp2((mu-1.)*51.)*(1.-exp(-lim*.00043));
    let sunwash=valley+c.key.xyz*.041*gleam;
    return alpsCondensation(ro,rd,lim,sunwash);
}
// Low aerosol in the gorge. Integrate along the camera ray only as far
// as its first intersection with terrain or structure. The bridge shadow
// changes the visible scattering, including underneath both arch ribs.
fn alpsHighland(ro:vec3f,rd:vec3f,lim:f32,rand:f32,source:vec3f)->vec3f{
    if(lim<47.){return source;}
    let cut=intersectBox(ro,rd,vec3f(-819.,-166.,-615.),vec3f(197.,41.,573.),lim);
    if(cut.x>=cut.y){return source;}
    let sun=c.sun.xyz;
    let rise=pow(sat(dot(rd,sun)),7.);
    let stepLen=(cut.y-cut.x)/23.;
    var t=1.;
    var sum=ZERO;
    for(var i=0;i<23;i++){
        let range=cut.x+stepLen*(f32(i)+rand);
        let point=ro+rd*range;
        let st=point*.000917+vec3f(-.0014*c.eye.w,.011,.217);
        let belt=vapour(st);
        let fragment=vapour(st*3.97+.019*belt.gbr);
        let depth=exp(-s2((point.y+97.+31.*(belt.g-.5))/54.));
        let flow=smoothstep(.094,.914,.671*belt.r+.329*fragment.g);
        let valley=exp(-s2((point.z-27.*sin(point.x*.014)-point.x*.121)/161.));
        let dust=depth*valley*(.169+1.414*flow)*smoothstep(27.,131.,range);
        let weight=1.-exp(-.00097*stepLen*dust);
        let key=testShade(point);
        let cold=vec3f(.178,.306,.417);
        let warm=c.key.rgb*(.034+.058*rise);
        let color=cold+key*warm;
        sum+=t*weight*color;
        t*=1.-weight;
    }
    return source*t+sum;
}
// Dust and salt scatter mostly along the low marine inversion. The horizon
// passes continuously from the FFT surface into the bright circumsolar air.
fn alpsBanks(ro:vec3f,rd:vec3f,lim:f32,rand:f32,src:vec3f)->vec3f{
    let facing=sat(dot(rd,c.sun.xyz));
    let power=pow(facing,14.);
    let far=smoothstep(1241.,4873.,lim);
    let tide=rd.y+ro.y*max(abs(rd.x),abs(rd.z))/6700.;
    let absorption=exp(-s2(tide/.053))*far;
    let low=vec3f(.287,.383,.481)+c.key.rgb*vec3f(.067,.061,.061)*(.613+.794*power);
    let air=mix(src,low,absorption);
    let start=184.;
    let reach=min(lim,3611.);
    if(reach<=start||rd.y>.31){return air;}
    let stepLen=(reach-start)/13.;
    var t=1.;
    var sum=ZERO;
    for(var i=0;i<13;i++){
        let range=start+stepLen*(f32(i)+rand);
        let point=ro+rd*range;
        let st=point*vec3f(.00081,.0034,.00081)+vec3f(.0,.0,-.004*c.eye.w);
        let wide=vapour(st);
        let fine=vapour(st*4.43+.036*wide.brg);
        let bank=smoothstep(.327,.851,.674*wide.r+.326*fine.g);
        let depth=exp(-s2((point.y-13.-59.*(wide.r-.39))/43.1));
        let density=.000718*depth*(.241+1.269*bank);
        let weight=1.-exp(-stepLen*density);
        let scatter=low*(.677+.311*wide.g+.197*fine.g);
        sum+=t*weight*scatter;
        t*=1.-weight;
    }
    return air*t+sum;
}
// BODY
 if(c.fx.w==140.){col=alpsSky(c.eye.xyz,ray,dist,rand,col);}

 if(c.fx.w==141.){col=alpsHighland(c.eye.xyz,ray,dist,rand,col);}
 if(c.fx.w==142.){col=alpsBanks(c.eye.xyz,ray,dist,rand,col);}
