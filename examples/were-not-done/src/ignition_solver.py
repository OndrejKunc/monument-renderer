"""Generate the time-resolved launch plume on a staggered sequence of GPU passes.

All lengths in metres. Only the entrained vapor, exhaust and surrounding
air are projected. Supersonic flame cores are separate analytic volumes.
The cache stores volume slices and sub-grid fields in a single GPU atlas.
"""
import os
from pathlib import Path
from hashlib import sha256
from time import perf_counter
from functools import lru_cache

import numpy as np
from space import CACHE, unit, v
from launch_path import climb, thrust, DECK, AIR_SHOT

START=146.3
DT=.081
SUB=5
STEPS=88
WARM_UP=23
SOLVES=10
SIDE=8192
SUN=unit(v((-.57,.201,-.797)))

SOURCE=r"""
// Launch trench. Quantities are in metres, seconds and local wind velocity.
// The supersonic gas and shock structure are integrated by the lens. This
// simulation resolves the subsonic mixture of steam, air and solid exhaust.
const NX=288;
const NY=128;
const NZ=144;
const DIM=vec3f(288.,128.,144.);
const STEP=.9375;
const DT=.0162;
const LO=vec3f(-121.875,-3.75,-71.25);
const WIND=vec3f(5.2,.0,-.44);
struct State {
    engine:vec4f, // clock, main bell Y, main throttle, booster throttle
    light:vec4f,  // unit direction to the sun, sample number
}
@group(0) @binding(0) var<uniform> c:State;
@group(0) @binding(1) var flow:texture_3d<f32>;
@group(0) @binding(2) var mass:texture_3d<f32>;
@group(0) @binding(3) var flowOut:texture_storage_3d<rgba16float,write>;
@group(0) @binding(4) var massOut:texture_storage_3d<rgba16float,write>;
@group(0) @binding(5) var linear:sampler;
@group(0) @binding(6) var turb:texture_3d<f32>;
@group(0) @binding(7) var cycle:sampler;
@group(0) @binding(8) var spinOut:texture_storage_3d<rgba16float,write>;
@group(0) @binding(9) var spin:texture_3d<f32>;
@group(0) @binding(10) var<storage,read> pressure:array<f32>;
@group(0) @binding(11) var<storage,read_write> nextP:array<f32>;
@group(0) @binding(12) var volume:texture_storage_2d<rgba8unorm,write>;

fn sat(x:f32)->f32 {return clamp(x,0.,1.);}
fn s2(x:f32)->f32 {return x*x;}
fn loc(id:vec3i)->vec3f {return LO+(vec3f(id)+.5)*STEP;}
fn uvw(p:vec3f)->vec3f {return (p-LO)/(DIM*STEP);}
fn film(p:vec3f)->vec4f {return textureSampleLevel(turb,cycle,p,0.)-.5;}
fn idx(id:vec3i)->i32 {return id.x+NX*(id.y+NY*id.z);}
fn safe(i:vec3i)->vec3i {return clamp(i,vec3i(0),vec3i(NX-1,NY-1,NZ-1));}
fn solid(p:vec3f)->bool {
    let a=abs(p.xz);
    let r=length(a);
    let plate=a.x<11. && a.y<10. && p.y>12.85 && p.y<14.76 && r>7.;
    let channel=a.x<31. && a.y>7. && a.y<8.9 && p.y<6.4;
    let tower=abs(p.x+4.)<5.7 && abs(p.z+13.)<4.86 && p.y>4. && p.y<84.;
    let dy=p.y-c.engine.y;
    let launcher=dy>.2 && ((dy<49.61 && r<2.64) || (dy<34.81 && length(a-3.144)<1.70));
    return p.y<.0 || plate || channel || tower || launcher;
}
struct Gas {
    wind:vec3f,
    rho:f32,
    tracers:vec3f, // residual heat, ash mass fraction, rapidly evaporating mist
    forced:f32,
}
fn source(g:Gas,amount:f32,velocity:vec3f,density:f32,tracers:vec3f)->Gas {
    let a=sat(amount);
    let quantity=max(g.rho,density*a);
    let dye=mix(g.tracers,tracers,max(a,(quantity-g.rho)/max(.001,quantity)));
    return Gas(mix(g.wind,velocity,a),quantity,dye,max(g.forced,a));
}
fn vent(g:Gas,p:vec3f,point:vec3f,axis:vec3f,flux:f32,speed:f32)->Gas {
    let v=p-point;
    let x=dot(v,axis);
    let cone=1.-smoothstep(.65,1.91+.117*max(0.,x),length(v-x*axis));
    let a=cone*smoothstep(-.4,.51,x)*(1.-smoothstep(2.6,5.08,x));
    return source(g,flux*a,axis*speed,1.08,vec3f(.0,.0,1.));
}
fn inject(g0:Gas,p:vec3f,t:f32)->Gas {
    var g=g0;
    let main=c.engine.z;
    let booster=c.engine.w;
    let fire=main*.34+booster*.66;
    let h=c.engine.y;
    let rise=h-14.75;
    let a=abs(p.xz);
    let radial=length(a);
    let sx=select(-1.,1.,p.x>=0.);
    let sz=select(-1.,1.,p.z>=0.);
    let now=t-146.;
    if(a.x<12. && a.y<9. && t<149.57){
        let gas=(1.-smoothstep(148.66,149.41,t));
        let axis=normalize(vec3f(-.83,-.359,.463));
        let axis2=normalize(vec3f(.942,-.131,.27));
        g=vent(g,p,vec3f(-2.72,57.43,-.11),axis,gas*(.91+.1*sin(t*16.1)),20.1);
        g=vent(g,p,vec3f(2.72,34.98,-.38),axis2,gas*(.89+.081*sin(t*19.77)),16.8);
        let wet=p;
        g=vent(g,wet,vec3f(5.46*sx,21.,3.13*sz),normalize(vec3f(.54*sx,-.71,.39*sz)),gas*.38,10.);
    }
    let grounded=1.-smoothstep(21.,147.,rise);
    if(p.y<17. && a.x<40. && a.y<13.){
        let r=film(p*.039+vec3f(sx*now*.63,now*.23,now*.161));
        let spray=1.-smoothstep(.36,1.72,length(vec2f(a.y-5.77,p.y-4.9)));
        if(p.y<3.41 && a.y>8.81 && a.x<31.4){
            let clock=now-.0067*a.x+.161*r.b;
            let loose=smoothstep(3.017,3.473,clock)*(1.-smoothstep(3.69,4.76,clock));
            let rim=1.-smoothstep(.34,1.28,length(vec2f((a.y-9.83)/1.34,(p.y-.71)/1.49)));
            let blast=vec3f(.316*p.x,3.29+1.71*r.r,sz*(12.67+4.*r.b))+r.rgb*9.39;
            g=source(g,rim*loose*.614,blast,.181,vec3f(.0,.719,.36));
        }
        let wet=spray*smoothstep(146.03,146.71,t)*(1.-smoothstep(149.88,151.32,t));
        let mist=vec3f(sx*5.,-4.17,-sz*7.84)+4.71*r.xyz;
        g=source(g,wet*.36*sat(8.-a.x*.23),mist,.48,vec3f(.0,.0,.91));
        let delay=now-.0111*a.x;
        let motor=smoothstep(.657,.992,delay);
        let thrust=smoothstep(2.867,3.051,delay);
        let drive=(.459*motor+.541*thrust)*grounded;
        let u=smoothstep(5.,33.,a.x);
        let lift=smoothstep(18.,36.,a.x);
        let wobble=sin(9.671*now+2.1*sx-.116*a.x)+.413*cos(22.8*now-1.42*sx-.296*a.x);
        let side=sin(14.55*now-1.08*sx-.164*a.x)+.625*cos(7.86*now+1.93*sx-.151*a.x);
        let nozzleY=2.91+lift*(3.28+1.16*wobble)+1.2*r.y;
        let radius=vec2f(2.01+u*1.32+thrust*1.36,1.42+thrust*3.23+u*1.72);
        let cone=length((p.yz-vec2f(nozzleY,r.z*2.05+side*lift*1.83))/radius);
        let taper=(1.-smoothstep(29.,36.,a.x))*(1.-smoothstep(.52,1.34,cone));
        let vel=vec3f(sx*(39.+39.*drive+8.*wobble),
                      3.71+lift*(25.8+20.1*thrust+13.41*wobble),p.z*.71+lift*9.74*side);
        let temp=(.97-.48*u)*(.373+.627*thrust);
        let chemistry=vec3f(temp,.09+.48*thrust,.0);
        let rush=vel+r.rgb*vec3f(35.,34.,32.);
        g=source(g,drive*taper*.932,rush,(.77+thrust*.91)*(.91+.71*r.w),chemistry);
        // Boiling at both outlets. Vaporisation continues after the first
        // flow front has moved past the steel deflector.
        let outlet=1.-smoothstep(.6,1.5,length(vec3f((a.x-30.)/5.8,(p.y-5.3)/3.83,p.z/5.83)));
        let eruption=vec3f(sx*(14.+24.*drive-8.3*side),
                          19.75+23.8*thrust+9.61*side,p.z*2.85+6.23*wobble)+r.zxy*46.;
        g=source(g,outlet*.79*drive,eruption,1.33+thrust*.97,vec3f(.12,.19+.29*thrust,.061));
        // At the lip of the concrete deflector the flow strikes ambient air
        // and rolls to both sides, lifting entrained droplets and ground dust.
        let apex=vec3f(a.x-33.8,p.y-4.1,p.z-.41*side);
        let rim=film(apex*.011+vec3f(.232*now,.033*now,sx*.23));
        let ground=1.-smoothstep(.41,1.34,length(apex/vec3f(5.1,4.0,6.8)+.53*rim.xyz));
        let steam=drive*(.246+.76*thrust);
        let burst=vec3f(sx*(33.+17.*rim.x+apex.x*2.9),9.2+1.9*apex.y+14.7*rim.b,apex.z*4.74);
        g=source(g,ground*steam*.72,burst+r.xyz*37.,1.61,vec3f(.281,.71,.0));
        let cream=vec3f(apex.x-1.6,p.y-8.2,abs(apex.z)-4.21);
        let cowl=1.-smoothstep(.31,1.5,length(cream/vec3f(4.21,4.86,3.8)+.76*rim.bgr));
        let ring=vec3f(sx*(17.+3.28*cream.y),28.-2.81*cream.z,sz*(14.+1.97*cream.y));
        g=source(g,cowl*steam*.67,ring+rim.rgb*38.+r.rgb*47.,1.59,vec3f(.15,.321,.0));
    }
    if(a.x<25. && a.y<25. && p.y<max(h,21.) && p.y>2. && fire>.01){
        let z=h-p.y;
        let q=film(vec3f(p.x,p.y+now*34.,p.z)*.035);
        let radius=.962+booster*3.1+.122*max(.0,z-2.5);
        let x=radial/max(1.,radius);
        let puff=film(vec3f(p.x,p.y+now*23.,p.z)*.0061+vec3f(.0,.13,.0));
        let shoulder=smoothstep(12.,56.,z)*(.42*puff.g+.063*sin(.39*z+9.3*now));
        let ring=abs(x-.89+.32*q.x+.15*sin(.59*z+7.4*now)+shoulder);
        let column=(1.-smoothstep(.11,.54,ring))*smoothstep(1.81,10.2,z);
        let taper=smoothstep(2.4,8.6,p.y);
        let fall=mix(-52.,-28.,smoothstep(12.,97.,z));
        let jet=vec3f(.64*p.x,fall,.64*p.z)+q.xyz*22.;
        let downstream=smoothstep(8.,39.,z);
        g=source(g,column*fire*taper,jet,
           (.014+.23*booster)*downstream*(.81+1.26*q.w),vec3f(1.-.77*downstream,.373,.0));
        let primary=film(p*.012+vec3f(-now*.281,now*.167,.0));
        let skirt=(1.-smoothstep(.54,1.53,length(vec2f((radial-7.22)/3.61+primary.g,(p.y-14.8)/3.21+primary.b))));
        // The skirt vents react only after the plume reaches the deflector.
        let escapeWave=smoothstep(2.909,3.124,now-.0096*radial);
        let escape=skirt*fire*grounded*(.027+.52*escapeWave+.46*smoothstep(2.8,17.1,rise))*(.81+.86*primary.r);
        let splash=vec3f(2.94*p.x,10.31,2.4*p.z)+q.zxy*33.+primary.xyz*28.;
        g=source(g,escape,splash,1.64,vec3f(.719,.47,.0));
        if(p.y<12.5 && booster>.0){
            let groundWave=smoothstep(2.929,3.166,now-.0153*radial);
            let blow=(1.-smoothstep(2.19,11.3,p.y))*groundWave*(.393+.607*smoothstep(7.,46.,rise));
            let broad=(1.-smoothstep(7.,19.,radial+primary.b*5.))*grounded;
            let burst=vec3f(1.89*p.x,5.44,1.313*p.z)+q.bgr*25.+primary.gbr*26.;
            g=source(g,blow*broad,burst,1.46,vec3f(.23,.66,.0));
        }
    }
    return g;
}

@compute @workgroup_size(8,4,4)
fn advect(@builtin(global_invocation_id) gid:vec3u){
    let id=vec3i(gid);
    let p=loc(id);
    if(solid(p)){
        textureStore(flowOut,id,vec4f(.0));
        textureStore(massOut,id,vec4f(.0));
        return;
    }
    let base=(vec3f(gid)+.5)/DIM;
    let prev=textureLoad(flow,id,0);
    let mid=textureSampleLevel(flow,linear,base-.5*prev.xyz*DT/(STEP*DIM),0.);
    let lane=base-mid.xyz*DT/(STEP*DIM);
    let a=textureSampleLevel(flow,linear,lane,0.);
    let b=textureSampleLevel(mass,linear,lane,0.);
    let back=textureSampleLevel(flow,linear,lane+a.xyz*DT/(STEP*DIM),0.);
    // Damp the MacCormack correction at large gradients to control overshoot.
    let first=prev-back;
    var u=a.xyz+clamp(.318*first.xyz,vec3f(-1.28),vec3f(1.28));
    var rho=max(.0,a.w+clamp(.363*first.w,-.63*a.w,.37*a.w));
    if(rho>.0009){
        let buoyant=clamp(rho,.0,1.1)*(12.7+27.5*b.r-16.6*b.b);
        let noise=film(p*.011+vec3f(-c.engine.x*.074,c.engine.x*.031,.16));
        let noiseB=film(p*.00381+vec3f(.071,-c.engine.x*.057,.01));
        let bulk=(1.-b.b)*smoothstep(.0,.13,rho);
        u+=DT*(vec3f(.0,buoyant,.0)+noise.rgb*(11.7+19.*bulk)+noiseB.rgb*39.*bulk);
    }
    let drag=.143+.0108*length(u);
    u=mix(u,WIND,DT*drag);
    rho*=exp(-DT*(.143+1.59*b.b));
    let tracer=b.rgb*vec3f(.979,.9994,.997);
    var g=Gas(u,rho,tracer,.0);
    if(abs(p.x)<41. && abs(p.z)<26.){g=inject(g,p,c.engine.x);}
    textureStore(flowOut,id,vec4f(g.wind,g.rho));
    textureStore(massOut,id,vec4f(g.tracers,g.forced));
}
const X=vec3i(1,0,0);
const Y=vec3i(0,1,0);
const Z=vec3i(0,0,1);

@compute @workgroup_size(8,4,4)
fn divergence(@builtin(global_invocation_id) gid:vec3u){
    let i=vec3i(gid);
    let dx=textureLoad(flow,safe(i+X),0).xyz-textureLoad(flow,safe(i-X),0).xyz;
    let dy=textureLoad(flow,safe(i+Y),0).xyz-textureLoad(flow,safe(i-Y),0).xyz;
    let dz=textureLoad(flow,safe(i+Z),0).xyz-textureLoad(flow,safe(i-Z),0).xyz;
    let omega=vec3f(dy.z-dz.y,dz.x-dx.z,dx.y-dy.x);
    textureStore(spinOut,i,.5*vec4f(omega,dx.x+dy.y+dz.z));
}
@compute @workgroup_size(8,4,4)
fn jacobi(@builtin(global_invocation_id) gid:vec3u){
    let i=vec3i(gid);
    let div=textureLoad(spin,i,0).w;
    let x=pressure[idx(safe(i-X))]+pressure[idx(safe(i+X))];
    let y=pressure[idx(safe(i-Y))]+pressure[idx(safe(i+Y))];
    let z=pressure[idx(safe(i-Z))]+pressure[idx(safe(i+Z))];
    nextP[idx(i)]=(x+y+z-div)*.16638;
}
fn magnitude(i:vec3i)->f32 {
    return length(textureLoad(spin,safe(i),0).xyz);
}
@compute @workgroup_size(8,4,4)
fn project(@builtin(global_invocation_id) gid:vec3u){
    let i=vec3i(gid);
    let p=loc(i);
    let a=textureLoad(flow,i,0);
    let dye=textureLoad(mass,i,0);
    let omega=textureLoad(spin,i,0).xyz;
    let root=idx(i);
    let grad=vec3f(pressure[idx(safe(i+X))]-pressure[idx(safe(i-X))],
                   pressure[idx(safe(i+Y))]-pressure[idx(safe(i-Y))],
                   pressure[idx(safe(i+Z))]-pressure[idx(safe(i-Z))]);
    let axis=vec3f(magnitude(i+X)-magnitude(i-X),magnitude(i+Y)-magnitude(i-Y),
                   magnitude(i+Z)-magnitude(i-Z));
    let strength=.313*smoothstep(.001,.12,a.w);
    let eddy=clamp(cross(axis,omega)*strength/max(.033,length(axis)),vec3f(-2.2),vec3f(2.2));
    var wind=a.xyz+(eddy-.50*grad)*(1.-.84*dye.w);
    if(p.y<1.38 && wind.y<0.){wind.y=.0;}
    let v=min(1.,89./max(1.,length(wind)))*wind;
    let rho=min(2.,a.w);
    let fluid=select(1.,0.,solid(p));
    textureStore(flowOut,i,vec4f(v,rho)*fluid);
    textureStore(massOut,i,dye*fluid);
}

// Smoke intensity and visibility are sampled at half the solver resolution.
// Each snapshot has 72 xy slices and 9 more for the 1/4 velocity field.
fn place(i:vec3i,frame:i32)->vec2i {
    let n=frame*81+i.z;
    return vec2i((n%56)*144,(n/56)*64)+i.xy;
}
fn density(p:vec3f)->f32 {
    let uv=uvw(p);
    if(any(uv<=vec3f(0.)) || any(uv>=vec3f(1.))){return 0.;}
    return textureSampleLevel(flow,linear,uv,0.).w;
}
fn zenith(p:vec3f,a:vec3f)->f32 {
    var optical=.0;
    var dt=.91;
    var t=.67;
    for(var i=0;i<8;i++){
        optical+=density(p+t*a)*dt;
        t+=dt;
        dt*=1.229;
    }
    return exp(-.421*optical);
}
@compute @workgroup_size(8,4,4)
fn snapshot(@builtin(global_invocation_id) gid:vec3u){
    let frame=i32(c.light.w);
    let id=vec3i(gid);
    let p=LO+(vec3f(gid)+.5)*(2.*STEP);
    let a=textureSampleLevel(flow,linear,uvw(p),0.);
    let b=textureSampleLevel(mass,linear,uvw(p),0.);
    let sun=normalize(c.light.xyz);
    var horizon=1.;
    var fire=.0;
    if(a.w>.00034){
        var shade=.0;
        var dt=.78;
        var t=.67;
        for(var j=0;j<17;j++){
            let q=p+sun*t;
            shade+=density(q)*dt;
            t+=dt;
            dt*=1.162;
        }
        let core=vec3f(.0,clamp(p.y+1.6,3.,c.engine.y-1.),.0);
        let outlet=vec3f(sign(p.x)*27.,4.,.0);
        let lamp=mix(core,outlet,smoothstep(14.,21.,abs(p.x))*(1.-smoothstep(13.,47.,p.y)));
        let r=distance(lamp,p);
        let dir=(lamp-p)/max(.001,r);
        let ds=min(3.2,r*.132);
        var thermal=.0;
        for(var j=0;j<7;j++){
            thermal+=density(p+dir*((f32(j)+.5)*ds))*ds;
        }
        horizon=exp(-.349*shade);
        let hot=b.x/(1.+.037*r);
        fire=sat(.72*hot+.91*exp(-.43*thermal));
    }
    let val=vec4f(sqrt(.5*max(.0,a.w)),horizon,fire,b.y);
    textureStore(volume,place(id,frame),val);
    if(all((gid&vec3u(1u))==vec3u(0u))){
        let i=id/2;
        let middle=LO+(vec3f(i)+.5)*(4.*STEP);
        var bound=.0;
        var wind=vec3f(.0);
        for(var j=0;j<8;j++){
            let step=vec3f(f32(j&1),f32((j>>1u)&1),f32((j>>2u)&1))*2.-1.;
            let q=textureSampleLevel(flow,linear,uvw(middle+STEP*step),0.);
            bound=max(bound,q.w);
            wind+=q.xyz;
        }
        let sub=i.z%4;
        let idx=vec3i(i.xy+vec2i(72*(sub%2),32*(sub/2)),72+i.z/4);
        // A soft irradiance term. Zero means no smoke. Values in the
        // remaining range encode the occlusion of the upper hemisphere.
        var indirect=.0;
        if(bound>.00001){
            let diffuse=.32*zenith(middle,vec3f(.0,1.,.0))
                     +.17*(zenith(middle,vec3f(.837,.536,.0))
                          +zenith(middle,vec3f(-.837,.536,.0))
                          +zenith(middle,vec3f(.0,.536,.837))
                          +zenith(middle,vec3f(.0,.536,-.837)));
            indirect=.04+.96*(1.-diffuse);
        }
        textureStore(volume,place(idx,frame),vec4f(.5+wind*(1./1536.),indirect));
    }
}
"""

