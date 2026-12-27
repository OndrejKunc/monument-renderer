// The atmospheric edge in a metal reflection sits in the same angular
// position as the limb below the EVA bay. The rough, broad outer plates
// integrate this field, while recessed ports retain the reflected edge.
fn keplerEnvironment(ray:vec3f,rough:f32)->vec3f {
    let down=select(vec3f(.00247,-.29903,.95424),vec3f(.0,-1.,.0),c.fx.w==328.);
    let horizon=dot(ray,down)-.7445;
    let blur=.0071+.141*s2(rough);
    let earth=smoothstep(-blur,blur,horizon);
    let edge=exp2(-s2(horizon/(blur+.0037)));
    let day=sat(dot(c.sun.xyz,ray));
    let hot=exp2((day-1.)/.047)*edge;
    let limb=vec3f(.047,.149,.521)*edge+hot*vec3f(1.13,.53,.17);
    let clouds=vec3f(.027,.059,.137)*earth*(.391+.771*day);
    return clouds+limb*.017/(blur+.007)+.137*microfacetSpec(ray,rough);
}
// Integrate a periodic mask over the sample footprint so the solar cell
// interconnects can shrink to less than a pixel without crawling.
fn keplerTrain(x:f32,d:f32)->f32{
    return floor(x+.5)*d+clamp(fract(x+.5)-.5+.5*d,.0,d);
}
fn keplerLine(x:f32,d:f32,f:f32)->f32{
    let reach=max(.00001,f);
    return (keplerTrain(x+.5*reach,d)-keplerTrain(x-.5*reach,d))/reach;
}
fn keplerCells(st:vec2f,f:vec2f)->vec4f{
    let face=abs(fract(st)-.5);
    let width=max(.0001,f.x+f.y);
    let facet=1.-smoothstep(.877-.43*width,.877+.43*width,face.x+face.y);
    let sx=keplerLine(st.x,.057,f.x);
    let sy=keplerLine(st.y,.073,f.y);
    let skin=facet*(1.-sx)*(1.-sy);
    let copper=keplerLine(st.x,.019,f.x)*sy;
    let silver=keplerLine(st.y,.016,f.y);
    let fingers=keplerLine(3.*st.x,.023,f.x*3.)*skin;
    let fine=keplerLine(21.*st.y,.019,f.y*21.)*skin;
    let tab=keplerLine(st.y,.153,f.y)*keplerLine(3.*st.x,.127,3.*f.x);
    return vec4f(skin,silver+.714*fingers+.261*fine,copper+tab,.0);
}
// Orthographic trace against the arm's shafts and pivot housings. The Sun
// subtends roughly 0.53 degrees. At 14 m the transition covers 13 cm.
// Only the fixed structures underneath the arm receive this moving shadow.
fn keplerPenumbra(p:vec3f,s:vec3f,a:vec3f,b:vec3f,r:f32)->f32{
    let edge=b-a;
    let flat=edge-dot(edge,s)*s;
    let u=sat(dot(p-a,flat)/max(1e-6,dot(flat,flat)));
    let delta=a+u*edge-p;
    let along=dot(s,delta);
    let offset=length(delta-s*along);
    let spread=.008+.00464*max(.0,along);
    let cover=smoothstep(r-spread,r+spread,offset);
    return select(1.,cover,along>.0);
}
fn keplerUmbra(p:vec3f,s:vec3f,phase:vec4f)->f32{
    // All three centres are fixed in the station's rest frame. The roll
    // profile comes from kepler_cradle. Assign the same hinge axis to the
    // elbow as the rigid transform in arm_roll(), leaving both pins fixed.
    let a=vec3f(3.9606822,-4.027383,-14.73415);
    let b=vec3f(.221,-1.537,-1.641);
    let d=vec3f(1.704,-.314,-7.317)-a;
    let axis=normalize(b-a);
    let q=radians(phase.x+phase.y*smoothstep(phase.z,phase.w,c.eye.w));
    let sn=sin(q);
    let cs=cos(q);
    let h=a+d*cs+cross(axis,d)*sn+axis*dot(axis,d)*(1.-cs);
    let linked=min(keplerPenumbra(p,s,a,h,.237),keplerPenumbra(p,s,h,b,.191));
    let shoulder=keplerPenumbra(p,s,a,a,.411);
    let elbow=keplerPenumbra(p,s,h,h,.357);
    let hand=keplerPenumbra(p,s,b,b,.271);
    return min(linked,min(shoulder,min(elbow,hand)));
}
// BODY
 if(tag==540.||tag==541.||tag==542.||tag==543.||tag==544.||tag==545.||tag==548.){
    let st=q.xy+vec2f(.491,-.607)*q.z;
    let level=tex(st*.271+vec2f(.023,.037));
    let scale=tex(st*2.174+.073*level.gb);
    let grainA=tex(st*vec2f(18.14,1.719));
    let grainB=tex(st*vec2f(.741,27.327));
    let roughen=vec3f(grainA.b-.5,scale.b-.5,grainB.g-.5);
    let farBay=smoothstep(.87,2.1,-q.z);
    let vis=smoothstep(.049,.911,ao);
    let lightShape=smoothstep(.057,.94,ao)*.713+.287*vis;
    var fieldSun=.0;
    if(farBay<1.){fieldSun=shadow(p,n,rand);}
    var solar=mix(min(fieldSun,vis+.079),lightShape,farBay);
    if(mo.w>.0 && q.z< -4. && q.x>.39){
        solar*=keplerUmbra(q,transpose(basis)*sun,mo);
    }
    let look=sat(dot(n,v));
    let grazing=p5(1.-look);
    let halfDir=normalize(v+sun+vec3f(.000001));
    var roomGain=.271;
    var wrapLight=.0;
    if(tag==540.){
        // Brushed skins, turned fasteners and dark reaction brackets.
        let brushed=prm.x>.5;
        let tiny=survey(q*.247,n,basis,5);
        let wire=vec3f(grainB.g,grainB.b,grainA.b)-.5;
        let scratch=textureSample(field,smoothRep,st*vec2f(.711,7.991)+.023*scale.gr);
        n=normalize(n+basis*(.051*wire+.019*(scratch.rgb-.5))+tiny.d*.097);
        r=clamp(r+.093*(scale.r-.5)+.047*(scratch.g-.5)+.071*tiny.g,.143,.771);
        a*=clamp(.981+.33*tiny.z+.089*wire.r,.641,1.13);
        let polish=select(.13,.41,brushed);
        let spec=exp2((sat(dot(n,halfDir))-1.)/.0261);
        radiance+=a*polish*spec*solar*m*(.691+.41*grainB.g);
        roomGain=select(.437,.641,brushed);
        wrapLight=.051;
    }
    if(tag==541.){
        // Aluminium-faced ceramic shields. Scale is in station metres.
        let raised=prm.x<1.5;
        let turn=tex(st*vec2f(1.71,.031));
        n=normalize(n+basis*(.021*roughen+.039*(level.rgb-.5)+.027*(turn.bgr-.5)));
        let edge=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
        let footprint=max(.0001,max(fwidth(uv.x),fwidth(uv.y)));
        let seam=1.-smoothstep(.0,.017+.191*footprint,edge);
        let fleck=tex(uv*vec2f(.307,.647)+.014*level.gb);
        let dirt=.047*(level.r-.5)+.133*(turn.r-.5)+.071*(fleck.r-.5);
        a*=.917+dirt-.171*seam;
        if(raised){
            let h=keplerLine(uv.x,.081,fwidth(uv.x));
            let studs=keplerLine(uv.y*8.,.081,fwidth(uv.y)*8.)*h;
            a*=1.-.41*studs;
        }
        r+=.057*(grainA.g-.5)+.091*(level.g-.5);
        wrapLight=.117;
    }
    if(tag==542.){
        // A seam can carry both gold and oxidised aluminium finishes.
        let metalRoll=tex(st*.937+.041*level.gb);
        let foil=tex(st*2.947+.073*scale.rg);
        let cut=1.-smoothstep(.017,.137,metalRoll.a);
        let gnarl=vec3f(level.b-.5,metalRoll.r-.5,metalRoll.g-.5);
        let creases=.397*(foil.brg-.5)+.531*(metalRoll.grb-.5)+.413*gnarl;
        n=normalize(n+basis*creases*(.671+.237*cut));
        let smoothView=sat(dot(n,v));
        let glint=exp2((sat(dot(n,halfDir))-1.)/.0221);
        let fold=.579+.57*metalRoll.b+.19*foil.r;
        a*=fold;
        r=clamp(.291+.141*gnarl.y+.114*creases.x,.151,.461);
        let tint=select(vec3f(.647,.791,.931),vec3f(1.071,.613,.217),prm.x>.5);
        radiance+=tint*solar*(.519*glint+.037*cut+.021)*fold;
        radiance+=a*(.063+.193*p5(1.-smoothView))*(.31+.69*solar);
        roomGain=.579;
    }
    if(tag==543.){
        // Blue gallium-arsenide cells. Slight differences in the clear
        // coat change hue with eye angle, but the mask is fixed to film.
        let pitch=uv*prm.xy;
        let f=fwidth(pitch);
        let alpha=1.-smoothstep(.417,1.174,max(f.x,f.y));
        let tile=keplerCells(pitch,f);
        let offset=(h2(floor(pitch)+vec2f(17.37,63.14))-.5)*alpha;
        let warp=tex(uv*vec2f(.167,.37));
        let tilt=vec3f(.017,.021,.011)*offset+.023*(warp.rgb-.5);
        n=normalize(n+basis*tilt);
        let mu=sat(dot(n,v));
        // Thin high-index cover glass. The optical path through the film
        // changes with incidence. Evaluate three visible wavelengths and
        // blend to the cell's mean colour before a conductor goes subpixel.
        let optical=sqrt(1.-(1.-mu*mu)/(1.47*1.47));
        let thickness=1.435+.021*offset+.009*(level.r-.5);
        let phase=.5+.5*cos((4.*PI*1.47*thickness*optical)/vec3f(.636,.547,.463));
        let oxide=vec3f(.011,.026,.097)+phase*vec3f(.047,.119,.313);
        let cover=oxide*(.939+.249*offset+.151*warp.r);
        let shell=mix(vec3f(.002,.006,.014),cover,tile.x);
        let bonds=keplerLine(pitch.x*.2,.023,f.x*.2)+keplerLine(pitch.y*.25,.019,f.y*.25);
        let busbar=keplerLine(uv.x-.5,.011,f.x/prm.x);
        a=mix(shell,vec3f(.741,.771,.791),sat(tile.y*.617));
        a=mix(a,vec3f(.743,.507,.249),sat(tile.z*.89+bonds*.431));
        r=.181+.027*offset+.081*(1.-tile.x);
        m=.551+.341*sat(tile.y+tile.z);
        roomGain=.211;
        let spectral=exp2(-s2((mu-.739)/.069));
        let grazingBand=vec3f(.119,.229,.39)*spectral;
        radiance+=tile.x*cover*(.09+.137*solar);
        radiance+=tile.x*grazingBand*.231*solar;
        radiance+=solar*(tile.y*vec3f(.139,.177,.211)+tile.z*vec3f(.419,.213,.093));
        radiance+=solar*(bonds*vec3f(.161,.143,.117)+busbar*vec3f(.271,.283,.297));
    }
    if(tag==544.){
        let t=tex(q.xy*.441+vec2f(.37,.13));
        n=normalize(n+basis*(t.rgb-.5)*.011);
        let hue=.5+.5*cos(vec3f(19.31,13.71,7.177)*look);
        let dye=mix(vec3f(.569,.691,1.113),vec3f(.79,1.07,1.21),hue);
        a*=dye*(.37+.191*grazing);
        radiance+=keplerEnvironment(reflect(-v,n),.091)*dye*(.241+.491*grazing);
        radiance+=vec3f(.006,.011,.021)*(.741+.247*t.r);
        roomGain=.047;
    }
    if(tag==545.){
        let wt=tex(st*2.791);
        let weave=textile(st*2.171,9);
        let strands=vec3f(weave.x,weave.y,.0);
        n=normalize(n+basis*(.147*strands+.073*(wt.rgb-.5)));
        a*=.861+.19*wt.r+.21*weave.z;
        r+=.087*weave.w;
        wrapLight=.119;
    }
    if(tag==548.){
        a*=.947+.139*scale.r;
        n=normalize(n+.027*basis*(grainA.rgb-.5));
        r+=.077*(grainB.b-.5);
    }
    let reflection=reflect(-v,n);
    let fres=mix(mix(vec3f(.043),a,m),vec3f(1.-r*.41),grazing);
    let shadeView=keplerEnvironment(reflection,r);
    let fill=levelProbe(n)*c.key.w+vec3f(.047,.081,.139);
    let cavity=.49+.51*ao;
    let diffuse=(fill*a*(1.-.617*m))*cavity;
    let indirect=roomGain*fres*shadeView*cavity;
    // Ease small, unresolved aluminium glints into the shoulder of the
    // film response with a single scale for all three colour channels.
    let rawSpec=brdf(v,sun,n,a,m,r)*c.key.rgb*solar;
    let high=max(rawSpec.r,max(rawSpec.g,rawSpec.b));
    let direct=rawSpec/(1.+(.031+.118*farBay)*max(.0,high-.819));
    // The local worklights only affect the rail and its support yokes.
    var taskLight=ZERO;
    if(farBay<1.){
        for(var i=0;i<4;i++){
            let lamp=c.lamps[2*i];
            let flux=c.lamps[2*i+1].rgb;
            let source=lamp.xyz-p;
            let norm2=max(.0001,dot(source,source));
            let L=source*inverseSqrt(norm2);
            let width=lamp.w*inverseSqrt(norm2+lamp.w*lamp.w);
            taskLight+=brdf(v,L,n,a,m,min(.973,r+.317*width))*flux/(norm2+s2(lamp.w));
        }
    }
    let bounce=wrapLight*a*(.73+.27*level.r)*(.24+.76*solar);
    let strength=mix(.881,.711,farBay);
    let net=(direct+diffuse+indirect+radiance+bounce+taskLight*(1.-farBay))*strength;
    return GBuffer(vec4f(min(vec3f(27.),net),m),vec4f(n*.5+.5,r));
 }
