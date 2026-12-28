"""Interstellar tracks. Star positions, the Milky Way and points of light.

The galactic density plate is the one developed for Star to Star. To see it
from inside, we give it a height, a population and a participating medium.
"""
from functools import lru_cache
from math import sin,cos,pi,tau,exp,log,sqrt
import numpy as np
from monument.space import Frame as Camera, v, unit, mix, ease, smooth, S, X, T, Y, Z, I
from monument.geometry import Scene, mat, lit, ball, rim, cube, wheel
from monument.particles import spray
import deep_expanse as far

SHUTTER={'transit':.72,'orion':.47,'approach':.47,'river':.48,'island':.48,'lights':.456,'archipelago':.456}

def space(c):
    c.sun=(-.61,.381,.71)
    c.key=(2.51,2.77,3.98)
    c.sky=(.00147,.00377,.00837)
    c.horizon=(.013,.023,.047)
    c.fog=(.007,.019,.037)
    c.density=.0
    c.stars=.71
    c.bloom=.91
    c.exposure=1.
    c.contrast=1.074
    c.lens_grade=.171
    c.vignette=.922
    c.grit=.511
    c.shadow=(0,0,0,8.)

def seeds(scene,pos,r,color):
    n=len(pos)
    q=spray(scene,n,at=-.01,spread=(0,0,0),vel=(0,0,0),variation=(0,0,0),mode=1,
            life=35000.,seed=13311+n)
    q[:,:3]=pos
    q[:,8:11]=color
    q[:,11]=r

def starlets(scene,rng,pos,radii,strength,coldness=.5):
    n=len(pos)
    magnitude=rng.random(n)**7
    radii=radii*(.371+.91*magnitude)
    hue=np.clip(rng.normal(coldness,.381,n),0,1)
    color=mix(v([1.,.559,.221]),v([.397,.681,1.]),hue[:,None])
    color=(color+.23)*(.313+2.67*magnitude[:,None])*strength
    seeds(scene,pos,radii,color)

def void():
    s=Scene()
    s.add(cube(0),T(y=1693.)@S(.003),mat('000000'))
    return s

def stream():
    from deep_matter import nursery as gas
    s=void()
    s.atlas=gas()
    rng=np.random.default_rng(952)
    n=29610
    p=rng.uniform([-9.,-6.,-7.],[9.,6.,22.],(n,3))
    clear=np.linalg.norm(p[:,:2],axis=1)>1.71
    starlets(s,rng,p[clear],.0061,.617,.714)
    p=rng.uniform([-53.,-27.,-91.],[53.,27.,-8.],(33097,3))
    starlets(s,rng,p,.036,.741,.671)
    # This nearer stellar layer is swept past at greater velocity. The
    # individual trails are projected using the actual world velocities.
    n=46370
    q=spray(s,n,at=9.29,pos=(0,0,-98.),spread=(24,18,123),vel=(0,0,66.),
            variation=(.0,.0,7.),color=(1.847,3.271,5.63),r=.011,life=100.,mode=1,seed=171)
    q[:,:2]*=1.+rng.random((n,1))
    q[np.linalg.norm(q[:,:2],axis=1)<1.17,8:11]=0.
    q[:,11]=np.minimum(.014,q[:,11])
    return s

def transit(c):
    u=c.u
    k=.193*u+.807*ease(u)
    space(c)
    c.type=301.
    c.camera((.21*sin(k*pi),-.197*sin(u*tau),22.91-27.48*k),
             (.0,.0,-43.),48.11+24.47*sin(k*pi)+18.*c.tall,-11.+24.*k,
             near=.23,far=277.)
    c.aux[0]=[0.,0.,-27.,.217]
    c.aux[1]=[.23,.48,1.31,.391]
    c.aux[2]=[.91,.37,.11,.73]
    c.aux[3]=[.0,.0,-27.,21.]
    c.bloom=1.061
    c.exposure=1.01-.49*smooth(.73,.987,u)
    c.stars=.817

def nursery():
    from deep_matter import nursery as gas
    s=void()
    s.atlas=gas()
    rng=np.random.default_rng(4137)
    # Pinpricks inside associations, not part of the distant sky. Move the
    # camera through them, with a clear channel by the Trapezium.
    for index,(radius,n,centre,flux) in enumerate((
        (.68,32721,(.0,.019,-.62),.737),(.207,12169,(.021,-.08,-.42),.59),
        (.057,7196,(.019,-.093,-.438),.23),(.017,2813,(.023,-.082,-.481),.34))):
        x=rng.normal(size=(n,3))*v([1.37,.91,1.14])
        x[:,1]+=.27*x[:,0]
        p=x*radius+v(centre)
        p=p[(p[:,2]<.341)&(np.linalg.norm(p-v([.021,-.086,-.27]),axis=1)>.081)]
        r=(.00081,.000374,.000147,.000058)[index]
        starlets(s,rng,p,r,flux,.747)
    return s

