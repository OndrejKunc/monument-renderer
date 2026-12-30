// Resolve the sun shadow on the actual triangle plane. Fixed-depth
// comparisons between adjacent texels on sloping ground alternate between
// lit and dark as the dolly moves. Reproject each tap onto the receiver
// before filtering, including the low raking light on the second shore.
fn htSun(p:vec3f,face:vec3f)->f32{
 let scale=f32(textureDimensions(shade).x);
 let st=sunuv(p);
 let edge=1.-smoothstep(.451,.494,max(abs(st.x-.5),abs(st.y-.5)));
 if(edge<=0.||st.z>=1.||st.z<=0.){return 1.;}
 let normal=(c.light*vec4f(face,.0)).xyz*c.optics.y;
 let slope=vec2f(.36,-.36)*normal.xy/max(.044,-normal.z/.18);
 let texel=st.xy*scale;
 let origin=vec2i(floor(texel-vec2f(.5)))-vec2i(1);
 var sum=0.;
 var total=0.;
 for(var j=0;j<4;j++){
    for(var i=0;i<4;i++){
       let xy=origin+vec2i(i,j);
       let d=vec2f(xy)+.5-texel;
       let weight=s2(max(.0,1.-dot(d,d)*.279));
       let base=textureLoad(shade,xy,0);
       let occlusion=(base-st.z)*scale-dot(d,slope);
       sum+=weight*smoothstep(-.177,-.038,occlusion);
       total+=weight;
    }
 }
 return mix(1.,sum/total,edge);
}

fn htFacets(p:vec3f,n:vec3f)->vec3f{
 let m=normalize(cross(dpdx(p),dpdy(p))+.00000000001*n);
 return select(-m,m,dot(m,n)>=.0);
}

fn htTerrain(p:vec3f,q:vec3f,uv:vec2f,n:vec3f,v:vec3f,lift:f32)->GBuffer{
 let sun=c.sun.xyz;
 let xz=q.xz;
 let bank=tex(xz*.0841);
 let crush=tex(xz*.437+bank.gb*.093);
 let cluster=tex(xz*1.743+crush.bg*.131);
 let moss=textile(xz*.441+vec2f(.3,.71),12);
 let scree=textile(xz*1.147+vec2f(.31,.741),3);
 let silt=textile(xz*2.117+crush.br*.011,11);
 let pores=textile(xz*7.136,14);
 let granite=textile(xz*.873,1);
 let scuff=.21*(cluster.g-.5)+.19*(crush.b-.5)+.56*moss.b+.53*scree.b+.711*silt.b;
 let dry=smoothstep(.103,.859,uv.x-.141*(crush.r-.5)-.49*scuff);
 let bed=smoothstep(.11,.87,crush.b*.491+uv.y*.43+.39*(cluster.g-.41)+moss.b);
 let gold=smoothstep(.27,.741,.41*bank.b+.241*crush.r+.41*cluster.g+.33*granite.b);
 let grit=smoothstep(.21,.471,.731*granite.b+.456*scree.b+.447*silt.b+.217*cluster.g);
 let loam=mix(vec3f(.079,.045,.023),vec3f(.239,.124,.056),bank.b*.47+.63*crush.g);
 let thyme=mix(vec3f(.041,.067,.017),vec3f(.119,.143,.031),bed);
 let top=mix(thyme,vec3f(.217,.16,.047),gold);
 let bog=mix(loam,top,.623+.32*bed);
 let path=mix(loam,vec3f(.387,.279,.161),.27+.38*gold+.24*crush.r);
 var base=mix(bog,path,dry);
 let shale=vec3f(.391,.343,.26)*(.44+.91*crush.b);
 base=mix(base,shale,.631*grit);
 let grain=scuff+.357*granite.b+.417*pores.z;
 base*=clamp(.967+grain*1.471,.317,2.41);
 let tangent=mix(.873*moss.rg+.741*scree.rg,.831*scree.rg+.619*granite.rg,dry)
             +.647*silt.rg+.32*pores.rg;
 let norm=normalize(n+vec3f(tangent.x,.0,tangent.y));
 let occ=htSun(p,htFacets(p,n));
 let nl=sat(dot(norm,sun));
 let rough=clamp(.79+.51*scree.a+.43*silt.a-.173*grit,.32,.94);
 let ao=lift*(.61+.39*smoothstep(-.29,.061,grain));
 let sky=mix(c.sky.xyz,c.horizon.xyz,.173);
 let indirect=(.663*sky+.53*levelProbe(norm)+vec3f(.057,.041,.013))*base;
 let bounce=indirect*mix(.57,1.14,ao);
 let direct=brdf(v,sun,norm,base,.011,rough)*c.key.rgb;
 let sheen=pow(1.-sat(dot(v,norm)),4.);
 let fuzz=(.023+.197*sheen)*(1.-dry);
 let warm=base*c.key.rgb*(.012+fuzz)*(.46+.54*nl);
 let foot=soleAmbient(p,c.heelR.xyz,c.soleR.xyz)+soleAmbient(p,c.heelL.xyz,c.soleL.xyz);
 let ground=bounce+(direct+warm)*occ*mix(.44,1.,ao);
 let lit=ground*(1.-.91*sat(foot));
 return GBuffer(vec4f(lit,.011),vec4f(norm*.5+.5,rough));
}
// BODY
 if(tag==531.){
   return htTerrain(p,q,uv,normalize(s.n),v,s.ao);
 }
 if(tag==532.){
    let h=uv.x;
    let gold=smoothstep(.487,.831,uv.y);
    let green=mix(vec3f(.051,.077,.009),vec3f(.171,.239,.036),h);
    a=mix(green,vec3f(.389,.312,.063),gold*(.24+.74*h));
    n=normalize(n+vec3f(.0,.63,.03));
    let shine=sat(dot(-v,sun));
    radiance+=a*c.key.rgb*h*(.012+.237*shine*shine);
 }
 if(tag==533. || tag==534. || tag==535.){
    let petal=tag==534.;
    let stamen=tag==535.;
    let radial=uv.x;
    let crease=.67+.33*sin(31.*uv.y+7.*radial+2.17*cos(uv.y));
    let lip=smoothstep(.67,.951,radial);
    let hot=pow(sat(dot(-v,sun)),2.);
    if(petal){
       let veins=1.+(.16+.27*lip)*(crease-.67);
       a*=veins*(.64+.631*radial);
       a=mix(a,vec3f(1.16,.71,.143),.43*(1.-smoothstep(.13,.41,radial)));
       let trans=.21+1.93*hot;
       radiance+=(.677+.47*lip)*a*trans;
    }else if(!stamen){
       n=normalize(n+vec3f(.06,.47,.03));
       a*=.47+.84*radial;
    }
 }
