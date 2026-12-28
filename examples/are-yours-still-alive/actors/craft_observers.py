"""Hands on the declination wheel. Historical silhouettes seen from the gantry."""
from form import *
from craft_observatory import BRASS, GOLD, OAK, IRON, EBONY, STEEL, BLUE, ENAMEL, alignment

from craft_coats import LEATHER, heads, shoes, braid

COATS=("3b4854","493d3a","25303f","72331f")

@lru_cache(None)
def body():
    h=np.linspace(.56,1.53,64)[:,None]
    a=np.linspace(0,tau,71,endpoint=False)[None,:]
    w=np.interp(h,[.56,.74,.91,1.09,1.24,1.39,1.447,1.491,1.53],
                 [.297,.257,.197,.183,.199,.228,.226,.166,.068])
    d=np.interp(h,[.56,1.06,1.38,1.47,1.53],[.214,.137,.172,.158,.061])
    pleats=(.036-.028*np.clip((h-.56)*2.12,0.,1.))*np.cos(11*a+.404*np.sin(7.*h))
    pleats+=.0033*np.sin(31*a-13*h)+.0031*np.sin(63.*h+2.7*np.sin(a*4.))
    return surface((w+pleats)*np.cos(a),h+.009*np.sin(a*3.1+h),-(d+pleats)*np.sin(a),closed=True)

def crank(t):
    return -.69+1.17*smooth(59.49,63.919,t)

@lru_cache(None)
def sleeve():
    h=np.linspace(0.,1.,44)[:,None]
    a=np.linspace(.0,tau,35,endpoint=False)[None,:]
    r=np.interp(h,[0.,.04,.21,.56,.81,.94,1.],[.47,.79,1.,.876,.874,.735,.497])
    folds=.051*np.sin(h*47.+1.68*np.sin(3.*a-.91*h))+.021*np.sin(81.*h+3.16*np.cos(a*2.7))
    return surface((r+folds)*np.cos(a),h*1.23-.63,-(r+folds)*np.sin(a),closed=True)

def posture(c,task,number):
    # Keep both boots planted. The operating astronomers follow their
    # wheel and stand up as they pass the signal to the opposite pier.
    t=c.t
    shift=smooth(60.43+.139*number,63.463,t)
    if task==0:
        pitch=.136-.195*shift
        twist=-.142+.234*shift
    elif task==1:
        pitch=.057-.168*smooth(60.64,62.153,t)
        twist=.231-.406*smooth(60.7,62.73,t)
    elif task==2:
        pitch=.199-.227*smooth(61.91,63.617,t)
        twist=-.246+.169*shift
    else:
        pitch=.041-.136*shift
        twist=-.331+.439*smooth(61.3,63.94,t)
    lean=.033*sin(number*1.78+1.238*t)
    return T(y=.839)@X(pitch+.0131*cos(2.06*t+.58*number))@Y(twist)@Z(lean)@T(y=-.839)

def pose(c,side,task,number):
    shoulder=v([side*.203,1.392,.015])
    upper=posture(c,task,number)
    shoulder=upper[:3,:3]@shoulder+upper[:3,3]
    pole=v([side*.181,-.21,-.076])
    if task==0:
        ang=crank(c.t)
        hand=v([side*.291*cos(ang),1.223+side*.291*sin(ang),.382])
    elif task==1 and side==-1:
        # Raise the near arm clear of the face. The elbow swings forward
        # while the hand follows a short arc up from the hip.
        f=smooth(60.929,62.377,c.t)
        high=smooth(62.377,63.481,c.t)
        hand=v([-.269+.017*f,.863+.847*f+.081*high,
                .167+.151*f+.126*sin(pi*f)-.019*high])
        pole=v([-.093-.073*f,-.274,-.123+.229*f])
    elif task==2:
        hand=v([.167*side,1.148+.048*side,.433])
        hand=upper[:3,:3]@hand+upper[:3,3]
    else:
        hand=v([.264*side,.816,.116+.043*cos(1.74*c.t)])
        hand=upper[:3,:3]@hand+upper[:3,3]
    half=.5*(hand-shoulder)
    bend=unit(pole-half*np.dot(half,pole)/np.dot(half,half))
    elbow=shoulder+half+bend*sqrt(max(.001,.337**2-np.dot(half,half)))
    return shoulder,elbow,hand

