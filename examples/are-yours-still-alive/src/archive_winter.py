"""The cartographer at the large refractor before we see him at his desk.

The head, the red brocade and the compass clasp are the ones on the later
chair. The clothing below the clasp is recut for the standing position.
"""
from functools import lru_cache
import numpy as np
from math import sin,cos,pi,tau,sqrt
from scipy.interpolate import PchipInterpolator
from form import T,S,I,X,Y,Z,v,mat,ball,lathe,wheel,cube,drum,Scene,surface,bar,smooth
import mind_groom
import craft_mantle
import craft_observatory as dome
from embers import spray

WOOL=mat("1e2728",.013,.757,0,.117,1471)
LINING=mat("321315",.047,.661,0,.091,1471)
CHAMOIS=mat("623d2b",.024,.487,0,.083,1472)
BOOT=mat("281b1a",.09,.46,0,.147,1472)
RIVET=mat("928169",.83,.396,0,.18,1473)
LACQUER=mat("283131",.617,.291,0,.14,1473)
BRASS=mat("9e6124",.814,.347,.0,.237,1473)
GOLD=mat("d3a25d",.793,.29,.0,.247,1473)

def overcoat(s):
    u=np.linspace(0,1,187)[:,None]
    a=np.linspace(0,tau,211,endpoint=False)[None,:]
    knots=np.array([.152,.319,.536,.717,.893,1.,1.126,1.214,1.331,1.471,1.556,1.601])
    h=.152+1.449*u
    r,d=np.moveaxis(PchipInterpolator(knots,np.array([
       [.291,.251],[.289,.227],[.257,.206],[.223,.191],[.207,.166],
       [.191,.151],[.178,.148],[.181,.157],[.197,.168],[.224,.141],[.14,.136],[.073,.078]]))(h),-1,0)
    # Pleats hang down from the belt with a split over the nearer boot.
    hem=(1.-u)**4
    warp=a+.053*np.sin(3.21*a+u)+.029*np.sin(a*7.+u*4.3)
    fold=.029*np.sin(11.*warp+.41*u)+.014*np.cos(17.*warp-1.3*u)
    fold+=.006*np.cos(27.*warp+.86*np.sin(9.*a+u*5.31))
    flap=np.exp(-((h-1.17)/.124)**2)
    gather=.009*flap*np.cos(81*h+3.1*np.cos(3*a+u))
    y=h+(.023*np.sin(5.1*a)+.034*np.cos(3.*a))*hem
    y+=.147*hem*np.exp(-((np.cos(a)-.11)/.137)**2)
    hold=1.-.94*np.exp(-((y-.964)/.061)**4)
    x=(r+(fold*(1.-u)**1.11+gather)*hold)*np.cos(a)+.036*hem
    z=.021*(1.-u)+.039*hem-(d+(fold*(1.-.91*u)+gather)*hold)*np.sin(a)
    for k in (0,-1):
        m=1.+k*.039
        s.add(surface(x*m,y-k*.014,z*m,closed=True,flip=not k),I,WOOL if not k else LINING)
    p=np.stack([x,y,z],axis=-1)
    for idx,width,col in [(1,.004,LINING),(3,.0017,BRASS),(5,.0011,GOLD)]:
        s.pipe(np.concatenate([p[idx],p[idx,:1]]),width,col,n=8)
    for j in (118,139,157,179):
        s.pipe(p[3:163,j],.0013,LINING,n=6)
    for h,r,w in [(.967,.211,.049),(.989,.211,.007),(.941,.211,.006)]:
        s.add(drum(79),T(y=h)@S(r,w,.192),CHAMOIS if w>.01 else BRASS)
    for sign in (-1,1):
        with s.scope(T(sign*.147,.0,sign*.096)@Y(-.097*sign)):
            s.add(lathe([(.069,.031),(.082,.069),(.077,.147),(.068,.206),(.079,.334),
                         (.097,.389),(.091,.537)],51),I,BOOT)
            s.add(ball(61,23),T(.0,.082,-.071)@X(-.091)@S(.085,.074,.151),BOOT)
            s.add(ball(51,17),T(.0,.038,-.071)@S(.091,.029,.167),CHAMOIS)
            for level in (.126,.146,.164):
                s.hoop((0,level,0),.077,.0063,BOOT,n=31)
    # A rolled observing chart tucks under his arm. The leading edge is
    # double wound, with a dark core.
    with s.scope(T(.232,.841,.14)@Z(-.181)@X(.944)):
        for y,r,col in ((.0,.041,dome.ENAMEL),(-.003,.0355,dome.OAK),(-.006,.027,BOOT)):
            s.cyl((0,y,0),r,.429-y,col,n=41)
        for y in (-.199,.204):s.hoop((0,y,0),.042,.0034,GOLD,n=37)

