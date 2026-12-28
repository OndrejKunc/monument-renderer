"""Radio observatory mechanics in metres, from the concrete to the feed.

The elevation axis is X. The reflector opens along +Z and its rim is in
the XY plane. An entire receiver and all its stays share that moving frame.
Only the roll of the azimuth table moves the fork and the service deck.
"""
from functools import lru_cache
from math import cos,sin,pi,tau,atan2
import numpy as np
from monument.geometry import Shape,mat,ball,cube,drum,lathe,rim,ribbon,surface,solid,join,gridcols
from monument.space import I,T,S,X,Y,Z,v,unit,bar

DISK=7.84
FOCUS=5.06
AERIAL=mat('efece2',.293,.41,0,.071,311)
STEEL=mat('9ea8ad',.731,.39,0,.171,312)
PEARL=mat('e0ddd2',.213,.467,0,.147,312)
WASH=mat('a9b5b7',.311,.43,0,.233,312)
ALLOY=mat('b7bdc1',.857,.249,0,.131,312)
BASE=mat('42535f',.649,.37,0,.241,312)
RUBBER=mat('19212a',.087,.711,0,.23,312)
CABLE=mat('151d28',.347,.391,0,.14,312)
OXIDE=mat('b55122',.397,.417,0,.371,312)
GILT=mat('bc7741',.741,.291,0,.213,312)
STONE=mat('898177',.017,.781,0,.41,312)
GLOW=mat('ff350f',.0,.37,17.,.04,313)
OPTIC=mat('ff4116',.0,.37,16.,.04,313,1.)
LAMP=mat('ffc484',.0,.37,7.3,.04,314)
ICE=mat('94dcfe',.0,.37,6.1,.04,314)
AXIAL=X(pi*.5)

def parabola(r):
    return r*r/(4.*FOCUS)

def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)

class Assembly:
    """Bake small machining operations together, one mesh per material.
    Leave repeated mechanical assemblies instanced at scene level."""
    def __init__(self):
        self.items={}

    def add(self,mesh,m,tint,shade=1.):
        shape=mesh.place(m)
        shape.data[:,8]*=shade
        self.items.setdefault(tint,[]).append(shape)

    def bar(self,p,q,w,tint,h=None):
        self.add(cube(0),bar(p,q,w,h),tint)

    def tube(self,p,q,r,tint,n=8):
        self.add(drum(n,0),bar(p,q,r),tint)

    def line(self,path,r,tint,n=7):
        self.add(ribbon(path,r,n),I,tint)

    def box(self,p,size,tint,b=0.,rot=I):
        self.add(cube(b,1),T(p)@rot@S(size),tint)

    def stack(self,y,r,h,tint,n=32,bevel=.0):
        self.add(drum(n,bevel),T(y=y)@S(r,h,r),tint)

    def hub(self,z,r,h,tint,n=32,bevel=.0):
        self.add(drum(n,bevel),T(z=z)@AXIAL@S(r,h,r),tint)

    def ring(self,z,r,b,tint,n=72,h=6):
        self.add(rim(b/r,n,h),T(z=z)@AXIAL@S(r),tint)

    def joint(self,p,q,r,tint=ALLOY):
        a,b=v(p),v(q)
        d=unit(b-a)*r
        self.tube(a-.73*d,a+1.419*d,1.371*r,BASE,11)
        self.tube(a+.691*d,a+2.941*d,1.213*r,tint,12)
        self.tube(a+1.991*d,a+2.417*d,1.31*r,GILT,11)

    def seal(self):
        return tuple((join(*pack),tint) for tint,pack in self.items.items())

def install(s,kit,m=I):
    for mesh,tint in kit:
        s.add(mesh,m,tint)

@lru_cache(None)
def panels(q):
    """Individual formed metal skins, separated by the dark backing.
    The sheet width grows with radius. Every ring resets the UV origin
    to its own tool centre for abrasion, pressed lip and corner studs."""
    lo=1.173
    hi=DISK-.051
    rings=v([lo,1.731,2.351,3.027,3.699,4.389,5.067,5.749,6.43,7.111,hi])
    counts=(12,18,24,24,36,36,48,48,60,60)
    if not q:
        rings=rings[::2]
        counts=(12,18,24,30,36)
    ny,nx=((2,3),(3,4),(5,7))[q]
    xx,yy=np.meshgrid(np.linspace(0.,1.,nx),np.linspace(0.,1.,ny))
    grid=gridcols(nx,ny).reshape(-1,3)
    rng=np.random.default_rng(7441)
    parts=[]
    for i,(r0,r1) in enumerate(zip(rings,rings[1:])):
        count=counts[i]
        j=np.arange(count)[:,None,None]
        # A few millimetres between adjacent panels, with a larger
        # expansion allowance between consecutive annular courses.
        gap=.0039 if q else .0
        radius=r0+gap+(r1-r0-2.*gap)*yy
        a=tau*(j+xx)/count+(1.-2.*xx)*gap/radius
        x=radius*np.cos(a)
        y=radius*np.sin(a)
        displ=rng.uniform(-.0011,.0011,(count,1,1))
        z=parabola(radius)+displ
        nn=unit(xyz(-x,-y,2.*FOCUS))
        p=xyz(x,y,z)
        uv=np.broadcast_to(np.stack([xx,yy],-1),(*p.shape[:-1],2))
        seed=np.broadcast_to(rng.uniform(.72,.99,(count,1,1)),p.shape[:-1])
        idx=grid[None,:,:]+j*nx*ny
        parts.append(Shape(p,idx,nn,uv,seed))
    return join(*parts)

