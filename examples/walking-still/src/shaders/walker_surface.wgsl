@group(0) @binding(16) var portraits:texture_2d_array<f32>;

// Tangent transport after the joint, cheek and eyelid deformations. A back
// view or a grazing quadrilateral can collapse either screen derivative.
fn dermalNormal(n:vec3f,p:vec3f,st:vec2f,delta:vec2f)->vec3f {
    let a=dpdx(p);
    let b=dpdy(p);
    let s0=dpdx(st);
    let s1=dpdy(st);
    let x=cross(b,n);
    let y=cross(n,a);
    let sign0=select(-1.,1.,dot(a,x)>=.0);
    let tu=x*s0.x+y*s1.x;
    let tv=x*s0.y+y*s1.y;
    let u=tu*inverseSqrt(max(1.e-25,dot(tu,tu)));
    let v=tv*inverseSqrt(max(1.e-25,dot(tv,tv)));
    return normalize(n+sign0*(u*delta.x+v*delta.y));
}

// A short red diffusion tail across the terminator, a tighter green/blue
// response, and two scales of specular reflection off the epidermis.
fn skinSource(v:vec3f,l:vec3f,n:vec3f,bulk:vec3f,
              a:vec3f,rough:f32,thin:f32,spread:f32,coat:f32)->vec3f {
    let nl=dot(mix(bulk,n,.43),l);
    let nv=sat(dot(v,bulk));
    let radius=vec3f(.276,.164,.112)+spread*.052;
    let wrap=clamp((nl+radius)/(WHITE+radius),ZERO,WHITE);
    let back=pow(sat(dot(-v,l)),4.)*sat(-nl);
    let trans=vec3f(.29,.048,.013)*back*thin;
    let skin=wrap*a*(.944/PI)+trans;
    let matte=brdf(v,l,n,ZERO,.0,clamp(rough+.131*spread,.241,.91));
    let film=brdf(v,l,n,ZERO,.0,clamp(.596*rough+.175*spread,.154,.83));
    let glint=mix(matte,film,.154-.046*coat)*(.493+.164*thin+.431*coat);
    let peach=a*pow(1.-nv,3.8)*.119*sat(nl+.24);
    return skin+glint+peach;
}

fn complexionLight(p:vec3f,n:vec3f,bulk:vec3f,v:vec3f,a:vec3f,
                     rough:f32,ao:f32,thin:f32,rand:f32,coat:f32)->vec3f {
    let direct=shadow(p,bulk,rand);
    var shadeA=1.;
    var shadeB=1.;
    if c.casters.x>=0. {shadeA=penumbra(keyA,p,bulk,rand,0);}
    if c.casters.y>=0. {shadeB=penumbra(keyB,p,bulk,rand,1);}
    let skyWeight=clamp(.32+.54*bulk.y,.13,.92);
    let env=mix(c.horizon.xyz,c.sky.xyz,skyWeight);
    let amb=env*(.21+.53*skyWeight)+vec3f(.031,.024,.032);
    let diffuseEnv=levelProbe(bulk);
    let refl=reflect(-v,n);
    let nv=sat(dot(n,v));
    let grazing=pow(1.-nv,3.);
    let fres=.023+.067*grazing+coat*(.008+.015*grazing);
    let ibl=microfacetSpec(refl,rough)+studio(refl,rough,c.key.rgb)*.236;
    let pink=vec3f(.036,.026,.023);
    var out=(amb*.736+diffuseEnv)*a*c.key.w*ao+a*pink;
    out+=ibl*c.tick.w*fres*(1.-rough*.68)*ao;
    out+=skinSource(v,c.sun.xyz,n,bulk,a,rough,thin,0.,coat)*c.key.rgb*direct;
    for(var i=0;i<6;i++) {
        let lamp=c.lamps[2*i];
        let energy=c.lamps[2*i+1];
        if lamp.w>0. {
            let d=lamp.xyz-p;
            let sq=dot(d,d);
            let l=d*inverseSqrt(sq+.0000001);
            let att=1./(sq+lamp.w*lamp.w);
            let scatter=lamp.w*sqrt(att);
            let vis=select(select(1.,shadeB,c.casters.y==f32(i)),shadeA,c.casters.x==f32(i));
            let gain=skinSource(v,l,n,bulk,a,rough,thin,scatter,coat);
            out+=(gain*vis+a*.023*(.47+.53*vis))*energy.rgb*att;
        }
    }
    out+=a*grazing*(.051+.047*thin);
    return out*mix(.436,1.,ao);
}

fn fibreLamp(v:vec3f,l:vec3f,n:vec3f,tangent:vec3f,col:vec3f,family:f32)->vec3f {
    if family>.5 {
        // Reflection (R), internal reflection (TRT), transmission (TT).
        // Separate the cone along a strand from the angular response
        // around it. The cuticles shift R and TRT in opposite directions.
        let lz=dot(tangent,l);
        let vz=dot(tangent,v);
        let ring=sqrt(max(.0001,(1.-lz*lz)*(1.-vz*vz)));
        let angle=clamp((dot(l,v)-lz*vz)/ring,-1.,1.);
        let front=sqrt(sat(.5+.5*angle));
        let turn=sat(.5-.5*angle);
        let slope=sin(.5*(asin(clamp(lz,-1.,1.))+asin(clamp(vz,-1.,1.))));
        let R=exp(-s2((slope+.071)*7.41));
        let TRT=exp(-s2((slope-.139)*4.57));
        let TT=exp(-s2((slope-.036)*6.51));
        let facing=sat(.283+.717*dot(n,l));
        let skim=pow(1.-sat(dot(n,v)),2.41);
        let lift=.641+.359*sqrt(max(.0,1.-lz*lz));
        let root=sqrt(col);
        let diffuse=col*(.041+.293*facing)*lift;
        let reflection=vec3f(.117,.103,.096)*R*front*(.361+.813*facing);
        let warm=col*TRT*(.143+.138*facing)*front;
        let transmission=root*(.041+.248*TT)*turn*turn*(.139+.861*skim);
        return diffuse+reflection+warm+transmission;
    }
    let h=normalize(v+l);
    let primary=dot(h,tangent)+.063;
    let secondary=primary-.17;
    let anisotropy=exp(-s2(primary)*61.);
    let sheen=exp(-s2(secondary)*21.);
    let wrapped=sat(.237+.762*dot(n,l));
    let cuticle=(.023*anisotropy*vec3f(.923,.877,.811)+.143*sheen*col);
    let forward=pow(sat(dot(v,-l)),5.);
    let halo=col*pow(1.-sat(dot(v,n)),2.26)*(.095+.161*forward);
    return (col*.281+cuticle)*wrapped+halo;
}

fn fibreLight(p:vec3f,n:vec3f,tangent:vec3f,v:vec3f,col:vec3f,rand:f32,ao:f32,family:f32)->vec3f {
    let direct=shadow(p,n,rand);
    var shades=vec2f(1.);
    if c.casters.x>=0. {shades.x=penumbra(keyA,p,n,rand,0);}
    if c.casters.y>=0. {shades.y=penumbra(keyB,p,n,rand,1);}
    let sky=sat(.43+.4*n.y);
    let env=mix(c.horizon.xyz,c.sky.xyz,sky);
    let room=env*(.163+.34*sky)+levelProbe(n);
    var out=room*col*c.key.w*ao+col*.068;
    if family>.5 {
        let soft=mix(.88,1.09,sat(family-1.));
        out=col*(room*c.key.w*(.14+.897*ao)*soft+vec3f(.043));
        // A broad strip of sky reflected across a lock. Its direction is
        // independent of the key, even where an outer curl shadows it.
        let up=normalize(vec3f(-.311,.867,.381));
        let azimuth=sat(.419+.591*dot(n,up));
        let pitch=dot(v+up,tangent)*inverseSqrt(.0001+dot(v+up,v+up))+.063;
        let sheet=exp(-s2(3.21*pitch));
        let envColor=mix(c.sky.xyz,room,.527)*c.key.w;
        let warm=vec3f(1.079,.871,.714);
        let glint=mix(.316,.183,sat(family-1.));
        out+=glint*envColor*warm*sheet*azimuth*sat(ao*ao);
        if c.eye.w<36. {
            // The hair is damp as he leaves the pool. A continuous film
            // of water reflects the rising horizon across each clump.
            // The narrower sky reflection dies away as the hair dries.
            let damp=1.-smoothstep(14.,36.,c.eye.w);
            let rise=sat(.49+.76*n.y);
            let glancing=1.-sat(dot(v,n));
            let rim=normalize(vec3f(.513,.841,.139));
            let cone=dot(tangent,v+rim)*inverseSqrt(.0001+dot(v+rim,v+rim));
            let streak=exp(-s2(6.91*(cone+.039)));
            let reflection=mix(c.horizon.rgb,c.sky.rgb,.387);
            let sheen=.072+.357*streak*rise+.127*sheet+.089*glancing*glancing;
            out+=damp*sheen*reflection*c.key.w*sat(ao*ao)*(.37+.69*azimuth);
        }
    }
    // Low melanin leaves enough energy after the first bounce to fill
    // inter-fibre shadows. Limit this term to the light, champagne hair.
    let scatter=sat(family-1.);
    let bounce=.391*scatter*(.427+.573*sat(ao));
    out+=fibreLamp(v,c.sun.xyz,n,tangent,col,family)*c.key.rgb*mix(direct,1.,bounce);
    for(var i=0;i<6;i++) {
        let lamp=c.lamps[2*i];
        let energy=c.lamps[2*i+1];
        if lamp.w>0. {
            let d=lamp.xyz-p;
            let sq=dot(d,d);
            let l=d*inverseSqrt(sq+.0000001);
            let att=1./(sq+lamp.w*lamp.w);
            let vis=select(select(1.,shades.y,c.casters.y==f32(i)),shades.x,c.casters.x==f32(i));
            out+=fibreLamp(v,l,n,tangent,col,family)*energy.rgb*att*mix(vis,1.,bounce);
        }
    }
    if family>1.5 {
        let depth=.641+.236*sat(ao);
        let roomLight=.217*sqrt(col)*room*c.key.w;
        return (out+roomLight)*depth;
    }
    if family>.5 {return out*mix(.244,1.,sat(ao));}
    return out*mix(.612,1.,ao);
}

fn moistEyeLight(p:vec3f,n:vec3f,v:vec3f,a:vec3f,close:f32,catchLight:f32)->vec3f {
    let skyWeight=clamp(.32+.54*n.y,.13,.92);
    let env=mix(c.horizon.xyz,c.sky.xyz,skyWeight);
    let refl=reflect(-v,n);
    var out=(env*.31+levelProbe(n))*a*c.key.w+a*.117;
    out+=a*sat(dot(c.sun.xyz,n))*c.key.rgb*.136;
    for(var i=0;i<6;i++) {
        let lamp=c.lamps[2*i];
        let energy=c.lamps[2*i+1];
        if lamp.w>0. {
            let delta=lamp.xyz-p;
            let sq=dot(delta,delta);
            let l=delta*inverseSqrt(sq+.0000001);
            let att=1./(sq+lamp.w*lamp.w);
            let hit=max(.0,dot(l,refl));
            out+=(a*sat(dot(l,n))*.16+WHITE*.0094*pow(hit,419.))*energy.rgb*att;
        }
    }
    let ibl=microfacetSpec(refl,.097)+studio(refl,.119,c.key.rgb)*.253;
    out+=ibl*.0138*c.tick.w;
    out+=vec3f(1.48,1.57,1.71)*catchLight;
    return mix(out,out*vec3f(.36,.181,.17),close);
}

