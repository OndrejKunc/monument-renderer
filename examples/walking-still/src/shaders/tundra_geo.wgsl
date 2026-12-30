// The absolute header of a stable palette is stored in each animal's record.
// The two influences in uv.x are literal integers. The blend in uv.y remains
// continuous across the entire limb, ear or chain of trunk sections.
fn tuskerJoint(vertex:Vertex,item:Object)->mat4x4f{
    let start=u32(item.motion.x);
    if(vertex.uv.x<0.){
        let bits=vec2u(abs(vertex.uv));
        let upper=start+(bits.x>>16u);
        let parts=vec4f(vec4u((bits.x>>8u)&255u,bits.x&255u,(bits.y>>8u)&255u,bits.y&255u));
        let w=parts*(1./max(1.,dot(parts,vec4f(1.))));
        return things[start].m*w.x+things[start+1u].m*w.y
               +things[upper].m*w.z+things[upper+1u].m*w.w;
    }
    let code=u32(vertex.uv.x);
    let a=things[start+(code>>6u)].m;
    if(vertex.uv.y<=.0){return a;}
    let b=things[start+(code&63u)].m;
    return a*(1.-vertex.uv.y)+b*vertex.uv.y;
}
// BODY
 if(tag>=431. && tag<=438.){
    // The thin trailing margin lags the heavy fan and the lower lobe
    // settles last. The rolled edge and the wool under it carry the same
    // ear joints, so both follow this bend down to their shared seam.
    let b=v.uv.x;
    let earFibre=tag==432. && (b==66. || b==67. || b==128. || b==192.);
    if(tag==433. || earFibre){
        let side=sign(p.z);
        let reach=smoothstep(.637,1.597,abs(p.z));
        let lobe=1.-smoothstep(1.59,2.77,p.y);
        let swing=1.941*c.eye.w+6.283185*ob.motion.y+.263*side;
        let trail=.63*reach+.56*lobe+.23*sin(p.y*8.6);
        let pulse=sin(swing-trail)+.364*sin(3.*swing-2.6*trail);
        let curl=reach*reach*(.041+.031*lobe);
        p+=vec3f(curl*pulse,-.41*curl*cos(swing-trail),side*.59*curl*pulse);
    }
    p=(tuskerJoint(v,ob)*vec4f(p,1.)).xyz;
    if(tag==432. && ob.params.x>.5){
        let phase=v.pos.x*5.7+v.pos.z*2.9+c.eye.w*3.23;
        let fly=smoothstep(.647,.986,v.ao);
        let gust=.51+.49*sin(.77*c.eye.w-2.1*v.pos.x-.93*v.pos.z);
        let drag=.007*gust*(1.-smoothstep(1.63,2.64,v.pos.y));
        p+=fly*vec3f(-.013*sin(phase)-drag,.006*cos(phase*1.41),.011*sin(phase*1.7));
    }
 }
// NORMAL
 if(ob.detail.w>=431. && ob.detail.w<=438.){
    let rig=tuskerJoint(v,ob);
    n=normalize(cross(rig[1].xyz,rig[2].xyz)*v.n.x+
                cross(rig[2].xyz,rig[0].xyz)*v.n.y+
                cross(rig[0].xyz,rig[1].xyz)*v.n.z);
 }
