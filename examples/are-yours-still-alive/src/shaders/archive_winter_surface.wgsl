// BODY
if tag>=1471. && tag<=1473.{
    let scuff=rock(q*2.7,n,5);
    let woven=rock(q*6.37,n,9);
    let shine=sat(1.-dot(n,v));
    let glaze=tag==1473.;
    n=normalize(n+select(.41,.19,glaze)*scuff.d+select(.36,.09,glaze)*woven.d);
    a*=.867+.473*woven.z+.713*scuff.z;
    r=clamp(r+.37*woven.g+.061*scuff.g,.113,.91);
    if tag==1471.{
        radiance+=vec3f(.061,.039,.023)*pow(shine,3.6)*sat(.317+.673*n.y);
    }
}
if c.fx.w==832. && tag==421.{
    let gilt=rock(q*.714,n,5);
    let mineral=tex((q.zy+.73*q.xx)*.547);
    let patina=smoothstep(.629,.934,mineral.r+.26*gilt.z);
    let walk=tex(vec2f(atan2(q.x,q.z),q.y*157.));
    a=mix(a*(.761+.347*mineral.g+.221*gilt.z),vec3f(.031,.091,.073),patina*.641);
    n=normalize(n+.124*gilt.d+.016*(walk.rgb-.5));
    r=clamp(r+.131*patina+.117*gilt.g,.19,.671);
}
