// BODY
if(tag>=822. && tag<=825.){
    let st=p.xz;
    let u=length(st);
    let wave=c.aux[5].y;
    let t=c.eye.w-17.61;
    let signal=exp(-s2(6.*(u-wave)));
    let later=smoothstep(.03,.24,wave-u);
    let life=smoothstep(.0,.371,t);
    let angle=atan2(st.x,st.y);
    let cold=vec3f(.047,.473,1.);
    let warm=vec3f(1.,.392,.023);
    let turn=sin(4.*angle-4.571*t);
    let spoke=exp(-s2(5.1*turn));
    let patina=tex(5.47*st);
    if(tag==822.){
        n=normalize(n+.044*(patina.rgb-.5));
        a*=.916+.17*patina.r;
        radiance+=cold*(.047*later+.327*signal);
    }
    if(tag==823.){
        let halfwave=cos(u*28.+angle*2.-11.4*t);
        let passing=pow(.5+.5*halfwave,4.87);
        let tint=mix(cold,warm,prm.x);
        let strength=.671+2.137*passing+1.927*spoke;
        radiance+=tint*(.027+6.43*signal+strength*later);
        a*=.36+.61*later;
    }
    if(tag==824.){
        let band=floor(u*283.);
        let spokes=floor(angle*187.);
        let hash=h2(vec2f(band,spokes));
        let tracks=silicaReticle(st*1.153+vec2f(.5));
        let clean=smoothstep(.21,.56,tracks.r);
        let spec=silicaFilm(sat(dot(v,n)),269.+tracks.b*67.);
        a*=.481+.683*hash+.621*clean;
        r=.123+.187*tracks.b;
        radiance+=.063*spec*clean+(.083*patina.b+.147*spoke*later+.261*signal)*cold*(.317+tracks.g);
    }
    if(tag==825.){
        let tint=mix(cold,warm,step(.0,cos(angle*12.)));
        radiance+=tint*(.081+life*(1.09+3.1*signal+2.67*spoke+1.61*later));
    }
}
