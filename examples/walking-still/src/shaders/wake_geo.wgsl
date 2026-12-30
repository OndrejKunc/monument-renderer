// The last step sheds bright threads. Work *after* deformation so every
// grain has an anatomical source, even in a roll or a raised hand.
// BODY
 if(tag==158.){
    let t=c.eye.w;
    let id=floor(v.ao);
    let u=fract(v.ao)/.97;
    let alive=smoothstep(157.619,158.414,t)*(1.-smoothstep(193.66,198.61,t));
    if(alive<=0.){return ZERO;}
    let ph=hash(id*.61631+1.23);
    let size=hash(id*.4431+.617);
    let speed=hash(id*.2341+.914);
    let thrust=.413+.786*smoothstep(181.73,184.31,t)*(1.-smoothstep(188.93,192.34,t));
    let crest=smoothstep(1.11,1.34,v.pos.y)*(1.-smoothstep(1.44,1.551,v.pos.y));
    let wave=(t-157.)*(1.46+speed*.317)+ph*4.74;
    let orbit=wave-u*4.41;
    let front=smoothstep(157.35,157.93,t);
    let span=(.137+.534*size*size+.313*crest)*(.366+thrust)*front;
    let trail=u*span*alive;
    let f=1.-u*u;
    let pulse=sin(21.*u-wave*4.17);
    // Cap the minimum coverage to a fraction of a pixel. The final
    // energy is integrated at the true fibre width in the material.
    let aurora=smoothstep(167.91,170.43,t)*(1.-smoothstep(174.,175.96,t));
    let width=.00061+.00137*ph*ph;
    let coverage=.223*length(c.eye.xyz-p)/c.lens.x;
    let hot=smoothstep(-.19,.119,v.pos.z)+smoothstep(1.27,1.61,v.pos.y);
    let scale=1.-aurora*sat(hot*1.16+.147);
    let r=max(width,coverage)*f*(.871+.127*pulse)*scale;
    let crosswind=.173*sin(6.31*speed+orbit)+.14*cos(3.43*u+7.*ph-t);
    let lean=sin(7.7*speed+t*.89)+.51*sin(19.*speed+u*5.8-t*2.7);
    let rise=.47*sin(1.73*u+5.1*ph+t*.87)+.91-.63*thrust;
    let twist=thrust*smoothstep(181.73,184.31,t);
    let sweep=.36*twist*sin(4.1*u-.73*t+2.7*ph);
    let backward=.286+1.13*thrust+.431*crest;
    p.x-=trail*backward;
    p.y+=trail*(.813*rise+.49*crosswind+.131*lean+.41*sweep)+r*v.n.y;
    // The solar wind rolls the filaments round the far shoulder before
    // our orbit reaches the raised hand.
    p.z+=trail*(.131*lean+.277*crosswind-.397*twist+.619*sweep-.931*aurora)+r*v.n.z;
 }
