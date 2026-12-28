"""Silhouette, suspension and asymmetric armour of the two facing convoys.

The upper, lower and curved runs use the same path for the treads. The
wheels have enough clearance for the independently modelled track shoes.
Near and distant rows share their principal engineering silhouettes.
"""
from math import pi,tau,cos,sin
import numpy as np
from monument.geometry import mat,drum,ball,lathe,wheel,cube,ribbon,solid,surface
from monument.space import I,T,S,X,Y,Z,v
from field_materials import GRAPHITE,STEEL,OIL,COPPER,BRASS,ARMED
from field_fittings import gang,SIDE,AHEAD,INSET,GLASS,IRON,TIN,WINE,RUST,LIT,NEEDLE

OCHRE=mat('ae9572',.43,.414,0.,.71,451)
TEAL=mat('3a535e',.687,.387,0.,.873,451)
SCARLET=mat('a84424',.441,.441,0.,.67,451)
COKE=mat('27272c',.657,.606,0.,.941,451)

def lift(stations,n=64,exp=.413):
    """Continuous bands lofted through asymmetric sections. Stepped
    stations produce a rolled seat and a dark lip below each casting."""
    y,fore,aft,b,cx=v(stations).T
    angle=np.arange(n)*tau/n
    def rounded(a):return np.sign(a)*np.abs(a)**exp
    x=.5*(fore-aft)[:,None]+.5*(fore+aft)[:,None]*rounded(np.cos(angle))[None,:]
    z=cx[:,None]-b[:,None]*rounded(np.sin(angle))[None,:]
    return surface(x,y[:,None],z,closed=True)

def tracks(draw,hero,paint):
    length=7.12
    radius=.777
    ax=.744
    # Return the transform tangent to each position along a closed loop.
    def shoe(t):
        span=2.*length+tau*radius
        d=t*span
        if d<length: return T(d-length*.5,ax-radius,.0)
        d-=length
        if d<pi*radius:
            a=d/radius
            return T(length*.5,ax,0.)@Z(a)@T(y=-radius)
        d-=pi*radius
        if d<length:return T(length*.5-d,ax+radius,.0)@Z(pi)
        a=(d-length)/radius
        return T(-length*.5,ax,0.)@Z(pi+a)@T(y=-radius)
    count=72 if hero else 46
    centres=v([T(z=side*3.017)@shoe(i/count) for side in (-1,1) for i in range(count)])
    link=(length*2+tau*radius)/count
    draw(cube(.021,1) if hero else cube(0),centres@S(.937*link,.137,1.71),COKE)
    if hero:
        draw(cube(0),centres@T(y=-.087)@S(.381*link,.057,1.717),IRON)
        for k in (-1,1):
            draw(cube(0),centres@T(y=-.1,z=k*.39)@Y(.173*k)@S(.041,.061,.79),RUST)
            draw(drum(7,0),centres@T(x=link*.5,z=k*.811)@AHEAD@S(.053,.21,.053),STEEL)
    # Six recessed road wheels. The unbroken outer tread and guards
    # hide the top run at normal street height.
    n=27 if hero else 13
    for side in (-1,1):
        m=v([T(-length*.5+i*length/5.,ax,side*3.017) for i in range(6)])
        draw(drum(n,0),m@AHEAD@S(.694,1.487,.694),OIL)
        for z,r,h,colour in [(.71,.591,.161,IRON),(.79,.487,.111,COKE),
                             (.83,.397,.096,paint),(.884,.171,.143,STEEL)]:
            draw(drum(n if r>.19 else 9,0),m@T(z=z*side)@AHEAD@S(r,h,r),colour)
        if hero:
            bolts=[q@Z(tau*j/9.)@T(.314,.0,.903*side)@AHEAD@S(.039,.071,.039)
                   for q in m for j in range(9)]
            draw(drum(6,0),bolts,INSET)
            draw(wheel(.904,n),m@T(z=.843*side)@AHEAD@S(.571,.071,.571),TIN)

