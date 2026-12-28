"""Corneal photography. The sculpt, lids, brow and lashes share one head.

A single unit is the radius of the eye, 12 mm. The origin is at the
centre of the left globe. The subject looks down positive Z, Y points
upwards and the bridge of the nose is at X=-2.742. A parent transform
can put this same face inside a helmet or in the window of the ship.
"""
from form import *
from scipy.interpolate import LinearNDInterpolator, PchipInterpolator
from stage import ASSETS as MESHES
OCULUS=MESHES/'mind-oculus.npz'
from mind_groom import locks
from mind_voice import ease2


RIGHT=-5.483845
RADIUS=.012
ACTIVATION=7627.


# Sampling the same upper and lower lid margins used to seat the globe
# gives the lashes their individual origins, curvature and natural angle.
XX=np.arange(-.8,1.101,.1)
UPPER=PchipInterpolator(XX,v([
    [-.087,.78],[.001,.83],[.084,.879],[.158,.963],[.215,1.014],
    [.256,1.059],[.283,1.073],[.292,1.075],[.297,1.069],[.298,1.049],
    [.289,1.025],[.273,1.01],[.247,.971],[.218,.916],[.186,.881],
    [.154,.808],[.099,.702],[.017,.535],[-.089,.327],[-.139,.264]]))
LOWER=PchipInterpolator(XX,v([
    [-.334,.721],[-.342,.761],[-.366,.806],[-.396,.855],[-.42,.887],
    [-.445,.905],[-.47,.918],[-.485,.923],[-.507,.915],[-.513,.907],
    [-.524,.889],[-.52,.850],[-.511,.818],[-.491,.783],[-.467,.72],
    [-.428,.64],[-.392,.563],[-.291,.367],[-.251,.276],[-.245,.185]]))


@lru_cache(1)
def visage():
    with np.load(OCULUS) as data:
        p=data["coordinates"].astype("f")/160000.
        faces=data["faces"]
    p=(p-v([.03288154,.0,.031822864]))/RADIUS
    x,y,z=p.T
    x=np.abs(x-RIGHT*.5)+RIGHT*.5
    u=UPPER(np.clip(x,-.8,1.1))
    l=LOWER(np.clip(x,-.8,1.1))
    d=np.minimum(np.abs(y-u[:,0]),np.abs(y-l[:,0]))
    d+=np.maximum(.0,-.8-x)+np.maximum(.0,x-1.09)+np.maximum(.0,-z)
    d=np.minimum(d,3.)
    # Ambient extinction around the orbital cavity, medial corner and brow.
    ao=(1.-.32*np.exp(-((y-.11)/1.07)**2-(x/1.26)**2)
        -.21*np.exp(-((x+.93)/.183)**2-((y+.14)/.26)**2))
    return Shape(p,faces,uv=np.stack([d,x],axis=1),ambient=ao)


@lru_cache(1)
def cornea():
    # A steeper transparent lens is tangent-smoothed into the sclera.
    a=tau*np.arange(213)[None,:]/213.
    phi=np.r_[np.linspace(.00001,.621,121),np.linspace(.638,pi-.001,63)][:,None]
    radial=np.sin(phi)
    x=radial*np.cos(a)
    y=-radial*np.sin(a)
    z=np.cos(phi)
    cap=.429+np.sqrt(np.maximum(.0,.66**2-radial**2))
    blend=ease2(.596,.383,phi)
    z=z+blend*np.maximum(.0,cap-z)
    return surface(x,y,z,closed=True)


