// The eyelid is the first definite shape in the projection.
// BODY
 if(tag==777.){
    let u=uv.x;
    let seed=uv.y;
    let t=c.eye.w;
    let age=t-25.137-.219*seed-.327*prm.x;
    let front=smoothstep(.0,1.574,age);
    let gap=front-u;
    let start=smoothstep(-.084,-.021,gap);
    let tip=exp(-s2(27.*gap))*(1.-smoothstep(.831,.996,front));
    let wave=exp(-s2(21.*(fract(1.71*u-.917*t+.121*seed)-.5)));
    let twinkle=.641+.433*cos(14.1*seed+11.79*u-1.773*t);
    let fold=(1.-smoothstep(.813,.993,u))*(1.-smoothstep(27.476,28.28,t));
    let silver=vec3f(.576,.909,1.);
    let sky=vec3f(.109,.557,1.);
    let colour=mix(sky,silver,seed*.761);
    let energy=(.358+2.593*tip+.793*wave)*twinkle*(.416+seed);
    radiance+=colour*energy*start*fold;
    a=vec3f(.0);m=.95;r=.947;
 }
 if(c.fx.w==700.&&c.aux[5].x>.0&&tag>=760.&&tag<=764.){
    let eye=c.aux[5].y;
    let first=c.aux[5].x;
    let rack=c.aux[5].z;
    let horiz=smoothstep(.014,.276,q.x)*exp(-s2((q.x-.43)*2.617));
    let arc=exp(-s2((q.y-.053)*5.109))*horiz;
    let tilt=sat(dot(s.n,v));
    let pearl=vec3f(.74,.941,1.);
    let ice=vec3f(.136,.622,1.);
    if(tag==762.){
        radiance+=pearl*eye*1.061*horiz*sin(PI*uv.x);
    }
    if(tag==761.||tag==760.){
        let cont=pow(1.-tilt,2.77)*smoothstep(-.187,.207,dot(s.n,v));
        let peak=select(.363,.661,tag==761.);
        let glint=select(.31,1.63,fract(uv.y*963.43)>.737);
        let zone=arc*first*peak+.61*cont*rack;
        radiance+=mix(ice,pearl,cont)*zone*glint*ao;
    }
    if(tag==763.){
        let bolt=exp(-s2((fract(2.013*uv.x+.071*uv.y+.631*c.eye.w)-.5)*16.));
        radiance+=ice*eye*(.047+.397*bolt)*sin(PI*uv.x);
    }
 }