@lru_cache(None)
def backing(q):
    res=(48,96,192)[q]
    rings=(11,22,47)[q]
    a=np.linspace(.0,tau,res,endpoint=False)[None,:]
    r=np.linspace(1.13,DISK,rings)[:,None]
    return surface(r*np.cos(a),r*np.sin(a),parabola(r)-.036,closed=True,flip=True)

@lru_cache(None)
def shell(q):
    kit=Assembly()
    edge=parabola(DISK)
    # A boxed return on the rim, with a pale rolled lip on either side.
    section=[(DISK-.21,edge-.239),(DISK-.13,edge-.19),(DISK+.039,edge-.13),
             (DISK+.057,edge-.073),(DISK+.049,edge+.061),(DISK-.083,edge+.041),
             (DISK-.09,edge-.093),(DISK-.211,edge-.131)]
    kit.add(lathe(section,(54,91,161)[q]),AXIAL,WASH)
    if q:
        kit.ring(edge+.044,DISK+.017,.034,PEARL,144)
        kit.ring(edge-.097,DISK+.031,.021,ALLOY,144)
        kit.ring(edge-.179,DISK-.119,.049,BASE,144)
    # Central mounting well rests on the horizontal trunnion.
    kit.hub(-.733,1.174,1.537,BASE,32)
    kit.hub(-.463,1.581,.481,STEEL,36)
    kit.hub(-.171,1.461,.337,BASE,36)
    kit.hub(.084,1.229,.223,WASH,36)
    kit.hub(.197,1.127,.059,RUBBER,36)
    kit.hub(.243,.984,.067,BASE,41)
    if not q:
        kit.hub(.419,.911,.323,WASH,16)
        kit.hub(.637,.731,.137,BASE,16)
    if q:
        bell=lathe([(.956,.284),(.976,.311),(.913,.347),(.891,.489),
                    (.817,.631),(.794,.647),(.727,.649)],48,12,.014,True)
        kit.add(bell,AXIAL,WASH)
        kit.hub(.631,.744,.051,RUBBER,48)
        kit.hub(.663,.584,.073,STEEL,48)
        kit.hub(.716,.493,.067,BASE,48)
        kit.ring(.739,.463,.037,ALLOY)
        kit.hub(.739,.393,.031,RUBBER,48)
        kit.ring(.237,1.126,.031,ALLOY)
        kit.ring(.344,.939,.023,GILT)
    if q==2:
        for i in range(24):
            a=i*tau/24.
            kit.add(drum(6,0),T(1.173*cos(a),1.173*sin(a),.204)@AXIAL@S(.023,.039,.023),ALLOY)
        for i in range(4):
            kit.ring(.761,.147+.061*i,.017,BASE,47)
        kit.hub(.771,.111,.037,ALLOY,32)
        kit.hub(.79,.091,.023,CABLE,21)
    return kit.seal()

@lru_cache(None)
def rib(q):
    # Radial Warren girder joining the centre casting to the edge.
    # Shared control points also define the circumferential stiffeners.
    kit=Assembly()
    stations=(1.433,2.631,3.837,5.031,6.231,7.127,DISK-.113)
    t=tau/(36 if q==2 else 24)
    def p(i,back=False,a=.0):
        r=stations[i]
        depth=(.719-.441*i/6.) if back else .127
        return (r*cos(a),r*sin(a),parabola(r)-depth)
    for i in range(6):
        kit.bar(p(i),p(i+1),.081,BASE,.096)
        kit.bar(p(i,True),p(i+1,True),.079,WASH,.067)
        kit.tube(p(i),p(i,True),.031,STEEL,5)
        kit.tube(p(i,True),p(i+1),.029,PEARL,5)
        kit.tube(p(i,True),p(i,True,t),.041,BASE,6)
        if q==2:
            kit.tube(p(i),p(i+1,True,t),.023,STEEL,6)
            kit.tube(p(i),p(i,False,t),.044,STEEL,6)
            kit.box(p(i,True),(.137,.157,.081),BASE)
    kit.tube(p(6,True),p(6),.037,STEEL,6)
    return kit.seal()

@lru_cache(None)
def keeper(q):
    k=Assembly()
    k.box((.0,.0,-.041),(.243,.127,.271),BASE,.031)
    k.box((.0,.0,.091),(.261,.143,.029),ALLOY,.047)
    k.box((-.111,.0,.029),(.037,.129,.117),STEEL)
    if q==2:
        for x in (-.079,.077):
            k.add(drum(6,0),T(x,.0,.114)@AXIAL@S(.021,.031,.021),BASE)
    return k.seal()

