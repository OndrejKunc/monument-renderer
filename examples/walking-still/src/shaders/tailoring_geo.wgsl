// The cloth has two moving supports. Sweeping a rounded envelope around
// the line between the actual thighs prevents their leading edges cutting
// through the linen. At the top the same coordinate rides the belt instead.
// The cloth is constrained against a tapered support aligned to each
// femur. A slanted cylinder is wider in horizontal section at full stride.
fn clearThigh(p0:vec3f,bone:mat4x4f,hip:vec3f,knee:vec3f,pleat:f32,f:f32)->vec3f{
 let xAxis=normalize(bone[0].xyz);
 let a=(bone*vec4f(hip,1.)).xyz;
 let b=(bone*vec4f(knee,1.)).xyz;
 let axis=b-a;
 let station=clamp(dot(axis,p0-a)/dot(axis,axis),.0,.974);
 let bow=.014*sin(3.141592*station);
 let diff=p0-(a+station*axis+xAxis*bow);
 let r=length(diff);
 let pad=.119-.006*f-.025*station+.66*pleat;
 let sep=pad-r;
 let liftDistance=.5*(sep+sqrt(sep*sep+.000023));
 return p0+diff*(liftDistance/max(.0001,r));
}
fn shoreFold(q:vec3f,base:u32,f:f32)->vec3f{
 let waist=things[base].m;
 let boneA=things[base+5u].m;
 let boneB=things[base+16u].m;
 let y=q.y;
 let length0=mix(.251,.314,f);
 let u=sat((.941-y)/length0);
 let section=length(q.xz);
 let dir=q.xz/max(.001,section);
 let pleat=section-.16;
 let point=vec3f(.019+(.159-.022*f+pleat)*dir.x,y,(.206-.033*f+pleat)*dir.y);
 let fitted=(waist*vec4f(point,1.)).xyz;
 let hip=mix(vec3f(.007,.875,.091),vec3f(-.004,.865,.092),f);
 let knee=mix(vec3f(-.012,.458,.133),vec3f(-.007,.45,.109),f);
 let along=(hip.y-y)/(hip.y-knee.y);
 let joint=mix(hip,knee,along);
 let a=(boneA*vec4f(joint,1.)).xyz;
 let b=(boneB*vec4f(joint*vec3f(1.,1.,-1.),1.)).xyz;
 let middle=.5*(a+b);
 let d=.5*(a-b);
 let bearing=normalize(waist[0].xz);
 let side=vec2f(-bearing.y,bearing.x);
 let radial=bearing*dir.x+side*dir.y;
 let dotSide=dot(d.xz,radial);
 let offset=tanh(19.*dotSide);
 let contact=middle+offset*d;
 let back=max(-dir.x,.0);
 let phase=3.47*c.eye.w+17.*y+15.*q.z-8.*q.x;
 let bias=sin(phase)+.47*sin(1.63*phase-1.11*c.eye.w);
 let edge=.0073*bias*u*u;
 let sc=length(waist[1].xyz);
 let radius=(.124-.01*f+.015*dir.x*dir.x+.008*u*u+.011*(1.-u)+pleat+edge)*sc;
 let rise=u*(.0075*bias-.005+.003*sin(25.*q.z-4.1*c.eye.w));
 let drag=(-.016-.028*back+.013*dir.y)*u*u;
 let free=contact.xz+radius*radial+drag*bearing;
 let hemPoint=vec3f(free.x,contact.y+rise,free.y);
 let wrapped=mix(fitted,hemPoint,smoothstep(.018,.152,.941-y));
 let anchor=clearThigh(wrapped,boneA,hip,knee,pleat,f);
 let signB=vec3f(1.,1.,-1.);
 let lowered=clearThigh(anchor,boneB,hip*signB,knee*signB,pleat,f);
 return mix(wrapped,lowered,smoothstep(.003,.034,.941-y));
}
// BODY
 if(ob.params.y== -75. && ob.detail.w==105. && ob.motion.w>.0){
    p=shoreFold(v.pos,v.index-u32(ob.motion.w),select(.0,1.,ob.params.z== -91.));
 }
// NORMAL
 if(ob.params.y== -75. && ob.detail.w==105. && ob.motion.w>.0){
    // Inverse transpose of the local deformation. This rotates the normals
    // of the rolled edge and individual stitches as well as the fabric.
    let index=v.index-u32(ob.motion.w);
    let female=select(.0,1.,ob.params.z== -91.);
    let dx=shoreFold(v.pos+vec3f(.00041,.0,.0),index,female)-local;
    let dy=shoreFold(v.pos+vec3f(.0,.00041,.0),index,female)-local;
    let dz=shoreFold(v.pos+vec3f(.0,.0,.00041),index,female)-local;
    let cofactor=cross(dy,dz)*v.n.x+cross(dz,dx)*v.n.y+cross(dx,dy)*v.n.z;
    n=normalize(cofactor+1.e-14*n);
 }
