if(tag==86.){
    let st=survey(p*1.117,normalize(s.n),basis,4);
    let ash=tex(p.xy*1.739+.89*p.z);
    let b=tex(3.81*p.xz+.431*ash.rg);
    let blaze=pow(sat(.61*b.b+.33*ash.g+.417*st.z+.081),4.);
    a=vec3f(.081,.042,.027)*max(.23,.71+st.z*.82+ash.r*.641);
    n=normalize(n+st.d*.69);
    m=.289;r=clamp(.689+st.g*.43,.264,.881);
    let high=max(0.,2.08-abs(p.x-.513))*.647;
    radiance+=vec3f(1.0,.078,.003)*blaze*4.97*(.118+.81*high);
    if(prm.x>=2.){
        let crust=tex(q.xy*.79+.51*q.z);
        let rim=exp(-max(.0,p.y-4.128)*3.71);
        let mouth=1.-smoothstep(.27,.96,abs(p.z));
        let seep=exp(-abs(p.y-4.147+.031*crust.r)*14.);
        let bleed=select(.186+.623*mouth,.241+.137*mouth,prm.x>2.5);
        let wave=1.+.037*sin(c.eye.w*18.31+p.x*8.21)+.073*sin(c.eye.w*23.87+p.z*7.31);
        let scatter=max(.371,.594+crust.g*.931+st.z*.271+ash.r*.34);
        radiance+=vec3f(1.,.139,.013)*rim*wave*scatter*(bleed+.89*seep);
    }
 }
 if(tag==87.||tag==88.||tag==89.||tag==90.||tag==91.||tag==92.||tag==16.){
    let hit=tag==88.||tag==92.;
    let flow=tag==16.&&prm.x<.5;
    let contact=p.xz-vec2f(.529,.0);
    let mag=length(contact);
    let angle=atan2(contact.x,contact.y);
    let u=c.eye.w;
    let flight=u-uv.y;
    let stream=vec2f(q.z*3.17+.19*sin(6.631*q.x-1.77*q.y)+.043*sin(18.9*flight),2.27*flight);
    let st=select(p.xz*vec2f(.49,1.04)-vec2f(.231,.029)*u,stream,flow);
    let ripple=tex(st+.031*vec2f(sin(9.4*u+21.4*mag),cos(28.*mag-u*5.13)));
    let oxide=tex(st*1.961+ripple.rg*.11+vec2f(.0,-.074*u));
    let skin=tex(st*7.42-oxide.rb*.207);
    let detailed=tex(st*18.6+.06*skin.gb);
    let temp=.437*ripple.r+.28*oxide.b+.18*skin.r+.103*detailed.g;
    let hot=smoothstep(.22,.747,temp);
    let froth=.62*oxide.r+.38*skin.g;
    let pool=smoothstep(.086,.637,mag);
    let rot=exp(-2.31*mag)*sin(31.*mag-20.*u+.81*ripple.b);
    let glacier=smoothstep(.507,.718,froth+.29*(abs(p.z)-.28))*pool;
    var slag=select(glacier,.74*smoothstep(.65,.801,froth),flow);
    let rad=.31+.44*hot+.19*detailed.b;
    let stable=select(.398+.817*hot+.41*rot,.864+.584*hot,flow||hit);
    let surfaceHeat=select(2.427+2.63*rad,5.451+2.827*rad,flow||hit);
    if(tag==89.){slag=.71+.27*smoothstep(.31,.52,temp);}
    if(tag==90.){slag=smoothstep(.3,.88,hash(mo.w*64.7))*.43;}
    let fresh=vec3f(1.,.181+.243*rad,.018+.077*hot)*surfaceHeat*stable;
    let dull=vec3f(1.,.087,.012)*(.213+.712*hot);
    let ridge=pow(sat(.47+.5*sin(mag*43.-26.*u+3.73*ripple.g)),2.)*exp(-mag*2.9);
    a=mix(vec3f(.381,.162,.083),vec3f(.036,.028,.027),slag);
    m=.29+.26*slag;
    r=.369+.33*slag;
    emission=.0;
    n=normalize(n+vec3f(skin.g-.5,.0,oxide.b-.5)*.81+vec3f(sin(angle),.0,cos(angle))*rot*.71);
    if(flow){n=normalize(n+vec3f(.33*oxide.g,.22*ripple.b,skin.g-.5)*.24);}
    radiance+=mix(fresh,dull,slag)+vec3f(1.,.39,.109)*ridge*4.611;
    if(tag==90.){radiance*=2.38;}
 }
 if(tag==93.||tag==94.){
    let st=spatial.xy+vec2f(.71,-.43)*spatial.z;
    let p0=survey(spatial*.429,normalize(s.n),basis,6);
    let turning=length(q.xy);
    let angle=atan2(q.x,q.y);
    let grit=tex(st*1.193);
    let grooves=sin(2371.*turning+5.341*grit.b);
    let score=tex(vec2f(.087*angle,14.61*turning)+.002*grit.rg);
    let wearMark=tex(st*.283);
    let deposit=smoothstep(.467,.811,.7*grit.r+.36*wearMark.g+.19*score.b);
    let rim=smoothstep(.861,1.017,turning);
    let smoothEdge=select(.13,.74,tag==94.);
    let hotEdge=max(rim*.83,smoothEdge);
    let slick=mix(vec3f(.079,.048,.036),vec3f(.136,.071,.032),.86*wearMark.g);
    let soot=clamp(.24+.87*deposit-.57*hotEdge,.031,.818);
    a=mix(a,slick,soot);
    a*=max(.15,.598+.296*score.g+.583*grit.r+.318*p0.z+.102*grooves);
    r=clamp(mix(.521,.184,hotEdge)+.109*(score.r-.5)+.086*grooves+.163*p0.g,.132,.789);
    n=normalize(n+p0.d*.21+vec3f(cos(angle),sin(angle),.0)*(.024*grooves));
    m=.921-.181*soot;
 }
 // SCENE_MATERIALS