def arm(s,side):
    a=v([side*.183,1.476,-.013])
    b=v([side*.257,1.151,.013+.041*side])
    c=v([side*.136,1.011,-.173])
    if side>0:
        b=v([.269,1.136,-.019])
        c=v([.237,.871,.119])
    for i,(l,r) in enumerate([(a,b),(b,c)]):
        m=bar(l,r)
        u=np.linspace(.0,1.,73)[:,None]
        q=np.linspace(.0,tau,69,endpoint=False)[None,:]
        w=.082-.009*i-.014*u
        phase=u*8.331+.427*np.cos(2.*q+u)+.147*np.sin(7.*q)
        taper=.63+.37*(1.-((u-.39)*1.47)**2)
        d=w*taper+.0037*np.sin(phase*6.)+.0023*np.cos(phase*9.137)
        d+=.0031*np.sin(q*7.+u*3.1)
        s.add(surface(d*np.cos(q),1.171*(u-.5),d*np.sin(q),closed=True),m,WOOL)
    s.add(ball(43,27),T(b)@S(.076),WOOL)
    for t,w,m in ((.82,.049,LINING),(.74,.007,BRASS),(.906,.007,GOLD)):
        s.add(drum(43),bar(b+t*(c-b),b+(t+w/.27)*(c-b),.069),m)
    s.add(ball(41,28),T(c)@S(.052,.073,.059),CHAMOIS)
    if side>0:
        for i in range(4):
            q=.902-.019*i
            z=.124+.013*(2.-i)
            s.pipe(v([(.266,q,z),(.259,q,z+.04),(.229,q,z+.047),(.209,q,z+.042)]),.0093,CHAMOIS)
        s.pipe(v([(.257,.913,.107),(.212,.894,.124),(.202,.863,.133)]),.016,CHAMOIS)

def visitor(s):
    def aim(c):
        k=smooth(60.73,63.26,c.t)
        return T(0.,1.561,-.021)@Y(-.194+.271*k)@X(.073+.391*k)@T(y=.117)@Z(-.057+.015*k)
    with s.scope(T(-2.446,2.117,-8.396)@Y(pi+.341)@S(1.061)):
        overcoat(s)
        arm(s,-1)
        arm(s,1)
        with s.scope(T(.0,1.317,-.592)@S(.1136,.113,.108)):
            craft_mantle.mantle(s)
        with s.scope(aim):
            mind_groom.traveller(s,grey=.944)

def frame(s):
    # Sway braces on each side of the slit. Each brace sits below the
    # retracted shutter, and follows a true circle in the meridian plane.
    R=dome.R
    drumY=dome.DRUM
    for side in (-1.,1.):
        for i in range(4):
            x=side*(dome.OPEN+.289+2.031*i)
            r=sqrt(R**2-x*x)-1.281
            with s.scope(T(x,drumY,0)):
                for deltar,radius,col in ((.0,.073,LACQUER),(.437,.056,RIVET),(-.286,.023,BRASS)):
                    a=np.linspace(.0,pi,214)
                    s.pipe(np.stack([a*.0,(r+deltar)*np.sin(a),(r+deltar)*np.cos(a)],axis=1),radius,col,11)
                spans=71
                a=np.arange(spans+1)*pi/spans
                def chord(radius):
                    return np.stack([a*.0,radius*np.sin(a),radius*np.cos(a)],axis=1)
                u,w=chord(r),chord(r+.437)
                s.add(drum(8,0),bar(u[:-1],w[1:],.021),RIVET)
                s.add(drum(8,0),bar(u,w,.032),LACQUER)
                s.add(ball(12,7),v([T(p)@S(.085,.073,.073) for p in u]),BRASS)
        # Drive track along the revolving drum, studs, rollers and pockets.
    stations=np.stack([Y(t) for t in np.arange(330)*tau/330])
    s.add(cube(.067,1),stations@T(.0,4.611,R-.42)@S(.143,.296,.244),LACQUER)
    s.add(drum(8,.037),stations@T(.0,4.617,R-.57)@X(pi/2)@S(.062,.166,.062),BRASS)
    rings=np.stack([Y(t) for t in np.arange(36)*tau/36])
    for d in (1.,-1.):
        s.add(drum(12),rings@T(d*.249,2.38,R-.49)@S(.057,3.737,.057),LACQUER)
        for h in (.617,3.864,4.176):
            s.add(drum(21),rings@T(d*.249,h,R-.49)@S(.114,.157,.114),BRASS)
    # Narrow secondary bars on the observation deck, with forged collars.
    for sign in (-1.,1.):
        for x in np.linspace(1.83,6.6,22):
            p=x*sign
            s.cyl((p,2.687,-6.041),.016,.873,LACQUER,n=9)
            for h in (2.43,2.957):
                s.cyl((p,h,-6.041),.031,.057,BRASS,n=11)
        for j in range(22):
            z=-6.1-.233*j
            for x in (.191,3.27,5.674):
                s.cyl((x*sign,2.142,z),.023,.004,BRASS,n=11)

