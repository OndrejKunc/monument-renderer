// BODY
if(tag==832.) {
    // Internal reflection in the first optical doublet, held to the
    // previous shot's pole star for the first few frames.
    let mvt=c.aux[4].w;
    let st=q.xy;
    let center=vec2f(-.0068,.059)-vec2f(.47,.36)*mvt;
    let r2=length(st);
    let coated=tex(st*3.79);
    let grit=tex(st*31.7);
    let angle=atan2(st.y,st.x);
    let iris=exp(-19.*abs(r2-.824))+.36*exp(-47.*abs(r2-.571));
    let polar=vec2f(angle*2.7,r2*17.);
    let etch=tex(polar);
    let gap=st-center;
    let sd=length(gap);
    let rays=pow(1.-smoothstep(.0,.011,min(abs(gap.x),abs(gap.y))),2.)*exp(-sd*13.);
    let flare=.481*exp(-sd*5.2)+1.16*exp(-sd*28.)+38.71*exp(-sd*142.)+3.12*rays;
    var ice=vec3f(.013,.029,.083)*(.69+coated.b+etch.g*.51);
    for(var j=0;j<3;j++){
        let f=vec3f(26.,69.,149.)[j];
        let field=(st-.086*mvt+r2*r2*st*.48)*f;
        let cell=floor(field);
        let seed=h2(cell+vec2f(3.43,7.82));
        let at=fract(field)-.15-.7*vec2f(h2(cell),h2(cell.yx+.15));
        let starfall=exp(-dot(at,at)*136.);
        ice+=starfall*smoothstep(.924,1.,seed)*vec3f(.973,1.18,1.61);
    }
    let dust=smoothstep(.721,.814,grit.r)*.089;
    let skyColour=mix(ice,vec3f(.037,.278,.383),iris*(.38+.211*etch.r));
    let reflectedSky=smoothstep(.64,.99,r2)*vec3f(.028,.13,.31);
    radiance+=skyColour+reflectedSky+vec3f(.923,1.24,1.78)*flare+dust;
    let arc=abs(length(st-vec2f(.29,.417))-.647);
    radiance+=vec3f(.551,.794,.974)*exp(-arc*43.)*smoothstep(.13,.74,r2)*.173;
    a=vec3f(.011,.026,.072);
    r=.132;
    m=.513;
}
if(tag==833.){
    let edge=pow(abs(dot(n,v)),1.24);
    a=mix(vec3f(.986,.314,.03),vec3f(.98,.776,.243),edge);
    radiance+=a*(1.71+7.13*edge);
}