def cuirass(draw,hero,paint,accent):
    # A heavily sloped, two-layer outer plate. A small gap follows the
    # curved underside, revealing the bogies in the raking sun.
    flank=[(-4.571,1.441),(-4.183,2.411),(-3.431,2.946),(-1.741,3.073),
           (2.751,2.917),(3.643,2.661),(4.517,2.066),(4.631,1.373),
           (3.763,1.074),(2.941,1.079),(2.723,1.467),(-2.919,1.467),
           (-3.119,1.211),(-4.071,1.171)]
    for k in (-1,1):
        m=T(z=3.97*k)
        draw(solid(flank,.179),m,IRON)
        for i in range(7):
            x=-3.471+i*1.117
            r=T(x,1.947-.077*abs(i-3),4.121*k)@X(-.137*k)
            tile=[(-.523,-.333),(-.49,.409),(-.36,.74),(.459,.68),(.536,.497),
                  (.523,-.391),(.317,-.531),(-.387,-.49)]
            draw(solid(tile,.217),r,paint if i%4!=3 else TIN if paint==OCHRE else TEAL)
            if hero:
                draw(cube(.023,1),r@T(0.,-.19,.119*k)@S(.873,.197,.067),GRAPHITE)
                for j in (-1,1):
                    draw(cube(0),r@T(.224*j,-.193,.154*k)@S(.369,.057,.037),INSET)
                    draw(drum(6,0),r@T(.367*j,.41,.109*k)@AHEAD@S(.059,.073,.059),STEEL)
                draw(cube(0),r@T(-.061,.533,.134*k)@S(.674,.063,.071),accent if i%3 else OIL)
                draw(cube(0),r@T(-.031,.137,.116*k)@S(.641,.033,.031),COKE)
        # Three heavy segments on each flank are picked out in profile
        # through parallax. Their centre gap catches the applied dust.
        path=v([(4.62,1.73,3.87*k),(4.33,2.191,3.86*k),(3.41,2.74,3.81*k),
                (2.41,2.91,3.77*k),(-1.871,3.013,3.73*k),(-3.81,2.833,3.76*k),(-4.39,2.191,3.83*k)])
        draw(ribbon(path,.139,9),I,paint)
        draw(ribbon(path+[0.,-.093,k*.127],.047,7),I,BRASS if hero else IRON)
        if hero:
            for j in range(3):
                x=-3.+2.41*j
                draw(cube(.041,1),T(x,2.891,3.41*k)@X(-.11*k)@S(2.27,.179,1.091),paint)
                draw(cube(.031,1),T(x,2.993,3.481*k)@S(1.813,.071,.709),GRAPHITE)
                draw(cube(0),(T(x-.831+.137*i,3.043,3.48*k)@Z(-.171)@S(.073,.071,.631) for i in range(13)),IRON)

def prow(draw,hero,paint,accent):
    # Folded metal over the track fronts. The material changes at joins
    # are physical returns, visible from the forward-facing camera.
    for k in (-1,1):
        design=[(2.643,2.171),(3.991,2.301),(4.539,1.977),(4.517,1.43),
                (4.883,1.261),(4.983,1.79),(4.81,2.217),(3.64,2.913),(2.793,3.073)]
        draw(solid(design,1.67),T(z=k*3.011),paint)
        base=T(4.883,1.881,3.067*k)@Z(.071)
        draw(cube(.071,1),base@S(.327,.491,1.217),GRAPHITE)
        draw(cube(.061,1),base@T(x=.14)@S(.103,.331,1.119),INSET)
        draw(cube(.017,1),base@T(x=.197,y=.061)@S(.039,.047,.741),ARMED)
        draw(cube(.017,1),base@T(x=.197,y=-.041)@S(.039,.041,.641),ARMED)
        if hero:
            draw(drum(12,0),(base@T(.203,-.03,k*.42+j*.063)@SIDE@S(.053,.044,.053)
                              for j in (-1.,1.)),LIT)
            for sign in (-1,1):
                draw(drum(7,0),base@T(.176,.173,sign*.537)@SIDE@S(.031,.091,.031),STEEL)
        jaw=solid([(2.17,2.931),(3.19,3.357),(4.491,2.421),(4.471,2.213),
                   (3.537,2.326),(2.633,2.479)],1.017)
        draw(jaw,T(z=k*1.881),paint)
        brace=T(3.92,2.871,1.713*k)@Z(-.63)
        draw(cube(.047,1),brace@S(1.241,.157,.967),OIL)
        draw(cube(0),(brace@T(-.479+i*.171,.099,.0)@S(.091,.11,.843) for i in range(7)),TIN)
        if hero:
            for j in range(2):
                draw(ribbon(v([(2.19,3.17,2.337*k),(2.713,3.43,2.373*k),
                      (3.391,3.21,2.4*k),(3.741,2.91,2.49*k),(3.881,2.711,2.767*k)])
                      +[.0,.141*j,.171*j*k],.053,9),I,COPPER if j else INSET)
            draw(cube(0),(T(3.34+.121*j,3.041-.067*j,3.171*k)@Z(-.517)@S(.076,.147,.81)
                          for j in range(9)),IRON)
    lip=T(4.571,1.413,.0)@Z(.289)
    draw(cube(.043,1),lip@S(.387,1.217,4.27),COKE)
    draw(cube(.017,1),(lip@T(.231,.0,i*.179)@S(.161,1.01,.087) for i in range(-11,12)),IRON)
    for y in (-.543,.537):
        draw(cube(.029,1),lip@T(.31,y,.0)@S(.179,.177,4.251),paint)
    mantle=T(4.031,2.394,.0)@Z(-.664)
    draw(cube(.057,1),mantle@S(1.733,.341,2.687),paint)
    draw(cube(.063,1),mantle@T(.191,.17,.0)@S(.437,.19,2.337),GRAPHITE)
    draw(cube(.057,1),mantle@T(.163,.237,.0)@S(.19,.109,2.137),GLASS)
    draw(cube(0),mantle@T(.121,.3,.0)@S(.04,.03,1.673),NEEDLE)
    if hero:
        for i in (-1,1):
            draw(wheel(.61,21),T(5.031,1.19,i*1.571)@AHEAD@S(.193,.161,.193),TIN)
            draw(drum(11,0),T(4.873,1.27,i*1.571)@S(.137,.311,.137),RUST)
            draw(cube(.031,1),mantle@T(-.347,.157,.949*i)@S(.317,.131,.171),accent)
        draw(drum(6,0),(mantle@T(.714,.191,i*.231)@S(.047,.063,.047) for i in range(-5,6)),STEEL)

