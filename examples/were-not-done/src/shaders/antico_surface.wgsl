// Pits where the metal cramps of the Flavian facade have been taken out.
// One dark socket crosses two blocks. Their presence and size vary by bed.
fn travertinePit(u:vec2f,g:f32,h:f32)->vec3f{
    let id=floor(u);
    let at=h2(id*1.77+3.);
    let p=fract(u)-vec2f(.11+.71*h2(id+.981),.19+.57*h2(id*2.71));
    let delta=p*vec2f(1.46,1.)*7.652;
    let dist=length(delta)+g*.151+h*.117;
    let broken=(1.-smoothstep(.481,.692,dist))*step(.676,at);
    let bevel=(1.-smoothstep(.678,.874,dist))*step(.676,at)-broken;
    return vec3f(broken,bevel*delta);
}
// BODY
 if(tag==180.||tag==183.){
    let face=normalize(s.n);
    let u=select(p.x,p.z,abs(face.x)>abs(face.z));
    let rho=length(p.xz*vec2f(.892,1.076));
    let outside=tag==183.&&abs(face.y)<.691;
    let sweep=select(u,atan2(p.x*.871,p.z)*83.453,outside);
    let t=select(vec2f(sweep,p.y),p.xz,abs(face.y)>.692);
    let dust=tex(t*.036);
    let chisel=tex(t*.231);
    let fracture=tex(t*.092+.024*chisel.gb);
    let edge1=tex(t*.531+vec2f(.0,.13));
    let ac=tex(t*vec2f(.217,.031));
    let fieldA=rock(p*.212,face,3);
    let fieldB=rock(p*.771,face,1);
    let hole=travertinePit(t*vec2f(.547,.832),edge1.g,fieldB.z);
    let carve=1.-smoothstep(.002,.021,fracture.a+.082*(chisel.b-.5));
    let grain=.73*fieldA.z+.46*fieldB.z+.573*(dust.r-.5);
    let vein=.76+.54*edge1.r+.18*chisel.g+.23*(ac.g-.5);
    let water=smoothstep(.334,.743,ac.g*.679+.38*fracture.b);
    let tide=pow(sat(1.-p.y*.41),2.);
    var factor=vec3f(1.);
    a=ob.pigment.xyz*max(.086,vein+grain*1.6-.572*carve-.363*water-.437*tide);
    n=normalize(n+fieldA.d*.681+fieldB.d*.716+.15*(chisel.rgb-.5));
    if(tag==183.){
        let freq=select(vec2f(.633,1.311),vec2f(.807,1.641),prm.x>=2.);
        let course=t*freq;
        let row=floor(course.y);
        let slab=vec2f(course.x+.5*row+h2(vec2f(row,.141))*.43,course.y);
        let brick=slab+(edge1.rb-.5)*.064;
        let blockId=h2(floor(brick));
        let nearEdge=fract(brick)-.5;
        let d=max(abs(nearEdge.x),abs(nearEdge.y));
        let dd=min(.044,.144*length(fwidth(slab)));
        let gap=smoothstep(.477-dd,.503+dd,d);
        let roll=smoothstep(.451,.502,d);
        let variation=mix(.746,1.264,blockId)*(.713+.53*fracture.r);
        factor*=variation*(1.-.529*gap);
        n=normalize(n+vec3f(nearEdge.x*.34,nearEdge.y*.73,.0)*roll);
        if(prm.x==1.){
            factor*=1.-.893*hole.x;
            n=normalize(n+vec3f(hole.y,hole.z,hole.y)*.71);
            // Mineral wash below the two horizontal string courses.
            let ledge=abs(fract((p.y-1.11)/11.48)-.5);
            let drip=smoothstep(.331,.49,ledge)*smoothstep(.47,.619,ac.b+.123*chisel.b);
            factor*=vec3f(1.)-.317*vec3f(.673,.826,1.)*drip;
        }
        let inAmbulatory=smoothstep(.0,.681,(78.13-rho+.53)/8.64);
        ao*=mix(.96,.462,inAmbulatory);
        factor*=1.-.081*inAmbulatory;
    }
    a=max(vec3f(.011),a*factor);
    r=clamp(.721+.387*fieldB.g+.131*water,.417,.91);
    ao*=.97-.31*carve;
 }
 if(tag==181.){
    let g=rock(p*.168,normalize(s.n),3);
    let st=p.xy+vec2f(.56*p.z,.0);
    let moss=tex(p.xz*.099+p.y*.081);
    let chips=tex(st*.361);
    a*=max(.173,.491+.637*chips.b+.387*moss.g+1.231*g.z);
    if(prm.x==0.){
        let row=vec2f(st.x*2.743,p.y*11.87);
        let cell=row+vec2f(.5*floor(row.y),.0);
        let mortar=1.-smoothstep(.424,.514,max(abs(fract(cell.x)-.5),abs(fract(cell.y)-.5)));
        let seed=h2(floor(cell));
        a=mix(a*vec3f(1.066,.821,.84)*(.754+.531*seed),vec3f(.264,.167,.103),.57*(1.-mortar));
    }
    n=normalize(n+g.d+.173*(chips.rgb-.5));
 }
 if(tag==182.){
    let paving=prm.x==0.;
    let st=p.xz*mat2x2f(.787,.61695,-.61695,.787);
    let fine=tex(p.xz*.352);let algae=tex(p.xz*.048);
    let dirt=tex(.091*st+vec2f(.121,.763));
    let gravel=rock(p*.334,normalize(s.n),3);
    let block=select(vec2f(4.137,4.264),vec2f(.798,1.278),paving);
    let line=st*block;
    let h=floor(line.y);
    let row=line+vec2f(h*.5+h2(vec2f(h,1.323))*.191,.0)+.047*(fine.rg-.5);
    let center=fract(row)-.5;
    let corner=max(abs(center.x),abs(center.y));
    let seed=h2(floor(row));
    let detail=clamp(1.681-length(fwidth(line))*.816,.0,1.);
    let edge=smoothstep(select(.419,.464,paving),.498,corner)*detail;
    let variation=select(.19,.109,paving)*(seed-.5)*detail;
    let daub=.617*dirt.r+.416*algae.b;
    let water=smoothstep(.481,.673,daub+.24*gravel.z);
    let wheel=length(p.xz*vec2f(.867,1.));
    let patina=1.-smoothstep(.0,1.123,abs(abs(wheel-90.57)-1.671+.613*dirt.g));
    a*=max(.094,.541+.52*algae.r+.433*fine.b+variation+.89*gravel.z-.684*edge-.214*water+.116*patina);
    let bump=vec3f(center.x,0.,center.y)*edge;
    n=normalize(n+.683*gravel.d+.268*bump+.083*(fine.rgb-.5));
    r=mix(.773,.243,water*.76+.116*patina);
    ao*=1.-.514*edge;
 }
