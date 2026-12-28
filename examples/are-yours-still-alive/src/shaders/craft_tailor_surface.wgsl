// The deck and the observers occupy the same plane from shot to shot.
// Project the boots, the handwheel piers and the bodies towards the
// rear of the deck. A diffused lamp makes the umbra widen behind them.
fn meridianStep(p:vec2f,centre:vec2f,dir:vec2f,span:vec2f,pier:bool)->f32{
    let off=p-centre;
    let foot=vec2f(dot(off,vec2f(dir.y,-dir.x)),dot(off,dir));
    let delta=abs(foot.y-.034);
    let far=length(max(abs(foot-vec2f(.0,.556))-vec2f(.322,.29),vec2f(.0)));
    let boot=vec2f(max(.0,abs(foot.x)-span.x-.045),max(.0,delta-.107-span.y));
    let lampDir=normalize(centre-vec2f(-2.741,-6.11));
    let back=max(.0,dot(off,lampDir));
    let pen=off-lampDir*min(1.43,back);
    let spread=1.+1.81*back;
    var shade=.411*exp(-dot(boot,boot)*11.3);
    shade+=.53*exp(-19.*dot(pen,pen)/spread)/spread;
    for(var i=0;i<2;i++){
        let step=abs(foot-(2.*f32(i)-1.)*span-vec2f(.0,.044));
        let base=vec2f(step.x,max(.0,step.y-.078));
        shade+=.766*exp(-125.*dot(base,base));
    }
    if(pier){shade+=.987*exp(-118.*far*far);}
    return 1.-min(shade,.923);
}
// BODY
if(tag==840.){
    let plank=floor((p.z+11.3865)/.233);
    let g=h2(vec2f(13.71,plank));
    let st=vec2f(p.x*.198+g,p.z*1.711-3.54*g);
    let rings=tex(st);
    let body=textile(st*2.7+vec2f(rings.b*.019,rings.r*.012),4);
    let fall=abs(fract((p.z+11.3865)/.233)-.5);
    let gap=smoothstep(.467,.511,fall);
    let splits=smoothstep(.901,.98,cos(731.*st.y+4.*rings.g+13.*st.x));
    let scratches=tex(st*vec2f(2.04,8.7));
    a*=max(.173,.812+.16*g+.18*body.z+.26*rings.b-.073*splits-.331*gap);
    n=normalize(n+vec3f(body.r,.0,body.g)*.193+(scratches.rgb-.5)*.045);
    r=.389+.073*body.w+.079*rings.r+.127*gap;
    let nailRadius=length(vec2f(.771*fract((p.x+.3855)/.771)-.3855,.233*fall-.071));
    let nail=1.-smoothstep(.0041,.006,nailRadius);
    a=mix(a,vec3f(.261,.133,.067),nail);
    m=mix(m,.771,nail);
    var contact=meridianStep(p.xz,vec2f(-2.141,-8.461),vec2f(.4141,.9103),vec2f(.15,.11),true);
    contact*=meridianStep(p.xz,vec2f(-.577,-8.72),vec2f(.1751,.9846),vec2f(.126,.11),false);
    contact*=meridianStep(p.xz,vec2f(1.55,-8.037),vec2f(-.6594,.7518),vec2f(.149,.019),false);
    contact*=meridianStep(p.xz,vec2f(4.551,-8.186),vec2f(-.8016,.5978),vec2f(.15,.11),true);
    contact*=meridianStep(p.xz,vec2f(-4.696,-6.76),vec2f(.5802,.8145),vec2f(.15,.11),false);
    a*=contact;
    r+=.326*(1.-contact);
    m*=contact;
}
if(tag==841.){
    let st=vec2f(q.x+.671*q.z,q.y)+.07*uv;
    let cloth=textile(st*1.62,9);
    let dye=tex(st*6.13+vec2f(.137,.619));
    let felt=tex(st*21.18);
    let sheen=pow(1.-sat(dot(v,n)),3.781);
    let edge=smoothstep(.09,.87,dot(n,normalize(vec3f(-.189,.516,.836))));
    let backlight=vec3f(1.,.51,.21)*edge;
    let blue=vec3f(.32,.54,.981)*(1.-edge)*smoothstep(.0,.89,n.y+.29);
    let rim=(backlight+blue)*sheen;
    a*=max(.355,.896+.33*cloth.z+.11*dye.r+.19*(felt.r-.5));
    r=clamp(r+.117*cloth.w+.071*(dye.r-.5)-.111*sheen,.24,.89);
    n=normalize(n+vec3f(cloth.r,.0,cloth.g)*.157+(felt.bgr-.5)*.049);
    radiance+=rim*(.167+.41*a)+a*.146;
}
