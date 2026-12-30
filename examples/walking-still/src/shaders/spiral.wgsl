// One barred galaxy, seen in a puddle and then from among its stars.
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
    let reach=select(6.,max(6.,length(eye)+1.44),c.fx.w==44.);
    let hit=intersectBox(eye,rd,vec3f(-1.,-.052,-1.),vec3f(1.,.052,1.),reach);
    let passage=smoothstep(180.41,182.73,c.eye.w);
    let bulge=voyageBulge(eye,rd)*mix(WHITE,vec3f(.697,.491,.397),passage);
    if(hit.y<hit.x){return background+bulge*c.aux[1].w;}
    // At low inclinations a plane intersection jumps from the nearest
    // end of the slab to the farthest as the ray crosses the horizon.
    // Regularise the focal distance towards the bulge in grazing views.
    let mid=clamp(-dot(eye,rd),hit.x,hit.y);
    let centerRay=mid-rd.y*(eye.y+mid*rd.y)/(rd.y*rd.y+mix(.000217,.00371,passage));
    let centre=clamp(centerRay,hit.x,hit.y);
    let relief=smoothstep(178.,182.,c.eye.w);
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
        if(passage>0.){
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
    if(passage>0.){
        // Near the plane, long optical paths warm the luminous bulge
        // while the spiral's young clusters remain blue above the dust.
        let outer=glow*vec3f(.879,.941,1.31);
        return mix(glow+core,outer+bulge*toCore,passage)*c.aux[1].w+background*transmission;
    }
    return (glow+core)*c.aux[1].w+background*transmission;
}
