"""The house of books. Four storeys surround one reader and one open page.

Distances use decimetres here and in the book and desk. Each volume has a
separate width, inset, height, binding, spine stamp and response to the
passing light. Balconies, their ladders and the skylight are true solids.
"""
from form import *
import stacks
from craft_observatory import lantern
from embers import spray

BASE=-11.201
BAYS=24
TIERS=4
STEP=32.713
UPPER=BASE+TIERS*STEP
ANGLE=tau/BAYS
R=83.64
FRONT=R-12.31
SLOT=2*R*tan(ANGLE*.5)
DARK=mat("221916",.093,.397,.0,.329,420)
BURL=mat("693a27",.124,.334,.0,.424,420)
CARVED=mat("915537",.176,.372,.0,.39,420)
EBONY=mat("372516",.124,.315,.0,.372,420)
BRASS=mat("b67b42",.706,.313,.0,.221,421)
LEAF=mat("deb775",.729,.326,.0,.371,421)
VELLUM=mat("eedab1",.0,.571,.0,.14)
IRON=mat("21363d",.637,.313,.0,.43)
MARBLE=mat("1e373b",.294,.381,.0,.278,2)
LIGHT=mat("ffe2aa",.069,.431,1.461,.01,836)
BLUE=mat("acd1e9",.13,.321,1.03,.047,836)
COLORS=("612418","51301b","262f49","664631","772818","382e26","25473f",
        "5c1521","6b432d","383026","865238","1b323c","292019","9c662e")

def blocks():
    return v([Y(k*ANGLE)@T(z=R)@Y(pi) for k in range(BAYS)])

