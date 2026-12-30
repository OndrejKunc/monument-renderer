// The cloth cache is a stack of 60 Hz spline cages. Evaluate the same
// surface, including its thickness and both derivatives, for all raster
// passes. Even the inside of a curled hem sees the correct shadow.
@group(0) @binding(17) var<storage,read> weaveField:array<vec4f>;
fn weaveBasis(x:f32)->mat2x4f{
 let y=1.-x;
 let xx=x*x;
 let yy=y*y;
 return mat2x4f(vec4f(yy*y,4.-6.*xx+3.*xx*x,4.-6.*yy+3.*yy*y,xx*x)/6.,
                vec4f(-.5*yy,1.5*xx-2.*x,2.*y-1.5*yy,.5*xx));
}
fn weaveCage(q:vec3f,ob:Object,start:f32)->mat3x3f{
 let cols=u32(ob.params.x);
 let rows=u32(ob.params.y);
 let frame=cols*rows;
 let last=ob.params.w;
 let delta=clamp((c.eye.w-start)*60.,0.,last-.001);
 let base=u32(delta)*frame;
 let phase=fract(delta);
 let st=vec2f(fract(q.x)*f32(cols),clamp(q.y,.0,1.)*f32(rows-1u));
 let x=weaveBasis(fract(st.x));
 let y=weaveBasis(fract(st.y));
 var pos=vec3f(0.);
 var dx=vec3f(0.);
 var dy=vec3f(0.);
 for(var j=0u;j<4u;j++){
    let row=base+u32(clamp(i32(st.y)+i32(j)-1,0,i32(rows)-1))*cols;
    var a=vec3f(0.);
    var b=vec3f(0.);
    for(var i=0u;i<4u;i++){
        let at=row+(u32(st.x)+cols-1u+i)%cols;
        let v=mix(weaveField[at].xyz,weaveField[at+frame].xyz,phase);
        a+=v*x[0][i];
        b+=v*x[1][i];
    }
    pos+=a*y[0][j];
    dx+=b*y[0][j];
    dy+=a*y[1][j];
 }
 let out=normalize(cross(dx,dy));
 return mat3x3f(pos+out*q.z,normalize(dx),normalize(dy));
}
// BODY
if tag>=541. && tag<=543. {
    p=weaveCage(v.pos,ob,v.uv.x)[0];
}
// NORMAL
if ob.detail.w>=541. && ob.detail.w<=543. {
    let patchFrame=weaveCage(v.pos,ob,v.uv.x);
    let tangent=patchFrame[1];
    let outward=normalize(cross(tangent,patchFrame[2]));
    n=normalize(mat3x3f(tangent,cross(outward,tangent),outward)*v.n);
}
