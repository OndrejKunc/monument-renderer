// Concentric capillary wakes from alternating steps in the ford. Travel is
// specified in footfalls, so the centre of a ring cannot slide with the ankle.
fn dawnRipple(uv:vec2f,source:vec4f,uneven:vec2f)->vec3f{
 let age=c.eye.w-source.z;
 if(age>1.17 || age<.0){return ZERO;}
 let fore=source.w;
 let delta=uv-source.xy;
 let shifted=delta+.013*uneven;
 let extent=select(.242,.047,fore>.5);
 let reach=select(-.013,-.046,fore>.5);
 let q=shifted-vec2f(clamp(shifted.x,reach,extent),.0);
 let distance=length(q);
 let lag=select(max(.0,min(.242,shifted.x))*.374,.0,fore>.5);
 let lived=max(.0,age-lag);
 let rho=lived*(1.329-.094*fore);
 let d=distance-rho;
 let amp=exp(-lived*1.793)*smoothstep(.0,.021,lived)*(1.-smoothstep(.677,.984,age))*(.744+.21*fore);
 let fringe=exp(-s2(d/(.096+.061*age)));
 let capillary=sin(137.*d+.84*age+1.67*uneven.x)+.39*sin(177.*d-.46*age);
 let trail=exp(-s2((d+.16)/.178))*sin(77.*d+2.7*uneven.y);
 let first=exp(-s2((d-.034)/.026));
 let slope=(.127*capillary*fringe+.056*trail+.041*first)*amp;
 return vec3f(slope*q/max(.001,distance),amp*fringe*(.29+.59*capillary));
}
// The black line along the far bank is the herd itself. Trace back to it
// through the *perturbed* mirror ray, with extra steps around his instep.
fn shoreMirror(p:vec3f,r:vec3f,lim:f32,rand:f32,opacity:f32)->vec4f{
 if(r.y<.021){return vec4f(0.);}
 let size=c.resolution.xy;
 var stride=.0031*lim;
 var prev=.0;
 var run=(.84+rand)*stride;
 let o=p+vec3f(0.,.002+.00047*lim,0.);
 for(var j=0;j<28;j++){
    let s=reproject(o+r*run);
    if(any(s.xy<vec2f(.002))||any(s.xy>vec2f(.998))||s.z<=0.){break;}
    let z=depth(textureLoad(distanceTex,vec2i(s.xy*size),0));
    let delta=s.z-z;
    if(delta>=0. && delta<.026*lim+stride*.91){
       var a=prev;
       var b=run;
       for(var k=0;k<5;k++){
          let mid=(a+b)*.5;
          let q=reproject(o+r*mid);
          let d=depth(textureLoad(distanceTex,vec2i(q.xy*size),0));
          if(q.z>d){b=mid;}else{a=mid;}
       }
       let uv=reproject(o+r*b).xy;
       let xy=vec2i(uv*size);
       let hit=world(uv,textureLoad(distanceTex,xy,0));
       let light=textureLoad(directTex,xy,0).xyz;
       let rise=smoothstep(.0219,.0317,hit.y);
       let lip=1.-smoothstep(.392,.497,max(abs(uv.x-.5),abs(uv.y-.5)));
       let miss=length(o+b*r-hit);
       let coverage=rise*lip*(1.-smoothstep(.018*lim,.084*lim+stride*.076,miss));
       let haze=1.-exp(-run*c.fog.w);
       let reflected=mix(min(light,vec3f(4.)),c.fog.rgb,haze);
       // Preserve the bare sole against the bright spiral. Longer paths
       // through the ripples soften the calf well before it leaves frame.
       let nearStep=(1.-smoothstep(1.37,2.81,c.eye.w))*(1.-smoothstep(.22,.44,abs(hit.z)));
       let foot=mix(.87,.22,smoothstep(.087,.307,hit.y));
       return vec4f(reflected,coverage*mix(opacity,foot,nearStep));
    }
    prev=run;
    stride*=1.229;
    run+=stride;
    if(run>lim*1.65){break;}
 }
 return vec4f(0.);
}
fn dawnPond(rd:vec3f,p:vec3f,lim:f32,base:vec3f,rand:f32)->vec3f{
 let t=c.eye.w;
 let uv=p.xz+vec2f(c.aux[0].x,.0);
 let rise=c.aux[1].x;
 let micro=wsTissue(uv*.127+vec2f(.013*t,.007*t),.6).gb-.5;
 let ripple=wsTissue(uv*.614-.02*t,.3).gb-.5;
 let surface=.89*ripple+.61*micro;
 let wake=dawnRipple(uv,c.companionR,surface)
       +dawnRipple(uv,c.companionL,surface)+dawnRipple(uv,c.backR,surface)+dawnRipple(uv,c.backL,surface);
 let n=normalize(vec3f(wake.x+.036*micro.x+.009*ripple.x,1.,wake.y+.03*micro.y+.012*ripple.y));
 let r=reflect(rd,n);
 let dotR=max(.0,dot(r,c.sun.xyz));
 let tall=smoothstep(.01,.72,r.y);
 let horizon=mix(c.horizon.xyz,c.sky.xyz,tall);
 let stars=wsStars(r,vec3f(-.47,.592,.426));
 // The young stars are in the sky, not a texture floating on the surface.
 // In reflected space the disc is inclined to the plain. A single contact
 // splits its bulge into several luminous arcs that run down the wavefront.
 let axis=normalize(vec3f(.218,.388,-.907));
 let across=normalize(cross(axis,vec3f(0.,1.,0.)));
 let up=cross(across,axis);
 let ray=normalize(vec3f(dot(across,r),-dot(axis,r),dot(up,r)));
 let roll=spin(.287)*ray.xz;
 let tilt=spin(-.726)*vec2f(ray.y,roll.y);
 let view=vec3f(roll.x,tilt);
 let o=spin(-.726)*vec2f(2.111,.0);
 var rivers=stars*2.83;
 if(dot(r,axis)>.821 && rise<.95){
    let glare=voyageDisk(vec3f(.0,o),view,rand,rivers);
    rivers=mix(rivers,glare,smoothstep(.821,.896,dot(r,axis))*(1.-smoothstep(.0,.95,rise)));
 }
 let fres=.091+.77*p5(1.-sat(dot(-rd,n)));
 let streak=pow(dotR,329.)*c.key.rgb*1.86+pow(dotR,2371.)*c.key.rgb*4.2;
 let caustic=(1.-rise)*((.071+.117*micro.x)*smoothstep(.06,.815,wake.z)+.031*max(0.,wake.z));
 let falloff=exp(-lim*c.fog.w);
 let water=horizon*(.19+.5*rise)*fres+rivers*(1.-rise)*(.986+fres);
 var col=mix(base,water+base*(.217+.41*rise),falloff);
 let opacity=mix(.48,.621,smoothstep(.13,.74,rise));
 let echo=shoreMirror(p,r,lim,fract(c.resolution.w*.431+rand),opacity);
 let under=.086*base+(.416+.397*fres)*echo.rgb;
 let weight=echo.a*(1.-.91*smoothstep(9.4,22.,lim));
 col=mix(col,under,weight);
 col+=vec3f(.47,.81,1.27)*caustic+streak*rise+.017*max(0.,wake.z);
 // The near ankle and toes break the cold stellar reflection.
 let limbs=array<vec3f,4>(c.heelR.xyz,c.heelL.xyz,c.soleR.xyz,c.soleL.xyz);
 var veil=.0;
 for(var j=0;j<4;j++){
    let limb=limbs[j];
    let radius=select(.067,.041,j>=2);
    let rel=limb+vec3f(.014,.036,.0)-p;
    let along=max(.0,dot(rel,r));
    let delta=length(rel-r*along);
    let blur=.041+.046*along;
    let contact=1.-smoothstep(radius*.61,radius+blur,delta);
    veil=max(veil,contact*exp(-along*2.1));
 }
 col=mix(col,base*.34+vec3f(.081,.033,.026),sat(veil*.91));
 // Local reflection of orange light and a cold rim on the advancing ring.
 let dir=normalize(vec3f(.59,.43,-.61)-p);
 let lamp=sat(dot(dir,r));
 col+=(vec3f(.311,.136,.053)*pow(lamp,209.)+vec3f(.083,.042,.016)*pow(lamp,41.))*smoothstep(.19,1.71,t)*(1.-rise);
 return col;
}
// BODY
 if(c.fx.w==11. && d<1. && abs(pos.y-.021)<.0027 && ray.y<-.001){
    col=dawnPond(ray,pos,dist,col,rand);
 }