// Finger stations on the common palmar survey. Project the nail in its
// local tangent plane and limit its depth to the dorsal side of the finger.
// The remaining channels hold the free edge and folds across the knuckle.
fn travellerNail(q:vec3f)->vec3f {
    let v=(vec3f(q.xy,abs(q.z))-vec3f(.061,.89,.371))*1000.;
    let s=vec3f(dot(v,vec3f(.918283,.374112,.129599)),
                dot(v,vec3f(-.301267,.872636,-.384375)),
                dot(v,vec3f(-.256892,.313922,.914035)));
    let thumb=s.z< -24. && s.x>26. && s.y> -119.;
    var p=vec3f(35.1,-173.3,-17.8);
    var size=vec2f(5.28,7.36);
    var knuckle=-142.;
    var normal=vec3f(.02,-.427,.904);
    var axis=vec3f(.084,-.908,-.419);
    if thumb {
        p=vec3f(64.16,-99.72,-48.31);
        size=vec2f(6.7,8.52);
        knuckle=-82.;
        normal=vec3f(.848,.517,.071);
        axis=vec3f(.497,-.814,-.288);
    } else if s.x< -18.56 {
        p=vec3f(-29.31,-162.42,-2.61);
        size=vec2f(4.38,6.12);
        knuckle=-132.;
    } else if s.x<3.56 {
        p=vec3f(-7.74,-184.26,-12.1);
        size=vec2f(5.08,7.69);
    } else if s.x<24.52 {
        p=vec3f(13.45,-191.46,-10.97);
        size=vec2f(5.54,7.34);
        knuckle=-148.;
    }
    let st=vec2f(dot(s-p,normalize(cross(normal,axis))),dot(s-p,axis))/size;
    let r=dot(st*st,st*st);
    let bed=(1.-smoothstep(.76,1.21,r))*smoothstep(-2.87,-1.16,dot(s-p,normal));
    let white=bed*smoothstep(.711,.899,st.y+.104*s2(st.x));
    let depth=s.y-knuckle+.37*sin(2.6*st.x)+.139*(s.x-p.x);
    let folds=exp(-s2(depth/.473))+.52*exp(-s2((depth-1.6)/.453))
              +.62*exp(-s2((depth+2.2)/.636));
    return vec3f(bed,white,folds);
}

