// Layers of cold air above the stream. Throughout a take their noise is
// tied to the same valley coordinates instead of a screen-space overlay.
fn haar(rd:vec3f,lim:f32,rand:f32,bg:vec3f)->vec3f{
    let eye=c.eye.xyz;
    let reach=min(lim,1126.);
    if(reach<21.){return bg;}
    let ds=(reach-20.)/22.;
    let tint=pow(sat(dot(rd,c.sun.xyz)),8.);
    let shade=mix(vec3f(.376,.451,.604),vec3f(.92,.744,.579),tint);
    let warm=c.key.rgb*(.056+.067*tint);
    var sum=0.;
    var haze=0.;
    for(var k=0;k<22;k++){
        let x=20.+(f32(k)+rand)*ds;
        let p=eye+x*rd;
        let h=p.y+13.;
        if(h<106.){
            let st=p*vec3f(.0029,.0081,.0024)+vec3f(-c.eye.w*.004,.0,.0);
            let r=vapour(st);
            let a=vapour(st*3.27+.191*r.brg);
            let density=smoothstep(.361,.716,.57*r.r+.43*a.r);
            let low=1.-smoothstep(.0,16.3,abs(h+r.b*22.-6.3));
            let f=low*(1.-smoothstep(61.,441.,x))*.00467;
            let mist=.00141*smoothstep(37.,281.,x)*(1.-smoothstep(11.,106.,h));
            sum+=density*f+mist*(.471+.82*density);
            haze+=density*mist;
        }
    }
    return mix(bg,shade+.374*warm,1.-exp(-sum*ds))+warm*(1.-exp(-haze*ds*.67));
}
// BODY
if(c.fx.w==31.){col=haar(ray,dist,rand,col);}
