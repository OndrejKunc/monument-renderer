"""Three people and three ways of looking up. No front-facing portraits.

Scale the skeleton around the hip joint. The raised hand is pivoted at
shoulder, elbow and wrist. Tailor the outer skin around the pose, including
the seated observer who rests an elbow on a bent knee.
"""
from functools import lru_cache
from math import pi, tau
import numpy as np
from scipy.interpolate import PchipInterpolator
from monument.geometry import mat, Shape, ball, surface, gridcols, ribbon, join
from monument.space import T, S, X, Y, Z, I, v, bar, smooth, unit
from ground_alpine import stone, SLATE
import mind_groom
import mind_hands

LEATHER=mat('4d3023',.0,.591,.0,.091,333)
THONG=mat('916443',.0,.641,.0,.017,333)
PANTS=mat('423731',.0,.819,.0,.071,334)
SKIN=mat('ae6b43',.017,.617,.0,.06,335)
JACKETS=[mat(t,.0,.827,.0,.097,334) for t in ('6e4932','584435','49372d')]
FUR=[mat(t,.0,.911,.0,.031,336) for t in ('ab916c','635242','67523d')]
HAIR=[mat(t,.0,.57,.0,.067,337) for t in ('2e2016','3a231a','251e19')]

def transverse(start,stop,radii,wrinkles=.041,samples=42,cut=.0):
    """Rounded sleeve around a limb with folds and an elliptical section."""
    start,stop=v(start),v(stop)
    m=bar(start,stop)
    a=np.linspace(0,tau,49,endpoint=False)[None,:]
    u=np.linspace(.0,1.,samples)[:,None]
    radius=PchipInterpolator(np.linspace(.0,1.,len(radii)),radii)(u)
    roll=2.*a+u*.881
    w=u*(6.+.87*cut)+.547*np.cos(roll+.31+u)+.18*np.sin(4.*a+3.1*u)+cut
    crease=np.sin(w*4.17)+.76*np.sin(7.7*w+.71*roll)+.34*np.cos(29.*a-13.11*u)
    wrap=.13+.87*np.exp(-((u-.17)/.193)**2)+.54*np.exp(-((u-.941)/.171)**2)
    r=radius*(1.+wrinkles*(np.cos(6*a+u*2.7)+crease*.537*wrap))
    z=r*np.cos(a)*(.929+.037*np.sin(roll))
    return surface(r*np.sin(a),u-.5,z,closed=True).place(m)

def strands(trails,size,colour,seed=211):
    """Tapered filaments. Width, orientation, tint and length vary by root."""
    rng=np.random.default_rng(seed)
    n,m=trails.shape[:2]
    along=unit(np.gradient(trails,axis=1))
    first=unit(rng.normal(size=(n,1,3)))
    side=unit(np.cross(along,first))
    orthogonal=np.cross(along,side)
    ang=(np.arange(3)*(tau/3.))[None,None,:,None]
    normal=side[:,:,None,:]*np.cos(ang)+orthogonal[:,:,None,:]*np.sin(ang)
    u=np.linspace(.0,1.,m)[None,:,None]
    r=size[:,None,None]*(1.-.961*u**1.67)
    p=trails[:,:,None,:]+normal*r[:,:,:,None]
    faces=np.arange(n,dtype='u4')[:,None,None]*(3*m)+gridcols(3,m,True)[None]
    a,b=np.broadcast_arrays(u+np.zeros(3),colour[:,None,None])
    uv=np.stack([a,b],axis=-1)
    return Shape(p,faces,normal,uv,ambient=.493+.501*a)

def scruff(coat,seed,quantity=11633):
    rng=np.random.default_rng(seed)
    # Rather than shrinking a smooth hood, grow an irregular fleece on the
    # actual moving shoulder, with kinked ends and darker tuft roots.
    tri=coat.indices
    p=coat.data[:,:3]
    face=p[tri]
    area=np.linalg.norm(np.cross(face[:,1]-face[:,0],face[:,2]-face[:,0]),axis=-1)
    groups=quantity//4
    idx=rng.choice(len(tri),groups,p=area/area.sum())
    abc=rng.dirichlet([1.,1.,1.],size=groups)
    start=(face[idx]*abc[:,:,None]).sum(1)
    normal=unit((coat.data[tri[idx],3:6]*abc[:,:,None]).sum(1))
    normal*=np.where(np.sum(normal*([1.,.0,1.]*start),axis=1,keepdims=True)<0,-1.,1.)
    length=rng.uniform(.017,.051,(groups,1))
    lean=unit(normal*.493+[.1,-.971,.049]+rng.normal(0.,.291,start.shape))
    key=rng.uniform(0.,1.,groups)
    def span(a):return np.repeat(a,4,axis=0)[:,None]
    n=4*groups
    roots=span(start)+rng.normal(0.,.0039,(n,1,3))
    u=np.linspace(.0,1.,6)[None,:,None]
    length=span(length)*rng.uniform(.643,1.53,(n,1,1))
    lift=span(normal)*(.73*np.sin(pi*.77*u)-.114)
    clump=span(lean)+rng.normal(.0,.171,(n,1,3))
    trails=roots+length*(clump*u+lift)+rng.normal(.0,.00161,(n,6,3))
    size=rng.uniform(.00047,.00271,n)
    return strands(trails,size,.79*np.repeat(key,4)+.211*rng.uniform(size=n),seed)

