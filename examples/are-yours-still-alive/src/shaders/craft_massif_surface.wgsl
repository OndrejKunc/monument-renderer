// Exposed talus absorbs the low sun. Wind-blown snow forms luminous
// cornices on the broad facets of the range.
// BODY
if(tag==829.){
    let st=q.xz+.51*q.yy;
    let ridge=tex(st*.018);
    let scree=tex(st*.063);
    let slope=sat(n.y);
    let snowline=uv.x+.827*uv.y+31.71*(ridge.b-.5);
    let cap=smoothstep(.53,.967,slope-.17*(ridge.r-.5)+.113*(scree.g-.5));
    let ice=cap*smoothstep(-56.,36.,snowline);
    let shale=mix(vec3f(.041,.032,.029),vec3f(.13,.103,.101),ridge.b);
    n=normalize(n+(ridge.rgb-.5)*.381+(scree.bgr-.5)*.19);
    a=mix(shale,vec3f(.714,.79,.851),ice)*(.569+.531*ridge.g);
    r=.91-.36*ice;
    let shade=smoothstep(.487,.983,ao);
    a*=.137+.863*shade;
    let dusk=vec3f(.031,.069,.147)*(.361+.616*slope)*(.46+.49*ridge.g);
    radiance+=dusk*(.247+ice*1.231);
}
