"""A pair of mechanical hands. Local units are centimetres.
The four knuckle positions, thumb base and limits are shared between the
pianist and the open palm. The score never drives the music synthesizer.
"""
from functools import lru_cache
from math import sin,cos,tau,pi,sqrt,hypot,atan2,acos
import numpy as np
from monument.geometry import Scene, mat, drum, ball, arch, wheel, cube, lathe, rim, surface, join, ribbon, solid
from monument.space import I,T,S,X,Y,Z,v,series,unit,bar,mix,smooth,ease
from monument.particles import spray
from field_materials import (GRAPHITE,STEEL,IVORY,OIL,COPPER,BRASS,ASH,PAINT,CHROME,
                             STEAM,EMBER,CINDER,OBSIDIAN,PEARL,LACQUER,STRING,BLOOM,VEIN,POLLEN)

JOINT=Z(.5*pi)
AXLE=X(.5*pi)
LENGTHS=((4.21,3.16,1.617),(4.46,3.39,1.771),(4.216,3.169,1.691),(3.616,2.833,1.619))
OFFSETS=(-3.23,-1.074,1.074,3.167)
WIDTHS=(.871,.921,.851,.779)
KEY=2.337
REAR=-11.317
DEPTH=17.883
VOICE=(.114,.443,.791,1.114,1.491,1.841,2.131)
ORDER=(1,3,0,2,1,0,2)
DELAY=-.146

MICA_BLUE=mat('77c3f6',.211,.276,1.691,.043,452)
@lru_cache(None)
def armour(stations,power=.753,segments=40):
    """Press a shell through (axial distance, x, y, width, thickness)
    stations. Independent radii at each station leave the casting round
    at the joint and flat in the middle, with a returned end lip.
    """
    from scipy.interpolate import PchipInterpolator
    knots=np.arange(len(stations))
    z,cx,cy,rx,ry=PchipInterpolator(knots,stations)(np.linspace(0,len(knots)-1,37)).T
    a=np.linspace(0.,tau,segments,endpoint=False)[None,:]
    def roll(x):return np.sign(x)*abs(x)**power
    return surface(cx[:,None]+rx[:,None]*roll(np.cos(a)),
                   cy[:,None]+ry[:,None]*roll(np.sin(a)),z[:,None],closed=True)

def arcwire(s,path,r,surf,n=9):
    from scipy.interpolate import CubicSpline
    points=CubicSpline(np.arange(len(path)),path)(np.linspace(0,len(path)-1,19))
    s.add(ribbon(points,r,n),I,surf)

def joint(s,r,wide,polish=False):
    # Rose-engine turned caps, recessed socket and collar. One tiny pilot
    # diode replaces the luminous line around every interphalangeal joint.
    s.cyl((0.,.0,.0),r,wide,OIL,JOINT,n=37)
    for k in (-1,1):
        for size,x,w,metal in [(.941,.447,.116,STEEL),(.807,.516,.039,BRASS),
                                (.687,.531,.063,GRAPHITE),(.506,.556,.036,STEEL),
                                (.341,.57,.031,OIL),(.221,.589,.016,CHROME)]:
            s.cyl((k*x*wide,.0,.0),size*r,w*wide,metal,JOINT,n=37 if metal!=CHROME else 6)
        s.hoop((k*.572*wide,0.,0.),.441*r,.009,BRASS,JOINT,n=27)
        if polish:
            for i in range(7):
                a=tau*i/7.
                s.cyl((k*.544*wide,.754*r*cos(a),.754*r*sin(a)),.067*r,.023,OIL,JOINT,n=7,b=0)
            s.cyl((k*.554*wide,.742*r,.0),.052*r,.014,STEAM,JOINT,n=9,b=0)
        else:
            for i in range(3):
                a=tau*i/3.
                s.cyl((k*.564*wide,.604*r*cos(a),.604*r*sin(a)),.041*r,.011,BRASS,JOINT,n=9,b=0)

@lru_cache(None)
def cap(length,w):
    # Length measured along the tendon from one rotation axis to the next.
    shape=((.061,.0,.221,.19,.037),(.117,.0,.193,.431,.237),
           (.239,.0,.151,.691,.416),(.397,.0,.131,.759,.484),
           (.639,.0,.124,.731,.471),(.783,.0,.131,.697,.41),
           (.867,.0,.141,.491,.343),(.94,.0,.217,.117,.037))
    return armour(tuple((-z*length,x*w,y*w,rx*w,ry*w) for z,x,y,rx,ry in shape))

