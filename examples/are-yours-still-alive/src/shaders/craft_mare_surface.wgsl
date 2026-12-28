// BODY
if(tag==835.){
    let st=q.xz+.531*q.yy;
    let cliff=tex(st*.076);
    let scree=tex(st*.231);
    let ash=tex(st*.0123);
    let slope=sat(n.y);
    let pale=smoothstep(.531,.947,slope-.11*cliff.r-.076*scree.b);
    let light=1.-smoothstep(.087,.791,uv.x);
    let mineral=vec3f(.311,.291,.31)*(.343+.361*cliff.r+.138*ash.g+.151*scree.b);
    let dust=mix(mineral,vec3f(.314,.301,.33)*(.743+.223*cliff.g),pale);
    n=normalize(n+(cliff.rgb-.5)*.291+(scree.brg-.5)*.257);
    a=dust*(.217+.783*light)*(.83-.297*uv.y);
    radiance+=vec3f(.029,.032,.044)*(.573+.364*slope)*(.63+.473*ash.r);
    r=.862;
}