@lru_cache(None)
def receiver(q):
    """The feed mouth faces the reflecting surface. Behind it are
    the weather shroud, a finned cryostat and the obstruction beacon."""
    kit=Assembly()
    n=(12,24,48)[q]
    cast=lathe([(.059,-.467),(.319,-.453),(.371,-.391),(.317,-.191),(.297,-.013),
                (.459,.013),(.487,.317),(.433,.37),(.393,.541),(.389,.711),
                (.421,.743),(.341,.819),(.0,.834)],n)
    kit.add(cast,AXIAL,WASH)
    kit.hub(.161,.519,.217,BASE,n)
    kit.hub(.393,.471,.067,OXIDE,n)
    kit.hub(.771,.471,.097,ALLOY,n)
    kit.hub(.849,.311,.087,BASE,n)
    kit.add(ball(9 if not q else 26,6 if not q else 17),T(z=.941)@AXIAL@S(.117,.141,.117),OPTIC)
    if not q:return kit.seal()
    kit.hub(-.453,.271,.049,CABLE,n)
    kit.ring(-.474,.314,.031,GILT,n)
    kit.hub(.88,.183,.091,ALLOY,n)
    kit.hub(.926,.161,.031,OXIDE,n)
    for i in range(6):
        kit.hub(-.307+.05*i,.389-.009*i,.023,ALLOY,n)
    for i in range(4):
        a=tau*i/4.
        kit.add(cube(.071,1),Z(a)@T(.419,.0,.561)@S(.177,.311,.286),PEARL)
        kit.add(cube(.041,1),Z(a)@T(.514,.0,.571)@S(.037,.271,.217),BASE)
        if q==2:
            for j in range(5):
                kit.add(cube(0),Z(a)@T(.541,.0,.491+.039*j)@S(.066,.243,.017),STEEL)
            kit.add(drum(9,.0),Z(a)@T(.31,.0,.831)@AXIAL@S(.049,.077,.049),RUBBER)
    if q==2:
        for i in range(16):
            a=tau*i/16.
            kit.add(drum(6,0),Z(a)@T(.411,.0,.827)@AXIAL@S(.016,.039,.016),BASE)
            kit.add(drum(10,0),Z(a)@T(.411,.0,.82)@AXIAL@S(.023,.011,.023),STEEL)
            if not i%2:
                kit.add(drum(6,0),Z(a+.093)@T(.241,.0,.899)@AXIAL@S(.013,.029,.013),ALLOY)
        # A guard over the indicator. Leave the luminous centre visible
        # along the boresight, even during the close pass.
        for j in range(6):
            a=tau*j/6.
            kit.line(xyz(np.cos(a)*v([.159,.153,.127,.067]),np.sin(a)*v([.159,.153,.127,.067]),
                         [.903,1.016,1.061,1.081]),.0071,STEEL,6)
        kit.ring(1.071,.093,.009,BASE,19)
        kit.ring(.947,.139,.007,STEEL,27)
        kit.ring(.92,.178,.0091,BASE,27)
        kit.ring(.849,.311,.0071,OXIDE,41)
        kit.ring(.887,.307,.009,ALLOY,41)
        kit.ring(.793,.471,.009,STEEL,41)
        for i in range(4):
            turn=Z((i+.5)*tau/4.)
            for dx in (-.039,.039):
                kit.add(drum(8,0),turn@T(.447,dx,.77)@AXIAL@S(.014,.093,.014),GILT)
            kit.add(cube(.027,1),turn@T(.443,.0,.771)@S(.087,.131,.071),BASE)
        for z,r,metal in [(.021,.491,ALLOY),(.294,.491,STEEL),(.441,.417,BASE),
                          (.699,.433,RUBBER),(.83,.241,WASH)]:
            kit.ring(z,r,.019,metal,48)
    return kit.seal()

def saddle(kit,x,y,q,light=False):
    """Feet are tangent to the paraboloid at their own radii. The top
    of the through bolt, rather than a point in mid-air, anchors a stay."""
    radius=np.hypot(x,y)
    z=parabola(radius)
    ang=atan2(-x,y)
    tilt=atan2(radius,2.*FOCUS)
    frame=T(x,y,z)@Z(ang)@X(tilt)
    size=.691 if light else 1.
    kit.add(cube(.071,1) if q else cube(0),frame@T(z=.027)@S(.296*size,.397*size,.081),BASE)
    kit.add(cube(0),frame@T(z=.084)@S(.211*size,.271*size,.097),WASH)
    kit.add(drum(11 if q else 6,0),frame@T(z=.151)@AXIAL@S(.097*size,.131,.097*size),STEEL)
    p=(frame@v([.0,.0,.194,1.]))[:3]
    if q==2:
        for dx in (-.11,.11):
            for dy in (-.146,.146):
                kit.add(drum(6,0),frame@T(dx*size,dy*size,.079)@AXIAL@S(.021,.041,.021),ALLOY)
    return p

