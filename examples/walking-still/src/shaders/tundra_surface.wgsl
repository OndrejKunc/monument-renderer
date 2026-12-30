// The absolute joint offset is assigned when the scene has been batched.
// The first few spare motion records also hold the world-space foot pads.
fn tundraGround(p:vec3f,start:u32,count:u32)->f32{
    var shade=0.;
    for(var k=0u;k<count;k++){
        let pad=things[start+k].motion;
        let delta=(p-pad.xyz)/pad.w;
        let d2=dot(delta.xz,delta.xz);
        let rise=abs(delta.y);
        let near=exp2(-7.97*d2-13.31*rise);
        let broad=exp2(-2.87*d2-4.81*rise);
        shade=max(shade,.693*near+.361*broad);
    }
    return max(.27,1.-shade);
}
// Fine fissures where old skin plates meet. Return a tangent slope and
// the narrow depression. The pixel footprint damps these below 3px/cell.
fn tundraFissures(st:vec2f,pixel:f32)->vec3f{
    if(pixel>.41){return vec3f(0.);}
    let tile=floor(st);
    let at=fract(st);
    var a=vec3f(3.);
    var b=a;
    for(var j=-1;j<=1;j++){
        for(var i=-1;i<=1;i++){
            let o=vec2f(f32(i),f32(j));
            let id=tile+o;
            var h=fract(id.xyx*vec3f(.1031,.11369,.13787));
            h+=dot(h,h.yzx+19.19);
            let centre=.091+.818*fract((h.xx+h.yz)*h.zy);
            let d=at-o-centre;
            let rr=dot(d,d);
            if(rr<a.z){b=a;a=vec3f(d,rr);}
            else if(rr<b.z){b=vec3f(d,rr);}
        }
    }
    let direction=a.xy-b.xy;
    let scale=inverseSqrt(.000001+dot(direction,direction));
    let seam=.5*(b.z-a.z)*scale;
    let fade=1.-smoothstep(.083,.41,pixel);
    let crack=fade*(1.-smoothstep(.006,.057+.22*pixel,seam));
    let slope=fade*exp2(-s2((seam-.062)*19.));
    return vec3f(direction*scale*slope,crack);
}
// BODY
 if((tag==410. || tag==411. || tag==420.) && prm.w>.0 && p.z<-.96 && p.z>-11. && p.y<1.){
    let pad=tundraGround(p,u32(prm.z),u32(prm.w));
    ao*=pad;
    a*=.5+.5*pad;
 }
 if(tag>=431. && tag<=438.){
    let cold=prm.x>.5;
    let seed=mo.y;
    let dust=tex(q.xy*.477+q.z*vec2f(-.611,.417)+seed);
    let blot=tex(q.zy*1.831+q.x*.63+.11*dust.rg);
    let warm=mix(c.sky.rgb,c.horizon.rgb,.391);
    let contour=1.-sat(dot(n,v));
    let side=sat(dot(n,sun)*.71+.371);
    let fix=mix(vec3f(.741,.411,.213),vec3f(.911,.874,.814),prm.x);
    if(tag==431. || tag==433. || tag==434. || tag==435.){
        // Wrinkles follow the scapula and form oblique bands across the
        // shins. Higher frequency hide stays attached to the bind surface.
        let granular=survey(q*1.917,n,basis,10);
        let cells=survey(q*5.24+vec3f(.176,.713,-.341),n,basis,1);
        let st=vec2f(q.x+q.z*.287,q.y-.071*q.z);
        let limb=tag==435. || (tag==431. && q.y<1.46);
        let trunk=tag==434.;
        let ear=tag==433.;
        let shoulder=exp(-s2((q.x-.731)/.591));
        let crease=tex(st*vec2f(.657,1.31)+.046*blot.rg);
        let wave=5.1*crease.g+2.76*blot.b+1.63*cells.g+1.37*fine.g;
        let eye=vec2f(.91,1.193)*(q.xy-vec2f(2.181,2.627));
        let orbit=exp2(-s2(length(eye)*5.14));
        let pixel=max(length(dpdx(q)),length(dpdy(q)));
        let plates=vec2f(q.x+.671*abs(q.z),q.y-.51*abs(q.z));
        let cracks=tundraFissures(plates*31.7+1.167*blot.rg+seed*3.17,pixel*31.7);
        var axis=vec2f(.47,1.);
        var bands=58.*(st.x+.313*st.y)-1.78*sin(9.16*st.y)+wave;
        bands+=21.*shoulder*s2(st.y-2.11);
        if(trunk||limb){
            let bend=select(0.,smoothstep(2.63,3.271,q.x),trunk);
            let lengthwise=mix(q.y-.29,3.12-q.x,bend);
            bands=lengthwise*83.3+wave+2.751*sin(q.x*14.36+q.z*7.37);
            bands+=1.797*cos(13.71*q.y+9.41*q.z);
            axis=vec2f(.041,1.);
        }
        if(ear){
            bands=29.*atan2(st.y-2.631,st.x-1.833)+wave;
            axis=vec2f(-st.y+2.641,st.x-1.833);
        }
        var ridge=sin(bands)+.441*cos(2.311*bands+1.37*dust.b);
        var steep=cos(bands);
        if(!trunk && !ear){
            let socket=length(eye)*166.71+.874*sin(7.*atan2(eye.y,eye.x))+.53*wave;
            let shift=smoothstep(.031,.61,orbit);
            ridge=mix(ridge,sin(socket),shift);
            steep=mix(steep,cos(socket),shift);
            axis=mix(axis,eye*5.61,shift);
        }
        let wrinkle=(1.-smoothstep(.0,.471,abs(ridge)))*(1.-smoothstep(.011,.047,pixel));
        let slope=vec3f(axis*steep*.123,.047*ridge);
        let weariness=1.-.41*prm.y;
        let fissure=select(1.,.51,ear)*vec3f(cracks.xy,.53*cracks.x-.36*cracks.y);
        n=normalize(n+weariness*(1.17*granular.d+.531*cells.d+basis*(slope+.149*fissure)));
        let tone=1.+1.63*granular.z+.743*(dust.r-.5)+.337*(blot.g-.5)+.71*cells.z;
        let oxide=smoothstep(.316,.677,.51*dust.g+.38*blot.r+.237*mask.b-.073*q.y);
        a*=mix(vec3f(.881,.941,1.024),vec3f(1.17,.944,.791),oxide);
        let depth=.34*wrinkle+.31*cracks.z;
        a*=clamp(tone-depth*weariness,.217,1.91);
        ao*=1.-.251*depth*weariness;
        let pool=(1.-smoothstep(.0,.994,q.y+.437*blot.r-.247))*select(.0,1.,limb);
        a=mix(a,a*vec3f(.527,.419,.34),pool*(1.-prm.x));
        r=clamp(r+.191*granular.g+.236*cells.g-.23*pool,.273,.938);
        if(ear){
            let edge=smoothstep(.43,.934,ao);
            let veins=smoothstep(.43,.77,crease.r+.11*ridge);
            let blood=vec3f(.157,.059,.026)*(.537+.271*veins+.247*blot.b);
            let through=(.017+.083*sat(-dot(n,sun)))*edge*select(1.,.317,cold);
            radiance+=blood*through*c.key.rgb;
            a*=vec3f(1.09,.913,.894);
        }else if(!trunk){
            // Salt collects in old creases and dark tear tracks run
            // down either cheek, just behind the base of the ivory.
            let track=q.x-2.147-.284*(q.y-2.59)+.043*(blot.r-.5);
            let wet=exp2(-s2(track*24.)-s2((q.y-2.497)*6.31));
            let stain=.61*wet+.36*orbit;
            a*=1.-.497*stain;
            r-=.19*wet;
        }
        let rim=pow(contour,2.14)*(.43+.571*sat(dot(-v,sun)));
        radiance+=c.key.rgb*fix*a*(.471*rim+.033*side);
        radiance+=warm*a*(.141+.177*sat(n.y+.53))*ao;
    }
    if(tag==432.){
        let tips=smoothstep(.376,.993,ao);
        let locks=tex(q.xy*vec2f(2.41,.627)+vec2f(q.z*.43-.19*q.y,q.z*.29));
        let wool=tex(vec2f(7.43*q.x+4.41*q.z-1.17*q.y,q.y*1.423));
        let pale=sat(.937*locks.r+.416*wool.g-.247);
        a*=max(.181,.427+.961*pale+.66*(dust.r-.51)+.317*tips);
        n=normalize(n+vec3f(.179*(wool.g-.5),.091,.084*(locks.b-.5)));
        let catcher=pow(contour,2.131)*(.37+.69*sat(dot(-v,sun)));
        let glow=a*vec3f(.811,.796,.683)*(.129+.871*tips);
        radiance+=glow*c.key.rgb*(.461*catcher+.116*side);
        radiance+=warm*a*(.177+.136*tips)*ao;
        if(cold){
            let frost=smoothstep(.614,.877,.37*blot.g+.27*wool.b+.299*locks.r+.179*n.y);
            a=mix(a,vec3f(.588,.681,.763),frost*tips*.341);
            radiance+=warm*(.012+.191*frost)*tips*pow(contour,2.);
        }
    }
    if(tag==437.){
        let annuli=tex(vec2f(q.x*.21+q.z*.77,4.76*q.x+q.y*2.7));
        let base=smoothstep(.441,.984,ao);
        let enamel=.761+.331*annuli.g+.179*(dust.r-.48);
        let strand=q.y-(.49+prm.x*.14)*s2(q.x-3.26);
        let fibres=tex(vec2f(.71*q.x,8.17*strand+9.3*q.z+.19*blot.r));
        let grain=sin(114.*q.x+21.*q.z+11.*q.y+7.86*blot.r);
        let scrape=smoothstep(.651,.783,.61*fibres.g+.28*blot.b+.17*fine.g);
        let scuff=1.-.27*scrape+.244*(fibres.b-.5);
        a*=enamel*scuff*(1.+.051*grain)*mix(vec3f(.541,.362,.207),WHITE,base);
        let sheen=pow(sat(dot(normalize(v+vec3f(-.434,.86,.27)),n)),24.);
        radiance+=vec3f(.153,.161,.173)*sheen*base*scuff;
        n=normalize(n+basis*vec3f(.034*grain,.079*(fibres.r-.5),.041*(fine.g-.5)));
        radiance+=warm*a*(.111+.116*contour)*base;
        r=.409-.163*base+.147*annuli.b+.135*scrape;
    }
    if(tag==438.){
        let graze=tex(q.xy*vec2f(9.746,1.833)+q.z*3.47);
        a*=.471+.621*graze.g;
        r=.456+.164*graze.b;
    }
    // Broad sky reflected from the ice on one flank, a warm snow bank
    // under the sun on the other. Keep these lobes distinct on the coat
    // and the broad, creased muscle planes. The key stays shadow-mapped.
    if(tag!=436.){
        let wool=tag==432.;
        let ivory=tag==437.;
        let alcove=1.-.78*exp2(-s2((q.x-1.42)*2.21)-s2((q.y-2.51)*1.76));
        let armpit=smoothstep(.22,.731,abs(q.z));
        let leg=smoothstep(.37,.98,abs(q.x))*(1.-smoothstep(1.34,2.,q.y));
        let under=mix(.216+.784*armpit,1.,smoothstep(1.14,2.18,q.y));
        let open=select(alcove*under,1.,ivory||tag==433.||tag==434.);
        let weight=mix(.38,1.,ao)*open;
        let bounce=normalize(vec3f(.88,.279,.417));
        let bank=sat(.97*dot(bounce,n)+.117);
        let zenith=sat(dot(n,normalize(vec3f(-.631,.722,.233))));
        let skyLobe=mix(vec3f(.437,.396,.439),vec3f(.461,.678,.991),prm.x);
        let age=mix(vec3f(.743,.611,.49),vec3f(1.,.80,.628),prm.x);
        let strength=select(.836,2.36,cold)*select(1.,.693,prm.y>.5);
        let bankEdge=.47+.53*smoothstep(-1.3,1.69,q.x);
        let cool=skyLobe*(.69*zenith+1.231*zenith*zenith);
        let glint=bank*bank*bankEdge;
        let warmFill=age*glint*(1.67+.591*bank);
        let light=warmFill+cool;
        let spread=select(.012,.036,wool);
        let gloss=spread*bank*bank*smoothstep(.16,1.,ao)*age;
        radiance+=weight*strength*select(light*a+gloss,(warmFill+.73*cool)*a*.31,ivory);
        if(wool){
            // Clusters of snow stay on the upper faces of the ridges.
            let tuft=tex(vec2f(q.x*4.347+q.z*2.821+.47*blot.b,q.y*2.63));
            let crystals=smoothstep(.623,.842,.51*tuft.g+.311*dust.r+.24*blot.g+.168*n.y);
            radiance+=.204*weight*crystals*sat(n.y+.11)*skyLobe;
        }
        ao*=.281+.719*open;
        a*=.517+.483*open;
    }
 }
