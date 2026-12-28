"""Was it war? Was it hunger? Two armies and a harvest below the same sky."""
import numpy as np
from math import cos,sin,pi,tau
from functools import lru_cache
from scipy.ndimage import map_coordinates
from monument.geometry import Scene, mat, drum, ball, arch, wheel, cube, lathe, rim, surface, join, ribbon, Shape
from monument.space import Frame as Camera,I,T,S,X,Y,Z,v,series,unit,bar,mix,smooth,ease
from monument.particles import spray
from field_materials import (GRAPHITE,STEEL,IVORY,OIL,COPPER,BRASS,ASH,PAINT,CHROME,
                             STEAM,EMBER,CINDER,ARMED,SAND,DIRT,BREAD,STRAW,STUBBLE)

from field_fittings import radiator,far_horizon
from field_convoy import trunnion

SHUTTER={'truce':.51,'grain':.46,'works':.47,'strings':.41,'nurture':.48}
FLAT=Z(-pi*.5)
UP=X(pi*.5)

def terrain(x,z,seed,period):
    rng=np.random.default_rng(seed)
    dx=np.zeros_like(x+z,dtype='f')
    for i in range(7):
        grid=rng.standard_normal((97,97),dtype='f')
        noise=map_coordinates(grid,np.broadcast_arrays(x/period+31.,z/period+17.),mode='wrap',order=1)
        dx+=noise*.513**i
        period*=.4873
    return dx

def range_of_hills(s,grain=False):
    for i in range(3):
        far=747.-161.*i
        x=far*np.linspace(-1.631,1.631,1797)[None,:]
        z=far*(-1.+np.linspace(-.19,.173,63)[:,None])
        d=np.clip(1.-abs(z+far)/(.19*far),0.,1.)
        contour=terrain(x,z,132+i,57.)
        ridge=.71+.217*abs(x)/far+.157*np.sin(.021*x)
        scree=terrain(x,z,i+3417,3.713)
        y=(.103+.041*contour+.0027*scree)*far*d**.67*ridge-13.
        s.add(surface(x,y,z),I,SAND)
    far_horizon(s,grain)
    rng=np.random.default_rng(413)
    for i in range(93):
        x=rng.uniform(-481.,481.)
        z=rng.uniform(-431.,-236.)
        h=rng.uniform(.31,57.)*(.46+.76*abs(x)/291.)
        w=rng.uniform(3.71,12.41)
        if grain:
            h*=1.71
            if i%3:continue
            s.add(lathe([(1.31,0.),(.71,.61),(.43,.731),(.041,1.)],9),T(x,.0,z)@S(w,h,w),STEEL)
            s.cyl((x,h*.671,z),w*.663,h*.037,EMBER,n=13,b=0)
        else:
            rot=Z(.21*sin(i*.671))@Y(i*.47)
            s.box((x,h*.387,z),(w,h,w*1.77),ASH,0,rot)
            s.box((x,h*.617,z),(w*.519,h*.76,w*1.11),GRAPHITE,0,rot)

def flats(s):
    u=np.linspace(-1.,1.,557)[None,:]
    x=u*(27.+266.*u*u)
    z=np.linspace(31.,-279.,563)[:,None]
    grass=terrain(x,z,1626,4.117)
    y=.083*grass-.107+.671*grass*np.minimum(1.,np.maximum(.0,abs(x)-23.)*.031)
    s.add(surface(x,y,z),I,SAND)
    rng=np.random.default_rng(971)
    for k in range(3):
        n=6711
        p=rng.uniform((-21.,-41.),(21.,27.),(n,2))
        point=np.column_stack([p[:,0],rng.uniform(-.164,.013,n),p[:,1]])
        a=np.clip(np.exp(rng.normal(-3.17,.943,n)),.017,.497)
        m=series(point,a[:,None]*v([1.37,.561,1.13]),rng.uniform(0.,tau,n))
        s.add(ball(7+k,4),m,ASH if k!=1 else SAND)
    range_of_hills(s)
    spray(s,2171,pos=(.0,2.1,-11.),spread=(16.,3.,24.),vel=(2.7,.311,.51),
          variation=(1.61,.39,.61),g=(.0,-.146,.21),color=(.413,.173,.041),r=.007,life=3.1,seed=4317)
    spray(s,980,pos=(-19.,1.43,-41.),spread=(4.,.96,34.),vel=(3.47,1.71,-.46),
          variation=(1.,.37,.49),g=(.0,-.417,.12),color=(6.3,1.317,.24),r=.017,life=4.31,seed=167)