def leg_point(side,a,b,f):
    p=a+(b-a)*f
    # Slightly bowed outside chords. They meet at the feed housing.
    w=sin(pi*f)
    return p+v([.039*side*w,.0,.093*w])

@lru_cache(None)
def bipod(q):
    arm=Assembly()
    steps=(1,5,8)[q]
    nodes=[]
    for k in (-1,1):
        a=v((k*.157,.411,FOCUS+.223))
        b=saddle(arm,k*.559,6.897,q)
        line=v([leg_point(k,a,b,j/steps) for j in range(steps+1)])
        nodes.append(line)
        arm.line(line,.069 if q else .081,PEARL,17 if q==2 else 7)
        if q:
            arm.joint(a,line[1],.083,STEEL)
            arm.joint(b,line[-2],.067,WASH)
            # Jaw in double shear, including the pin joining the two cheeks.
            arm.tube(b-v([.117,0,0]),b+v([.117,0,0]),.043,ALLOY,9)
            for s in (-1,1):
                arm.box(b+v([.086*s,.013,.0]),(.033,.147,.117),BASE)
            anchor=saddle(arm,k*2.169,6.811,q,True)
            # Mount the stay below the cooling vents. Each boss seats
            # on the raised orange collar, symmetrically to the main leg.
            head=v((k*.303,.447,FOCUS+.393))
            radial=unit(v([head[0],head[1],0]))
            arm.tube(head-.131*radial,head,.057,BASE,7)
            arm.tube(head,anchor,.017,STEEL,7)
            if q==2:
                arm.tube(head-.061*radial,head+.019*radial,.069,ALLOY,6)
                arm.tube(head-.031*radial,head-.007*radial,.073,GILT,9)
                arm.joint(anchor,head,.048)
                arm.joint(head,anchor,.037)
                # Compression barrel between the two turnbuckle nuts.
                d=unit(head-anchor)
                arm.tube(anchor+.269*d,anchor+.473*d,.034,BASE)
                for off in (.237,.269,.47,.497):
                    arm.tube(anchor+off*d,anchor+(off+.021)*d,.043,ALLOY,6)
                for j in (2,4,6):
                    arm.joint(line[j],line[j+1],.062)
                    vec=unit(line[j+1]-line[j])
                    arm.tube(line[j]-.041*vec,line[j]+.007*vec,.087,OXIDE,16)
                    arm.tube(line[j]+.199*vec,line[j]+.216*vec,.077,WASH,16)
                for j in (1,3,5,7):
                    vec=unit(line[j+1]-line[j-1])
                    arm.tube(line[j]-.043*vec,line[j]+.043*vec,.077,STEEL,16)
                    arm.tube(line[j]-.037*vec,line[j]-.023*vec,.081,ALLOY,16)
                    arm.tube(line[j]+.023*vec,line[j]+.037*vec,.081,BASE,16)
    if q:
        for j in range(steps):
            side=j%2
            arm.tube(nodes[side][j],nodes[1-side][j+1],.027,STEEL,7)
            if j%2==0:
                arm.tube(nodes[0][j],nodes[1][j],.026,BASE,7)
        arm.tube(nodes[0][-1],nodes[1][-1],.033,STEEL,8)
        if q==2:
            crown=.5*(nodes[0]+nodes[1])
            crown[:,2]+=.197*np.sin(np.linspace(.0,pi,steps+1))+.051
            arm.line(crown,.039,STEEL,9)
            for j in range(steps+1):
                if 0<j<steps:
                    d=unit(crown[j+1]-crown[j-1])
                    arm.tube(crown[j]-.039*d,crown[j]+.039*d,.047,BASE,10)
                for k in (0,1):
                    arm.tube(crown[j],nodes[k][j],.019,BASE,6)
        lamp=T(.0,DISK,parabola(DISK))
        arm.add(drum(13,0),lamp@T(z=.144)@AXIAL@S(.089,.207,.089),BASE)
        arm.add(drum(13,0),lamp@T(z=.079)@AXIAL@S(.127,.079,.127),STEEL)
        arm.add(drum(13,0),lamp@T(z=.241)@AXIAL@S(.096,.031,.096),ALLOY)
        arm.add(ball(13,7),lamp@T(z=.271)@S(.066,.066,.089),GLOW)
    return arm.seal()