def limb(s,side,task,number,coat):
    pointing=task==1 and side==-1
    def reach(c):
        return pose(c,side,task,number)
    def upper(c):
        a,b,_=reach(c)
        return bar(a,b,.091)
    def lower(c):
        _,a,b=reach(c)
        return bar(a,b,.073)
    s.add(sleeve(),upper,coat)
    s.add(sleeve(),lower,coat)
    with s.scope(lower):
        s.cyl((0.,.324,0.),.912,.24,LEATHER,n=19)
        for t in (.241,.399):
            s.hoop((0,t,0),.924,.027,GOLD,n=24)
        if not pointing:
            s.add(ball(22,16),T(y=.494)@S(.647,.22,.711),LEATHER)
            for k in range(4):
                s.add(ball(12,9),T(.109,.571,-.451+k*.29)@S(.51,.095,.164),LEATHER)
            s.add(ball(11,7),T(-side*.374,.526,-.313)@S(.321,.151,.22),LEATHER)
    s.add(ball(13,11),lambda c:T(reach(c)[1])@S(.074),coat)
    if pointing:
        def point(c):
            # Follow the wrist, then turn the extended index toward the sky.
            _,elbow,palm=reach(c)
            f=.713*smooth(61.63,62.421,c.t)
            finger=unit(mix(unit(palm-elbow),v([.041,.957,.287]),f))
            thumb=unit(v([1.,0.,0.])-finger*finger[0])
            m=T(palm)
            m[:3,:3]=np.column_stack([thumb,finger,np.cross(thumb,finger)])
            return m
        glove=mat("ae6443",.01,.481,.0,.08,846)
        with s.scope(point):
            s.add(ball(28,16),T(y=.004)@S(.043,.061,.027),glove)
            for i in range(4):
                x=(1.5-i)*.021
                joint=v([x,.082-.007*i,.014+.003*i])
                s.link((x,.023,.0),joint,.011,glove,12)
                s.add(ball(16,12),T(joint)@S(.0115),glove)
                end=v([x,.154,.019]) if i==0 else v([x,.03,.044])
                s.link(joint,end,.0097,glove,13)
                s.add(ball(16,12),T(end)@S(.0098),glove)
            s.link((.043,-.021,.0),(.012,.041,.046),.014,glove,11)

def observer(s,task,number):
    coat=mat(COATS[number%4],.028,.596,0.,.179,841)
    shoes(s,number)
    for k in (-1,1):
        limb(s,k,task,number,coat)
    def gaze(c):
        turn=.076+.046*sin(1.516*c.t+number)+.211*smooth(60.68,62.44,c.t)
        nod=.057+.349*smooth(60.61+.139*number,63.31,c.t)
        if task==2:
            nod=-.23+.417*smooth(61.91,63.34,c.t)
        if task==1:
            turn=-.173+.407*smooth(60.764,61.93,c.t)
        return T(.0,1.656,.031)@Y(pi+turn*(-1 if number%2 else 1))@X(nod)
    with s.scope(lambda c:posture(c,task,number)):
        s.add(body(),I,coat)
        with s.scope(gaze):
            heads(s,task,number)
        braid(s,number)
        if task==2:
            s.box((.0,1.127,.46),(.386,.038,.291),OAK,.041,X(-.49))
            s.box((.0,1.146,.46),(.373,.014,.283),ENAMEL,.041,X(-.49))

def station(s):
    s.box((.0,.481,.566),(.216,.962,.231),IRON)
    s.box((.0,.083,.566),(.684,.166,.643),BRASS)
    s.box((.0,1.128,.566),(.421,.583,.247),BLUE,.141)
    s.cyl((.0,1.223,.558),.108,.501,IRON,X(pi/2))
    with s.scope(lambda c:T(.0,1.223,.382)@Z(crank(c.t))):
        s.hoop((.0,.0,.0),.291,.029,BRASS,X(pi/2))
        s.hoop((.0,.0,.0),.258,.009,GOLD,X(pi/2))
        for i in range(4):
            s.add(drum(10),Z(i*pi/4)@S(.013,.562,.013),BRASS)
        s.cyl((0,0,.0),.088,.136,GOLD,X(pi/2),n=21)
        s.cyl((0,0,-.074),.06,.051,STEEL,X(pi/2),n=6)

def astronomers(s):
    for i,(x,z,turn,task) in enumerate([(-2.141,-8.461,.427,0),(-.577,-8.72,.176,1),
                                        (1.55,-8.037,-.72,2),(4.551,-8.186,-.93,0),
                                        (-4.696,-6.76,.619,3)]):
        k=1.0+.023*sin(i*8.31)
        with s.scope(T(x,2.14,z)@Y(turn)@S(.957*k,1.082*k,.981*k)):
            observer(s,task,i)
            if task==0:
                station(s)