def segment(s,length,w,index):
    distal=index==2
    joint(s,.687*w,1.447*w,not distal)
    s.add(cap(length,w),I,IVORY if not distal else STEEL)
    s.add(ball(31,17),T(0.,-.131*w,-.49*length)@S(.579*w,.394*w,.46*length),GRAPHITE)
    if distal:
        s.add(ball(37,19),T(0.,.0,-length*.891)@S(.573*w),OIL)
        s.add(ball(27,15),T(0.,.19*w,-length*.604)@S(.547*w,.364*w,.649*w),IVORY)
        for j in range(4):
            t=.744+.031*j
            rad=sqrt(max(.0,(.573*w)**2-((t-.891)*length)**2))
            if rad>.21:
                s.hoop((0.,0.,-t*length),rad,.011,GRAPHITE,AXLE,n=29)
    for k in (-1,1):
        x=.651*w*k
        for portion,wid,metal in [(.664,.111,STEEL),(.794,.076,CHROME)]:
            p=(x,-.163*w,-(.231 if metal==STEEL else .539)*length)
            q=(x,-.181*w,-portion*length)
            s.link(p,q,wid*w,metal,n=13)
        s.link((x,-.164*w,-.59*length),(x,-.171*w,-.649*length),.129*w,BRASS,n=11)
        # A slender black flexor shrouded by fine bronze braids.
        arcwire(s,[(.393*k*w,-.27*w,-.149*length),(.437*k*w,-.433*w,-.359*length),
                   (.421*k*w,-.381*w,-.649*length),(.373*k*w,-.266*w,-.799*length)],
                .061*w,COPPER if not distal else GRAPHITE)
        arcwire(s,[(.347*k*w,.361*w,-.177*length),(.433*k*w,.566*w,-.401*length),
                   (.411*k*w,.537*w,-.601*length),(.311*k*w,.417*w,-.791*length)],.019*w,BRASS)
    # Recessed spine and two rows of minute slots on the nacreous cap.
    s.add(ball(21,11),T(0.,.558*w,-.483*length)@S(.197*w,.094*w,.231*length),STEEL)
    s.add(ball(17,9),T(0.,.601*w,-.483*length)@S(.142*w,.061*w,.214*length),GRAPHITE)
    if not distal:
        for i in range(6):
            s.add(ball(11,7),T(0.,.664*w,-(.376+.041*i)*length)@S(.089*w,.009*w,.021),BRASS)

