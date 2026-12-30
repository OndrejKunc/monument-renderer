// Decorative needlework is evaluated on the *unfolded* fabric. Borders are real
// meanders and roundels, never screen-space decals.
fn historyDash(q:vec2f,a:vec2f,b:vec2f)->f32{
    let ab=b-a;
    return length(q-a-ab*sat(dot(q-a,ab)/dot(ab,ab)));
}
fn historySeal(uv:vec2f,scene:f32)->f32{
    let xy=uv-.5;
    let d=abs(xy);
    let rim=min(.5-d.x,.5-d.y);
    let grain=clamp(.62*length(fwidth(uv)),.002,.036);
    var mark=min(abs(rim-.036)-.011,abs(rim-.077)-.0037);
    if(scene==1.){
        // A sun held by two curling bronze horns under a tasseled rail.
        let q=vec2f(xy.x,xy.y*1.72);
        let h=length(q);
        let angle=atan2(q.x,q.y);
        let rays=h-.198-.041*cos(angle*12.);
        let wave=abs(length(vec2f(abs(q.x)-.278,q.y-.022))-.116);
        let stem=historyDash(vec2f(abs(q.x),q.y),vec2f(.258,.347),vec2f(.116,.194));
        let leaf=historyDash(vec2f(abs(q.x),q.y),vec2f(.256,.347),vec2f(.337,.292));
        let tongue=abs(length(vec2f(abs(q.x)-.24,q.y+.31))-.15);
        mark=min(mark,min(h-.121,max(rays,.167-h)));
        mark=min(mark,min(stem-.014,leaf-.011));
        mark=min(mark,min(max(wave-.014,.175-abs(q.x)),max(tongue-.016,-.3-q.y)));
        let scales=abs(fract(uv.y*13.+.5)-.5);
        mark=min(mark,max(abs(rim-.111)-.015,scales-.21));
        let end=vec2f(d.x,d.y*1.72-.613);
        mark=min(mark,min(abs(length(end)-.077)-.008,dot(abs(end),vec2f(1.))-.047));
    }
    if(scene==2.){
        let q=vec2f(xy.x*1.29,xy.y);
        let p=vec2f(abs(q.x),q.y);
        let n=atan2(q.y,q.x);
        let h=length(q);
        let ring=abs(h-.286)-.006;
        let leaf=length(vec2f(h-.326,.042*sin(16.*n)))-.023;
        let tail=abs(p.x-.057+.37*p.y);
        let body=length(q*vec2f(1.82,.62))-.061;
        let tip=historyDash(p,vec2f(.0,.015),vec2f(.193,.135))-.039;
        let pin=abs(p.y-.487*p.x-.008)-.087;
        let feather=max(max(pin,p.x-.21),.074-p.x);
        let fan=max(feather,.011-abs(fract(p.x*35.)-.5));
        mark=min(mark,min(ring,leaf));
        mark=min(mark,min(body,min(tip,fan)));
        mark=min(mark,max(max(tail-.028,p.y+.065),-.186-p.y));
        mark=min(mark,max(abs(h-.375)-.011,.75-cos(12.*n)));
        let h2=abs(d.x*1.43+d.y-.718);
        mark=min(mark,max(h2-.021,.282-d.x));
    }
    if(scene==3.){
        let q=vec2f(xy.x,xy.y*2.7);
        let eye=abs(length((q-vec2f(.0,.13))*vec2f(1.,1.61))-.245)-.019;
        let sun=length(q-vec2f(.0,.13))-.104;
        let branch=abs(q.x+.12*sin(2.4*q.y))-.022;
        mark=min(mark,min(eye,sun));
        mark=min(mark,max(branch,max(q.y+.05,-.547-q.y)));
        mark=min(mark,max(abs(rim-.115)-.021,.39-cos(54.*xy.x)));
    }
    return 1.-smoothstep(-grain,grain,mark);
}
// A deliberately defocused image of the rose windows. Coordinates are in
// the moving nave rather than screen space, so colour stays on the stone.
fn historyClerestory(p:vec3f)->vec3f{
    let u=p.xy+vec2f(c.aux[0].x,-6.942)-vec2f(.368,-.387)*(p.z+16.058);
    let projected=vec2f(fract((u.x+.044)/7.836)*7.836-3.918,u.y)/2.273;
    let radius=length(projected);
    let phase=atan2(projected.y,projected.x)*12.;
    let spoke=.5+.5*cos(phase+.46*sin(radius*24.));
    let ring=.5+.5*sin(radius*33.+1.771*cos(phase));
    let warm=mix(vec3f(.933,.067,.017),vec3f(.837,.411,.069),ring);
    let cool=mix(vec3f(.024,.091,.694),vec3f(.057,.491,.943),ring);
    let stained=mix(cool,warm,smoothstep(.327,.747,spoke));
    let edge=1.-smoothstep(.897,1.09,radius);
    let tracery=smoothstep(.071,.181,abs(radius-.714))*smoothstep(.016,.197,spoke+.131*ring);
    return stained*tracery*edge;
}
fn processionContact(p:vec3f,start:u32,count:u32)->f32{
    var ink=.0;
    for(var i=0u;i<count;i+=2u){
        let a=things[start+i].motion;
        if(abs(p.z-a.z)>.57 || abs(p.x-a.x)>.57){continue;}
        let b=things[start+i+1u].motion;
        let axis=b.xyz-a.xyz;
        let t=sat(dot(p-a.xyz,axis)/max(.0001,dot(axis,axis)));
        let q=(p-mix(a.xyz,b.xyz,t))/a.w;
        let radius=dot(q.xz,q.xz);
        let rise=max(.0,q.y*-.97-.012);
        let contact=exp2(-236.*radius-37.*rise);
        let penumbra=exp2(-43.*radius-11.*rise);
        ink=max(ink,.677*contact+.241*penumbra);
        if(c.fx.w==24.){
            // Sandals sit 13 mm above the foot joint. At the base of
            // the steps, the much broader knees also occlude the stone.
            let knees=a.y<.03;
            let fall=max(.0,q.y*-.97-.023);
            let spread=select(117.,27.,knees);
            let ground=.731*exp2(-spread*radius-36.*fall);
            ink=max(ink,ground+.249*exp2(-13.*radius-13.*fall));
        }
    }
    return max(.142,1.-ink);
}