@lru_cache(None)
def harness(q):
    # Three lines descend one of the lower struts. Every quadrant of the
    # dish moves as one rigid assembly, including its outboard gland.
    kit=Assembly()
    a=v((.157,.411,FOCUS+.223))
    base=6.897
    tilt=atan2(np.hypot(.559,base),2.*FOCUS)
    b=v((.559-.016,base-.194*sin(tilt),parabola(np.hypot(.559,base))+.194*cos(tilt)))
    count=8 if q==2 else 5
    kit.box((.0,.393,FOCUS+.571),(.331,.109,.239),BASE,.071)
    kit.box((.0,.451,FOCUS+.571),(.311,.037,.219),WASH,.037)
    for wire in range(3 if q==2 else 1):
        radius=(.041,.023,.019)[wire]
        color=(CABLE,RUBBER,OXIDE)[wire]
        offset=(.0,.071,.121)[wire]
        def cable(t):
            p=leg_point(1,a,b,t)
            # Fixed clamps with a small catenary between each pair.
            lift=.041*sin(t*count*pi)**2
            return p+v([.113+offset+lift,.0,.11+.011*wire-lift*.71])
        # A sealed union plate fits between the louvres. Each line
        # sweeps through a service loop and lands in the first saddle.
        inlet=v([(-.083,.026,.107)[wire],.467,FOCUS+.571])
        axial=v([0.,1.,0.])
        kit.tube(inlet-.013*axial,inlet+.073*axial,.021+radius,STEEL,6)
        kit.tube(inlet+.041*axial,inlet+.064*axial,.023+radius,GILT,9)
        kit.tube(inlet+.069*axial,inlet+.131*axial,.009+radius,CABLE,10)
        t0=1./count
        a0=inlet+.113*axial
        a1=inlet+.467*axial
        a3=cable(t0)
        a2=a3-.37*unit(b-a)
        bend=[a0*(1.-t)**3+3.*a1*t*(1.-t)**2+3.*a2*t*t*(1.-t)+a3*t**3
              for t in np.linspace(.0,1.,11,endpoint=False)]
        path=[cable(t) for t in np.linspace(t0,1.,(count-1)*7+1)]
        kit.line([*bend,*path,
                  (.779+offset,7.127,3.051),(.81+offset,7.641,3.231),
                  (.731+offset,7.891,3.202),(.697+offset,7.951,3.069),
                  (.691+offset,7.911,2.911),(.691+offset,7.69,2.617)],
                 radius,color,8)
        if wire==0:
            for j in range(1,count+1):
                f=j/count
                pin=leg_point(1,a,b,f)
                center=cable(f)+v([.049,.0,.007])
                seat=center+v([.0,.0,-.077])
                kit.tube(pin,seat,.033,ALLOY)
                kit.box(seat,(.267,.077,.061),BASE,.031)
                kit.box(center+v([.0,.0,.043]),(.267,.043,.017),STEEL)
                for k in (-1,1):
                    u=seat+v([k*.107,0.,0.])
                    kit.tube(u,u+v([0.,0.,.139]),.017,ALLOY,6)
        if q==2:
            for f in (.241,.713):
                kit.joint(cable(f),cable(f+.014),radius)
    kit.box((.731,7.723,2.649),(.471,.36,.391),BASE,.031)
    kit.box((.731,7.769,2.471),(.397,.311,.074),WASH,.031)
    kit.box((.731,7.654,2.831),(.503,.277,.189),STEEL,.031)
    for k in (-1,1):
        x=.731+k*.193
        kit.bar((x,7.883,2.611),(x,7.617,2.947),.041,ALLOY)
        kit.tube((x,7.697,2.441),(x,7.697,2.537),.027,BASE,6)
    return kit.seal()

def feed(s,q):
    s.add(panels(q),I,AERIAL)
    s.add(backing(q),I,BASE)
    install(s,shell(q))
    install(s,receiver(q),T(z=FOCUS))
    arms=v([Z(pi*.25+i*.5*pi) for i in range(4)])
    install(s,bipod(q),arms)
    if q:
        install(s,harness(q),arms[2])
        count=36 if q==2 else 24
        pattern=v([Z(i*tau/count) for i in range(count)])
        install(s,rib(q),pattern)
        install(s,keeper(q),pattern@T(DISK-.031,.0,parabola(DISK)))

