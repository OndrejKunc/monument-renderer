// The skin is continuous from neck to brow. A tawny rim behind the ear
// warms the thinner cartilage. The occipital hair line fades naturally.
fn mindAnisotropy(T:vec3f,L:vec3f,V:vec3f,width:f32)->f32{
    let sweep=dot(T,normalize(L+V));
    return exp(-s2(sweep/width));
}
// Radiant plasma under the skin. Input in metres so a fingertip, cheek,
// collar and full-length figure retain the same luminous grain. Two
// different crest spacings intersect and light up as the pulse travels.
fn mindPlasma(p:vec3f)->f32{
    let b=floor(p);
    let g=fract(p);
    let f=g*g*(3.-2.*g);
    let a=b.xy+vec2f(37.,113.)*b.z;
    let c0=vec4f(h2(a),h2(a+vec2f(1.,.0)),h2(a+vec2f(.0,1.)),h2(a+1.));
    let s=a+vec2f(37.,113.);
    let c1=vec4f(h2(s),h2(s+vec2f(1.,.0)),h2(s+vec2f(.0,1.)),h2(s+1.));
    let j=mix(c0,c1,f.z);
    return mix(mix(j.x,j.y,f.x),mix(j.z,j.w,f.x),f.y);
}
fn mindStars(st:vec2f,t:f32,d:f32)->vec3f{
    let cell=floor(st);
    let rng=h2(cell);
    let peak=.21+.58*vec2f(h2(cell+vec2f(17.,.0)),h2(cell+vec2f(.0,29.)));
    let delta=fract(st)-peak;
    let radius=.013+.043*rng*rng;
    let size=max(radius,d);
    let power=s2(radius/size);
    let atom=power*exp(-dot(delta,delta)/s2(size));
    let haze=exp(-dot(delta,delta)/.016);
    let shine=pow(.5+.5*cos(rng*33.+t*(1.9+rng)),3.);
    let flux=(atom*7.44+haze*.47)*(.18+shine)*(.26+2.7*rng*rng);
    return mix(vec3f(1.,.466,.073),vec3f(.131,.688,1.),smoothstep(.41,.57,h2(2.1*cell)))*flux;
}
fn mindConstellation(q:vec3f,n:vec3f,t:f32,phase:f32)->vec3f{
    let hot=vec3f(1.,.374,.041);
    let cold=vec3f(.049,.526,1.);
    let g=q*18.62;
    let m=g+vec3f(.47*sin(g.y*1.615+.94*g.z),.27*sin(g.x*2.7),.173*sin(g.y*3.1+g.x));
    let fieldA=mindPlasma(.714*m+vec3f(23.,17.,1.));
    let fieldB=mindPlasma(m.yzx*1.74+vec3f(.73,15.,9.67));
    let veins=mindPlasma(4.31*g.yzx+vec3f(7.,50.,19.));
    let current=.29*t+.397*g.y+.133*g.z+.13*sin(.714*g.x+.9*t);
    let A=fieldA+.113*(fieldB-.5)+.047*(veins-.5)+.018*cos(current*TAU);
    let B=fieldB+.157*(fieldA-.5)+.119*(veins-.5);
    let primary=abs(A-.487);
    let secondary=abs(B-.542);
    let amp0=exp(-s2(primary/.12));
    let amp1=exp(-s2(secondary/.073));
    let flux0=exp(-s2((fract(current+fieldB*.5)-.5)*7.71));
    let flux1=exp(-s2((fract(.39*t-.39*g.y+fieldA)-.5)*9.17));
    let mask0=.26+1.11*smoothstep(.071,.873,fieldB);
    let mask1=.18+1.36*smoothstep(.179,.83,fieldA);
    let line0=exp(-s2(primary/.0091))+.36*exp(-s2(primary/.024));
    let line1=exp(-s2(secondary/.011))+.31*exp(-s2(secondary/.031));
    let val0=(.081+.936*line0+.161*amp0)*mask0*(.581+flux0);
    let val1=(.063+.757*line1+.121*amp1)*mask1*(.506+flux1);
    let density=g.xz+g.y*vec2f(.53,.927);
    let alpha=length(fwidth(g));
    let stars=mindStars(2.31*density,t,alpha*.87);
    let flecks=mindStars(7.5*(g.xy+vec2f(-.73,.476)*g.z),-t,alpha*2.71);
    let sparks=stars*(.16+.42*(amp0+amp1))+.287*flecks*(.3+amp0*amp1);
    let rim=(.027+.031*fieldA)*mix(hot,cold,sat(.5+n.x*.73));
    return phase*(hot*val0+cold*val1+sparks+rim);
}
// BODY
 if(tag>=791.&&tag<=794.&&c.eye.w>114.55&&c.fx.w!=325.){
    let signal=smoothstep(114.55,115.5,c.eye.w);
    let strength=select(1.,.41,tag==792.);
    let edge=pow(1.-sat(dot(v,n)),2.47);
    radiance+=mindConstellation(q,n,c.eye.w,signal)*strength*(.94+.913*edge);
 }
 if(tag==793.){
    let st=q.xy+.427*q.zy;
    let cloth=textureSampleLevel(field,smoothRep,.419*st,1.);
    let fibre=textureSampleLevel(field,smoothRep,3.713*st,.0);
    let grain=textureSampleLevel(field,smoothRep,1.471*q.zy,.0);
    let warp=uv.x*143.2+uv.y*5.7;
    let weft=uv.y*561.3+uv.x*6.97;
    let blend=(1.-smoothstep(.143,.784,fwidth(warp)))*(1.-smoothstep(.143,.784,fwidth(weft)));
    let stitch=sin(warp*TAU)*sin(weft*TAU)*blend;
    let wear=smoothstep(.364,.776,cloth.r+.087*grain.b);
    let fres=pow(1.-sat(dot(v,n)),3.31);
    let suede=select(.196,.037,prm.x>=3.);
    let sheen=mix(vec3f(.061,.111,.156),vec3f(.137,.076,.031),step(2.81,prm.x));
    a*=.743+.29*fibre.r+.386*grain.b+.241*stitch;
    a+=wear*sheen*.11;
    n=normalize(n+.124*(fibre.rbg-.5)+.047*(grain.bgr-.5));
    r=clamp(r-.083*wear+.116*(fibre.b-.5),.324,.87);
    radiance+=sheen*(.11+suede*fres)*(.666+grain.g);
 }
 if(tag==791.||tag==792.){
    let amber=vec3f(1.,.452,.171);
    let ice=vec3f(.234,.596,1.);
    let warmLight=normalize(vec3f(.683,.436,-.624));
    let coolLight=normalize(vec3f(-.834,.33,-.563));
    let basis0=mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz);
    let local=normalize((q-vec3f(.0,.021,.011))/vec3f(.079,.091,.101));
    let outward=normalize(basis0*local);
    let fres=pow(1.-sat(dot(outward,v)),2.316);
    let lamp=smoothstep(-.236,.731,dot(outward,warmLight));
    let edge=smoothstep(-.236,.731,dot(outward,coolLight));
    if(tag==791.){
        let fine=textureSampleLevel(field,smoothRep,2.1*q.xy+1.481*q.zy,.0);
        let hue=textureSampleLevel(field,smoothRep,.571*q.xz+.46*q.yz,1.);
        let ear=uv.y;
        let skin=vec3f(.31,.123,.064)*(.83+.413*hue.r);
        let root=smoothstep(-.017,.291,uv.x+(fine.r-.5)*.167);
        let shade=smoothstep(.017,.244,uv.x+.083*hue.b);
        let thin=pow(1.-sat(dot(v,n)),1.413);
        let transmitted=ear*(.39+.61*thin);
        let warmth=vec3f(1.,.19,.043)*(lamp*.247+.043);
        let light=warmth*transmitted+skin*(.037+.186*thin);
        radiance+=light*(1.-root);
        a=mix(skin*(.826+.327*fine.g),vec3f(.027,.014,.009),root);
        a*=1.-shade*.573;
        n=normalize(n+(fine.brg-.5)*.113);
        r=.512+.117*fine.r+.163*root;
    }
    if(tag==792.){
        // Here the geometric normal carries the individual hair tangent.
        let fibre=normalize(s.n);
        let grain=uv.y;
        let grey=smoothstep(.786,.967,grain);
        let tip=smoothstep(.14,.964,uv.x);
        let pigment=mix(vec3f(.027,.014,.008),vec3f(.076,.036,.016),grain);
        let salt=vec3f(.316,.329,.367)*(.476+.938*grain);
        let hair=mix(mix(pigment,vec3f(.193,.167,.141),grey),salt,prm.x);
        let specA=mindAnisotropy(fibre,warmLight,v,.269);
        let specB=mindAnisotropy(fibre,coolLight,v,.264);
        let sweep=mindAnisotropy(fibre,vec3f(.17,.61,.774),v,.368);
        let cuticle=(.328+.73*tip)*(.61+grain);
        let rim=(lamp*amber*(.147+1.12*specA)+edge*ice*(.117+.736*specB))*cuticle;
        let scatter=(.093+.497*fres)*cuticle;
        radiance+=rim*(scatter+.124)+vec3f(.017,.023,.032)*sweep*cuticle;
        a=hair*mix(.117+.384*tip,.417+.571*tip,prm.x);
        radiance+=prm.x*salt*(.077+.137*specA+.147*specB)*cuticle;
        n=normalize(outward+.067*fibre);
        r=.677;m=.014;
    }
 }
