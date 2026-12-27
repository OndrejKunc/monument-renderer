fn droplet(p:vec3f,n:vec3f,frequency:f32,threshold:f32)->vec4f{
   let xz=abs(n.x)>abs(n.z);
   let pos=select(p.xz,vec2f(select(p.x,p.z,xz),p.y),abs(n.y)<.78)*frequency;
   let sector=floor(pos);
   let grain=h2(sector+vec2f(.71,.34));
   let ds=vec2f(h2(sector+11.7),h2(sector*.71-7.31))-.5;
   let d=(fract(pos)-.5-.46*ds)*vec2f(1.,.844);
   let radius=.05+grain*.173;
   let test=1.-smoothstep(radius*.67,radius,length(d));
   let drip=test*step(threshold,h2(sector*1.436+.211));
   let perturbation=select(vec3f(d.x,.0,d.y),select(vec3f(d,.0),vec3f(.0,d.y,d.x),xz),abs(n.y)<.78);
   return vec4f(perturbation*drip/max(.031,radius),drip);
}
// BODY
 if(tag==95.){
    let st=spatial;
    let wrought=survey(st*3.771,normalize(s.n),basis,6);
    let scaleMark=survey(st*14.36,normalize(s.n),basis,4);
    let xz=st.xy+vec2f(.64,.39)*st.z;
    let brassBand=tex(xz*4.143);
    let grit=tex(xz*21.633);
    let grind=tex(xz*vec2f(.863,61.74));
    let weather=.61*wrought.z+.49*scaleMark.z+.47*(grit.r-.5);
    let pits=smoothstep(.633,.81,grit.r*.41+grind.g*.44+.21*brassBand.g);
    let localNormals=mix(.43,.64,grind.r);
    n=normalize(n+wrought.d*.33+scaleMark.d*.49+vec3f(grit.g-.5,grind.r-.5,grit.b-.5)*.069);
    a*=max(.11,.781+.481*brassBand.r+1.63*weather-.29*pits);
    m=clamp(.922-.26*pits+.046*weather,.54,.977);
    r=clamp(.341+.37*wrought.g+.247*scaleMark.g+.271*(grind.g-.5)+pits*.31,.186,.761);
    let umber=vec3f(.081,.039,.022);
    a=mix(a,umber,.561*smoothstep(.671,.901,.65*brassBand.b+.46*grit.b));
    var plateUV=vec2f(.0);var engrave=.0;
    if(prm.x==5.){
        plateUV=vec2f(uv.y*8.14,fract(uv.x*3.73));
        engrave=1.-smoothstep(.21,.261,abs(plateUV.y-.5));
    }
    if(prm.x==6.||prm.x==9.){
        plateUV=vec2f(uv.x*58.,uv.y*3.33-.061);
        engrave=1.-smoothstep(.41,.451,abs(plateUV.y-.5));
    }
    if(prm.x==7.){
        let t=uv.x*58.;
        let crest=(uv.y-.89)*8.547;
        plateUV=vec2f(t,crest);
        engrave=1.-smoothstep(.426,.47,abs(crest-.5));
        let rub=smoothstep(.411,.483,abs(uv.x-.5));
        a*=.814-.527*pow(rub,1.3);
    }
    if(engrave>.0){
        let bst=fract(plateUV)-.5;
        let diamond=abs(bst.y)+.716*abs(bst.x);
        let edge=1.-smoothstep(.024,.058,abs(diamond-.271));
        let curl=abs(bst.y-.23*sin(plateUV.x*TAU));
        let mark=smoothstep(.311,.362,abs(bst.y));
        let foliage=1.-smoothstep(.022,.061,curl);
        let flower=1.-smoothstep(.081,.12,length(bst));
        let line=sat(edge+mark+foliage+flower);
        let base=vec3f(.113,.066,.029)*(.689+.573*grit.r);
        let leaf=vec3f(.74,.414,.111)*(.631+.89*grind.r+weather);
        a=mix(a,mix(base,leaf,line),.783*engrave);
        r=mix(r,.311+.27*scaleMark.g,engrave*.67);
        n=normalize(n+.091*vec3f(bst.x,-bst.y,.01)*line);
    }
    let bead=droplet(st,normalize(s.n),127.,.656);
    let drop=droplet(st+vec3f(.11,.0,.317),normalize(s.n),64.,.908);
    let wet=max(bead.w,drop.w);
    n=normalize(n+.93*(bead.xyz+drop.xyz));
    r=mix(r,.123,wet);
    a*=1.-.41*wet;
    let sparkle=pow(sat(dot(normalize(v+sun),n)),147.)*wet;
    radiance+=sparkle*c.key.rgb*1.436;
 }
if(tag==96.){
    let st=spatial;
    if(prm.x==0.){
        let wool=survey(st*3.21,normalize(s.n),basis,9);
        n=normalize(n+wool.d*.77);
        a*=max(.38,1.+wool.z);
        r=.86+wool.g*.3;
    }else{
        let coat=survey(st*2.7,normalize(s.n),basis,10);
        let dye=survey(st*1.7,normalize(s.n),basis,6);
        let mottled=tex(st.xy*1.681);
        let dirt=smoothstep(.561,.782,mottled.b+coat.z*.264);
        let wear=smoothstep(.727,.841,tex(st.xy*9.772).b+.362*coat.z+.543*dye.z);
        let diamond=vec2f(st.x+st.y,st.x-st.y)*11.76;
        let hatching=pow(sat(.47+.5*cos(diamond.x*TAU)),4.)*pow(sat(.47+.5*cos(diamond.y*TAU)),4.);
        n=normalize(n+.291*coat.d+.33*dye.d+.014*vec3f(sin(diamond*TAU),.0));
        a*=max(.38,1.1+coat.z*.744+dye.z*.56-.451*dirt+.291*hatching);
        a=mix(a,vec3f(.293,.172,.074),wear*.65);
        r=clamp(.321+.321*coat.g+.291*dye.g+.184*dirt,.168,.612);
        m=.546+.26*wear;
        let wet=droplet(st,normalize(s.n),94.,.795);
        n=normalize(n+.63*wet.xyz);
        r=mix(r,.11,wet.w);
    }
 }
