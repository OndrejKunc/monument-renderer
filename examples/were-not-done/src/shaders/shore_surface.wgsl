// The reclaimed meadow, salt creek and blast roads share world coordinates.
// Only the site geometry asks for these shaders.
fn shoreOccluder(pos:vec3f,sun:vec3f,xz:vec2f,ext:vec3f)->f32{
    let t0=(xz-ext.xz-pos.xz)/sun.xz;
    let t1=(xz+ext.xz-pos.xz)/sun.xz;
    let a=min(t0,t1);
    let b=max(t0,t1);
    let first=max(.0,max(a.x,a.y));
    let last=min((ext.y-pos.y)/max(.041,sun.y),min(b.x,b.y));
    return smoothstep(-1.07,1.44+.017*first,last-first);
}
fn shoreShadow(p:vec3f)->f32{
    let sun=c.sun.xyz;
    let q=p.xz;
    var cover=.0;
    if(q.x< -135. && q.y<4.){
        cover=max(cover,shoreOccluder(p,sun,vec2f(-347.,-188.),vec3f(34.5,39.,50.)));
        cover=max(cover,shoreOccluder(p,sun,vec2f(-396.,-188.),vec3f(12.,18.,36.)));
        cover=max(cover,shoreOccluder(p,sun,vec2f(-291.,-196.),vec3f(16.5,14.,34.5)));
    }
    if(q.x>139.){
        cover=max(cover,shoreOccluder(p,sun,vec2f(230.,-132.),vec3f(22.,15.,29.5)));
        cover=max(cover,shoreOccluder(p,sun,vec2f(179.,-149.),vec3f(13.5,9.,15.5)));
        cover=max(cover,shoreOccluder(p,sun,vec2f(225.,183.),vec3f(31.,11.,17.)));
    }
    if(q.y>65.){
        cover=max(cover,shoreOccluder(p,sun,vec2f(-257.,197.),vec3f(38.5,12.,17.)));
        cover=max(cover,shoreOccluder(p,sun,vec2f(.0,537.),vec3f(44.,51.,51.)));
        cover=max(cover,shoreOccluder(p,sun,vec2f(-627.,104.),vec3f(54.,14.,25.5)));
    }
    return 1.-.91*cover;
}
fn shoreWater(p:vec3f,st:vec2f,v:vec3f,litWater:f32)->GBuffer{
    let q=p.xz;
    let time=c.eye.w-146.;
    let shadow=tex(q*.00043+vec2f(.29,.632));
    let winds=tex(q*vec2f(.00511,.00347)+vec2f(-.0091,.0011)*time);
    let swell=tex(q*vec2f(.0031,.0062)+vec2f(-.0021,.0113)*time+.034*winds.br);
    let ripples=tex(q*vec2f(.0221,.0129)+vec2f(-.0163,.0075)*time);
    let coast=st.y;
    let channel=smoothstep(.0,85.,st.y-st.x);
    let choppy=mix(1.,.51,channel);
    let slope=(.097*(winds.rg-.5)+.113*(swell.br-.5)+.161*(ripples.rg-.5))*choppy;
    let n=normalize(vec3f(slope.x,1.,slope.y));
    let grazing=pow(1.-sat(dot(v,n)),4.);
    let mirror=reflect(-v,n);
    let sky=mix(c.sky.rgb,c.horizon.rgb,smoothstep(.0,1.,exp(-max(.0,mirror.y)*6.41)));
    let deep=vec3f(.0065,.052,.082);
    let green=vec3f(.014,.092,.097);
    let river=vec3f(.029,.069,.049);
    let sand=smoothstep(-124.,5.,coast+193.*(shadow.b-.5));
    let scatter=mix(mix(deep,green,sand),river,channel);
    let optical=clamp(.664+.33*shadow.r+.27*swell.g,.41,1.31);
    let base=mix(scatter*optical,sky*(.642+.209*swell.r),.046+.864*grazing);
    let halfDir=normalize(v+c.sun.xyz);
    let rough=mix(.098,.060,channel);
    let dotH=sat(dot(n,halfDir));
    let lobe=exp(-(1.-dotH*dotH)/s2(rough));
    let glitter=exp(-(1.-dotH*dotH)/s2(.026));
    let sun=c.key.rgb*(.377*lobe+2.29*glitter)*(.33+1.18*shadow.g);
    let band=st.x+2.27*(winds.r-.5)+1.46*(swell.b-.5);
    let break1=1.-smoothstep(.0,2.1,abs(band+2.4+.88*cos(time*1.61)));
    let crest=sin(.48*band-1.36*time+2.86*winds.r+1.13*swell.r);
    let break2=smoothstep(.674,.993,crest)*smoothstep(-56.,-19.,band);
    let surf=sat((break1+.61*break2)*(.59+.43*shadow.b)*(1.-channel));
    let foam=vec3f(.497,.578,.566)+.12*c.key.rgb;
    let surfaceColor=mix(base*(.471+.529*litWater)+sun*litWater,foam,surf);
    return GBuffer(vec4f(surfaceColor,.0),vec4f(.5*n+.5,.82));
}
fn shoreMeadow(p:vec3f,st:vec2f,surfaceN:vec3f,occlusion:f32,rand:f32)->GBuffer{
    let q=p.xz;
    let m=tex(q*.00067);
    let a=tex(q*.00196+vec2f(.27,.57)+m.rb*.037);
    let b=tex(q*.00817+a.ba*.073);
    let grain=tex(q*vec2f(.046,.026)+b.gb*.09);
    let stalk=tex(q*vec2f(.109,.041)+grain.rb*.042);
    let distance=length(q);
    let open=1.-smoothstep(122.,234.,distance);
    let damp=smoothstep(.33,.86,.54*m.b+.46*a.a+.34*b.r);
    let dry=smoothstep(.32,.709,a.r*.72+.42*b.b+.181*grain.r-.21*damp);
    let muted=smoothstep(.58,.821,b.r*.37+.12*grain.b+.68*a.g);
    let shades=mix(vec3f(.044,.096,.027),vec3f(.141,.196,.059),dry);
    let straw=mix(shades,vec3f(.193,.191,.063),sat(muted*.51+open*.13));
    let green=mix(straw,vec3f(.012,.036,.017),smoothstep(.0,.82,st.y));
    let axis=q.x*.983+q.y*.187+.195*m.r;
    let stripe=.074*sin(axis*1.187)*open;
    let furrow=smoothstep(.82,.99,cos(.426*axis))*open;
    let head=.61+.199*m.r+.214*b.r+.238*grain.r+.133*stalk.b+stripe-.041*furrow;
    let sand=mix(vec3f(.187,.147,.089),vec3f(.422,.342,.217),smoothstep(1.2,8.7,st.x));
    let land=mix(sand,green,smoothstep(3.,22.,st.x+11.7*(b.r-.51)));
    let spark=tex(q*.411+grain.rg*.024);
    let n=normalize(surfaceN+vec3f(grain.r-.5,.0,stalk.b-.5)*.51+vec3f(spark.b-.5,.0,spark.r-.5)*.33);
    let vis=min(shadow(p,surfaceN,rand),occlusion)*shoreShadow(p);
    let ambient=(c.sky.rgb*.426+c.horizon.rgb*.117)*(.471+.529*occlusion)+.041;
    let direct=c.key.rgb*(.068+.213*sat(dot(n,c.sun.xyz)))*vis;
    let pigment=land*head*(ambient+direct)*(.714+.286*occlusion);
    return GBuffer(vec4f(pigment,.0),vec4f(n*.5+.5,.97));
}
fn shorePaintLine(x:f32,width:f32,aa:f32)->f32{
    return 1.-smoothstep(max(.0,width-aa),width+aa,abs(x));
}

