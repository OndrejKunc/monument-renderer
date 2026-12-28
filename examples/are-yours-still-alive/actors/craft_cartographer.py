"""A cartographer's pen writes a compass star. Units are decimetres."""
from form import *
from scipy.interpolate import PchipInterpolator, CubicSpline
from craft_quill import SHAFT, writing_fingers, resting_hand, reservoir

OCHRE=mat("a96945",.037,.571,0,.117,842)
BONE=mat("eadcb7",.0,.629,0,.31,423)
MOSS=mat("23373c",.017,.571,0,.137,846)
PIPING=mat("be9151",.481,.372,0,.16,846)
MADDER=mat("691c18",.018,.61,0,.239,846)
COLLAR=mat("39201d",.024,.63,0,.163,846)
COPPER=mat("c6803e",.784,.261,0,.147,421)
GILT=mat("ffc871",.797,.211,0,.196,421)
BLACK=mat("12131b",.281,.16,0,.096)
ORIGIN=v([2.591*.5,.838+3.478*(1082./2048.-.5)])
RAD=.224
DIPS=v([(RAD if j%2==0 else .058)*v([sin(j*pi/4),-cos(j*pi/4)]) for j in range(9)])

def page(x,z):
    u=x/2.591
    y=(z-.838)/3.478+.5
    return -2.338+.281+.13*u**.52+.093*sin(pi*u)+.021*sin(pi*y+.2*u)

def clock(t):
    return min(1.,max(.0,(t-80.679)/1.648))

def mark(t):
    # The nib slows fractionally at each reversal. In the previous closeup,
    # he is still judging the drawing, with his hand suspended over the leaf.
    u=clock(t)*8.
    i=min(7,int(u))
    d=.32*(u-i)+.68*ease(u-i)
    after=smooth(82.31,83.769,t)
    before=1.-smooth(77.76,80.68,t)
    x,z=ORIGIN+mix(DIPS[i],DIPS[i+1],d)
    x+=.973*(1.-smooth(75.16,77.06,t))+1.498*after+(.687+.23*cos(t*2.381))*before
    z+=1.317*after+(.436+.19*sin(t*1.953))*before
    lift=.711*(1.-smooth(75.36,76.68,t))+after*.846+before*(.489+.133*sin(t*2.054))
    return v([x,page(x,z)+lift,z])

def base(c):
    # The pivot is the wet point, even when the writer changes pressure.
    t=c.t
    stroke=clock(t)
    drawing=smooth(80.68,80.88,t)*(1.-smooth(82.31,82.64,t))
    release=smooth(82.31,83.37,t)
    turn=tau*stroke
    drag=.021*sin(turn-.17)+.0041*sin(8.*turn)
    pitch=drawing*(.029*cos(turn)-.0053*cos(8.*turn))
    pitch+=release*(.041+.0091*sin(3.1*t))
    roll=.0047*sin(t*4.771)*drawing+.034*release
    return T(mark(t))@Y(-.057+.067*sin(3.43*t)+drawing*drag)@X(pitch)@Z(roll)

def tissue(points,radii,up=(0,1,0),tissue=True,detail=75,w=32):
    # Interpolate centreline and elliptical cross sections independently.
    points=v(points)
    d=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    d=d/d[-1]
    u=np.linspace(.0,1.,detail)
    path=CubicSpline(d,points)
    centres=path(u)
    axis=unit(path(u,1))
    tx=unit(np.cross(v(up),axis))
    ty=unit(np.cross(axis,tx))
    a=np.linspace(.0,tau,w,endpoint=False)[None,:]
    radii=v(radii)
    if radii.ndim==1:
        radii=np.stack([radii,radii],axis=1)
    sizes=PchipInterpolator(d,radii)(u)
    u=u[:,None]
    p=np.cos(a)
    q=np.sin(a)
    r=1.
    if tissue:
        r+=.016*np.cos(5.*a+.427)*np.sin(pi*u)+.008*np.sin(47.*u+3.*a)
        for t in d[2:-2]:
            r-=.033*np.exp(-((u-t-.012*p)/.009)**2)
    xx=(sizes[:,0,None]*p*r)[:,:,None]
    yy=(sizes[:,1,None]*q*r)[:,:,None]
    allp=centres[:,None,:]+tx[:,None,:]*xx+ty[:,None,:]*yy
    return surface(*np.moveaxis(allp,-1,0),closed=True)

