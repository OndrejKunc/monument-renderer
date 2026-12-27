// A single screen-space bounce. Gather energy along a logarithmic spiral, using
// both cosines. Reject samples that face away, cross a depth break or leave the gate.
fn reproject(p:vec3f)->vec3f{
 let h=c.vp*vec4f(p,1.);
 return vec3f(.5+vec2f(.5,-.5)*h.xy/h.w,h.w);
}
fn diffuseBounce(uv:vec2f,p:vec3f,n:vec3f,z:f32,rand:f32,light:vec3f,reflectivity:f32)->vec3f{
 var blind=.0;
 var color=ZERO;
 let rot=mat2x2f(-.73737,.67549,-.67549,-.73737);
 var dir=vec2f(cos(rand*TAU),sin(rand*TAU));
 let dims=c.resolution.xy;
 let rad=z*max(.007,.092*dims.y/c.lens.x);
 let kernel=vec2f(uv*dims);
 let jitter=fract(rand*7.61);
 for(var j=0;j<15;j++){
    dir=rot*dir;
    let u=(f32(j)+jitter)*(1./15.);
    let r=1.45+u*u*dims.y*.087;
    let xy=vec2i(kernel+dir*r);
    if(any(xy<vec2i(0))||any(xy>=vec2i(dims))){continue;}
    let d=textureLoad(distanceTex,xy,0);
    let q=world((vec2f(xy)+.5)/dims,d)-p;
    let l=max(.00001,length(q));
    let omega=q/l;
    let weight=max(.0,dot(n,omega)-.068)*(1.-smoothstep(.0,rad,l));
    blind+=weight*(1.366-.764*u);
    if(weight>.017){
      let emitter=textureLoad(directTex,xy,0).rgb;
      let b=textureLoad(normalsTex,xy,0).xyz*2.-1.;
      let diffuse=emitter/(1.+.49*vmax(emitter));
      color+=weight*diffuse*sat(.28-.84*dot(omega,b))*(.33+.94*u);
    }
 }
 let occ=exp(-.306*blind);
 let indirect=(.024+.27*sqrt(clamp(light,ZERO,WHITE)))*color*.666;
 let ao=mix(max(.083,occ),1.,smoothstep(.45,2.1,lum(light)));
 return light*ao+indirect*c.bokeh.z*(1.-reflectivity*.74);
}
// First-hit radiance along reflected rays. Use actual surfaces when visible. Fade to
// filtered environment lighting at screen borders, silhouettes and rough materials.
fn glossyBounce(o:vec3f,n:vec3f,ray:vec3f,dist:f32,rand:f32,r:f32,m:f32,base:vec3f)->vec3f{
 let eta=reflect(ray,n);
 let f=p5(1.-sat(dot(-ray,n)));
 let amount=(1.-smoothstep(.177,.443,r))*mix(.176+m*.76,1.,f)*c.bokeh.w;
 if(amount<.027){return base;}
 let d=c.resolution.xy;
 let t0=reproject(o+eta*.017*dist);
 let speed=length((t0.xy-reproject(o).xy)*d);
 var stride=dist*clamp(.065/(speed+.000001),.0032,.041);
 let thickness=dist*(.028+.057*r);
 var travel=stride*(1.+rand);
 var prev=.0;
 var hit=vec2f(.0);
 var strength=.0;
 let origin=o+n*dist*.00079;
 for(var j=0;j<18;j++){
    let proj=reproject(origin+eta*travel);
    let uv=proj.xy;
    if(any(uv<vec2f(.002))||any(uv>vec2f(.998))||proj.z<=0.){break;}
    let sample=vec2i(d*uv);
    let diff=proj.z-depth(textureLoad(distanceTex,sample,0));
    if(diff>=0.&&diff<thickness+.48*stride){
       var lo=prev;
       var hi=travel;
       for(var i=0;i<4;i++){
          let mid=(lo+hi)*.5;
          let rayTest=reproject(origin+eta*mid);
          if(rayTest.z>depth(textureLoad(distanceTex,vec2i(d*rayTest.xy),0))){hi=mid;}
          else{lo=mid;}
       }
       hit=reproject(origin+eta*hi).xy;
       let hv=textureLoad(normalsTex,vec2i(hit*d),0).xyz*2.-1.;
       let border=1.-smoothstep(.335,.50,max(abs(hit.x-.5),abs(hit.y-.5)));
       strength=border*smoothstep(-.042,.388,-dot(hv,eta))*(1.-smoothstep(.0,dist*1.376,hi));
       break;
    }
    prev=travel;
    stride*=1.178;
    travel+=stride;
 }
 if(strength<=.0){return base;}
 let az=rand*TAU;
 let st=hit*d+vec2f(cos(az),sin(az))*(.034*min(travel/dist,.5)*r*d.y);
 let bounce=textureLoad(directTex,vec2i(st),0).rgb;
 return base*(1.-strength*amount*.341)+min(vec3f(3.),bounce)*strength*amount*.773;
}
