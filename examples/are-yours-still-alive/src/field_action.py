"""Close instrument. Rear key notches are real clearances for the sharps.
The same timed action lifts the ivory, the wippen and the felt hammers.
Dimensions in centimetres.
"""
from functools import lru_cache
from math import pi,tau,cos,sin
import numpy as np
from monument.geometry import mat,drum,ball,lathe,arch,rim,cube,solid,join,surface
from monument.space import I,T,S,X,Y,Z,v
from field_materials import GRAPHITE,STEEL,OIL,BRASS,IVORY,CHROME,COPPER,EMBER,LACQUER,STRING
from field_hand import KEY,DEPTH,REAR,AXLE,JOINT,where,dip,stroke

BONE=mat('efe4c8',.029,.227,0,.39,524)
JET=mat('12131a',.087,.213,0,.27,525)
WALNUT=mat('501a0e',.063,.227,0,.33,461)
MAPLE=mat('a36536',.013,.443,0,.41,461)
FELT=mat('761721',.012,.913,0,.57,526)
WOOL=mat('e4d3b3',0.,.877,0,.57,526)
NURE=mat('9d653a',.733,.296,0,.43,451)
SUN=mat('ffbb6e',0.,.23,1.67,.17,452)
KEYS=range(-18,20)
SHARP=10.381

def ebony(j):return j%7 in (0,1,3,4,5)

@lru_cache(None)
def sharp():
    # A returned sloping toe and a rolled top. The bright strip of sky
    # follows the crown of the black key all the way to its end.
    z0=REAR+SHARP
    y,z=np.array([(-.726,REAR+.19),(.723,REAR+.19),(1.113,REAR+.21),
                  (1.197,REAR+.277),(1.197,z0-.703),(1.177,z0-.561),
                  (1.124,z0-.479),(.971,z0-.439),(.067,z0-.163),
                  (-.291,z0-.151),(-.713,z0-.208)]).T
    return solid(np.stack((-z,y),axis=1),1.273)

def keys(s):
    # The fallboard is built of moulded shellac with a thin strip of
    # felt where the keys return. No part of it intersects a moving key.
    s.box((0.,-4.137,-3.18),(91.,1.673,20.941),JET,.031)
    s.box((0.,-3.117,7.13),(91.,.357,.667),WALNUT,.037)
    s.box((0.,-3.113,7.491),(91.,.081,.089),BRASS,.021)
    s.box((0.,-4.237,7.19),(91.,.073,.491),BRASS,.017)
    s.box((0.,-3.471,7.247),(91.,.109,.391),NURE,.037)
    s.box((.0,.121,REAR-.13),(91.,.851,.577),WALNUT,.017)
    s.box((.0,1.317,REAR+.491),(91.,.44,1.431),FELT,.017)
    s.box((.0,1.991,REAR+.071),(91.,.843,1.796),JET,.037)
    for y,z,r,m in [(1.533,.77,.097,BRASS),(1.721,.937,.061,NURE),(2.107,.983,.071,BRASS),
                    (2.417,.443,.191,WALNUT),(2.51,.49,.044,COPPER)]:
        s.cyl((0.,y,REAR+z),r,91.,m,JOINT,n=17)
    for j in KEYS:
        x=(j-1.5)*KEY
        who,delay=where(j)
        # Each white key has a long shank and a full-width head, its
        # exact notch depending on the adjacent accidental pair.
        xl=-.5*KEY+.041+.673*ebony(j-1)
        xr=.5*KEY-.041-.673*ebony(j)
        shoulder=SHARP+.113
        shank=shoulder-.071
        ww=KEY-.081
        with s.scope(lambda c,i=who,d=delay,x=x:T(x,0.,REAR)@X(dip(c.local+d,i))):
            s.box(((xl+xr)*.5,-1.066,shank*.5),(xr-xl-.026,1.761,shank),IVORY,.011)
            s.box(((xl+xr)*.5,-.103,shank*.5),(xr-xl,.206,shank),BONE,.031)
            span=DEPTH-shoulder
            tip=DEPTH-.199
            s.box((0.,-1.033,shoulder+(span-.199)*.5),(ww-.037,1.736,span-.199),IVORY,.023)
            s.box((0.,-.107,shoulder+.5*span),(ww,.214,span),BONE,.041)
            s.box((0.,-1.029,tip+.051),(ww-.03,1.61,.101),BONE,.037)
            s.box((0.,-1.937,tip-.371),(ww-.077,.093,.611),MAPLE,.031)
            s.box((0.,-.711,shoulder-.091),(xr-xl-.091,.817,.411),IVORY,.027)
        if ebony(j):
            m=T(x+.5*KEY,.0,.0)
            s.add(sharp(),m@Y(pi*.5),JET)
            s.box((x+.5*KEY,1.184,REAR+4.951),(1.279,.127,8.993),JET,.09)

