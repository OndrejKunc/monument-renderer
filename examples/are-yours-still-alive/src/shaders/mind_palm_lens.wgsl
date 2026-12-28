// The crossing remains small enough to leave the negative space open.
// The azure flow reaches the human fingertip before it changes to gold.
// BODY
 if(c.fx.w==704.&&c.aux[0].x>-.48){
    let elapsed=c.aux[0].x;
    let spread=smoothstep(-.474,.017,elapsed);
    let open=smoothstep(-.47,-.157,elapsed);
    let release=smoothstep(-.117,.089,elapsed);
    let centre=mix(c.aux[4].xyz,c.aux[3].xyz,spread*.613);
    let tangent=c.eye.xyz+ray*((centre.z-c.eye.z)/ray.z);
    let st=(tangent-centre).xy;
    let r=length(st);
    let glow=exp(-s2((elapsed-.039)*7.31));
    let blue=vec3f(.164,.614,1.);
    let gold=vec3f(1.,.43,.083);
    let pearl=vec3f(1.,.867,.64);
    let hue=mix(blue,gold,release);
    let spot=exp(-32.71*r)*(.417+.971*glow);
    let beam=exp(-abs(st.y)*147.-11.41*abs(st.x))+.847*exp(-abs(st.x)*166.-14.1*abs(st.y));
    let halo=exp(-4.113*r)*(.054+.071*glow);
    col+=open*(hue*halo+mix(hue,pearl,.61)*(spot+beam*glow*.761));
 }
