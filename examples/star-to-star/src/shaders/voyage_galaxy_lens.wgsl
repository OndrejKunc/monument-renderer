// ATLAS_IN_LIGHT
// A molecular disk in its own local frame. Density is integrated in the
// direction of travel so dust in front of the bulge also intercepts its light.
fn voyageColor(rnd:f32)->vec3f{
    return mix(vec3f(.44,.67,1.),vec3f(1.,.72,.389),smoothstep(.19,.97,rnd));
}

fn voyageStars(dir:vec3f)->vec3f{
    // Directional Poisson subsamples, with an angular point spread function.
    // The limit is a fraction of a pixel so the stars don't boil in motion.
    let p=vec2f(atan2(dir.x,dir.z),asin(clamp(dir.y,-1.,1.)));
    let pitch=clamp(1./c.lens.x,.00011,.0063);
    var sky=ZERO;
    for(var k=0;k<4;k++){
        let f=vec4f(26.,73.,177.,389.)[k];
        let count=round(TAU*f);
        let xy=p*vec2f(count/TAU,f)+vec2f(12.,17.39)*f32(k);
        let cell=floor(xy);
        let id=vec2f(cell.x-floor(cell.x/count)*count,cell.y);
        let b=h2(id+.171);
        let weight=vec4f(.891,.931,.961,.971)[k];
        if(b>weight){
            let h=h2(id+77.79);
            let d=fract(xy)-vec2f(.19)-vec2f(h2(id+17.1),h2(id.yx+.97))*.62;
            let angular=vec4f(.00041,.00036,.00027,.000141)[k];
            let spread=angular*(.747+.51*h);
            let sigma2=min(.0391,f*f*(s2(.437*pitch)+s2(spread)));
            let fall=dot(d,d)/sigma2;
            let size=f*f*spread*spread/sigma2;
            let energy=vec4f(4.77,1.97,.991,.77)[k];
            let magnitude=(b-weight)/(1.-weight);
            let emitter=voyageColor(h);
            let diffraction=exp2(-.83*fall)+.029*exp2(-.081*fall)+.00157*exp2(-.0173*fall);
            sky+=emitter*size*energy*(.089+.911*s2(magnitude))*diffraction;
        }
    }
    return sky;
}

fn voyageAurora(rd:vec3f)->vec3f{
    let p=rd+vec3f(.3,.4,.7);
    let a=vapour(p*.3481);
    let b=vapour(p*.839+.123*a.brg);
    let d=vapour(p*1.671+.0717*b.gbr+.0471*a.rgb);
    let e=vapour(p*3.71+.083*d.rgb);
    let f=sat((.473*a.r+.318*b.b+.139*d.g+.073*e.r-.223)*1.71);
    let tint=mix(vec3f(.011,.071,.189),vec3f(.19,.041,.013),smoothstep(.31,.77,b.g));
    let cloud=smoothstep(.03,.81,f)*(.23+.677*d.a+.614*e.r);
    return vec3f(.00067,.0017,.0039)+.091*tint*cloud;
}

fn voyageCorona(dir:vec3f,star:vec3f,width:f32,tint:vec3f)->vec3f{
    let d=dir-star;
    let r=length(d);
    let halo=exp2(-r*3.39)*.077+exp2(-r*21.)*.47+exp2(-r*91.)*1.93;
    let a=atan2(d.y,d.x);
    let spider=pow(abs(cos(4.*a+.14)),79.)*.277*exp(-19.*r);
    let disk=(1.-smoothstep(width-.391/c.lens.x,width+.391/c.lens.x,r))*37.1;
    return tint*(halo+spider+disk);
}

