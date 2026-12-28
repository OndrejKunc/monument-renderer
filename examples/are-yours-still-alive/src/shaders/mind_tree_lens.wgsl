// Long exposures around the pole resolve time as a set of star arcs.
// The water carries the actual inverse geometry of the crown.
fn mindOrbits(ray:vec3f)->vec3f{
    let t=c.aux[0].y;
    let st=ray.xy/max(.11,-ray.z)-vec2f(.0,.171);
    let r=length(st);
    let phi=atan2(st.y,st.x+1.e-6);
    let horizon=exp(-s2(ray.y*11.41));
    let cloudbank=cloud(st*1.14+.025);
    var sky=vec3f(.002,.006,.026)+vec3f(.012,.076,.134)*cloudbank*cloudbank;
    sky+=horizon*(vec3f(.011,.041,.087)+vec3f(.113,.041,.013)*cloudbank);
    for(var i=0;i<3;i++){
        let f=f32(i);
        let shell=(r+.0713*f)*(112.54+f*72.49);
        let id=floor(shell);
        let seed=h2(vec2f(id,23.+f));
        let w=fract(shell)-.5;
        let arc=fract(.5+phi/TAU+seed-t*(.043+.173*seed));
        let star=exp(-s2(w*13.7));
        let streak=exp(-arc*9.137);
        let tip=exp(-s2((arc-.014)*814.));
        let hue=mix(vec3f(.137,.483,1.),vec3f(1.,.571,.173),step(.74,seed));
        sky+=star*hue*(.381*streak+2.314*tip)*(.093+.774*seed)*smoothstep(.14,.491,r);
    }
    return sky;
}

fn mindAureole(p:vec3f,ray:vec3f,dist:f32)->vec3f{
    let rel=p-c.eye.xyz;
    let rad=length(cross(ray,normalize(rel)));
    let visible=step(length(rel)-.34,dist);
    let core=exp(-rad*74.)+exp(-rad*21.41)*.176;
    let fill=exp(-s2(rad*4.13))*.071;
    let over=exp(-s2((dist-length(rel)+.136)*.16));
    return vec3f(.0)+core*(.7+1.416*visible)+fill*(.39+over);
}
// BODY
 if(c.fx.w==703.){
    let t=c.eye.w-126.59;
    let warm=vec3f(1.,.476,.131);
    let cold=vec3f(.141,.611,1.);
    let rayUp=vec3f(ray.x,sqrt(s2(ray.y)+.00161),ray.z);
    if(d>=.99999995){col=mindOrbits(rayUp);}
    if(ray.y<-.00001){
        let hit=-c.eye.y/ray.y;
        if(hit<dist){
            let horizon=select(.061,.144,d>=.99999);
            let distanceBlend=smoothstep(.0,horizon,-ray.y);
            let unbroken=col;
            let st=(c.eye.xyz+ray*hit).xz;
            let radius=length(st);
            let ripples=sin(radius*8.141-t*6.37)*exp(-radius*.12);
            let wave=textureSampleLevel(field,smoothRep,.113*st+vec2f(.61,.041*t),.0);
            let sz=vec2f(textureDimensions(directTex));
            let perturb=vec2f(.0031*(wave.b-.52),.00274*ripples+.0091*(wave.r-.5));
            let coord=vec2i(clamp((uv+perturb)*sz,vec2f(.0),sz-1.));
            if(d<.99999){col=mix(col,textureLoad(directTex,coord,0).rgb,.714);}
            let spread=smoothstep(.0,.763,t);
            let rad=exp(-s2((radius-1.691*spread)*24.))+exp(-s2((radius-2.041*spread)*27.));
            let glow=exp(-s2((radius-3.176)*13.))*smoothstep(.0,.84,t);
            col*=.231+.051*ripples;
            col+=warm*rad*.419+cold*glow*.21+vec3f(.001,.009,.021);
            col+=vec3f(.031,.071,.133)*exp(-s2(ray.y*8.14));
            col=mix(unbroken,col,distanceBlend);
        }
    }
    col+=warm*mindAureole(c.aux[1].xyz,ray,dist);
    col+=cold*mindAureole(c.aux[2].xyz,ray,dist)*.46;
    if(c.aux[3].w>.0){
        let seed=c.aux[3].xyz;
        let st=(c.eye.xyz+ray*((seed.z-c.eye.z)/ray.z)-seed).xy;
        let v0=exp(-abs(st.x)*113.-abs(st.y)*3.31);
        let h0=exp(-abs(st.y)*121.-abs(st.x)*3.13);
        col+=warm*mindAureole(seed,ray,dist)*c.aux[3].w;
        col+=vec3f(1.,.811,.441)*(v0+h0)*c.aux[3].w*.973;
    }
    col=mindTransit(col,uv);
 }
