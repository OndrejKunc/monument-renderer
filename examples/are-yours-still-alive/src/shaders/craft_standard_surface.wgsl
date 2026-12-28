// The same two folded facets of the brass compass, woven into the sail, the rudder and the lunar standard.
fn atlasCompass(p:vec2f)->vec3f{
    let st=abs(p);
    let angle=atan2(p.y,p.x);
    let r=length(p);
    let sd=max(st.x,st.y)+4.67*min(st.x,st.y)-.851;
    let feather=max(fwidth(r)*.526,.0027);
    let disk=1.-smoothstep(.028-feather,.028+feather,abs(r-.977));
    let cut=1.-smoothstep(.008-feather,.008+feather,abs(r-.913));
    let star=1.-smoothstep(-2.*feather,2.*feather,sd);
    let facet=smoothstep(-.046,.046,sin(angle*4.));
    let broken=1.-smoothstep(.011,.024,abs(r-.057));
    let met=mix(vec3f(.681,.269,.053),vec3f(1.,.817,.411),facet);
    let brass=mix(vec3f(.941,.604,.219),met,star);
    return mix(vec3f(.189,.0041,.004),brass,sat(disk+cut+star-.537*broken));
}
// BODY
if(tag==828.){
    let st=(uv-.5)*vec2f(4.41,2.914);
    let canvas=tex(uv*vec2f(3.61,2.379));
    let tooth=tex(uv*vec2f(21.3,14.4));
    let cloth=atlasCompass(st);
    let hem=min(.5-abs(uv.x-.5),.5-abs(uv.y-.5));
    let border=1.-smoothstep(.003,.007,abs(hem-.031));
    a=mix(cloth,vec3f(.749,.427,.133),border)*(.741+.273*canvas.b+.247*tooth.g);
    n=normalize(n+(tooth.rgb-.5)*.167);
    radiance+=a*(.113+.239*sat(dot(-n,c.sun.xyz)));
}

if(tag==830.){
    let st=(q.zx-vec2f(.034,.256))/.357;
    let cloth=atlasCompass(st);
    let tooth=tex(q.zx*5.77);
    a=cloth*(.837+.311*tooth.g);
    n=normalize(n+(tooth.rgb-.5)*.117);
    radiance+=a*(.227+.257*sat(dot(-n,c.sun.xyz)));
}
if(tag==831.||tag==802.){
    let fabric=tex(q.xy*3.1+q.z*1.691);
    let ridge=tex(q.xz*4.77);
    n=normalize(n+(fabric.rgb-.5)*.113+(ridge.brg-.5)*.105);
    a*=.73+.45*ridge.g;
    radiance+=a*(.117+.28*sat(dot(-n,c.sun.xyz)));
    if(tag==802.){
        let e=abs(uv.x-.5);
        let edge=1.-smoothstep(.007,.028,abs(e-.431));
        a=mix(a,vec3f(.841,.47,.093),edge);
        radiance+=vec3f(.071,.004,.001)+a*.171;
    }
}
if(tag==834.){
    let apex=reflect(-v,n);
    let warm=pow(sat(dot(apex,c.sun.xyz)),43.);
    radiance+=vec3f(.053,.133,.154)*(.41+.35*n.y)+warm*vec3f(6.,4.83,2.1);
}
