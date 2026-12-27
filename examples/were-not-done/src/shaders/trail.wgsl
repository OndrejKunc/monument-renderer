// Exhaust in the moving frame of a 4-6-2, with four release events per turn.
// Position and derivatives are continuous around the 12-chain curve.
fn exhaust(p:vec3f,t:f32)->f32{
 let x=max(0.,-p.x);
 let age=sqrt(x+.017);
 let ux=x-17.487*t;
 let fade=smoothstep(.0,7.,x);
 let piston=sin(ux*3.968254);
 let pulse=sin(ux*.514)+.44*sin(ux*.956)+.27*sin(ux*.127);
 let curl=sin(ux*.216)+.437*sin(ux*.457);
 let rad=.348+.084*x+.193*age+.632*fade;
 let width=rad*(1.+.129*piston/(1.+.33*x)+.185*pulse*fade);
 let rise=6.89*(1.-exp(-.189*x))+.115*x+1.1*(1.-exp(-1.61*x));
 let centre=vec3f(-x,rise+.373*rad*curl,.55*rad*pulse-.051*x+x*x*.5*c.aux[1].w);
 let dp=p-centre;
 let local=dp*vec3f(1.37,1.,1.16)/width;
 let r=length(local);
 if(r>2.48){return .0;}
 // Coherent eddies move with the fluid. Large billows expand as the soot cools.
 let offset=vec3f(ux*.0173,dp.y*.038,dp.z*.031);
 let base=vec3f(-ux*.063,local.y*.091,local.z*.087);
 let roll=vapour(offset+vec3f(.0,-.013*t,.0));
 let ripple=vapour(base+.221*roll.gbr+vec3f(.012*t,.031*t,.0));
 let thread=vapour(base*2.57+ripple.rgb*.192+t*vec3f(.018,.056,-.071));
 let phase=local+vec3f(.0,roll.r-.5,roll.b-.5)*1.216+(ripple.gbr-.5)*.527;
 let cloud=length(phase)+(.572*ripple.r+.292*thread.g+.136*roll.g-.513)*1.59;
 let ink=1.-smoothstep(.107,1.311,cloud);
 let thickness=.361+.921*ripple.g+.71*thread.r;
 let core=1.-smoothstep(.11,.871,r);
 let cutoff=(1.-smoothstep(.022,.382,p.x))*(1.-smoothstep(24.,104.,x+9.1*pulse));
 return mix(max(ink*thickness,.91*core),ink*thickness,smoothstep(.37,4.6,x))*cutoff;
}
fn trail(ray0:vec3f,lim:f32,rand:f32,under:vec3f)->vec3f{
 let track=c.aux[1];
 let frame=mat3x3f(vec3f(track.x,.0,-track.y),vec3f(.0,1.,.0),vec3f(track.y,.0,track.x));
 let ro=frame*(c.eye.xyz-c.aux[0].xyz);
 let ray=frame*ray0;
 let sun=frame*c.sun.xyz;
 let cut=intersectBox(ro,ray,vec3f(-115.,-.04,-17.),vec3f(.439,41.,41.),lim);
 let t=c.eye.w-60.845;
 var wall=under;
 if(cut.x<cut.y){
    let dx=(cut.y-cut.x)/72.;
    var total=ZERO;var tr=1.;
    let mu=sat(dot(c.sun.xyz,ray0));
    let forward=pow(mu,6.)+1.31*pow(mu,33.);
    for(var j=0;j<72;j++){
        let range=cut.x+dx*(f32(j)+rand);
        let p=ro+ray*range;
        let f=exhaust(p,t);
        if(f>.001){
            let dia=.33-.105*p.x;
            let sun0=sun*dia;
            let column=.286*f+exhaust(p+.462*sun0,t)*.523+exhaust(p+sun0*1.14,t)*.813+exhaust(p+sun0*2.13,t)*.91;
            let light=exp(-column*1.441);
            let soot=mix(.124,.947,smoothstep(.241,13.,p.y-.227*p.x));
            let sky=vec3f(.251,.314,.412)*(.713+.357*soot-.084*f);
            let key=c.key.rgb*((.141+forward*.139)*light+.026+.014*forward);
            let tint=mix((sky+key)*soot,c.fog.rgb,1.-exp(-range*c.fog.w));
            let seg=1.-exp(-dx*f*1.78/(dia+.087));
            total+=tr*seg*tint;
            tr*=1.-seg;
        }
        if(tr<.013){break;}
    }
    wall=wall*tr+total;
 }
 // Drain cocks on the two cylinders emit cooler, whiter clouds close to the track.
 for(var k=0;k<2;k++){
    let signZ=select(1.,-1.,k==1);
    let head=(ro+vec3f(.622,3.717,.0))*vec3f(1.,1.,signZ);
    let dir=ray*vec3f(1.,1.,signZ);
    let slab=intersectBox(head,dir,vec3f(-15.,-.61,.536),vec3f(.377,2.13,4.613),lim);
    if(slab.x<slab.y){
        let dx=(slab.y-slab.x)/25.;
        var sum=ZERO;var tr=1.;
        for(var j=0;j<25;j++){
            let p=head+dir*(slab.x+dx*(f32(j)+rand));
            let x=max(.0,-p.x);
            let h=.109+x*.114;
            let q=p-vec3f(-x,-.214*(1.-exp(-x*2.33))+.079*x,1.169+.231*x);
            let st=p+vec3f(17.487*t,-.53*t,-1.7*t);
            let a=vapour(st*.173);
            let b=vapour(st*.578+a.rbg*.174);
            let pulse=.473+.437*cos(st.x*1.984+1.34*b.r+3.14159*f32(k));
            let rr=length(q)/(h+.073);
            let density=(1.-smoothstep(.033,1.23,rr-1.6*(a.r-.53)))*smoothstep(.251,.781,.61*a.g+.39*b.r);
            let fade=pulse*exp(-.288*x);
            let fr=1.-exp(-density*dx*c.aux[0].w*fade);
            sum+=tr*fr*(vec3f(.64,.783,.937)+.107*c.key.rgb);
            tr*=1.-fr;
        }
        wall=wall*tr+sum;
    }
 }
 return wall;
}