def passage(c):
    k=(c.t*60.-2190.)/303.
    space(c)
    c.type=302.
    drift=sin(pi*k)*sin(pi*k)
    dive=smooth(.372,1.092,k)
    a=smooth(.06,.915,k)
    eye=(-.117*drift+.024*a,.021+.046*drift-.107*a,1.547-.15*k-1.73*dive)
    aim=(.041*drift+.014*a,-.007-.081*a,-.48*a)
    c.camera(eye,aim,22.09+13.81*smooth(.414,.956,k)+14*c.tall,
             -3.27*k-11.84*dive,near=.008,far=21.)
    c.aux[0]=[.024,-.089,-.439,k]
    c.aux[1]=[.79,.31,.16,1.13]
    c.stars=.969
    c.exposure=1.097-.416*dive
    c.bloom=.841
    c.grit=.418
    c.contrast=1.094

orion=approach=passage

def spiral(edge_on=False):
    rng=np.random.default_rng(39173)
    s=Scene()
    s.atlas=far.galaxy()
    s.add(ball(24,16),S(.23),lit('ffe4ac',5.81))
    for pop,n in enumerate([129361,202393]):
        layer=s.atlas[::3,::3,pop].astype('f')**2
        q=np.cumsum(layer,dtype=np.float64)
        ids=np.searchsorted(q,rng.random(n)*q[-1])
        edge=layer.shape[0]
        xz=(np.column_stack([ids%edge,ids//edge])+rng.random((n,2)))*(2./edge)-1.
        y=rng.normal(0,.019 if not pop else .0067,n)
        p=np.column_stack([xz[:,0],y,xz[:,1]])*1000.
        p=p[(np.abs(p[:,0])>3.)|(np.abs(p[:,1])>4.)]
        # From the side most of the thin stellar population is behind
        # absorbing dust. The ray marcher already integrates that light.
        # A star behind a compressed dust lane must also be dimmed in
        # the particle pass. The camera always cranes toward positive Y.
        xy=(.5*(p[:,[0,2]]*.001+1.)*s.atlas.shape[0]).astype('i')
        depth=s.atlas[xy[:,1],xy[:,0],2].astype('f')/255.
        through=np.exp(-3.71*depth**2*np.clip((9.-p[:,1])/18.,.0,1.))
        radius=(.36 if pop else .393)*(.591 if edge_on else .817)
        watts=(.921 if pop else .517)*(.104 if edge_on else .561)*through[:,None]
        starlets(s,rng,p,radius,watts,.77 if pop else .17)
    return s

def river(c):
    # There is no cut at "endless". Continue the same logarithmic crane
    # move across the midplane from a close-up into a wide spiral.
    u=(c.t*60.-3330.)/339.
    space(c)
    c.type=304.
    s=.18*u+.82*(1.-(1.-u)**1.554)
    d=413.*exp(1.746*s)
    orbit=-.862+1.141*s
    elevation=.079+.591*smooth(.0,1.047,u)
    view=far.relative(orbit,elevation)
    c.camera(d*view,(0.,0.,0.),49.81-15.31*s+19.7*c.tall,
             -19.1+8.41*s,near=.044*d,far=9200.,shift=(.0,.08+.027*sin(u*pi)))
    c.aux[0]=[1.,.51,1.,u]
    c.exposure=1.037-.061*s
    c.bloom=.971
    c.stars=.379

island=river


def nightfield():
    return far.local_group(spiral(edge_on=True),starlets)


def lights(c):
    u=(c.t*60.-7249.)/471.
    k=.137*u+.863*smooth(-.013,.948,u)
    space(c)
    c.type=307.
    eye,d=far.crane(k)
    fov=far.ANGLE-15.31*(1.-k)**1.17+21.41*c.tall
    c.camera(eye,(0.,0.,0.),fov,far.ROLL+26.74*(1.-k)**2,
             near=d*.026,far=227000.,shift=(.0,.196-.137*c.tall))
    c.aux[:]=far.satellites()
    c.exposure=1.197-.079*k
    c.bloom=1.093
    c.stars=.463-.17*k
    c.sky=(.00039,.00074,.00237)

archipelago=lights

BUILD={'transit':stream,'orion':nursery,'approach':nursery,'river':spiral,'island':spiral,
       'archipelago':nightfield,'lights':nightfield}