def _state(slot, step, sun):
    actual=START+DT*(slot-1.+(step+1)/SUB)
    # The low-orbit epoch immediately after the final stored frame has a
    # different local origin. Clamp only these last few milliseconds.
    t=min(AIR_SHOT-.0001,actual)
    return np.array([t,DECK+climb(t),*thrust(t),*sun,slot],dtype='f')

def filename(sun=SUN):
    data=b''.join(_state(i,j,sun).tobytes() for i in range(-WARM_UP,STEPS) for j in range(SUB))
    code=Path(__file__).read_bytes()+data
    return CACHE/('ignition-air-'+sha256(code).hexdigest()[:14]+'.npy')

def _gpu():
    os.environ.setdefault('WGPU_BACKEND_TYPE','Vulkan')
    import wgpu as g
    adapter=g.gpu.request_adapter_sync(power_preference='high-performance')
    return g,adapter.request_device_sync()

def _mixing_cells(image):
    """Periodic erosion field packed after the final flow snapshot.

    Several scales of intersecting lobes restore density variation that
    falls below the finite volume grid. A smooth random curl field bends
    their boundaries before advection by the simulated air velocity.
    """
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import cKDTree
    rng=np.random.default_rng(202612)
    n=60
    axis=(np.arange(n)+.5)/n
    z,y,x=np.meshgrid(axis,axis,axis,indexing='ij')
    xyz=np.stack([x,y,z],axis=-1)
    def low():
        return gaussian_filter(rng.standard_normal((n,n,n)),2.3,mode='wrap')
    def slope(a,i):
        return np.roll(a,-1,i)-np.roll(a,1,i)
    u,vv,w=low(),low(),low()
    curl=np.stack([slope(w,1)-slope(vv,0),
                   slope(u,0)-slope(w,2),
                   slope(vv,2)-slope(u,1)],axis=-1)
    sites=(xyz+curl*(.0069/curl.std())).reshape(-1,3)%1.
    channels=[]
    for freq in (6,11,17,21):
        seeds=rng.random((freq**3,3))
        sizes=rng.uniform(.78,1.31,len(seeds))
        dist,idx=cKDTree(seeds,boxsize=1.).query(sites,k=4)
        scale=dist*freq/sizes[idx]
        inside=.058*np.log(np.exp(-scale/.058).sum(axis=1))
        inside=.5+.192*(inside-inside.mean())/inside.std()
        channels.append(inside.reshape(n,n,n))
    cube=(255*np.clip(np.stack(channels,-1),0.,1.)+.5).astype('u1')
    cube=np.pad(cube,((0,0),(2,2),(2,2),(0,0)),mode='wrap')
    for sl in range(n):
        tile=STEPS*81+sl//2
        tx=(tile%56)*144+(sl%2)*64
        ty=(tile//56)*64
        image[ty:ty+64,tx:tx+64]=cube[sl]

def _simulate(sun=SUN, verbose=True):
    """Run the flow solver on the same graphics backend as the lens."""
    import vapour
    start=perf_counter()
    g,d=_gpu()
    module=d.create_shader_module(code=SOURCE)
    rt=g.TextureUsage
    bu=g.BufferUsage
    grid=(288,128,144)
    def tex():
        return d.create_texture(size=grid,format='rgba16float',dimension='3d',
                   usage=rt.TEXTURE_BINDING|rt.STORAGE_BINDING).create_view()
    def press():
        return d.create_buffer(size=4*int(np.prod(grid)),usage=bu.STORAGE)
    folder=tex(),tex()
    advected=tex(),tex()
    curl=tex()
    pressure=press(),press()
    volume=d.create_texture(size=(SIDE,SIDE,1),format='rgba8unorm',
                            usage=rt.STORAGE_BINDING|rt.COPY_SRC)
    params=[d.create_buffer(size=32,usage=bu.UNIFORM|bu.COPY_DST) for _ in range(SUB)]
    filtr=d.create_sampler(min_filter='linear',mag_filter='linear')
    repeat=d.create_sampler(min_filter='linear',mag_filter='linear',address_mode_u='repeat',
                         address_mode_v='repeat',address_mode_w='repeat')
    noise=vapour.thermal()
    depth,height,width=noise.shape[:3]
    turbulence=d.create_texture(size=(width,height,depth),format='rgba8unorm',dimension='3d',
                              usage=rt.TEXTURE_BINDING|rt.COPY_DST)
    d.queue.write_texture(dict(texture=turbulence),noise,dict(bytes_per_row=width*4,rows_per_image=height),
                          (width,height,depth))
    resources={0:params[-1],1:folder[0],2:folder[1],3:advected[0],4:advected[1],
               5:filtr,6:turbulence.create_view(),7:repeat,8:curl,9:curl,10:pressure[0],
               11:pressure[1],12:volume.create_view()}
    def pipeline(name, bindings, overrides=None, half=False):
        stage=d.create_compute_pipeline(label=name,layout='auto',compute=dict(module=module,entry_point=name))
        layout=stage.get_bind_group_layout(0)
        groups=[]
        for chosen in overrides or [{}]:
            raw={**resources,**chosen}
            entries=[]
            for key in bindings:
                obj=raw[key]
                if key in (0,10,11):obj=dict(buffer=obj)
                entries.append(dict(binding=key,resource=obj))
            groups.append(d.create_bind_group(layout=layout,entries=entries))
        dispatch=(18,16,18) if half else (36,32,36)
        def run(p,k=0):
            p.set_pipeline(stage)
            p.set_bind_group(0,groups[k])
            p.dispatch_workgroups(*dispatch)
        return run
    advection=pipeline('advect',range(8),[{0:u} for u in params])
    divergence=pipeline('divergence',[1,8],[{1:advected[0]}])
    jacobi=pipeline('jacobi',[9,10,11],[{}, {10:pressure[1],11:pressure[0]}])
    projection=pipeline('project',[0,1,2,3,4,9,10],[
        {0:u,1:advected[0],2:advected[1],3:folder[0],4:folder[1],10:pressure[SOLVES%2]}
        for u in params])
    snapshot=pipeline('snapshot',[0,1,2,5,12],half=True)
    for slot in range(-WARM_UP,STEPS):
        enc=d.create_command_encoder()
        task=enc.begin_compute_pass()
        for k,u in enumerate(params):
            d.queue.write_buffer(u,0,_state(slot,k,sun))
            advection(task,k)
            divergence(task)
            for i in range(SOLVES):jacobi(task,i%2)
            projection(task,k)
        if slot>=0:snapshot(task)
        task.end()
        d.queue.submit([enc.finish()])
        if slot%3==0:
            d.queue.on_submitted_work_done_sync()
            if verbose and slot%12==0:
                print(f'Flow at {START+DT*slot:.2f} s, elapsed {perf_counter()-start:.1f} s',flush=True)
    result=d.queue.read_texture(dict(texture=volume),dict(bytes_per_row=SIDE*4,rows_per_image=SIDE),
                               (SIDE,SIDE,1))
    output=np.frombuffer(result,'u1').reshape(SIDE,SIDE,4).copy()
    d.destroy()
    _mixing_cells(output)
    if verbose:print(f'Ignition simulation in {perf_counter()-start:.1f} s',flush=True)
    return output

@lru_cache(maxsize=2)
def atmosphere(sun=tuple(SUN)):
    path=filename(sun)
    if not path.exists():
        part=path.with_suffix(f'.{os.getpid()}.npy')
        try:
            np.save(part,_simulate(sun))
            if not path.exists():part.replace(path)
        finally:
            part.unlink(missing_ok=True)
    data=np.load(path,mmap_mode='r',allow_pickle=False)
    if data.shape!=(SIDE,SIDE,4) or data.dtype!='u1':
        raise ValueError(f'Unexpected launch volume in {path}')
    return data

if __name__=='__main__':
    data=atmosphere()
    print(filename(),data.shape)