fn shoreJunction(p:vec2f)->f32{
    var distance=abs(p.y-104.)+max(.0,abs(p.x)-5.51);
    distance=min(distance,length(p-vec2f(-106.87,80.19)));
    distance=min(distance,length(p-vec2f(-206.,117.)));
    distance=min(distance,length(p-vec2f(-273.,117.)));
    distance=min(distance,length(p-vec2f(-134.8,-76.)));
    distance=min(distance,length(p-vec2f(126.9,-82.)));
    distance=min(distance,length(p-vec2f(122.6,68.)));
    distance=min(distance,length(p-vec2f(-206.,-76.)));
    distance=min(distance,length(p-vec2f(-2.,265.)));
    distance=min(distance,length(p-vec2f(2.,347.)));
    return smoothstep(5.43,11.31,distance);
}
fn shorePaving(p:vec3f,st:vec2f,size:vec2f,apron:bool,ao:f32,rand:f32)->GBuffer{
    let q=p.xz;
    let coarse=tex(q*.00218);
    let a=tex(q*.0139+.041*coarse.rg);
    let b=tex(q*.0841+.01*a.rg);
    let crack=tex(q*.0257);
    let aa=clamp(fwidth(st.x)*.677,.028,1.64);
    let edge=size.x-abs(st.x);
    let joint=abs(fract(st/vec2f(5.3,6.17))-.5);
    let expansion=(1.-smoothstep(.003,.027,min(joint.x,joint.y)))*.237;
    let chip=1.-smoothstep(.001,.043,crack.w);
    let dry=.637+.278*coarse.r+.252*a.r+.17*b.b-.161*chip;
    var color=vec3f(.056,.067,.078);
    if(apron){
        color=vec3f(.189,.191,.179)*dry*(1.-expansion);
        let boundary=min(size.x*.5-abs(st.x),size.y*.5-abs(st.y));
        let paint=shorePaintLine(boundary-1.87,.132,aa);
        color=mix(color,vec3f(.734,.648,.347),paint*.63);
    }else{
        let transport=size.y==2.;
        let concrete=vec3f(.328,.302,.253)*(1.-expansion);
        let feeder=1.-smoothstep(57.,78.,length(q));
        color=mix(color,concrete,select(feeder,1.,transport))*dry;
        let tread=abs(abs(st.x)-size.x*.479)-.924;
        let rubber=1.-smoothstep(.0,.371,abs(tread-.117*(a.g-.5)));
        color*=1.-rubber*.167;
        let fade=(1.-smoothstep(.29,.94,aa))*shoreJunction(q);
        let shoulder=smoothstep(-.086,.16,-edge)*shoreJunction(q);
        color=mix(color,vec3f(.246,.192,.117)*dry,shoulder);
        let lane=select(shorePaintLine(st.x,.084,aa),.0,size.y==5.);
        let dash=1.-smoothstep(3.21,3.83,abs(fract(st.y/13.)-.5)*13.);
        let outside=select(shorePaintLine(edge-.327,.086,aa),.0,size.y==5. || transport);
        let guide=select(lane*dash,.0,transport);
        let stripe=vec3f(.623,.614,.558);
        color=mix(color,stripe,sat(max(guide,outside)*fade*(.53+.31*crack.b)));
    }
    let shadowPos=vec3f(.0,1.,.0);
    let direct=min(shadow(p,shadowPos,rand),ao)*shoreShadow(p);
    let lit=.41*c.sky.rgb+.127*c.horizon.rgb+.061+c.key.rgb*.097*direct;
    return GBuffer(vec4f(color*lit*(.697+.303*ao),.0),vec4f(.5,1.,.5,.87));
}
fn shoreLeaves(p:vec3f,n:vec3f,st:vec2f,ao:f32,rand:f32,tag:f32)->GBuffer{
    let q=p.xz+p.y*vec2f(.612,-.794);
    let basin=tex(q*.0016+.417);
    let sunlit=tex(q*.0099+.043*basin.rb);
    let crown=tex(q*.0341+.063*sunlit.rb);
    let vein=tex(q*.127+sunlit.rr*.069);
    let cells=tex(q*.293+crown.rb*.064);
    let shadowLobe=smoothstep(.03,.61,crown.a*.69+sunlit.g*.27+.19*vein.r);
    let land=basin.r*.69+sunlit.b*.61-.231;
    let t=smoothstep(.179,.859,land);
    let leaves=mix(vec3f(.014,.049,.027),vec3f(.129,.182,.047),t);
    let body=.56+.57*crown.b+.31*vein.b+.21*cells.r;
    let breakup=.61+.26*sunlit.g+.37*shadowLobe-.221*(1.-crown.r);
    var hue=leaves*clamp(st.x,.36,1.45);
    var thickness=sat((st.y-.28)*1.13);
    var vis=1.;
    if(tag==503.){
        hue=mix(vec3f(.044,.109,.029),vec3f(.197,.216,.041),crown.b*.63+.41*st.y);
        thickness=.43+.53*st.y;
    }
    if(tag==504.){
        hue=mix(vec3f(.077,.129,.033),vec3f(.306,.247,.067),sunlit.g)*st.x;
        thickness=.61+.39*st.y;
        vis=shadow(p,vec3f(0.,1.,0.),rand);
    }
    if(st.x<.0){
        hue=vec3f(.062,.04,.027);
        thickness=.17;
    }
    let nn=normalize(n+vec3f(crown.r-.5,.0,crown.g-.5)*.81+vec3f(cells.r-.5,vein.r-.5,vein.b-.5)*.43);
    let nl=sat(dot(nn,c.sun.xyz));
    let occlusion=select((.27+.653*ao)*(.346+.744*thickness),.691+.216*thickness,tag==504.);
    let subsurface=sat(dot(normalize(p-c.eye.xyz),c.sun.xyz));
    let ambient=vec3f(.061,.083,.05)+.317*c.sky.rgb;
    let trans=vec3f(.681,.784,.231)*(.15*subsurface*thickness*shadowLobe);
    let radiance=ambient+c.key.rgb*vis*(trans+vec3f(.043+.279*nl));
    let base=hue*body*breakup*occlusion*radiance;
    return GBuffer(vec4f(base,.0),vec4f(.5*nn+.5,.94));
}
// BODY
if(tag==502. || tag==503. || tag==504.){return shoreLeaves(p,n,uv,ao,rand,tag);}
if(tag==500.){return shoreMeadow(p,uv,n,ao,rand);}
if(tag==501.){return shoreWater(p,uv,v,ao);}
if(tag==505. || tag==506. || tag==510.){return shorePaving(p,uv,prm.xy,tag==506.,ao,rand);}

