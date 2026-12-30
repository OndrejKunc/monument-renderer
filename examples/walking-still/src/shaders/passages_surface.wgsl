// Close objects see the same broad source on both sides of the handover.
// BODY
 if(tag>=471. && tag<=477.){
    let face=normalize(n*sign(dot(v,n)));
    let facing=abs(dot(v,face));
    let shine=pow(1.-facing,2.1);
    let lamp=normalize(vec3f(.413,.71,-.531));
    let clear=.35+.591*sat(dot(lamp,face));
    let glint=softbox(reflect(-v,face),vec3f(.27,.784,.433),.73,.19);
    let grain=tex((q.xy+.29*q.z)*vec2f(2.07,1.63));
    let closeGrain=tex((q.xy+.61*q.z)*vec2f(22.91,17.4));
    let white=vec3f(1.194,.953,.653);
    var screen=a*white*(.087+.76*clear)*(.586+.471*grain.b+.27*closeGrain.r);
    if tag==471. {
        let bark=tex(vec2f(39.*q.x-11.*q.z,1.91*q.y)+.69*grain.gb);
        let vein=smoothstep(.57,.823,bark.g)*(.71+.61*grain.b);
        let warmth=exp(-s2(7.21*(c.eye.w-27.881)));
        screen=a*(.084+clear*.31+vein*.298)+vec3f(.019,.017,.031)*(.294+shine);
        screen+=warmth*vec3f(.123,.032,.006)*prm.x*(.16+.76*vein);
    }
    if tag==472. || tag==474. {
        let ashlar=rock(q*2.7,face,13);
        let cloud=tex(q.zy*vec2f(4.27,8.17)-q.x*.47+grain.rb*.271);
        let stripe=pow(.5+.5*cos(q.y*13.+q.x*3.1+9.*cloud.g+grain.g),19.);
        let warm=select(vec3f(1.174,.661,.397),vec3f(.431,.409,.476),tag==474.);
        let edge=pow(1.-facing,4.);
        screen=screen*warm*(.941+ashlar.z*1.14+.217*cloud.b-.267*stripe);
        screen+=white*(.017+.093*edge+.031*glint);
    }
    if tag==473. || tag==476. || tag==477. {
        let weave=tex(vec2f(6.7*q.x+q.z,74.9*q.y));
        screen*=.791+.29*weave.r+.24*glint;
        if tag==477. {screen+=white*(.116+.116*shine);}
    }
    if tag==475. {
        screen+=vec3f(.641,.331,.115)*(.32*shine+.87*glint);
    }
    return GBuffer(vec4f(screen,.001),vec4f(face*.5+.5,.57));
 }
