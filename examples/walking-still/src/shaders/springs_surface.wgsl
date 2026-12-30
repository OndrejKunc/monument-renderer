// First-light skin details. Dimensions in millimetres in the foot's
// anatomical frame, independent of stance or the chirality of the leg.
fn nailRound(p:vec2f,x:f32,y:f32,sx:f32,sy:f32)->f32{
 let d=abs(p-vec2f(x,y))/vec2f(sx,sy);
 return sqrt(length(d*d));
}
// BODY
if tag==184. {
    // A convex bead sees the cold vault above and its reflection below.
    // The amber centre is the underlying skin seen through its crown.
    let ray=reflect(-v,n);
    let star=normalize(vec3f(.194,.353,-.916));
    let sunview=sat(dot(ray,star));
    let mirrored=sat(dot(ray,star*vec3f(1.,-1.,1.)));
    let wetEdge=.029+.418*pow(1.-sat(dot(n,v)),3.53);
    let band=.26+.74*exp(-s2((ray.y-.367)/.297));
    let blue=vec3f(.32,.649,1.077);
    let amber=vec3f(1.37,.64,.294);
    let light=blue*(.49*pow(sat(ray.y),6.)+band*wetEdge);
    let caustic=amber*(3.92*pow(sunview,64.)+.89*pow(mirrored,19.));
    let clay=vec3f(.117,.052,.045)*(.673+.49*fine.r);
    let dew=clay+(light+caustic)*(1.-smoothstep(3.43,7.36,c.eye.w));
    return GBuffer(vec4f(dew,.0),vec4f(.5*n+.5,.123));
}
if tag==100. && q.y<.604 {
    let mm=q*1000.;
    let axis=vec2f(.93248,.36121);
    let delta=vec2f(mm.x+52.,abs(mm.z)-176.);
    let uvfoot=vec2f(dot(delta,axis),dot(delta,vec2f(-axis.y,axis.x)));
    let grains=tex((l0-.397*l1)*77.17);
    let sole=1.-smoothstep(8.,21.,mm.y);
    let nail=min(min(nailRound(uvfoot,183.,-20.8,7.24,8.64),nailRound(uvfoot,182.,3.1,4.7,5.47)),
                 min(min(nailRound(uvfoot,173.,21.,4.18,5.11),nailRound(uvfoot,161.,36.,3.69,4.41)),
                         nailRound(uvfoot,148.,48.9,3.06,3.67)));
    let plate=(1.-smoothstep(.88,1.047,nail))*smoothstep(13.,17.2,mm.y);
    let root=exp(-s2((nail-1.026)/.137))*smoothstep(12.,17.2,mm.y);
    let arch=smoothstep(83.,142.,uvfoot.x);
    let heel=exp(-s2((uvfoot.x+27.)/27.));
    let warm=(.21+.53*heel+.51*arch)*(1.-smoothstep(18.,54.,mm.y));
    let knee=exp(-s2((mm.y-462.)/36.))*smoothstep(.009,.051,q.x);
    let dry=exp(-s2((mm.y-298.)/198.));
    let cuticle=mix(vec3f(1.23,1.31,1.42),vec3f(1.56,1.76,1.91),grains.g);
    let hue=mix(WHITE,vec3f(1.104,.879,.811),knee*.64+warm);
    a*=mix(hue,cuticle,plate)*(1.-.24*root);
    let silt=smoothstep(.41,.761,.58*detail.r+.49*fine.r+.2*(grains.g-.5));
    let soil=(.46*sole+.16*exp(-s2((mm.y-18.)/23.))+.07*dry)*silt;
    a=mix(a,vec3f(.084,.048,.022),soil);
    a*=.929+.105*fine2.g+.088*(grains.r-.32);
    let blade=1.-smoothstep(3.6,6.91,c.eye.w);
    let cold=vec3f(.272,.509,.957);
    let warmSide=vec3f(1.367,.583,.219);
    let falloff=1.-smoothstep(.144,.34,q.y);
    let glint=pow(1.-sat(dot(n,v)),2.79);
    let coolView=normalize(vec3f(-.773,.393,.501));
    let warmView=normalize(vec3f(.893,.187,.412));
    let slope=sat(dot(n,coolView));
    let sunlit=sat(dot(n,warmView));
    let blue=cold*(.039*slope*slope+.058*glint+.012*plate);
    let amber=warmSide*(.043*sunlit*sunlit*sunlit+.016*glint);
    let shimmer=.86+.19*fine.g+.097*grains.g;
    radiance+=blade*(blue+amber)*shimmer*(.26+.84*falloff);
    radiance+=.047*warmSide*plate*sat(n.y+.34);
}