fn voyageBulge(eye:vec3f,rd:vec3f)->vec3f{
    let m=vec3f(1.,1.973,1.);
    let d=normalize(rd*m);
    let p=eye*m;
    let impact=length(p-dot(p,d)*d);
    let sight=dot(eye,rd);
    if(sight>=.0){return ZERO;}
    let xz=spin(-.273)*eye.xz;
    let yz=spin(-.273)*rd.xz;
    let b0=vec3f(xz.x*.58,eye.y*2.39,xz.y*1.93);
    let b1=normalize(vec3f(yz.x*.58,rd.y*2.39,yz.y*1.93));
    let bar=length(b0-dot(b0,b1)*b1);
    let bulge=exp(-impact*46.)*6.37+exp(-impact*15.3)*1.047;
    let halo=exp(-impact*6.3)*vec3f(.122,.091,.083);
    let edge=exp(-bar*16.1)*vec3f(.563,.331,.181);
    return halo+edge+bulge*vec3f(1.,.609,.367);
}
fn voyageDisk(eye:vec3f,rd:vec3f,rand:f32,background:vec3f)->vec3f{
    let hit=intersectBox(eye,rd,vec3f(-1.,-.052,-1.),vec3f(1.,.052,1.),6.);
    let passage=c.fx.w==650. && c.aux[5].x<.0;
    let bulge=voyageBulge(eye,rd)*select(WHITE,vec3f(.697,.491,.397),passage);
    if(hit.y<hit.x){return background+bulge*c.aux[4].w;}
    // At low inclinations a plane intersection jumps from the nearest
    // end of the slab to the farthest as the ray crosses the horizon.
    // Regularise the focal distance towards the bulge in grazing views.
    let mid=clamp(-dot(eye,rd),hit.x,hit.y);
    let centerRay=mid-rd.y*(eye.y+mid*rd.y)/(rd.y*rd.y+select(.000217,.00371,passage));
    let centre=clamp(centerRay,hit.x,hit.y);
    let relief=select(.0,abs(c.aux[5].x),c.fx.w==650.);
    var transmission=WHITE;
    var toCore=WHITE;
    var glow=ZERO;
    let span=hit.y-hit.x;
    let steps=clamp(i32(span*82.),17,48);
    let start=sqrt(centre-hit.x);
    let stop=sqrt(hit.y-centre);
    let ds=(start+stop)/f32(steps);
    var t0=hit.x;
    for(var i=0;i<steps;i++){
        let u=f32(i+1)*ds-start;
        let t1=centre+u*abs(u);
        let dx=t1-t0;
        let jitter=fract(rand+.61803399*f32(i));
        let t=t0+dx*jitter;
        t0=t1;
        let p=eye+rd*t;
        let r=length(p.xz);
        if(r>.983){continue;}
        let lod=clamp(log2(max(.01,2048.*t/c.lens.x))-.713,.0,7.);
        let table=textureSampleLevel(atlas,linearAtlas,p.xz*.5+.5,lod);
        let plate=table*table;
        let field0=vapour(p*1.973+vec3f(.31,.53,.9));
        let field1=vapour(p*7.19+.0781*field0.gbr);
        let warp=(.0037+.0097*relief)*sin(4.1*p.z+8.7*p.x)*r+
                 (.004+.017*relief)*(field0.r-.5);
        let y=abs(p.y-warp);
        let g=(field0.r-.5)+.57*(field1.r-.5);
        let cloud=.77+.73*field1.b+.63*g;
        let thick=exp(-s2(y/.019));
        let thin=exp(-s2(y/.0041));
        let stars=exp(-s2(y/.0057));
        let old=plate.r*14.14*thick*(.947+.137*g);
        let young=plate.g*91.7*stars*cloud;
        let hydrogen=plate.a*69.*thin*cloud;
        let fog=exp(-s2((p.y-warp-.014)/.016));
        let dust=plate.b*(327.*thin+19.13*thick+71.3*fog*relief)*(.317+1.11*field1.g+g);
        let backscatter=old*vec3f(1.,.739,.541)+young*vec3f(.247,.557,1.21)+
                         hydrogen*vec3f(.731,.119,.301);
        let extinction=-max(.0,dust)*vec3f(.787,.991,1.233);
        let optical=exp(extinction*dx);
        if(passage){
            // The nucleus is embedded in the disc. Only integrate the
            // optical path between us and the core along each sightline.
            toCore*=exp(extinction*clamp(mid-(t1-dx),.0,dx));
        }
        let hot=mix(vec3f(.131,.431,1.31),vec3f(.93,.173,.319),field1.r);
        let cluster=relief*plate.g*fog*hot*smoothstep(.47,.81,field1.r)*19.7;
        glow+=(transmission*sqrt(optical))*dx*(backscatter+cluster);
        transmission*=optical;
    }
    let front=smoothstep(-.233,.173,centre+dot(eye,rd));
    let core=bulge*mix(transmission,WHITE,front*.757);
    if(c.aux[2].w>.0){
        let p=eye+rd*centre;
        let age=c.aux[2].w-length(p-c.aux[1].xyz);
        let dawn=exp2(-s2((age-.013)*27.3));
        let edge=exp2(-s2((age+.051)*37.1));
        let reached=smoothstep(-.017,.041,age);
        let color=vec3f(1.,.317,.041);
        let light=dot(glow,vec3f(.29,.41,.3));
        glow+=color*light*(3.11*dawn+.79*reached);
        glow+=vec3f(.031,.431,1.41)*light*edge*1.57;
    }
    if(passage){
        // Near the plane, long optical paths warm the luminous bulge
        // while the spiral's young clusters remain blue above the dust.
        let outer=glow*vec3f(.879,.941,1.31);
        return (outer+bulge*toCore)*c.aux[4].w+background*transmission;
    }
    return (glow+core)*c.aux[4].w+background*transmission;
}

// BODY