@lru_cache(None)
def foundation(q):
    kit=Assembly()
    n=(19,32,56)[q]
    kit.add(lathe([(3.671,-.457),(3.671,.16),(3.571,.227),(3.397,.279),
                   (3.397,.437),(3.307,.513),(.0,.513)],n),I,STONE)
    kit.stack(.677,2.611,.311,BASE,n)
    kit.stack(.849,2.487,.131,WASH,n)
    # A tapered welded shell. The upper gallery carries the bearing
    # motors. Below it, radial gussets spread the weight into the footing.
    kit.add(lathe([(2.157,.899),(2.163,1.411),(2.119,1.537),(1.947,1.617),
                   (1.477,5.269),(1.477,5.761),(1.39,5.891),(1.39,6.419),
                   (1.61,6.541),(1.677,6.819)],n),I,PEARL)
    kit.stack(1.39,2.231,.151,STEEL,n)
    kit.stack(5.473,2.231,.131,BASE,n)
    kit.stack(6.719,1.781,.449,BASE,n)
    kit.stack(6.921,1.897,.189,WASH,n)
    kit.stack(3.819,1.757,.107,OXIDE,n)
    if not q:
        # Retain the silhouette of the cabin, access deck and struts
        # on far towers without machining their small fittings.
        kit.box((.0,1.861,1.947),(2.471,2.719,1.873),WASH)
        kit.box((.0,3.271,2.129),(2.653,.127,2.031),BASE)
        kit.box((-.36,1.731,2.901),(1.331,2.367,.091),STEEL)
        kit.box((-.367,2.291,3.),(.837,.557,.071),BASE)
        kit.box((-.367,2.987,3.041),(.981,.061,.079),LAMP)
        kit.add(rim(.019,24,4),T(y=6.391)@S(2.167),STEEL)
        for i in range(10):
            rot=Y(i*tau/10.)
            kit.add(cube(0),rot@T(2.161,5.977,.0)@S(.067,.871,.067),STEEL)
            kit.add(cube(0),rot@T(1.877,3.459,.0)@Z(.141)@S(.141,3.957,.079),BASE)
        return kit.seal()
    for y,r,h,color in [(.539,2.731,.057,STEEL),(.889,2.513,.067,ALLOY),
                         (1.091,2.211,.057,BASE),(1.449,2.197,.039,ALLOY),
                         (1.583,2.109,.091,WASH),(3.697,1.773,.081,BASE),
                         (3.917,1.747,.067,BASE),(5.317,1.677,.147,STEEL),
                         (5.543,2.231,.041,WASH),(6.491,1.577,.063,RUBBER),
                         (6.631,1.827,.141,STEEL),(6.77,1.841,.057,OXIDE)]:
        kit.stack(y,r,h,color,n)
    # Main service enclosure. The door, cylinder and vents all open
    # onto a landing cut into the tower, underneath the upper deck.
    kit.box((.0,1.863,1.947),(2.471,2.719,1.873),WASH,.041)
    kit.box((.0,3.271,2.129),(2.653,.127,2.031),BASE,.031)
    kit.box((-.36,1.731,2.901),(1.331,2.367,.091),BASE,.033)
    kit.box((-.36,1.731,2.957),(1.207,2.241,.061),PEARL,.023)
    kit.box((-.367,2.291,3.),(.817,.531,.063),RUBBER,.061)
    kit.box((-.367,2.291,3.037),(.711,.439,.037),BASE,.061)
    kit.box((-.367,3.019,2.957),(1.311,.116,.181),BASE,.041)
    kit.box((-.367,2.987,3.041),(.981,.061,.079),LAMP,.039)
    kit.box((.137,1.693,3.019),(.091,.371,.063),BASE)
    kit.line([(.137,1.559,3.017),(.137,1.559,3.109),(.137,1.819,3.109),(.137,1.819,3.017)],.021,ALLOY)
    for j in range(5):
        kit.box((-.363,1.069+j*.061,3.013),(.741,.031,.047),BASE)
    for k in (-1,1):
        for j in range(7):
            kit.box((k*1.243,2.31+.077*j,2.207),(.067,.041,.794),BASE)
        kit.tube((k*1.273,.537,2.783),(k*1.273,3.237,2.783),.041,STEEL)
        kit.line([(.73+k*.313,.517,3.167),(.73+k*.313,3.803,3.167),
                  (.73+k*.313,3.861,3.091),(.73+k*.313,3.861,2.811),
                  (.73+k*.313,3.717,2.711),(.73+k*.313,3.211,2.711)],.033,STEEL)
        for y in (.831,1.914,3.237):
            kit.tube((.73+k*.313,y,2.793),(.73+k*.313,y,3.167),.031,BASE)
    for j in range(10):
        kit.tube((.413,.73+j*.274,3.167),(1.047,.73+j*.274,3.167),.024,ALLOY)
    # Three nonslip treads and a rail projecting beyond the foundation.
    for i in range(3):
        kit.box((-.367,.409-.179*i,3.36+.273*i),(1.357,.141,.49),STONE,.041)
        kit.box((-.367,.481-.179*i,3.507+.273*i),(1.297,.023,.163),BASE)
    kit.line([(-.943,.409,3.239),(-.943,1.411,3.239),(-.943,1.411,3.401),
              (-.943,1.011,3.941),(-.943,.047,3.941)],.031,STEEL)
    for y in (5.931,6.391):
        kit.add(rim(.013,64,6),T(y=y)@S(2.167),ALLOY)
    for i in range(20):
        a=i*tau/20.
        kit.tube((2.161*cos(a),5.541,2.161*sin(a)),
                 (2.161*cos(a),6.411,2.161*sin(a)),.024,STEEL,6)
    if q==2:
        # Door weather seal, piano hinges, kick plate, switch box
        # and a protective grille in front of the inspection hatch.
        kit.box((-.367,2.637,3.037),(.941,.061,.171),STEEL,.031)
        kit.box((-.367,2.043,3.021),(.841,.039,.127),WASH)
        kit.box((-.367,1.393,2.997),(.871,.037,.119),STEEL)
        kit.box((-.36,.709,2.991),(1.103,.217,.021),WASH)
        kit.box((-.673,1.689,2.997),(.411,.211,.031),BASE)
        kit.box((-.673,1.731,3.019),(.341,.051,.041),OXIDE)
        for i in range(3):
            y=.771+i*.69
            kit.tube((-.971,y,3.007),(-.971,y+.191,3.007),.021,STEEL)
            kit.tube((-.971,y+.109,3.007),(-.971,y+.127,3.007),.027,BASE)
            kit.tube((-.77,2.173+.119*i,3.071),(.041,2.173+.119*i,3.071),.013,STEEL)
        kit.line([(1.217,1.117,2.497),(1.317,1.117,2.497),(1.317,1.901,2.497),
                  (1.317,1.973,2.417),(1.317,1.973,2.181),(1.317,2.137,2.181)],.031,STEEL)
        for dx in (-.793,-.211):
            kit.tube((dx,3.271,1.979),(dx,5.573,1.979),.039,STEEL)
            kit.tube((dx,4.817,1.491),(dx,4.817,1.979),.039,BASE)
        for i in range(8):
            y=3.545+i*.271
            kit.tube((-.793,y,1.979),(-.211,y,1.979),.023,ALLOY)
        for i in range(32):
            a=Y(i*tau/32.)
            kit.add(drum(6,0),a@T(2.343,.953,.0)@S(.059,.121,.059),ALLOY)
            kit.add(drum(6,0),a@T(2.577,.59,.0)@S(.051,.131,.051),BASE)
            kit.add(cube(0),a@T(1.637,5.947,.0)@S(.141,.796,.291),BASE)
        for y in (4.39,4.677,5.087):
            kit.add(rim(.019,56,6),T(y=y)@S(1.949-(y-1.618)*.13),STEEL)
    return kit.seal()

