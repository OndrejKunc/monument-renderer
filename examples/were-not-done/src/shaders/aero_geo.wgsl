// Load the tyres against the actual slab. The pressure hull, wing and gear
// use the same metre coordinate system, independent of the camera.
// BODY
 if(tag==336.){
    let axis=vec3f(ob.m[0].y,ob.m[1].y,ob.m[2].y);
    let z=dot(axis,p)+ob.m[3].y+3.181;
    let width=.021;
    let hold=max(.0,width-abs(z));
    let height=max(.0,z)+.25*hold*hold/width;
    p+=axis*(height-z)/max(1.e-7,dot(axis,axis));
 }
