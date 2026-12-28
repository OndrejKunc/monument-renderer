"""Copperplate drawings for the press and book. Generate material masks at print resolution."""
from form import *
from PIL import Image, ImageDraw, ImageFont

SIZE=2048
TYPE=ASSETS/"type"
INK=(0,0,0)
CARMINE=(187,0,0)

@lru_cache(40)
def face(size,legend=False):
    return ImageFont.truetype(str(TYPE/("BarlowCondensed-Bold.ttf" if legend else "Cinzel.ttf")),size)

class Engraving:
    def __init__(self):
        self.paper=Image.new("RGB",(SIZE,SIZE),"white")
        self.ink=ImageDraw.Draw(self.paper)

    def label(self,xy,text,h=32,shade=INK,caps=False,anchor="mm"):
        self.ink.text(xy,text,font=face(h,caps),fill=shade,anchor=anchor)

    def line(self,pts,w=2,shade=INK):
        self.ink.line([tuple(p) for p in pts],fill=shade,width=w,joint="curve")

    def ring(self,p,r,w=2,shade=INK,fill=None):
        x,y=p
        a,b=r if isinstance(r,tuple) else (r,r)
        self.ink.ellipse((x-a,y-b,x+a,y+b),outline=shade,width=w,fill=fill)

    def rect(self,x,y,w,h,stroke=2,shade=INK,fill=None):
        self.ink.rectangle((x,y,x+w,y+h),outline=shade,width=stroke,fill=fill)

    def radial(self,p,r,angle,stretch=1.):
        return p[0]+sin(angle)*r,p[1]-cos(angle)*r*stretch

    def rose(self,p,r):
        self.ring(p,r,5)
        self.ring(p,r*.91,2,CARMINE)
        for k in range(4):
            q=self.radial(p,.84*r,k*pi*.5)
            for i in [-1,1]:
                a=self.radial(p,.209*r,k*pi*.5+i*.25*pi)
                self.ink.polygon([p,a,q],fill=INK if i==1 else CARMINE)

    def register(self,n,title,subtitle):
        for off,weight in [(88,4),(96,2),(117,2)]:
            self.rect(off,off,SIZE-2*off,SIZE-2*off,weight)
        for x in (104,1944):
            for y in (104,1944):
                self.ring((x,y),27,4,INK,"white")
                self.rose((x,y),21)
        self.label((1024,180),f"P L A T E    {n}",34,CARMINE)
        self.label((1024,273),title,87)
        self.label((1024,376),subtitle,32)
        for i in (0,12):
            self.line([(177,454+i),(1871,454+i)],3 if i else 1)
        self.line([(181,1772),(1867,1772)],4)
        self.rose((1024,1854),47)
        self.line([(183,1854),(926,1854)])
        self.line([(1121,1854),(1865,1854)])
        self.label((203,1824),"INSTRUMENTS OF NAVIGATION",21,INK,False,"lm")
        self.label((1849,1824),"THE CELESTIAL ATLAS",21,INK,False,"rm")

    def ticks(self,p,a,b,count,thick=False):
        for k in range(count):
            angle=tau*k/count
            length=1. if k%10==0 else .65 if k%5==0 else .29
            self.line([self.radial(p,a,angle),self.radial(p,a+(b-a)*length,angle)],
                      (4 if thick else 3) if k%5==0 else 1)
            if k%30==0 and thick:
                self.label(self.radial(p,b+29,angle),str(360*k//count),23,CARMINE,True)

    def chart(self):
        self.register("I","The Northern Sky","A POLAR PROJECTION   /   THE BEARING OF A STAR")
        p=(1024,1096)
        for r in [438,443,461,501,509,563,569]:
            self.ring(p,r,5 if r==563 else 2)
        self.ticks(p,463,498,360,True)
        for d in range(50,447,51):
            self.ring(p,d,2,CARMINE)
        for k in range(36):
            self.line([p,self.radial(p,443,tau*k/36)],1)
        rng=np.random.default_rng(921)
        # Star-size key. These charts depict the imagined sky of the second shore.
        for _ in range(919):
            a,r=rng.uniform(0,tau),np.sqrt(rng.uniform())*422
            d=1.8+9*rng.uniform()**6
            center=self.radial(p,r,a)
            self.ring(center,d,2,INK,INK)
        self.rose(p,67)
        for j in range(7):
            a=tau*(j+.21)/7
            nodes=[self.radial(p,r,a+rng.uniform(-.31,.31)) for r in [134,187,269,302,390]]
            self.line(nodes,3)
            for node in nodes:
                self.ring(node,9,3,INK,"white")
                self.ring(node,4,2,CARMINE,CARMINE)
        for x,k in [(288,0),(1761,1)]:
            self.rose((x,809),89)
            self.label((x,964),"AZIMUTH" if k else "ALTITUDE",29)
            for j in range(19):
                self.line([(x-107,1011+j*28),(x+107,1011+j*28)],1)
                self.label((x-47,1025+j*28),f"{(j*5):02d}°",20,INK,True)
                self.label((x+44,1025+j*28),f"{90-j*5:02d}°",20,CARMINE,True)
        self.label((1024,1711),"FIG. 1      /      THE POLE AND THE HORIZON",27)

    def orbits(self):
        self.register("II","The First Crossing","DEPARTURE FROM EARTH   /   THE TRANSFER ORBIT")
        p=(1024,997)
        for j in range(13):
            self.ring(p,(777-j*13,397-j*7),2,CARMINE if j%4 else INK)
        earth=(593,997)
        self.ring(earth,213,5,INK,"white")
        for a in range(14,206,25):
            self.ring(earth,(a,212),2)
        for h in range(-189,200,30):
            rr=sqrt(212**2-h**2)
            self.line([(593-rr,997+h),(593+rr,997+h)],2)
        for r in [236,258,283]:
            self.ring(earth,r,2,CARMINE)
        for a in np.arange(60)*tau/60:
            self.line([self.radial(earth,259,a),self.radial(earth,281,a)],2)
        self.label((593,1327),"EARTH",38)
        self.label((1666,1194),"MOON",33)
        self.ring((1666,997),83,4,INK,"white")
        self.ring((1666,997),123,2,CARMINE)
        for j in range(155):
            y=int(997+81*sin(j*pi/155.-pi/2))
            x=sqrt(max(0,81**2-(y-997)**2))
            self.line([(1666+.1*x,y),(1666+x,y)],1)
        self.line([(761,997),(1583,997)],2)
        self.rose((1073,606),53)
        self.line([(1073,676),(1073,1329)],2)
        for k in range(2):
            x=579+899*k
            self.label((x,1513),["I.  DEPARTURE","II.  ARRIVAL"][k],41,CARMINE)
            self.label((x,1589),["THE FIRST BURN","THE CAPTURE BURN"][k],29)
            self.line([(x-277,1643),(x+277,1643)],3)
        self.label((1024,1704),"FIG. 2      /      THE PATH OF A VESSEL",27)

    def chamber(self):
        self.register("III","The Optical Loom","SECTION THROUGH THE AXIS OF THE INDUCTION RING")
        p=(1024,1082)
        for j in range(21):
            self.ring(p,338+j*9,2+(j%4==0),CARMINE if j%7==5 else INK)
        self.ring(p,531,7)
        self.ticks(p,532,578,240)
        self.ring(p,307,3)
        for j in range(24):
            a=tau*j/24
            pts=[self.radial(p,x,a+d) for x,d in [(374,-.053),(480,-.101),(506,-.07),(506,.07),(480,.101),(374,.053)]]
            self.ink.polygon(pts,fill="white")
            self.line(pts+[pts[0]],5)
            for r in [407,458]:
                self.ring(self.radial(p,r,a),13,4)
        for i in range(-9,10):
            a=np.linspace(0,tau,305)
            x=275*np.cos(a)
            y=(.08*i+.192*np.sin(a*4+i*.1))*np.sin(a)*286
            self.line(np.column_stack((p[0]+x,p[1]+y)),3,CARMINE if i%2 else INK)
        self.rose(p,70)
        for k in (0,1):
            x=314+1420*k
            self.rect(x-91,821,182,529,4)
            self.rect(x-72,838,144,495,2,CARMINE)
            for j in range(15):
                self.rect(x-54,854+j*31,108,19,3)
            for j in (-1,1):
                self.line([(x,1086+j*267),(x,1086+j*397),(x+205*(1-2*k),1086+j*397)],3)
                self.ring((x+205*(1-2*k),1086+j*397),11,3,CARMINE,"white")
        self.label((1024,1711),"FIG. 3      /      A SHARED FIELD OF VISION",27)

@lru_cache(1)
def masks():
    out=np.full((SIZE,SIZE,4),255,'u1')
    for ch,draw in enumerate([Engraving.chart,Engraving.orbits,Engraving.chamber]):
        plate=Engraving()
        draw(plate)
        out[:,:,ch]=np.asarray(plate.paper)[:,:,0]
    return out
