"""Replaceable ceramic tiles, cast ribs, harnesses and heat shields.

These surfaces live in the moving reference frame of the parent machine.
Ranges of fittings share one mesh and a single transform array.
"""
from functools import lru_cache
from math import cos,sin,pi,tau
import numpy as np
from monument.geometry import mat,drum,ball,arch,wheel,cube,lathe,rim,ribbon
from monument.space import I,T,S,X,Y,Z,v,series,bar
from field_materials import (GRAPHITE,STEEL,IVORY,OIL,COPPER,BRASS,ASH,PAINT,
                             CHROME,STEAM,EMBER,CINDER,ARMED)

SIDE=Z(-pi*.5)
AHEAD=X(pi*.5)
INSET=mat('07090f',.41,.63,0,.49,451)
GLASS=mat('172c3c',.76,.113,0,.07,451)
IRON=mat('515968',.79,.477,0,.77,451)
TIN=mat('b7ad92',.66,.407,0,.83,451)
WINE=mat('8d3825',.44,.489,0,.71,451)
RUST=mat('643926',.52,.47,0,.73,451)
LIT=mat('ff941c',.21,.41,2.41,.11,452)
CREE=mat('6bcbde',.17,.23,1.411,.06,452)
NEEDLE=mat('df523d',.13,.37,4.931,.07,453)

def gang(s,rows,part,placements,coat):
    local=v(list(placements))
    if local.ndim==2:
        s.add(part,rows@local,coat)
    elif local.size:
        s.add(part,(rows[:,None]@local[None,:]).reshape(-1,4,4),coat)

@lru_cache(None)
def collar(n):
    return lathe([(.687,-.57),(.876,-.57),(.946,-.469),(.946,-.419),(.901,-.381),
                  (.901,-.187),(.956,-.116),(.956,.076),(.99,.134),(.99,.217),
                  (.957,.261),(.827,.261),(.788,.217),(.75,.217),(.695,.14),
                  (.665,-.17),(.665,-.51),(.687,-.57)],n)