def hand(s):
    # Grip sits between the thumb pad, index fingertip and middle finger.
    spine=[(1.751,.36,1.869),(1.331,.371,1.221),(.996,.46,.91),(.819,.491,.674),
           (.728,.436,.543),(.689,.421,.486)]
    sizes=[(.327,.213),(.293,.221),(.406,.261),(.433,.231),(.384,.157),(.213,.043)]
    s.add(tissue(spine,sizes,w=55),I,OCHRE)
    writing_fingers(s)
    for k in (0,1):
        m=T(k*.12,-k*.063,k*.216)@Y(-k*.037)@S(1.-k*.062)
        s.add(tissue([(1.134,.473,.583),(1.011,.388,.346),(.883,.186,.261),(.786,.129,.317),
                      (.718,.118,.461),(.744,.197,.567),(.749,.217,.59)],
                     [.131,.103,.097,.097,.087,.064,.003],w=39),m,OCHRE)
        if k==0:
            s.add(drum(61),bar((1.062,.422,.429),(1.001,.361,.337),.123),COPPER)
            s.add(rim(.093,53),bar((1.064,.424,.432),(1.003,.364,.34),.124)@T(y=.32),GILT)
    # Dorsal tendons carry faint highlights from the two table lamps.
    s.add(tissue([(1.419,.533,1.489),(1.091,.639,.917),(.842,.677,.699),(.753,.662,.631)],
                 [.024,.053,.063,.013]),I,OCHRE)

def pen(s):
    # Inlaid reservoir with two tines. The point, never the wrist, drives
    # the assembly. It touches exactly the advancing edge of the wet ink.
    with s.scope(SHAFT):
        reservoir(s)
        quill(s)

def quill(s):
    t=np.linspace(.0,1.,113)
    def shaft(u):
        return np.stack((.264*u**2,.73+2.67*u,-.008+.319*u**3),axis=-1)
    s.pipe(shaft(t),.012,BONE)
    for k in [-1,1]:
        a=np.linspace(.003,.991,341)[:,None]
        b=np.linspace(.0,1.,11)[None,:]
        width=(.294-.064*k)*np.sin(pi*a)**.719
        n=1.-.137*np.abs(np.sin(a*143.2))**8-.137*np.abs(np.sin(a*37.))**12

        x,y,z=np.moveaxis(shaft(.091+.909*a),-1,0)
        s.add(surface(x+k*width*n*b,y+.711*width*b,z+.066*b*b-.163*k*b*width),
              I,mat("cdba96",.031,.574,.0,.122,847))
        # Splits in the vanes and fine fly-away barbs catch the candlelight.
        for u in np.linspace(.081,.879,54):
            p=shaft(.091+.909*u)
            w=(.317-.065*k)*sin(pi*u)**.721
            s.link(p,p+v([k*w,.721*w,.054-.16*k*w]),.0017,BONE,5)

def landing(t):
    # Return the hand from beyond the edge of the page once it has turned.
    ready=smooth(75.38,76.44,t)
    turn=1.-ready
    return (T(-.893*turn,.164*turn+.158*sin(ready*pi),-.937*turn)
            @T(-2.51,-1.691,2.447)@Y(-.211+.129*turn)@X(.116*turn))

def left(s):
    # He keeps the curl out of the other page with the heel of his hand.
    s.add(resting_hand(),lambda c:landing(c.t),mat("a6674b",.012,.573,.0,.051,842,-.249,.476))

def cuff(s,wrist,elbow):
    # The ivory shirt shows through between the sleeve and the hand.
    with s.scope(lambda c:bar(wrist(c),elbow(c),.41)):
        for y,r,h,col in [(-.514,.94,.18,BONE),(-.346,1.12,.224,MOSS),(-.231,1.163,.044,GILT),
                          (-.302,1.127,.019,COPPER),(-.46,1.163,.047,COLLAR)]:
            s.cyl((.0,y,.0),r,h,col,n=97)
        # A turned edge leaves a narrow band of ivory linen. The dark
        # wool stops inside this cylinder, under the two leather bands.
        s.cyl((.0,-.268,.0),1.156,.116,MOSS,n=97)
        for y,r,tint in [(-.596,.939,PIPING),(-.477,1.161,PIPING),(-.441,1.161,COPPER),
                         (-.369,1.119,COLLAR),(-.286,1.12,COPPER),(-.219,1.163,PIPING)]:
            s.hoop((0.,y,0.),r,.0097,tint,n=97)
        # Sunk gold thread, caught with small individual stitches.
        theta=np.linspace(0,tau,641)
        for side in (-1,1):
            s.pipe(np.column_stack((1.123*np.cos(theta),-.402+.021*side*np.cos(23.*theta),
                               1.123*np.sin(theta))),.0062,PIPING,6)
        for k in (-1,1):
            with s.scope(Y(.121*k)@T(k*1.126,-.339,.0)@S(1.,.217,1.)@Z(-k*pi*.5)):
                s.cyl((.0,.0,.0),.141,.053,COPPER,n=39)
                s.hoop((.0,.03,.0),.12,.011,GILT,n=51)
                s.add(ball(21,11),T(y=.046)@S(.096,.037,.096),GILT)

