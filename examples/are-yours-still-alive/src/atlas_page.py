"""A page for the Hunter. The final two strokes of Orion are made by hand."""
from math import tau,pi,sqrt
import numpy as np
from craft_plates import Engraving,INK,CARMINE
import craft_cartographer as hand
from monument.space import v,mix,ease,smooth,T,X,Y,Z
from craft_gallery import build

# An hourglass with a diagonal belt. X right, Y down on the page.
CORNERS=[(-.029,.012),(-.144,-.174),(.106,-.138),(.037,-.014),(.142,.203),
         (-.096,.167),(-.029,.012),(.006,.0),(.037,-.014)]
# The silhouette is nearly complete when we arrive. He draws the right
# leg and the hem with two measured pulls, lifting and re-seating the
# nib at Rigel. Units on the table are decimetres.
ORION=v(CORNERS)
STROKES=((.143,.763),(.989,1.694))
START=80.596

def wet(u,i):
    a,b=STROKES[i]
    p=np.clip((u-a)/(b-a),0.,1.)
    # One long downstroke, a stop, then the quicker start of a transverse
    # pull. Each part of the track has both a speed and an acceleration.
    return ease(p)+(-.69 if i==0 else .81)*p*p*(1.-p)**2+.372*p*p*(1.-p)**2*np.sin(tau*p+i)

def stroke(d,k):
    a,b=ORION[k:k+2]
    dx,dz=b-a
    bow=np.sin(pi*d)*((.00243 if k%2 else -.00317)+.00092*np.sin(9.*d+k)+.00027*np.sin(27.*d+.72*k))
    return mix(a,b,d)+bow*v([-dz,dx])/np.hypot(dx,dz)

class Plate(Engraving):
    """Cut curves and serifs at 4x before reducing to the book atlas."""
    def __init__(self):
        from PIL import Image,ImageDraw
        self.paper=Image.new("L",(8192,8192),255)
        self.ink=ImageDraw.Draw(self.paper)

    def label(self,xy,text,h=32,shade=INK,caps=False,anchor="mm"):
        from craft_plates import face
        self.ink.text(tuple(4*v(xy)),text,font=face(4*h,caps),fill=shade[0],anchor=anchor)

    def line(self,pts,w=2,shade=INK):
        self.ink.line([tuple(4*v(p)) for p in pts],fill=shade[0],width=round(4*w),joint="curve")

    def ring(self,p,r,w=2,shade=INK,fill=None):
        x,y=p
        a,b=r if isinstance(r,tuple) else (r,r)
        ink=255 if fill=="white" else fill[0] if fill else None
        self.ink.ellipse((4*(x-a),4*(y-b),4*(x+a),4*(y+b)),outline=shade[0],width=round(4*w),fill=ink)

    def rect(self,x,y,w,h,stroke=2,shade=INK,fill=None):
        self.ink.rectangle((4*x,4*y,4*(x+w),4*(y+h)),outline=shade[0],width=4*stroke)

    def rose(self,p,r):
        self.ring(p,r,5)
        self.ring(p,r*.91,2,CARMINE)
        for k in range(4):
            q=self.radial(p,.84*r,k*pi*.5)
            for i in [-1,1]:
                a=self.radial(p,.209*r,k*pi*.5+i*.25*pi)
                self.ink.polygon([tuple(4*v(x)) for x in (p,a,q)],fill=0 if i==1 else 187)