@lru_cache(None)
def buttress(q):
    kit=Assembly()
    kit.add(solid([(2.417,.891),(2.171,1.697),(1.621,5.413),(1.497,5.413),
                   (1.877,1.371),(2.123,.891)],.083),I,WASH)
    kit.bar((2.14,1.499,.0),(1.569,5.283,.0),.103,STEEL,.093)
    kit.tube((2.156,1.581,.0),(1.617,5.269,.0),.027,ALLOY,7)
    kit.bar((1.641,4.717,.0),(2.137,5.433,.0),.077,BASE,.097)
    kit.box((2.223,.949,.0),(.391,.067,.31),BASE)
    if q==2:
        for z in (-.11,.11):
            kit.add(drum(6,0),T(2.367,1.01,z)@S(.031,.097,.031),STEEL)
    return kit.seal()

@lru_cache(None)
def fork(q):
    """Fixed in azimuth, captive bearing caps on the elevation axle."""
    kit=Assembly()
    n=(14,28,44)[q]
    kit.stack(7.079,1.871,.337,STEEL,n)
    kit.stack(7.273,1.911,.107,BASE,n)
    kit.box((.0,7.503,-.317),(4.617,.67,2.169),WASH,.041 if q else 0.)
    kit.tube((-2.471,11.31,.0),(2.471,11.31,.0),.647,BASE,n)
    side=[(-1.48,7.38),(.839,7.383),(.691,9.37),(.721,11.43),(.51,11.82),
          (-.373,11.991),(-.819,11.611),(-1.037,10.971),(-1.243,9.069)]
    for k in (-1,1):
        kit.add(solid(side,.791),T(1.811*k)@Y(-pi*.5),PEARL)
        kit.add(drum(n),T(1.871*k,11.31,.0)@Z(pi*.5)@S(.941,1.07,.941),WASH)
        kit.add(drum(n),T(2.389*k,11.31,.0)@Z(pi*.5)@S(.849,.181,.849),BASE)
        kit.add(drum(n),T(2.489*k,11.31,.0)@Z(pi*.5)@S(.699,.171,.699),PEARL)
        if q:
            kit.add(drum(n),T(2.511*k,11.31,.0)@Z(pi*.5)@S(.513,.271,.513),STEEL)
            kit.add(drum(n),T(2.651*k,11.31,.0)@Z(pi*.5)@S(.311,.067,.311),BASE)
            for i in range(16):
                a=tau*i/16.
                kit.add(drum(6,0),T(k*2.589,11.31+.573*cos(a),.573*sin(a))@Z(pi*.5)@S(.043,.061,.043),BASE)
            kit.box((k*2.211,8.307,-.191),(.297,1.231,1.113),BASE,.073)
            kit.box((k*2.399,8.307,-.191),(.111,1.049,.921),WASH,.037)
            for j in range(7):
                kit.box((k*2.461,8.13+.097*j,-.187),(.113,.041,.717),BASE)
            for z in (-.873,.391):
                kit.bar((k*2.173,7.719,z),(k*2.173,10.973,.47*z),.151,STEEL)
            kit.box((k*1.831,7.891,-.293),(.867,.101,2.139),OXIDE)
            kit.box((k*1.811,7.723,-.317),(.921,.141,2.223),BASE)
            kit.box((k*1.811,9.027,.777),(.571,1.921,.071),WASH)
            for dx in (-.331,.331):
                kit.bar((k*1.811+dx,8.011,.781),(k*1.811+dx,10.661,.659),.063,STEEL)
            # A rib along each inner cheek, mounting for the linear
            # actuator and its forged eye at the trunnion.
            kit.bar((k*1.417,7.861,.627),(k*1.417,10.961,.41),.151,STEEL)
            kit.bar((k*1.417,7.861,-1.197),(k*1.417,10.973,-.431),.139,STEEL)
            kit.bar((k*1.417,8.671,-1.131),(k*1.417,9.691,.531),.087,WASH)
            kit.bar((k*1.417,8.707,.561),(k*1.417,9.674,-.847),.087,WASH)
            kit.box((k*1.811,8.09,-1.43),(.611,.331,.511),BASE,.031)
            kit.tube((k*1.811,8.011,-1.497),(k*1.811,10.893,-.817),.149,ALLOY,14)
            kit.tube((k*1.811,8.073,-1.481),(k*1.811,9.411,-1.169),.211,STEEL,14)
            kit.tube((k*1.811,9.39,-1.177),(k*1.811,9.497,-1.147),.239,BASE,14)
            kit.tube((k*1.459,10.817,-.831),(k*2.207,10.817,-.831),.191,BASE,14)
            kit.box((k*2.311,8.973,.013),(.361,.217,.591),WASH,.071)
            kit.box((k*2.311,9.079,.023),(.341,.051,.591),BASE)
            for lane in range(3):
                x=k*(2.241+.081*lane)
                kit.line([(x,9.077,.167),(x,9.247,.167),(x,9.437,.427),
                          (x,9.633,.56),(x,9.839,.561),(x,10.119,.431),
                          (x,10.437,.151),(x,10.571,.109)],.031,CABLE)
                kit.tube((x,9.087,.167),(x,9.163,.167),.043,GILT,6)
            kit.box((k*2.311,9.713,.571),(.341,.093,.091),STEEL)
            kit.box((k*2.231,9.713,.531),(.231,.107,.099),BASE)
            if q==2:
                # Machined inset on the inner plane. Rain channels in
                # the casting also break up the broad face under the dish.
                for j in range(4):
                    kit.box((k*1.407,8.117+.103*j,-.267),(.079,.047,1.217),BASE)
                    kit.box((k*1.811,8.347+.103*j,.821),(.471,.043,.071),BASE)
                for j in range(6):
                    for z in (-.537,.149):
                        x=k*2.457
                        kit.tube((x-.043,7.879+j*.177,z),(x+.043,7.879+j*.177,z),.023,ALLOY,6)
                for r,depth,tint in [(.381,.033,ALLOY),(.217,.067,WASH),(.139,.099,BASE)]:
                    kit.add(drum(n),T(k*2.673,11.31,.0)@Z(pi*.5)@S(r,depth,r),tint)
            kit.add(ball(11,7),T(k*2.723,11.31,.0)@S(.079),GLOW)
    return kit.seal()