// BODY
 if(tag==200.){
    let h=spatial*prm.y+mo.xyz;
    let cut=survey(h,n,basis,i32(prm.x));
    let pore=survey(h*4.211-vec3f(.741,.211,.357),n,basis,1);
    let root=tex(h.xy*.071+h.z*.031);
    let age=.627*cut.z+.32*pore.z+.46*(root.r-.5);
    a*=max(.142,1.+age*2.37);
    r=clamp(r+.37*cut.g+.29*pore.g,.328,.96);
    n=normalize(n+.73*cut.d+.24*pore.d);
    ao*=.75+.25*smoothstep(-.36,-.09,age);
    if(c.fx.w==24.&&p.y<.724&&p.z< -1.571&&p.z> -3.878&&n.z>.614){
        // Small pressed lozenges between the two lines of each riser.
        let course=(p.y-.088)/.17;
        let local=course-round(course);
        let band=abs(local);
        let rail=1.-smoothstep(.019,.046,abs(band-.291));
        let tile=abs(fract((p.x+c.aux[0].x)*4.196+.31*round(course))-.5);
        let lozenge=1.-smoothstep(.01,.051,abs(tile+1.229*band-.267));
        let pigment=mix(vec3f(.129,.041,.013),vec3f(.026,.078,.073),sat(.23+2.*root.r));
        let fade=smoothstep(.171,.683,.53*root.r+.69*detail.b);
        a=mix(a,pigment,fade*(rail*.614+lozenge*.427));
    }
 }
 if(tag==201.){
    let q0=spatial*vec3f(.87,.41,.83);
    let board=survey(q0,n,basis,7);
    let grit=tex(vec2f(length(spatial.xz)*3.11,spatial.y*.38));
    a*=clamp(.69+.72*grit.b+board.z*1.37,.17,1.94);
    r=clamp(r+.244*board.g,.23,.91);
    n=normalize(n+.43*board.d);
 }
 if(tag==202.){
    let bronze=survey(spatial*.794,n,basis,4);
    let pore=tex(spatial.xy*1.61+spatial.z*.33);
    a*=clamp(.774+.45*pore.g+.731*bronze.z,.34,1.47);
    r=clamp(r+.279*bronze.g+.21*(pore.r-.5),.17,.73);
    n=normalize(n+.239*bronze.d);
 }
 if(tag==203.||tag==212.||tag==213.){
    let dye=survey(spatial*2.193,n,basis,9);
    a*=clamp(.824+mask.g*.37+dye.z*.67,.35,1.74);
    n=normalize(n+.221*dye.d);
    let transmission=.034+.154*pow(abs(dot(n,sun)),2.);
    radiance+=a*transmission*c.key.rgb*sat(.24-dot(n,sun));
    if(tag==212.||tag==213.){
        let needle=historySeal(uv,prm.x);
        a=mix(a,vec3f(.91,.467,.104)*(.67+dye.z+detail.g*.79),needle);
        m=mix(m,.61,needle);
        r=mix(r,.311,needle);
        radiance+=a*(.086+.12*abs(dot(n,sun)));
    }
 }
 if(tag==204.){
    let marble=survey(spatial*.283,n,basis,0);
    let uv0=spatial.xy*.112+spatial.z*vec2f(-.053,.038);
    let swirl=tex(uv0*.43+.731);
    let front=tex(uv0+.073*swirl.rb+.013*detail.gb);
    let vein=1.-smoothstep(.0,.049,front.a+marble.z*.061+.014*detail.g);
    let branch=1.-smoothstep(.0,.014,swirl.a+.011*marble.z+.004*front.r);
    let ash=vec3f(.28,.221,.147)*(.87*vein+.73*branch);
    a*=max(vec3f(.21),vec3f(.71+marble.z*.47+front.r*.54)-ash);
    n=normalize(n+.246*marble.d);
    r=clamp(r+.192*marble.g,.23,.74);
    radiance+=a*vec3f(.13,.078,.046)*(.38+sat(-dot(n,sun)))*pow(1.-sat(dot(n,v)),2.);
 }
 if(tag==205.){
    let xz=spatial.xz;
    let flake=tex(xz*prm.x*.083);
    let wind=tex(xz*prm.x*.37);
    let clay=tex(xz*prm.x*6.53);
    let ripple=sin(xz.x*11.+xz.y*33.+21.*flake.r+7.*wind.b);
    let land=survey(spatial*.934,n,basis,1);
    let slope=.081*ripple*(.5+.6*flake.g);
    let grit=.83*(clay.b-.5)+.46*(wind.r-.5)+.39*land.z;
    n=normalize(n+.351*land.d+vec3f(.027*ripple,.0,slope)+vec3f(clay.r-.5,.0,clay.g-.5)*.216);
    a*=clamp(.76+grit+flake.r*.44+.66*slope,.39,1.62);
    r=clamp(r+grit*.31,.53,.952);
 }
 if(tag==210.){
    let tissue=uv.x;
    let ripe=prm.x;
    let stem=tissue<1.5;
    let leaf=tissue>1.5&&tissue<3.5;
    let spike=tissue>3.5&&tissue<7.5;
    let lower=1.-smoothstep(.047,.69,q.y);
    let vein=1.-smoothstep(.0,.214,abs(uv.y));
    let stain=.812+.237*detail.r+.147*fine.b;
    let green=mix(vec3f(.136,.214,.029),vec3f(.399,.296,.071),ripe);
    if(stem||leaf){
        let dry=mix(vec3f(.787,.816,.657),vec3f(.974,.91,.761),ripe);
        let tint=sat(.789*lower+.137*(1.-ripe)+.27*mo.w);
        a=mix(a*dry,green,tint);
        if(stem){a*=select(.89,.571,tissue>.5);}
        if(leaf){
            a*=.762+.326*vein+.167*abs(uv.y)+.082*cos(43.*uv.y);
            if(tissue>2.5){a=mix(a,green,.314*(1.-ripe));}
        }
        a*=.641+.416*smoothstep(-.012,.321,q.y);
    }
    if(spike){
        if(tissue<4.5){a*=.57;}
        else if(tissue<5.5){a*=vec3f(.912,.707,.51)*(.63+.576*uv.y);}
        else if(tissue<6.5){a*=.823+.173*vein+.149*abs(uv.y);}
        else {a=mix(a,vec3f(.921,.736,.477),.527);r=.481;}
    }
    if(tissue>9.5){
        a=select(mix(vec3f(.042,.006,.003),vec3f(.671,.044,.014),
                     smoothstep(.081,.39,uv.y)),vec3f(.037,.013,.008),tissue>10.5);
    }
    if(tissue>=7.5&&tissue<9.5){
        a*=.417+.477*smoothstep(.011,.269,q.y);
    }
    a*=stain;
    // Light leaks through the thin husks and flags in direct sun. The
    // rachis and the lower stems remain in the shade of their neighbours.
    let thru=pow(sat(dot(-v,sun)),4.);
    let canopy=mix(.423,1.,testShade(p+sun*.013));
    let porous=select(.211,.333,leaf||spike||tissue>7.5);
    let fibre=.33+.67*sat(dot(-n,sun));
    let hue=vec3f(1.,1.124,.861);
    let bounce=.119+.068*sat(.28+mo.w+dot(n,sun))+.023*ripe;
    let scattered=bounce+porous*canopy*fibre*(.39+.61*thru);
    radiance+=a*scattered*ao*c.key.rgb*hue;
    a*=mix(.513,1.,ao);
 }
 if(tag==211.){
    let glint=.077+.147*abs(dot(n,sun))+.137*sat(-dot(n,sun));
    a*=.73+detail.g*.41+fine.b*.18;
    radiance+=a*glint*c.key.rgb*vec3f(1.,.84,.57)*ao;
 }
 if(tag==214.){
    if(m>.42){
        n=normalize(n+(fine.rgb-.5)*.079);
    }else{
        let weave=survey(spatial*2.111,n,basis,8);
        n=normalize(n+weave.d*.202);
        a*=clamp(.92+weave.z*.783+.18*weather,.36,1.57);
    }
 }
 if(tag==216.){
    let st=q.xz;
    let t=c.eye.w;
    let tide=tex(st*.091+vec2f(.082*t,.0));
    let salt=tex(st*.271+vec2f(.041*t,-.029*t)+tide.rb*.093);
    let glitter=tex(st*1.427-.026*t+salt.rb*.057);
    let shore=prm.x<.18;
    let wind=select(.331,.047,shore);
    let crest=(p.y-ob.m[3].y)/max(.009,prm.x);
    var foam=select(smoothstep(.71,1.69,crest+.93*(tide.r-.5)+.66*(salt.b-.5)+.47*(glitter.r-.5)),.0,shore);
    if(c.fx.w==27.){
        let ship=p.xz-c.aux[1].xz;
        let d=mat2x2f(.97062,.24062,-.24062,.97062)*ship;
        let beam=clamp(1.11+.219*(d.x+47.),1.11,24.);
        let wake=(1.-smoothstep(.0,5.1,abs(abs(d.y)-beam+1.81*tide.b)))*smoothstep(-52.,-42.,d.x);
        let bow=1.-smoothstep(2.,11.,length(d+vec2f(43.,0.)));
        let trail=(1.-smoothstep(.0,8.,abs(d.y)-3.4))*smoothstep(38.,55.,d.x);
        let spray=sat(.974*wake+bow+trail*.861+.117*sat((-p.z-3.)*.28));
        let curl=smoothstep(.26,.819,.53*salt.r+.38*glitter.b+.21*tide.g);
        // The bow tears the breaking curl into streaks down the hull.
        // Narrow caps catch sunlight well after the solid crest falls.
        let foamline=tex(st*vec2f(.089,.481)+vec2f(.031*t,.0)+.141*tide.gb);
        let churn=tex(st*vec2f(.371,1.827)+.237*foamline.gb+vec2f(.0,-.071*t));
        let spume=smoothstep(.513,.821,foamline.b+.289*(churn.g-.5));
        let tipping=smoothstep(.437,1.327,crest+.387*(salt.b-.5));
        foam=max(foam*.906,sat(spray*curl+.673*spume*tipping));
        let shallow=smoothstep(-.7,.67,crest+.43*salt.b);
        a=mix(vec3f(.004,.022,.054),vec3f(.017,.117,.192),shallow)*(.79+.461*tide.b);
        n=normalize(n+.187*vec3f(foamline.g+churn.g-1.,.0,foamline.b+churn.r-1.));
    }
    n=normalize(n+wind*vec3f(tide.g+salt.r+glitter.g-1.5,.0,tide.r+salt.g+glitter.b-1.5));
    a=mix(a*(.648+.711*tide.b),vec3f(.697,.803,.86),foam);
    m=mix(m,.02,foam);
    r=mix(r,.53,foam);
    let sil=.03+select(.221,.53,shore)*pow(1.-sat(dot(n,v)),5.);
    radiance+=mix(c.horizon.rgb,c.sky.rgb,sat(reflect(-v,n).y))*sil*(1.-foam);
 }
 if(tag==218.){
    let pulse=.78+.12*sin(17.6*c.eye.w+mo.y)+.11*sin(23.6*c.eye.w+mo.y*1.76);
    let day=select(.0,smoothstep(.31,.671,c.tick.x),c.fx.w==21.);
    let fire=smoothstep(mo.x-.23,mo.x+.09,c.eye.w);
    a*=fire;
    emission*=pulse*fire*(1.-.94*day);
    radiance+=fire*vec3f(.97,.64,.14)*emission*.27*(1.-smoothstep(.16,.81,q.y));
 }

 if(tag==217.){
    let orchard=survey(spatial*.391,n,basis,12);
    let bare=survey(spatial*.779,n,basis,3);
    let loam=tex(q.xz*.169);
    let threshed=tex(q.xz*.063+loam.rb*.036);
    let green=smoothstep(.71,1.56,abs(q.z)+loam.b*.34)*smoothstep(.23,.671,threshed.r);
    let ripe=smoothstep(1.7,5.1,q.x+threshed.r*2.7);
    a=mix(a,mix(vec3f(.062,.092,.018),vec3f(.31,.21,.03),ripe),green);
    let small=tex(q.xz*4.68);
    a*=max(.181,.47+.816*loam.r+.31*small.b+1.68*mix(bare.z,orchard.z,green));
    n=normalize(n+mix(bare.d,orchard.d,green)*.684+vec3f(small.g-.5,.0,small.b-.5)*.177);
 }
 if(tag==237.){
    let row=tex(q.xz*.381);
    a*=.68+.72*row.g;
    n=normalize(n+vec3f(row.r-.5,.0,row.b-.5)*.443);
 }
 if(tag==217.||tag==237.){
    let ember=smoothstep(uv.y-.23,uv.y+.09,c.eye.w)*(1.-c.aux[1].x);
    let spill=exp2(-uv.x*3.1)*(.822+.113*sin(c.eye.w*13.+uv.y*13.9));
    radiance+=vec3f(1.,.181,.037)*ember*spill*(.61+.47*detail.b);
 }
 if(tag==236.){
    let on=smoothstep(mo.x-.17,mo.x+.17,c.eye.w)*(1.-smoothstep(.31,.731,c.tick.x));
    let flutter=.873+.096*cos(13.71*c.eye.w+mo.y*1.41)+.091*sin(17.37*c.eye.w+mo.y);
    a*=.021+on;
    emission*=on*flutter;
 }


 if(tag==221.){
    let st=select(spatial.zy,spatial.xy,abs(n.z)>=abs(n.x));
    let blocks=survey(spatial*.359,n,basis,3);
    let cell=st*vec2f(3.21,2.38)+vec2f(.5,.0);
    let tile=fract(cell)-.5;
    let a0=abs(tile);
    let key=fract(dot(floor(cell),vec2f(.521,.313)));
    var symbol=abs(length((tile-vec2f(.0,.163))*vec2f(1.,1.27))-.171)-.031;
    symbol=min(symbol,max(a0.x-.031,abs(tile.y+.142)-.169));
    symbol=min(symbol,max(abs(tile.y+.067)-.031,a0.x-.191));
    if(key>.28){
        symbol=abs(length(tile*vec2f(.9,1.67))-.219)-.026;
        symbol=min(symbol,length(tile)-.076);
        symbol=min(symbol,max(abs(tile.y-.217+.144*tile.x)-.031,a0.x-.249));
        symbol=min(symbol,historyDash(tile,vec2f(.0,-.153),vec2f(.177,-.31))-.037);
    }
    if(key>.67){
        symbol=abs(length(tile-vec2f(.16,.196))-.079)-.021;
        symbol=min(symbol,historyDash(tile,vec2f(.176,.165),vec2f(-.176,-.116))-.08);
        symbol=min(symbol,max(abs(tile.y+.211)-.063,a0.x-.121));
        symbol=min(symbol,max(abs(tile.y+.309)-.024,a0.x-.246));
    }
    let distance=min(symbol,.454-a0.x);
    let anti=clamp(.467*length(fwidth(cell)),.008,.134);
    let stain=1.-smoothstep(-anti,anti,distance+blocks.z*.041);
    let giltLine=1.-smoothstep(.0,.041+anti,abs(distance-.049));
    let ancient=mix(vec3f(.061,.026,.008),vec3f(.017,.041,.046),key)*(.76+detail.g);
    a=mix(a,ancient,stain*.886)*(.791+blocks.z*1.56+weather*.396);
    a+=giltLine*vec3f(.156,.073,.021);
    n=normalize(n+blocks.d*.61+vec3f(.043,.124,.01)*giltLine);
 }


 if(tag==222.){
    let st=spatial.xz;
    let s0=tex(st*.117);
    let s1=tex(st*.49+s0.rb*.117);
    let s2=tex(st*3.86+s1.gb*.144);
    let track=1.-smoothstep(.0,.13,abs(abs(st.y)-.219+.08*s0.g));
    let cut=1.-smoothstep(.19,.317,s1.r+s2.b*.26);
    let crack=smoothstep(.69,.93,s2.r*.65+s1.g*.35);
    let thaw=sat(track*(.31+.44*s1.b)+cut*.33+crack*.21);
    a=mix(a,vec3f(.194,.184,.174),thaw);
    a*=.673+.432*s0.r+.18*s1.r+.086*s2.b;
    let groove=vec3f(s1.r-.5,.0,s1.b-.5)*.24+vec3f(s2.g-.5,.0,s2.b-.5)*.17;
    n=normalize(n+groove+vec3f(.021*cut,.0,sin(st.y*74.)*track*.074));
    let lum=pow(sat(dot(normalize(v+sun),n)),61.);
    radiance+=vec3f(.83,.921,1.)*lum*(.072+.96*crack);
    r=mix(.831,.49,thaw);
 }


 if(tag==223.){
    let st=uv*vec2f(8.,1.);
    let grain=abs(fract(st.x)-.5);
    let border=1.-smoothstep(.0,.026,abs(grain-.38));
    let seam=1.-smoothstep(.12,.147,grain);
    let yarn=survey(spatial*1.68,n,basis,9);
    a=mix(a,vec3f(.591,.383,.17),.54*border+.31*seam);
    a*=max(.31,1.+yarn.z*.827);
    n=normalize(n+yarn.d*.291);
    radiance+=a*vec3f(.281,.211,.119)*sat(.49-dot(n,sun));
 }


 if(tag==248.){
    let scatter=.163+.241*sat(.237-dot(n,sun));
    a*=.814+.45*detail.b;
    radiance+=a*scatter*c.key.rgb*vec3f(1.,.817,.529);
 }
 if(tag==247.){
    let woven=survey(spatial*1.81,n,basis,9);
    let st=(uv-.5)*vec2f(1.,2.183);
    let panel=abs(st);
    let ring=length(st);
    let phase=atan2(st.x,st.y);
    let spike=abs(ring-.194-.099*cos(8.*phase));
    let gold=abs(ring-.349)-.017;
    let solar=min(gold,min(spike-.024,ring-.093));
    let seam=abs(max(panel.x-.411,panel.y-.984))-.012;
    let braid=abs(panel.x-.352)-.009;
    let leaf=length(vec2f(panel.x-.459,.119*cos(19.*panel.y)))-.023;
    let line=min(min(seam,braid),min(solar,leaf));
    let aa=clamp(.489*length(fwidth(st)),.003,.117);
    let fill=1.-smoothstep(-aa,aa,line);
    let pigment=mix(a,vec3f(.719,.369,.073),fill);
    a=pigment*(.821+.531*detail.g+1.138*woven.z);
    r=mix(.741,.411,fill);
    m=.311*fill;
    n=normalize(n+.291*woven.d);
    radiance+=a*vec3f(.176,.103,.057)*ao;
 }
 if(tag==224.||tag==225.){
    var st=q.xz;
    var angle=atan2(st.y,st.x);
    var rad=length(st);
    if(tag==225.){
        st=vec2f(q.x*1.67,q.y*3.27);
        angle=atan2(st.x,st.y);
        rad=length(st)+prm.x*.33;
    }
    let ring=abs(fract(rad*7.61+.114*sin(12.*angle))-.5);
    let rose=abs(fract(angle*12./TAU+.5)-.5);
    let shape=abs(fract(angle*24./TAU+.151*sin(17.31*rad))-.5);
    let ruby=vec3f(.821,.061,.019);
    let cobalt=vec3f(.019,.181,.724);
    let saffron=vec3f(.874,.466,.079);
    let sky=vec3f(.124,.541,.934);
    var jewel=mix(ruby,cobalt,step(.251,rose));
    jewel=mix(jewel,saffron,step(.291,ring));
    jewel=mix(jewel,sky,step(.231,shape)*step(.204,ring));
    let lead=1.-smoothstep(.013,.041,min(ring,min(shape,rose)));
    let shade=smoothstep(.0,.09,min(ring,shape))*.49+.491;
    let grain=tex(st*8.373);
    a=mix(jewel*(.32+.81*mask.g+.47*grain.r),vec3f(.018,.012,.008),lead);
    emission=(1.-lead)*shade*2.83;
    radiance+=a*.26;
 }


 if(tag==227.){
    let plank=survey(spatial*vec3f(.187,.64,.91),n,basis,7);
    let st=spatial.xz+prm.x;
    let tint=tex(st*vec2f(.041,.47));
    let grain=tex(st*vec2f(.28,6.14));
    let dry=prm.y>.5;
    let pool=smoothstep(.477,.777,tint.r+plank.z*.21);
    a*=max(.15,.43+.497*tint.r+.48*grain.b+plank.z*.86-.091*pool);
    r=mix(.617,select(.311,.449,dry),pool);
    n=normalize(n+plank.d*.32+vec3f(.0,.0,grain.g-.5)*.117);
    if(c.fx.w==27. && !dry){
        // Films of sea water bridge the joints. They share the moving
        // deck coordinates, but their small scalloped edges take the grain.
        let deck=p.xz+vec2f(c.aux[0].x,.0);
        let fall=tex(deck*vec2f(.146,.611));
        let lapping=tex(deck*vec2f(.547,1.237)+.074*fall.gb);
        let bead=tex(deck*vec2f(2.31,7.61));
        let seam=smoothstep(.423,.493,abs(q.z));
        let salt=fall.g+.37*(lapping.r-.5)+.154*(bead.r-.5)+.097*seam;
        let skim=smoothstep(.554,.663,salt-.127*plank.z)*smoothstep(.41,.89,n.y);
        a*=(1.-.311*skim)*(1.-.453*seam);
        r=mix(r,.254+.093*bead.g,skim);
        n=normalize(mix(n,vec3f(.039*(bead.r-.5),1.,.059*(lapping.g-.5)),.814*skim));
        radiance+=vec3f(.032,.044,.063)*skim*pow(1.-sat(dot(v,n)),2.);
    }
 }
 if(tag==241.){
    let metal=survey(spatial*.327,n,basis,4);
    let blocks=fract(q.xy*vec2f(.431,1.41));
    let rim=min(blocks,1.-blocks);
    let line=1.-smoothstep(.0,.054,min(rim.x,rim.y));
    let drip=tex(vec2f(q.x*.831,q.y*.091));
    let weather=smoothstep(.434,.833,drip.b+.216*metal.z);
    let wake=smoothstep(.0,1.13,1.147-q.y+.391*drip.g);
    a=mix(a,vec3f(.147,.044,.019),weather*.31);
    a*=max(.132,.891+metal.z*1.41+.38*drip.g-.28*line);
    r=clamp(r-.321*wake+.124*line+.331*metal.g,.211,.841);
    n=normalize(n+.161*metal.d);
 }


 if(tag==226.){
    let st=uv*vec2f(.341,1.81);
    let woven=survey(spatial*2.61,n,basis,9);
    let knot=tex(st);
    let seam=1.-smoothstep(.0,.037,abs(fract(uv.x+.5)-.5));
    let thread=1.-smoothstep(.019,.046,abs(fract(uv.x+.46)-.5));
    let edge=1.-smoothstep(.011,.037,min(uv.y,1.-uv.y));
    let red=smoothstep(13.917,13.933,abs(uv.x));
    a=mix(a,vec3f(.331,.018,.009),red);
     // Sun rising between two outspread wings, painted on doped linen.
     // Rib and chord coordinates keep the enamel clear of the wooden path.
     let emblem=vec2f(.303*(abs(uv.x)-11.767),1.697*(.216-uv.y));
     let h=length(emblem);
     let g=clamp(.42*length(fwidth(emblem)),.002,.049);
     let q0=vec2f(abs(emblem.x),emblem.y);
     var badge=h-.224;
     var enamel=vec3f(.011,.032,.051);
     let gold=vec3f(.751,.389,.121);
     enamel=mix(enamel,gold,1.-smoothstep(.0,g,abs(h-.193)-.009));
     enamel=mix(enamel,gold,1.-smoothstep(.0,g,h-.118));
     enamel=mix(enamel,vec3f(.443,.023,.009),1.-smoothstep(.0,g,h-.081));
     for(var i=0;i<3;i++){
         let z=f32(i);
         let feather=historyDash(q0,vec2f(.166,-.077+.062*z),vec2f(.366+.094*z,.001+.067*z))-.024;
         badge=min(badge,feather);
         enamel=mix(enamel,vec3f(.011,.032,.051),1.-smoothstep(.0,g,feather));
     }
     a=mix(a,enamel,(1.-smoothstep(-g,g,badge))*.914);
    let lace=abs(fract(uv.y*76.)-.5);
    let pin=thread*(1.-smoothstep(.069,.27,lace));
    let salt=tex(spatial.xz*vec2f(.349,1.91));
    let bloom=smoothstep(.481,.843,salt.g-.17*seam);
    let age=.912+.127*salt.r+.081*bloom;
    let cuff=1.-smoothstep(.0,.028,abs(abs(uv.x)-13.89));
    a*=age*(.68+knot.g*.6+woven.z*.73+.22*seam-.174*thread-.27*edge+.247*pin);
    a=mix(a,vec3f(.306,.118,.049),.727*cuff);
    r=mix(r,.507,.233*bloom+.429*cuff);
    n=normalize(n+.162*woven.d+basis[0]*(thread-seam)*.081);
    radiance+=a*sat(-dot(n,sun))*.141*c.key.rgb;
 }


 if(tag==230.||tag==231.){
    let st=spatial.xz+spatial.y*vec2f(.42,.57);
    let sand=textile(st*2.7,0);
    let dune=textile(st*.451,13);
    let chips=textile(st*1.631+.293,11);
    let dust=tex(st*8.01).rgb;
    let fineDust=tex(st*.714);
    let glass=tex(st*1.745+.37*fineDust.gb);
    let pebble=smoothstep(.71,.841,fineDust.r+.217*glass.r);
    let lightGrain=max(.0,glass.g+.367*fineDust.b-.739);
    n=normalize(n+vec3f(sand.r,.01,sand.g)*.487+vec3f(dune.r,.0,dune.g)*.346+
                .369*(dust-.5)+.224*(fineDust.rgb-.5)+.133*(glass.brg-.5)+
                .489*vec3f(chips.x,.0,chips.y));
    a*=max(.15,.913+.46*sand.b+.381*dune.b+.596*(fineDust.r-.5)+.247*pebble-.513*lightGrain+.927*chips.z);
    a*=1.-.166*pow(1.-sat(dot(v,n)),3.);
    r=clamp(r-.121*pebble+.121*chips.w,.627,.931);
    if(tag==230.){
        let t=historyTread(q.xz);
        a*=1.-.296*t.y-.429*t.z;
        ao*=1.-.31*t.y-.19*t.z;
        let edge=clamp(t.x*63.,.0,1.);
        a*=1.+.248*edge;
    }
 }
 if(tag==249.){
    // Chipped faces keep a bright edge. Fine material from the impact
    // collects at each partially buried base and inside the fractures.
    let m0=survey(spatial*2.081+vec3f(mo.z,.0,mo.w),n,basis,13);
    let m1=survey(spatial*5.803+vec3f(mo.w,mo.z,.0),n,basis,1);
    let edge=smoothstep(.57,.967,uv.x);
    let seam=tex(spatial.xy*1.231+spatial.z*.377+mo.zw*.171);
    let pocket=1.-smoothstep(.0,.052,abs(seam.a+.068*m0.z-.03));
    let fleck=smoothstep(.663,.889,seam.r+.411*m1.z);
    let foot=smoothstep(-.05,.48,q.y-mo.y);
    let regolith=.131+.289*sat(n.y)+.183*(1.-foot);
    let ash=vec3f(.236,.209,.191)*(.713+.38*seam.g);
    a=mix(a*mo.x,ash,regolith);
    a*=max(.214,.967+.087*uv.y+1.452*m0.z+.69*m1.z+.147*edge-.25*pocket+.196*fleck);
    a*=.593+.407*foot;
    ao*=.341+.659*foot;
    n=normalize(n+m0.d*.53+m1.d*.374+.117*(seam.grb-.5));
    r=clamp(r-.176*fleck-.151*edge,.612,.951);
 }
 if(tag==233.){
    // Breccia in the walls, bright ejecta on the gentler slopes. The
    // horizon scan includes the entire relief outside the sun map.
    let cliff=survey(q*.039,n,basis,13);
    let scree=survey(q*.114,n,basis,1);
    let fault=q.xy+vec2f(.32,-.416)*q.z;
    let ash=tex(fault*.0123);
    let split=tex(fault*.0411+ash.gr*.013);
    let slope=sat(n.y);
    let sunlit=1.-smoothstep(.056,.817,uv.x);
    let pale=smoothstep(.417,.984,slope+.074*(ash.g-.51)+cliff.z*.42);
    let face=mix(vec3f(.161,.155,.156),vec3f(.304,.288,.281),pale);
    let strata=clamp(.952+cliff.z*1.93+scree.z*.861+.397*(split.r-.5)+.447*(ash.r-.5),.44,1.58);
    n=normalize(n+cliff.d*.813+scree.d*.397);
    let exposure=1.-smoothstep(.0,.821,uv.y);
    let rim=pow(1.-sat(dot(v,n)),3.);
    let light=(.073+.927*sunlit)*(.747+.253*exposure)*(1.-.56*rim);
    a=face*strata*light;
    ao*=.53+.47*exposure;
    radiance+=vec3f(.021,.028,.043)*(.418+.562*slope)*(.47+.683*ash.r)*strata*(.472+.528*exposure);
    r=.894;
 }


 if(tag==239.){
    let dapple=tex(spatial.xy*1.873+spatial.z*.96);
    let coat=tex(spatial.xy*vec2f(3.13,14.61)+dapple.gb*.213);
    let dust=smoothstep(.57,.936,coat.b+.271*fine.r);
    let ground=1.-smoothstep(.021,.321,p.y);
    let frost=smoothstep(.644,.94,sat(n.y)+.361*(coat.r-.51));
    a*=.626+.343*coat.b+.41*dapple.g+.179*detail.g;
    a=mix(a,vec3f(.293,.327,.389),(.191*frost+.45*ground)*dust);
    r=clamp(r+.18*(coat.r-.5),.31,.811);
    n=normalize(n+.051*(coat.rgb-.5));
    let edge=pow(1.-sat(dot(v,n)),4.);
    radiance+=vec3f(.817,.563,.337)*edge*sat(dot(-v,sun))*.106;
 }
 if(tag==243.){
    // The gilded cap catches a short reflection as it clears the lintel.
    let gleam=exp2(-s2((c.tick.x-.596+q.x*.061+q.z*.079)/.083));
    let leaf=tex(spatial.xy*1.41+spatial.z*.11);
    let line=abs(fract(q.y*13.)-.5);
    a*=.917+leaf.b*.297-.243*smoothstep(.417,.5,line);
    radiance+=vec3f(1.,.616,.159)*(.257+gleam*(1.71+leaf.g*2.311))*q.y;
 }
 if(prm.w== -82. && (tag==235.||tag==214.)){
    let shadow=dot(a,vec3f(.311,.58,.109));
    a=mix(a,vec3f(.81,.939,1.104)*shadow,.247);
 }
 if(c.fx.w==25.&&tag!=225.&&tag!=224.){
    let incidence=sat(dot(n,normalize(vec3f(-.368,.387,-1.))));
    let bounce=.048+.911*incidence;
    let stain=historyClerestory(p)*smoothstep(-15.53,-10.,p.z);
    let scale=select(.911,.307,tag<200.);
    radiance+=scale*bounce*stain*a*ao*1.817;
 }
 if(mo.w== -74. && mo.y>.0 && p.z< -.61 && p.z> -9.5 && p.y<1.){
    let penumbra=processionContact(p,u32(mo.x),u32(mo.y));
    a*=penumbra;
    ao*=.38+.62*penumbra;
 }
 if(tag==235.||tag==246.){
    let dye=prm.z;
    let role=prm.x;
    let age=1.-smoothstep(.0,.413,q.y);
    let hair=tex(vec2f(q.y*13.+q.z*7.,q.x*51.41+.343*mask.b));
    if(dye==.0){
        // Warm scattering through the ears and the edge of a cheek.
        n=normalize(n+.044*(fine.rgb-.5));
        a*=.69+.41*detail.b+.22*fine.g;
        radiance+=a*vec3f(.261,.122,.069)*pow(1.-sat(dot(v,n)),2.);
        if(tag==246.){
            // Sand on the ankles, cooler sweat in the glancing light across
            // the shoulders. Preserve the form of the exposed deltoids.
            let grit=tex(q.xy*3.13+q.z*1.41+mo.y*.217);
            let clean=smoothstep(.031,.297,q.y+.044*(grit.b-.51));
            let work=smoothstep(.89,1.317,q.y)*(1.-smoothstep(1.42,1.59,q.y));
            let face=smoothstep(1.46,1.53,q.y);
            let cheek=exp2(-s2((q.y-1.534)/.029)-s2((abs(q.z)-.047)/.021))*smoothstep(.082,.126,q.x);
            let eye=exp2(-s2((q.y-1.573)/.014)-s2((abs(q.z)-.033)/.024))*smoothstep(.071,.098,q.x);
            a*=vec3f(.857,.944,1.051)*(.831+.337*grit.b)*(1.-.267*eye);
            a*=vec3f(1.+.118*cheek,1.-.097*cheek,1.-.079*cheek);
            a=mix(a,vec3f(.341,.194,.079),.314*(1.-clean));
            r=clamp(.664-.147*work-.023*face+.179*(grit.r-.5),.37,.881);
            n=normalize(n+.063*(grit.rgb-.5));
            if(role==3.){
                // Light scattered from the snow underneath the visor.
                let reflected=vec3f(.097,.107,.144)*(1.-.41*sat(n.y));
                radiance+=a*reflected*(.53+.47*face);
            }
            if(role==1.){
                // Light reflected from the pale limestone opposite. Keep
                // the dark band over the eyes and a glow at the ear tips.
                let under=sat(.49-dot(n,sun));
                let ear=face*smoothstep(.058,.081,abs(q.z));
                let warm=vec3f(.241,.143,.082)*(.41+.59*under);
                radiance+=a*(warm*(.34+.66*face)+vec3f(.191,.054,.019)*ear)*ao;
            }
        }
    }else if(dye==1.){
        a*=.534+.68*hair.b+.29*mask.g;
        n=normalize(n+.093*(hair.rgb-.5));
    }else if(dye==2.){
        let wool=survey(spatial*2.37,n,basis,9);
        let nap=tex(vec2f(q.x*13.+q.z*3.,q.y*2.27));
        let thread=tex(vec2f(q.x*37.+q.z*19.,q.y*53.));
        a*=clamp(.661+.341*nap.b+.379*thread.g+.836*wool.z,.31,1.56);
        n=normalize(n+.336*wool.d+.041*vec3f(thread.r-.5,.0,thread.b-.5));
        if(role==1.){
            // Warp and weft follow bind coordinates, including when the
            // whole panel moves on the shoulders. Filter the brocade as
            // the steps recede. Metallic filaments form a diamond chain.
            let st=vec2f(q.z+.39*q.x,q.y+.147*q.z);
            let pitch=length(fwidth(st));
            let fibres=1.-smoothstep(.0012,.012,pitch);
            let flax=sin(631.*st.x+2.17*nap.g)*sin(594.*st.y+1.91*nap.r);
            let band=abs(fract(st*vec2f(18.34,22.69)+.5)-.5);
            let link=band.x+band.y;
            let aa=clamp(13.71*pitch,.024,.237);
            let diamonds=1.-smoothstep(.048,.084+aa,abs(link-.5));
            let centre=1.-smoothstep(.039,.149+aa,link);
            let narrow=1.-smoothstep(.12,.27,abs(link-.5));
            let focus=1.-smoothstep(.017,.041,pitch);
            let glint=diamonds*focus+centre;
            let rim=pow(1.-sat(dot(v,n)),2.);
            let fade=1.-.097*sat((.31-q.y)*4.);
            a*=fade*(.994+.12*flax*fibres);
            a*=1.-.043*focus*(1.-narrow);
            if(prm.y==1.){
                let dye0=vec3f(.038,.041,.039);
                let stitch=vec3f(.933,.533,.163)*(.624+.747*nap.r);
                let woven=mix(dye0,stitch,sat(.27+.796*glint));
                a=mix(a,woven,.947);
                r=mix(r,.311,sat(.237+.62*glint));
                m=.156+.447*sat(glint);
            }else if(prm.y==2.){
                a*=.917+.19*nap.r;
                m=.196;
                r=.497;
            }
            radiance+=a*(.041+.103*rim)*vec3f(1.,.876,.757)*ao;
        }
        if(role==3.){
            // Snow settles in the nap and on the shoulders of the column.
            let frost=smoothstep(.667,.976,sat(n.y)+.361*(nap.g-.5)+.37*(thread.b-.5));
            let dust=smoothstep(.63,.947,nap.b+.39*thread.b);
            a=mix(a,vec3f(.596,.651,.723),frost*sat(.28+dust*.49+c.aux[1].x*.31));
        }else{
            a=mix(a,vec3f(.179,.101,.034),age*.17);
        }
        let edge=pow(1.-sat(dot(n,v)),3.);
        radiance+=a*edge*(.073+.121*sat(-dot(n,sun)))*c.key.rgb;
    }else if(dye==3.){
        let hide=survey(spatial*1.41,n,basis,10);
        a*=.891+.68*hide.z+.23*weather;
        n=normalize(n+hide.d*.147);
    }else if(dye==4.||dye==5.){
        let metal=survey(spatial*1.96,n,basis,4);
        a*=.807+.53*metal.z+.349*detail.g;
        n=normalize(n+.192*metal.d);
        r=clamp(r+.361*metal.g,.19,.814);
        if(role==3.){r=max(r,.418);}
        if(role==1.&&prm.y==3.){
            let flute=atan2(q.z,q.x);
            let leaves=.5+.5*cos(flute*21.+q.y*24.);
            let braid=cos(q.y*317.+leaves*1.27);
            a*=.629+.37*leaves+.107*braid;
            r=clamp(r-.027*leaves,.26,.41);
            radiance+=a*(.161+.137*leaves)*ao;
        }
    }else if(dye==6.){
        let transmission=.117+.143*abs(dot(n,sun));
        a*=.718+.38*detail.g+.207*fine.g;
        let thick=select(1.,.247,role==1. && prm.y==4.);
        radiance+=a*transmission*c.key.rgb*vec3f(1.,.817,.497)*ao*thick;
    }
 }
