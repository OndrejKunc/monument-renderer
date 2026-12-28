// Isotropic grains in the regolith. A tetrahedral gradient field gives
// both height and slope without repeating a scanned patch on the hills.
fn ashKernel(cell:vec3f,d:vec3f)->vec4f{
    var u=fract(cell*vec3f(.1031,.103,.0973));
    u+=dot(u,u.yzx+33.33);
    let g=fract((u.xxy+u.yxx)*u.zyx)*2.-1.;
    let w=max(.0,.53-dot(d,d));
    let h=dot(g,d);
    return w*w*w*vec4f(w*g-8.*h*d,w*h);
}
fn ashSlope(p:vec3f)->vec4f{
    let cell=floor(p+dot(p,vec3f(1./3.)));
    let x=p-cell+dot(cell,vec3f(1./6.));
    let order=step(x.yzx,x);
    let a=min(order,1.-order.zxy);
    let b=max(order,1.-order.zxy);
    let lo=ashKernel(cell,x)+ashKernel(cell+a,x-a+1./6.);
    let hi=ashKernel(cell+b,x-b+1./3.)+ashKernel(cell+1.,x-.5);
    return 39.*(lo+hi);
}
// BODY
if(tag>=1461. && tag<=1463.){
    let farSide=tag==1462.;
    let breccia=tag==1463.;
    let ny=n;
    let rotation=mat3x3f(.789,.234,-.568,-.112,.964,.234,.604,-.121,.789);
    let st=p*select(1.,.117,farSide);
    let footprint=max(length(dpdx(st)),length(dpdy(st)));
    let turned=rotation*st;
    let swell=ashSlope(.547*st+vec3f(.73,.147,.419));
    let strata=ashSlope(3.79*turned+.37*swell.w);
    let chips=ashSlope(17.39*st+.39*strata.w)*(1.-smoothstep(.017,.059,footprint));
    let grit=ashSlope(51.73*turned+.197*strata.w)*(1.-smoothstep(.0047,.017,footprint));
    // Broad mineral bands follow the slopes. Two independent warped
    // triplanar samples resolve the worn facets down to the finest dust.
    let dust=tex(turned.xz*.047+turned.yy*.031+.017*swell.w);
    let warp=st+.071*swell.w+.031*strata.w+.057*(dust.rgb-.5);
    let ridge=rock(warp*.143,n,13);
    let fine=rock(rotation*(warp+.019*ridge.d)*1.173,rotation*n,0);
    let fragments=smoothstep(.09,.891,.47+ridge.z*1.37+.51*strata.w+.47*(dust.r-.5));
    let roughness=mix(.69,1.37,fragments)*select(1.,1.47,breccia);
    let facets=.291*ridge.d+.491*transpose(rotation)*fine.d;
    let grains=transpose(rotation)*(.034*strata.xyz+.051*grit.xyz)+.043*chips.xyz;
    n=normalize(n+roughness*(facets+grains));
    let sunward=max(.0,dot(n,sun));
    let toward=max(.021,dot(n,v));
    let aoRock=select(uv.y,.0,breccia);
    let clearance=select(uv.x,mo.y+(p.y-mo.x)*mo.z,breccia);
    // At a raking angle an irregular grain edge erodes the penumbra
    // on either side. Filter the finite solar disc over the receiver
    // footprint before combining it with the nearest cast shadow.
    let rim=select(.017*chips.w+.023*strata.w,.0,breccia);
    let disk=.0051+.91*fwidth(clearance);
    let visibility=smoothstep(-disk,disk,clearance+rim);
    let localSun=shadow(p,ny,rand);
    let angular=clamp(sunward/(sunward+toward),.0,.95);
    // Lommel-Seeliger single scattering from the loose grains plus a
    // diffuse component from the rock. Exposed ridges carry less dust.
    let lighting=min(visibility,localSun)*(.413*sunward+.587*angular);
    let soil=sat(.71*dust.b+.31*swell.w+.33*fragments-.17*aoRock);
    let base=mix(vec3f(.249,.238,.221),vec3f(.139,.143,.157),soil);
    let value=.891+.54*ridge.z+.61*fine.z+.191*chips.w+.23*grit.w+.163*strata.w+.21*(dust.r-.5);
    let albedo=base*value*select(1.,.77*mo.w,breccia)*clamp(1.-.41*aoRock,.41,1.21);
    // In vacuum dark slopes only see the illuminated faces opposite
    // them, plus a little cold Earthlight from above the distant rim.
    let earthLight=sat(dot(n,normalize(c.aux[1].xyz)));
    let backWall=.5+.5*dot(n,-sun);
    let returnLight=select(s.ao,.016*backWall,breccia);
    let bounce=vec3f(.019,.017,.014)*(.39+.67*backWall+.13*fragments)
              +vec3f(1.17,.997,.833)*returnLight;
    let indirect=bounce+vec3f(.014,.023,.041)*(.13+.31*sat(n.y)+.79*earthLight);
    let lit=albedo*(indirect+c.key.rgb*lighting*.657);
    return GBuffer(vec4f(lit,.0),vec4f(.5+.5*n,.96));
}

if(tag==1464. || tag==1465.){
    let st=q.xy+.31*q.z;
    let cuff=textile(st*18.7,9);
    let tooth=textile(st*2.39,5);
    let duct=tag==1464.;
    n=normalize(n+basis*vec3f(tooth.xy,.0)*.112+select(.09,.57,duct)*basis*vec3f(cuff.xy,.0));
    a*=.917+tooth.b*.36+cuff.b*.47;
    r=clamp(r+.18*cuff.g,.19,.91);
}
