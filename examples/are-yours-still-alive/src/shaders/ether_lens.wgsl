// Survey the sky in angular coordinates. Independent luminosity and
// temperature distributions, with optical integration rather than simply
// rounding a point source to the nearest pixel. The small Moffat wing
// matters on a night pan as the Airy core crosses from pixel to pixel.
fn speckle(uv:vec2f,scale:f32,sigma:f32,f:f32,density:f32)->vec3f{
    let st=uv*scale;
    let id=floor(st);
    let dice=rnd(id);
    if dice.z>density{return ZERO;}
    let v=(fract(st)-.135-.73*dice.xy)/scale;
    let r2=dot(v,v);
    let k=hash(dice.x*7.16+dice.y*.411);
    let power=.216+.541*k+4.86*pow(k,9.)+15.2*pow(k,71.);
    let s=sigma*(.66+.493*k);
    let aa=.496/f;
    let m=s2(s)+s2(aa);
    let photon=exp(-r2/m);
    let inner=.037/s2(1.+r2/(6.31*m));
    let flux=s2(s)/m;
    var glow=(photon+inner)*flux;
    // A very few well-resolved highlights illuminate the optical tube.
    if k>.881 && scale<68.{
        let d=roll2(v,.252)*inverseSqrt(m);
        let r=length(d);
        let halo=.019*exp(-.235*r)+.00121*exp(-.111*r);
        let edges=min(abs(d.y),abs(.8660254*abs(d.x)-.5*abs(d.y)));
        let glint=.071*exp(-.19*r-2.37*edges);
        let feather=1.-smoothstep(.096,.14,length(v)*scale);
        glow+=(halo+glint)*flux*feather*smoothstep(.88,1.,k);
    }
    let chroma=starColour(hash(21.3*dice.y+4.71*dice.z));
    return glow*power*chroma;
}
fn dustBand(rd:vec3f)->vec4f{
    let centre=normalize(vec3f(.489,.833,-.117));
    let st=dot(rd,centre);
    let cloud=veil(.456*rd+vec3f(.16,.71,.35));
    let warp=rd*.596+.057*(cloud.rgb-.5);
    let mass=veil(warp+vec3f(.714,.52,.153));
    let soot=veil(warp*2.347+.047*(mass.rbg-.5));
    let shards=veil(warp*7.641+.12*cloud.bgr);
    let fine=etch(rd.xy*.316+rd.z*vec2f(-.37,.19)+.047*mass.bg,.13);
    let value=.47*cloud.g+.26*mass.r+.147*soot.b+.083*shards.r+.04*fine.b;
    let ridge=st+.069*(mass.r-.5)+.043*(soot.b-.5);
    let envelope=exp(-2.87*abs(st));
    let line=exp(-s2(6.31*ridge));
    let fissure=1.-smoothstep(.013,.161,abs(ridge-.12*(cloud.r-.5)));
    let dark=pow(sat(.69*soot.r+.28*cloud.r+.198*shards.b+.171*fine.b),3.1);
    let transmission=exp(-dark*(.49+2.67*envelope+6.04*fissure));
    let knots=pow(sat(value+.097*shards.g),3.73);
    let region=smoothstep(.22,.793,.57*cloud.r+.43*mass.b);
    let mistColour=mix(vec3f(.111,.479,.913),vec3f(.987,.393,.164),region);
    let stars=(.043+knots)*(1.13+.117*shards.a+1.11*fine.g);
    let band=(.008*envelope+.123*line)*stars;
    let light=band*mix(mistColour,vec3f(1.,.839,.671),line*.67);
    let glow=knots*mistColour*(.014+.037*envelope+.064*line);
    let uv=skyLens(rd);
    let octave=etch(uv*1.41+.153*mass.rg+.019*shards.gb,.1);
    let down=etch(uv*4.631+.019*octave.br+.078*shards.gr,.6);
    let fibre=.67*octave.r+.21*down.r+.12*down.g-.5;
    let lane=exp(-s2(22.*(ridge+.061*fibre-.044*shards.a)));
    let darkFold=sat(1.-lane*sat(.79+2.3*fibre));
    let sootLight=.47+.61*darkFold+.271*octave.b;
    let knots2=pow(sat(.25*octave.b+.71*shards.b+.44*fibre),4.);
    let h2=vec3f(.146,.016,.018)*line*knots2*(.17+.59*transmission);
    let gas=(light+glow)*transmission*sootLight*(1.+1.26*fibre)+h2;
    return vec4f(gas,sat((.33+.79*line+.41*envelope)*(.27+.77*transmission)*sootLight));

}
fn sidereal(rd:vec3f)->vec3f{
    let focal=c.lens.x;
    let uv=skyLens(rd);
    let clouds=dustBand(rd);
    // skyLens magnifies by 1+r^2/4, one radian at field centre is focal pixels.
    let mag=focal/(1.+.25*dot(uv,uv));
    var gems=.937*speckle(uv+vec2f(.3,.61),23.,.000573,mag,.38);
    gems+=.813*speckle(roll2(uv,.531),61.,.000361,mag,.42);
    gems+=.527*speckle(uv-vec2f(.983,.2),127.,.000238,mag,.501);
    gems+=.261*speckle(roll2(uv,2.13)+vec2f(.527,.143),253.,.000144,mag,.47);
    gems+=.147*speckle(roll2(uv,1.31)-vec2f(3.21,.721),439.,.000103,mag,.52);
    return gems*clouds.w+clouds.xyz;
}
fn lensStar(d:vec2f,tint:vec3f,amp:f32)->vec3f{
    let r=length(d);
    let lobe=exp(-abs(d.y)*617.-abs(d.x)*8.43);
    let spread=exp(-abs(d.x)*29.-abs(d.y)*111.);
    let crossbar=exp(-abs(d.x)*311.-abs(d.y)*29.);
    let rim=exp(-r*36.)+.054*exp(-r*4.6);
    return amp*tint*(.19*lobe+.41*spread+.014*crossbar+.74*rim);
}
// BODY
    let sight=normalize(world(px.uv,.837)-c.eye.xyz);
    let sensor=vec2f((px.uv.x-.5)*c.resolution.z,.5-px.uv.y);
    let distZ=depth(z);
    if(z>=1. && c.horizon.w>0.){
        col=c.sky.xyz+c.horizon.w*sidereal(sight);
    }
