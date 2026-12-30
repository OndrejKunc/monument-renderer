// A brass aperture surrounded by two opposed fans of engineered nacre.
// The central lens dilates in the voice band. Gratings run from root to tip.
fn syFeather(n:vec3f,v:vec3f,p:vec3f,st:vec2f,lane:f32,grain:vec4f,voice:f32)->vec3f{
 let ray=reflect(-v,n);
 let sweep=1.-sat(dot(v,n));
 let u=st.y;
 let ridge=.5+.5*cos(st.x*TAU*2.);
 let vein=1.-smoothstep(.0,.034,abs(st.x-.24));
 let sapphire=vec3f(.009,.051,.157);
 let foam=vec3f(.017,.537,.931);
 let ice=vec3f(.581,1.53,2.1);
 let brass=vec3f(1.34,.677,.186);
 let flakes=.5+.5*cos((st.x+.41*u)*TAU*17.+3.1*grain.r);
 let strip=1.-smoothstep(.021,.071,abs(u-.797+st.x*.043));
 let row=fract(21.*u+.089*lane-.79*st.x);
 let engrave=1.-smoothstep(.013,.083,min(row,1.-row));
 let flash=exp(-s2(9.1*(fract(.49*c.eye.w+.73*lane-.671*u)-.5)));
 let colour=mix(sapphire,foam,.67*ridge+.21*flakes);
 let fire=softbox(ray,vec3f(-.51,.94,.46),.139,.311);
 let shine=softbox(ray,vec3f(.56,.74,-.41),.23,.32);
 let enamel=colour*(.087+.616*u+.441*ridge+.137*grain.g);
 let tick=engrave*smoothstep(.71,.93,u);
 let lit=ice*(.574*fire+.297*shine+.71*pow(sweep,2.3)+.58*vein+tick*.38);
 let socket=smoothstep(.0,.421,u);
 let signalWave=(.111+voice*.617)*flash+.113;
 let shimmer=ice*(.47+voice*.661)*exp(-s2((u-.92+.037*lane)/.049));
 return mix(sapphire*.47,enamel+signalWave*foam,socket)+lit+shimmer+strip*brass*.146;
}
// BODY
 if(tag>=490. && tag<=495.){
    let voice=c.backL.w;
    let eye=1.-sat(dot(n,v));
    let sharp=pow(eye,2.71);
    let rv=reflect(-v,n);
    let shine=softbox(rv,vec3f(-.381,.961,.727),.061,.26);
    let copper=vec3f(1.697,.677,.121);
    let blue=vec3f(.049,.93,1.491);
    let frost=vec3f(.716,1.616,2.49);
    var body=a*(.116+.489*sat(dot(sun,n))+.171*weather);
    body+=sharp*blue*.397+shine*frost*.871;
    if(tag==491.){
       body+=copper*(.163+sharp*.851+shine*1.14);
    }
    if(tag==492.){
       body+=mix(blue,frost,sat(a.g))*(.497+sharp*.611+.87*voice);
    }
    if(tag==493.){
       let theta=atan2(q.x,q.y);
       let blade=pow(.5+.5*sin(theta*61.),6.);
       let ring=.35+.26*blade+.114*detail.r;
       body=copper*(.978+voice*1.35+.613*ring)+frost*sharp*.48;
    }
    if(tag==494.){
       body=syFeather(n,v,q,uv,s.ao,detail,voice);
    }
    return GBuffer(vec4f(body,.047),vec4f(n*.5+.5,.89));
 }
