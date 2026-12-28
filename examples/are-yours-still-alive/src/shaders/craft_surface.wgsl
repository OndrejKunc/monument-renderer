// BODY
if(tag==801.){
    let warp=textile(q.xz*1.21,9);
    a*=.95+warp.z*.41;
    r=clamp(r+warp.w*.158,.35,.87);
    let sunlight=max(0.,dot(-n,c.sun.xyz));
    radiance+=a*sunlight*c.key.rgb*.12;
}
if(tag==803.||tag==804.){
    let st=p.xz+.42*p.y;
    let sand=textile(st*2.7,0);
    let dune=textile(st*.451,13);
    let dust=tex(st*8.01).rgb;
    let fineDust=tex(st*37.42);
    n=normalize(n+vec3f(sand.r,.01,sand.g)*.62+vec3f(dune.r,.0,dune.g)*.369+.37*(dust-.5));
    a*=max(.15,.927+.56*sand.b+.401*dune.b+.41*(fineDust.r-.5));
    let j=floor((p.z+.2)/.521);
    let k=2.*fract(.5*j);
    let center=vec2f(1.-.071*j+.148*(2.*k-1.),.521*j+.064);
    var toe=st-center;
    toe.x-=toe.y*(.018+.25*(2.*k-1.));
    let tread=length(max(abs(toe)-vec2f(.057,.124),vec2f(.0)))-.042;
    if(j>=1.&&j<=9.&&tread<.011){
        let dark=1.-smoothstep(-.004,.003,tread);
        let ridges=sin(toe.y*168.);
        a*=1.-dark*(.621+.271*ridges);
        n=normalize(n+dark*vec3f(.0,.0,.707*cos(toe.y*168.)));
    }
}
if(tag==805.){
    let foil=tex(q.xy*.36+q.z*.64);
    n=normalize(n+basis*(foil.rgb-.5)*1.46);
    a*=.69+.6*foil.b;
}
if(tag==806.){
    let beam=exp(-19.*abs(c.aux[5].y-length(p.xz)));
    let sheen=exp(-8.*abs((p.x+p.z*.51)-c.tick.x*2.5+.927));
    radiance+=vec3f(1.,.51,.074)*(.14+.621*c.aux[5].z+beam*3.41+sheen*1.431);
}
if(tag==807.){
    let lead=29.3-33.41*(c.eye.w-20.24)-p.z;
    let trace=exp(-abs(lead)*.817);
    let wave=step(0.,sin(mo.x*437.31+mo.y*91.11+mo.w*11.01));
    let power=.25+.75*smoothstep(-2.,.0,-lead);
    let on=select(.13+wave*1.87,.174,mo.w>=3.);
    let tint=select(vec3f(.293,.717,1.),vec3f(1.,.391,.079),mo.w==1.);
    radiance+=tint*(on*(.061+.96*power)+trace*(2.63+wave*.45));
}
if(tag==837.||tag==838.){
    let st=p.xy-vec2f(.0,2.114);
    let arc=atan2(st.y,st.x);
    let weave=tex(st*4.716);
    let coarse=tex(st*.731);
    let r0=length(st);
    let trim=pow(sat(dot(normalize(v+vec3f(.614,.721,.107)),n)),24.);
    let wave=.5+.5*cos(arc*6.-3.417*c.eye.w);
    let glare=exp(-s2(7.23*(c.eye.w-21.417)));
    let guide=smoothstep(.03,.78,c.aux[5].z);
    if(tag==837.){
        a*=.413+.617*weave.g;
        n=normalize(n+(weave.rgb-.5)*.117);
        r=.237+coarse.g*.139;
        radiance+=vec3f(.113,.614,1.)*(.061+.33*trim)*(.19+wave+glare*.7);
    }else{
        let tint=mix(vec3f(.091,.537,1.),vec3f(1.,.51,.115),guide);
        let bright=pow(wave,6.)+1.671*glare+1.231*exp(-s2(6.*(r0-1.6*guide)));
        radiance+=tint*(.27+2.691*bright);
    }
}
if(tag==811.){
    let st=vec2f(p.x/3.393+.5,(p.z-c.aux[0].x)/c.aux[0].y);
    let xy=fract(st);
    let data=textureSampleGrad(atlas,linearAtlas,xy,dpdx(st),dpdy(st));
    let number=-floor(st.y)-1.;
    let idx=i32(number-3.*floor(number/3.));
    let lines=1.-data[idx];
    let printed=smoothstep(.011,.026,p.z);
    let tooth=tex(st*18.73);
    let stain=tex(st*1.71);
    let thread=tex(st*5.79);
    let absorb=sat(lines*1.873)*printed*(.967+.059*(tooth.b-.5));
    let iron=mix(vec3f(.007,.012,.017),vec3f(.157,.018,.009),4.*data[idx]*(1.-data[idx]));
    a=mix(a*(.76+.18*stain.r+.26*thread.b),iron,absorb);
    n=normalize(n+.063*(tooth.rgb-.5));
    r=.776-.34*absorb;
    ao*=.53+.47*smoothstep(.0,.32,abs(p.z));
}
if(tag==812.){
    let back=mo.x>.5 && c.aux[2].x>.5;
    let sw=prm.y<.0 || back;
    let st=vec2f(select(uv.x,1.-uv.x,sw),uv.y);
    let plate=textureSample(atlas,linearAtlas,st);
    let idx=select(i32(prm.x),1,back);
    var t=1.-plate[idx];
    if(idx==2){
        let xy=p.xz-vec2f(1.2955,.9365);
        t*=smoothstep(.247,.255,length(xy));
        let pos=c.aux[2].y*8.;
        var sq=.5;
        var last=vec2f(.0,-.224);
        for(var j=1;j<=8;j++){
            let a0=f32(j)*PI*.25;
            let to=vec2f(sin(a0),-cos(a0))*select(.058,.224,(j%2)==0);
            let d=sat(pos+1.-f32(j));
            let seg=to-last;
            let f=clamp(dot(xy-last,seg)/dot(seg,seg),.0,.32*d+.68*d*d*(3.-2.*d));
            sq=select(sq,min(sq,length(xy-last-seg*f)),d>0.);
            last=to;
        }
        let soft=max(.001,min(.006,length(fwidth(xy))*.521));
        let stroke=1.-smoothstep(.006-soft,.006+soft,sq);
        t=max(t,stroke);
        radiance+=vec3f(1.,.51,.124)*stroke*2.7*smoothstep(82.29,82.61,c.eye.w);
    }
    let fibre=tex(uv*8.46);
    let worn=tex(uv*1.271);
    let vein=tex(uv*36.7);
    let paper=a*(.86+.194*worn.r+.09*fibre.g+.056*vein.r);
    let ink=mix(vec3f(.013,.009,.006),vec3f(.391,.018,.012),pow(sat(1.-abs(t-.27)*3.),3.));
    a=mix(paper,ink,sat(t*2.087));
    r=.737-.31*t;
    n=normalize(n+.044*(vein.rgb-.5));
    ao*=.51+.49*smoothstep(.0,.166,uv.x);
    if(idx==2){
        let sweep=exp(-19.*abs(length((st-vec2f(.5,.53))*vec2f(1.,1.335))+.1-.69*smoothstep(82.31,85.,c.eye.w)));
        radiance+=vec3f(.113,.456,.773)*t*sweep*1.33;
    }
}
if(tag==425.){
    // A swathe of cold light traverses the actual spiral of bindings.
    let angle=atan2(p.x,p.z);
    let at=(p.y+11.)/131.-.096*cos(angle*2.7+.61);
    let tick=c.aux[3].x*1.411-.19;
    let gain=exp(-abs(at-tick)*10.713)*c.aux[3].y;
    let glow=1.-smoothstep(.0,.051,abs(uv.y-.814));
    let after=smoothstep(.02,.261,tick-at)*c.aux[3].y;
    radiance+=vec3f(.041,.187,.423)*(gain*(.53+2.177*glow+2.69*mo.z)+after*.33*(.317+.79*mo.y));
}
if(tag==836.){
    let marbling=tex(q.xy*7.3+q.z);
    radiance+=a*(.53+marbling.b);
}

if(tag==846.){
    let cloth=tex(q.xy*.94+q.z*.68);
    a*=.78+.49*cloth.r;
    n=normalize(n+(cloth.rgb-.5)*.167);
}
if(tag==847.){
    let split=sin((q.y-.72*abs(q.x))*411.);
    a*=.86+.13*split;
    r=.481+.123*split;
}
