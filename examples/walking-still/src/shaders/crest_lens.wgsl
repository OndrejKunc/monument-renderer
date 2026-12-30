// A bank of blue haze fills only the lower ground, beneath the walker.
// Integrate it through the moving shoreline, stopping at real silhouettes.
fn crestHaze(rd:vec3f,far:f32,background:vec3f,rand:f32)->vec3f{
    let t=c.eye.w;
    let phase=smoothstep(49.83,51.21,t)*(1.-smoothstep(51.96,53.42,t));
    if(phase<=.0||rd.y>-.011 || far<6.2){return background;}
    let ro=c.eye.xyz+vec3f(c.aux[0].x,.0,.0);
    let cut=intersectBox(ro,rd,vec3f(-36.,-11.,-52.),vec3f(64.,.16,14.),far);
    if(cut.x>=cut.y){return background;}
    let dx=(cut.y-cut.x)/13.;
    var scatter=ZERO;
    var tr=1.;
    for(var k=0;k<13;k++){
        let d=cut.x+dx*(f32(k)+rand);
        let pt=ro+rd*d;
        let st=pt*vec3f(.046,.131,.054)-vec3f(.113,.097,.063)*(t-50.41);
        let drift=vapour(st);
        let tuft=vapour(st*3.12+.128*drift.brg);
        let sheet=smoothstep(.17,.79,.69*drift.g+.37*tuft.b);
        let depth=exp2(-s2((pt.y+4.71-drift.b*2.26)*.343));
        let layer=sheet*depth*phase*smoothstep(6.7,21.7,d);
        let opacity=1.-exp(-dx*layer*.109);
        let r=length(crestEdge(pt.xz));
        let near=exp2(-11.*s2(t-crestDate(r)-.036));
        let ember=vec3f(.219,.062,.013)*near*exp2(-s2(.42*(pt.y+3.46)));
        let moon=vec3f(.026,.039,.079)*(.82+.41*tuft.g);
        scatter+=tr*opacity*(moon+ember);
        tr*=1.-opacity;
    }
    return scatter+tr*background;
}
// The two closest cooking fires catch a narrow column of downdraught.
// Integrate only the part between the roofline and the viewer.
fn crestCooking(rd:vec3f,far:f32,background:vec3f,rand:f32,source:vec2f)->vec3f{
    let t=c.eye.w;
    let ro=c.eye.xyz+vec3f(c.aux[0].x-source.x,4.466,-source.y);
    let box=intersectBox(ro,rd,vec3f(-1.3,-.03,-.89),vec3f(.7,1.76,.66),far);
    if(box.y<=box.x){return background;}
    let dx=(box.y-box.x)/11.;
    let morning=smoothstep(52.22,52.92,t)*(1.-smoothstep(54.18,56.02,t));
    var trans=1.;
    var scatter=ZERO;
    for(var i=0;i<11;i++){
        let pt=ro+rd*(box.x+dx*(f32(i)+rand));
        let height=max(.0,pt.y);
        let rise=height/(.37+.66*height);
        let drift=vec2f(-.19-.24*rise,.081)*height;
        let fume=vapour(vec3f((pt.xz-drift)*1.46+source*.133,height*1.6-.61*t));
        let curl=vec2f(sin(1.7*source.x-3.1*t+5.1*rise),cos(1.351*t-6.47*rise));
        let width=.051+.164*height;
        let q=(pt.xz-drift-(fume.bg-.5)*(.13+.57*height))/width-curl*.39;
        let body=exp2(-dot(q,q)*1.36);
        let fray=vapour(pt*4.74-vec3f(-.43,1.716,.22)*t+fume.rgb*.43);
        let mist=smoothstep(.31,.741,fume.g*.53+fray.b*.47);
        let throat=smoothstep(.0,.13,height)*(1.-smoothstep(.238,1.67,height));
        let opacity=1.-exp2(-4.37*body*dx*mist*throat*morning);
        let glow=vec3f(.92,.326,.065)*exp2(-4.18*height)+vec3f(.143,.174,.241);
        scatter+=trans*opacity*glow;
        trans*=1.-opacity;
    }
    return scatter+trans*background;
}
// BODY
 // The inversion is already integrated by dawn on the old coat. Keep it
 // advecting in the same coordinates on the new one until the wind clears it.
 if(c.fx.w==21. && c.eye.w<53.71){
    let cool=wsInversion(ray,dist,col,rand);
    col=mix(cool,col,smoothstep(52.79,53.71,c.eye.w));
 }
 col=crestHaze(ray,dist,col,rand);
 if(c.eye.w>52.22 && c.eye.w<56.02 && dist>5.2 && ray.y<-.037){
    col=crestCooking(ray,dist,col,rand,c.aux[5].xy);
    col=crestCooking(ray,dist,col,rand,c.aux[5].zw);
 }
