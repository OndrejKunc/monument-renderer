
// Resolved volume coverage. Keep the wide-angle and non-fire passes
// identical to Monument's thin lens shader, including its gate clamp.
fn practicalCoC(z:f32,at:vec2i)->f32{
 let base=coc(z);
 if(c.fx.w!=13. && c.fx.w!=14.){return base;}
 let mu=textureLoad(result,at,0).a;
 // Negative alpha is reserved for the distant burning tree. Positive
 // coverage continues to travel with the near handheld flame.
 if(mu<-.00001){
    let centre=vec3f(3.69-c.aux[0].x,2.77,-1.23);
    let forward=normalize(world(vec2f(.5),.5)-c.eye.xyz);
    let plane=dot(centre-c.eye.xyz,forward);
    let zFire=clamp(plane,c.optics.z,depth(z));
    let diameter=c.lens.x*c.focus.y*(1./c.focus.x-1./zFire);
    return mix(base,diameter,smoothstep(.011,.193,-mu));
 }
 if(mu<.0005){return base;}
 let nearZ=max(c.optics.z,length(c.aux[5].xyz-c.eye.xyz));
 let projected=c.lens.x*c.focus.y*(1./c.focus.x-1./nearZ);
 return mix(base,projected,smoothstep(.0005,.028,mu));
}

// Substantial occlusion changes during the pass of a bare foot. The
// lighting buffer contains a shutter average, but the lens has a single
// depth sample. At a mixed pixel, borrow only from the solid side of the
// moving contour and let the existing disk supply defocused background.
fn strandEdge(value:vec3f,far:vec4f,pt:vec2i)->vec3f{
 let t=c.eye.w;
 if(c.fx.w!=45. || t<200.36 || t>210.29 || far.a<.094 || c.focus.y<=.0){return value;}
 let cover=textureLoad(result,pt,0).w;
 if(cover<.013 || cover>.984){return value;}
 let gate=max(smoothstep(200.36,202.29,t)*(1.-smoothstep(203.5,205.13,t)),
               smoothstep(207.87,208.65,t)*(1.-smoothstep(209.59,210.14,t)));
 let axis=array<vec2i,4>(vec2i(1,0),vec2i(0,1),vec2i(-1,0),vec2i(0,-1));
 let steps=array<i32,4>(2,4,8,13);
 var body=ZERO;
 var total=.0;
 for(var j=0;j<4;j++){
    for(var i=0;i<4;i++){
       let sample=textureLoad(result,pt+axis[i]*steps[j],0);
       let weight=smoothstep(.934,.987,sample.a);
       total+=weight;
       body+=weight*sample.rgb;
    }
    if(total>.67){break;}
 }
 if(total<.67){return value;}
 let bg=far.rgb/far.a;
 let front=body/total;
 return mix(value,mix(bg,front,cover),gate*smoothstep(.094,.319,far.a)*.89);
}