def wrist(s):
    # Carpal arch, with a two-piece nacre shell. The four metacarpals
    # fan out independently around the bearing in the centre of the palm.
    s.add(armour(((-.149,0.,.0,2.77,.037),(.13,0.,.0,3.717,.561),
            (.843,-.091,.0,4.117,.796),(2.713,-.093,-.061,4.176,.969),
            (4.791,-.171,.0,3.967,.981),(6.311,-.093,.0,3.349,1.071),
            (7.17,.0,.0,2.24,1.11),(7.81,.0,.0,1.71,.737)),.681),I,GRAPHITE)
    scale=armour(((.031,.0,.017,.19,.043),(.387,.0,.119,.637,.281),
             (.81,.0,.216,.904,.453),(2.341,.0,.19,.883,.631),
             (3.361,.0,.14,.787,.677),(4.931,.0,.071,.541,.491),
             (5.616,0.,.0,.161,.237),(5.937,0.,-.031,.043,.019)))
    for i,x in enumerate(OFFSETS):
        s.add(ball(27,15),T(x,.0,.647)@S(.939,.871,1.317),STEEL)
        m=T(x,.612,.171)@Y(-x*.097)
        s.add(scale,m,IVORY)
        for k in (-1,1):
            arcwire(s,[(x+.247*k,1.07,.841),(x*.813+.281*k,1.474,2.631),
                     (x*.641+.143*k,1.36,3.813),(x*.491+.126*k,1.097,5.17)],.034,BRASS)
            s.link((x+.246*k,-.831,.617),(x*.414+.29*k,-.971,6.491),.164,OIL,n=14)
            s.link((x+.246*k,-.951,.617),(x*.414+.29*k,-1.013,6.491),.079,CHROME,n=13)
        s.add(ball(19,11),m@T(.0,.813,2.537)@S(.217,.084,1.237),GRAPHITE)
        for j in range(7):
            s.add(ball(11,7),m@T(.0,.901,2.117+.174*j)@S(.136,.019,.036),
                  BRASS if j!=2 else MICA_BLUE)
        s.add(ball(19,11),T(x*.479,1.13,5.337)@S(.341,.129,.421),STEEL)
    for k in (-1,1):
        m=T(3.363*k,-.137,.0)@Y(-.151*k)
        shell=armour(((.147,0.,.031,.117,.097),(.737,.031,-.117,.677,.681),
                    (1.971,.071,.0,.943,1.037),(3.041,.081,-.037,1.091,1.114),
                    (4.771,.061,.17,.97,1.017),(5.947,-.13,.221,.663,.777),
                    (6.791,-.231,.241,.287,.137),(7.13,-.41,.217,.031,.067)),.813)
        s.add(shell,m@S(k,1,1),IVORY)
        # Perforated spey-plate and two braided traction cables wrap
        # around the side instead of terminating at the edge of a box.
        plate=m@T(k*1.017,.017,3.261)@Z(-.083*k)
        s.add(ball(37,21),plate@S(.193,.667,1.881),OIL)
        s.add(ball(37,21),plate@T(.041*k,0,0)@S(.169,.597,1.747),STEEL)
        for h in range(11):
            a=(h-5)*.216
            mm=plate@T(k*(.193-.032*a*a),.0,a)@X(-.291)
            s.add(ball(15,9),mm@S(.049,.441-.086*a*a,.071),GRAPHITE)
        for h in (-1,1):
            p=plate@T(.161*k,.0,1.371*h)@JOINT
            s.add(drum(21),p@S(.137,.063,.137),BRASS)
            s.add(drum(6),p@S(.061,.077,.061),OIL)
            guide=[(k*3.431,h*.471,.217),(k*4.141,h*.487,1.911),
                   (k*4.057,h*.661-.137,3.371),(k*3.674,h*.673-.067,4.913),
                   (k*2.761,h*.717,6.537),(k*1.537,h*.631,7.371)]
            arcwire(s,guide,.086,GRAPHITE,11)
            arcwire(s,[(x+.061*k,y+.033*h,z) for x,y,z in guide],.036,COPPER)
    for metal,r,d in [(STEEL,1.761,-.897),(OIL,1.436,-1.131),(COPPER,1.231,-1.191),
                       (GRAPHITE,.911,-1.237),(STEEL,.531,-1.261),(MICA_BLUE,.177,-1.313)]:
        s.cyl((.0,d,3.413),r,.231,metal,n=57)
    for r,y,m in [(1.31,-1.223,BRASS),(.69,-1.346,STEEL),(.394,-1.396,OIL),(.321,-1.392,BRASS)]:
        s.hoop((.0,y,3.413),r,.023,m,n=53)
    for i in range(27):
        a=tau*i/27.
        p=T(0.,-1.304,3.413)@Y(a)@T(x=1.111)
        s.add(ball(11,7),p@S(.071,.021,.027),GRAPHITE)
        if i%3==0:
            s.add(drum(7),p@T(x=.376,y=.081)@S(.066,.061,.066),CHROME)
    s.add(ball(41,23),T(0.,.0,7.47)@S(2.316,1.67,1.947),GRAPHITE)
    for j in range(9):
        z=7.39+.397*j
        s.cyl((0.,.0,z),1.781+.061*j,.317,STEEL if j%2==0 else OIL,AXLE,n=39)
    for i in range(7):
        a=i*tau/7
        arcwire(s,[(1.719*cos(a),1.39*sin(a),6.31),(1.741*cos(a),1.63*sin(a),7.691),
                (2.31*cos(a),2.23*sin(a),8.793),(2.419*cos(a),2.38*sin(a),10.731),
                (1.921*cos(a),2.31*sin(a),12.71)],.173,COPPER if i%2 else GRAPHITE,9)
    for r,z,h,m in [(2.537,10.741,.713,GRAPHITE),(2.571,11.337,.271,BRASS),
                     (2.631,11.57,.047,MICA_BLUE),(2.731,12.137,.961,IVORY),
                     (2.841,12.731,.177,GRAPHITE),(2.671,13.07,.467,CHROME),
                     (2.914,17.713,9.117,IVORY),(2.711,32.17,31.61,GRAPHITE)]:
        s.cyl((.0,.0,z),r,h,m,AXLE,n=39)
    for j in range(13):
        t=tau*j/13.
        s.add(ball(19,11),Z(t)@T(2.913,.0,18.127)@S(.063,.161,3.717),GRAPHITE)
        s.add(cube(.011,1),Z(t)@T(2.771,.0,31.11)@S(.231,.279,16.113),STEEL)

def thumb(s,cradle):
    yaw=.951 if cradle else .774
    s.add(ball(27,17),T(-3.691,-.471,4.516)@S(1.47,1.371,2.11),IVORY)
    def pivot(c):
        return T(-3.693,-.516,4.39)@Y(yaw+.167*c.aux[1,2])@X(-.477 if cradle else -.31)
    with s.scope(pivot):
        segment(s,3.617,1.077,0)
        with s.scope(T(z=-3.617)@Y(-.91)@X(-.197 if cradle else -.114)):
            segment(s,2.916,.947,1)
            with s.scope(T(z=-2.916)@Y(-.451)@X(-.43 if cradle else .226)):
                segment(s,2.173,.93,2)

