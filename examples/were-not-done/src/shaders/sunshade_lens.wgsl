// Nearby structures lie outside the narrow field of the main lens. Analytic
// secondary intersections retain the glancing light of their rails and arrays.
fn evaWing(p:vec3f,v:vec3f,pixelWidth:f32)->vec3f{
    var glow=ZERO;
    if(v.x<-.147){
        let t=(-4.13-p.x)/v.x;
        let hit=p+t*v;
        let u=mat2x2f(.93358,.35837,-.35837,.93358)*hit.zy;
        let d=max(abs(u.x-.243)-2.94,abs(u.y-1.42)-3.671);
        let w=clamp(pixelWidth*t,.009,.218);
        let veil=1.-smoothstep(-w,w,d);
        let box=vec2f(.695,.474);
        let id=floor((u+.3)/box);
        let seed=h2(id+vec2f(8.471,31.76));
        let distance=abs(fract((u+.3)/box)-.5)*box;
        let bar=1.-smoothstep(.0,.032+w,min(distance.x,distance.y));
        let span=1.-smoothstep(.0,.052,min(distance.x,distance.y));
        let edge=1.-smoothstep(.022,.098+w,abs(d));
        let grate=.45+.55*cos(77.*u.x-.7*u.y);
        let stripe=1.-smoothstep(.0,.034+1.6*w,abs(distance.x-.16));
        let cells=vec3f(.0093,.0214,.0571)*(.61+.23*grate+.61*seed+.13*stripe);
        let zinc=(.17+.54*seed)*(.3+s2(sat(1.-abs(u.y+.713)*.418)));
        let strip=.2+exp(-s2((u.y-.41)*.731));
        glow+=veil*(cells+vec3f(.052,.101,.177)*bar*.029/w*zinc+vec3f(.016,.017,.021)*span);
        glow+=vec3f(.317,.218,.14)*edge*min(1.,.067/w)*strip;
    }
    if(v.x>.261){
        let t=(3.47-p.x)/v.x;
        let hit=p+t*v;
        let p2=mat2x2f(.949,-.315,.315,.949)*hit.zy;
        let d=max(abs(p2.x-.47)-1.33,abs(p2.y+.779)-3.171);
        let width=clamp(t*pixelWidth,.019,.212);
        let maskK=1.-smoothstep(-width,width,d);
        let ribs=1.-smoothstep(.0,.063+width,abs(fract(p2.y*.81)-.5));
        let body=vec3f(.107,.137,.177)*(.477+.38*cos(p2.x*2.33))*(1.-ribs*.57);
        let trimWidth=abs(abs(p2.x-.47)-1.27);
        let trim=1.-smoothstep(.021,.036+width,trimWidth);
        let slot=abs(abs(p2.x-.47)-.963);
        let sash=1.-smoothstep(.081,.102+width,slot);
        glow+=maskK*(body+vec3f(.801,.621,.317)*trim+vec3f(.117,.18,.27)*sash);
        let line=abs(p2.x-2.37);
        let lattice=abs(p2.x-2.37-.215*(abs(fract(p2.y*.517)-.5)*4.-1.));
        let rim=1.-smoothstep(.031,.063+width,min(lattice,abs(line-.219)));
        let hardware=.31+.327*s2(cos(p2.y*7.1))+.71*exp(-s2(p2.y-.37));
        glow+=vec3f(.12,.17,.23)*rim*min(1.,.07/width)*hardware;
        glow+=vec3f(.534,.297,.173)*exp(-s2((p2.y+.11)/.137)-s2((p2.x-2.59)/.093));
    }
    if(v.y>.415){
        let t=(4.61-p.y)/v.y;
        let hit=p+t*v;
        let w=clamp(t*pixelWidth,.018,.119);
        let a=hit.z+.17*hit.x;
        let g=abs(a-2.577);
        let b=abs(a-2.577-.411*(abs(fract(hit.x*.87)-.5)*4.-1.));
        let thin=1.-smoothstep(.011,.029+w,b);
        let rib=1.-smoothstep(.029,.059+w,abs(g-.419));
        glow+=vec3f(.167,.121,.064)*(thin*.477+rib*.697)*min(1.,.057/w);
        let cell=length(vec2f(abs(fract(hit.x*.4)-.5)*2.5,g-.327));
        glow+=vec3f(.749,.514,.237)*exp(-s2(cell/(.073+w)));
    }
    return glow;
}
// Reflect radiance from the very same spherical Earth, in the same east-up-south
// frame as the model. There is no screen image on the visor.
fn sunshadeGlass(ray:vec3f,hit:vec3f,G:vec3f,base:vec4f,rand:f32)->vec3f{
    let n=normalize(2.*G-1.+(base.rgb*128.-.5)*(2./255.));
    let r=reflect(ray,n);
    let facing=sat(-dot(ray,n));
    let scuff=clamp((base.w-.61)/.28,.0,1.);
    let scene=terraSight(hit,r,rand);
    // Blue multilayer glass with a protective gold coating at grazing angles.
    let fres=.88+.093*p5(1.-facing);
    let edge=smoothstep(.047,.544,1.-facing);
    let colour=mix(vec3f(.927,1.016,1.071),vec3f(1.29,.733,.283),edge);
    let film=.54+.46*cos(vec3f(11.13,13.41,16.817)*facing+vec3f(1.13,.77,.31));
    let coat=vec3f(.00177,.00314,.00833)+.003*film;
    let frame=transpose(mat3x3f(c.aux[0].xyz,c.aux[1].xyz,c.aux[2].xyz));
    let t=frame*r;
    let angular=clamp((1.+10.*length(c.eye.xyz-hit))/c.lens.x,.00171,.0711);
    let structure=evaWing(frame*hit,t,angular);
    let rel=frame*n;
    let z=length(r-c.sun.xyz);
    let delta=r-c.sun.xyz;
    let angle=atan2(dot(delta,c.aux[0].xyz),dot(delta,c.aux[1].xyz));
    let flare=pow(abs(cos(5.*angle+.137)),53.)*exp(-z*22.);
    let glint=exp(-z*6.37)*.062+.328*exp(-z*18.)+2.117*exp(-z*73.)+.139*flare;
    let glintCol=vec3f(1.0,.746,.412)*glint*(.94+.767*scuff);
    let edgeTint=vec3f(.977,.511,.123)*(edge*.049+.223*pow(1.-facing,3.));
    let aureole=.003+.016*scuff;
    let rim=vec3f(1.11,.714,.37)*(.007*edge+scuff*.024);
    let shade=smoothstep(.691,.843,base.w);
    let floor=mix(coat,rim+vec3f(.003,.008,.017),edge);
    let gradient=.39+.61*smoothstep(-.47,.37,rel.y);
    let pull=smoothstep(.319,1.177,c.aux[3].y);
    let reflecting=fres*(scene*(1.+.367*pull)+.357*structure);
    return (colour*reflecting+glintCol+floor+gradient*edgeTint*(.81+.47*film)+
        vec3f(.41,.613,.937)*aureole*.54)*mix(1.,.46,shade);
}
// BODY
 if(c.fx.w==328. && c.aux[0].w==481. && d<.99999995){
    let glassG=textureLoad(normalsTex,xy,0);
    if(abs(glassG.w-7./255.)<.00097){
        let pane=textureLoad(directTex,xy,0);
        if(pane.w>=.603){
            col=sunshadeGlass(terraRay(uv),pos,glassG.xyz,pane,rand);
        }
    }
 }
