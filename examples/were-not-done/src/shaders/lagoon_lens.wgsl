// Ray march from each rippled facet, using the exact reprojected local
// depth. Thin poles and hulls benefit from a small initial pixel step.
fn bacinoReflect(o:vec3f,n:vec3f,ray:vec3f,dist:f32,rand:f32,carry:vec3f,foam:f32)->vec3f{
    let refr=reflect(ray,n);
    let st=reproject(o).xy;
    let size=c.resolution.xy;
    let pixel=length(size*(st-reproject(o+refr*(dist*.01)).xy));
    var stride=dist*clamp(.015/(.0001+pixel),.00121,.042);
    let origin=o+vec3f(.0,max(.009,dist*.000193),.0);
    var travel=stride*(1.+rand);
    var prev=.0;
    var radiance=ZERO;
    var weight=.0;
    for(var k=0;k<34;k++){
        let q=reproject(origin+travel*refr);
        if(q.z<=.0||any(q.xy<vec2f(.001))||any(q.xy>vec2f(.999))){break;}
        let cell=vec2i(size*q.xy);
        let hitZ=depth(textureLoad(distanceTex,cell,0));
        let diff=q.z-hitZ;
        if(diff>.0&&diff<.31*dist+stride){
            var lo=prev;
            var hi=travel;
            for(var j=0;j<5;j++){
                let delta=.5*(lo+hi);
                let test=reproject(origin+delta*refr);
                if(test.z>depth(textureLoad(distanceTex,vec2i(size*test.xy),0))){hi=delta;}
                else{lo=delta;}
            }
            let point=reproject(origin+hi*refr);
            let xy=vec2i(point.xy*size);
            let light=textureLoad(directTex,xy,0);
            let angles=textureLoad(normalsTex,xy,0);
            let same=abs(light.w-.875)<.0002&&angles.w>=.509;
            if(!same){
                let edge=1.-smoothstep(.451,.5,max(abs(point.x-.5),abs(point.y-.5)));
                let normal=normalize(2.*angles.xyz-1.);
                let face=smoothstep(-.171,.116,-dot(refr,normal));
                let depthError=abs(point.z-depth(textureLoad(distanceTex,xy,0)));
                let mag=1.-smoothstep(.07,.24,depthError/(.73+hi+dist));
                let haze=1.-exp(-hi*c.fog.w);
                radiance=mix(min(light.rgb,vec3f(9.61)),c.fog.rgb,haze);
                weight=edge*face*mag;
                break;
            }
        }
        prev=travel;
        stride*=1.229;
        travel+=stride;
    }
    let sky=probe(refr,5,.1-atan2(c.sun.x,c.sun.z)/TAU,3.719);
    let hue=mix(c.sky.rgb,c.horizon.rgb,exp(-max(.0,refr.y)*6.19));
    let beam=sat(dot(refr,c.sun.xyz));
    let glint=c.key.rgb*(.056*exp2((beam-1.)*39.)+.164*exp2((beam-1.)*276.));
    let worldLight=hue*(.593+.617*sky/(1.+.39*sky))+glint;
    let ripple=mix(.161,1.,smoothstep(-.136,.069,refr.y));
    let reflected=mix(worldLight*ripple,radiance,weight);
    let fres=.023+.977*p5(1.-sat(dot(-ray,n)));
    let amp=(1.-foam)*fres;
    // The light reaching the eye includes the entire path in front of
    // the reflecting facet. Only the water radiance is reduced by Fresnel.
    let visibility=exp(-dist*c.fog.w);
    return carry*(1.-.739*amp)+(reflected*visibility+.739*c.fog.rgb*(1.-visibility))*amp;
}
// BODY
if(c.fx.w==210.){
    if(d<.99999995&&abs(pos.y)<.64){
        let lit=textureLoad(directTex,xy,0);
        let slope=textureLoad(normalsTex,xy,0);
        if(abs(lit.w-.875)<.0002&&slope.w>.509){
            let nv=normalize(slope.xyz*2.-1.);
            col=bacinoReflect(pos,nv,ray,dist,rand,col,sat((slope.w-.51)/.169));
        }
    }
    let alignment=sat(dot(ray,c.sun.xyz));
    let warm=c.key.rgb/(c.key.r+1.);
    let dust=(1.-exp(-dist*c.fog.w*.573))*exp(-abs(ray.y)*5.317);
    let illumination=.27*pow(alignment,5.)+.96*pow(alignment,48.);
    col+=warm*illumination*dust;
    // At low elevations the marine layer obscures the edge of the survey.
    let extinction=smoothstep(.711,2.961,dist*c.fog.w);
    let band=(1.-smoothstep(.041,.151,abs(ray.y)))*extinction;
    if(band>.001){
        let dir=normalize(vec3f(ray.x,.00171,ray.z));
        let tone=skyColor(dir,rand);
        let limit=min(tone,c.horizon.rgb*1.376+.113*c.key.rgb);
        let offshore=mix(c.fog.rgb,limit,.58+.419*extinction);
        let ruby=exp2((alignment-1.)*4717.);
        let disc=smoothstep(.999847,.999966,alignment);
        let disk=.16*pow(alignment,174.)+.77*ruby+3.71*disc;
        col=mix(col,offshore+disk*c.key.rgb,band);
    }
}