def stroke(t,index):
    # The hammer travels only while the pad is seated. Give the hand
    # a distinct preparation and recovery instead of suspending the
    # fingertip a fraction of a centimetre above a moving key.
    return max((smooth(when-.066,when,t)*(1.-smooth(when+.044,when+.147,t))
                for when,who in zip(VOICE,ORDER) if index==who),default=.0)

def flight(t,index):
    return 1.-max((smooth(when-.194,when-.066,t)*(1.-smooth(when+.147,when+.284,t))
             for when,who in zip(VOICE,ORDER) if index==who),default=.0)

def dip(t,index):return .064*stroke(t,index)
def knuckles(t):return 4.941+.101*sin(4.711*t)-.059*sin(8.019*t)
def head(i):return 2.71+.561*float(i!=1)
def start(i):return 9.223-.87*(i==3)
def where(j):
    if 0<=j<4:return j,0.
    if -9<=j<=-6:return -6-j,DELAY
    return -1,.0

@lru_cache(140)
def bend(t,index):
    # The underside of the terminal pad is a sphere. Rotate its centre
    # around the key hinge in the same frame as the ivory top.
    a,b,d=LENGTHS[index]
    contact=stroke(t,index)
    lift=flight(t,index)
    dkey=head(index)-REAR
    angle=dip(t,index)
    pad=.573*.863*WIDTHS[index]
    y=pad*cos(angle)+.781*lift-dkey*sin(angle)
    depth=REAR+dkey*cos(angle)+pad*sin(angle)
    theta=-1.24-.121*contact+.071*lift
    x2=start(index)-depth-d*.891*cos(theta)
    y2=y-knuckles(t)-d*.891*sin(theta)
    a2=hypot(x2,y2)
    alpha=atan2(y2,x2)+acos(np.clip((a*a+a2*a2-b*b)/(2.*a*a2),-.999,.999))
    beta=atan2(y2-a*sin(alpha),x2-a*cos(alpha))
    return alpha,beta,theta

def player(s,offset=0.):
    def elapsed(c): return c.local+offset
    with s.scope(lambda c:T(0,knuckles(elapsed(c)),9.223)):
        with s.scope(lambda c:X(-.204-.027*sin(elapsed(c)*4.11))@Z(.049*sin(elapsed(c)*3.11))):
            wrist(s)
            thumb(s,False)
        for i in range(4):
            a,b,d=LENGTHS[i]
            w=WIDTHS[i]
            p=T((i-1.5)*KEY,0.,start(i)-9.223)
            with s.scope(lambda c,i=i,p=p:p@X(bend(elapsed(c),i)[0])):
                segment(s,a,w,0)
                with s.scope(lambda c,i=i,a=a:T(z=-a)@X(bend(elapsed(c),i)[1]-bend(elapsed(c),i)[0])):
                    segment(s,b,w*.921,1)
                    with s.scope(lambda c,i=i,b=b:T(z=-b)@X(bend(elapsed(c),i)[2]-bend(elapsed(c),i)[1])):
                        segment(s,d,w*.863,2)

def keyboard():
    from field_action import keys,action
    s=Scene()
    keys(s)
    action(s)
    player(s)
    # The second thumb is on the other side. Its bass response trails
    # the main instrument, including the keys, rods, hammers and strings.
    with s.scope(T(-KEY*9,.0,.0)@S(-1.,1.,1.)):
        player(s,DELAY)
    return s

def room(c):
    c.sun=(-.47,.73,-.917)
    c.key=(2.91,2.417,1.831)
    c.sky=(.027,.049,.107)
    c.horizon=(.037,.043,.071)
    c.shadow=(.0,3.,.0,19.)
    c.penumbra=.041
    c.env=.247
    c.ambient=.691
    c.bloom=.831
    c.grit=.511
    c.contrast=1.071
    c.vignette=.841
    c.fog=(.017,.041,.087)
    c.density=.0037
    c.exposure=1.
    c.aux[0]=[c.local,0,0,0]