fn walkerHill(x:f32)->f32{
    return .21+.31*exp(-s2((x-.23)*1.77))+.05*exp(-s2((x+.48)*4.2))-.025*exp(-s2((x-.64)*6.7));
}
fn syStroke(p:vec2f,a:vec2f,b:vec2f)->f32{
    let d=b-a;
    return length(p-a-d*sat(dot(p-a,d)/dot(d,d)));
}
// A northern sunset on the handset. The photograph acquires a second
// viewpoint as the voice peers over the ridge, then folds into an amber dot.
fn walkerDisplay(point:vec2f)->vec3f {
    let t=c.eye.w;
    let x=point.x/.036;
    let y=.5+point.y/.153;
    let rise=smoothstep(97.51,99.93,t);
    let hill=walkerHill(x)-.244*rise;
    let air=vec3f(.042,.138,.26);
    let sunset=vec3f(1.62,.324,.082);
    let horizon=vec3f(1.61,.472,.134);
    var screen=mix(sunset,air,smoothstep(.363,.85,y+.1*rise));
    let cloud=tex(vec2f(.147*x+.321,.23*y-.13*rise)).r;
    screen+=vec3f(.117,.099,.085)*smoothstep(.42,.694,cloud);
    let sun=length(vec2f(x-.23,4.25*(y-.574+.08*rise)));
    screen+=vec3f(1.91,.89,.41)*(exp(-6.*sun)+1.-smoothstep(.127,.146,sun));
    let b=.348+.046*sin(6.11*x)+.011*cos(15.85*x)-.073*rise;
    screen=mix(screen,vec3f(.227,.124,.145),1.-smoothstep(b,b+.009,y));
    let trace=hill+.006*sin(13.*x)+.003*cos(33.*x);
    screen=mix(screen,vec3f(.016,.022,.042),1.-smoothstep(trace,trace+.004,y));
    screen+=horizon*.54*exp(-abs(trace-y)*116.);
    let wave=y+.018*sin(11.*x+t*4.)+.014*cos(5.41*x-t*8.15);
    let scan=exp(-s2((wave-fract((t-97.)*.536))/.017));
    screen+=scan*vec3f(.89,1.51,2.1)*smoothstep(97.,97.53,t)*(1.-smoothstep(99.1,99.56,t));
    let pulse=sat((t-97.846)/.711);
    let touch=length(point-vec2f(.022,.003));
    let crawl=exp(-s2((touch-.081*pulse)/.00186));
    screen+=vec3f(.337,.682,.851)*crawl*s2(sin(PI*pulse));
    // The small double stroke comes back in the guide's optical iris.
    // Render the status glyph in device coordinates, including reflections.
    let mm=1000.*point;
    let ui=mm-vec2f(-10.,46.);
    let dx=abs(ui)-vec2f(11.,4.);
    let status=length(max(dx,vec2f(.0)))+min(max(dx.x,dx.y),.0);
    let alpha=1.-smoothstep(6.7,7.23,status);
    let letter=ui+vec2f(6.37,5.71);
    let a0=syStroke(vec2f(abs(letter.x),letter.y),vec2f(4.017,.0),vec2f(.33,11.027));
    let a1=syStroke(letter,vec2f(-2.87,3.319),vec2f(2.87,3.319));
    let i0=syStroke(letter,vec2f(7.617,.0),vec2f(7.617,11.027));
    let glyph=1.-smoothstep(.781,1.321,min(min(a0,a1),i0));
    let bars=ui.x-10.;
    let stroke=abs(fract(bars/2.39+.5)-.5)*2.39;
    let phase=sin(t*12.01+floor(bars/2.39+.5)*.713);
    let height=(2.76+1.689*phase)*step(abs(bars),4.371);
    let sound=1.-smoothstep(.341,.741,max(max(stroke,abs(ui.y)-height),abs(bars)-4.));
    let readout=vec3f(.891,1.314,1.843)*glyph+vec3f(.067,1.346,1.97)*sound;
    screen=mix(screen,vec3f(.009,.016,.034)+readout,alpha);
    let spark=exp(-s2(length(vec2f(x,(y-.5)*4.25))/.177));
    return mix(screen,vec3f(3.71,1.97,.41)*spark,smoothstep(104.95,105.55,t));
}
// Cued as one sweep from the fingers towards the torso. Times remain
// attached to the rest mesh even when an elbow crosses the body in screen space.
fn walkerConversion(p:vec3f,piece:f32,tag:f32)->f32 {
    let z=abs(p.z);
    let arm=piece== -61. || (tag==100. && p.y<1.294);
    if arm {
        let start=select(119.165,116.965,p.z>0.);
        return start+clamp((p.y-.89)*3.54,-.523,1.492)+.387*(.371-z);
    }
    let leg=122.373+.207*select(0.,1.,p.z<0.)+1.516*max(.0,p.y);
    let trunk=123.736+2.071*(p.y-.869);
    return mix(leg,trunk,smoothstep(.727,.894,p.y));
}
fn walkerHash(cell:vec2f)->vec3f {
    var p=fract(vec3f(cell.xyx)*vec3f(.1031,.103,.0973));
    p+=dot(p,p.yxz+33.33);
    return fract((p.xxy+p.yxx)*p.zyx);
}
// BODY
if tag>=100. && tag<200. {
    // @closeup
    if c.fx.w==46. && prm.z== -91. && tag>=160. && tag<=164. {
        let rim=pow(1.-sat(dot(v,n)),2.319);
        let ray=reflect(-v,n);
        let skybox=softbox(ray,vec3f(-.51,.94,.46),.139,.311);
        let pearl=vec3f(.293,1.08,1.497);
        let trim=vec3f(1.376,.641,.118);
        let facing=.29+.43*sat(dot(n,sun))+.27*sat(n.y);
        var jewel=a*facing+(.189*rim+.59*skybox)*pearl;
        if tag==161. {jewel+=trim*(.199+.43*rim+.83*skybox);}
        if tag==162. {jewel+=pearl*(.714+rim*.713+.136*sin(q.y*196.+c.eye.w*3.1));}
        if tag==163. {jewel+=trim*(1.112+rim*.83);}
        if tag==164. {jewel+=vec3f(.091,.689,1.237)*(.281+.83*rim+.16*sat(n.y));}
        return GBuffer(vec4f(jewel+radiance,.016),vec4f(n*.5+.5,.26));
    }
    // @end
    if tag==120. {
        let nylon=textile((l0+l1*.31)*3.61,9);
        let wet=smoothstep(.494,.814,fine2.g*.72+detail.b*.28);
        a*=max(.41,1.+nylon.b*.71-.18*wet);
        n=normalize(n+vec3f(nylon.r,nylon.g,nylon.r)*.22);
        r=mix(r,.218,wet*.61);
    }
    if tag==121. {
        // A crescent of sky above the city and the glint of a second
        // tower, sweeping across curved glass. Sample transmission at
        // the shutter rate. A fixed pixel stencil darkens the irises.
        let uvw=vec2f((q.z*prm.x-.041)/.033,(q.y-1.57371)/.022);
        let lens=pow(pow(abs(uvw.x),3.)+pow(abs(uvw.y),3.),.333);
        let line=smoothstep(.932,.977,lens);
        let radial=length((uvw-vec2f(-.014,.062))*vec2f(1.47,1.));
        let datum=1.-smoothstep(.017,.046,abs(radial-.53));
        let readout=1.-smoothstep(.013,.032,abs(uvw.y-.47*sin(c.eye.w*3.1)));
        let tick=smoothstep(.34,.48,abs(uvw.x))*readout;
        let sky=smoothstep(.13,.846,uvw.y+.274*uvw.x);
        let panel=uvw.x+.217*uvw.y-.957*(c.eye.w-112.91);
        let tower=exp(-s2(panel/.133))+.41*exp(-s2((panel+.283)/.059));
        let horizon=sat(sky+.717*tower);
        let strength=.091+.213*horizon+.044*p5(1.-sat(dot(v,n)));
        let pattern=sat(.71*line+.61*datum+.71*tick);
        let strata=fract(ign(floor(s.clip.xy))+.618034*c.resolution.w);
        if strata>strength+pattern {discard;}
        a=vec3f(.041,.107,.194);
        r=.132;
        radiance+=vec3f(.34,.87,1.46)*(.044+.44*datum+.109*line+.37*tick)
                 +vec3f(1.,.691,.338)*(.71*tower+.093*sky);
    }
    let actual=tag;
    if actual>=130. && actual<=136. {
        let finish=tex(l1*7.11);
        let grain=textile(l0*1.78,5);
        n=normalize(n+.071*vec3f(finish.g-.5,grain.r,grain.g));
        a*=.81+.28*finish.b+.11*grain.b;
        if prm.x==6. {
            // Ceramic with an opalescent grazing response. The edge event
            // terminates as soon as the last sliver takes its final shape.
            let f=pow(1.-sat(dot(n,v)),2.61);
            if actual==131. {
                let t=.5+.5*cos(8.13*dot(v,n)+1.2*finish.r);
                let glaze=mix(vec3f(.443,.727,1.14),vec3f(1.13,.731,.491),t);
                a*=mix(vec3f(1.),glaze,f*.412);
                r=clamp(r-.039*f+.027*(finish.b-.5),.182,.452);
                radiance+=.081*f*glaze;
            }
            if actual==135. {
                let lay=textile((l0+l1*.314)*vec2f(6.6,1.98),8);
                n=normalize(n+.124*vec3f(lay.r,lay.g,lay.g));
                a*=.917+lay.b*.194;
            }
            if prm.w>.0 && c.eye.w>prm.z && c.eye.w<prm.z+prm.w {
                let age=smoothstep(prm.z,prm.z+prm.w,c.eye.w);
                let s=length(q-mo.xyz)*prm.y;
                let tip=exp(-s2((1.23*age-s-.026)/.111));
                let pulse=tip*smoothstep(.04,.31,age)*(1.-smoothstep(.77,1.,age));
                let tint=select(vec3f(1.392,.632,.247),vec3f(.544,.961,1.241),prm.z>133.);
                radiance+=tint*pulse*(.54+.894*f+.37*finish.g);
            }
        }
        if actual==134. {
            emission*=.95+.21*sin(3.4*c.eye.w-q.y*14.1+q.x*9.);
        }
        // The small light by the ear takes on the colour of the earlier
        // ember. A reflection runs up the titanium to the temple just
        // before the same warmth appears behind the eyelids.
        if (c.fx.w==41. || c.fx.w==42.) && q.y>1.537 && q.y<1.639 && c.eye.w>139.86 && c.eye.w<144.04 {
            let time=c.eye.w;
            let position=sat((q.y-1.565)/.055);
            let delay=.641*position+.167*smoothstep(.03,.113,q.x);
            let wave=time-139.86-delay;
            let arrive=smoothstep(.0,.29,wave);
            let depart=smoothstep(142.36,143.29,time-delay);
            let warm=arrive*(1.-depart);
            let glint=exp(-s2((wave-.219)/.074));
            let sunlit=vec3f(1.43,.57,.084);
            let hot=vec3f(2.94,1.91,.714);
            if actual==134. {
                emission*=1.-.91*warm;
                radiance+=warm*sunlit+.84*glint*hot;
            }else{
                let crown=smoothstep(.047,.094,q.x)*smoothstep(1.569,1.595,q.y);
                let hinge=exp(-s2((length(vec2f(q.x-.044,q.y-1.565))-.008)/.00078));
                let link=exp(-s2(length(vec3f(q.xy,abs(q.z))-vec3f(.107,1.62,.064))/.0071));
                radiance+=glint*vec3f(.828,.383,.104)*(.493*crown+.227*hinge);
                radiance+=sunlit*warm*(.027*crown+.391*link+.156*hinge);
            }
        }
    }
    if tag==119. {
        let sight=reflect(-v,n);
        let wet=sat(.5+.5*sight.y);
        let ground=vec3f(.13,.067,.019)*(.68+.74*detail.r);
        let cut=smoothstep(-.032,.002,sight.y+.043*sin(8.7*sight.x));
        let disk=length(sight-normalize(vec3f(.82,.31,.43)));
        let glint=1.-smoothstep(.067,.084,disk);
        let blue=vec3f(.247,.61,.695)*glint*(.32+.67*fine2.g);
        radiance+=mix(ground,vec3f(.005,.009,.012)+blue,cut);
        a=vec3f(.427,.215,.043)*(.29+.71*wet);
        r=.113;
    }
    if tag==110. || tag==111. {
        let grain=textile(vec2f(q.x+q.z*.3,q.y*.157)*4.1,7);
        n=normalize(n+vec3f(grain.r,grain.g,grain.r)*.72);
        a*=max(.15,1.+1.47*grain.b);
        if tag==111. {
            let heat=smoothstep(.163,.308,q.y);
            var embers=vec3f(2.77,.273,.021)*heat*smoothstep(.41,.736,fine.r);
            if c.fx.w==13. || c.fx.w==14. {
                let show=c.aux[1].w;
                let grainUV=vec2f(q.x-.47*q.z,.19*q.y+.093*q.x);
                let fibre=tex(64.*grainUV+.126*grain.gr);
                let ash=tex(31.*grainUV+.043*fibre.gr);
                let fireline=smoothstep(.51,.714,ash.g+.51*(fibre.r-.5));
                let split=smoothstep(.657,.833,fibre.r+.36*(ash.b-.5));
                let flare=.87+.13*sin(15.7*c.eye.w+131.*q.x-33.*q.y);
                let depth=smoothstep(.204,.346,q.y+.057*(ash.r-.5));
                let coal=vec3f(1.37,.081,.003)*(.16+.51*ash.g);
                let crack=vec3f(3.24,.473,.016)*fireline+vec3f(6.89,2.31,.064)*split*depth;
                a*=mix(1.,.184+.544*fibre.g,show);
                embers=mix(embers,flare*depth*(coal+crack),show);
            }
            radiance+=embers;
        }
    }
    if tag==112. {
        let u=sat((q.y-.245-.007*prm.x)/prm.y);
        let rimLight=1.-abs(dot(v,n));
        let f=tex(vec2f(q.x+q.z*.46,q.y*.63-c.eye.w*.12)*3.78);
        let heat=clamp(.24+.78*(1.-u)+.25*(f.g-.5)-.28*rimLight,.0,1.);
        a=mix(vec3f(1.,.04,.002),vec3f(1.,.76,.268),heat*heat);
        emission=1.64+4.37*heat;
        r=.97;
    }
    if tag==115. {
        radiance+=walkerDisplay(q.xy)*1.91*(1.-smoothstep(105.4,105.93,c.eye.w));
        a=vec3f(.004,.006,.008);
        r=.209;
    }
    var translucence=.187;
    let original=normalize(s.n)*select(-1.,1.,dot(s.n,n)>=0.);
    if tag==100. {
        // @closeup

        if (u32(s.uv.x)>>14u)==159u && q.y>1.449 && q.y<1.519 && abs(q.z)<.032 && q.x>.108 {
            // Light is filtered by the lip as it falls on the curved enamel.
            let z=abs(q.z);
            let edge=smoothstep(1.4692,1.476,q.y-.0346*(1.-prm.x));
            let right=1.-.53*smoothstep(.008,.022,z);
            let light=(.186+.548*sat(dot(n,v)))*(.94-.68*edge)*right*(.21+.79*s.ao);
            let film=smoothstep(.0,.153,s.uv.y)*(1.-smoothstep(.247,.718,s.uv.y));
            let gleam=.022*sat(dot(n,v))*film;
            let enamel=vec3f(1.091,.926,.826)*light*(.886+.122*film+.043*fine.g)+gleam;
            let speech=.622*smoothstep(.127,.736,replyShape(c.eye.w).x);
            let reveal=select(speech,.0,prm.x>.5 || s.uv.y>10.);
            let col=mix(vec3f(.023,.007,.006),enamel,reveal);
            return GBuffer(vec4f(col,.0),vec4f(n*.5+.5,.37));
        }
        // @end
        let h=q.y+.0405*prm.x;
        let z=abs(q.z);
        let heel=1.-smoothstep(.06,.172,q.y);
        let hand=smoothstep(.287,.369,z)*(1.-smoothstep(.86,.95,q.y));
        let wet=max(heel,hand)*(1.-smoothstep(8.,11.,c.eye.w)+smoothstep(200.,204.,c.eye.w));
        let arc=.12*atan2(q.z,q.x-.023);
        // The chromatic boundary is registered on the physical rolls.
        let seam=mix(1.50164-.000125*exp(-s2(z/.0061))-.000724*smoothstep(.014,.026,z),
                     1.46344-.00054*exp(-s2(z/.0059))-.000642*smoothstep(.016,.023,z),prm.x);
        let mouth=q.y-seam;
        let uvf=vec2f(.5+arc/.49,(h-1.403)/.29);
        let region=smoothstep(1.425,1.45,h)*(1.-smoothstep(.212,.245,abs(arc)));
        let index=i32(prm.x)*2;
        // Unwrap across the lateral alar wall instead of looking at
        // skin tangentially. Fade back to the cylindrical chart on the
        // bridge, the nostril rim and the flat of each cheek.
        let wingSide=exp(-s2((z-.0156)/.0102)-s2((h-1.5348)/.0125))
                    *smoothstep(.119,.143,q.x)*(1.-smoothstep(.156,.176,q.x))*smoothstep(.003,.011,z);
        let turnArc=arc+.672*sign(q.z)*wingSide*(.151-q.x);
        let mapUv=vec2f(.5+turnArc/.49,uvf.y);
        let pigment=textureSample(portraits,linearAtlas,mapUv,index);
        let dermis=textureSample(portraits,linearAtlas,mapUv,index+1);
        let localST=mix((l0+l1*.31)*11.,vec2f(turnArc*10.86,h*11.87),region);
        let minute=textureSample(portraits,smoothRep,localST,4);
        let pore=tex(l1*34.);
        let small=tex(l0*76.);
        let grime=smoothstep(.54,.817,fine2.g*.56+pore.b*.44)*(.15+.65*heel);
        let oil=mix(.28,dermis.w,region);
        let lips=pigment.a*region;
        let crease=1.-smoothstep(.00017,.00095,abs(mouth));
        let tint=mix(WHITE,pigment.rgb*1.5,region);
        a*=tint*(.946+.073*detail.g+.041*fine.r-.27*grime);
        // @closeup

        a*=1.-(.167-.071*prm.x)*lips*crease;
        // A little bounced light reaches the lower orbit.
        let irisZone=exp(-s2((z-.035)/.024)-s2((h-1.573)/.015));
        let highCheek=exp(-s2((z-.047)/.021)-s2((h-1.545)/.018));
        let fullness=smoothstep(.085,.124,q.x)*region;
        let nose=exp(-s2(z/.019)-s2((h-1.536)/.027));
        let depth=mix(.1466,.1477,prm.x)-23.1*s2(z)-q.x;
        let inner=smoothstep(.0008,.0047,depth)*(1.-smoothstep(.007,.013,abs(mouth)))
                    *(1.-smoothstep(.017,.027,z))*smoothstep(.108,.131,q.x);
        let rimLight=mix(vec3f(.213,.091,.087),vec3f(.296,.171,.143),smoothstep(.017,.025,z));
        a*=mix(WHITE,rimLight,inner);
        let flush=mix(vec3f(.996,1.021,1.038),vec3f(1.016,1.051,1.071),prm.x);
        a*=mix(WHITE,flush,fullness);
        a*=1.+(.064*irisZone+.068*nose+.037*highCheek)*fullness;
        if c.fx.w==41. || c.fx.w<=24. || c.fx.w==46. {
            // The fan of delicate folds at the outside corner is painted
            // in rest coordinates and follows the orbit on closure.
            let turn=z-.045;
            let tiny=.00027*(fine.g-.5)+.00031*(minute.b-.5);
            let d0=h-1.573+.096*turn+.00029*sin(396.*z+2.7)+tiny;
            let f1=exp(-s2((d0+.00093+.323*turn)/.00037));
            let f2=exp(-s2((d0-.00064-.178*turn)/.000266));
            let dip=exp(-s2((turn-.0047)/.0064))*smoothstep(-.0023,.0013,turn);
            let weight=dip*smoothstep(.082,.118,q.x)*(.713+.431*c.aux[4].x)*(1.-.54*prm.x);
            a*=1.-weight*(.144*f1+.126*f2)*(.861+.292*small.r);
            let archSkin=h-1.5641-7.87*s2(z-.0321)+tiny;
            let under=exp(-s2(archSkin/.00068)-s2((z-.034)/.014));
            a*=1.-under*.068*smoothstep(.107,.123,q.x);
        }
        // No corner lift or smile lines at rest.
        // A little more blood in the thinner upper vermilion and
        // diffuse pink translucence on the lower roll.
        let lowerRoll=1.-smoothstep(-.0038,.0014,mouth);
        let lipTone=mix(vec3f(1.013,1.116,1.129),vec3f(.961,1.029,1.114),lowerRoll);
        a*=mix(WHITE,lipTone,lips);
        let ridgelets=.42+.47*minute.g+.23*sin(3811.*q.z+3.1*small.g+141.*mouth);
        let bow=exp(-s2((mouth+.00371)/.00227))*exp(-s2(z/.0164));
        radiance+=lips*prm.x*bow*vec3f(.0097,.0056,.0081)*ridgelets;
        let cheek=exp(-s2((z-.038)/.014)-s2((h-1.517)/.017));
        a*=mix(WHITE,vec3f(1.042,1.059,1.079),fullness*cheek*prm.x);
        let ridge=exp(-s2((z-.034)/.017)-s2((h-1.556)/.012));
        a*=mix(WHITE,vec3f(1.067,1.111,1.142),ridge*prm.x);
        let edgeLine=1.5903+.00232*tanh(q.z*158.)-.028*smoothstep(.034,.071,z);
        let shadeLine=smoothstep(-.012,.011,q.y-edgeLine+.003*(fine.g-.5));
        a*=1.-.623*shadeLine*prm.x*smoothstep(.089,.114,q.x)*region;
        // @solo
        a*=1.-.362*lips*crease;
        // @end
        a*=.917+minute.z*.168;
        // A broad root shadow supports the finer brow strands where
        // projected legibility is less than a pixel.
        let uBrow=(z-mix(.0122,.0141,prm.x))/mix(.0494,.0443,prm.x);
        let riseM=.01034+.00231*sin(2.81*uBrow)-.00139*smoothstep(.71,1.,uBrow);
        let riseF=.01219+.00654*sin(2.53*uBrow)-.00172*smoothstep(.84,1.,uBrow);
        let rise=mix(riseM,riseF,prm.x)+sign(q.z)*(.00024+.00033*uBrow);
        let width=(.00387-.00121*prm.x)*(1.-.49*sat(uBrow));
        let fa=exp(-s2((h-1.57371-rise)/width))*smoothstep(-.036,.218,uBrow)
                *(1.-smoothstep(.82,1.08,uBrow))*smoothstep(.083,.121,q.x);
        a*=1.-fa*(.397-.231*prm.x);
        let glabella=exp(-s2((h-1.5838)/.0124)-s2((z-.0185)/.0161));
        let jowl=exp(-s2((h-1.49)/.0318)-s2((z-.053)/.024));
        a*=1.+prm.x*smoothstep(.039,.108,q.x)*(.166*glabella+.073*jowl);

        // Absorption in the vestibules and the narrow plane where
        // the nasal wing joins the cheek. These are geometric hollows.
        let hx=(h-1.57371)*1000.;
        let alar=(z*1000.-mix(9.46,8.34,prm.x));
        let passage=hx+mix(43.34,45.47,prm.x)-.197*alar;
        let entry=exp(-s2(alar/4.67)-s2((passage+.623)/2.123));
        let shaft=mix(.1566,.1576,prm.x)-q.x;
        let recess=smoothstep(-.0014,.0058,shaft)*smoothstep(.109,.138,q.x);
        a*=mix(WHITE,vec3f(.114,.031,.013),sat(.992*entry*recess));

        // Thin conjunctiva just inside the tarsal margin. A continuous
        // crease rolls into each canthus, then into the lower tear duct.
        let lid=(z-.0329)/.0141;
        let foldHeight=mix(6.31,8.23,prm.x)-5.27*s2(lid+.041);
        let lidMask=(1.-smoothstep(.75,1.31,abs(lid)))*smoothstep(.096,.124,q.x);
        let upperFold=exp(-s2((hx-foldHeight)/1.01))*lidMask;
        let reflectedArc=hx+6.1-2.65*s2(lid-.029);
        let subLid=exp(-s2((reflectedArc+.348)/1.77))*lidMask;
        let canthus=exp(-s2((lid+.944)/.287)-s2((hx+2.68)/2.23))*smoothstep(.108,.124,q.x);
        let socket=exp(-s2((hx+2.)/15.04)-s2(lid/1.641))*smoothstep(.086,.119,q.x);
        let topOrb=exp(-s2((hx-5.8)/6.7)-s2((lid+.11)/1.34))*smoothstep(.098,.121,q.x);
        let nadir=exp(-s2((hx+10.71-2.57*s2(lid))/4.41)-s2(lid/1.26))*smoothstep(.09,.119,q.x);
        let pad=exp(-s2((hx+7.13-1.6*s2(lid))/1.37)-s2(lid/.86))*smoothstep(.094,.118,q.x);
        let cave=sat(.166*socket+.179*topOrb+.127*nadir);
        a*=mix(WHITE,vec3f(.781,.673,.557),cave);
        let mantle=exp(-s2((hx-foldHeight+1.431)/2.981))*lidMask;
        let lidOpen=1.-mix(c.aux[4].x,c.aux[4].y,prm.x);
        let shade=mix(vec3f(.623,.52,.479),vec3f(.812,.696,.661),prm.x);
        a*=1.-(.064+.325*lidOpen)*upperFold+.033*pad;
        a*=mix(WHITE,shade,mantle*lidOpen);
        a*=mix(WHITE,vec3f(1.039,.723,.647),subLid*.271+canthus*.397);
        // Where each roll lifts from the globe, the thin skin sees
        // reflected light. The low point sits below the pupil.
        let lidLight=exp(-s2((reflectedArc+.611)/1.087))*lidMask;
        a*=1.+lidLight*.127;
        let sulcus=exp(-s2((hx-7.)/5.13)-s2((lid+.723)/.561))*smoothstep(.107,.123,q.x);
        a*=1.-.231*sulcus*(1.-prm.x);
        let blush=exp(-s2((hx+36.)/23.)-s2((z-.031)/.041))*smoothstep(.071,.109,q.x);
        a*=mix(WHITE,vec3f(.961,.951,1.007),blush);
        // Pink and brown root pigment lie underneath the vermilion.
        let border=exp(-s2(mouth/.0116)-s2(z/.025))*smoothstep(.121,.138,q.x);
        a*=mix(WHITE,vec3f(.976,.943,.987),border);
        // Thin epithelium just below the lid, with a warmer lower orbit.
        let softRim=exp(-s2((hx+7.76-1.4*s2(lid))/2.97)-s2(lid/1.211));
        let malarLift=smoothstep(.094,.119,q.x)*softRim;
        a*=mix(WHITE,vec3f(.967,.939,.917),malarLift);
        let cheekbed=exp(-s2((hx+25.)/18.)-s2((z-.048)/.019));
        a*=1.-.047*cheekbed*smoothstep(.032,.119,q.x);
        let cooler=smoothstep(.043,.107,q.x)*region;
        a*=mix(WHITE,mix(vec3f(.971,.954,1.029),vec3f(1.084,1.123,1.138),prm.x),cooler);
        n=dermalNormal(original,p,mapUv,(dermis.xy-.5)*.406*region);
        n=dermalNormal(n,p,localST,(minute.xy-.5)*(.209+.084*hand));
        n=normalize(n+.027*(pore.rgb-.5)+.011*d);
        let dew=smoothstep(.68,.92,small.g+.33*(pore.r-.5));
        r=clamp(.651-.282*oil+.087*(minute.w-.5)+.041*(detail.r-.5),.338,.746);
        r=mix(r,.197,.57*wet*dew+.21*wet+.176*lips);
        let shine=exp(-s2((mouth+.00381)/.00163))*lips*.196;
        r=mix(r,.221,.51*shine);
        let forehead=exp(-s2((hx-33.)/21.)-s2(z/.059));
        let spec=sat(.937*blush+.879*forehead+.864*border+.39*cheekbed+.34*malarLift);
        r=mix(r,clamp(.507-.199*oil+.087*(minute.w-.5),.316,.566),spec);
        r=mix(r,.763,crease*lips);
        r=mix(r,.68,fa);
        r=mix(r,max(r,.501),wingSide*.54);
        // Keep the small crest of the alar wing matte. The bright
        // highlight belongs on the broad upper surface of the tip.
        let filmEase=exp(-s2((hx+41.)/8.9)-s2((z-.0081)/.011));
        r=mix(r,max(r,.583+.041*minute.w),filmEase*prm.x*smoothstep(.115,.145,q.x));
        // @closeup
        r=mix(r,max(r,.561),.817*fullness*nose*prm.x);
        // @end
        let edgeZ=(z-.0329)/.014;
        let edgeY=1.57371+mix(-.00513,-.00579,prm.x)+.0023*s2(edgeZ);
        let tear=exp(-s2((h-edgeY)/.00059))*(1.-smoothstep(.76,1.026,abs(edgeZ)))
                 *smoothstep(.122,.129,q.x);
        a*=mix(WHITE,vec3f(.971,.729,.658),tear);
        // @closeup

        r=mix(r,.219,tear);
        let curve=exp(-s2((mouth+.0047)/.0027))*lips*prm.x;
        r=mix(r,.261,.353*curve);
        r=mix(r,.443,.39*fullness*highCheek);
        let light=vec3f(.149,.132,.118);
        radiance+=light*tear*(.181+.197*fine.r);
        // @solo
        r=mix(r,.277,tear);
        // @end
        translucence=mix(.21+.437*hand+.176*heel,dermis.z,region);
        if c.eye.w<8.5 && wet>.0 {
            // Grazing starlight from the disc and its reflection catches
            // the water film. The meniscus follows the pool at y=21 mm.
            let blue=vec3f(.469,.726,1.121);
            let gold=vec3f(1.47,.649,.287);
            let bounce=sat(.21-.59*n.y+.37*n.z);
            let sky=normalize(vec3f(.218,.388,-.907));
            let skyHit=pow(sat(dot(normalize(v+sky),n)),78.);
            let pondHit=pow(sat(dot(normalize(v+sky*vec3f(1.,-1.,1.)),n)),39.);
            let beads=smoothstep(.531,.823,.31*fine.r+.69*pore.b);
            let skinRim=pow(1.-sat(dot(v,original)),2.84);
            let line=exp(-s2((p.y-.021+.00093*(fine2.r-.5))/.00134));
            let sole=(1.-smoothstep(.012,.034,q.y))*heel;
            let coat=wet*(1.-smoothstep(3.21,8.5,c.eye.w));
            let copper=gold*(.051*sole*bounce+.127*skinRim+.234*skyHit);
            let reflected=blue*(.037*bounce+.114*skinRim+.14*line+.287*pondHit);
            radiance+=coat*(copper+reflected)*(.431+.79*beads+.26*fine.g);
            a*=1.+sole*.164;
            r=mix(r,.218,.549*coat);
        }
        if prm.x<.5 && q.y>.692 && q.y<1.173 && z>.194 {
            // Same anatomical coordinate system as the sculpted extensor
            // fan. Cooler pigment over the vein, warmth on the elbow and
            // metacarpals. Fade the tiny creases on the palm side.
            let delta=(vec3f(q.xy,z)-vec3f(-.009,1.074,.289))*1000.;
            let x=dot(delta,vec3f(.934649,.355573,0.));
            let y=dot(delta,vec3f(-.328237,.862795,-.384506));
            let radial=dot(delta,vec3f(-.13672,.359378,.923122));
            let ridge=x+7.+.107*(y+145.)+2.7*sin(.122*y)+1.1*sin(.279*y);
            let vessel=exp(-s2(ridge/3.3)-s2((y+119.)/87.))*smoothstep(8.,34.,radial);
            let tip=exp(-s2((y+2.)/34.))*(1.-smoothstep(-36.,12.,x));
            let hinge=y+2.7-.194*radial+1.23*sin(.136*radial);
            let creases=exp(-s2(hinge/1.53))+.351*exp(-s2((hinge-5.)/1.3));
            let fold=smoothstep(23.,47.,x)*creases;
            let handp=(vec3f(q.xy,z)-vec3f(.061,.89,.371))*1000.;
            let w=dot(handp,vec3f(.918283,.374112,.129599));
            let dep=dot(handp,vec3f(.301267,-.872636,.384375));
            let back=smoothstep(1.,9.,dot(handp,vec3f(-.256892,.313922,.914035)));
            let knuckle=exp(-s2((dep-96.)/16.))*back;
            let track=w+11.7-.141*dep+2.28*sin(.126*dep)+1.4*sin(.31*dep);
            let line=exp(-s2(track/2.95)-s2((dep-29.)/70.))*back;
            let capillary=tex(vec2f(.017*w,.033*dep));
            a*=mix(WHITE,vec3f(.844,.954,1.03),(.49+.44*capillary.b)*max(vessel,line));
            a*=mix(WHITE,vec3f(.961,.792,.758),max(tip,knuckle)*(.72+.38*capillary.g));
            a*=1.-.141*fold;
            r=clamp(r+.104*tip-.08*knuckle,.31,.76);
        }
        if prm.x<.5 && hand>.0 && q.y>.583 {
            let nail=travellerNail(q);
            a*=mix(WHITE,vec3f(1.04,.809,.86),nail.x);
            a*=1.+.282*nail.y-.155*nail.z;
            r=mix(r,.286,nail.x);
            n=normalize(mix(n,original,.731*nail.x));
        }
        if prm.x<.5 && q.y>1.427 {
            // Under the frontal hairline the skin is in partial shade.
            let scalp=1.569+.067*smoothstep(.062,.127,q.x)
                        -.005*exp(-s2((q.z-.006)/.011))+.003*sin(171.*q.z+2.7*q.x);
            let edge=smoothstep(-.008,.011,q.y-scalp+.004*(fine.g-.5));
            let growth=edge*smoothstep(.052,.073,q.x)*(1.-smoothstep(.072,.081,z))
                       *smoothstep(1.568,1.601,q.y);
            a*=1.-.581*growth;
            let chinY=mix(1.485,1.525,smoothstep(.011,.059,z))+.049*smoothstep(.057,.072,z);
            let beardLine=q.y-chinY+.009*(fine.r-.5);
            let beard=(1.-smoothstep(-.009,.008,beardLine))*smoothstep(.043,.069,q.x)
                        *(1.-smoothstep(.071,.083,z))*smoothstep(1.428,1.454,q.y);
            let lip=smoothstep(.131,.147,q.x)*(1.-smoothstep(.024,.037,z))
                    *smoothstep(1.506,1.513,q.y+.24*z)*(1.-smoothstep(1.517,1.526,q.y+.432*z));
            let tuft=exp(-s2((q.y-1.4873)/.0059)-s2(z/.0136))*smoothstep(.114,.145,q.x);
            let amount=max(max(.663*beard,1.088*lip),1.12*tuft)*(.174+.191*pore.g)*(1.-lips);
            let ash=vec3f(.061,.039,.028)*(.61+1.14*fine2.g);
            a=mix(a,ash,amount);
            r=mix(r,.758,amount);
        }
        if c.fx.w<=28. {
            // Sun and wind hit the upper cheek and bridge. A scattering of
            // freckles, tiny grains of dust, damp temples and a chapped lip
            // stay attached to the original rest coordinates through the stride.
            let wind=smoothstep(.082,.133,q.x)*region;
            let sunburn=exp(-s2((h-1.553)/.016)-s2((z-.045)/.022))
                       +.81*exp(-s2((h-1.542)/.012)-s2(z/.016));
            let patina=tex(uvf*4.29+.17*minute.zy);
            let grit=tex(uvf*12.7+.033*patina.rg);
            let dust=smoothstep(.714,.899,grit.x*.57+patina.y*.43);
            let cold=select(.0,1.,c.fx.w==14. || c.fx.w==15.);
            let warmth=(.56+.57*cold)*wind*sunburn;
            let dots=smoothstep(.699,.82,grit.z*.62+minute.z*.38);
            a*=mix(WHITE,vec3f(1.097,.914,.912),warmth);
            a*=mix(WHITE,vec3f(.872,.811,.768),wind*(dust+.46*dots)*(1.-lips));
            // Narrow irregular strands soften the border at each sideburn.
            let whiskers=exp(-s2((h-1.507)/.031)-s2((z-.061)/.016));
            a*=1.-.081*whiskers*wind*(.43+.75*patina.z);
            let damp=smoothstep(.564,.793,.57*patina.z+.43*grit.y);
            r=mix(r,.317,.44*damp*wind*(1.-lips));
            r=mix(r,.61,.189*wind*lips);
        }
    }
    if tag==101. {
        let centre=mix(vec3f(.12182,1.57371,.03292),vec3f(.1202,1.53321,.03283),prm.y);
        let t=c.eye.w;
        // @closeup
        let glance=-.00161*(smoothstep(210.14,210.57,t)-smoothstep(214.72,216.76,t)+smoothstep(220.46,220.96,t)*(1.-smoothstep(222.041,222.65,t)));
        let soft=mix(.000812*c.aux[2].w,(.00084+.00069*smoothstep(220.34,220.63,t)-.000296*smoothstep(220.76,221.03,t)+.00069*smoothstep(221.38,221.61,t))*c.aux[4].w,prm.y);
        // @solo
        let glance=-.00217*(smoothstep(210.14,210.57,t)-smoothstep(214.72,216.76,t)+smoothstep(220.46,220.96,t)*(1.-smoothstep(222.041,222.65,t)));
        let soft=mix(.000812*c.aux[2].w,.00096*c.aux[4].w,prm.y);
        // @end
        let close=mix(c.aux[4].x,c.aux[4].y,prm.y);
        let gaze=.000217*tanh(4.1*sin(t*3.128))+.000173*sin(t*1.775);
        // @closeup
        var shift=vec2f(gaze+glance-.00023*prm.x,
                        .00016*sin(t*4.57)+soft-.00131*c.aux[3].w-.00108);
        if t>211.97 {
            let there=max(smoothstep(216.616,216.813,t)*(1.-smoothstep(220.513,220.712,t)),smoothstep(222.074,222.268,t));
            let near=smoothstep(214.501,214.704,t)*(1.-smoothstep(218.611,218.874,t));
            let convergence=.000059+.000486*mix(1.-there,near,prm.y);
            let pair=mix(c.aux[2].xy,c.aux[3].xy,prm.y)-vec2f(convergence*prm.x,.0);
            shift=mix(shift,pair,smoothstep(211.97,212.25,t));
        }
        // @solo
        let shift=vec2f(gaze+mix(glance,.00023,prm.y)-.00053*prm.x,
                        .00016*sin(t*4.57)+soft-.00131*c.aux[3].w-.00056*(1.-prm.y));
        // @end
        // Small coordinated saccades precede each larger turn of the head.
        // Tighter convergence while following the flame at arm's length.
        let horizon=smoothstep(9.47,9.81,t)*(1.-smoothstep(11.62,12.77,t));
        let glanceDown=smoothstep(28.83,29.24,t)*(1.-smoothstep(29.81,31.12,t));
        let torch=smoothstep(30.04,31.31,t)*(1.-smoothstep(35.73,37.11,t));
        let water=1.-smoothstep(1.96,2.77,t);
        let first=smoothstep(2.07,2.49,t)*(1.-smoothstep(4.09,4.84,t));
        let look=vec2f(.00101*first+.00041*horizon+.00037*torch-.00081*torch*prm.x,
                       .00074*horizon+.00084*first-.00119*water-.0037*glanceDown-.00153*torch);
        // Carry the iris on the rotating globe. Project its circular
        // limbus in a local tangent frame to foreshorten a sideways look.
        let point=q-centre*vec3f(1.,1.,prm.x);
        var turn=shift+look;
        // @closeup
        let head=things[s.id-u32(mo.w)+4u].m;
        let observer=normalize((vec4f(v,.0)*head).xyz);
        let oblique=1.-sat(observer.x);
        turn.y+=.00029+.000301*prm.y;
        // @end
        turn.x+=(.000164-.000061*prm.y)*prm.x;
        let eyeAxis=normalize(vec3f(sqrt(max(.000046,.0001468944-dot(turn,turn))),turn.y,turn.x));
        let lateral=normalize(cross(eyeAxis,vec3f(.0,1.,.0)));
        let upward=cross(lateral,eyeAxis);
        // @closeup
        // Trace the view direction through the corneal dome to an iris
        // set behind it. The scleral transition stays on the globe.
        let cap=smoothstep(.00979,.01212,point.x);
        let front=point+vec3f(.000613*cap,.0,.0);
        let normal=normalize(front-vec3f(.0039*cap,.0,.0));
        let ray=refract(-observer,normal,1./1.376);
        let depth=.00963-.00352*oblique*oblique;
        let dist=clamp((dot(front,eyeAxis)-depth)/max(.21,-dot(ray,eyeAxis)),.0,.00817);
        let plane=front+dist*ray;
        let offset=vec2f(dot(lateral,plane),dot(upward,plane));
        // @solo
        let offset=vec2f(dot(lateral,point),dot(upward,point));
        // @end
        let uvEye=offset/mix(.00584,.005972,prm.y);
        let rr=length(uvEye);
        let irisUV=vec2f(.25+.5*prm.y,.5)+clamp(uvEye,vec2f(-2.31),vec2f(2.31))/vec2f(9.4,4.7);
        let detailEye=textureSampleBias(portraits,linearAtlas,irisUV,5,-.813);
        let iris=(1.-smoothstep(.913,1.088,rr))*smoothstep(.006,.009,dot(point,eyeAxis));
        let dusk=.039*(1.-smoothstep(27.1,29.3,t));
        let pupil=1.-smoothstep(.246,.309,rr+.024*c.aux[3].w+.011*prm.y-dusk+.037*(detailEye.r-.43));
        let stroma=.41+1.431*detailEye.r;
        let ochre=vec3f(.119,.093,.041);
        let slate=vec3f(.069,.083,.101);
        let hazel=mix(vec3f(.103,.128,.143),ochre,.643*(1.-smoothstep(.379,.622,rr)));
        let tint=select(hazel,slate,prm.y<.5);
        let irisLight=1.079-.323*uvEye.y;
        let eyeColor=tint*stroma*(1.-.494*detailEye.g)+.217*detailEye.b*ochre;
        let pupilColor=mix(eyeColor*irisLight*(1.-.13*(1.-smoothstep(38.,39.,t))),vec3f(.0047,.0049,.0057),pupil);
        // @closeup
        let white=mix(vec3f(.397,.371,.36),mix(vec3f(.466,.439,.432),vec3f(.531,.507,.491),prm.y),smoothstep(211.,216.,t))
                 *mix(WHITE,vec3f(.94,.56,.48),detailEye.a);
        let apertureX=point.z*prm.x;
        let canthus=1.-smoothstep(-.0142,-.0083,apertureX);
        let outerEye=smoothstep(.0071,.0131,apertureX);
        let profileShade=1.-.03*smoothstep(.22,.72,oblique);
        let vascular=mix(white,vec3f(.493,.196,.131),.393*canthus+.413*outerEye);
        let veinTint=exp(-s2((point.y+.00271)/.00138))*canthus;
        let shadeFold=exp(-s2((apertureX+.00921)/.000711));
        let plica=(1.-smoothstep(-.01069,-.00834,apertureX));
        let rose=mix(vec3f(.549,.243,.201),vec3f(.431,.151,.117),plica);
        let vascularFold=mix(vascular,rose,sat(plica*.91+.41*veinTint));
        let wet=vascularFold*profileShade*(1.-.241*shadeFold);
        let rim=exp(-s2((rr-.977)/.118));
        let irisGlow=smoothstep(212.,218.,t)*(.068+.161*prm.y);
        let lens=mix(wet,pupilColor*(1.+irisGlow+.16*oblique),iris)*(1.-.113*rim);
        let wetCorner=smoothstep(.00903,.0134,apertureX);
        let eyeball=mix(lens,vec3f(.326,.193,.144),wetCorner*.766);

        // @solo
        let white=vec3f(.43,.391,.369)*mix(WHITE,vec3f(.94,.56,.48),detailEye.a);
        let eyeball=mix(white,pupilColor,iris);
        // @end
        // The top lashes cast a veil onto the sclera as the aperture
        // narrows. Keep its axis stationary while the pupil tracks.
        let lidX=(point.z*prm.x-.00038)/.0138;
        let arch=mix(.00432,.00511,prm.y)-.00639*s2(lidX);
        let upperGap=arch-point.y-close*(.00636+.0024*prm.y);
        let lowerGap=point.y+mix(.00558,.00599,prm.y)-.00261*s2(lidX);
        let topShadow=(.361+.649*smoothstep(-.00046,.00447,upperGap))
                     *(.964+.036*smoothstep(.00003,.00174,lowerGap))
                     *mix(.92+.079*iris,1.,smoothstep(26.,29.,t));
        let edge=1.-.087*smoothstep(.68,.977,abs(lidX));
        let flash=length(uvEye-vec2f(.279,.223));
        let second=length(uvEye+vec2f(.27,.554));
        // @closeup
        let streak=length((uvEye-vec2f(.188,.246))*vec2f(.66,1.81));
        let profile=exp(-s2(length((uvEye-vec2f(.813,.179))*vec2f(.651,1.))/.121));
        let third=length(uvEye-vec2f(-.043,.197));
        let fourth=length(uvEye-vec2f(-.374,.107));
        let glint=.071*profile*(1.-prm.y)+.801*exp(-s2(flash/.084))+.111*exp(-s2(streak/.128))
                 +.031*exp(-s2(second/.081))+.472*exp(-s2(third/.044))+.237*exp(-s2(fourth/.104));
        // @solo
        let glint=exp(-s2(flash/.131))+.24*exp(-s2(second/.091));
        // @end
        // @closeup
        // The ocean is in front of both travellers. Keep a little
        // returning skylight in the eyes as the sun moves behind them.
        let coast=smoothstep(218.,224.2,t);
        let halfLight=smoothstep(-.457,.093,uvEye.y);
        let cloud=exp(-s2(length((uvEye-vec2f(-.22,.27))*vec2f(.522,1.71))/.26));
        let blue=vec3f(.122,.185,.294);
        let sunset=mix(vec3f(.132,.172,.208),vec3f(.192,.138,.106),prm.y);
        let sea=(blue*.031*halfLight+sunset*.17*cloud)*(1.-close);
        let reflection=eyeball*mix(vec3f(.61,.71,.83),sunset,.38+.39*iris)*(1.-pupil);
        // The small copper leaves stay inside the iris. As he closes
        // his eyes the diaphragm narrows towards the pupil edge.
        let apertureEase=smoothstep(137.43,138.72,t)*(1.-smoothstep(156.13,157.41,t));
        let leafPhase=.25*sin(2.1*t)+1.71*close+atan2(uvEye.y,uvEye.x);
        let blade=fract(leafPhase*1.432394+.573*rr);
        let tip=rr-(.601-.144*close+.033*blade);
        let line=exp(-s2(tip/.028))+.53*exp(-s2((rr-.866)/.018));
        let cut=exp(-s2((blade-.141)/.056))*(1.-smoothstep(.0,.277,abs(rr-.674)));
        let goldIris=vec3f(.531,.297,.097)*(.919*line+.413*cut);
        let caustic=exp(-s2(length(uvEye-vec2f(-.47,-.37))/.062));
        let inner=(goldIris+vec3f(.094,.647,.94)*caustic)*(1.-close)*apertureEase;
        // Reflection of the horizon and of the wing. These move with
        // the eye's angle to the lens instead of riding the iris texture.
        let band=uvEye.y-.249-.186*observer.y-.041*prm.x;
        let drift=uvEye.x+.473-.198*observer.z;
        let coastSky=exp(-s2((band+.139*drift+.063*drift*drift)/.164))*exp(-s2(drift/.393));
        let wetline=exp(-s2((band+.957-.061*s2(uvEye.x))/.079))*exp(-s2((uvEye.x-.321)/.463));
        let reflected=vec3f(.037,.059,.089)*coastSky+vec3f(.109,.094,.069)*wetline;
        let flashPoint=vec2f(-.417+.211*observer.z,-.259+.157*observer.y);
        let wing=exp(-s2(length(uvEye-flashPoint)/.104));
        let echo=vec3f(.076,.326,.494)*wing+.079*hazel*coastSky;
        let early=1.-smoothstep(29.,34.,t);
        let humid=early*(.133*eyeball+vec3f(.008,.011,.014)*iris)*(1.-.913*pupil);
        let film=reflected*(.61+.17*early)+.519*prm.y*echo+humid;
        let corner=(vec3f(.081,.033,.03)*canthus+vec3f(.123,.057,.042)*wetCorner)*(1.-close);
        let rimBounce=exp(-s2((lowerGap-.000769)/.00146));
        let meniscus=exp(-s2((apertureX+.0097)/.000314)-s2((point.y+.00287)/.000317));
        let rimLight=(vec3f(.097,.071,.061)*rimBounce*(1.-.853*iris)
                    +vec3f(.391,.277,.189)*meniscus)*(1.-close);
        let foldShade=exp(-s2((upperGap-.00046)/.001391));
        let underLid=1.-.571*foldShade*(.331+.439*canthus+.15*outerEye)*(1.-close);
        let shineSea=vec3f(.012,.017,.024)*(.71+.41*uvEye.y);
        let highWater=(eyeball*.166+shineSea*(1.-.89*pupil))*(1.-close);
        let wetCornea=exp(-s2((uvEye.y+.479)/.32)-s2(uvEye.x/.483))*iris;
        let iridescence=vec3f(.019,.021,.024)*wetCornea*(1.-pupil)*(1.-close);
        let eyeOut=inner+iridescence+moistEyeLight(p,n,v,eyeball*topShadow*edge*underLid,close,glint)
                 +coast*(reflection*.189*topShadow+sea*.716+.049*eyeball+highWater)*underLid
                 +film*(1.-close)+corner+rimLight;
        // @solo
        let eyeOut=moistEyeLight(p,n,v,eyeball*topShadow*edge,close,glint);
        // @end
        return GBuffer(vec4f(min(eyeOut,vec3f(87.)),.0),vec4f(n*.5+.5,.117));
    }
    if tag==100. && c.eye.w>140.58 && c.eye.w<143.77 && q.x>.116 {
        // A constellation glimpsed through the closed upper lid. The
        // finest points fade before he opens his eyes. The broad spill
        // is filtered by skin and leaves the lower lash line dark.
        let pulse=smoothstep(140.58,141.62,c.eye.w)*(1.-smoothstep(142.74,143.77,c.eye.w));
        let hold=pulse*smoothstep(.84,.997,c.aux[4].x);
        let xy=vec2f(abs(q.z)-.03292,q.y-1.5737);
        let a=xy-vec2f(.00186,.00557);
        let b=xy-vec2f(-.00251,.00524);
        let d=xy-vec2f(.00528,.00568);
        let core=exp(-s2(length(a)/.000404));
        let point=exp(-s2(length(b)/.000284))+.56*exp(-s2(length(d)/.000256));
        let ember=exp(-s2(length(a)/.00146))+.63*exp(-s2(length(b)/.00113));
        let vein=exp(-s2(length((xy-vec2f(.00042,.00551))*vec2f(.33,1.))/.00238));
        let light=vec3f(.487,.318,.142)*(core+.64*point);
        radiance+=hold*(light+vec3f(.098,.021,.009)*(.656*ember+.42*vein));
    }
    // @closeup

    if tag==122. && s.ao>1.5 {
        let az=abs(q.z)-.0329;
        let wet=pow(sat(dot(normalize(v+normalize(vec3f(.7,.47,.71))),n)),24.);
        let blink=mix(c.aux[4].x,c.aux[4].y,prm.x);
        let ripple=exp(-s2((az-.00224)/.00127))+.63*exp(-s2((az+.0047)/.00171));
        var liquid=vec3f(.263,.126,.091)*(.794+.191*sat(dot(n,v)));
        if s.ao>5.5 {
            // Hydrated lower eyelid. Under the fine thread of wet light
            // the colour approaches the surrounding warmer dermis.
            let surfaceArc=sat(s.ao-6.);
            let clear=exp(-s2((surfaceArc-.378)/.121));
            let smallRidges=.041*sin(4901.*az+surfaceArc*.659);
            let flush=vec3f(.461,.236,.192);
            let rim=vec3f(.541,.272,.219);
            liquid=mix(flush,rim,smoothstep(.23,.89,surfaceArc))*(.823+.173*prm.x);
            liquid+=clear*(.183*wet+.238*ripple+.063)*vec3f(1.,.959,.887);
            liquid*=.91+smallRidges+.149*sat(dot(n,v));
        }
        let direct=clamp(dot(levelProbe(original),vec3f(.413,.51,.077)),.041,.371);
        let ambient=.617+.776*direct;
        let covered=mix(liquid*ambient,vec3f(.217,.084,.067),smoothstep(.619,.961,blink));
        return GBuffer(vec4f(covered,.0),vec4f(n*.5+.5,.148));
    }
    // @end
    if tag==122. {
        let light=levelProbe(original)+vec3f(.19);
        // @closeup
        let asleep=mix(c.aux[4].x,c.aux[4].y,prm.x);
        let fade=smoothstep(.57,.98,asleep);
        let tint=mix(a,mix(vec3f(.081,.042,.026),vec3f(.153,.081,.057),prm.x),fade);
        let pigment=tint*(.27+.53*light)+select(ZERO,vec3f(.153,.074,.048),s.ao<.75);
        let tissue=smoothstep(.0421,.0481,abs(q.z))*prm.x;
        let shade=mix(pigment,vec3f(.194,.079,.053),.69*tissue);
        // @solo
        let shade=a*(.27+.53*light);
        // @end
        return GBuffer(vec4f(shade,.0),vec4f(n*.5+.5,.813));
    }
    if tag==103. && prm.x>=2. {
        // The winding direction is independent of historical whiskers,
        // which still have a constant, longitudinal tangent per fibre.
        if s.uv.x<2604864. {
            let code=floor(s.uv.y/65536.);
            let id=u32(code)/14u;
            let pole=id%6u;
            let extent=select(select(1.02,2.23,id>=6u),4.77,id>=12u);
            // New shafts use two zero-weight joint slots for a continuous
            // 8-bit transverse coordinate. Older cached shafts had seven.
            let packed=s.uv.x<2588671.;
            let u=select((s.uv.x-2588672.)/16128.,(s.uv.x-2490368.)/32640.,packed);
            let w=(s.uv.y-code*65536.-126.)/65280.;
            let shrink=select(0.,.65,packed);
            let folded=(vec2f(u,w)*2.-1.)*extent/(1.+shrink*extent);
            let st=folded/(1.-shrink*abs(folded));
            let rr=dot(st,st);
            let dir=vec3f(select(1.,-1.,pole>=3u)*(1.-rr),2.*st)/(1.+rr);
            let axis=pole%3u;
            let localDir=select(select(dir,dir.zxy,axis==1u),dir.yzx,axis==2u);
            let head=things[s.id-u32(mo.w)+4u].m;
            let tangent=normalize((head*vec4f(localDir,0.)).xyz);
            let blonde=prm.z== -91.;
            let variation=f32(u32(code)%14u)/13.;
            let pigment=ob.pigment.rgb*select(.673+.637*variation,.892+.219*variation,blonde);
            let side=smoothstep(.028,.073,abs(q.z));
            let edge=select(1.643,1.612,blonde)-side*select(.052,.059,blonde);
            let roots=smoothstep(.051,.114,q.x)*(1.-smoothstep(-.006,.019,q.y-edge));
            let regrowth=select(vec3f(.064,.037,.023),vec3f(.361,.217,.113),blonde);
            let color=mix(pigment,regrowth*(.84+.27*variation),.336*roots);
            let exposed=smoothstep(1.556,1.666,q.y);
            let wash=mix(vec3f(.433,.327,.197),vec3f(.653,.702,.661),exposed);
            let pinned=smoothstep(.03,.121,q.x)*(1.-smoothstep(1.603,1.636,q.y));
            let blondeWash=mix(vec3f(1.04,1.09,1.09),vec3f(.892,.846,.788),pinned);
            let sideLight=smoothstep(-.023,.024,q.x)*smoothstep(1.513,1.584,q.y);
            let top=smoothstep(.053,.102,q.x)*(1.-smoothstep(.047,.079,abs(q.z)));
            let value=.394+.236*sideLight-.212*top+.331*roots;
            let ash=blondeWash*vec3f(1.04,1.051,1.087)*value;
            let contrast=select(.513,.787,blonde);
            let tint=select(wash,ash,blonde)*mix(contrast,1.142,smoothstep(.611,.963,ao));
            // A thicker optical fibre represents several real hairs. Fine
            // striations follow the transverse direction of its cuticle.
            // At a distance the high frequencies integrate to unity.
            let radial=q-vec3f(.039,select(1.582,1.5415,blonde),0.);
            let across=cross(localDir,radial);
            let localAcross=across*inverseSqrt(.0009+dot(across,across));
            let phase=dot(normalize(s.n),(head*vec4f(localAcross,0.)).xyz);
            let convergence=1.-smoothstep(.043,.185,fwidth(phase));
            let striae=.247*sin(44.13*phase+variation*13.)+.116*cos(76.4*phase-variation*5.);
            let body=tint*fibreLight(p,original,tangent,v,color,rand,ao,select(1.,2.,blonde));
            let fiber=body*(1.+convergence*striae);
            // Optical depth and transmission are already integrated for
            // these bundles. Letting each hair occlude the next again in
            // the screen-space bounce turns a pale lock into black wire.
            return GBuffer(vec4f(min(fiber,vec3f(88.)),-.0001),vec4f(original*.5+.5,.628));
        }
        let code=u32(s.uv.y)>>8u;
        let angle=(f32((code>>8u)&255u)/255.-.5)*TAU;
        let altitude=(f32(code&255u)/255.-.5)*PI;
        let strand=fract(f32(code)*.904163);
        let raw=vec3f(cos(altitude)*cos(angle),sin(altitude),cos(altitude)*sin(angle));
        let bone=things[s.id-u32(mo.w)+4u].m;
        let tangent=normalize((bone*vec4f(raw,0.)).xyz);
        // @closeup

        let edge=1.592+.00253*tanh(q.z*158.)-.028*smoothstep(.034,.071,abs(q.z));
        let fineRoots=prm.y*smoothstep(.088,.115,q.x)*(1.-smoothstep(-.006,.005,q.y-edge));
        let roots=vec3f(.358,.136,.083)*(1.+.117*fine.g);
        var color=mix(a*(.788+.282*strand),roots,.623*fineRoots);
        if c.fx.w==41. {
            let peak=exp(-s2((q.z-.006)/.011));
            let brow=1.573+.063*smoothstep(.062,.127,q.x)-.005*peak+.003*sin(171.*q.z+2.7*q.x);
            let soft=smoothstep(.085,.124,q.x)*(1.-smoothstep(-.006,.012,q.y-brow));
            let chestnut=vec3f(.498,.267,.133)*(.773+.33*strand);
            color=mix(color,chestnut,soft*.67);
        }

        // @solo
        let color=a*(.788+.282*strand);
        // @end
        let fiber=fibreLight(p,original,tangent,v,color,rand,ao,.0);
        return GBuffer(vec4f(min(fiber,vec3f(88.)),.0),vec4f(original*.5+.5,.648));
    }
    if tag==103. && prm.x<.5 && (prm.y>.5 || c.eye.w>86.) {
        // Facial hairs form a soft, matte layer. Avoid a hard specular dot
        // per strand in a two-metre portrait, especially on the chin.
        let up=sat(.49+original.y*.38);
        let room=mix(c.horizon.xyz,c.sky.xyz,up)*(.236+.32*up)+levelProbe(original);
        let shade=a*(room*c.key.w*ao+.273+sat(.44+.51*dot(original,c.sun.xyz))*c.key.rgb*.19);
        return GBuffer(vec4f(shade,.0),vec4f(original*.5+.5,.819));
    }
    if tag==103. || tag==104. {
        let sheen=pow(1.-sat(dot(n,v)),2.);
        let fibre=tex(vec2f(.7*q.z+.31*q.x+.172*q.y,q.y*.46+q.x*.14)*vec2f(67.,13.));
        a*=.66+.31*fine.r+.2*fibre.b;
        n=normalize(n+.163*(fibre.rgb-.5));
        radiance+=a*(.147+.54*sheen);
        r=.641+.159*fine.r+.114*min(1.,prm.x);
        if tag==104. && prm.y== -47. {
            let streak=s.ao;
            let sun=pow(sat(dot(-v,c.sun.xyz)),3.);
            radiance+=a*(.11+.628*sheen+.27*sun)*streak;
            a*=.557+.46*streak;
            ao=.52+.48*streak;
        }
    }
    if tag==146. {
        let grain=textile(l1*1.243,10);
        let dust=tex(l1*9.471);
        let chalk=smoothstep(.467,.823,dust.g*.73+detail.r*.27);
        let flecks=smoothstep(.793,.956,fine2.b);
        n=normalize(n+.53*vec3f(grain.r,grain.g,grain.r));
        a*=max(.427,1.+grain.b*1.26);
        a=mix(a,vec3f(.528,.467,.36),(.213+.38*chalk)*chalk+.311*flecks);
    }
    if tag==147. {
        let ray=reflect(-v,n);
        let glint=smoothstep(-.116,.056,ray.y);
        a=mix(vec3f(.099,.047,.021),vec3f(.217,.116,.063),glint);
        r=.132;
        radiance+=vec3f(.902,.543,.251)*exp(-s2((ray.y-.127)*28.))*.357;
    }
    if tag==144. {
        let st=vec2f(atan2(q.z,q.x-.012)*.172,length(q.xz)+.41*q.y);
        let warp=.5+.5*cos(621.*st.x+565.*st.y);
        let weft=.5+.5*cos(975.*st.y-67.*st.x);
        let fibre=tex(vec2f(.532*st.x,3.8*st.y)*13.7);
        let twill=warp*mix(.36,1.,weft)+.62*fibre.g;
        a*=.57+.54*twill;
        n=normalize(n+.124*(fibre.rgb-.5)+.058*vec3f(weft,warp,-warp));
    }
    if tag==145. {
        let line=q.y+.041*q.x+.003*sin(24.*q.x-3.1*q.z);
        let phase=fract(47.59*line);
        let gold=1.-smoothstep(.162,.207,abs(.5-phase));
        a=mix(a,vec3f(.745,.441,.122),gold);
        m+=.559*gold;
        r-=.139*gold;
        n=normalize(n+vec3f(.023*d.x,.176*sin(phase*TAU),.03*d.y));
    }
    if tag>=140. && tag<=143. {
        let hem=tag==140. || tag==141.;
        let drape=tag==142.;
        let level=select(1.352,.942,hem);
        let y=select(q.y-.9,(level-q.y)/prm.x,hem||drape);
        let phi=atan2(q.z,q.x-.017);
        var st=vec2f(.17*phi,q.y);
        if drape {st=vec2f(q.z,q.y-.24*q.x);}
        if tag==143. && prm.x>1.5 {st=vec2f(.737*q.z+.819*q.y,.819*q.z-.737*q.y);}
        if hem || drape {
            let facet=cross(dpdx(p),dpdy(p));
            let outward=normalize(facet*select(-1.,1.,dot(facet,v)>=.0)+n*1.e-11);
            n=normalize(mix(n,outward,.71));
        }
        let linen=textile(st*2.7,9);
        let dye=textile(l0*1.41,8);
        let thread=tex(st*71.);
        let gleam=pow(1.-sat(dot(n,v)),2.3);
        n=normalize(n+.27*vec3f(linen.r,dye.r,linen.g)+.042*(thread.rgb-.5));
        a*=max(.37,1.+.67*linen.b+.42*dye.b+.18*(thread.r-.5));
        r=clamp(r+.24*linen.a,.134,.94);
        if drape && prm.y== -47. {
            // Light grazes the raised nap on the grain side of the hide.
            let worn=tex(st*vec2f(19.,27.)+.097*dye.rg);
            let oil=tex(st*vec2f(3.21,4.27));
            let dry=tex(st*vec2f(1.37,58.17)+.031*worn.rb);
            let grain=linen.b*.292+.38*worn.r+.24*thread.g+.38*oil.g;
            let abrasion=smoothstep(.15,.644,grain+.107*dry.b);
            a*=.603+.465*oil.r+.229*dry.b+.167*abrasion;
            ao=.84+.16*sat(original.y+.43);
            radiance+=vec3f(.041,.024,.014)*gleam*abrasion;
            r=mix(r,.811,.53*abrasion);
        }
        if prm.y>0. {
            let raw=st*vec2f(48.,46.)+.146*vec2f(dye.b,dye.r);
            let f=abs(fract(raw)-.5);
            let stitch=1.-smoothstep(.043,.112,abs(f.x+f.y-.335));
            let bind=select(.499-abs(y-.5),.5*(1.-abs(phi/PI)),tag==143.);
            let hoop=1.-smoothstep(.062,.092,bind);
            let dots=1.-smoothstep(.116,.175,length(f));
            let embroidered=max(stitch*.774,dots);
            let border=1.-smoothstep(.009,.013,abs(bind-.116));
            var gold=max(embroidered*hoop,border);
            if prm.y==2. {
                // Clouds and the round sun repeat on the smaller brocade.
                let a0=st*vec2f(7.7,7.95);
                let b0=fract(a0)-.5;
                let disk=length(b0);
                let theta=atan2(b0.y,b0.x);
                let lotus=abs(disk-.26-.041*sin(9.*theta));
                let petal=1.-smoothstep(.009,.024,lotus);
                let ring1=1.-smoothstep(.009,.023,abs(disk-.176));
                let cloud=1.-smoothstep(.013,.031,abs(abs(b0.y)-.39-.037*cos(13.*b0.x)));
                gold=max(gold,.673*max(cloud,max(ring1,petal)));
            }
            if prm.y==3. {
                gold*=.392;
                a*=.96+.04*cos(138.*st.y);
            }
            let gilt=vec3f(.719,.363,.089)*(.59+.84*thread.r);
            a=mix(a,gilt,gold);
            m=mix(m,.72,gold);
            r=mix(r,.427,gold);
        }
        radiance+=a*gleam*.273;
    }
    if tag==105. && (prm.y== -61. || prm.y== -63.) && prm.x==.71 {
        // Fine combed cotton on the city shirt. Dense, even loops take
        // the colour of the skylight at grazing angles. The garment and
        // its covered edges share a small fixed pattern in bind space.
        let w=vec2f(q.z+.431*q.x,q.y-.108*q.x+.091*q.z);
        let knit=textile(w*vec2f(5.43,7.88),9);
        let fleck=textile((l0-l1*.19)*vec2f(2.84,18.3),8);
        let grain=tex(w*vec2f(21.3,112.));
        n=normalize(n+.184*vec3f(knit.r,knit.g,knit.r)+.061*vec3f(fleck.g,fleck.r,fleck.g));
        a*=max(.703,.968+.183*knit.b+.148*fleck.b+.081*grain.b);
        let seam=abs(q.z)-.097-.551*(1.391-q.y);
        let dart=1.-smoothstep(.00052,.0031,abs(seam));
        let twin=1.-smoothstep(.0003,.00133,abs(abs(seam)-.0039));
        let thread=tex(vec2f(.71*q.y+q.x,seam)*138.);
        let ends=smoothstep(1.153,1.214,q.y)*(1.-smoothstep(1.386,1.401,q.y));
        a*=1.+ends*(twin*(.153+.31*thread.g)-.373*dart);
        r=clamp(r+.076*knit.a,.51,.849);
        radiance+=vec3f(.009,.013,.017)*pow(1.-sat(dot(n,v)),3.3);
    }else if tag==105. && prm.y== -62. && prm.x==.73 {
        // Washed indigo twill. Put the diagonal courses on the bias,
        // with two offset runs of top-stitch down the outside of each leg.
        let side=abs(q.z);
        let centre=mix(-.045,.014,smoothstep(.193,.61,q.y));
        let axis=vec2f(q.x-centre,side-.118);
        let outside=smoothstep(.112,.147,side);
        let u=mix(axis.y,axis.x,outside);
        let st=vec2f(u+.581*q.y,.69*q.y-.812*u);
        let loom=textile(st*2.67,9);
        let nap=textile(st*vec2f(.957,4.76),8);
        let tension=tex(vec2f(.31*st.x+q.y*2.48,17.*q.y+u*1.72));
        n=normalize(n+.191*vec3f(loom.r,loom.g,nap.r)+.087*vec3f(nap.g,nap.r,loom.g));
        a*=.875+.21*tension.b+.33*loom.b+.224*nap.b;
        a+=vec3f(.011,.013,.018)*(.21+.63*tension.g)*pow(1.-sat(dot(n,v)),2.);
        let hem=axis.x+.011+.01*cos(q.y*8.15);
        let mouth=q.y-.784-1.11*s2(q.x+.064)-.761*q.x;
        let inside=smoothstep(.777,.812,q.y)*smoothstep(.064,.119,side)
                  *smoothstep(-.018,.029,q.x)*(1.-smoothstep(.101,.132,q.x));
        let seam=min(abs(hem),mix(.1,abs(mouth),inside));
        let rim=1.-smoothstep(.00063,.0024,abs(seam-.0047));
        let seamLine=1.-smoothstep(.00091,.00367,seam);
        let dash=smoothstep(.118,.347,abs(fract(q.y*188.+6.*side)-.5));
        let topstitch=vec3f(.249,.149,.071);
        a=mix(a,topstitch,(.22+.47*dash)*rim*outside);
        a*=1.-.49*seamLine*outside;
        let pin=length(vec2f(q.x-.023,mouth+.007));
        let rivet=(1.-smoothstep(.003,.0044,pin))*outside;
        a=mix(a,vec3f(.577,.274,.129),rivet);
        m+=.591*rivet;
        r=clamp(r+.083*loom.a-.289*rivet,.32,.88);
    }else if tag==105. || tag==106. || tag==107. {
        let st=vec2f(q.z+q.x*.412,q.y-.317*q.x);
        let thread=textile(st*2.35,select(9,10,tag==106.));
        let yarn=textile((l0+l1*.31)*.92,8);
        n=normalize(n+.34*vec3f(thread.r,yarn.g,thread.g)+.14*vec3f(yarn.r,thread.g,yarn.r));
        a*=max(.41,1.+thread.b*.65+yarn.b*.43);
        r=clamp(r+.18*thread.a,.16,.92);
        if prm.y>0. && tag==105. {
            let neck=vec2f(.179*atan2(q.z,q.x-.012),q.y);
            let cotton=textile(neck*6.4,9);
            let lint=tex(neck*vec2f(89.,36.));
            n=normalize(n+.157*vec3f(cotton.r,cotton.g,cotton.r)+.044*(lint.rgb-.5));
            a*=.916+.142*lint.g+.147*cotton.b;
            if prm.x>=2. && prm.y==2. {
                // Inlaid herringbone at the fold, repeated in miniature at
                // the reverse. The repair thread uses the same coloured dye.
                let amount=sat((s.ao-.742)/.258);
                let hem=min(amount,1.-amount);
                let wrap=atan2(q.z,q.x-.012)/TAU;
                let turn=abs(fract(wrap*73.+.35)-.5);
                let arc=abs(hem-.153+.093*turn);
                let chevron=1.-smoothstep(.007,.017,arc);
                let fineLine=1.-smoothstep(.002,.006,abs(hem-.178));
                let hemColor=select(vec3f(.413,.51,.51),vec3f(.731,.367,.153),prm.x>2.5);
                let dye0=hemColor*(.774+.43*lint.g+.211*thread.b);
                let stitch0=max(chevron,.781*fineLine);
                let ink=stitch0*(.63+.29*smoothstep(.811,.953,amount));
                a=mix(a,dye0,ink*.746);
                m+=.19*ink;
                ao=.938+.054*amount;
                // Unspun wool absorbs the small hot reflection of the
                // rim lamp. The narrow stitched border still catches it.
                r=mix(max(r,.872),r,ink);
            }
        }
        radiance+=a*pow(1.-sat(dot(n,v)),3.)*.34;
    }
    if c.fx.w==32. && c.eye.w>116.11 && mo.w>0. {
        // Everything below the neck is actually removed. This is a material
        // front on the tailored rest surface, with a bright conducting edge,
        // followed by the open mechanism, its own silhouette and true holes.
        if (actual==100. && q.y<1.423) || actual==105. || actual==106. || actual==109. || actual==116.
            || (actual==104. && prm.y== -61.) {
            let time=walkerConversion(q,prm.y,actual);
            let line=c.eye.w-time+.059*(detail.r-.5)+.029*(mask.g-.5);
            if line>.0 {discard;}
            let change=smoothstep(-.153,-.014,line);
            let copper=vec3f(.21,.105,.041)*(.71+.53*fine.g);
            let seam=exp(-s2((line+.053)*32.));
            a=mix(a,copper,change);
            m=mix(m,.837,change);
            r=mix(r,.239,change);
            radiance=mix(radiance,ZERO,change);
            radiance+=vec3f(2.86,1.26,.372)*seam*(.48+.92*detail.r);
            radiance+=vec3f(.922,2.1,2.87)*exp(-s2((line+.009)*86.));
        }
        if actual>=130. && actual<=136. && prm.w>0. {
            let reveal=(c.eye.w-prm.z)/prm.w;
            let flare=exp(-s2((reveal-.833)*5.6));
            radiance+=vec3f(.381,.952,1.197)*flare*(.41+fine.r*.79);
        }
    }
    if tag==100. && m<.08 {
        // Low light reflected from the water and then the sunlit grasses.
        // Match the near side of the face to the hand catching that same light.
        if c.fx.w==11. || c.fx.w==12. || c.fx.w==24. {
            let cheek=smoothstep(.018,.126,q.x)*smoothstep(1.374,1.482,q.y);
            let near=.643*cheek+.316*smoothstep(.271,.341,abs(q.z));
            let sun=smoothstep(3.,7.53,c.eye.w);
            let fill=mix(vec3f(.241,.286,.413),vec3f(.482,.451,.402),sun);
            let look=normalize(.46*v+vec3f(.82,.43,.341));
            let incidence=sat(.29+.69*dot(look,original));
            let shine=pow(sat(dot(normalize(look+v),n)),34.);
            let low=1.-smoothstep(12.27,19.86,c.eye.w);
            let power=select(.16,.47+.51*low,c.fx.w<=12.);
            radiance+=(a*(.21+incidence)+shine*.051)*fill*near*power*ao*ao;
        }
        let orbitY=q.y+.0405*prm.x-1.57371;
        let planes=exp(-s2((abs(q.z)-.038)/.031)-s2((orbitY+.026)/.037));
        let underlight=smoothstep(.073,.124,q.x)*planes;
        let cheekShell=smoothstep(.048,.1,q.x)*smoothstep(-.146,-.113,orbitY);
        let lipSeal=exp(-s2((orbitY+.072)/.0071)-s2(q.z/.026))*cheekShell;
        let wing=exp(-s2((orbitY+.046)/.009)-s2(q.z/.017))*cheekShell;
        let exposedEar=exp(-s2((abs(q.z)-.071)/.019)-s2((orbitY+.022)/.031)-s2((q.x-.036)/.027));
        let ala=exp(-s2((orbitY+.036)/.011)-s2((abs(q.z)-.016)/.007))
                     *smoothstep(.117,.139,q.x)*(1.-smoothstep(.147,.161,q.x));
        let orbLight=exp(-s2((orbitY-.001)/.017)-s2((abs(q.z)-.035)/.022))
                   *smoothstep(.089,.12,q.x);
        let closedTissue=exp(-s2((orbitY-.006)/.00463)-s2((abs(q.z)-.034)/.017))*
                      smoothstep(.081,.117,q.x)*mix(c.aux[4].x,c.aux[4].y,prm.x);
        let cavity=mix(ao,1.,sat(.396*underlight+.117*lipSeal+.297*wing+.341*exposedEar
                      +.719*ala+.261*orbLight+.603*closedTissue));
        var skinTone=complexionLight(p,n,original,v,a,r,cavity,translucence,rand,cheekShell)+radiance;
        let diffuseReturn=a*(.083+.093*prm.x)*min(1.6,c.key.w+.411);
        skinTone+=diffuseReturn*(.139*orbLight+.978*ala+.144*underlight+.383*wing);
        // A little more of the warm scattered component around the orbit
        // and mouth. The opposing corners sit under the same skin, even
        // as the cool surroundings change from open ocean to sky.
        let beneath=exp(-s2((orbitY-.011)/.012)-s2((abs(q.z)-.026)/.021));
        let corners=exp(-s2((orbitY+.071)/.011)-s2((abs(q.z)-.023)/.011));
        let pigment=smoothstep(.096,.117,q.x)*prm.x*(.81*beneath+.76*corners+.371*ala);
        skinTone*=mix(WHITE,vec3f(1.071,1.014,.96),pigment);
        skinTone+=pigment*vec3f(.044,.027,.014);
        let outside=exp(-s2((abs(q.z)-.0451)/.00813)-s2((orbitY+.0021)/.0059));
        let trough=exp(-s2((abs(q.z)-.032)/.019)-s2((orbitY+.016)/.009));
        let frontPlane=smoothstep(.087,.117,q.x);
        let temple=exp(-s2((abs(q.z)-.059)/.016)-s2((orbitY+.013)/.027));
        let turn=exp(-s2((orbitY+.05)/.008)-s2(q.z/.016));
        let glabella=exp(-s2((orbitY-.027)/.03)-s2(q.z/.047));
        let filterShade=.081*trough+.111*trough*prm.x+.136*temple+.089*turn+.058*glabella*(1.-prm.x);
        skinTone*=1.-frontPlane*filterShade;
        skinTone+=vec3f(.071,.037,.026)*outside*prm.x*smoothstep(.088,.12,q.x);
        let softSeam=exp(-s2((abs(q.z)-.0483)/.00611)-s2((orbitY+.00241)/.0041));
        let moisture=vec3f(.519,.297,.229)*(.731+.39*prm.x);
        skinTone=mix(skinTone,max(skinTone,moisture),.91*softSeam*frontPlane);
        // Conjunctival colour and one tiny reflection on the medial
        // skin fold. They track the compression of the lower eyelid.
        let ductX=(.0193-abs(q.z))*1000.;
        let ductY=1000.*orbitY+mix(2.83,3.98,prm.x);
        let edgeG=smoothstep(.115,.126,q.x)*(1.-smoothstep(.133,.14,q.x));
        let mucosa=exp(-s2(ductX/2.57)-s2(ductY/1.49))*edgeG;
        let droplet=exp(-s2((ductX+.714)/.339)-s2((ductY-.203)/.317));
        let upperMargin=exp(-s2((ductX+.29)/4.3)-s2((ductY-2.31)/3.7))*edgeG;
        let exposure=1.-mix(c.aux[4].x,c.aux[4].y,prm.x);
        skinTone=mix(skinTone,vec3f(.359,.136,.107),mucosa*exposure*.73);
        skinTone+=(vec3f(.077,.037,.029)*upperMargin+vec3f(.83,.719,.673)*droplet*mucosa)*exposure;
        // A broad return of the sky on the underside of the jaw. Gentle
        // through the rear third and kept clear of the vermilion.
        let beneathChin=exp(-s2((orbitY+.106)/.019)-s2((q.x-.098)/.044));
        let bridgeJaw=exp(-s2((orbitY+.084)/.027)-s2((abs(q.z)-.041)/.016));
        let loJaw=smoothstep(.04,.081,q.x)*prm.x*(.47*beneathChin+.53*bridgeJaw);
        skinTone+=loJaw*vec3f(.089,.062,.047);
        skinTone*=mix(WHITE,vec3f(1.081,.943,.862),exposedEar);
        skinTone+=vec3f(.061,.026,.021)*exposedEar*cavity;
        // @closeup
        if c.fx.w==46. && q.y>1.387 {
            // A broad cool reflection from the wet sand, particularly
            // under the turning lids and on the inward side of the nose.
            let h=q.y+.0405*prm.x;
            let side=abs(q.z);
            let near=exp(-s2((side-.021)/.041)-s2((h-1.561)/.032));
            let jaw=exp(-s2((h-1.509)/.047)-s2(side/.061));
            let front=smoothstep(.062,.111,q.x);
            let sky=normalize(v+vec3f(.17,.13,.36));
            let reflectionAxis=normalize(v+sky);
            let bbs=pow(sat(dot(reflectionAxis,n)),44.);
            let angle=.41+.59*sat(dot(original,sky));
            let strength=front*(.156*near+.076*jaw);
            skinTone+=strength*angle*vec3f(.842,.927,1.141)*(a+.131*bbs);
        }
        if c.fx.w==46. && prm.z== -91. {
            // Inlaid traces on the real surface. Coordinates in millimetres
            // keep the radii constant as she turns towards the traveller.
            let light=dot(skinTone,vec3f(.37,.52,.11));
            let scatter=.59+.41*sat(dot(original,v));
            let frost=vec3f(.146,.392,.627)*scatter;
            let nacre=vec3f(.984,1.074,1.137)*(light*1.073)+frost*(.049+.073*ao);
            let lip=exp(-s2((q.y-1.4626)/.016)-s2(q.z/.033))*smoothstep(.096,.124,q.x);
            skinTone=mix(skinTone,nacre,.062-.054*lip);
            let d=vec2f(abs(q.z)-.03283,q.y-1.53321)*1000.;
            let rad=length(d*vec2f(1.,1.271));
            let maskArc=smoothstep(.053,.081,q.x)*smoothstep(5.,16.,d.x);
            let groove=exp(-s2((rad-19.71)/1.07))*(1.-smoothstep(-2.,6.,d.y));
            let ribbon=exp(-s2((rad-23.7)/.549))*(1.-smoothstep(-3.,9.,d.y));
            let tick=pow(.5+.5*sin(61.*atan2(d.x,d.y)),11.);
            let node=exp(-s2(length(d-vec2f(18.,-10.))/1.296));
            let stem=exp(-s2((d.y+.46*(d.x-18.)+10.)/.64))*smoothstep(17.,19.,d.x);
            let trace=vec3f(.049,.733,1.164)*(.82*groove+.83*node+.57*stem);
            let trim=vec3f(1.17,.648,.173)*ribbon*(.45+tick);
            skinTone+=maskArc*(.038*trace+.048*trim);
        }
        // @end
        return GBuffer(vec4f(min(skinTone,vec3f(88.)),.0),vec4f(n*.5+.5,r));
    }
}