@lru_cache(None)
def service(q):
    """Power conversion, ventilation, trays and conduit from the cabin."""
    kit=Assembly()
    kit.box((-4.417,.137,-.671),(2.271,.43,2.911),STONE,.037)
    kit.box((-4.417,1.157,-.671),(2.047,1.701,2.713),PEARL,.031)
    kit.box((-4.417,2.047,-.671),(2.181,.119,2.791),BASE,.033)
    for k in (-1,1):
        kit.box((-4.417+k*.491,1.107,.693),(.949,1.397,.079),BASE,.019)
        for j in range(9):
            kit.box((-4.417+k*.491,.619+.081*j,.759),(.846,.039,.127),STEEL)
        kit.box((-4.417+k*.491,1.579,.779),(.447,.079,.041),LAMP)
        kit.box((-4.417+k*.491,1.713,.779),(.627,.073,.131),WASH)
        kit.tube((-4.417+k*.859,.271,.749),(-4.417+k*.859,2.013,.749),.036,ALLOY)
    for side in (-1,1):
        x=-4.417+side*1.031
        for j in range(3):
            kit.box((x,1.117,-1.439+j*.77),(.077,1.471,.657),WASH,.013)
            kit.box((x+side*.071,1.639,-1.441+j*.77),(.041,.139,.519),BASE)
    for j in range(5):
        z=-.919+j*.137
        kit.line([(-3.47,1.13,z),(-3.173,1.13,z),(-2.741,.931,z),
                  (-2.391,.931,z),(-1.973,1.411,z)],.047,CABLE)
    # Narrow marker lights are mounted on real instrument poles.
    kit.add(drum(9,.0),T(4.,1.667,.0)@S(.047,3.681,.047),STEEL)
    kit.box((4.,.139,.0),(.497,.49,.497),STONE,.071)
    kit.box((4.,3.511,.0),(.291,.113,.291),BASE,.071)
    kit.add(ball(13,7),T(4.,3.621,.0)@S(.087,.131,.087),LAMP)
    return kit.seal()

def chassis(s,q):
    install(s,foundation(q))
    if q:
        count=16
        seats=v([Y(i*tau/count) for i in range(count) if abs(i-count*.75)>1.43])
        install(s,buttress(q),seats)
        install(s,service(q))
