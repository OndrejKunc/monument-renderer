// Microscopic finish is attached to each booster through ejection.
// The station lines use actual metres on the lathed tanks.
fn tankJoint(x:f32,w:f32)->f32{
 let d=abs(fract(x+.5)-.5);
 let aa=.6*fwidth(x);
 return (1.-smoothstep(w,w+.00004+aa,d))*w/(w+.61*aa);
}
// BODY
if(tag==440.){
 let crinkle=survey(spatial*.621,normalize(s.n),basis,14);
 let dimple=survey(spatial*.207+.711,normalize(s.n),basis,5);
 let grime=tex((spatial.xy+spatial.zy*vec2f(.47,.02))*vec2f(.619,.091));
 let rimIce=smoothstep(.637,.73,grime.g*.74+weather*.26+crinkle.z*.36);
 let frost=rimIce*smoothstep(.227,.731,a.r)*smoothstep(.31,.77,mask.b);
 n=normalize(n+(.047+frost*.16)*crinkle.d+.194*dimple.d);
 a*=1.+.267*dimple.z+.086*crinkle.z-.043*smoothstep(.558,.7,grime.r);
 a=mix(a,vec3f(.925,.936,.976),frost*.68);
 r+=.057*crinkle.g+.172*dimple.g+.252*frost;
 if(prm.x>.0){
    let u=atan2(q.x,q.z)/TAU;
    let sheets=round(length(q.xz)*6.011);
    let st=vec2f(u*sheets,q.y*.667+.127);
    let seam=tankJoint(st.x,.0038);
    let ridge=tankJoint(st.x,.024);
    let miter=tankJoint(st.y,.0034);
    let spot=tankJoint(st.y,.022)*tankJoint((st.x+.013)*9.,.061);
    let heatField=tex(vec2f(u*1.41,q.y*.113));
    let discoloration=tex(floor(st)*.075).g-.5;
    a*=1.+.109*discoloration-.402*max(seam,miter)-.117*ridge-.363*spot;
    r+=.042*ridge+.121*spot+.069*(heatField.g-.5);
    let sink=sin(TAU*st.x)*(.014+.005*heatField.b);
    n=normalize(n+basis*vec3f(-q.z*.38,.0,q.x*.38)*sink);
 }
}
if(tag==441.){
 let fiber=survey(spatial*1.39,normalize(s.n),basis,8);
 let haze=survey(spatial*1.83,normalize(s.n),basis,5);
 n=normalize(n+fiber.d*.089+haze.d*.224);
 r+=haze.g*.31+fiber.g*.171;
 a*=.947+fiber.z*.329+haze.z*.413;
}
if(tag==442. || tag==443.){
 let rind=survey(spatial*.993,normalize(s.n),basis,14);
 let jacket=survey(spatial*.572,normalize(s.n),basis,10);
 n=normalize(n+.322*rind.d+.293*jacket.d);
 a*=.93+.491*rind.z+.262*jacket.z;
 r+=.176*rind.g+.19*jacket.g;
}
if(tag==444. || tag==446. || tag==447.){
 let aged=select(.13,.41,tag==446.);
 let steel=survey(spatial*1.031,normalize(s.n),basis,5);
 let haz=survey(spatial*.847+.416,normalize(s.n),basis,4);
 let dirt=smoothstep(.477,.761,.58*mask.b+.251*detail.b+.169*weather)*aged;
 let scratch=tex((q.zy+q.xy*.591)*vec2f(.477,8.314));
 n=normalize(n+.241*steel.d+dirt*.62*haz.d+.032*(scratch.rgb-.5));
 a*=.965+.63*steel.z+haz.z*dirt;
 a=mix(a,a*vec3f(.863,.673,.563),dirt);
 r+=.177*steel.g+haz.g*dirt+.174*dirt+.087*(scratch.g-.5);
 if(tag==447.){
   let lap=tankJoint(q.y*32.49,.072);
   let arc=atan2(q.x,q.z);
   let braze=sin(arc*157.)*(1.-smoothstep(.019,.046,fwidth(arc)));
   let stain=sin(21.86*q.y+mask.b*5.7);
   n=normalize(n+basis*vec3f(q.z,.0,-q.x)*(.063*braze));
   a*=vec3f(.928+stain*.14,.981+stain*.041,1.061-stain*.082)*(.921-.46*lap);
   r+=.142*lap+.047*braze;
 }
}
if(tag==448. || tag==449.){
 let powerOn=select(c.aux[1].w,c.aux[0].w,prm.x>.5);
 let age=c.eye.w-146.657;
 let hot=select(.0,smoothstep(.17,.512,age),prm.x>.5);
 let decay=select(1.-smoothstep(154.19,155.71,c.eye.w),1.,prm.x>.5);
 let contour=select(sat(q.y*.485),1.,tag==449.);
 let flow=tex(vec2f(atan2(q.z,q.x)*.972,q.y*.243+c.eye.w*1.981));
 let core=vec3f(.167,.547,1.);
 let hue=mix(vec3f(1.71,.563,.142),core,hot);
 let light=powerOn*(.803+.279*flow.g+.031*sin(c.eye.w*187.));
 let interior=vec3f(.121,.065,.044)*(.95-.38*contour);
 let carbonDust=survey(spatial*1.723,normalize(s.n),basis,4);
 a=interior*(.873+carbonDust.z);
 r+=carbonDust.g*.411;
 n=normalize(n+.473*carbonDust.d);
 ao*=.731-.526*contour;
 let heat=select(smoothstep(148.882,149.11,c.eye.w)*decay,.0,prm.x>.5);
 radiance+=hue*light*(.402+1.191*contour+11.31*pow(contour,3.8))+vec3f(.937,.178,.026)*heat*(.261+.49*contour);
}
if(tag==450.){
 let foil=survey(spatial*1.617,normalize(s.n),basis,4);
 let roll=tex((q.xz+q.yy*vec2f(.639,.77))*1.12);
 let tears=vec3f(.76*roll.w,roll.g,roll.b)-.5;
 n=normalize(n+foil.d*.717+tears*.292);
 a*=.971+foil.z*.437+roll.g*.192;
 r+=.251*foil.g;
}