def radiator(s,rows,team,high):
    skin=TIN if team==1 else IRON
    enamel=IVORY if team==1 else GRAPHITE
    n=72 if high else 28
    def put(part,m,coat):gang(s,rows,part,m,coat)
    def ring(x,r,width,inner,coat):
        put(wheel(inner,n),T(x,0,0)@SIDE@S(r,width,r),coat)
    # There is no flat cap. Four concentric, stepped throats lead back
    # to the light source recessed at the far end of this bore.
    put(collar(n),T(13.,0,0)@SIDE,GRAPHITE)
    ring(13.247,.934,.049,.958,skin)
    ring(13.282,.901,.031,.912,IRON)
    ring(13.209,.756,.039,.934,COPPER)
    ring(13.151,.714,.043,.903,INSET)
    ring(13.076,.671,.061,.936,CHROME)
    ring(12.881,.667,.317,.881,INSET)
    ring(12.89,.587,.041,.961,ARMED)
    ring(12.719,.656,.077,.82,RUST)
    ring(12.684,.57,.047,.963,NEEDLE)
    ring(12.211,.97,.149,.872,skin)
    ring(11.727,.941,.131,.847,GRAPHITE)
    for count,x,r,l,h,w,coat in [(12,12.41,.96,.671,.131,.276,enamel),
                                  (9,11.31,.91,1.06,.231,.341,skin),
                                  (9,10.07,.851,1.61,.12,.167,OIL),
                                  (9,7.83,.849,2.217,.161,.173,skin)]:
        put(cube(.039,1) if high else cube(0),
            (X((i+.5)*tau/count)@T(x,r,0.)@S(l,h,w) for i in range(count)),coat)
    if not high:return
    def rotor(count,offset=0):
        return v([X((i+offset)*tau/count) for i in range(count)])
    lug=rotor(24,.5)
    put(drum(6,0),lug@T(13.282,.956,0.)@SIDE@S(.023,.061,.023),STEEL)
    put(drum(6,0),lug@T(13.317,.956,0.)@SIDE@S(.011,.013,.011),INSET)
    put(cube(.013,1),lug@T(13.031,.724,0.)@S(.27,.071,.089),TIN)
    put(cube(0),rotor(64)@T(13.308,.857,0.)@S(.013,.051,.011),INSET)
    put(cube(0),rotor(12)@T(13.314,.854,0.)@S(.011,.054,.013),NEEDLE)
    put(cube(0),rotor(36)@T(12.913,.596,.0)@S(.317,.071,.027),IRON)
    put(wheel(.953,56),(T(12.513+.07*i,0,0)@SIDE@S(.63,.021,.63) for i in range(6)),STEEL)
    # Replaceable longitudinal pads and fasteners above the jacket.
    for count,x,r,dx in [(12,12.41,1.034,.215),(9,11.31,1.039,.411),(9,7.83,.947,.871)]:
        rotor0=rotor(count,.5)
        for side in (-1,1):
            put(drum(6,0),rotor0@T(x+side*dx,r,0.)@S(.041,.034,.041),GRAPHITE)
            put(drum(6,0),rotor0@T(x+side*dx,r+.017,0.)@S(.026,.031,.026),STEEL)
        put(cube(.03,1),rotor0@T(x,r,0.)@S(1.47*dx,.017,.087),INSET)
        put(cube(0),rotor0@T(x,r+.011,0.)@S(.73*dx,.014,.031),COPPER)
    for a in range(5):
        ring(10.49+.16*a,.928,.053,.91,IRON)
    for a in (5.741,6.07,8.941,9.231):
        ring(a,.981,.077,.877,GRAPHITE)
    # Two runs of coolant line emerge from the shoulder and turn under
    # the shoes. Their slopes follow the carriage as the artillery bows.
    for side in (-1,1):
        for j in range(3):
            u=np.linspace(0,1,39)
            h=.471+.611*np.sin(pi*u)**.45+.096*j
            z=side*(1.17-.451*u+.071*np.sin(9.*u)+.061*j)
            conduit=np.stack((3.41+7.61*u,h,z),axis=-1)
            put(ribbon(conduit,.044 if j else .069,8),I,[OIL,STEEL,COPPER][j])
            splits=conduit[2:-2:6]
            put(drum(9,0),series(splits)@SIDE@S(.088,.09,.088),STEEL if j==0 else GRAPHITE)
        m=T(8.13,.0,1.13*side)
        put(cube(.061,1),m@S(4.961,.39,.174),OIL)
        put(cube(.061,1),m@T(z=.071*side)@S(4.461,.19,.071),WINE)
        put(cube(0),m@T(z=.113*side)@S(4.346,.041,.03),NEEDLE)
        put(cube(0),(m@T(-2.141+i*.201,.0,.13*side)@Z(-.41)@S(.041,.391,.041) for i in range(22)),skin)
        put(cube(.043,1),(T(1.21+.46*i,1.,1.227*side)@X(-.41*side)@S(.39,.66,.28) for i in range(9)),skin)
        put(cube(0),(T(1.21+.46*i,1.13,1.361*side)@X(-.41*side)@S(.19,.331,.077) for i in range(9)),OIL)
    put(cube(.041,1),T(3.21,1.467,.0)@S(2.91,.413,.973),skin)
    put(cube(.041,1),T(4.716,1.481,.0)@S(.171,.343,.839),OIL)
    put(cube(0),T(4.817,1.487,0.)@S(.061,.069,.613),ARMED)
    put(cube(0),(T(2.+i*.133,1.71,0.)@Z(.39)@S(.064,.091,.771) for i in range(17)),GRAPHITE)


