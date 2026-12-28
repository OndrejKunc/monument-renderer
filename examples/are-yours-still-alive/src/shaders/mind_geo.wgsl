// The projected face has neither a backing mesh nor eyeballs. Changes in
// density are true geometric displacements rather than texture distortion.
// The seam has the same signed distance as the Python contour loft.
// Move the mandible around a loose hinge, then form the vowel with the
// two lips. Air and sung intensity add a smaller motion around the face.
fn mindArticulate(original:vec3f,g:vec4f,voice:vec2f)->vec3f {
    var p=original;
    let x=abs(p.x);
    let cleft=p.y+.693-.021*exp(-s2((x-.209)/.083))+.008*exp(-s2((x-.076)/.049));
    let opening=.86*g.x;
    let purse=g.y;
    let stretch=g.z;
    let seal=max(.0,g.w);
    let fold=max(.0,-g.w);
    let lower=select(.0,1.,cleft<.0);
    let lip=(1.-smoothstep(.096,.242,x))*exp(-s2(cleft*7.26));
    let cone=(1.-smoothstep(.071,.317,x))*exp(-s2(cleft*6.37));
    let cheek=exp(-s2((x-.374)/.154)-s2((p.y+.393)/.218));
    let jaw=smoothstep(.528,.944,-p.y)*(1.-smoothstep(.28,.583,x));
    let corner=exp(-s2((x-.222)/.086)-s2(cleft*6.81));
    let movement=opening*(.107*jaw+.109*lip*lower);
    p.y-=movement;
    p.y+=lip*(.021*opening*(1.-lower)+.016*seal*(2.*lower-1.)+.007*purse);
    p.y+=corner*(.031*stretch-.014*purse-.015*opening);
    p.y+=cheek*(.011*stretch+.014*voice.x-.009*opening);
    p.z+=cone*(.053*purse-.014*stretch-.015*seal-.041*lower*fold);
    p.z-=opening*(.031*jaw+.012*lip*lower);
    p.x+=p.x*(.197*stretch-.231*purse)*cone;
    p.z+=.013*voice.x*cheek;
    let arch=exp(-s2((x-.371)/.262)-s2((p.y-.172)/.109));
    p.y+=arch*(.017*voice.x+.011*voice.y);
    return p;
}
// BODY
 if(tag==760. || tag==761. || tag==762. || tag==765.){
    let t=c.eye.w;
    let cameo=ob.params.x>.5;
    let life=select(c.aux[0].x,1.,cameo);
    let crest=5.1*p.y+7.86*p.x+2.27*t;
    let front=smoothstep(.01,.53,life-.061*p.y);
    let wave=(.0116*(1.-front)+.0032)*sin(crest);
    p=mindArticulate(p,ob.motion,ob.params.zw);
    p.y+=.023*select(c.aux[1].y,.617,cameo)*exp(-s2((p.y+.681)*7.)-s2((abs(p.x)-.22)*9.));
    p.z+=wave;
    let drift=(1.-front)*select(.117,1.,tag==761.);
    p.x+=drift*.11*sin(.41*t+4.77*p.y);
    p.y+=drift*(.143*cos(crest*.77)-.37);
    p.z+=drift*.149*sin(2.16*p.x-2.67*t);
    if(tag==761.){
        let s=fract(v.uv.y*174381.1);
        let seed=TAU*s;
        let vapor=(.00134+.661*drift+.047*pow(s,14.));
        p+=vapor*vec3f(sin(.86*t+seed),cos(.613*t+seed),sin(1.131*t+seed));
        // Face the tiny light towards the camera, retaining the normal
        // from the original field for edge illumination.
        let eye=c.eye.xyz-ob.m[3].xyz;
        let b=normalize(transpose(mat3x3f(ob.m[0].xyz,ob.m[1].xyz,ob.m[2].xyz))*eye);
        let side=normalize(cross(vec3f(.0,1.,.0),b));
        let up=cross(b,side);
        p+=v.uv.y*(cos(v.uv.x)*side+sin(v.uv.x)*up);
    }
 }

 if(tag==763.||tag==764.){
    let t=c.eye.w;
    let off=v.uv.y;
    let u=v.uv.x;
    let amp=select(.186,.021,tag==764.);
    let phase=1.617*t-7.7*u+1.863*p.x+.63*p.y;
    p.x+=u*amp*(sin(phase)+.331*cos(phase*1.41+4.83*off));
    p.y+=u*amp*(.76*cos(phase*.89+1.54*u)+.481*sin(6.7*u-2.46*t+off));
    p.z+=u*amp*cos(1.47*phase+2.*off);
    if(tag==763.){
        let fold=select(1.-c.aux[2].x,.764,ob.params.x>.5)*u*u;
        p.z+=1.831*fold;
        p.y-=.837*fold;
    }
 }