def barrel(s,rows,team,detail):
    # A single hinge source drives the elevation of both rails and the sight.
    case=IVORY if team==1 else STEEL
    n=36 if detail else 14
    def put(mesh,m,kind):s.add(mesh,rows@m,kind)
    def bore(x,l,r,material):
        put(drum(n,.017 if detail else 0),T(x,0,0)@FLAT@S(r,l,r),material)
    def block(p,d,m):
        put(cube(.017,1) if detail else cube(0),T(p)@S(d),m)
    bore(2.041,8.07,1.071,GRAPHITE)
    bore(3.061,4.713,1.217,case)
    bore(4.917,.397,1.251,PAINT)
    bore(8.467,6.771,.679,STEEL)
    bore(8.061,4.771,.743,GRAPHITE)
    bore(11.367,1.46,.86,case)
    bore(12.069,.117,.876,ARMED)
    bore(12.131,.223,.88,GRAPHITE)
    radiator(s,rows,team,detail)
    put(drum(n,0),T(12.26,0,0)@FLAT@S(.696,.047,.696),OIL)
    put(wheel(.893,n),T(12.46,0,0)@FLAT@S(.669,.033,.669),ARMED)
    if detail:
        for i in range(5):
            bore(5.74+.341*i,.217,.913,COPPER if i%2 else STEEL)
        for j in range(17):
            bore(7.49+.166*j,.096,.791,STEEL)
    for side in (-1,1):
        block((3.34,.0,1.133*side),(4.26,.84,.427),case)
        block((3.41,.03,1.341*side),(2.713,.117,.093),ARMED)
        block((8.31,0.,.733*side),(6.47,.471,.384),case)
        block((8.717,.0,.911*side),(5.47,.091,.073),ARMED)
        block((8.317,.0,.991*side),(3.271,.217,.13),GRAPHITE)
        block((.71,.96,.53*side),(4.41,.497,.631),OIL)
        if detail:
            for j in range(16):
                block((1.57+j*.221,.27,side*1.356),(.117,.371,.211),GRAPHITE)
            path=np.linspace(0,1,29)
            pipe=ribbon(np.stack([.11+5.73*path,1.227+.417*np.sin(path*pi),side*(.61+.17*np.sin(path*pi))],axis=1),.093,9)
            put(pipe,I,COPPER)
    block((2.614,1.41,.0),(1.401,.41,.69),OIL)
    block((3.276,1.44,.0),(.163,.19,.351),ARMED)

@lru_cache(4)
def jacket(team,detail):
    unit=Scene()
    barrel(unit,v([I]),team,detail)
    return unit.items

