// BODY
 if tag>=541. && tag<=543. {
    // All coordinates are on the laid-flat bolt, independent of the
    // world-space speed and tilt of the surface as the cloth passes.
    let st=q.xy*vec2f(2.1,.781);
    let grain=textile(st*2.7,5);
    let linen=tex(st*8.13);
    let fibre=tex(vec2f(st.x*14.6,st.y*2.3));
    a*=.818+.16*fibre.b+.136*linen.b+.071*grain.b;
    let dx=dpdx(st);let dy=dpdy(st);
    let du=dpdx(p)*dy.y-dpdy(p)*dx.y;
    let dt=du/max(.0000001,length(du));
    let dn=cross(n,dt);
    n=normalize(n+.112*(dt*grain.r+dn*grain.g)+.071*dt*(fibre.r-.5));
    let rim=(1.-q.y)*.781;
    if tag==543. {
        // The narrow gold weft follows a staggered repeat, including
        // where the cloth wraps a calf. Filter it in bolt space.
        let aa=clamp(.318*(length(dx)+length(dy)),.00063,.02);
        let y=st.y*6.86;
        let x=12.*q.x+.5*floor(y)+.112*sin(6.2831853*y);
        let h=fract(vec2f(x,y))-.5;
        let b=vec2f(h.x*.175,h.y*.146);
        let theta=atan2(b.y,b.x+.0000001);
        let radial=length(b);
        let scallop=.037+.012*cos(5.*theta+.31)+.0023*cos(10.*theta+.62);
        let d=min(abs(radial-scallop),abs(radial-.617*scallop));
        let leaf=(1.-smoothstep(.00052,.00124+aa,d))*.61
                     +.45*(1.-smoothstep(.006,.009+aa,radial));
        let border=1.-smoothstep(.082,.083+aa,rim);
        let black=vec3f(.012,.017,.024);
        let red=vec3f(.159,.019,.018);
        let gold=vec3f(.829,.51,.167)*(.912+grain.r*.178);
        let front=abs(fract(q.x+.5)-.5)*2.1;
        let band=1.-smoothstep(.068,.069+aa,front);
        let bright=1.-smoothstep(.0012,.0023+aa,min(abs(front-.061),abs(front-.049)));
        let g=fract(21.*q.x)*6.2831853;
        let rings=min(abs(rim-.014),min(abs(rim-.073),abs(rim-.079)));
        let waves=min(abs(rim-.043-.013*cos(g)),abs(rim-.043+.013*cos(g)));
        let knot=abs(length(vec2f((fract(21.*q.x)-.5)*.1,rim-.043))-.007);
        let seam=1.-smoothstep(.0012,.0023+aa,min(rings,min(waves,knot)));
        a=mix(a,mix(red,black,.66),band);
        a=mix(a,black,border);
        let thread=clamp(mix(max(bright,leaf),seam,border)*(.86+.28*fibre.r),0.,1.);
        a=mix(a,gold,thread);
        m+=.526*thread;
        r-=.138*thread;
        ao*=.77+.23*smoothstep(.03,.143,st.y);
    }
    if tag==541. {
        let line1=1.-smoothstep(.0012,.0027,abs(rim-.014));
        let line2=1.-smoothstep(.0013,.0029,abs(rim-.052));
        let lower=1.-smoothstep(.011,.013,abs(rim-.033));
        let motif=abs(fract(st.x*23.809524)*2.-1.);
        let teeth=1.-smoothstep(.00064,.00154,abs(abs(rim-.033)+motif*.009-.009));
        let ochre=vec3f(.413,.186,.062);
        let red=vec3f(.206,.036,.014);
        let thread=vec3f(.93,.593,.223);
        a=mix(a,ochre*(.76+.31*fibre.r),max(line1,line2));
        a=mix(a,mix(red,thread,teeth)*(.81+.29*linen.b),lower);
        m+=.174*teeth*lower;
        r-=.097*teeth*lower;
        ao*=.84+.16*smoothstep(.017,.087,st.y);
    }
 }