def strings(c):
    room(c)
    c.type=514.
    u=c.u
    c.lamp(0,(-6.17,6.12,-4.21),(481.,213.,83.),2.013)
    c.lamp(1,(6.241,13.71,9.713),(57.13,171.,313.),3.61)
    c.lamp(2,(-17.317,9.31,9.71),(211.61,317.,513.31),2.71)
    c.lamp(3,(-9.31,13.31,-8.719),(431.,221.17,59.1),1.37)
    c.shade(0,.71,(0.,1.414,2.31),13.)
    c.shade(1,.73,(1.,1.714,4.31),17.)
    c.aux[1]=[flight(c.local,i) for i in range(4)]
    c.aux[4]=[flight(c.local+DELAY,i) for i in range(4)]
    c.aux[2]=[stroke(c.local,i) for i in range(4)]
    c.aux[3]=[stroke(c.local+DELAY,i) for i in range(4)]
    c.key=(1.61,1.37,1.17)
    c.sun=(-.347,.611,-.799)
    c.shadow=(-3.,1.,.0,17.)
    c.penumbra=.027
    c.exposure=1.073
    c.bloom=.617
    glide=.49*u+.51*smooth(-.11,1.21,u)
    a=-.373+1.14*glide
    dist=16.391+6.717*glide
    aim=v((.741-2.27*glide,1.373+1.117*glide,3.817+.317*glide))
    eye=aim+v((cos(a)*dist,4.371+5.713*glide,sin(a)*dist))
    weights=np.exp(-((np.asarray(VOICE)-c.local)/.241)**2)
    x=float(np.average((np.asarray(ORDER)-1.5)*KEY,weights=weights))
    focus=float(np.linalg.norm(eye-v([.719+.51*x,1.193,3.713])))
    c.camera(eye,aim,32.13+3.1*glide+14.37*c.tall,-6.27+7.771*glide,
             aperture=.163+.11*glide,focus=focus,near=.47,far=277.)

def relax(c):
    return smooth(.113,.913,c.u)

def cradle(s):
    with s.scope(Y(.5*pi)@Z(pi)):
        with s.scope(X(.176)):
            wrist(s)
            thumb(s,True)
        for i in range(4):
            a,b,d=LENGTHS[i]
            w=WIDTHS[i]
            startp=T(OFFSETS[i],0.,-.19+.231*abs(i-1.6))
            def pivot(c,i=i,p=startp):
                curl=relax(c)
                return p@Y((1.5-i)*(.051+.076*curl))@X(-.317+.471*curl-.037*i)
            with s.scope(pivot):
                segment(s,a,w,0)
                with s.scope(lambda c,i=i,a=a:T(z=-a)@X(-.697+.341*relax(c)-.041*i)):
                    segment(s,b,w*.921,1)
                    with s.scope(lambda c,i=i,b=b:T(z=-b)@X(-.831+.34*relax(c)+.057*i)):
                        segment(s,d,w*.863,2)

# Rose dimensions are in the same centimetre frame as the mechanism.
CALYX=T(-1.17,4.217,-.861)@Z(.463)@X(.619)
DEW=mat('cd4e60',.07,.129,0,.0,521)
MIDRIB=mat('879653',.0,.571,0,.143,522)

def petal(layer,phase,radius,tip,width,drift,roll,asym):
    """A rolled edge, a dished blade and a narrowing claw at the receptacle.

    Each lamina overlaps the neighbouring one from one side only. Near
    the axis the outer lip coils back tight against the next petal.
    """
    t=(.5-.5*np.cos(np.linspace(.0,pi,71)))[:,None]
    u=np.linspace(-1.,1.,79)[None,:]
    core=layer/7.
    size=1.-core*.6
    rib=np.sin(13.*u+3.711*t+phase)
    wave=np.sin(5.1*u+4.41*t+phase)
    micro=np.sin(39.*u+7.61*t+phase)*np.sin(13.*u+phase)
    top=t*(1.-(.244+.087*core)*u**4-.097*u*u+.047*asym*u)
    ruffle=size*t**4*(.041*wave+.022*rib+.013*micro+.0047*np.sin(71.*u+phase))
    span=width*(.323+.763*np.sin(.66*pi*t)**.773)
    theta=u*span+(.21+.374*core)*t+asym*.093*u*u-.053*wave*t
    lip=np.clip((t-.686-.039*wave)/.314,0.,1.)
    fold=.5-.5*np.cos(pi*lip)
    # A true backcurl, so the highlight sweeps over the edge with the lens.
    base=.113+.134*(1.-core)
    power=.907-.217*core
    radius_curve=base*(1.-top)+radius*(.691*top**power+.309*np.sin(top*pi*.631))
    wrap=(.321-.217*core)*u*top
    flare=roll*(.37+.63*np.cos(u*1.17))*fold
    drape=drift*(-.41*u*u+.26*u)*t**1.37
    r=radius_curve+wrap+flare+drape+.068*size*wave*t+.028*size*rib*t*t+ruffle
    r+=.113*size*np.sin(top*pi)
    y=.059*layer+tip*top*(1.213-.213*top)+.321*size*np.sin(top*pi)
    y-=flare*(.52+.57*lip)+.073*size*lip*lip
    y+=top*(.147*asym*u+.056*size*wave)+ruffle+.071*core*u
    y-=.087*size*t**11*np.exp(-((u-.17*asym)/.19)**2)
    x=r*np.cos(theta)
    z=r*np.sin(theta)
    uv=np.stack(np.broadcast_arrays(.5+.5*u,t),axis=-1)
    return surface(x,y,z,uv=uv)