@lru_cache(2)
def lashes(upper):
    rng=np.random.default_rng(5768+int(upper))
    n,m=(165,12) if upper else (89,10)
    u=np.linspace(.0,1.,m)[None,:]
    x0=np.sort(rng.uniform(-.731,.987,(n,1)),axis=0)
    y0,z0=np.moveaxis((UPPER if upper else LOWER)(x0),-1,0)
    y0+=(1. if upper else -1.)*rng.uniform(.016,.079,(n,1))
    # Sample the true front-facing lid at every root. Seat each fibre
    # inside the skin, where it also casts a short, soft contact shadow.
    p=visage().data[:,:3]
    x,y,z=p.T
    front=(x>-.82)&(x<1.09)&(y>-.74)&(y<.83)&(z>.181)
    edge=(UPPER if upper else LOWER)(np.clip(x,-.8,1.1))
    behind=y-edge[:,0]
    visible=front&(z>edge[:,1]-.173)&(np.abs(behind)<.246)
    pts=p[visible]
    depth=LinearNDInterpolator(pts[:,:2],pts[:,2])(x0,y0)
    z0=np.where(np.isfinite(depth),depth,z0)-rng.uniform(.013,.031,(n,1))
    thick=rng.uniform(.0024,.0051,(n,1))*(1. if upper else .716)
    taper=thick*(1.03-u**1.283)
    length=(.463 if upper else .263)*(.42+.58*np.exp(-((x0-.327)/.74)**2))
    length*=rng.uniform(.67,1.23,(n,1))
    angle=.719*x0+.146+rng.normal(.0,.226,(n,1))
    x=x0+length*np.sin(angle)*u
    if upper:
        y=y0+length*u*(rng.normal(-.19,.113,(n,1))+.426*u)
        z=z0+length*np.cos(angle)*u*(1.16-.17*u*u)
    else:
        y=y0+length*u*(rng.normal(-.487,.134,(n,1))+.136*u)
        z=z0+length*np.cos(angle)*u*(.93-.21*u)
    p=np.stack([x,y,z],axis=-1)
    return locks(p,unit(np.gradient(p,axis=1)),taper,rng.random(n))


@lru_cache(1)
def eyebrow():
    rng=np.random.default_rng(19738)
    p=visage().data[:,:3]
    x,y,z=p.T
    pts=p[(y>.436)&(y<2.66)&(x>-2.41)&(x<3.12)&(z>-1.6)]
    depth=LinearNDInterpolator(pts[:,:2],pts[:,2])
    n,m=1624,10
    u=np.linspace(.0,1.,m)[None,:]
    x0=rng.uniform(-1.681,1.79,(n,1))
    s=(x0+1.681)/3.471
    thickness=.042+.127*np.sin(pi*(s+.116)*.897)
    offset=np.clip(rng.normal(.0,1.,(n,1)),-2.36,2.36)
    y0=1.228+.28*np.sin(pi*(s-.147))-.291*s*s+thickness*offset
    length=rng.uniform(.247,.747,(n,1))*(.673+.327*np.sin(s*pi))
    tilt=.926*np.exp(-((s+.031)/.221)**2)-.71*s*s-.169*offset+rng.normal(.0,.169,(n,1))
    x=x0+length*np.cos(tilt)*u
    y=y0+length*np.sin(tilt)*u+.097*np.sin(u*pi)*(.3+.441*offset)
    z=depth(x,y)-.047+.076*ease2(.0,.374,u)+rng.uniform(.013,.083,(n,1))*np.sin(u*2.7)
    width=rng.uniform(.0029,.0081,(n,1))*(1.03-u**1.6)
    p=np.stack([x,y,z],axis=-1)
    valid=np.all(np.isfinite(p),axis=(1,2))
    return locks(p[valid],unit(np.gradient(p[valid],axis=1)),width[valid],rng.random(n)[valid])