def bays(s):
    rng=np.random.default_rng(854)
    mounts=blocks()
    width=SLOT-2.27
    edge=SLOT*.5
    bookmats=[]
    bindings=[]
    seeds=[]
    planks=[]
    for i,base in enumerate(mounts):
        for level in range(TIERS):
            h=BASE+STEP*level
            for row in range(8):
                y=h+1.316+3.611*row
                planks.append(base@T(0.,y-.167,-1.417)@S(SLOT,.273,3.54))
                for k in (-1,1):
                    count=int(rng.integers(13,22))
                    w=rng.uniform(.344,.877,count)
                    w*=width*.481/w.sum()
                    x=k*.25*width+np.cumsum(w)-.5*w-width*.24
                    z=rng.uniform(-.347,.157,count)
                    a=rng.uniform(2.251,3.177)
                    height=np.clip(rng.normal(a,.174,count),1.841,3.288)
                    depth=height*rng.uniform(.61,.8,count)
                    centers=np.stack([x,y+np.zeros(count),z-.5*depth],axis=1)
                    sizes=np.stack([.961*w,height,depth],axis=1)
                    bookmats.append(base@series(centers,sizes))
                    dye=v([mat(COLORS[rng.integers(0,len(COLORS))],.027,.61,.0,.152,425) for j in range(4)])
                    choice=rng.choice(4,count,p=[.73,.11,.08,.08])
                    cloth=dye[choice]
                    cloth[:,:3]*=rng.uniform(.644,1.427,(count,1))
                    bindings.append(cloth)
                    stamps=rng.uniform(size=(count,4))
                    stamps[:,:3]=stamps[choice,:3]
                    stamps[:,3]=.1*level+.21*row+.371*i+rng.uniform(.0,.08,count)
                    seeds.append(stamps)
    covers=np.concatenate(bookmats)
    s.volumes=covers
    s.add(stacks.folio(),covers,np.concatenate(bindings),extra=np.concatenate(seeds))
    s.add(cube(0),covers@T(.0,.961,-.08)@S(.93,.05,.79),VELLUM)
    s.add(cube(.017),v(planks),EBONY)
    # Bronze arched supports and the continuous galleries.
    by=v([m@T(y=BASE+STEP*i) for i in range(TIERS) for m in mounts])
    s.add(cube(0),by@T(0.,STEP*.5,-4.019)@S(SLOT+.94,STEP,1.97),DARK)
    for x,w in [(.0,.531),(edge,1.71)]:
        s.add(cube(.021),by@T(x,STEP*.5,-.83)@S(w,STEP,4.41),BURL)
        s.add(cube(.016),by@T(x,STEP*.5,1.39)@S(w*.69,STEP,.31),CARVED)
    cols=by@T(edge,0,1.569)
    s.add(lathe([(.917,.0),(1.19,.88),(.713,1.623),(.771,2.77),(.556,3.49),
                 (.526,25.61),(.877,27.18),(1.189,28.22),(1.091,29.3)],32,12,.091),cols,BURL)
    for y,r,t in [(1.464,1.,.634),(3.531,.761,.216),(4.,.713,.137),
                  (25.17,.681,.191),(25.91,.73,.279),(27.47,1.161,.337)]:
        s.add(drum(24),cols@T(y=y)@S(r,t,r),BRASS)
    for y,w,d,z,dye in [(1.03,1.73,5.1,-.28,EBONY),(29.94,1.711,6.43,.471,BURL),
                         (29.13,.273,6.91,.43,LEAF),(31.91,1.371,17.42,3.73,BURL),
                         (31.46,.126,17.683,3.731,BRASS),(32.29,.194,17.67,3.81,BRASS)]:
        s.add(cube(.021),by@T(0.,y,z)@S(SLOT+.67,w,d),dye)
    plumb=cols@T(0,14.611,1.263)
    s.add(cube(.044),plumb@S(1.493,.71,2.484),IRON)
    s.add(drum(18),plumb@T(z=.871)@S(.785,.972,.785),BRASS)
    for i,m in enumerate(plumb):
        if i%2==0:
            lantern(s,m@T(0.,.481,.871),3.49)
    for level in range(1,TIERS):
        high=BASE+STEP*level
        for y,r,dye in [(high+.147,.241,EBONY),(high+1.18,.091,BRASS),
                        (high+5.711,.093,BRASS),(high+9.117,.261,LEAF)]:
            s.hoop((0.,y,0.),FRONT,r,dye,n=245)
        thetas=np.arange(BAYS*9)*(ANGLE/9)
        upright=v([Y(t)@T(0.,high,FRONT) for t in thetas])
        s.add(lathe([(.394,.0),(.417,.646),(.196,1.426),(.173,5.33),(.27,5.79),
                     (.194,6.77),(.225,8.48),(.391,9.117)],11),upright,IRON)
        s.add(ball(11,7),upright[::3]@T(y=9.26)@S(.591),BRASS)
        s.add(cube(0),upright[::3]@T(.0,-1.,-.471)@S(.34,2.917,1.963),BRASS)
        for k in (-1,1):
            s.add(cube(.013),upright@T(x=.663*k,y=3.12)@Z(k*.316)@S(.157,4.662,.214),IRON)
    for angle,level in [(-1.611,1),(-2.01,0),(.81,1),(3.17,0),(-.21,2),(2.81,3),(.466,0),(1.712,2)]:
        with s.scope(Y(angle)@T(0.,level*STEP+BASE,R-9.83)@X(.274)):
            for k in [-1,1]:
                s.box((k*2.293,15.,0.),(.419,30.217,.713),BURL,.083)
                for y in (1.,12.,25.,29.71):
                    s.box((k*2.293,y,.0),(.463,.446,.769),BRASS,.066)
            for i in range(12):
                s.cyl((0.,i*2.34+.87,.0),.186,4.622,CARVED,Z(pi*.5),n=10)

