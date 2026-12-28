// Integrate a strip of windows along the pixel footprint. Small apertures
// shrink to their area average before they can become a chain of sparks.
fn harbourStrip(x:f32,fill:f32)->f32 {
    let delta=clamp(.53*fwidth(x),.011,1.31);
    let a=x-delta;
    let b=x+delta;
    let integral=(floor(b)-floor(a))*fill+min(fract(b),fill)-min(fract(a),fill);
    return mix(integral/(2.*delta),fill,smoothstep(.37,1.17,delta));
}
fn harbourStone(st:vec2f,scale:f32,foot:f32)->vec4f {
    return etch(st*scale,log2(max(.01,1024.*scale*foot)));
}
fn harbourReflection(p:vec3f,r:vec3f,rough:f32)->vec3f {
    let axis=c.aux[3].xyz;
    let sweep=dot(r,axis);
    let a=.071+.47*rough;
    let d=dot(r,-normalize(p));
    let edge=sqrt(sat(1.-1./dot(p,p)));
    let planet=smoothstep(edge-a,edge+a,d);
    let day=sat(dot(normalize(p+r*.91),c.sun.xyz)*.83+.47);
    let limb=exp(-s2((d-edge)/(.041+a*.43)));
    let blue=vec3f(.061,.191,.39)*planet*(.31+day);
    let gold=exp(-s2((sweep+.17)/(.021+.27*rough)));
    let roof=exp(-s2((sweep-.531)/a));
    let glass=exp(-s2((sweep+.671)/(.047+.37*rough)));
    let cards=DAWN*gold*.19+vec3f(.31,.43,.57)*roof*.17+ICE*glass*.13;
    return blue*.67+limb*ICE*(.09+.31*day)+cards+vec3f(.007,.009,.014);
}
fn harbourLocal(p:vec3f)->vec3f {
    let q=vec4f(p,1.);
    return vec3f(dot(c.aux[1],q),dot(c.aux[2],q),dot(c.aux[3],q));
}
fn harbourBounce(local:vec3f,N:vec3f)->vec3f {
    // Broad pools of bounced light. The curved quays face one another
    // across a cool basin. A much warmer boulevard winds between towers.
    let r=length(local.xy);
    let axis=c.aux[3].xyz;
    let outward=normalize(c.aux[1].xyz*local.x+c.aux[2].xyz*local.y);
    let angle=atan2(local.y,local.x);
    let quay=exp(-s2((r-.501)/.073)-s2(local.z/.051));
    let hall=exp(-s2((r-.587)/.097)-s2((local.z-.052)/.047));
    let run=pow(sat(.47+.31*cos(angle*17.)+.31*cos(angle*23.+.73)),3.);
    let aisle=pow(sat(.531+.47*cos(angle*13.+.91)),3.);
    let doors=vec3f(.179,.407,.731)*quay*(.19+1.13*run)*sat(.49-dot(outward,N));
    let bounce=AMBER*hall*(.07+.39*aisle)*sat(.61-dot(axis,N));
    return doors+bounce;
}
fn beaconLight(p:vec3f,N:vec3f)->vec3f {
    let axis=c.aux[3].xyz;
    let toLamp=c.aux[4].xyz-p;
    let q=toLamp-axis*clamp(dot(axis,toLamp),-.029,.029);
    let power=.00147/(.00011+dot(q,q));
    let diffuse=sat(.13+dot(normalize(q),N));
    return vec3f(1.,.51,.173)*power*diffuse;
}
fn beaconCore(p:vec3f,N:vec3f,V:vec3f)->vec3f {
    let axial=dot(p-c.aux[4].xyz,c.aux[3].xyz);
    let z=axial/.041;
    let bulb=exp(-s2(1.37*z))*(.21+.811*sat(dot(N,V)));
    let turn=harbourStrip(axial*643.,.71);
    let edge=pow(sat(1.-abs(z)),3.);
    let core=vec3f(1.,.63,.179)*bulb*(2.71+4.71*turn);
    return core+edge*vec3f(3.71,4.71,6.17)+vec3f(.49,.11,.031);
}
fn harbourHull(s:Surf,tag:f32,alloy:vec3f,n:vec3f,V:vec3f,metal:f32,rough:f32)->vec3f {
    let city=tag==488.;
    let glass=tag==486.;
    let mirrors=tag==487.;
    let local=harbourLocal(s.p);
    let axis=c.aux[3].xyz;
    let st=select(s.uv,s.uv.yx,city);
    let foot=max(.00001,length(fwidth(st)));
    let tarnish=harbourStone(st,.293,foot);
    let fine=harbourStone(st,2.117,foot);
    let stretched=st*vec2f(1.,3.7);
    let belt=harbourStone(stretched,.431,length(fwidth(stretched)));
    let bay=st*vec2f(71.1,181.);
    let sector=rnd(floor(bay));
    let seam=harbourStrip(bay.x,.031);
    let slot=harbourStrip(bay.y,.059);
    let rib=harbourStrip(bay.x*4.,.151);
    let plates=harbourStrip(bay.y*2.,.041);
    let large=1.-smoothstep(.0019,.011,foot);
    let small=1.-smoothstep(.00037,.0027,foot);
    let cuts=1.-.81*max(seam,slot)-.63*plates;
    let die=mix(1.,.37+1.31*sector.g,large);
    let finish=die*(.313+.87*tarnish.b+.413*fine.g)*max(.11,cuts);
    let vents=step(.73,sector.r)*rib*large;
    var paint=alloy*finish*(1.-.61*vents);
    var gloss=clamp(rough+.13*(fine.r-.5)+.07*(tarnish.b-.5),.179,.791);
    var cityLight=ZERO;
    if glass||city {
        let windows=st*vec2f(843.,1091.);
        let open=harbourStrip(windows.x,.493)*harbourStrip(windows.y,.37);
        let cluster=harbourStrip(st.y*311.,.697);
        let deck=harbourStrip(st.y*397.+.39,.157);
        let pane=rnd(floor(windows));
        let mixLight=mix(.43,smoothstep(.39,.73,pane.r),small);
        let lit=smoothstep(.461,.791,belt.b+.713*(tarnish.r-.5));
        let zone=harbourStrip(st.x*37.7,.791);
        let beam=harbourStrip(st.y*79.,.717);
        let floors=mix(.53,.047+.947*smoothstep(.26,.873,sector.r),large);
        let tint=mix(vec3f(1.,.431,.117),vec3f(.361,.631,.879),smoothstep(.549,.731,belt.r));
        let occupied=open*mixLight*(.71+.47*cluster)+.079*deck;
        let brightness=select(4.19,4.71,city);
        let port=lit*(.21+.917*zone*beam)*(.37+1.21*floors);
        let side=select(1.,1.-.97*smoothstep(.83,.979,abs(dot(n,axis))),city);
        let district=veil(local*1.791).rgb;
        let circuit=smoothstep(.34,.619,district.r+.137*(belt.r-.5));
        cityLight=tint*occupied*port*brightness*side*(.27+.93*circuit);
        paint*=.53+.47*cluster;
    } else if mirrors {
        let cell=st*vec2f(174.,453.);
        let vein=harbourStrip(cell.y,.081)+harbourStrip(cell.x,.063);
        let film=mix(vec3f(.047,.117,.219),vec3f(.11,.237,.339),tarnish.r);
        paint=mix(film*finish,vec3f(.39,.39,.33),sat(vein));
        gloss=.279+.173*vein;
    } else {
        let hatch=step(.843,sector.b)*large;
        let stripe=harbourStrip(bay.y+.47,.111);
        cityLight=DAWN*hatch*stripe*(.19+1.117*rib);
        paint=mix(paint,paint*.39,hatch*stripe);
    }
    let N=normalize(n+.061*(sector-.5)*large+.079*(fine.rgb-.5)*small);
    let Vdot=sat(dot(N,V));
    let grazing=p5(1.-Vdot);
    let sky=harbourReflection(s.p,reflect(-V,N),gloss);
    let key=occulted(s.p,n);
    let solar=c.sun.xyz;
    let f0=mix(vec3f(.041),paint,metal);
    let fresnel=mix(f0,vec3f(1.-gloss),grazing);
    let spec=brdf(solar,V,N,f0,s2(s2(gloss)),paint*(1.-metal*.73));
    let sunlit=spec*vec3f(2.71,2.211,1.701)*key;
    let bounce=sat(dot(N,-normalize(s.p))+.13);
    let skylight=vec3f(.071,.113,.171)+vec3f(.117,.181,.339)*bounce;
    let reflected=sky*fresnel*(.53+.51*key);
    let shine=mix(.69,1.,smoothstep(.0,.47,Vdot));
    let glow=cityLight*shine*(1.-.47*key*sat(dot(N,solar)));
    let localLight=harbourBounce(local,N)+beaconLight(s.p,N);
    let housing=(paint+vec3f(.029,.031,.041))*localLight;
    // A soft shoulder preserves colour under the sun glint on a long,
    // polished face. It also bounds the energy of subpixel speculars.
    return sunlit/(1.+.243*vmax(sunlit))+reflected+paint*skylight+glow+housing;
}
// BODY
    if tag==481. {
        return Buffers(vec4f(ZERO,1.),vec4f(.5,.5,.5,0.));
    }
    if tag==490. {
        return Buffers(vec4f(beaconCore(s.p,n,V),1.),vec4f(n*.5+.5,rough));
    }
    if tag>=485. && tag<=489. {
        if tag==489. {
            return Buffers(vec4f(base*ob.detail.y,1.),vec4f(n*.5+.5,rough));
        }
        let paint=harbourHull(s,tag,base,n,V,metal,rough);
        return Buffers(vec4f(paint,1.),vec4f(n*.5+.5,rough));
    }
    if tag==484. {
        // A seam-free three-dimensional mineral field embedded in the
        // stone. The three coordinates move with the object as it rolls.
        let rock=vec3f(s.uv,s.ao);
        let lamina=veil(rock*vec3f(.117,.319,.121));
        let chips=veil(rock*.41+.119*lamina.rgb);
        let grain=veil(rock*1.713+.037*chips.grb);
        let vein=smoothstep(.57,.841,.63*lamina.r+.29*chips.g+.08*grain.r);
        let coal=mix(vec3f(.053,.041,.039),base,lamina.b);
        let regolith=mix(coal,vec3f(.47,.37,.277),vein);
        let mineral=regolith*(.19+1.37*chips.r+.23*grain.b);
        let slope=.453*(chips.rgb-.5)+.39*(grain.gbr-.5);
        let basis=mat3x3f(normalize(ob.m[0].xyz),normalize(ob.m[1].xyz),normalize(ob.m[2].xyz));
        let N=normalize(n+basis*slope);
        let key=occulted(s.p,n)*smoothstep(-.13,.14,dot(n,c.sun.xyz));
        let lit=brdf(c.sun.xyz,V,N,vec3f(.031),.31,mineral)*c.key.xyz*key;
        let toward=-normalize(s.p);
        let bounce=sat(dot(N,toward)+.27)*sat(.49-dot(toward,c.sun.xyz));
        let planet=vec3f(.431,.177,.097)*bounce/dot(s.p,s.p);
        let fill=vec3f(.061,.069,.081)*(.31+.69*sat(dot(N,V)));
        let indirect=mineral*(planet+fill)*(.17+.91*lamina.r);
        return Buffers(vec4f(indirect+lit,1.),vec4f(.5+.5*N,rough));
    }