def drops(s,mesh,lod,seed):
    """Attach small, asymmetric menisci directly to the curved petal skin."""
    rng=np.random.default_rng(seed)
    spots=mesh.data.reshape(71,79,-1)
    n=rng.integers(1,4) if lod<4 else 1
    for i in range(n):
        pt=spots[rng.integers(43,58),rng.integers(15,67)]
        hv=unit(pt[3:6])
        axis=unit(np.cross(hv,v([.117,1.,.313])))
        m=I.copy()
        size=(.023+.061*rng.random()**2)*(.61 if lod>=4 else 1.)
        m[:3,0]=axis*size*.97
        m[:3,1]=hv*size*.791
        m[:3,2]=np.cross(axis,hv)*size*(1.+.17*rng.random())
        m[:3,3]=pt[:3]+.197*size*hv
        s.add(ball(21,13),m,DEW)

def foliate(s,pose,scale,phase,sepal=False):
    """Serrated leaflet with separate raised midrib and secondary veins."""
    t=np.linspace(0.,1.,126)[:,None]
    u=np.linspace(-1.,1.,31)[None,:]
    rise=np.sin(pi*t)**.857
    teeth=.037*np.cos(34.*pi*t+phase+.14*np.sin(47.*t))
    width=(.253 if sepal else .587)*rise*(1.+.241*(1.-t)+teeth*abs(u)**3)
    x=2.67*t
    y=(.143+.063*np.cos(5.1*t+phase))*rise+.147*np.sqrt(u*u+.03)*rise
    y+=.034*rise*np.sin(43.1*t-3.*abs(u))+(.14*np.sin(4.*t+phase))*u
    y-=.371*t**3
    z=width*u+.137*np.sin(3.21*t)*t
    if sepal:
        x=x*.727
        y-=.77*t*t
    uv=np.stack(np.broadcast_arrays(.5+.5*u,t),axis=-1)
    leaf=surface(x,y,z,uv=uv)
    with s.scope(pose@S(scale)):
        s.add(leaf,I,VEIN,extra=(1.,phase,0.,0.))
        if sepal:return
        blade=leaf.data.reshape(126,31,9)
        s.pipe(blade[::3,15,:3],np.linspace(.027,.003,42),MIDRIB,9)
        veins=[]
        for j in range(13,111,12):
            for k in (-1,1):
                line=np.array([blade[min(124,j+round(1.09*i)),15+k*i,:3] for i in range(13)])
                veins.append(ribbon(line,np.linspace(.008,.002,13),6))
        s.add(join(*veins),I,MIDRIB)

def petal_light(pieces):
    """Gather hemispherical light on both sides of the folded flower.

    Each sample projects the complete calyx into a small depth map. Use
    this only to attenuate bounced light in the tight interstices. Sun and
    area lights cast shadows from the live petal geometry every subframe.
    """
    import cv2
    from scipy.ndimage import maximum_filter
    points=np.concatenate([mesh.data[:,:3]@m[:3,:3].T for mesh,m in pieces])
    normals=np.concatenate([mesh.data[:,3:6]@m[:3,:3].T for mesh,m in pieces])
    points[:,1]-=1.37
    n=len(points)
    gain=np.zeros(n,'f')
    weight=np.zeros(n,'f')
    res=296
    count=51
    for j in range(count):
        c=1.-1.87*(j+.5)/count
        r=sqrt(1.-c*c)
        a=2.39996323*j
        light=v([r*cos(a),c,r*sin(a)])
        x=unit(np.cross(light,v([.0,1.,.0])))
        y=np.cross(x,light)
        xq,yq,d=(points@v([x*31.1,y*31.1,light]).T).T
        ix=np.clip((xq+res*.5).astype('i'),0,res-1)
        iy=np.clip((yq+res*.5).astype('i'),0,res-1)
        screen=np.full((res,res),-9.,'f')
        np.maximum.at(screen,(iy,ix),d)
        z=maximum_filter(screen,3)[iy,ix]
        cosine=np.abs(normals@light)
        w=(cosine+.116)*(.751+.47*c)
        visibility=np.clip(1.-(z-d-.057)/(.13+.057*(1.-cosine)),.0,1.)
        gain+=visibility*w
        weight+=w
    start=0
    for mesh,_ in pieces:
        end=start+len(mesh.data)
        wet=(gain[start:end]/weight[start:end]).reshape(71,79)
        mesh.data[:,8]=cv2.GaussianBlur(wet,(5,5),.91).ravel()
        start=end