@lru_cache(1)
def vellus():
    """Short, irregular, mostly unpigmented hairs on the cheek and temple."""
    rng=np.random.default_rng(81483)
    sheet=visage()
    ids=sheet.indices
    p=sheet.data[:,:3]
    x,y,z=p.T
    valid=((x>-2.21)&(x<3.41)&(y>-2.343)&(y<2.61)&(z>-.84)
           &(sheet.data[:,6]>.143)&(sheet.data[:,5]>.419))
    facets=ids[valid[ids].all(axis=1)]
    a,b,d=p[facets].transpose((1,0,2))
    area=np.linalg.norm(np.cross(a-b,a-d),axis=1).astype(float)
    n,m=5317,5
    draws=rng.choice(len(facets),n,p=area/area.sum())
    abc=sheet.data[facets[draws]]
    point=np.einsum("nk,nkj->nj",rng.dirichlet([1.,1.,1.],n),abc)
    roots=point[:,:3]
    normal=unit(point[:,3:6])
    raw=unit(v([.31,-.843,.0])+rng.normal(.0,.413,(n,3)))
    tangent=unit(raw-normal*np.sum(raw*normal,axis=1,keepdims=True))
    t=np.linspace(.0,1.,m)[None,:]
    size=np.clip(rng.lognormal(-3.17,.476,(n,1)),.021,.151)
    lift=size*(t-.46*t*t)-.003
    strand=roots[:,None,:]+tangent[:,None,:]*(size*t)[:,:,None]+normal[:,None,:]*lift[:,:,None]
    width=rng.uniform(.00039,.00113,(n,1))*(1.021-t**1.61)
    return locks(strand,unit(np.gradient(strand,axis=1)),width,rng.random(n))


def glance(c):
    # A real tracking saccade, followed by two small damping corrections.
    u=c.aux[5,2] if c.aux[5,0]==ACTIVATION else 1.
    yaw=-.164*(1.-u)+.044*sin(2.42*pi*u)*(1.-u)
    pitch=.054+.036*(1.-u)-.031*sin(pi*u)
    return Y(yaw)@X(pitch)


def ocular(s,pose=I):
    """Build the complete upper face. c.aux[5,:3]=[7627, glow, gaze]."""
    with s.scope(pose):
        s.add(visage(),I,mat("a75b42",.0,.571,.0,.0,795))
        for eye in (0.,RIGHT):
            mount=T(eye,.0,.0)
            side=mount@S(1. if eye==0. else -1.,1.,1.)
            s.add(vellus(),side,mat('b58058',.016,.631,.0,.0,797,2.))
            for upper in (True,False):
                s.add(lashes(upper),side,mat("281a12",.03,.47,.0,.0,797))
            s.add(eyebrow(),side,mat("362113",.03,.521,.0,.0,797,1.))
            with s.scope(mount):
                with s.scope(glance):
                    s.add(cornea(),I,mat("d3c3b9",.0,.217,.0,.0,796))


def witness(c):
    """Ride the shift in his gaze until the iris fills the whole screen."""
    t=c.t
    u=np.clip((t-115.223)/(117.44-115.223),.0,1.)
    gaze=smooth(115.347,115.816,t)
    c.type=705.
    c.aux[5,:3]=[ACTIVATION,smooth(114.624,115.881,t),gaze]
    c.sky=(.009,.013,.024)
    c.horizon=(.015,.026,.057)
    c.interior=1.
    c.sun=(-.738,.427,.439)
    c.key=(1.87,1.183,.613)
    c.cloud=c.dust=c.sunSize=0.
    c.fog=(.004,.012,.024)
    c.density=.001
    c.ambient=.073
    c.probe=(0,.171,.094)
    c.env=.057
    c.shadow=(.0,.0,.517,5.67)
    c.exposure=.96
    c.contrast=1.041
    c.bloom=.971
    c.rays=.0
    c.lamp(0,(-3.24,2.61,3.98),(24.17,12.17,6.41),.961,.0)
    c.lamp(1,(3.86,.547,1.61),(2.73,9.87,17.41),.736,.0)
    c.lamp(2,(-.641,-2.13,3.61),(.671,2.516,4.031),.623,.0)
    # The cornea is slightly below eye level since the lid masks its top.
    c.shade(0,.248,(.0,.0,.913),2.71)
    c.shade(1,.217,(.0,.0,.913),2.31)
    distance=7.313*exp(-.593*u-3.811*u*u)
    delta=distance/7.313
    eye=v([distance*(.256*delta-.018),-.059-distance*.051*delta,1.089+distance])
    target=v([-.217*delta,-.059-.031*delta,1.087])
    c.camera(eye,target,mix(21.64,29.3,u),mix(-3.1,.0,u),
             aperture=min(.024,.0039*distance),focus=float(norm(eye-target)[0]),
             near=.003,far=64.)