def sleeve(s,k):
    shoulder=v([1.716*k,.744,5.83])
    def wrist(c):
        return (base(c)@v([1.32,.371,1.233,1.]))[:3] if k==1 else (landing(c.t)@v([-.223,.109,.391,1.]))[:3]
    def elbow(c):
        p=wrist(c)
        return v([2.655*k+.44*(p[0]-k*2.613),-1.42+.164*(p[1]+1.5),4.268+.447*(p[2]-2.12)])
    def folds(upper=True):
        u=np.linspace(.0,1.,98)[:,None]
        a=np.linspace(0,tau,43,endpoint=False)[None,:]
        w=[.221,.701,.719,.593,.571,.507,.439] if upper else [.453,.499,.543,.55,.497,.427,.36]
        r=np.interp(u,[.0,.13,.181,.423,.671,.922,1.],w)
        r=r+.031*np.sin(56.*u+3.*np.sin(a*2.91+u*5.))+.019*np.sin(109*u+1.317*np.cos(a*4.))
        if not upper:
            fit=smooth01((u-.712)/.288)
            r=mix(r,.339,smooth01((u-.532)/.262))
            length=1.317*u-.649-.141*fit
        else:
            length=1.317*u-.649
        return surface(r*np.cos(a),length,-r*np.sin(a),closed=True)
    s.add(folds(),lambda c:bar(shoulder,elbow(c)),MOSS)
    s.add(folds(False),lambda c:bar(elbow(c),wrist(c)),MOSS)
    s.add(ball(37,23),lambda c:T(elbow(c))@S(.571),MOSS)
    cuff(s,wrist,elbow)

def smooth01(t):
    p=np.clip(t,0.,1.)
    return p*p*(3.-2.*p)

def author(s):
    from mind_groom import traveller
    # A long wool coat is cut high across the shoulders. The back seam,
    # cape collar and copper running stitch remain visible above the chair.
    u=np.linspace(.0,1.,137)[:,None]
    h=-5.813+8.201*u
    a=np.linspace(.0,tau,193,endpoint=False)[None,:]
    ys=[-5.81,-4.76,-3.04,-1.713,-.431,.411,.78,1.23,1.641,1.82]
    w=(.929-.19*smooth01((h-.411)/1.021))*np.interp(h-.571*u,ys,[2.31,2.193,1.977,1.884,2.183,2.287,2.23,1.991,1.106,.544])
    d=(.928-.116*smooth01((h-.414)/1.017))*np.interp(h-.571*u,ys,[1.637,1.577,1.41,1.51,1.663,1.89,1.81,1.47,1.13,.731])
    fold=.039*np.sin(17.*a+1.97*np.cos(4.*u+.761))+.014*np.sin(31.*a+4.31*u)
    fold+=.041*np.sin(21.83*u+5.*np.sin(a*3.47))+.017*np.sin(33.*u+17.*a)
    z=5.963-.414*u**2
    s.add(surface((w+fold)*np.cos(a),h,z-(d+fold)*np.sin(a),closed=True),I,MOSS)
    for k in [-1,1]:
        s.pipe(np.column_stack((.031*k+.011*np.cos(2.71*u),h,z+d+.05)),.016,COLLAR,7)
        sleeve(s,k)
        s.add(drum(27),bar((1.019*k,-5.51,5.97),(1.294*k,-5.27,1.61),.821),COLLAR)
        s.add(drum(27),bar((1.294*k,-5.27,1.61),(1.296*k,-10.61,1.97),.614),COLLAR)
        s.add(ball(23,13),T(1.297*k,-10.474,1.491)@S(.716,.597,1.541),BLACK)
    # The desk is below the horizontal eye line.
    def gaze(c):
        lift=smooth(77.427,78.667,c.t)-smooth(79.4,80.67,c.t)
        eye=smooth(74.277,75.721,c.t)
        bow=-.358-.12*eye+.446*lift+.034*sin(c.t*2.47)
        lean=.193*lift-.17*eye
        return (T(.067-.193*lift,3.126+.036*sin(c.t*2.71)+lean,5.067+lean)
                @Y(-.181+.289*eye+.887*lift)@X(bow)@Z(-.039-.04*eye)@S(9.61))
    with s.scope(gaze):
        traveller(s,grey=.944)
    from craft_mantle import mantle
    mantle(s)
    left(s)
    with s.scope(base):
        hand(s)
        pen(s)