def lines():
    s=Scene()
    flats(s)
    for team in [-1,1]:
        def station(i):
            # Leave the foreground coil on the camera mark. Keep subtle
            # lateral offsets and setbacks even in the two distant files.
            yaw=pi if team<0 else 0.
            if i==1 and team>0:return T(-17.64,0.,-13.)
            delta=.717*sin(3.21*i+.831*team)
            drift=.411*cos(1.796*i-.471*team)
            return T(-team*17.64+drift,0.,-13.*i+delta)@Y(yaw+.033*sin(.941*i+team))
        for detail,indices in [(True,range(-1,4)),(False,range(4,21))]:
            rows=v([station(i) for i in indices])
            trunnion(s,rows,team,detail)
            # The stand-down travels along the line. Every barrel uses
            # the very same world transform as its carriage at each stop.
            for index in indices:
                lag=.027*(index+1)+.051*(team<0)
                offset=.021*cos(index*3.7+.47*team) if (index,team)!=(1,1) else .0
                anchor=station(index)@T(y=5.07)
                def hinge(c,base=anchor,delay=lag,tilt=offset,side=team):
                    rest=smooth(66.307+delay,67.281+.61*delay,c.t)
                    return base@Z(.214-.461*rest+.013*side+tilt)
                with s.scope(hinge):
                    for mesh,transform,material,_,extra in jacket(team,detail):
                        s.add(mesh,transform,material,extra=extra)
    return s

def exterior(c,war):
    c.type=511. if war else 512.
    c.sun=(-.16,.114,-1.)
    c.key=(6.371,3.717,1.611)
    c.sky=(.073,.161,.269)
    c.horizon=(.491,.317,.194)
    c.fog=(.347,.231,.151)
    c.env=.234
    c.stars=.0
    c.ambient=.731
    c.density=.001
    c.shadow=(.0,3.,-11.,41.)
    c.penumbra=.027
    c.grit=.631
    c.contrast=1.114
    c.bloom=.973
    c.exposure=.91
    c.vignette=.87
    c.aux[0]=[c.local,float(war),0.,0.]
    c.aux[3]=[.196,.259,-1.,.151]

def truce(c):
    u=c.u
    exterior(c,True)
    c.aux[1]=[.0,1.-smooth(66.661,67.176,c.t),0.,0.]
    c.aux[3]=[.169,.243,-1.,.173]
    c.grit=.661
    c.sky=(.073,.143,.238)
    # Pull from the first darkening coil into the space between both
    # ranks. The opposing side is visible before they stand down.
    reveal=smooth(-.087,.573,u)
    high=smooth(.163,1.26,u)
    turn=smooth(-.136,.817,u)
    eye=(-2.337+2.321*reveal+.513*high,6.617-2.681*reveal+12.197*high,-10.761+30.171*u+3.517*c.tall)
    aim=(-6.171+6.091*turn,8.107-2.793*turn-1.917*high-1.07*c.tall,-12.887-19.*reveal-2.47*high)
    nearFocus=float(np.dot(unit(v(aim)-v(eye)),v([-4.967,8.017,-13.])-v(eye)))
    focus=mix(nearFocus,11.311+14.771*turn,smooth(.081,.461,u))
    c.camera(eye,aim,41.757+17.3*reveal+19.*c.tall,-8.371+9.1*turn,
             near=.121,far=1997.,aperture=.039+.079*turn,focus=focus)
    c.key=(5.413,2.391,.967)
    c.horizon=(.217,.174,.167)
    c.contrast=1.21
    c.env=.413
    c.exposure=.817
    c.bloom=.81
    c.lamp(2,(-5.141,10.117,-9.173),v([24.11,37.71,54.1])*(1.-reveal),2.01)
    c.lamp(3,(-9.719,9.117,-15.937),v([51.37,26.317,9.1])*(1.-reveal),1.313)
    c.lamp(0,(-5.,5.671,-13.),v([13.91,2.01,.71])*c.aux[1,1],1.1)
    c.lamp(1,(6.,6.,-.71),v([11.34,2.17,.47])*c.aux[1,1],1.1)

BUILD={'truce':lines}

from field_harvest import harvest_field,harvest_lens

def harvest():
    return harvest_field(terrain,range_of_hills)

def grain(c):
    exterior(c,False)
    harvest_lens(c)

BUILD['grain']=harvest

from field_auto import works,foundry
BUILD['works']=foundry

from field_hand import strings,nurture,keyboard,offer
BUILD.update(strings=keyboard,nurture=offer)
