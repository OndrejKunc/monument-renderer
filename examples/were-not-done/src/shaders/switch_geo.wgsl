// Feed rollers press out the curl, then the paper springs up past them.
fn curlHeight(pos:vec2f,ob:Object)->f32{
    let y=(ob.m*vec4f(pos,.0,1.)).y;
    let feed=c.aux[1].w;
    let speed=4.*feed*(1.-feed);
    let load=1.-smoothstep(.0,.13,abs(c.eye.w-65.417));
    let end=smoothstep(.327,.505,abs(pos.y));
    let free=smoothstep(.01,.214,abs(abs(y)-1.574));
    let lift=.013+.01*sin(pos.x*8.371+pos.y*3.13)+.061*speed;
    let hand=.5+.4*cos(11.9*pos.x+2.01*pos.y);
    let grain=.00191*sin(17.37*pos.x+6.143*pos.y+sin(pos.x*6.37))+.0021*cos(28.41*pos.y+pos.x);
    let curl=free*(end*lift+speed*hand*.033+(.0043+grain)*(.41+.59*end))*(1.-load);
    let offset=abs(abs(y)-1.574);
    let limit=.1898-sqrt(max(.0,.189*.189-offset*offset));
    return min(limit,curl);
}
// BODY
if(tag==262.){
    p=vec3f(p.xy,p.z+curlHeight(p.xy,ob));
}
// NORMAL
if(ob.detail.w==262.&&ob.params.y<.5){
    let du=(curlHeight(local.xy+vec2f(.001,.0),ob)-local.z)*1000.;
    let dv=(curlHeight(local.xy+vec2f(.0,.001),ob)-local.z)*1000.;
    n=normalize(vec3f(-du,-dv,1.));
}