if(tag==507. || tag==508. || tag==509.){
    let faceX=abs(n.x)>abs(n.z);
    let horiz=abs(n.y)>.71;
    let along=select(p.x,p.z,faceX || horiz);
    let up=select(p.y,p.x,horiz);
    let st=vec2f(along,up);
    let stain=tex(st*vec2f(.012,.0027));
    let scuff=tex(st*.041+.417);
    let aa=clamp(fwidth(along),.012,4.76);
    let ridge=cos(6.28318530718*along/.347);
    let fold=(1.-smoothstep(.067,.321,aa))*ridge;
    let strip=1.-smoothstep(.013,.079,abs(fract(along/.791)-.5));
    let gap=(1.-smoothstep(.024,.121,abs(fract(along/4.83)-.5)))*.237;
    let runoff=.724+.261*stain.r+.194*scuff.r;
    let ribs=1.-gap-(1.-smoothstep(.16,.71,aa))*strip*.181;
    if(tag==507.){
        let grunge=smoothstep(.0,.47,p.y/prm.x);
        let dust=.69+.31*grunge;
        let line=smoothstep(.62,.95,stain.r+scuff.b*.16);
        a*=dust*runoff*ribs*(1.-line*.217+.081*fold);
        n=normalize(n+select(vec3f(1.,.0,.0),vec3f(.0,.0,1.),faceX)*fold*.127);
    }
    if(tag==508.){
        let ends=abs(fract(up/9.93)-.5);
        let flashing=1.-smoothstep(.003,.022,ends);
        a*=runoff*ribs*(1.-.326*flashing+.053*fold);
        r=.27+.17*stain.b+.17*flashing;
        n=normalize(n+vec3f(.0,.0,.137*fold));
    }
    if(tag==509.){
        let win=vec2f(along/2.63,up/2.31);
        let cell=tex(floor(win)*.0427);
        let gapwin=abs(fract(win)-.5);
        let sill=1.-smoothstep(.017,.041,min(gapwin.x,gapwin.y));
        let lights=smoothstep(.645,.79,cell.r+.12*cell.g)*(1.-sill);
        let day=mix(c.sky.rgb,c.horizon.rgb,sat(1.-reflect(-v,n).y));
        a*=.47+.61*cell.g-.34*sill;
        radiance+=vec3f(1.,.564,.201)*lights*.494+day*(.037+.121*cell.b);
        n=normalize(n+vec3f(.0,cell.g-.5,.0)*.112);
    }
}