def mantle(s,i):
    a=np.linspace(.0,tau,151,endpoint=False)[None,:]
    u=np.linspace(.0,1.,48)[:,None]
    shift=1.713*i
    hem=[.213,.257,.244][i]+.041*np.sin(3.*a+shift)+.011*np.sin(23.*a+.216)
    y=.644+(.049*np.cos(a+i)+.009*np.sin(6.*a))*u-hem*u
    y+=.013*np.cos(2.*a)*u-.017*np.sin(a+i)
    e=np.sin(pi*u**.649)
    ridge=.017*np.cos(8.*a+3.1*u+shift)+.009*np.sin(17.*a-u*1.71)
    w=.094+.112*e+.174*u+ridge
    d=.091+.057*e+.083*u+ridge+.013*np.cos(5*a+2.831*u)
    wool=surface(w*np.sin(a),y,d*np.cos(a)+.011,closed=True)
    s.add(wool,I,JACKETS[i])
    s.add(scruff(wool,177+i*41),I,FUR[i])

def tunic(s,i):
    a=np.linspace(.0,tau,119,endpoint=False)[None,:]
    u=np.linspace(0.,1.,83)[:,None]
    # Each hide has a differently torn edge, and pulls against the belt.
    y=-.214+.887*u
    w,d=np.moveaxis(PchipInterpolator([-.214,-.036,.051,.157,.277,.401,.537,.596,.673],
        [[.26,.19],[.217,.186],[.19,.152],[.162,.141],[.183,.161],[.216,.167],
         [.249,.164],[.224,.139],[.083,.078]])(y),-1,0)
    y=y+.029*np.sin(a*4.71+i)*(1.-u)**3+.009*np.sin(13.*a+u)
    y-=[.053,.226,.0][i]*(1.-u)**1.72
    y+=.043*np.sin(a*3.+.81+i)*(1.-u)**3
    side=13.*a+1.5*np.cos(3.*u+2.*a+i)+1.08*np.sin(a*5.+1.14*i)
    folds=.007*np.cos(side)+.006*np.cos(8.*a-3.1*u+i)+.0017*np.cos(21.*a+3.1*u)
    gathers=np.exp(-((y-.131)/.091)**2)
    folds+=(.011*np.cos(69.*y+3.71*np.sin(2*a+3.1*u))+.0031*np.cos(91.*y+2.7*a))*gathers
    folds+=.023*np.cos(6.*a+2.7*u+i)*(1.-u)**2
    w*=.91+.067*u
    d*=.919
    if i==1:
        w+=.061*(1.-u)
        d+=.017*(1.-u)
    s.add(surface((w+folds)*np.sin(a),y,(d+folds)*np.cos(a),closed=True),I,JACKETS[i])
    # Hide belt under a second, sagging thong. A small roll at one hip.
    for j in range(3):
        q=np.linspace(.0,tau,147)
        r=.183-.0037*j+.007*np.sin(q*3+i)+.034*(i==1)
        line=np.stack([r*np.sin(q),.09+.017*j+.016*np.sin(q+i)+.018*np.sin(2*q+1.47*j),
                       (r-.034)*np.cos(q)],axis=1)
        s.pipe(line,.012 if j==0 else .004,LEATHER if j==0 else THONG,n=9)
    with s.scope(T(-.16,.038,.102)@Z(-.27)):
        s.add(ball(31,20),S(.061,.083,.051),LEATHER)
        s.add(ball(29,13),T(.0,.041,.013)@S(.072,.041,.062),JACKETS[0])
        s.link((.0,.107,.067),(.0,-.013,.064),.006,THONG)
    if i!=1:
        mantle(s,i)
    else:
        shawl(s)

