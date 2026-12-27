// Ray intersection with the meniscus of the pressure gauge crystal.
// The clerestory moves at a different speed to both the rim and the scale.
fn crystal(ray:vec3f,lim:f32,under:vec3f)->vec3f{
    let ro=c.eye.xyz;
    let z=.204;
    let d=(z-ro.z)/ray.z;
    let glass=ro+ray*d;
    let xy=glass.xy;
    let radius=length(xy);
    if(d<=.0||d>lim+.001||radius>.538){return under;}
    let dull=textureSampleLevel(field,smoothRep,xy*1.72,.0);
    let abrasive=textureSampleLevel(field,smoothRep,xy*14.77,.0);
    let surface=normalize(vec3f(xy*(.206+.051*radius)+.0017*(dull.rb-.5),1.));
    let reflection=reflect(ray,surface);
    let coat=.032+.631*p5(1.-abs(dot(ray,surface)));
    let footprint=reflection.xy/max(.271,reflection.z);
    let skylight=spin(-.124)*(footprint-vec2f(.13,.317));
    let hatch=fract(skylight*vec2f(11.13,8.483));
    let st=textureSampleLevel(field,smoothRep,skylight*vec2f(1.76,.161),.0);
    let bars=smoothstep(.034,.12,min(hatch.x,hatch.y))*(1.-smoothstep(.92,.98,max(hatch.x,hatch.y)));
    let frames=(1.-smoothstep(.194,.211,abs(skylight.y)))*(1.-smoothstep(.493,.534,abs(skylight.x)));
    let rim=pow(smoothstep(.318,.53,radius),2.);
    let env=probe(reflection,1,c.probe.y,2.073);
    let radiance=env*.227/(1.+.037*vmax(env));
    let white=vec3f(.647,.872,1.)*frames*bars*(.349+st.g*1.218)*5.73;
    let rimLight=vec3f(1.,.706,.344)*(rim*.581+pow(sat(dot(normalize(vec2f(.993,-.29)),skylight.xy)),7.)*.334);
    let dust=smoothstep(.69,.842,abrasive.b+.21*(dull.b-.5));
    let scratch=1.-smoothstep(.001,.008,abrasive.a+.043*st.r);
    let dirt=(.521+dull.g)*.019+rim*.144+.371*dust+.273*scratch;
    let reflected=radiance+white+rimLight;
    return under*(1.-coat-.49*dirt)+reflected*coat+dirt*vec3f(.176,.159,.119);
}
// BODY
if(c.fx.w==240.){col=crystal(ray,dist,col);}
