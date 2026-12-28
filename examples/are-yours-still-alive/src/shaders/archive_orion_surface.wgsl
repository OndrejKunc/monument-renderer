// BODY
if(tag==812. && prm.x==2.){
    let belt=array<vec2f,9>(vec2f(-.029,.012),vec2f(-.144,-.174),vec2f(.106,-.138),
            vec2f(.037,-.014),vec2f(.142,.203),vec2f(-.096,.167),vec2f(-.029,.012),
            vec2f(.006,.0),vec2f(.037,-.014));
    let xy=p.xz-vec2f(1.2955,.9365);
    let time=c.eye.w-80.596;
    let st=textureSample(atlas,linearAtlas,uv);
    let fiber=tex(uv*8.46);
    let patina=tex(uv*1.271);
    let grain=tex(uv*36.7);
    let stain=tex(uv*2.731);
    var dotRadius=1.;
    for(var i=0;i<8;i++){dotRadius=min(dotRadius,length(xy-belt[i]));}
    var point=10.;
    var wet=0.;
    let blur=clamp(length(fwidth(xy))*.38,.00031,.006);
    var stroke=0.;
    for(var i=3;i<5;i++){
        let o=belt[i];
        let axis=belt[i+1]-o;
        let perp=normalize(vec2f(-axis.y,axis.x));
        let j=f32(i-3);
        let rel=time-mix(.143,.989,j);
        let t=sat(rel/mix(.620,.705,j));
        let extent=t*t*(3.-2.*t)+t*t*(1.-t)*(1.-t)*(mix(-.69,.81,j)+.372*sin(6.283185*t+j));
        let u=clamp(dot(xy-o,axis)/dot(axis,axis),.0,extent);
        let bow=sin(3.14159265*u)*(mix(.00243,-.00317,j)+.00092*sin(9.*u+f32(i))+.00027*sin(27.*u+.72*f32(i)));
        let gap=length((xy-o)-axis*u-perp*bow);
        let radius=.00177+.00065*sin(3.14*u)+.000261*sin(8.7*u+3.1*j)+.00017*sin(21.*u)
                   +.00051*(fiber.x-.5)+.00121*exp(-min(u,1.-u)*51.);
        if(rel>=0.){
            stroke=max(stroke,1.-smoothstep(radius-blur,radius+blur,gap+.000693*(grain.g-.51)));
            wet=max(wet,exp(-abs(extent-u)*2.71-2.21*max(0.,rel-mix(.620,.705,j))));
        }
        let tip=sin(3.14159265*extent)*(mix(.00243,-.00317,j)+.00092*sin(9.*extent+f32(i))+.00027*sin(27.*extent+.72*f32(i)));
        point=min(point,length((xy-o)-axis*extent-perp*tip)+.009*abs(t-clamp(rel/mix(.620,.705,j),-100.,100.))*46.);
    }
    let ink=max(stroke,1.-st.b);
    let paper=vec3f(.91,.721,.417)*(.8+.194*patina.r+.09*fiber.g+.056*grain.r);
    let red=mix(vec3f(.013,.009,.006),vec3f(.391,.018,.012),pow(sat(1.-abs(ink-.27)*3.),3.));
    let dye=red*(.81+.51*grain.r+.49*(stain.x-.5));
    let sizing=paper*(.957+.113*grain.r+.117*(stain.r-.41));
    a=mix(sizing,dye,sat(ink*1.16));
    a*=1.-.56*exp(-point*109.);
    r=.713-.21*ink-.277*stroke*wet;
    radiance=vec3f(1.,.616,.213)*exp(-dotRadius*131.)*smoothstep(82.441,82.87,c.eye.w)*2.71;
}