def cupola(s):
    # Feathered skylight, circular reading floor and bronze compass inlay.
    s.cyl((0.,BASE-.441,0.),R+3.,.887,MARBLE,n=144)
    for r,w,col in [(17.41,.481,BURL),(19.,.18,LEAF),(31.11,.117,BRASS),
                    (38.,.51,BRASS),(38.88,.41,CARVED),(42.,.056,VELLUM),
                    (43.71,.96,EBONY),(45.31,.37,LEAF),(54.68,.54,BRASS),
                    (54.,.64,DARK),(66.,3.1,EBONY),(67.8,.26,BRASS),
                    (74.7,.34,BRASS),(79.,.71,EBONY)]:
        s.add(wheel(1.-w/r,172),T(y=BASE+.071)@S(r,.036,r),col)
    for i in range(32):
        with s.scope(Y(i*tau/32)@T(y=BASE+.043)):
            r=52.7 if i%8==0 else 41.3 if i%4==0 else 36.1 if i%2==0 else 27.1
            w=5.61 if i%8==0 else 2.43 if i%4==0 else 1.786
            for k,material in ((-1,BRASS),(1,CARVED)):
                s.add(Shape([(0,.0,18.),(k*w,.0,21.),(.0,.0,r)],
                            [(0,2,1)] if k==1 else [(0,1,2)]),I,material)
            s.box((0.,.0,64.),(.136,.07,21.4),LEAF)
            s.add(cube(.0),T(z=62.67)@Y(.785)@S(2.346,.081,2.346),BRASS)
            s.add(cube(.0),T(y=.036,z=62.67)@Y(.785)@S(1.71,.076,1.71),DARK)
    for i in range(6):
        s.cyl((0.,BASE-.03+i*.021,0.),16.48-i*1.1,.143,EBONY if i%2 else DARK,n=95)
    ribs=v([Y(i*ANGLE)@T(y=UPPER) for i in range(BAYS)])
    s.add(arch(R-3.,R-1.6,1.481,.0,1.27,76),ribs,BRASS)
    s.add(arch(R-5.,R-3.,2.419,.0,1.28,74),ribs,IRON)
    for y in np.linspace(.0,1.212,9):
        r=(R-3.)*cos(y)
        s.hoop((0.,UPPER+(R-3.)*sin(y),0.),r,.516,EBONY,n=181)
        s.hoop((0.,UPPER+(R-4.)*sin(y),0.),r-.417,.194,BRASS,n=181)
    # The upper dome is glazed.
    theta=np.linspace(0,tau,149)[None,:]
    lat=np.linspace(0,.5*pi,61)[:,None]
    dome=surface(np.cos(lat)*np.cos(theta),np.sin(lat),-np.cos(lat)*np.sin(theta))
    s.add(dome,T(y=UPPER)@S(R+2.18),BLUE)
    for i in range(BAYS):
        with s.scope(Y(i*ANGLE)@T(y=UPPER)):
            s.link((.0,78.,.0),(.0,76.1,28.46),.223,BRASS)
    s.add(ball(118,38),T(y=UPPER+76.81)@S(27.5,2.7,27.5),LIGHT)
    s.hoop((0.,UPPER+75.,.0),27.8,1.491,BRASS,n=153)

def study(s):
    # Cartographer's borrowed plans, brass candleholders and map rack.
    s.box((.0,-2.631,-.374),(17.65,.571,8.782),BURL,.034)
    s.box((.0,-2.95,-.374),(17.792,.136,8.829),BRASS,.021)
    s.box((.0,-3.48,-.374),(17.131,.971,8.64),DARK,.067)
    s.box((.0,-2.338,.631),(10.461,.029,5.866),mat("294144",.047,.426,.0,.283,423),.018)
    for k in (-1,1):
        for j in (-1,1):
            p=(7.513*k,0.,3.491*j-.374)
            s.add(lathe([(.837,-11.21),(.817,-10.67),(.388,-9.984),(.694,-9.231),(.287,-7.91),
                         (.337,-5.311),(.636,-4.43),(.517,-3.361)],36,12,.076),T(p),BURL)
            s.hoop((p[0],-9.14,p[2]),.641,.063,BRASS,n=34)
            s.hoop((p[0],-4.416,p[2]),.62,.054,BRASS,n=34)
        for i in range(3+(k==1)):
            with s.scope(T(k*(6.78+.16*cos(i*27)),-2.315+i*.526,.17*k)@Y(.24*sin(9*i))):
                s.box((0.,.243,.0),(3.614,.426,3.713),stacks.paperold,.039)
                jacket=(stacks.leather,stacks.green,IRON,stacks.vermilion)[i]
                for h in (.039,.463):
                    s.box((.0,h,.0),(3.731,.076,3.842),jacket,.064)
                s.box((.0,.243,1.896),(3.768,.523,.137),jacket,.185)
                for x in (-1.59,-1.47,1.47,1.59):
                    s.box((x,.243,1.974),(.051,.487,.027),BRASS,.061)
        x=k*4.33
        with s.scope(T(x,.0,-3.318)):
            s.add(lathe([(.71,-2.34),(.769,-2.282),(.666,-2.179),(.41,-2.09),
                         (.473,-2.03),(.256,-1.84),(.178,-1.43),(.129,-.113),(.163,.237),
                         (.37,.423),(.427,.561),(.294,.761)],61,12,.027),I,BRASS)
            for y,r in [(-2.27,.766),(-1.741,.273),(.47,.441),(.784,.32)]:
                s.hoop((.0,y,.0),r,.039,LEAF)
            s.cyl((.0,1.621,.0),.24,1.868,stacks.paperold,n=31)
            s.cyl((.0,2.58,.0),.021,.17,DARK,n=8)
            s.add(lathe([(.19,2.371),(.263,2.49),(.246,2.61),(.17,2.53),(.0,2.521)],64,7,.053),I,VELLUM)
            def flame(c,k=k):
                return T(y=2.921)@Z(.049*sin(c.t*11+k)+.14*sin(c.t*4.834+k))@S(.118,.347+.036*sin(c.t*14.19+k),.126)
            s.add(ball(32,16),flame,stacks.mantle)
            for j in range(9):
                a=j*tau/9.
                s.add(ball(14,9),T(.238*cos(a),2.521-.29*sin(a)**8,.241*sin(a))@S(.039,.133+.243*sin(a)**8,.043),VELLUM)