def far_horizon(s,grain):
    """Distant buttresses, observation lanterns and suspended aqueducts."""
    rng=np.random.default_rng(4118)
    for side in (-1,1):
        for i in range(12):
            x=side*(39.+i*26.+rng.uniform(-4.,4.))
            z=rng.uniform(-244.,-172.)
            height=(.057+.269*abs(x/289.))*rng.uniform(.73,1.297)*-z
            if grain:
                z-=41.
                height*=1.33
            w=rng.uniform(3.71,8.317)
            height*=.66+.421*abs(sin(i*1.771+side*2.013))
            root=T(x,.0,z)@Y(rng.uniform(-.731,.731))@Z(rng.uniform(-.07,.07) if not grain else 0.)
            s.add(lathe([(1.57,.0),(.93,.43),(.86,.73),(.73,.741),(.63,.91),(.57,.991),(.39,1.),
                         (.31,.677)],11,3,.117),root@S(w,height,w),GRAPHITE)
            for j in range(4):
                s.add(drum(11,0),root@T(y=height*(.73+.061*j))@S(w*(.966-j*.067),.917,w*(.966-j*.067)),STEEL)
                s.add(drum(11,0),root@T(y=height*(.73+.061*j)+.671)@S(w*(.89-j*.064),.391,w*(.89-j*.064)),EMBER if grain or i%3==2 else ASH)
            m=root@v([Y(a*tau/7.) for a in range(7)])
            s.add(cube(.014,1),m@T(x=w*.89,y=height*.479)@Z(.13)@S(1.29,height*.94,1.331),TIN)
            s.add(drum(7,0),m@T(x=w*.43,y=height*1.)@S(.217,height*.167,.217),STEEL)
            levels=np.arange(13)
            levelsM=m[:,None]@series(np.stack((w*(.933-.0091*levels),(.291+.033*levels)*height,0.*levels),axis=-1))
            s.add(cube(0),levelsM.reshape(-1,4,4)@S(.911,.271,.716*w),OIL)
            s.add(cube(0),levelsM.reshape(-1,4,4)[::(i%3)+2]@T(x=.531)@S(.331,.227,.33*w),LIT if grain else CINDER)
            if i%3==1:
                s.add(wheel(.819,17),root@T(y=height*.837)@X(pi*.5)@S(w*1.39,1.663,w*1.39),TIN)
                s.add(wheel(.971,23),root@T(y=height*.837)@X(pi*.5)@S(w*1.417,.63,w*1.417),LIT)
            s.add(drum(8,0),root@T(y=height)@S(.327,height*.49,.327),OIL)
            s.add(ball(7,4),root@T(y=height*1.247)@S(.319),EMBER if grain else CINDER)
        # Repeated supports are revealed through the dust and parallax.
        spans=np.linspace(.0,1.,15)
        u=side*(27.+202.*spans)
        y=5.71+31.71*spans**.83
        z=-171.+127.*spans-31.*np.cos(2.731*spans)
        tops=np.column_stack([u,y,z])
        s.add(drum(11,0),bar(tops-v([.0,.571,.0]),tops*v([1.,0.,1.]),1.213),IRON)
        s.add(cube(0),bar(tops[1:],tops[:-1],1.713,1.497),GRAPHITE)
        j=np.arange(12*14)
        cells=tops[j//12]+(tops[1:]-tops[:-1])[j//12]*((j%12)/12.)[:,None]
        upper=cells+v([.0,1.214,.0])
        lower=cells-v([.0,1.714,.0])
        s.add(cube(0),bar(upper[:-1:2],lower[1::2],.239,.239),TIN)
        s.add(cube(0),bar(upper[2::2],lower[1:-1:2],.239,.239),TIN)
        s.add(drum(7,0),bar(lower[1:],lower[:-1],.314),GRAPHITE)
        lift=v([0.,.717,0.])
        s.add(drum(7,0),bar(tops[1:]+lift,tops[:-1]+lift,.171),LIT if grain else ASH)
