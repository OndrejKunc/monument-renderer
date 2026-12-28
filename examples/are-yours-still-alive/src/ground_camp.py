"""A single camp, seen from just outside the circle of warmth."""
from math import sin,cos,pi,tau
import numpy as np
from monument.geometry import Scene, mat, surface, Shape, ball
from monument.space import v,T,X,Y,Z,S,I,bar,unit
from monument.particles import spray
from ground_alpine import lake, stone, SLATE, SUN, WATER

COAL=mat('37211e',0.,.903,0.,.13,329)
TINDER=mat('764c36',0.,.861,0.,.14,330)
ASH=mat('412721',0.,.936,0.,.14,331)
EMBER=mat('e43b0b',0.,.807,0.,.41,332)
FIRE=(.046,.014,-.397)

def firewood(s):
    rng=np.random.default_rng(97019)
    with s.scope(T(FIRE)):
        # Broken, irregular stones. Keep the low front open to the camera.
        for i in range(19):
            a=tau*(i+rng.uniform(-.116,.116))/19.
            d=rng.uniform(.442,.541)
            r=rng.uniform(.086,.181)
            s.add(stone(i%10),T(d*np.cos(a),r*.17,d*np.sin(a))@Y(-a)@
                  Z(rng.uniform(-.48,.48))@S(r,.731*r,r*1.16),SLATE)
        for i in range(7):
            x,z=rng.normal(size=(2,146))
            good=x*x+z*z<3.41
            q=np.stack([x*.221,.043+rng.uniform(-.029,.056,len(x)),z*.211],axis=-1)[good]
            from monument.space import series
            frames=series(q,rng.uniform(.011,.071,(len(q),1))*[1.,.809,1.31],q[:,0]*29.)
            s.add(stone(i),frames,COAL if i<4 else EMBER if i==4 else ASH)
        for i in range(12):
            a=tau*(i+.33)/12.
            k=rng.uniform(.78,1.23)
            root=v([.432*cos(a),.047,.376*sin(a)])
            end=v([-.151*cos(a+.49),k*(.203+.158*(i%3)),.111*sin(a+1.79)])
            h=np.linalg.norm(end-root)
            b=np.linspace(-.5,.5,39)[:,None]
            t=np.linspace(0,tau,43,endpoint=False)[None,:]
            cut=rng.normal(size=t.shape)
            splinter=.007*rng.normal(size=t.shape)*np.power(2.*b,4)
            r=(.048+.013*k)*(1.+.094*cut+.151*np.cos(3*t+a+.793*b)+.036*np.sin(b*44+9*t))
            y=b+splinter/h
            log=surface(r*np.sin(t)+b*.009,y,r*np.cos(t),closed=True)
            with s.scope(bar(root,end)):
                s.add(log,I,COAL if i%3 else TINDER)
                for side in (-1,1):
                    s.cyl((0.,.488*side,0),.052,.017,ASH,n=27)
                    s.cyl((0.,.499*side,0),.042,.011,COAL,n=19)
                if i%2:
                    s.link((.037,.17,.0),(.09,.316,.044),.014,COAL,9)
        for i in range(51):
            a=rng.uniform(0.,tau)
            k=rng.uniform(.29,.449)
            s.link((k*cos(a),.071,k*sin(a)),(.14*cos(a+.31),rng.uniform(.09,.33),.16*sin(a+.7)),
                   rng.uniform(.0022,.0087),TINDER,n=7)
    # A steady stream of small embers plus infrequent, longer-lived sparks.
    for j in range(2):
        spray(s,342 if not j else 39,pos=(-.1,.207,.278),spread=(.193,.116,.14),
              vel=(.133,1.04+j*.36,-.19),variation=(.141,.387,.165),
              g=(.17,-.16,.0),color=(6.1,1.471,.214),r=.0029+.0011*j,
              life=1.41+.51*j,seed=617+j)

def people():
    s=Scene()
    lake(s)
    firewood(s)
    from ground_witness import company
    company(s)
    return s

def first(c):
    u=c.u
    c.type=323.
    c.t=60.63+157./60.*u
    c.sun=SUN
    c.key=(.096,.13,.249)
    c.ambient=.253
    c.sky=(.021,.053,.106)
    c.horizon=(.164,.071,.036)
    c.fog=(.041,.081,.131)
    c.density=.00134
    c.stars=0.
    c.shadow=(0,1.,0,4.6)
    c.env=.018
    c.penumbra=.027
    c.grit=.619
    c.exposure=1.014
    c.bloom=.767
    c.contrast=1.072
    c.vignette=.697
    a=tau*c.t
    flicker=1.+.103*sin(2.71*a)+.067*sin(4.13*a)+.074*sin(6.11*a)
    c.aux[1]=[*FIRE,flicker]
    c.aux[2]=[WATER,0.,0.,0.]
    c.lamp(0,(.016+.043*sin(a),.562+.041*sin(a*1.31),-.367),v([4.391,1.391,.277])*flicker,.336)
    c.lamp(1,(.107,.966+.079*sin(2.17*a),-.467),v([2.687,.973,.237])*flicker,.571)
    c.lamp(2,(-.31,2.4,-4.9),(.671,1.171,2.496),1.31)
    c.shade(0,.271,(.0,.717,.337),2.24)
    c.camera((.347-.937*u,.783-.331*u,4.113-.797*u),
             (-.193+.171*u,1.661+.731*u,-.341),51.71+9.37*u+23*c.tall,
             -.61+.73*u,near=.107,far=2431.,aperture=.00261,focus=6.11)