def action(s):
    # Rosewood crossbar, cast frame and upright action. Light comes
    # in between the iron ribs, across strings in groups of three.
    s.box((.0,3.151,REAR-.63),(91.,1.393,1.291),WALNUT,.019)
    for y,z,r,m in [(2.613,.0,.071,BRASS),(2.81,.031,.024,BRASS),(3.331,-.01,.067,COPPER),
                    (3.861,-.311,.116,BRASS),(4.13,-1.17,.23,NURE),(4.31,-1.09,.031,BRASS)]:
        s.cyl((0.,y,REAR+z),r,91.,m,JOINT,n=17)
    for j in KEYS:
        x=(j-1.5)*KEY
        who,delay=where(j)
        channel=who+(4 if delay else 0)
        # The hammer lifts from the rail, pivots about the action,
        # and aims the padded striking face at its own set of strings.
        with s.scope(lambda c,i=who,d=delay,x=x:T(x,4.117,REAR-1.631)@X(-.137-.164*stroke(c.local+d,i))):
            s.add(lathe([(.311,.0),(.343,.741),(.194,1.23),(.141,1.443),
                         (.136,5.664),(.237,5.781)],19),I,MAPLE)
            for y,r,h,m in [(.491,.379,.079,BRASS),(.827,.321,.117,NURE),
                           (1.361,.194,.091,COPPER),(5.476,.171,.221,BRASS)]:
                s.cyl((0.,y,0.),r,h,m,n=17)
            s.add(ball(21,13),T(0.,6.051,.0)@S(.717,1.107,.791),MAPLE)
            s.add(ball(21,13),T(0.,6.177,-.31)@S(.773,1.179,.867),FELT)
            s.add(ball(21,13),T(0.,6.217,-.551)@S(.783,1.223,.849),WOOL)
        s.cyl((x,4.209,REAR-1.097),.274,.621,BRASS,AXLE,n=17)
        s.cyl((x,4.209,REAR-.731),.157,.13,STEEL,AXLE,n=7)
        s.cyl((x,4.209,REAR-.647),.071,.046,GRAPHITE,AXLE,n=6)
        for k in (-1,0,1):
            s.add(drum(11,0),T(x+.3*k,18.417,REAR-6.871)@X(-.218)@S(.038,39.77,.038),
                  STRING,extra=(channel,k,j,0))
            s.cyl((x+.301*k,3.67,REAR-3.611),.114,.511,NURE,AXLE,n=11)
        # Stamped scroll and two brads on the recessed front rail.
        s.add(arch(.384,.421,.051,n=19),T(x,2.978,REAR+.033),NURE)
        for h in (-1,1):
            s.cyl((x+.831*h,3.047,REAR+.013),.061,.051,BRASS,AXLE,n=11)
    for i in range(-4,5):
        a=(i*4.-1.)*KEY
        for off,w,m in [(0.,.73,NURE),(-.46,.163,BRASS),(.46,.157,BRASS)]:
            s.link((a+off,3.11,REAR-5.67),(a+off+9.7,44.,REAR-16.),w,m,n=24)
        s.add(arch(3.847,4.491,.77),T(a+4.81,10.117,REAR-9.17)@X(-.191),NURE)
    # A quiet, irregular constellation of lamps beyond the strings.
    rng=np.random.default_rng(411)
    for j in range(121):
        s.add(ball(9,7),T(rng.uniform(-84.,74.),rng.uniform(-13.,36.),rng.uniform(-87.,-51.))
              @S(rng.uniform(.077,.419)),EMBER if j%7 else SUN)
    # Distant bronze ribs beyond the player's stool. Specular lines on
    # their fluted profiles break up into small amber circles at macro focus.
    for j in range(22):
        bearing=1.147-.109*j
        x=-19.-42.*cos(bearing)
        z=17.71+48.*sin(bearing)
        s.cyl((x,-11.,z),1.537,71.,WALNUT,n=21)
        for k,r,m in [(-1.,.11,NURE),(0.,.153,BRASS),(1.,.117,NURE)]:
            s.cyl((x+1.507,-11.,z-.567*k),r,69.,m,n=13)
        s.add(ball(13,9),T(x+1.631,-12.7-.41*j,z-.237)@S(.211,.943,.237),SUN)
    for j in range(7):
        x=-17.1-3.63*j
        s.add(arch(3.21,3.491,.413,n=33),T(x,-17.71,12.11-.34*j)@Y(pi*.5),NURE)
        for k in range(15):
            p=T(x,-19.+k*1.873,11.31-.34*j)
            s.add(ball(11,7),p@S(.137,.411,.113),SUN if k%4==0 else BRASS)
    for j in range(41):
        s.add(ball(9,7),T(-61.+rng.uniform(-13.,7.),rng.uniform(-6.,51.),rng.uniform(-91.,47.))
              @S(rng.uniform(.117,.477)),SUN)