def flower(s):
    from scipy.interpolate import CubicSpline
    rng=np.random.default_rng(5917)
    port=Y(.5*pi)@Z(pi)@X(.176)
    # A gentle pair of sprung collets sit on the moving bearing. Keep
    # the cut stem above its crown and run it inside both padded collars.
    for z in (3.071,4.177):
        x=.177
        m=port@T(x,-1.677,z)
        s.add(rim(.179,33,9),m@AXLE@S(.161),BRASS)
        s.add(rim(.093,33,7),m@AXLE@S(.134),GRAPHITE)
        for sign in (-1,1):
            foot=port@T(x+sign*.161,-1.431,z)@Z(-sign*.217)
            s.add(ball(17,11),foot@S(.063,.231,.131),BRASS)
            s.add(ball(17,11),foot@T(0.,.097,0.)@S(.097,.181,.137),GRAPHITE)
    def seat(z):return tuple((port@v([.177,-1.677,z,1.]))[:3])
    stalk=v([seat(4.847),seat(4.177),seat(3.071),seat(2.277),(1.051,2.011,.111),
             (-.227,2.264,-.214),(-.83,2.891,-.943),(-1.067,3.717,-1.23),(-1.17,4.217,-.861)])
    s.add(ball(19,9),port@T(.177,-1.677,4.847)@S(.106,.106,.019),MIDRIB)
    along=np.linspace(0.,1.,97)
    line=CubicSpline(np.linspace(0.,1.,len(stalk)),stalk)(along)
    s.pipe(line,.091+.015*np.cos(6.*along)+.064*along**9,VEIN,23)
    for i,(index,yaw,lift,size) in enumerate([(41,.67,.637,1.17),(53,-.973,.13,.81),
                                               (68,2.79,-.063,1.31)]):
        p=line[index]
        foliate(s,T(p)@Y(yaw)@Z(lift)@X(-.87-.17*i),size,i*1.391)
    with s.scope(CALYX):
        s.add(ball(29,17),T(0.,-.141,0.)@S(.451,.567,.444),VEIN)
        for i in range(5):
            foliate(s,Y(i*tau/5.-.13)@Z(.19-.04*(i%3)),1.,i*1.71,True)
        # From the spreading guard petals to the little tube in the centre.
        rows=[(7,2.777,1.41,.626,.661),(7,2.484,1.828,.748,.581),
              (6,2.127,2.217,.813,.573),(6,1.811,2.39,.863,.491),
              (5,1.434,2.51,.966,.349),(5,1.029,2.66,1.187,.268),
              (4,.674,2.666,1.278,.147),(3,.334,2.671,1.647,.047)]
        pieces=[]
        for layer,(count,radius,lift,width,roll) in enumerate(rows):
            for i in range(count):
                phase=tau*i/count+1.271*layer+.171+rng.uniform(-.103,.103)
                drift=rng.uniform(-.291,.251)*(1.-.081*layer)
                height=lift+rng.uniform(-.186,.191)*(1.09-layer*.071)
                r=radius*rng.uniform(.967,1.034)
                width1=width*rng.uniform(.931,1.076)
                turn=roll*rng.uniform(.81,1.11)
                mesh=petal(layer,phase,r,height,width1,drift,turn,rng.uniform(-1.,1.))
                normal=Y(-phase)
                pieces.append((mesh,normal))
                def unfold(c,m=normal,offset=phase,k=layer):
                    t=smooth(.03+.021*k,1.14,c.u)
                    tilt=.027*sin(2.84*c.local+offset)+(.191-.023*k)*(1.-t)
                    return m@Z(tilt)@S(.949+.051*t,1.,.949+.051*t)
                with s.scope(unfold):
                    s.add(mesh,I,BLOOM,extra=(float(layer),i,phase,float(rng.random())))
                    if ((i+3*layer)%3==1 or (i+layer)%4==2) and layer<6:
                        drops(s,mesh,layer,911+layer*31+i)
        petal_light(pieces)
        # The folded heart has no exposed anthers.
        t=np.linspace(0.,1.,45)[:,None]
        u=np.linspace(0.,1.,177)[None,:]
        phi=tau*(u*1.891-.297+.091*t)
        r=(.034+.317*u)*(.773+.227*t)+.014*np.cos(2.*phi)
        y=2.079+1.119*t-.216*u*t+t**3*(.093*np.cos(1.7*phi)+.021*np.sin(3.41*phi))
        s.add(surface(r*np.cos(phi),y,r*np.sin(phi)),I,BLOOM,extra=(7.,.0,1.77,.791))
        s.add(ball(21,17),T(0.,1.91,0.)@S(.31,.373,.337),mat('5e0413',0,.741,0,0,523))

def carry(c):
    u=c.u
    lift=ease(u)
    return T(3.17-2.117*lift,-2.14+3.261*lift,-2.17+2.417*lift)@Y(-.33+.417*u)@Z(-.207+.157*lift)@X(.137)

