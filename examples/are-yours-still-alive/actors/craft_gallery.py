"""The reader, the wall of volumes, and the same paper from the press."""
from form import *
import stacks
from craft_rotunda import interior, study, room, sweep, lightwave
from craft_plates import masks

DESK=.0
LEAF=mat("efd8a7", .01, .683, .0, .051, 812)
DIVIDER=mat("d3a85c", .791, .277, 0, .21, 421)

def instruments(s):
    # Ink well with fluted lid, stem and a cut quill.
    with s.scope(T(-3.594,.0,-1.89)):
        s.add(lathe([(.27,0),(.371,.047),(.391,.227),(.39,.434),(.251,.521),
                     (.23,.557),(.251,.61),(.143,.664)],49,11,.026),I,stacks.ebony)
        for y,r in [(.09,.38),(.511,.265),(.63,.217)]:
            s.hoop((0,y,0),r,.022,DIVIDER)
        with s.scope(T(y=.51)@Z(.39)@X(-.27)):
            line=np.linspace(.0,1.,36)
            s.pipe(np.column_stack((.119*line**2,line*3.746,.481*line**3)),.018,stacks.paperold)
            a=np.linspace(0,1,151)[:,None]
            b=np.linspace(-1.,1.,12)[None,:]
            width=(.384+.071*b)*np.sin(pi*a)**.62
            x=b*width+.119*(.35+.65*a)**2
            y=1.311+2.435*a+.31*abs(b)*width
            z=.481*(.35+.65*a)**3+.061*b*b
            s.add(surface(x,y,z),I,mat("ddca97",.013,.661,0,.24))
    with s.scope(T(3.24,.097,.141)@Y(.16)):
        for side in (-1,1):
            m=T(y=.021*side)@Y(.163*side)
            s.add(cube(.09,2),m@T(z=.87)@S(.11,.074,1.93),DIVIDER)
            s.add(cube(.061,2),m@T(z=2.06)@S(.047,.041,.717),steel)
            s.add(cube(.073),m@T(z=1.69)@S(.14,.126,.31),stacks.ebony)
        s.cyl((0,.012,0),.16,.114,DIVIDER)
        s.cyl((0,.083,0),.071,.041,steel,n=6)
        s.box((.0,.0,-.241),(.081,.091,.26),stacks.patina)
        s.cyl((0,0,.71),.029,.56,bronze,Z(pi/2))

def book(s):
    s.box((0.,.042,.0),(5.49,.114,3.664),stacks.leather,.064)
    s.box((0.,.079,.0),(5.45,.049,3.628),stacks.dullgold,.059)
    s.cyl((.0,.19,.0),.19,3.68,stacks.leather,X(pi/2),n=46)
    for z in np.linspace(-1.73,1.73,13):
        s.hoop((0,.194,z),.181,.014,stacks.patina,X(pi/2))
    for k in (-1,1):
        for i in range(13):
            y=.119+.019*i
            s.box((k*1.397,y,.0),(2.492+.023*cos(i),.0191,3.475+.026*sin(i)),stacks.paperold,.019)
    for idx,side,moving in [(0,-1,0),(2,1,0),(1,1,1)]:
        material=mat("f4dfb9",.011,.737,.0,.054,812,float(idx),float(side))
        s.add(panel(186,47), I, material, extra=(moving,0.,0.,0.))
    # A mulberry silk bookmark emerges below the pages.
    ribbon_points=np.linspace(.0,1.,47)[:,None]
    s.add(surface(-.66+np.array([-.083,.083])+.186*ribbon_points**1.7,
                  .244-.217*smooth01(ribbon_points*2.7),
                  1.683+1.193*ribbon_points),I,stacks.vermilion)

def smooth01(x):
    y=np.clip(x,0.,1.)
    return y*y*(3-2*y)