def breeches(s,seated):
    for k in (-1,1):
        a=v([k*.107,0.,.0])
        b=v([k*.157,-.443,-.049-.034*k])
        c=v([k*.19,-.824,.034-.041*k])
        if seated:
            b=v([k*.207,.17-.086*k,-.369])
            c=v([k*.264,-.287,-.449+.118*k])
        s.add(transverse(a,b,[.106,.133,.121,.11,.094,.093],.044,cut=k),I,PANTS)
        s.add(transverse(b,c,[.091,.102,.093,.071,.056,.067],.047),I,JACKETS[1])
        s.add(ball(31,17),T(b)@S(.092,.086,.091),PANTS)
        for t in np.arange(.59,.97,.087):
            d=c-b
            s.link(b+t*d,b+(t+.046)*d,.071,LEATHER,n=23)
        s.add(ball(37,21),T(c)@T(.0,-.037,-.047)@Y(-k*.21)@S(.089,.078,.164),LEATHER)

@lru_cache(1)
def fingertips():
    # The gesture is a reach with a relaxed, open hand. Keep the true
    # thenar pad and wrist, then restore all four digits from the
    # unposed scan. One shallow arc, tangent to each knuckle.
    h=mind_hands.hand(True)
    pos=h.data[:,:3].copy()
    extended=mind_hands.hand(True,open_hand=True).data[:,:3].copy()
    x,y=h.data[:,6:8].T
    reach=mind_hands.ramp(.07,.37,y)*mind_hands.ramp(-.579,-.405,x)
    u=np.maximum(y-.335,0.)
    outer=mind_hands.ramp(-.237,.364,x)
    a=u*(.265+.317*outer)
    extended[:,1]+=u*(-a*a/6.+.049*outer)
    extended[:,2]+=u*a*(.5-a*a/24.)
    extended[:,0]-=.058*u*outer
    pos+=reach[:,None]*(extended-pos)
    pos-=v([.058,-.639,-.257])
    pos[:,2]-=.306*pos[:,1].clip(-.63,.69)
    pos*=.101
    ids=h.indices
    return Shape(pos,ids)

def forearm(s,a,b,c,k,raised=False):
    s.add(transverse(a,b,[.081,.099,.094,.079,.073],.049,cut=k),I,JACKETS[1])
    s.add(ball(37,19),T(b)@S(.078,.08,.079),JACKETS[1])
    def extend(cue):
        return T(b)@Z(.13*(1.-smooth(.17,.61,cue.u)))@X(-.29*(1.-smooth(.043,.58,cue.u)))@T(-b)
    with s.scope(extend if raised else I):
        s.add(transverse(b,c,[.071,.078,.073,.059,.051,.048],.057,cut=1.77*k),I,JACKETS[1])
        d=c-b
        for j in range(6):
            t=.69+.049*j
            s.link(b+t*d,b+(t+.047)*d,.067-.0021*j,LEATHER if j!=3 else THONG,n=21)
        wrist=bar(b,c)
        wrist[:3,1]=unit(d)
        wrist[:3,3]=c
        # The knuckles face the lens. The hand stays in line with
        # the forearm as the shoulder and elbow lift.
        turn=Y(.281 if raised else -k*1.14)
        bend=Z(-.181)@X(.261) if raised else X(.067)
        s.add(fingertips(),wrist@bend@turn@S(k*.943,.966,-.947),SKIN)

def arms(s,i):
    for k in (-1,1):
        a=v([k*.201,.517,.0])
        if i==0 and k==1:
            b=a+v([.183,.139,-.223])
            c=b+v([.137,.213,-.131])
            def point(frame):
                lift=smooth(.03,.527,frame.u)
                reach=-1.047*(1.-lift)+.034*np.sin(frame.u*6.14)
                return T(a)@X(reach)@Y(.043*np.sin(4.3*frame.u))@T(-a)
            with s.scope(point):
                forearm(s,a,b,c,k,True)
        elif i==2:
            b=v([k*.211,.248-.057*k,-.189])
            c=v([k*.183,.143-.091*k,-.416])
            forearm(s,a,b,c,k)
        else:
            b=v([k*.254,.212,-.053])
            c=v([k*.253,-.031,-.136])
            if i==1 and k==1:c+=v([.019,.13,-.171])
            forearm(s,a,b,c,k)