def leaf():
    p=Plate()
    p.register('III','Orion','THE HUNTER')
    center=(1024,1082)
    for radius,weight in [(472,3),(492,1),(512,4),(516,2),(569,3)]:
        p.ring(center,radius,weight)
    p.ticks(center,518,568,240,True)
    p.ticks(center,472,493,120)
    rng=np.random.default_rng(451)
    for i in range(-5,6):
        r=sqrt(471**2-(i*81)**2)
        p.line([(1024-r,1082+i*81),(1024+r,1082+i*81)],1,CARMINE)
        p.line([(1024+i*81,1082-r),(1024+i*81,1082+r)],1,CARMINE)
    for _ in range(530):
        a,b=rng.uniform(0,tau),rng.random()**.5*464.
        pt=p.radial(center,b,a)
        p.ring(pt,1.3+rng.random()**6*3.4,1,INK,INK)
    def xy(x,y):
        return 1024+2048*x/2.591,1082+2048*y/3.478
    for chain in [[(-.144,-.174),(-.213,-.271),(-.23,-.387),(-.172,-.438)],
                  [(.106,-.138),(.227,-.102),(.314,-.072)],
                  [(.341,-.241),(.314,-.072),(.356,.077),(.32,.147)],
                  [(.006,.0),(.007,.056),(.015,.083),(.016,.109)],
                  [(-.144,-.174),(-.018,-.227),(.106,-.138)]]:
        p.line([xy(*q) for q in chain],2)
        for q in chain:p.ring(xy(*q),5,1,INK,INK)
    # The other observations were inked before the close-up.
    for i in (0,1,2,5,6,7):
        p.line([xy(*stroke(d,i)) for d in np.linspace(0.,1.,44)],3)
    for i,q in enumerate(CORNERS[:8]):
        pos=xy(*q)
        if i not in (0,3,6,7):
            for k in range(12):
                a=tau*k/12
                p.line([p.radial(pos,16,a),p.radial(pos,20 if k%3 else 24,a)],.89,CARMINE)
            p.ring(pos,15,1.71,INK,'white')
            p.ring(pos,11,1.1,CARMINE)
        p.ring(pos,7,2,INK,INK)
    for name,q,anchor in [('Betelgeuse',(-.195,-.16),'rm'),('Bellatrix',(.136,-.205),'lm'),
                          ('Rigel',(.174,.238),'lm'),('Saiph',(-.132,.216),'rm')]:
        p.label(xy(*q),name,19,INK,False,anchor)
    p.label((1024,1712),'VII     THE BELT AND THE SWORD',25)
    from PIL import Image
    return np.asarray(p.paper.resize((2048,2048),Image.Resampling.LANCZOS))

def ink(t):
    if t<79.:
        return hand.mark(t)+v([.041,.033,.257])
    u=t-START
    i=int(u>.873)
    x,z=hand.ORIGIN+stroke(wet(u,i),i+3)
    entry=1.-smooth(-.234,STROKES[0][0],u)
    breathe=smooth(.763,.866,u)*(1.-smooth(.866,.989,u))
    release=smooth(1.694,2.369,u)
    # A millimetre of daylight between strokes. At the end he
    # lifts before pulling his wrist clear to see the wet line.
    x+=.027*entry+.006*breathe+1.031*release**1.51
    z+=.018*entry+.014*breathe+.737*release**1.211
    y=hand.page(x,z)+.097*entry+.018*breathe+.773*release
    return v([x,y,z])

def trace(c):
    t=c.t
    if t<79.:
        m=hand.base(c)
        m[:3,3]=ink(t)
        return m
    u=t-START
    a,b=wet(u,0),wet(u,1)
    turn=smooth(.712,1.061,u)
    lift=smooth(1.694,2.331,u)
    swivel=-.047-.084*a+.063*turn+.121*b+.027*lift
    pitch=.011+.038*a-.037*turn-.051*lift+.0027*np.sin(14.1*u)
    roll=-.016+.043*a+.023*turn-.063*b+.091*lift
    return T(ink(t))@Y(swivel)@X(pitch)@Z(roll)

def atlas():
    scene=build()
    scene.atlas=scene.atlas.copy()
    scene.atlas[:,:,2]=leaf()
    idx=next(i for i,(_,move) in enumerate(scene.transforms) if move is hand.base)
    scene.transforms[idx]=(scene.transforms[idx][0],trace)
    return scene
