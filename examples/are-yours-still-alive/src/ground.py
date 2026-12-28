"""Three generations of listeners. Tether the sky to the terrain, not the lens."""
import numpy as np
from math import sin,cos,pi,tau
from scipy.ndimage import map_coordinates
from monument.geometry import Scene, Shape, mat, ball, surface
from monument.space import Frame as Camera, v, I, T, S, X, Y, Z, series, unit, smooth, ease, mix
from ground_camp import people, first
from ground_alpine import peaks, ROCK
from ground_array import chassis, feed, fork, install, FOCUS, STEEL, BASE, LAMP, ICE, WASH

GROUND=mat('856f51',.021,.841,0,.913,315)
RIDGE=mat('585a53',0,.891,0,.841,318)
SHUTTER={'receivers':.303,'beacon':.351,'first':.421}
HEIGHT=11.31
STAND=1.817

def sat(u):
    return np.clip(u,0.,1.)

def strata(x,z,seed,base=.1,octaves=7):
    rng=np.random.default_rng(seed)
    t=np.zeros_like(x+z,dtype='f')
    for j in range(octaves):
        scale=base*2.073**j
        field=rng.standard_normal((97,97),dtype='f')
        a=.367+2.391*j
        u,w=scale*cos(a),scale*sin(a)
        q=map_coordinates(field,[x*u-z*w+41.37,z*u+x*w+29.91],order=1,mode='grid-wrap')
        t+=q*.537**j
    return t

def road_x(z):
    # Ease the graded road into the slope of the surveyed rows.
    # Match the centre used to shade the wheel marks in ground_surface.
    u=z+7.
    return 9.61+.087*(np.sqrt(u*u+41.)-u)

def bench(x,z):
    d=np.hypot(x,z)
    ground=strata(x,z,391,.011,7)
    channels=strata(x+.317*z,z*.57,817,.147,4)
    broad=(.057+.143*sat(d*.007))*ground-.139
    weather=(.053*channels+.041*abs(channels))*sat((d-4.1)*.211)
    y=broad+weather+sat((d-191.)*.006)*(12.11+8.07*ground)
    road=(1.-sat((abs(x-road_x(z))-1.81)*.43))*sat((z+179.)/37.)
    return mix(y,-.11+.007*channels,road)

def scree(seed):
    """The basalt is broken along bedding planes. Only this small
    prototype deforms, every occurrence is sunk into its own ground."""
    rng=np.random.default_rng(4137+seed)
    sphere=ball(8,5)
    p=sphere.data[:,:3].copy()
    for normal in unit(rng.standard_normal((8,3))):
        cut=np.maximum(.0,p@normal-rng.uniform(.31,.913))
        p-=normal*cut[:,None]
    p[:,1]+=.061*np.sin(p[:,0]*3.-p[:,2]*7.31)
    p[:,1]*=rng.uniform(.61,.91)
    return Shape(p,sphere.indices)

def valley(s):
    rng=np.random.default_rng(411)
    s.add(peaks(False),I,ROCK)
    a=np.linspace(-1,1,633,dtype='f')[None,:]
    b=np.linspace(-1,1,443,dtype='f')[:,None]
    x=a*(12.+531.*a*a)
    z=b*(9.+411.*b*b)
    y=bench(x,z)
    s.add(surface(x,y,z,flip=True),I,GROUND)
    # Patches of scree and pale fines, separated by the compacted road.
    for i in range(8):
        n=1637
        axes=rng.uniform(-1.,1.,(n,2))
        x,z=axes[:,0]*67.,axes[:,1]*51.-17.
        coarse=strata(x,z,613,.131,3)
        scale=np.clip(rng.lognormal(-2.39,.961,n),.017,.459)
        hard=abs(x-road_x(z))>1.87+scale
        occupied=(np.hypot(x,z)<3.81)|(np.hypot(x+4.41,z+.671)<1.717)
        keep=hard&~occupied&(coarse+.57*rng.normal(size=n)>-.373)
        x,z,r=x[keep],z[keep],scale[keep]
        lift=rng.uniform(-.31,-.051,len(r))
        feet=bench(x,z)+lift*r
        pos=np.column_stack([x,feet,z])
        dims=r[:,None]*v([1.13,.669,.79])
        s.add(scree(i),series(pos,dims,rng.uniform(0,tau,len(r))),RIDGE)

def angles(c,index):
    # All antennae follow the same part of the sky. The outer drives
    # are a few seconds behind. Number 24 is the foreground instrument.
    lag=.0 if index==24 else .087*sin(7.21*index)
    av=c.aux[1,0]+.141*smooth(.0,.91,c.u-lag)
    return av+.731*lag,c.aux[1,1]-.59*lag