def headdress(s,i):
    # A loose mass of hair pulled over one shoulder, and an older observer
    # with a rough topknot. Both are anchored to the turning skull.
    rng=np.random.default_rng(41121+i)
    size=158 if i==1 else 81
    per=13
    n=size*per
    def rand(lo,hi):
        return np.repeat(rng.uniform(lo,hi,size),per)[:,None]
    u=np.linspace(.0,1.,19)[None,:]
    angle=rand(-1.398,1.398)
    dr=rand(.0,6.28)
    side=rand(.0,1.)
    scatter=rng.normal(.0,.0041,(n,1))
    if i==1:
        x=(.081+.037*u)*np.sin(angle)-.057*u+.007*np.cos(21.3*u+dr)
        length=rand(.273,.493)+rng.normal(0.,.019,(n,1))
        y=.067-u*length+.037*side
        z=.019+np.cos(angle)*(.043+.046*side)+.013*np.sin(u*19.+dr)
        z+=.051*np.sin(np.pi*u*.976)+.203*u-.023*np.cos(7.7*u+dr)
        x+=.023*np.cos(11.9*u+dr)+.051*u
    else:
        z=.087+.056*np.cos(7.67*u+dr*.21)*(1.-u*.61)
        x=.067*np.sin(angle)*(1.-u*.74)+.031*np.cos(6.141*u+dr)*(1.-u)
        y=.036+.099*u+.027*np.sin(7.*u+dr)
        s.add(ball(39,26),T(.004,.098,.084)@S(.059,.053,.062),HAIR[2])
    q=np.stack([x+scatter,y,z+.43*scatter],axis=-1)
    q+=rng.normal(0.,.00141,q.shape)
    s.add(strands(q,rng.uniform(.00061,.00341,n),rng.uniform(.0,1.,n),71+i),I,HAIR[i])

def witness(s,i):
    seated=i==2
    y=.389 if seated else .909
    if seated:
        s.add(stone(5),T(.0,.121,.113)@S(.561,.271,.451),SLATE)
    def posture(c):
        breath=.5+.5*np.sin(c.t*2.+i)
        arch=.156 if seated else -.021
        return T(y=.0051*breath)@X(-arch-.021*breath)@Z(.018*np.cos(c.u*2.7+i))
    def watch(c):
        lift=smooth(.19+.096*i,.79+.084*i,c.u)
        pitch=[.169,.086,.174][i]+lift*[.196,.311,.281][i]
        yaw=[-.117,.081,-.11][i]+(.19 if i else -.094)*(1.-lift)
        return T(0,.672,-.014)@Y(yaw)@X(pitch)@T(y=.082)@Z(.041*np.sin(i*2.36+c.u))@S(1.047)
    with s.scope(T(y=y)):
        breeches(s,seated)
        with s.scope(posture):
            tunic(s,i)
            arms(s,i)
            s.add(transverse([0.,.561,.0],[0.,.73,.0],[.091,.074,.073,.076],.0),I,SKIN)
            with s.scope(watch):
                s.add(mind_groom.skin(),I,SKIN)
                s.add(mind_groom.hair(False),I,HAIR[i])
                if i:headdress(s,i)

def company(s):
    # All sightlines meet above the distant ridge. The seated person is
    # closer to the lens, so the move reveals the raised arm in parallax.
    for i,(x,z,size,yaw) in enumerate([(-1.077,.329,.984,-.251),
                                        (1.147,.13,.915,.211),(-2.01,-.16,.997,-.606)]):
        with s.scope(T(x,.0,z)@Y(yaw)@S(size)):
            witness(s,i)

def shawl(s):
    # A hand-spun warp with a different length at each shoulder, pulled
    # diagonally forward across the right arm, hand-cut fringe below.
    u=np.linspace(0.,1.,88)[:,None]
    a=np.linspace(-1.611,1.919,131)[None,:]
    wide=(.137+.155*np.sin((u**.543)*2.34)+.046*u)
    w=wide+.017*np.sin(11.*a+2.*u)+.009*np.cos(23.*a+.13*u)
    y=.651-.917*u*(.841+.207*np.sin(a+.17))+.023*np.cos(a*4.3)*u**2
    depth=.138+.043*u+.049*np.sin(pi*u**.49)+.11*u
    z=.031+depth*np.cos(.87*a)+.014*np.cos(17.*a+3.*u)+.049*np.sin(a*3.1)
    x=w*np.sin(a)+.041*u
    p=np.stack([x,y,z],axis=-1)
    s.add(surface(x,y,z),I,mat('73604b',.0,.883,.0,.13,334,1.))
    rng=np.random.default_rng(349)
    for t in (p[-1],p[-3],p[-7]):
        s.pipe(t,.0039,LEATHER,8)
    for i,point in enumerate(p[-1,::2]):
        end=point+[rng.uniform(-.031,.031),rng.uniform(-.071,-.034),.013]
        s.link(point,end,.0029,THONG if i%7 else LEATHER,n=6)
    y0=.596+.047*np.cos(2*a)-.043*np.sin(a)
    for off in (.0,.02,.031):
        xy=np.stack([.236*np.sin(a),y0+off,.081+.159*np.cos(a)],axis=-1)[0]
        s.pipe(xy,.039 if not off else .028,JACKETS[1],14)