def trunnion(s,rows,team,hero):
    n=52 if hero else 23
    paint=OCHRE if team==1 else TEAL
    accent=SCARLET if team==1 else COPPER
    def draw(part,m,surf): gang(s,rows,part,m,surf)
    tracks(draw,hero,paint)
    # Hollowed keel and a chamfered shed roof with its own narrow return.
    draw(lift([(.301,.1,.1,.1,.0),(.361,3.817,3.741,1.719,.0),
               (.781,4.531,4.11,2.319,.0),(1.691,4.619,4.467,2.411,.0),
               (2.109,4.313,4.419,2.693,.0),(2.391,4.251,3.931,3.381,.0),
               (2.493,.1,.1,.1,.0)],n),I,IRON)
    draw(lift([(1.771,.1,.1,.1,.0),(1.797,4.397,4.467,3.417,.0),
               (2.181,4.623,4.373,3.893,.0),(2.561,3.917,4.217,3.891,.0),
               (2.951,3.361,4.141,3.631,.0),(3.03,3.011,3.713,3.571,.0),
               (3.077,.041,.041,.041,.0)],n),I,paint)
    cuirass(draw,hero,paint,accent)
    prow(draw,hero,paint,accent)
    draw(lathe([(.0,2.94),(2.897,2.94),(2.973,3.131),(2.931,3.191),
                (2.713,3.27),(2.691,3.51),(2.317,3.673),(.0,3.673)],n),I,COKE)
    for r,y,h,finish in [(2.883,3.239,.041,BRASS),(2.751,3.41,.117,accent),
                          (2.737,3.513,.037,IRON)]:
        draw(drum(n,0),T(y=y)@S(r,h,r),finish)
    for k in (-1,1):
        z=k*2.091
        wing=solid([(-3.471,3.133),(-3.717,3.944),(-2.941,4.53),(-1.17,5.719),
                    (-.73,6.17),(.391,6.211),(1.119,5.741),(2.571,3.947),
                    (2.217,3.471),(.217,3.241)],1.061)
        draw(wing,T(z=z),paint)
        mount=T(.0,5.07,k*2.717)@AHEAD
        for r,depth,thick,kind in [(1.171,-.061,.261,IRON),(1.017,.086,.173,COKE),
                    (.83,.169,.103,accent),(.737,.226,.083,GRAPHITE),
                    (.531,.289,.077,STEEL),(.441,.333,.039,INSET),(.19,.37,.11,GLASS)]:
            draw(drum(n,0),mount@T(y=depth*k)@S(r,thick,r),kind)
        draw(wheel(.87,n),mount@T(y=.396*k)@S(.251,.031,.251),NEEDLE)
        draw(cube(.041,1),T(-2.813,3.941,z)@Z(.211)@S(1.741,.867,1.374),IRON)
        if hero:
            grips=v([T(.0,5.07,k*2.857)@Z(tau*j/32.) for j in range(32)])
            draw(cube(0),grips@T(x=1.074)@S(.229,.091,.169),COKE)
            draw(drum(7,0),grips[::2]@T(x=.767,z=.091*k)@AHEAD@S(.037,.133,.037),TIN)
            for j in range(3):
                pts=[(-2.61,4.491,z),(-1.971,4.482,z+.717*k),
                     (-1.617,3.731,z+.977*k),(-.641,3.717,z+.989*k),(.0,4.21,z+.83*k)]
                draw(ribbon(v(pts)+[.11*j,-.129*j,.041*j*k],.073,9),I,COPPER if j==1 else OIL)
            for j in (-1,1):
                x=-2.77+j*.421
                draw(drum(11,0),T(x,4.417,z)@S(.167,.37,.167),OIL)
                draw(drum(9,0),T(x,5.667,z)@S(.026,2.549,.026),GRAPHITE)
                draw(ball(9,5),T(x,6.947,z)@S(.051),NEEDLE)
