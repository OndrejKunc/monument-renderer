// BODY
 if(prm.z== -61. || prm.z== -62.){
    // The stubble catches the coat from the feet up. A single level set
    // crosses both the shaft in his hand and the folds behind his back.
    let rim=51.129+.436*p.y-.191*p.x+.097*p.z+.053*(detail.b-.5);
    let age=c.eye.w-rim;
    if((prm.z== -62.) != (age>=.0)){discard;}
    let fibre=.67+.66*mask.g+.52*fine2.g;
    radiance+=vec3f(.653,.257,.027)*fibre*exp(-s2(age/.019));
 }
 if(tag==431.){
    let u=smoothstep(.15,.96,c.aux[1].z);
    let rel=length(crestEdge(q.xz));
    let age=c.eye.w-crestDate(rel);
    let grade=smoothstep(-.156,.063,age);
    // Normals follow the moving face as it receives direct sunlight.
    let facet=normalize(cross(dpdx(p),dpdy(p))+.00000000001*n);
    n=normalize(mix(facet*sign(dot(v,facet)),n,grade*.824));
    // The survey stores the old cliff height in uv.x. Texturing the
    // upright stone in the flat bank coordinates stretches it vertically.
    let wall=smoothstep(.046,.37,-uv.x)*(1.-grade);
    let strata=vec3f(q.x,uv.x,q.z);
    let slate=rock(strata*vec3f(1.41,1.93,1.41),n,1);
    let pebbles=rock(strata*8.6+vec3f(.175,.351,.098),n,3);
    let garden=rock(q*.77,n,12);
    let sand=tex(q.xz*.217);
    let field=tex(q.xz*.112+vec2f(.0,.815));
    let furrow=smoothstep(.64,1.27,abs(q.z)+.317*(sand.r-.5));
    let shoot=smoothstep(.71,3.8,q.x+field.r*1.43);
    let leaf=smoothstep(.26,.671,field.g)*furrow*grade;
    let chalk=mix(slate.z,garden.z,leaf);
    let footpath=vec3f(.219,.123,.051);
    let harvest=mix(vec3f(.066,.094,.021),vec3f(.31,.22,.036),shoot);
    a=mix(a,mix(footpath,harvest,leaf),u);
    a*=max(.128,.917+1.63*chalk+1.31*pebbles.z+.49*(sand.g-.5)+.31*(field.b-.5));
    let bed=uv.x+.31*q.x+.17*q.z+.074*slate.z+.063*(field.g-.5);
    let fracture=tex(vec2f(.324*q.x-.243*q.z,.691*bed));
    let vein=smoothstep(.611,.772,fracture.b*.74+.26*field.r);
    let joint=abs(fract(bed*2.77+.14*fracture.g)-.5);
    let bedding=(1.-smoothstep(.0,.13,joint))*(.217+.36*fracture.r);
    a*=mix(vec3f(1.),vec3f(.83,.899,.964)*(.786+.386*fracture.r+.56*vein-bedding),wall);
    a*=.813+.217*sat(n.y);
    n=normalize(n+mix(slate.d,garden.d,leaf)*.47+pebbles.d*.347);
    ao=clamp(.76+.22*n.y+.09*field.r+chalk*.64,.49,1.);
    let edge=.69+.099*sin(1.76*q.x)+.081*cos(3.43*q.x-.31)+.046*sin(11.641*q.x);
    let verge=select(edge,1.63+.177*sin(1.26*q.x+.782)+.062*cos(6.11*q.x),q.z>.0);
    let roots=abs(q.z)-verge+.124*(sand.r-.5)+.086*pebbles.z;
    let rowshade=smoothstep(-.209,.151,roots)*smoothstep(.51,1.84,q.x)
                *(1.-smoothstep(2.56,3.54,abs(q.z)))*grade;
    let track=(1.-smoothstep(.32,1.43,abs(q.z)))*u*smoothstep(.0,1.27,q.x);
    let wearMark=tex(vec2f(.246*q.x,.813*q.z)+sand.bg*.046);
    let rut=abs(q.z+.042*sin(q.x*1.63)-.047*(sand.b-.5))-.31;
    let compact=exp(-.623*rut*rut);
    a*=1.+track*(.119+.724*(wearMark.b-.5)+.163*compact);
    n=normalize(n+track*vec3f(.077*(wearMark.g-.5),.0,.078*sin(14.*rut)));
    let depth=sin(43.*roots+3.51*field.r);
    a*=1.-rowshade*(.473+.087*depth);
    ao*=1.-.33*rowshade;
    n=normalize(n+rowshade*vec3f(.14*depth,.0,.139*cos(43.*roots)));
    let ember=smoothstep(uv.y-.23,uv.y+.09,c.eye.w)*(1.-c.aux[1].x);
    let spill=exp2(-s.ao*3.)*(.827+.113*sin(c.eye.w*13.+uv.y*13.9));
    radiance+=vec3f(1.,.181,.037)*ember*spill*(.61+.47*detail.b);
    // Break the trace into separate pools, concentrated on actual hearths.
    let hue=tex(q.xz*.052+.09*sand.bg);
    let torch=age+.021+.232*(hue.g-.5)+.036*(sand.b-.5);
    let heat=exp2(-24.*torch*torch)*smoothstep(.0,1.76,rel);
    let row=smoothstep(.47,.81,.62*hue.r+.38*field.b);
    let sparks=exp2(-s.ao*1.66)*(.76+.91*detail.r);
    let pooled=heat*(.049*row+.82*sparks+.017);
    radiance+=vec3f(.741,.299,.043)*pooled;
 }
 if(tag==210.){
    let root=ob.m[3].xz+vec2f(c.aux[0].x,.0);
    let age=c.eye.w-crestEar(root,mo.x);
    let rise=smoothstep(.0,.58,age);
    let gold=exp2(-s2(1.81*(age-.71)))*(.53+.33*mo.x);
    let kernel=smoothstep(.56,.84,q.y);
    a=mix(vec3f(.186,.251,.044),a,.36+.64*rise);
    radiance+=vec3f(.993,.532,.076)*gold*(.031+.27*kernel)*s.ao;
 }
 if(tag==425.){
    let home=ob.m[3].xz+vec2f(c.aux[0].x,.0);
    let camp=fract(sin(floor(.19*home.x)*.31+floor(.24*home.y)*12.37)*243.1);
    // The light follows the river downstream before cresting the pass.
    let bend=dot(home,vec2f(.7674,-.6411));
    let hour=c.eye.w+.00373*(bend-120.);
    let spark=smoothstep(47.77,48.34,hour-.74*camp);
    emission=ob.detail.y*spark*(.673+.313*camp)*(.91+.21*sin(11.*c.eye.w+home.x*4.));
    emission*=1.-smoothstep(52.82,54.29,c.eye.w);
 }
 if(tag==432.){
    emission*=.83+.31*sin(c.eye.w*13.+mo.w*17.78);
 }
 if(tag==216.){
    // Small reflections travel with the ripples looking up the river at night.
    let ripple=tex(q.xz*vec2f(.117,.64)+vec2f(.0,.43*c.eye.w));
    let bars=tex(vec2f(.17*q.x+.017*ripple.r,.02*q.z));
    let glint=smoothstep(.54,.89,.41*ripple.r+.39*bars.b+.2*detail.b);
    let night=smoothstep(51.75,52.61,c.eye.w)*(1.-smoothstep(53.11,55.71,c.eye.w));
    radiance+=night*vec3f(1.31,.426,.086)*glint*glint;
 }
 // The assembly clock is attached to the bank, independent of the two shot clocks.
 // Within a court, mo.xyz is the fire in the coordinates of the unfolded bank.
 if(tag==206.||tag==207.){
    let night=(1.-smoothstep(53.67,55.88,c.eye.w));
    let eyelet=mo.xyz-p-vec3f(c.aux[0].x,.0,.0);
    let lamp=normalize(eyelet+vec3f(.0001));
    let amber=smoothstep(mo.w-.18,mo.w+.16,c.eye.w)*night;
    let reach=(.22+.78*sat(dot(n,lamp)+.1))/(.163+2.49*dot(eyelet,eyelet));
    let breathe=.94+.091*sin(c.eye.w*13.+mo.x*2.7)+.031*sin(c.eye.w*21.+mo.z);
    let bounce=night*vec3f(.098,.144,.247)*(.31+.69*sat(n.y));
    if(tag==207.){
        // Reed bundles run along the slope. Average fine stalks out at distance.
        let fibre=tex(vec2f(uv.x*13.2+.034*mask.g,uv.y*.677));
        let turn=uv.x*91.+.311*mask.r+.127*fibre.g;
        let straw=.5+.5*cos(turn*6.283185);
        let fade=1.-smoothstep(.213,.718,fwidth(turn));
        let groove=(straw-.5)*fade;
        let roll=.59+.51*fibre.r+.335*detail.b+.48*groove;
        let comb=vec3f(-n.z,.0,n.x);
        n=normalize(n+comb*(.47*groove+.411*(fibre.r-.5))+.131*d);
        let tip=1.-smoothstep(.0,.091,uv.y);
        a*=max(.259,roll)*(.119+.881*ao);
        radiance+=a*(bounce*1.02+amber*breathe*reach*vec3f(.934,.478,.197)*(.89+.55*tip));
    }else{
        let lime=survey(spatial*2.13,n,basis,14);
        let daub=tex((q.xy+.63*q.zy)*1.66);
        let h=q.y+.022*daub.r;
        let bricks=h*6.43;
        let flute=abs(fract(bricks)-.5);
        let joint=(1.-smoothstep(.011,.083,flute))*(1.-smoothstep(.13,.5,fwidth(bricks)));
        let smear=smoothstep(.15,.55,mask.b);
        let wall=.821+.39*detail.r+.82*lime.z-.21*joint*smear;
        let wain=1.-smoothstep(.019,.046,abs(h-.233));
        a=mix(a,a*vec3f(.633,.302,.232),wain*smear);
        a*=max(.36,wall)*(.59+.41*smoothstep(-.516,-.133,h));
        n=normalize(n+.482*lime.d+vec3f(.0,.121*joint,.0));
        radiance+=a*(bounce+amber*reach*vec3f(1.246,.531,.214)*breathe);
    }
 }
 if(tag==218.){
    let settled=1.-smoothstep(53.63,56.11,c.eye.w);
    let hot=(1.-smoothstep(.113,.937,uv.y))*(.622+.378*detail.r);
    let blue=exp2(-132.*uv.y*uv.y);
    a=mix(vec3f(.85,.053,.001),vec3f(1.,.634,.133),hot);
    a=mix(a,vec3f(.896,.223,.071),blue);
    emission*=mix(.143,.919,settled)*(.57+.43*hot);
    radiance*=.44+.56*settled;
 }
 if(tag==236.){
    let tone=mix(vec3f(.827,.481,.316),vec3f(1.,.971,.867),.47+.47*sin(mo.y));
    a*=tone;
    emission*=.83+.186*mask.b;
 }

 if(tag==237.){
    // Worn earth between doors. Only the fields beyond the settlement
    // are ploughed. The crests run around the old drainage channel.
    let night=1.-smoothstep(53.61,56.24,c.eye.w);
    let soil=tex(q.xz*vec2f(.079,.423));
    let flour=tex(q.xz*.527+.089*soil.bg);
    let earth=survey(spatial*.891,n,basis,3);
    let mud=tex(q.xz*vec2f(.126,.083)+.047*soil.gb);
    let farm=smoothstep(2.24,4.118,uv.x+soil.r-.53)*smoothstep(.41,.78,mud.b);
    let warp=q.x+sin(.39*q.z)*.73-.71*q.z;
    let bound=abs(fract(warp*.187)-.5);
    let bands=smoothstep(.017,.041,bound)*(.5+.5*cos(warp*15.22));
    let turf=mix(vec3f(.118,.137,.037),vec3f(.381,.248,.082),mud.r);
    let tracks=.763+.27*soil.b+.35*detail.r+.46*(flour.r-.5)+1.46*earth.z;
    let edge=clamp(s.ao,.067,1.);
    let lamp=smoothstep(uv.y-.18,uv.y+.16,c.eye.w)*exp2(-1.912*uv.x);
    a=mix(a,turf*(.591+.559*bands),farm)*max(.31,tracks)*(.173+.827*edge);
    radiance=edge*edge*(radiance*.61+night*(a*vec3f(.104,.129,.19)
                             +lamp*vec3f(.468,.111,.032)*tracks));
    n=normalize(n+earth.d*.481+vec3f(.0,.0,farm*bands*.213));
 }
 // Cool rim on the stepped temple, plus a wash of oil light under the
 // glazed courses. Read on the shadow side even before the sun comes up.
 if((tag==200.||tag==201.||tag==202.||tag==213.)&&prm.z>=51.86&&prm.z<53.14&&prm.w>1.3&&p.y<4.2){
    let night=1.-smoothstep(53.87,56.71,c.eye.w);
    let face=.33+.73*sat(dot(n,normalize(vec3f(-.618,.634,.5))));
    let ledge=1.-smoothstep(.017,.47,abs(q.y-.29));
    let facing=sat(1.-abs(n.y));
    let dusk=vec3f(.081,.121,.207)*face+vec3f(.236,.104,.029)*ledge*facing;
    radiance+=night*a*(.64+.47*detail.r)*dusk;
    if(tag==202.){radiance+=night*a*vec3f(.414,.304,.151);}
 }