def focuser(s):
    # Racks, fine focus gears, rear field stop and a calibrated declination
    # wheel. All hardware rotates with the brass tube, clear of the bearing.
    for z,r in [(-7.496,.673),(-6.48,.825),(-5.824,1.154),(-4.614,1.212),(-3.29,1.449)]:
        for i,col in enumerate((BRASS,GOLD,LACQUER)):
            dome.band(s,(.0,.0,z+i*.043),r+.039,.071,.061 if i==0 else .024,col,X(pi/2))
        dome.bolts(s,T(z=z-.021)@Y(pi),48,r+.013,.019)
    dome.dial(s,(0,0,-7.912),.486,Y(pi),144)
    dome.bolts(s,T(z=-7.971)@Y(pi),24,.357,.013)
    for r,z in [(.173,-8.116),(.156,-8.207),(.111,-8.251),(.139,-8.26)]:
        s.cyl((0,0,z),r,.086,LACQUER,X(pi/2),n=67)
        s.hoop((0,0,z-.046),r,.011,BRASS,X(pi/2))
    s.add(ball(69,28),T(z=-8.317)@S(.114,.114,.044),dome.BLACK)
    for at in (-5.191,-3.69,-1.741):
        with s.scope(T(0,-1.267 if at<-4. else -1.439,at)@Y(pi/2)):
            dome.dial(s,(0,0,.077),.311,I,144)
            for k in (1,-1):
                s.cyl((0,0,k*.207),.109,.633,GOLD,X(pi/2),n=33)
                s.hoop((0,0,k*.431),.174,.023,BRASS,X(pi/2))
    rails=np.stack([Z(i*tau/24) for i in range(24)])
    for za,zb,r in [(-5.716,-4.619,1.218),(-3.96,-2.61,1.437),(-2.21,-.981,1.43)]:
        s.add(drum(11),rails@T(r,0,.5*(za+zb))@X(pi/2)@S(.011,zb-za,.011),LACQUER)
        for z in (za,zb):
            s.add(drum(13),rails@T(r,0,z)@Z(pi*.5)@S(.029,.087,.029),BRASS)
    for sign in (-1.,1.):
        phi=sign*.76
        with s.scope(Z(phi)):
            s.link((.0,-.846,-7.284),(.0,-1.249,-5.941),.039,BRASS)
            s.link((.0,-1.249,-5.941),(.0,-1.51,-4.199),.039,BRASS)
            s.cyl((0,-.876,-7.284),.124,.373,BRASS,X(pi/2))
            s.cyl((0,-.876,-7.481),.087,.211,LACQUER,X(pi/2))
            dome.dial(s,(0,-.876,-7.591),.198,Y(pi),96)

def hall():
    s=Scene()
    dome.meridian(s)
    dome.pedestal(s)
    with s.scope(dome.aim):
        dome.tube(s)
        focuser(s)
    dome.deck(s)
    frame(s)
    visitor(s)
    spray(s,3251,pos=(.0,6.,-.17),spread=(14.,10.,22.),vel=(.063,.043,.017),
          variation=(.08,.04,.031),color=(1.68,.78,.31),life=7.,r=.0029,mode=0,seed=2181)
    return s