def telescope(s,index,quality):
    chassis(s,quality)
    def bearing(c):
        return Y(angles(c,index)[0])
    def elevation(c):
        return T(0,HEIGHT,0)@X(-angles(c,index)[1])@T(z=STAND)
    with s.scope(bearing):
        install(s,fork(quality))
        with s.scope(elevation):
            feed(s,quality)

def dishes():
    s=Scene()
    valley(s)
    for i in range(-4,5):
        for j in range(6):
            index=(i+4)*6+j
            x=i*31.+4.71*j
            z=-27.*j-3.1*abs(i)
            near=2 if index==24 else int(abs(i)+j<=2)
            with s.scope(T(x,0,z)@S(1.-.031*abs(j))):
                telescope(s,index,near)
    # Road lights stand on the gravel beyond the rolled shoulders.
    for j in range(19):
        for k in (-1,1):
            z=11.-j*8.
            x=road_x(z)+2.041*k
            s.cyl((x,-.117,z),.197,.211,STEEL,n=9)
            s.cyl((x,.147,z),.093,.431,BASE,n=9)
            s.cyl((x,.272,z),.097,.061,WASH,n=9)
            s.cyl((x,.341,z),.133,.059,BASE,n=11)
            s.cyl((x,.417,z),.106,.113,LAMP if j%3==0 else ICE,n=11)
            s.cyl((x,.487,z),.139,.053,STEEL,n=11)
    return s

def evening(c):
    c.type=321.
    c.sun=(-.663,.149,-.763)
    c.aux[2]=[*unit(v(c.sun)),.0]
    c.key=(5.117,2.519,.93)
    c.sky=(.071,.137,.231)
    c.horizon=(.237,.133,.079)
    c.fog=(.127,.106,.157)
    c.stars=.897
    c.density=.0041
    c.env=.174
    c.ambient=.64
    c.penumbra=.013
    c.shadow=(0,8.,-6.,36.)
    c.bloom=.874
    c.exposure=.91
    c.contrast=1.071
    c.vignette=.729
    c.grit=.631
    c.lamp(0,(-4.,2.719,5.111),(63.4,28.61,9.41),1.27)
    c.lamp(1,(6.,6.,.41),(14.6,33.17,39.6),1.61)
    c.lamp(2,(.0,11.3,.0),(3.1,7.1,12.41),1.07)
    c.lamp(3,(-.367,2.911,3.187),(1.631,.671,.29),.331)

def feed_light(c):
    yaw,elev=angles(c,24)
    axis=Y(yaw)@X(-elev)
    foot=T(0,HEIGHT,0)@axis@T(z=STAND+FOCUS)
    c.aux[0]=[*foot[:3,3],.0]
    c.aux[3]=[*axis[:3,2],.0]
    source=(foot@T(z=1.076))[:3,3]
    c.lamp(4,source,v([1.13,.061,.013])*(.371+.719*(.5+.5*cos(c.t*6.37+.03*foot[0,3]))**3.7),.21)
    c.lamp(5,(foot@T(-.361,.137,.517))[:3,3],(.23,.71,1.77),.31)

def receivers(c):
    u=c.u
    evening(c)
    c.aux[1,0]=-.413-.623*u
    c.aux[1,1]=.367+.279*ease(u)
    t=.641*u+.359*ease(u)
    arc=.491-1.119*t
    radius=28.81-4.7*t
    pos=(radius*sin(arc),3.61+10.61*t,radius*cos(arc))
    aim=(-1.41-.117*u,10.79+2.479*t,.931)
    c.camera(pos,aim,43.89+3.717*u+c.tall*19.71,-3.61+6.71*t,
             aperture=.041,focus=radius-2.37,near=.291,far=2811.)
    feed_light(c)

def beacon(c):
    u=c.u
    evening(c)
    c.type=322.
    c.sky=(.041,.083,.167)
    c.key=(2.3,1.17,.51)
    c.aux[1]=[-.613,.736+.117*u,0,0]
    c.camera((-6.113+5.73*u,13.041+1.031*u,9.761+.87*u),
             (-1.771+1.13*u,16.671+4.171*u,.831),
             49.117+11.7*u+19*c.tall,12.41-19.17*u,
             aperture=.013,focus=6.417+1.171*u,near=.071,far=2591.)
    c.lamp(3,(-5.71,16.91,7.11),v([.47,6.17,17.4])*(1.+c.pulse),.371)
    c.exposure=.783
    c.stars=3.171
    feed_light(c)

BUILD={'receivers':dishes,'beacon':dishes,'first':people}