def reader(s):
    from craft_cartographer import author
    author(s)
    # Walnut high back, leather cushion and turned brass pins.
    s.box((0.,-3.98,7.26),(4.618,7.487,.618),stacks.walnut,.114)
    s.box((0.,-3.73,7.56),(4.171,6.516,.183),stacks.leather,.149)
    for k in [-1,1]:
        s.cyl((k*2.38,-5.511,7.17),.157,11.337,stacks.walnut)
        s.add(ball(),T(k*2.38,.16,7.17)@S(.24),DIVIDER)
        for j in range(25):
            s.add(ball(11,7),T(k*1.914,-.681-.256*j,7.693)@S(.051),DIVIDER)
        s.box((k*2.35,-3.98,5.467),(.491,.391,3.87),stacks.walnut,.13)
        s.cyl((k*2.35,-7.41,4.57),.121,7.5,stacks.walnut)
    s.box((0.,-6.,5.597),(4.777,.714,3.498),stacks.walnut,.043)

def build():
    s=Scene()
    s.atlas=masks()
    interior(s)
    with s.scope(T(z=DESK)):
        study(s)
        reader(s)
        with s.scope(T(y=-2.338,z=.838)):
            book(s)
            instruments(s)
    return s

def desk_light(c):
    room(c)
    c.type=819.
    c.shadow=(0,-1.37,DESK+1.,9.33)
    c.spots=[]
    c.density=.023
    c.rays=.071
    c.ambient=.46
    c.env=.391
    c.exposure=.569
    def candle(j,color):
        t=c.t+2.146*j
        return v(color)*(1.+.041*cos(7.43*t)+.024*sin(3.1*t)*cos(14.03*t))
    c.lamp(0,(-4.33,2.967,DESK-3.318),candle(0,(67.1,36.2,12.51)),.489,.004)
    c.lamp(1,(4.33,2.967,DESK-3.318),candle(1,(71.61,37.31,13.07)),.411,.004)
    c.lamp(2,(-5.157,7.841,DESK+5.73),(28.4,46.87,71.67),1.431,.007)
    # A reading light to camera right warms when the second voice enters.
    lift=smooth(76.83,78.49,c.t)-smooth(80.07,80.824,c.t)
    c.lamp(5,(-1.486,4.291,DESK+1.141),v([11.,21.44,38.17])*(.21+lift),.73,.0)
    c.lamp(3,(1.4,1.6,DESK+.93),(1.371,.971,.464),.88,.01)
    c.lamp(4,(7.28,5.17,DESK+6.03),(13.1,6.14,2.07),2.37,.006)
    c.shade(0,.61,(0,-1.73,DESK+1.7),6.2)
    c.shade(1,.69,(0,-1.6,DESK+1.7),6.2)
    c.penumbra=.024
    c.probe=(1,.37,.139)

def mortal(c):
    desk_light(c)
    u=c.u
    k=.44*u+.56*ease(u)
    eye=v([-8.67+2.55*k,5.47+3.99*u,DESK+14.76-6.16*u])
    aim=v([-.357+.378*u,1.806-3.63*k,DESK+4.113-3.184*k])
    c.camera(eye,aim,41.71+3.47*u,2.87-4.53*u,aperture=.171,near=.14,far=530.)
    c.focus=float(norm(eye-mix(v([0.,3.071,DESK+5.67]),aim,smooth(.26,.86,u)))[0])

def inscription(c):
    from craft_cartographer import ORIGIN, page, mark
    desk_light(c)
    u=c.u
    k=smooth(82.01,85.26,c.t)
    lead=smooth(80.83,82.64,c.t)
    c.lamp(3,(1.4,1.6,DESK+.93),(1.771,1.224,.473),.81,.031)
    hub=v([ORIGIN[0],page(*ORIGIN),ORIGIN[1]])
    eye=mix(hub+v([-.871+.31*lead,1.031+.251*lead,.913-.068*lead]),v([.47,6.17,DESK+2.67]),k)
    aim=mix(hub+v([.033,.127,.0]),v([.057,-1.837,DESK+.89]),k)
    c.camera(eye,aim,30.27+4.31*k,-6.41+4.11*k,aperture=.017+.039*k,near=.013,far=246.)
    c.focus=float(norm(eye-mix(mark(c.t)+v([.0,.084,.0]),aim,smooth(82.19,83.17,c.t)))[0])
    c.bloom=.617
    c.exposure=.476+.031*k
