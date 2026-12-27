// The front skin is actually in front of the blades, frames and furniture.
// Reconstruct the plane of a single polygonal bay for Fresnel, refraction
// and the building reflected from the other side of the water.
fn raindrop(st:vec2f,scale:f32,velocity:f32)->vec4f{
    let col=floor(st.x*scale);
    let speed=h2(vec2f(col,777.173));
    let travel=velocity*c.eye.w*(.21+.83*speed);
    let pos=st*scale+vec2f(.021*cos(st.y*79.+col),travel);
    let cell=floor(pos);
    let random=vec2f(h2(cell),h2(cell*.817));
    let offset=(fract(pos)-.5-(random-.5)*.417)*vec2f(1.,.844);
    let rad=.062+.129*h2(cell+.766);
    let len=length(offset);
    let drop=step(.73,h2(cell*.723+.131))*(1.-smoothstep(rad*.71,rad,len));
    let d=offset/rad;
    return vec4f(d*drop,drop*(1.-dot(d,d)),drop);
}
fn rainGlass(rd:vec3f,lim:f32,px:vec2i,base:vec3f)->vec3f{
    let ro=c.eye.xyz;
    let dims=c.aux[3];
    let A=max(.00001,dot(rd.xz,rd.xz));
    let B=dot(ro.xz,rd.xz);
    let D=B*B-A*(dot(ro.xz,ro.xz)-dims.x*dims.x);
    if(D<.0||B>=.0){return base;}
    let coarse=(-B-sqrt(D))/A;
    let centre=ro+rd*coarse;
    let k=round(atan2(centre.x,centre.z)/dims.y);
    let angle=k*dims.y;
    let front=vec3f(sin(angle),0.,cos(angle));
    let along=vec3f(front.z,.0,-front.x);
    let dist=(dims.x-dot(ro,front))/dot(rd,front);
    if(dist<.0||dist>=lim){return base;}
    let p=ro+rd*dist;
    if(p.y<5.78||p.y>61.28){return base;}
    let offset=dot(p,along);
    let dy=p.y-dims.z;
    let storey=round(dy/3.72);
    let top=dy-storey*3.72;
    let edge=min(1.608-abs(top),dims.w*.5-.072-abs(offset));
    if(edge<=.0){return base;}
    let st=vec2f(offset,top);
    let cell=vec2f(k,storey);
    let wash=tex(st*vec2f(.37,.032)+cell*.72);
    let heel=exp(-edge*28.);
    let wave=tex(st*.091+cell*.143);
    let grime=tex(st*vec2f(2.162,.237)+.319*cell);
    let twist=st*vec2f(-.0029,.0038);
    let seed=h2(cell*.143);
    let drift=p.y*.0271+c.eye.w*.12;
    let drip=tex(vec2f(st.x*.743+seed,drift*.161));
    let streak=tex(st*vec2f(.723,.091)+cell*.377);
    let glassBend=(wave.rg-.5)*.013+twist+.008*(grime.bg-.5);
    var wet=vec4f(0.);
    if(dist<21.){
        let coord=st+cell*.387;
        let globule=raindrop(coord,16.3,1.31);
        let bead=raindrop(coord,37.3,.173);
        wet=(globule+bead)*(1.-smoothstep(8.,21.,dist));
    }
    let dribble=.013*(drip.rg-.5)+.011*(streak.rg-.5);
    let relief=glassBend+dribble+.276*wet.rg;
    let diff=.83*along*relief.x+vec3f(.0,relief.y,.0);
    let normal=normalize(front+diff);
    let refl=reflect(rd,normal);
    let fres=pow(sat(1.-abs(dot(rd,normal))),5.);
    let power=.083+fres*.47;
    let horizon=probe(refl,8,-.138,2.033+wash.g*1.14);
    let ribbons=vec2f(atan2(refl.x,refl.z),refl.y)*vec2f(4.29,3.83);
    let cell2=floor(ribbons);
    let hgt=(.042+.237*h2(vec2f(cell2.x,1.671)));
    let windows=vec2f(ribbons.x*14.,ribbons.y*9.);
    let mask=abs(fract(windows)-.5);
    let city=(1.-smoothstep(.0,.014,refl.y-hgt));
    let lit=step(.533,h2(floor(windows)*.34));
    let frame=1.-smoothstep(.32,.425,max(mask.x,mask.y*1.44));
    let area=vec3f(.11,.161,.23)*(.741+wash.g)+lit*frame*vec3f(.767,.463,.204)*.639;
    let high=mix(vec3f(.583,.749,.976),vec3f(.079,.193,.386),smoothstep(.11,.69,refl.y));
    let env=mix(high*.76,area,city)+min(vec3f(1.02),horizon*.35);
    let mist=.086*heel+.027*smoothstep(.561,.83,wash.b);
    let tint=vec3f(.912,.965,.974);
    let shift=wet.rg*vec2f(.012,-.012)*c.resolution.y;
    let pix=clamp(px+vec2i(shift),vec2i(0),vec2i(c.resolution.xy)-1);
    let warped=textureLoad(directTex,pix,0).rgb;
    let glow=wet.w*.531*max(.0,dot(normal,normalize(vec3f(-.16,.83,.44))));
    let sheen=vec3f(.67,.87,1.)*glow*1.6;
    let direct=mix(base,warped,.63*wet.w);
    let clean=mix(direct*tint,env,power);
    let col=mix(clean,c.horizon.rgb,mist)+sheen;
    return mix(base,col,exp(-c.fog.w*dist));
}
// BODY
if(c.fx.w==290.){col=rainGlass(ray,dist,xy,col);}
