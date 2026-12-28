// Ray-space veil between the rows. The last flame is occluded by both
// the holder and the rose. A thin curl of smoke outlasts the light.
fn blueHour(rd:vec3f,far:f32,src:vec3f,jitter:f32)->vec3f{
    let t=c.aux[4].w;
    let age=t-c.aux[4].z;
    let observer=c.eye.xyz;
    let horizon=exp(-abs(rd.y)*6.11);
    let dotSun=sat(dot(rd,normalize(vec3f(-.49,.317,-1.))));
    let rim=pow(dotSun,23.);
    let haze=mix(vec3f(.041,.096,.179),vec3f(.141,.224,.267),horizon);
    let dusk=haze+.361*vec3f(.387,.117,.037)*rim;
    let reach=min(103.,far);
    var amount=0.;
    let bias=vec3f(.0431*t,1.371,-.011*t);
    if reach>2.31{
        for(var i=0;i<9;i++){
            let u=(f32(i)+jitter)/9.;
            let q=observer+rd*(reach*u);
            let f=veil(q*vec3f(.0167,.0417,.0173)+bias);
            let cloud=veil(.0791*q+f.zxy*.091+bias);
            let ground=exp(-max(.0,q.y-.19)*1.11);
            amount+=ground*max(.0,.673*f.r+.327*cloud.g-.317);
        }
    }
    let curtain=smoothstep(3.,21.,reach);
    let veilAmount=clamp(1.-exp(-.026*max(.0,reach-3.)-.039*reach*amount*curtain-.00217*max(.0,far-7.)),.0,.841);
    let bank=veil((observer+rd*min(far,81.))*.00311+bias);
    let glow=dusk*(.194+.151*bank.x+.131*bank.z);
    let stripe=exp(-s2(11.*rd.y)-s2((rd.x+.311)*2.87));
    let western=vec3f(.161,.051,.014)*stripe*(.53+.47*bank.x);
    let sky=vespers(rd,.971)+western;
    var col=mix(src,glow,veilAmount);
    if far>108. {
        let opacity=select(.031+.081*bank.z,.89,far>489.);
        col=mix(col,sky,opacity);
    }
    let dir=c.aux[5].xyz-observer;
    let plane=dot(dir,rd);
    let dx=dir-plane*rd;
    let wickDistance=length(dx);
    let lit=c.aux[4].y;
    if plane>.0 && wickDistance<1.416 && far>plane-.831{
        let w=dir+vec3f(.007,.047,.0);
        let q=w-dot(w,rd)*rd;
        let edge=length(q);
        let pool=exp(-s2(edge*4.77));
        let halo=.061*pool+exp(-edge*28.)*.813;
        let light=vec3f(1.,.317,.059);
        col+=light*lit*halo*smoothstep(-.137,.011,far-plane);
        if age>-.048 {
            // Integrate a rising and widening column of soot above the
            // wick. Back-trace the breeze to the instant of emission.
            let dt=max(.0,age+.027);
            var optical=0.;
            for(var i=0;i<13;i++){
                let s=plane-.483+.633*(f32(i)+jitter)/13.;
                let k=s*rd-dir;
                let y=k.y;
                if y<.001 || y>.97*dt+.023 || s>=far {continue;}
                let w=.014+.061*y;
                let bend=sin(y*14.-dt*5.77+1.07)*y*.271;
                let centre=vec2f(.097*y+.011+bend,.031*y*cos(y*29.31-3.74*dt));
                let eddy=veil(k*2.7+vec3f(.531,-1.91*dt,.073*t));
                let x=k.xz-centre+w*1.031*(eddy.xz-.5);
                let fog=exp(-dot(x,x)/(w*w))*(1.-smoothstep(.66*dt,.96*dt+.007,y));
                optical+=fog*min(1.7,.061/w)*exp(-1.43*y)*(.313+eddy.r);
            }
            let drift=1.-smoothstep(.23,1.11,age);
            col=mix(col,vec3f(.281,.32,.377),sat(.27*optical)*drift*smoothstep(.0,.147,dt));
        }
    }
    return col;
}

// BODY
// This stage is invoked by the main Vesper pass for scene 405.
