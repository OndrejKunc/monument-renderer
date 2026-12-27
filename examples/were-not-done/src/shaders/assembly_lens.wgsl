// Point-source flares are evaluated in the same angular units as the lens.
// Vapour curls above the melting spot and is attenuated behind metal parts.
fn fusionSpot(ray:vec3f,lim:f32,src:vec4f,coord:vec2f,xi:f32)->vec3f{
 let ro=c.eye.xyz;
 let delta=src.xyz-ro;
 let path=length(delta);
 let angle=length(cross(ray,delta));
 let visibility=1.-smoothstep(.021,.119,path-lim);
 let ratio=angle/(path*.074);
 let reach=1.-smoothstep(2.21,17.1,path);
 let gaze=step(.0,dot(ray,delta));
 if(gaze<.5){return vec3f(.0);}
 let glow=vec3f(.087,.394,1.173)*(.819*exp(-2.01*ratio)+.169*exp(-.51*ratio));
 let proj=c.vp*vec4f(src.xyz,1.);
 let p=coord*2.-1.-vec2f(1.,-1.)*proj.xy/proj.w;
 let dx=p.x*c.resolution.z;
 let streak=exp(-abs(p.y)*93.-abs(dx)*2.51);
 let radial=length(vec2f(dx,p.y));
 let iris=exp(-radial*14.)*(.54+.46*cos(8.*atan2(p.y,dx)));
 let halo=(.291+.84*visibility)*glow+vec3f(.17,.457,.977)*(.585*streak+.81*iris)*visibility;
 var sum=ZERO;
 let crit=intersectBox(ro,ray,src.xyz-vec3f(1.13,.14,.12),src.xyz+vec3f(1.41,1.507,1.141),lim);
 if (crit.y>crit.x){
    let stepV=(crit.y-crit.x)/14.;
    let s=sign(src.x);
    for(var i=0;i<14;i++){
       let dp=ro+(crit.x+stepV*(xi+f32(i)))*ray-src.xyz;
       let lift=dp.y+.032;
       let swirl=vapour(dp*.234-vec3f(.0,.646*c.eye.w,.0));
       let v0=vapour(dp*.467+.17*swirl.bgr-vec3f(.0,1.217*c.eye.w,.0));
       let centre=dp.xz-vec2f(.227*s,.156)*lift-.407*(swirl.gr-.47)*lift;
       let den=exp(-length(centre)/(.092+.253*max(.0,lift)))*smoothstep(.0,.197,lift)*(1.-smoothstep(.38,1.38,lift));
       sum+=vec3f(.11,.324,.637)*den*stepV*(1.9*swirl.x+v0.b)*.931;
    }
 }
 let flare=pow(max(0.,dot(ray,normalize(delta))),71.)*(.37+.793*visibility);
 return (halo*(.223+reach*.777)*src.w+vec3f(.067,.253,.753)*flare*src.w+sum*c.aux[4].z);
}
// BODY
if(c.fx.w==389.){
  col+=fusionSpot(ray,dist,c.aux[2],uv,rand);
  col+=fusionSpot(ray,dist,c.aux[3],uv,rand);
}