def offer():
    s=Scene()
    with s.scope(carry):
        cradle(s)
        flower(s)
    rng=np.random.default_rng(1733)
    # A distant covered street seen across the plaza. The blurred brass
    # mouldings repeat the arches in the reverse angle of the procession.
    lamp=mat('ffbf78',.037,.371,3.717,.097,452)
    wick=mat('ffe0bb',.0,.571,1.173,.137,452)
    bronze=mat('644832',.77,.41,0,.37,451)
    stone=mat('33323a',.19,.47,0,.319,451)
    for k in range(2):
        pitch=21.31+3.1*k
        for j in range(-7,8):
            x=(j+.37+.21*k)*pitch
            z=-69.-54.*k-7.31*j
            with s.scope(T(x,-6.34,z)@Y(.391)):
                radius=.43*pitch
                s.cyl((0.,-23.,0.),1.81,47.,stone,n=27)
                s.cyl((0.,-.43,0.),2.177,1.981,bronze,n=27)
                s.cyl((0.,14.91,-1.),1.831,30.,stone,n=24)
                half=pitch*.5
                s.add(arch(radius,radius+1.93,2.1),T(half,0,0),stone)
                s.add(arch(radius-.47,radius,.52),T(half,0,1.12),bronze)
                s.add(arch(radius+.371,radius+.51,.17),T(half,.0,1.167),wick if j%3!=0 else bronze)
                for dx in (-1.71,1.71):
                    s.link((dx,-43.,1.43),(dx,.0,1.43),.111,bronze,n=9)
                if (j+k)%3:
                    s.add(ball(11,7),T(.0,-4.-j*.27,2.217)@S(.331,1.21,.331),lamp)
                for index in range(7):
                    y=-17.-4.7*index
                    if rng.random()<.57:
                        s.add(ball(11,7),T(rng.uniform(3.,16.),y,-9.)@S(rng.uniform(.17,.61)),lamp)
                s.box((half,16.,-1.),(pitch,13.71,1.3),stone,.027)
                # The upper colonnade is visible only in the pullback.
                for n in range(5):
                    a=(n+.5)*pitch/5.
                    s.box((a,18.617,0.),(2.311,11.331,.49),bronze,.031)
                    s.box((a,19.41,.331),(1.817,8.17,.071),wick if (n+j)%3 else stone,.021)
                    s.cyl((a,17.87,.831),.11,12.21,bronze,n=11)
                    s.add(ball(9,7),T(a,12.7,.74)@S(.181,.341,.171),lamp)
                for n in range(3):
                    s.cyl((half,8.13+.777*n,.0),.137,pitch,bronze,JOINT,n=13)
                s.add(arch(radius-1.31,radius-1.191,.11),T(half,.0,1.017),bronze)
                if (j+k)%2:
                    s.add(ball(13,7),T(half,-1.713,1.087)@S(.377,.691,.34),lamp)
                    s.cyl((half,2.37,1.117),.113,8.31,bronze,n=13)
    spray(s,273,pos=(.0,6.11,-.47),spread=(14.,5.11,4.91),vel=(-.81,.69,.17),
          variation=(1.61,.39,.61),g=(.04,-.091,.131),color=(.81,.427,.157),r=.0077,life=2.97,seed=637)
    return s

def nurture(c):
    u=c.u
    room(c)
    c.t=c.local
    c.type=515.
    c.key=(1.719,1.093,.611)
    c.sun=(-.37,.77,-.619)
    c.shadow=(-.4,4.,.0,13.)
    c.penumbra=.051
    c.aux[1,2]=relax(c)
    m=carry(c)
    bud=(m@CALYX@v([0.,2.11,0.,1.]))[:3]
    c.aux[2]=[*bud,relax(c)]
    c.lamp(0,bud+v([-4.717,5.117,-2.741]),(247.,117.,71.),1.173)
    c.lamp(1,bud+v([4.3,1.74,7.77]),(79.,119.,167.),2.731)
    c.lamp(2,(7.147,9.71,3.413),(97.,69.,44.),2.731)
    c.lamp(3,(-5.147,-.71,-4.413),(4.71,39.,93.),1.37)
    c.shade(0,.63,bud,6.7)
    c.shade(1,.714,bud,8.14)
    pull=.19*u+.81*smooth(-.097,1.017,u)
    aim=bud+v([2.214*pull-.301,-1.713*pull-.411,.0])
    delta=v([-.333+.623*pull,.371-.31*pull,1.])
    eye=aim+unit(delta)*(14.381+12.17*pull)
    focus=float(np.linalg.norm(eye-bud))-.171+.473*pull**3
    c.camera(eye,aim,23.21+6.53*pull+(13.57+6.*pull)*c.tall,-7.137+10.137*pull,
             aperture=.179+.357*pull,focus=focus,near=.291,far=277.)
    c.exposure=1.011
    c.contrast=1.087
    c.grit=.361
