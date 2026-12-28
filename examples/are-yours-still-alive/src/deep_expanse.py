"""One galactic disc on two scales.

The return of the chorus retraces the seven lights on the astronomer's
manuscript, at the scale of galaxy clusters. All satellites are already
present on the first frame of the move. Only perspective brings the six
far-flung systems into alignment on the last beat.
"""
from functools import lru_cache
from math import sin,cos,pi,tau,exp,log,sqrt,tan
import numpy as np
from monument.space import axes,unit,v,rad,smooth
from voyage_milkyway import atlas
from monument.cache import texture
from stage import CACHE

# The shoulders, sword belt neighbours and feet in the plate's coordinates.
# The galaxy at the origin occupies the middle star.
TICKS=((-144,174,-9.6,2.1),(106,138,-2.61,1.52),(-29,-12,4.7,1.11),
       (37,14,-3.9,1.263),(-96,-167,1.76,1.49),(142,-203,-3.26,1.937))
LAST=51.93
ANGLE=37.11
TILT=.549
BEARING=.511
ROLL=-6.17


def relative(t,p):
    return v([sin(t)*cos(p),sin(p),cos(t)*cos(p)])


@lru_cache(1)
def satellites():
    side,up,back=axes(relative(BEARING,TILT),ROLL*rad)
    leads=[]
    for x,y,z,r in TICKS:
        scale=(LAST-z)*tan(ANGLE*rad/2.)/.302
        loc=side*((x-6)*scale*.001)+up*(y*scale*.001)+back*z
        leads.append([*loc,r])
    return np.array(leads,'f')


def unroll():
    # The original old and newborn stellar populations share a coordinate
    # frame with this dust calculation. Sharpen the occluding lanes on
    # the leading side of each arm and break them into rippling fragments.
    import cv2
    from voyage_milkyway import turbulence,warp
    cv2.setNumThreads(1)
    rng=np.random.default_rng(7633)
    a=atlas()
    b=a.copy()
    n=a.shape[0]
    q=(np.arange(n,dtype='f')+.5)*(2./n)-1.
    r=np.hypot(q,q[:,None])
    twine=warp(turbulence(rng,51,7,.791),r)
    gum=warp(turbulence(rng,111,6,.862),r)
    low=warp(turbulence(rng,18,7,.71),r)
    density=np.clip(a[:,:,2].astype('f')/255.,0.,1.)
    # In the material the channels are square-root encoded. Keep a little
    # diffuse emission even behind thick columns of cold, clumped matter.
    inner=np.exp(-((r-.247)/.116)**2)
    layer=density*(1.15+.117*gum+.287*twine+.121*low)
    lane=np.clip((.19+.167*low+.17*twine+.079*gum),0.,1.)
    layer+=.67*lane*inner
    b[:,:,2]=np.clip(255.*layer+.5,0,255).astype('u1')
    b[:,:,1]=np.clip(a[:,:,1]*(1.14+.217*twine+.111*gum),0,255).astype('u1')
    b[:,:,3]=np.clip(a[:,:,3]*(.81+.177*low+.354*gum),0,255).astype('u1')
    return b


@lru_cache(1)
def galaxy():
    return texture(CACHE/'galactic-rifts-01.npy',(4096,4096,4),unroll)


def arch(rng,a,b,variance,n):
    # A thin branching bridge in three dimensions. Luminous associations
    # collect near its ends. There is no line drawn between them.
    f=rng.random((n,1))
    orbit=(b-a)
    u=unit(np.cross(orbit,v([0.,1.,.0])))
    v2=unit(np.cross(orbit,u))
    span=float(np.linalg.norm(orbit))
    lobe=4.*f*(1.-f)
    p=a+f*orbit
    p+=span*lobe*(u*(.043+.021*np.sin(17.*f))-.026*v2*np.cos(5.3*f))
    sigma=variance*(.19+1.26*rng.random((n,1))**2)*(.749+.423*lobe)
    p+=rng.normal(size=(n,3))*sigma
    return p


def crane(k):
    first=1244.
    d=first*exp(log(LAST*1000./first)*k)
    az=BEARING+1.317*(1.-k)**2
    el=.018+(TILT-.018)*smooth(.08,.897,k)
    return d*relative(az,el),d


def local_group(s,starlets):
    rng=np.random.default_rng(78101)
    # Remove only near misses that would sweep a single large unresolved
    # galaxy across the lens. The exclusion follows the entire camera
    # trajectory, so no particle can pop off midway through the move.
    from scipy.spatial import cKDTree
    path=cKDTree([crane(k)[0]*.001 for k in np.linspace(0,1,451)])
    def light(p,r,l,th):
        radius=np.linalg.norm(p,axis=1)
        p=p[(radius>1.17)&(path.query(p)[0]>.117*r)]
        starlets(s,rng,p*1000.,r*.521,l*.367,th)

    # The obscured central band and the remoter cloud each have their
    # own stellar luminosity function. Each group is many parsecs deep.
    for scale,n,fl in [(1.74,7203,.467),(5.37,11691,.491),
                       (14.76,32571,.393),(31.1,73763,.241)]:
        p=rng.normal(size=(n,3))*scale
        light(p,scale*.97,fl,.513)
    systems=[np.zeros(3)]
    for i,(*p,r) in enumerate(satellites()):
        systems.append(v(p))
        colour=.071 if i==0 else .704
        for n,sigma,flux in [(3303,.483,.447),(5911,1.137,.21)]:
            pos=rng.normal(size=(n,3))*sigma*r+v(p)
            light(pos,14.,flux*.64,colour)
    # This is deliberately incomplete, so the negative space still
    # reads as a sky. The heavy concentration sits behind the figures.
    for a,b in [(1,3),(3,0),(0,4),(2,4),(3,5),(4,6),(5,6)]:
        light(arch(rng,systems[a],systems[b],.444,2731),17.1,.37,.64)
    positions=[]
    for j in range(63):
        pos=rng.normal(size=3)*v([29.,19.,23.])+v([.0,.0,-16.2])
        positions.append(pos)
        n=rng.integers(239,1107)
        p=rng.normal(size=(n,3))*rng.uniform(.37,1.763)+pos
        light(p,29.,.294,.711 if j%2 else .21)
    # Background knots are correlated rather than sprayed uniformly.
    other=np.array(positions)
    for i,pos in enumerate(other):
        indices=np.argsort(np.linalg.norm(other-pos,axis=1))[1:3]
        for j in indices:
            if j<i:continue
            light(arch(rng,pos,other[j],.619,712),29.,.298,.611)
    return s
