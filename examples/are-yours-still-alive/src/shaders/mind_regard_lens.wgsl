// ATLAS_IN_LIGHT
// Photograph the orbital set in the measured corneal dome. The depth
// buffer cuts it off at each eyelid, lash and tear meniscus.
fn regardOrbit(worldPoint:vec3f,colour:vec3f)->vec3f{
    let rotation=transpose(mat3x3f(c.aux[0].xyz,c.aux[1].xyz,c.aux[2].xyz));
    let p=rotation*(worldPoint-c.aux[3].xyz)/.00792;
    let q=.66*p+vec3f(.0,.0,.429);
    let r=length(q.xy);
    if(r>.659 || q.z<.61){return colour;}
    // The transparent cap and the sclera meet at a soft tangent.
    let shell=sqrt(max(.0,1.-s2(r)));
    let cap=.429+sqrt(max(.0,.4356-s2(r)));
    let height=mix(shell,max(shell,cap),1.-smoothstep(.383,.596,asin(r)));
    let error=abs(q.z-height);
    if(error>.004){return colour;}
    let blink=smoothstep(89.775,89.927,c.eye.w);
    let visible=(1.-smoothstep(.001,.004,error))*blink;
    let n=normalize(p);
    let eye=normalize(rotation*(c.eye.xyz-worldPoint));
    let normal=mindCornealNormal(q);
    let mirror=normalize(q-vec3f(.0,.0,.407));
    // Replace the test room's reflection without hiding the fibres
    // under the cornea or the subtle specular bead on the lower lid.
    let previous=mindOcularSky(reflect(-eye,mirror));
    let fres=.024+.167*p5(1.-sat(dot(eye,normal)));
    let lit=smoothstep(-.037,.241,.167-.361*s2(q.x-.113)-q.y);
    let mask=(.481+.519*lit)*(1.-smoothstep(.497,.659,r));
    // Inside the limbus the previous caustic would contaminate the gold
    // emblem. Read the actual stroma through the corneal lens once more.
    let water=refract(-eye,normal,.7485);
    let stroma=(q.xy+water.xy*((q.z-.808)/max(.17,-water.z)))/.483;
    let deep=mindIris(stroma,stroma,c.eye.w,.0)*(.376+.624*lit);
    let rim=max(ZERO,colour-previous*fres*mask);
    let iris=mix(deep,rim,smoothstep(.851,1.103,length(stroma)));

    // Reconstruct the point which reflects this same direction at the cut.
    // The bisector of incident and outgoing rays is the sphere normal.
    // The image moves with his glance, then lands on the live orbital camera.
    let reflected=reflect(-eye,n);
    let h=vec3f(c.aux[0].w,c.aux[1].w,c.aux[2].w);
    let ray=reflected+2.*cross(h,cross(h,reflected)+sqrt(1.-dot(h,h))*reflected);
    let camera=c.aux[4].yzw;
    var contact=normalize(ray+normalize(camera));
    for(var k=0;k<5;k++){
        contact=normalize(ray+normalize(camera-contact));
    }
    let bearing=contact-camera;
    let projected=.5+c.aux[3].w*vec2f(bearing.x,-bearing.y)/(-bearing.z);
    let tall=c.resolution.x<c.resolution.y;
    let sag=smoothstep(.185,.46,abs(projected.x-.446));
    let st=projected-vec2f(.0,select(.079,.067,tall)*sag);
    let edge=max(abs(st.x-.5),abs(st.y-.5));
    let uv=vec2f(clamp(st.x,.003,.997)*.5+select(.0,.5,tall),st.y);
    let pitch=length(vec2f(dpdx(st.x),dpdy(st.y)))*911.;
    let view=textureSampleLevel(atlas,linearAtlas,uv,clamp(log2(max(.01,pitch))-.31,.0,4.)).rgb;
    let crest=select(vec2f(.272,.649),vec2f(.427,.591),tall);
    let distance=length(st-crest);
    let brass=smoothstep(.031,.153,view.r-view.b)*(1.-smoothstep(.087,.117,distance));
    let navy=smoothstep(.017,.231,view.b-view.r);
    let light=view*view*(vec3f(.441,.493,.541)/(1.11-.83*vmax(view)));
    let mark=brass*vec3f(.931,.493,.141)*(.137+.983*view.r);
    let blue=navy*vec3f(.006,.057,.217)*view.b;
    let drop=1.-smoothstep(.317,.466,r);
    let coverage=drop*(1.-smoothstep(.317,.497,edge));
    let glow=(light+mark+blue)*coverage*(.577+.364*lit);
    let shield=1.-smoothstep(.097,.154,distance);
    let figure=mix(.127+.473*smoothstep(.131,.511,vmax(view)),.963,shield);
    let lens=iris*(1.-figure*coverage)+glow;
    // A catchlight travels across the liquid surface independently of
    // the reflected set. A colder, wider glint grazes the opposite edge.
    let b=reflected.xy-vec2f(.459,.177);
    let d=length(b);
    let pin=exp(-s2(d*34.7))*1.81;
    let mist=exp(-d*11.41)*.177;
    let halo=exp(-abs(b.x)*7.3-abs(b.y)*69.)*.074;
    let flare=vec3f(1.,.661,.337)*(pin+mist+halo);
    let streak=spin(-.47)*(reflected.xy-vec2f(-.536,.284));
    let soft=exp(-s2(streak.x*5.61)-s2(streak.y*13.9));
    let ice=vec3f(.137,.331,.517)*soft*.19;
    return mix(colour,lens+mask*(flare+ice),visible);
}
// BODY
if(c.fx.w==706. && c.eye.w>89.775){
    col=regardOrbit(pos,col);
}
