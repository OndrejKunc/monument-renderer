// Studio inspection light. Keep the actual suit mesh and two shadow maps.
    let key=normalize(c.aux[1].xyz*.72-c.aux[0].xyz*.59+c.aux[2].xyz*.51);
    let fresnel=pow(1.-sat(dot(n,V)),3.);
    let height=sat(.5+.5*dot(n,c.aux[1].xyz));
    let diffuseKey=sat(dot(n,key))*visible;
    let rimA=lampVisibility(0,s.p+.00003*n)*sat(dot(n,normalize(c.lamps[0].xyz-s.p)));
    let rimB=lampVisibility(1,s.p+.00003*n)*sat(dot(n,normalize(c.lamps[2].xyz-s.p)));
    let bounced=mix(vec3f(.041,.045,.067),vec3f(.27,.317,.394),height)*s.ao;
    let edge=(.18+.82*fresnel)*(rimA*vec3f(.521,.739,1.31)+rimB*vec3f(1.74,1.074,.47));
    let ceramic=bounced+diffuseKey*vec3f(.841,.775,.646)+edge+.125*fresnel;
    let localNormal=transpose(mat3x3f(c.aux[0].xyz,c.aux[1].xyz,c.aux[2].xyz))*n;
    let falseColour=pow(.5+.5*clamp(localNormal,-WHITE,WHITE),vec3f(2.2));
    // Dim distant solar panels to separate the suit from the work bay.
    let radius=length(s.p);
    let far=1.-.78*smoothstep(1.13,3.8,radius);
    rgb=mix(ceramic*.63,falseColour*.76,c.aux[1].w)*far;
