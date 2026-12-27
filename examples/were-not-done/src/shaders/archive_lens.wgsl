// Dust lit from the left clerestory. Trace from every sample back to
// the actual mullion bay and soften the umbra with distance.
fn longGallery(ray:vec3f,lim:f32,xi:f32,base:vec3f)->vec3f{
 let ro=c.eye.xyz;
 let cut=intersectBox(ro,ray,vec3f(-46.,-10.9,-193.),vec3f(46.,88.,193.),lim);
 let stepL=(cut.y-cut.x)/23.;
 let w=normalize(vec3f(-.724,.931,-.241));
 var sum=.0;
 if(cut.y>cut.x){
    for(var k=0;k<23;k++){
       let p=ro+(cut.x+(f32(k)+xi)*stepL)*ray;
       let d=(-46.52-p.x)/w.x;
       let uv=p.yz+w.yz*d;
       let window=abs(fract(uv.y/25.813+.5)-.5)*25.813;
       let blur=.441+.047*d;
       let arch=1.-smoothstep(8.7-blur,9.87+blur,window);
       let vertical=1.-smoothstep(8.46-blur,10.43+blur,abs(uv.x-74.761));
       let rib=abs(fract(uv.y*.438)-.5);
       let slot=.27+.73*smoothstep(.104,.31,rib);
       let particulate=vapour(p*.016+vec3f(.143,.437,c.eye.w*.0008));
       sum+=vertical*arch*slot*exp(-d*.015)*(.37+particulate.g);
    }
 }
 let air=vec3f(1.,.549,.241)*.012*stepL*sum*c.aux[1].y;
 let light=vec3f(0.,11.714,-62.);
 let front=light-ro;
 let dist=length(front);
 let len=length(cross(front,ray));
 let near=exp(-len*.167)*.181;
 let hot=.476*exp(-len*.819)+.711*exp(-len*2.17);
 let strength=(1.-smoothstep(1.,19.,dist-lim))*smoothstep(.65,.97,dot(normalize(front),ray));
 return base+air+vec3f(1.,.461,.113)*(near+hot)*strength;
}
// BODY
if(c.fx.w==421.||c.fx.w==422.){col=longGallery(ray,dist,rand,col);}