def interior(s):
    bays(s)
    cupola(s)
    spray(s,6773,pos=(.0,37.,-.0),spread=(82.,87.,92.),vel=(.26,.191,.13),
          variation=(.08,.14,.21),color=(6.18,4.31,1.39),life=7.,r=.0157,mode=0,seed=6915)
    spray(s,1042,pos=(.0,1.173,.0),spread=(9.,8.,11.),vel=(.077,.117,-.056),variation=(.37,.17,.14),
          color=(1.61,.737,.217),life=7.,r=.008,mode=0,seed=451)

def room(c):
    c.type=836.
    c.aux[1]=[1.,1.,.0,.0]
    from craft_cartographer import clock
    c.aux[2]=[smooth(74.316,75.594,c.t),clock(c.t),0.,0.]
    c.aux[3]=[smooth(78.13,80.8,c.t),0.,0.,0.]
    c.sun=(-.16,.975,-.21)
    c.key=(3.31,2.52,1.67)
    c.fog=(.034,.037,.081)
    c.sky=(.043,.114,.231)
    c.horizon=(.217,.131,.086)
    c.density=.0044
    c.interior=1.
    c.rays=.041
    c.cloud=c.dust=0
    c.ambient=.521
    c.env=.37
    c.penumbra=.027
    c.bloom=.707
    c.probe=(1,.417,.249)
    c.contrast=1.094
    c.shadow=(.0,45.,.0,95.)
    c.lamp(0,(-12.173,68.,13.),(9974.,6121.,2266.),9.237,.000077)
    c.shade(0,.873,(.0,4.841,.0),64.)
    for j in range(4):
        t=tau*j/4+.737
        c.lamp(1+j,(51.*sin(t),24.+26.*(j%2),51.*cos(t)),(2591.,1081.,314.),3.81,.0006)
    c.lamp(5,(.0,3.737,.0),(236.,107.,34.1),2.71,.003)

def sweep(c):
    room(c)
    u=c.u
    k=.54*u+.46*ease(u)
    # From a shelf on the second tier, clear the balustrade in an arc and
    # find the scholar at the centre of the tiled compass below.
    theta=-1.145+.984*k
    radius=77.777-35.821*k
    eye=v([radius*sin(theta),37.61-14.14*k,radius*cos(theta)])
    angle=theta+.181+.461*k
    at=v([R*sin(angle),37.423-41.146*k,R*cos(angle)])
    aim=mix(at,v([.0,4.3,.0]),smooth(.013,.94,u))
    c.camera(eye,aim,49.94+15.181*k,roll=-3.11+5.73*k,aperture=.191,near=.107,far=430.)
    c.lamp(5,(68.*sin(theta+.13),39.44-14.14*k,68.*cos(theta+.13)),(417.,181.,66.4),3.11,.0005)
    c.exposure=.761

def lightwave(c):
    room(c)
    u=c.u
    k=.713*u+.287*ease(u)
    eye=v([21.782-28.721*k,15.171+15.481*k,50.172+17.1*k])
    at=v([-11.71+6.641*k,15.41-2.831*k,-14.53])
    c.camera(eye,at,57.417+1.63*u,roll=-3.43+4.877*u,near=.143,far=437.,aperture=.119)
    c.aux[3]=[k,1.,17.117,.0]
    v0=.51*u+.49*ease(u)
    c.aux[5,:3]=[-21.61+3.717*v0,26.849-2.349*v0,-21.76]
    c.lamp(5,(.0,12.41+58.*k,.0),(416.,829.,1722.),8.347,.00048)
    c.exposure=.751
    c.density=.0016
    c.rays=.016
    c.lamp(0,(-12.173,68.,13.),(1713.,971.,364.),9.237,.000077)
