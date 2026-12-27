// Autumn in the western Highlands. Landscape relief across five octaves.
// BODY
if(tag==250.){
    let cliff=rock(p*.026,s.n,13);
    let stones=rock(p*.136,s.n,12);
    let grass=rock(p*.391,s.n,0);
    let v0=tex(p.xz*.000783+p.y*.00067);
    let v1=tex(p.xz*.0047+p.y*.00131);
    let v2=tex(p.xz*.0191+p.y*.0067);
    let heath=smoothstep(.363,.697,.737*v0.b+.274*v1.g+.187*stones.z);
    let high=smoothstep(166.,613.,p.y+v0.b*116.-v1.g*109.);
    let peat=mix(vec3f(.049,.046,.017),vec3f(.156,.097,.046),heath);
    let moor=mix(peat,vec3f(.091,.059,.038),high);
    let rockface=1.-smoothstep(.493,.919,n.y-.299*high+.29*cliff.z-.181*(v1.r-.5));
    let gneiss=mix(vec3f(.054,.052,.059),vec3f(.247,.227,.211),sat(.347+cliff.z*2.412+.231*v1.b));
    let cap=smoothstep(521.,768.,p.y+cliff.z*341.+(v1.b-.5)*291.)*smoothstep(.537,.91,n.y);
    let shade=smoothstep(.327,.599,.721*v0.g+.371*v1.r);
    a=mix(mix(moor,gneiss,rockface),vec3f(.831,.843,.901),cap);
    a*=max(.121,.289+.245*v2.b+.708*shade+1.037*stones.z+1.371*grass.z);
    n=normalize(n+.636*stones.d+.581*grass.d+cliff.d*(.351+.719*high));
    ao*=mix(.647,1.,shade);
    a*=.578+.42*uv.x;
    r=.887;m=.0;
}
if(tag==251.){
    let stone=rock(p*.239,n,2);
    let moss=rock(p*.086,n,12);
    let cinder=rock(p*1.164,n,3);
    let side=vec2f(p.x-.773*p.z,p.y+.006*p.z);
    let blot=tex(side*vec2f(.241,.033));
    let wet=tex(side*vec2f(.326,.117));
    let stain=smoothstep(.462,.67,.614*blot.r+.336*wet.g+.123*mask.r+.148*stone.z);
    let seam=1.-smoothstep(.002,.021,abs(fract(p.y*.772-.041+.003*blot.r)-.5));
    let lichen=smoothstep(.121,.343,moss.z+.17*stone.z);
    let yy=smoothstep(-18.,-7.,p.y);
    a=mix(a,vec3f(.083,.068,.038),lichen*.376);
    a*=max(.121,.98+1.73*stone.z+.417*moss.z+.764*cinder.z-stain*.471-.36*seam-.137*yy*blot.g);
    n=normalize(n+.416*stone.d+.381*cinder.d+.16*moss.d);
    r=clamp(r-.193*stain+stone.g*.476,.331,.958);
    ao*=mix(.612,1.,smoothstep(-34.,-17.,p.y));
}
if(tag==252.){
    let rail=rock(p*1.831,n,11);
    let bed=rock(p*.864,n,12);
    n=normalize(n+.679*rail.d+bed.d*.743);
    a*=max(.071,1.+2.881*rail.z+.991*bed.z);
}
if(tag==253.){
    let bulk=tex(p.xz*.0051+p.y*.0041);
    let fineBough=tex(p.xy*.131-.109*p.z);
    a*=.357+.651*bulk.r+.417*fineBough.b;
    let back=pow(sat(dot(-v,sun)),3.);
    radiance+=vec3f(.22,.136,.058)*a*(.373+1.37*back)*ao;
    n=normalize(n+(fineBough.rgb-.5)*.81);
}
if(tag==254.){
    let st=p.xz*vec2f(.131,.223);
    let t=c.eye.w-60.;
    let flow=tex(st*vec2f(.567,.31)-vec2f(.017,t*.116));
    let upper=tex(st*1.12+flow.rb*.183-vec2f(.137,t*.398));
    n=normalize(n+vec3f(flow.r+upper.g-.995,.0,flow.g+upper.r-1.)*(.347+prm.x*.371));
    r=.116+.071*upper.r;
    let white=smoothstep(.649,.811,.7*upper.g+.382*flow.r);
    a=mix(a,vec3f(.761,.818,.864),white*prm.x);
}
// Hand-lined Brunswick lacquer on steel and the thin, sooty film on the boiler.
if(tag==255.){
    let st=spatial;
    let base=survey(st*.814,normalize(s.n),basis,6);
    let rel=survey(st*3.47,normalize(s.n),basis,5);
    let scratch=tex(st.xy*vec2f(.031,11.311)+st.zz*vec2f(.413,.83));
    let runs=tex(st.xy*vec2f(.93,.193)+st.zz*vec2f(.661,.043));
    let small=tex((st.xy+st.zz*vec2f(.142,.415))*4.3);
    let dirt=smoothstep(.327,.789,.67*runs.r+.336*scratch.g+.27*base.z);
    let chips=smoothstep(.641,.77,.44*small.r+.576*detail.r+.227*rel.z);
    let glint=smoothstep(.511,.764,base.z*.412+small.g*.42+scratch.g*.47);
    a*=max(.41,1.+.729*base.z+.41*rel.z-.43*dirt);
    a=mix(a,mix(vec3f(.046,.036,.03),vec3f(.241,.191,.132),glint),chips);
    n=normalize(n+.166*base.d+.078*rel.d+(small.rgb-.5)*.041);
    r=clamp(r+.114*base.g+.193*rel.g+.123*dirt-.113*glint,.184,.753);
    m=mix(m,.771,chips);
}
