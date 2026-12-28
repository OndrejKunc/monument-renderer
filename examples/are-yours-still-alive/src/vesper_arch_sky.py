"""The high city. One survey is shared between the boulevard and its aerials.

Tower elevations are given as fractions of the lease radius and building
height. Street bridges are in metres. Only the inhabited panes use the
window shader. Crowns, structural ribs and lanterns are solid throughout.
"""
from functools import lru_cache
from math import atan2, cos, hypot, pi, sin, tau

import numpy as np
from monument.geometry import ball, drum, lathe, mat, rim, solid, surface, wheel
from monument.space import T, S, X, Y, Z, v
from vesper_arch import (
    ASHLAR, BEAD, BLACK, BRASS, BRONZE, DRESSED, EMBERS, GLASS,
    RUBY, SLATE, TRAVERTINE, VERDIGRIS, Stonework, archway, install, loft,
    points, post, rod, windows,
)

# (Number of structural flutes, radial shift at the peak, height and radius)
ELEVATIONS=(
    (6,.41,((0.,.951),(.169,.829),(.29,.807),(.67,.76),(.712,.73),
             (.733,.593),(.811,.57),(.889,.481),(.934,.279),(.999,.053))),
    (4,-.17,((0.,.917),(.217,.879),(.32,.731),(.61,.71),(.687,.687),
             (.716,.677),(.82,.61),(.859,.429),(.9,.417),(.956,.36),(.98,.124),(.999,.091))),
    (8,.013,((0.,.931),(.133,.793),(.37,.663),(.65,.631),(.679,.701),
             (.737,.877),(.779,.869),(.83,.691),(.884,.67),(.951,.343),(.999,.094))),
    (5,.59,((0.,.967),(.23,.791),(.49,.759),(.671,.731),(.727,.71),
             (.791,.641),(.841,.532),(.917,.341),(.977,.109),(.999,.056))),
    (6,-.031,((0.,.919),(.169,.834),(.34,.787),(.47,.697),(.57,.693),
              (.63,.749),(.779,.717),(.861,.693),(.939,.454),(.989,.11),(.999,.079))),
)

def bend(model,y):
    # The pair of civic spires lean away from the aperture as they rise.
    return ELEVATIONS[model][1]*y**3

def flares(model,a):
    n=ELEVATIONS[model][0]
    if model==1:
        return np.minimum(1.151,.857/np.maximum(np.abs(np.sin(a+pi*.25)),np.abs(np.cos(a+pi*.25))))
    return (1.+.053*np.cos(a*n))*(1.+(.119 if model in (0,3) else .0)*np.cos(2.*a))

@lru_cache(None)
def housing(model,lod):
    n,_,elevation=ELEVATIONS[model]
    y,r=v(elevation).T[:,:,None]
    count=(2,4,8)[lod]*n
    if lod==2:
        y,r=y[:7],r[:7]
    elif not lod:
        y,r=y[::2],r[::2]
        if y[-1,0]<.99:
            y=np.vstack([y,[.999]])
            r=np.vstack([r,[.046]])
    a=np.linspace(0.,tau,count+1)[None,:]
    radius=r*flares(model,a)
    # Storeys stay horizontal across the staggered setbacks.
    uv=np.stack(np.broadcast_arrays(a/tau,y),-1)
    return surface(bend(model,y)+np.cos(a)*radius,y,-np.sin(a)*radius,uv=uv)

def lantern(kit,model,y,r,dy,paint,highlight=False):
    """Projecting inspection deck above the occupied storeys."""
    n=ELEVATIONS[model][0]
    ang=np.linspace(0.,tau,4*n+1)[:,None]
    t=v([-.71,-.34,.0,.34,.39,-.49])*dy
    rad=r*flares(model,ang)*v([.967,1.091,1.139,1.109,.961,.93])
    mesh=points(bend(model,y)+np.cos(ang)*rad,y+t,-np.sin(ang)*rad)
    kit.add(loft(mesh,[.497,.66,.97,.99,.69,.4],False),paint)
    if highlight:
        streak=mesh[:,[1,2,3],:].copy()
        streak[:,:,1]=y+v([-.131,-.016,.031])*dy
        streak[:,:,0]+=np.cos(ang)*.017
        streak[:,:,2]-=np.sin(ang)*.017
        kit.add(loft(streak,.937,False),EMBERS)

HONEY=mat('ffaf61',.31,.257,.541,.046,353)
COOL=mat('8fcde7',.31,.209,.231,.033,353)

def observatory(kit,pose):
    """The west stair tower houses the transit observatory.
    A meridian, pivots and broad brass bearings straddle its rising dome."""
    for r,y,h,finish in [
            (.797,.091,.173,SLATE),(.866,.19,.037,BRONZE),(.877,.207,.013,BRASS),
            (.773,.317,.231,BLACK),(.704,.457,.159,VERDIGRIS),(.779,.479,.03,BRASS),
            (.887,.57,.047,BRONZE),(.887,.609,.013,BEAD),(.823,.613,.061,SLATE)]:
        kit.add(drum(41,0),finish,pose@T(y=y)@S(r,h,r))
    # Slim, widely spaced inspection rail above each viewing slit.
    for y,r in ((.233,.851),(.321,.816),(.411,.831),(.529,.901),(.603,.914)):
        kit.add(rim(.009,48,5),BRASS,pose@T(y=y)@S(r))
    for j in range(36):
        m=pose@Y(tau*j/36)
        kit.add(post([(.217,.031,.067),(.391,.027,.063),(.579,.061,.14)]),BRONZE,m@T(z=.771))
        if j%3:
            for dx in (.043,.091):
                kit.add(post([(.249,.017,.041),(.381,.019,.036),(.414,.009,.019)]),
                        HONEY if j%7 else GLASS,m@T(dx,.0,.751))
            kit.add(post([(.247,.006,.007),(.419,.006,.007)]),BEAD,m@T(.069,.0,.797))
        kit.add(post([(.29,.011,.014),(.473,.01,.017),(.57,.011,.041)]),
                BRASS,m@T(z=.851))
    # Ribbed copper dome, weathered terracing and an open oculus.
    shell=lathe([(.711,.561),(.73,.649),(.676,.791),(.571,.917),
                 (.416,1.017),(.291,1.069),(.151,1.091)],63,9,.051,True)
    kit.add(shell,VERDIGRIS,pose)
    for j in range(18):
        arm=pose@Y(j*tau/18)
        path=[(.0,.591,.773),(.0,.671,.737),(.0,.814,.671),
              (.0,.941,.547),(.0,1.047,.397),(.0,1.103,.174)]
        kit.add(rod(path,.047,.061),BRONZE,arm)
        kit.add(rod(path,.017,.017),BEAD,arm@T(x=.017,z=.031))
        kit.add(rod(path,.011,.017),BRASS,arm@T(z=.029))
    for level,radius in [(.61,.837),(.651,.777),(1.091,.267),(1.119,.231)]:
        kit.add(rim(.037,49,6),BRASS,pose@T(y=level)@S(radius))
    for k in (-1,1):
        m=pose@Y(pi*.5*k)
        left=post([(.231,.11,.217,.79),(.647,.079,.161,.883),
                   (.931,.107,.079,.939),(1.141,.121,.113,.944)])
        kit.add(left,BRONZE,m)
        kit.add(post([(.137,.043,.073,.827),(.641,.031,.041,1.039),
                      (1.087,.049,.043,1.023)]),VERDIGRIS,m)
        for radius,z in ((.154,1.113),(.104,1.149),(.071,1.169)):
            kit.add(rim(.069,29,5),BRASS,m@T(0.,1.074,z)@X(pi*.5)@S(radius))
        for i in range(11):
            fix=m@T(y=1.074)@Z(i*tau/11.)@T(.0,.151,1.124)
            kit.add(drum(6,0),BEAD,fix@X(pi*.5)@S(.013,.029,.013))
        kit.add(drum(16,0),BRASS,m@T(0.,1.074,.943)@X(pi*.5)@S(.181,.291,.181))
        kit.add(drum(16,0),BLACK,m@T(0.,1.074,1.091)@X(pi*.5)@S(.123,.091,.123))
        kit.add(drum(9,0),BEAD,m@T(0.,1.074,1.143)@X(pi*.5)@S(.069,.039,.069))
    frame=pose@T(y=1.074)
    outer=frame@X(1.117)
    inner=frame@X(.496)
    transit=frame@Y(1.393)@X(-.913)
    kit.add(wheel(.944,83),VERDIGRIS,outer@S(1.,.089,1.))
    kit.add(wheel(.963,91),BRONZE,transit@S(.837,.061,.837))
    kit.add(rim(.013,91,5),BRASS,transit@T(y=-.029)@S(.83))
    for i in range(24):
        mx=transit@Y(i*tau/24.)
        kit.add(drum(6,0),BEAD,mx@T(y=-.031,z=.839)@X(pi*.5)@S(.011,.091,.011))
    for k in (-1,1):
        kit.add(rim(.017,81,5),BEAD,outer@T(y=k*.041)@S(.991))
        kit.add(rim(.013,81,5),BRASS,outer@T(y=k*.041)@S(.944))
    kit.add(wheel(.961,81),BRONZE,inner@S(.889,.071,.889))
    kit.add(rim(.013,81,5),BRASS,inner@T(y=.037)@S(.871))
    for j in range(48):
        m=outer@Y(j*tau/48)
        kit.add(drum(6,0),BRASS,m@T(z=.971)@X(pi*.5)@S(.013,.141,.013))
    # Forked sighting needle bolted to a bearing at the zenith.
    core=lathe([(.171,1.091),(.161,1.234),(.107,1.319),(.081,1.607),
                (.119,1.711),(.041,1.891),(.037,2.079),(.009,2.319)],19)
    kit.add(core,BRONZE,pose)
    kit.add(rim(.047,17,5),BRASS,pose@T(y=1.357)@S(.141))
    kit.add(ball(11,7),HONEY,pose@T(y=1.541)@S(.104,.149,.104))
    for j in range(9):
        kit.add(post([(1.28,.031,.014,.091),(1.541,.017,.031,.141),
                      (1.719,.041,.013,.087)]),BRONZE,pose@Y(j*tau/9.))
    for k in (-1,1):
        m=pose@Y(k*pi*.5)@T(z=.719)
        # Paired sextant sights on the meridian pivots.
        sight=lathe([(.119,.841),(.117,1.043),(.074,1.291),(.057,1.731),
                     (.083,1.871),(.061,1.911),(.047,1.96),(.019,2.227),(.004,2.641)],13)
        kit.add(sight,BLACK,m)
        for y,r in ((1.317,.081),(1.769,.079),(1.816,.099),(1.951,.079)):
            kit.add(rim(.111,13,5),BRASS,m@T(y=y)@S(r))
        for dx in (-.123,.123):
            vane=[(dx,1.034,.0),(dx*.961,1.331,.0),(dx*.713,1.719,.0),
                  (dx*.397,2.134,.0)]
            kit.add(rod(vane,.031,.043),BRONZE,m)

def steeple(kit,pose):
    """A shield of splayed blades, pinned at its centre to the east tower.
    The bell frames ascend in three unequal steps around a narrow light."""
    for y,r,h,paint in [(.061,.624,.091,SLATE),(.103,.641,.037,BRASS),
                        (.221,.539,.261,BLACK),(.273,.627,.019,BRONZE),
                        (.311,.683,.041,BRASS),(.331,.646,.069,SLATE)]:
        kit.add(drum(21,0),paint,pose@T(y=y)@S(r,h,r))
    for y,r in ((.093,.651),(.191,.579),(.219,.573),(.291,.671),(.349,.687)):
        kit.add(rim(.013,49,5),BRASS,pose@T(y=y)@S(r))
    for j in range(21):
        mx=pose@Y(j*tau/21)
        kit.add(post([(.11,.027,.041),(.199,.023,.039),(.311,.049,.091)]),
                BRONZE,mx@T(z=.539))
        for dx in (.049,.091):
            kit.add(post([(.131,.017,.041),(.221,.016,.029),(.251,.013,.019)]),
                    COOL if j%3 else GLASS,mx@T(dx,.0,.531))
    blade=post([(.311,.447,.441,.0),(.591,.351,.317,.0),(.991,.197,.191,.11),
                (1.411,.121,.101,.311),(1.741,.044,.061,.471),(2.31,.013,.019,.517)])
    kit.add(blade,BLACK,pose)
    for j in range(-2,3):
        q=abs(j)
        arris=[(.31,.28,.31-q*.061,.16),(.54,.19,.19,.217),(.91,.093,.076,.31),
               (1.63-.23*q,.054,.047,.341),(2.231-.41*q,.007,.011,.411)]
        for k in (-1,1):
            m=pose@Y(k*pi*.5)@T(j*.123,0.,0.)
            kit.add(post(arris),VERDIGRIS if j%2 else ASHLAR,m)
            for dx in (-.031,.031):
                stem=[(dx,.417,.397),(dx,.871,.391),(dx*.67,1.17,.411)]
                kit.add(rod(stem,.017,.061),BRASS,m)
            upper=[(.0,h,z+d) for h,w,d,z in arris]
            kit.add(rod(upper,.019,.029),BEAD if j%2 else BRASS,m)
    for h,r in ((.631,.417),(.671,.391),(.97,.371),(1.031,.367)):
        kit.add(rim(.039,23,5),BRONZE,pose@T(y=h,z=.137)@S(.529,.61,r))
    for k in (-1,1):
        m=pose@Y(.5*(1+k)*pi)
        arm=[(.0,.341,.51),(.0,.73,.341),(.0,1.117,.261),
             (.0,1.44,.253),(.0,1.761,.161)]
        kit.add(rod(arm,.096,.137),BRONZE,m)
        kit.add(rod(arm,.024,.021),BRASS,m@T(z=.071))

def crown(kit,model):
    """High clerestories and nested, burnished faces close the tower.
    A warm aperture opens between the ribs of the shaded cornice."""
    n,_,elevation=ELEVATIONS[model]
    y,r=v(elevation).T
    theta=(np.arange(6*n)[None,:]*tau/(6*n))
    def skin(heights,radii,finish,ripple=.0,occlusion=.87):
        t=v(heights)[:,None]
        # Faces recede between flutes. Narrow seams have their own normals.
        profile=v(radii)[:,None]*flares(model,theta)*(1.+ripple*np.cos(theta*n*2.))
        p=points(bend(model,t)+profile*np.cos(theta),t,-profile*np.sin(theta))
        kit.add(loft(p,np.asarray(occlusion).reshape(-1,1)),finish)
    y0=y[6]
    r0=r[6]
    skin([y0-.011,y0,y0+.017],[r0*.973,r0,r0*.87],BLACK)
    skin([y0+.011,y0+.093],[r0*.89,r0*.57],BRASS,.056)
    skin([y0+.019,y0+.043],[r0*.891,r0*.813],HONEY if model in (0,2,3) else COOL)
    # A bronze glazing grid crosses the narrow illuminated strip. Mount
    # every sill and transom outside the jambs to keep its edge visible.
    for off,radius in ((.017,.94),(.031,.88),(.044,.841)):
        skin([y0+off-.0013,y0+off+.0013],[radius*r0]*2,BLACK)
    for j in range(n*8):
        a=j*tau/(n*8)
        ang=a+v([-.031,.0,.031])
        t=y0+v([.016,.031,.046])[:,None]
        rad=r0*flares(model,ang)*v([.921,.897,.851])[:,None]*v([.981,1.103,.981])
        bar=points(bend(model,t)+rad*np.cos(ang),t,-rad*np.sin(ang))
        kit.add(loft(bar,[.61,.969,.61],False),BRONZE)
    levels=[y0+.046,y0+.054,y0+.063,*np.maximum(y0+.071,y[7:])]
    sizes=[r0*.819,r0*.99,r0*1.011,*r[7:]]
    skin(levels,sizes,VERDIGRIS,.097,[.37,.79,.991]+[.881]*(len(y)-7))
    lantern(kit,model,y0+.061,r0,.0073,BRASS)
    # Radial panels extend down to the underside of the deep bronze lip.
    for j in range(2*n):
        a=(j+.5)*pi/n
        t=np.array([y0-.031,y0+.039,y0+.071,*np.maximum(y0+.074,y[7:])])[:,None]
        u=np.array([r0*.977,r0*.91,r0*1.091,*r[7:]])[:,None]
        width=(.173 if j%2==0 else .13)*pi/n
        b=a+width*v([-1.,-.471,.471,1.])
        radial=u*flares(model,b)*v([.916,1.034,1.034,.916])
        mesh=points(bend(model,t)+radial*np.cos(b),t,-radial*np.sin(b))
        kit.add(loft(mesh,[.491,.971,.971,.491]),BRONZE if j%2 else BRASS)

def scallops(kit,model):
    """Recessed residential bands edged by a sloping metal sunshade.
    The trim breaks at the corner pilasters and never wraps a whole tower."""
    n,_,elevation=ELEVATIONS[model]
    y,r=v(elevation).T
    for level in (.261,.437,.561,.617,.683):
        if level>y[6]-.041:continue
        for j in range(n):
            t=np.linspace(j+.111,j+.889,6)[:,None]
            a=t*tau/n
            tip=level+.019*np.cos(t*tau)
            radius=np.interp(tip,y,r)*flares(model,a)
            rad=radius*v([.959,1.061,1.073,.941])
            shell=points(bend(model,tip)+rad*np.cos(a),
                         tip+v([-.017,-.009,.003,.004]),-rad*np.sin(a))
            kit.add(loft(shell,[.33,.717,.94,.691],False),SLATE if j%2 else BRONZE)

@lru_cache(None)
def high_drum(model):
    """Even a distant tower keeps a masonry cornice and two taller
    finials above its observation gallery. No luminous strips here."""
    kit=Stonework()
    n,_,elevation=ELEVATIONS[model]
    h,r=v(elevation).T
    tier=(.713,.801,.761,.727,.791)[model]
    radius=np.interp(tier,h,r)
    a=np.linspace(0.,tau,2*n+1)[:,None]
    d=radius*flares(model,a)*v([.916,1.119,1.161,1.094,.891])
    profile=points(bend(model,tier)+d*np.cos(a),
                   tier+v([-.031,-.017,.009,.014,.017]),-d*np.sin(a))
    kit.add(loft(profile,[.43,.671,.89,.911,.61],False),BRONZE)
    for angle in (.0,pi):
        y=np.array([tier-.063,tier,tier+.079,tier+.166])[:,None]
        r0=radius*flares(model,angle)*v([.873,1.097,1.117,1.191])[:,None]
        span=v([.137,.113,.087,.003])[:,None]
        x=r0+span*v([-.81,1.,-.81])
        z=span*v([-.771,.0,.771])
        face=points(bend(model,y)+cos(angle)*x,y,z)
        kit.add(loft(face,[.61,.91,.61],False),VERDIGRIS)
    return kit.assembly()

@lru_cache(None)
def cradle(model,lod):
    kit=Stonework()
    n,_,elevation=ELEVATIONS[model]
    y,r=v(elevation).T
    if lod==3:
        y,r=y[:7],r[:7]
    # Deep stone blades carry the bell of the tower and stand proud of
    # inhabited bays. The taper is strongest below the springing.
    cladding=TRAVERTINE if model in (0,3) else ASHLAR if model in (1,4) else VERDIGRIS
    for j in range(n):
        angle=j*tau/n
        c,s=cos(angle),sin(angle)
        radius=r*flares(model,angle)
        major=j%2==0
        reach=radius*(1.+(.247 if major else .151)*(1.13-.46*y))
        width=(.173 if major else .117)*radius*(1.+.16*np.cos(5.3*y+model))
        def blade(contour,heights=y,depth=reach,span=width):
            off,half=v(contour).T
            outward=depth[:,None]+span[:,None]*off
            across=span[:,None]*half
            return points(c*outward+s*across+bend(model,heights[:,None]),
                          heights[:,None],-s*outward+c*across)
        if lod==1:
            shell=blade([(-1.73,-.871),(.0,.0),(-1.73,.871)])
            kit.add(loft(shell,[.47,.997,.47],False),cladding if major else SLATE)
            if major:
                lip=blade([(-.27,-.19),(.113,.0),(-.27,.19)])
                kit.add(loft(lip[2:-1],[.61,.991,.61],False),BRASS)
            continue
        shell=blade([(-1.73,-1.331),(-.39,-1.001),(.0,-.41),
                     (.0,.41),(-.39,1.001),(-1.73,1.331)])
        kit.add(loft(shell,[.37,.79,1.,1.,.79,.37]),cladding if major else SLATE)
        spine=blade([(-.03,-.31),(.063,-.243),(.127,.0),(.063,.243),(-.03,.31)])
        kit.add(loft(spine,[.57,.79,.991,.79,.57]),BRONZE if major else BRASS)
        if major:
            # Splayed metal reeds in the fluting catch the last rim of sun.
            for k in (-1,1):
                line=blade([(-.37,.783*k),(-.231,.817*k),(-.341,.943*k)])
                kit.add(loft(line[1:-1],[.679,.99,.69],False),BRASS)
            if lod==3:continue
            # The crown opens into a split shade over the lantern.
            lean=(.13,.031,.74,.619,.13)[model]+.117*sin(angle)
            tip=np.array([.719,.81,.887,.937,.97,1.007])+lean*v([0,0,0,.011,.061,.137])
            base=np.interp(tip,y,radius)
            toward=base+v([.011,.091,.171,.241,.261,.191])+lean*v([.0,.0,.0,.081,.217,.113])
            span=v([.161,.153,.127,.097,.047,.003])
            bladelet=blade([(-1.81,-.83),(-.63,-1.),(.0,.0),(-.63,1.),(-1.81,.83)],
                           tip,toward,span)
            kit.add(loft(bladelet,[.49,.77,.971,.77,.49]),VERDIGRIS)
            line=blade([(-.37,-.31),(.061,-.221),(.114,.071),(-.37,.31)],tip,toward,span)
            kit.add(loft(line),BRASS)
        else:
            strip=blade([(.07,-.113),(.163,.0),(.07,.113)])
            kit.add(loft(strip[2:7],.97,False),EMBERS if model in (0,3,4) else BEAD)
        # Recessed uprights finish the glass bays behind the primary shafts.
        for fraction in (-.351,-.226,.226,.351):
            t=angle+fraction*tau/n
            rr=r*flares(model,t)
            arc=v([-.04,.0,.04])
            span=rr[:,None]*v([.969,1.071,.969])
            track=points(bend(model,y[:,None])+span*np.cos(t+arc),y[:,None],
                         -span*np.sin(t+arc))
            kit.add(loft(track[:-2],[.44,.93,.44],False),BRONZE)
    if lod==1 and model in (1,2,4):
        # The outlying districts have a single masonry parapet.
        i=6
        lantern(kit,model,y[i],r[i],.023,BRONZE)
    if lod>=2:
        for i in ((2,4) if model in (1,2,4) else (3,)):
            lantern(kit,model,y[i],r[i],.023,BRONZE,i==4 and model!=2)
            lantern(kit,model,y[i]-.019,np.interp(y[i]-.019,y,r),.003,BRASS)
        lantern(kit,model,y[6],r[6],.021,BRONZE,False)
        scallops(kit,model)
        if lod==3:
            # Compensate for the tall parent frame so the two instruments
            # retain the breadth of their bearings in all projections.
            mx=T(bend(model,y[6]),y[6],.0)
            if model==4:
                observatory(kit,mx@Y(.191)@S(1.,.137,1.))
            else:
                steeple(kit,mx@Y(-.641)@S(1.,.109,1.))
        else:
            crown(kit,model)
    return kit.assembly()

@lru_cache(None)
def span(rich):
    """One unit of length, anchored below its deck at both towers."""
    a=Stonework()
    x=np.linspace(-.5,.5,11 if rich else 6)[:,None]
    drop=1.169+47.*x*x
    deck=points(x,-drop*v([.0,.38,1.,1.,.38,.0]),v([-2.77,-2.61,-1.61,1.61,2.61,2.77]))
    a.add(loft(deck,[.89,.81,.63,.63,.81,.89]),SLATE)
    a.lintel(0.,.717,0.,1.001,1.891,4.873,VERDIGRIS)
    if rich:
        for k in (-1,1):
            a.lintel(.0,.931,k*2.489,.997,.341,.143,BRASS)
            a.lintel(.0,.816,k*2.491,.997,.091,.164,EMBERS)
    return a.assembly()

@lru_cache(None)
def armature():
    """The original civic solar aperture stands on two counterweights.
    Small radial castings on the retaining rings echo the street cartouches.
    """
    a=Stonework()
    # Split the masonry into forty radial sections with individual bolts.
    for j in range(40):
        m=Z(j*tau/40.)
        opening=.0245
        mould=[(0.,-2.67),(3.617,-2.67),(3.617,2.39),(3.139,2.871),(.491,2.871),(.0,2.371)]
        block=archway(29.33,29.33,.0,mould,6,-2*opening,2*opening,.0,[.61,.71,.83,.97,.97,.67])
        a.add(block,DRESSED if j%5==0 else ASHLAR,m)
        boss=solid([(-.067,-2.14),(-.774,-.141),(-.49,.691),(.0,1.84),
                    (.49,.691),(.774,-.141)],.69)
        a.add(boss,BRONZE,m@T(y=31.093,z=3.01))
        if j%2==0:
            a.add(drum(7,0),BEAD,m@T(y=31.03,z=3.44)@S(.143,1.531,.141))
        if j%5==0:
            a.add(post([(26.391,.261,1.31),(29.319,.931,3.271),
                        (34.341,1.171,3.611),(36.317,.241,1.631)]),BRONZE,m)
    for radius,w,depth,bias,finish in [
            (27.79,.144,.231,3.4,EMBERS),(28.117,.61,2.77,2.311,BRONZE),
            (28.741,.87,6.01,.0,VERDIGRIS),(29.263,.29,.71,2.731,BRASS),
            (33.191,.571,5.49,.0,BRONZE),(33.617,.347,.717,2.617,BEAD),
            (34.219,.221,1.661,-.377,BRONZE),(34.71,.211,1.861,.917,BLACK)]:
        prof=[(-w*.5,-depth*.5),(w*.5,-depth*.5),(w*.5,depth*.5),(-w*.5,depth*.5)]
        arc=archway(radius,radius,.0,prof,97,point=.0)
        a.add(arc,finish,T(z=bias))
        a.add(arc,finish,T(z=bias)@Z(pi))
    for k in (-1,1):
        pedestal=T(30.87*k)
        a.add(post([(-47.,11.37,14.61),(-37.,9.713,11.67),(-27.1,7.931,9.247),
                    (-14.311,6.31,7.371),(.0,5.37,4.231),(11.79,4.73,4.211),
                    (23.619,1.09,2.711)]),SLATE,pedestal)
        for dx in (-5.1,-.0,5.1):
            a.add(post([(-47.,2.31,4.379,-.7),(-33.71,1.61,3.17,.0),
                        (-15.,1.24,2.631,-2.91),(-3.71,.93,2.137,-4.41)]),
                  TRAVERTINE,T(30.87*k+dx,0.,10.))
        for y in (-37.,-31.71,-18.31):
            a.add(post([(y-.61,8.17,10.431),(y+.41,8.431,10.611)]),BRONZE,pedestal)
        # Cantilevered flight back into the raked government spires.
        a.add(rod([(k*22.4,-20.71,.0),(k*28.31,-8.,-10.),
                   (k*34.,.9,-28.),(k*41.,6.,-37.)],3.71,9.71),VERDIGRIS)
    return a.assembly()

def survey():
    """Generate the sites once, before selecting either camera's footprint.
    Every lit bay has the same address during the descent and departure.
    """
    rng=np.random.default_rng(9076)
    for j in range(34):
        for i in range(-19,20):
            if i==0 and j<10:continue
            x=i*56.+rng.uniform(-7.,7.)
            z=121.-53.*j+rng.uniform(-9.,9.)
            if (abs(x)<88. and abs(z+313)<133) or (abs(x)<32. and z>-399.):continue
            h=rng.uniform(39.,166.)*(1.+.27*rng.normal())
            if rng.random()<.18:h*=1.793
            if abs(x)<116. and -176.<z<157.:h*=.61
            if abs(x)<26.:h*=.481
            if j>11:h*=1.46
            h=np.clip(h,34.,456.)
            r=rng.uniform(12.3,23.7)
            yield (i,j),x,z,r,h,int(rng.integers(0,5)),None

def old_quarter(s):
    """The road continues behind the gate to the foot of the distant hills.
    The public steps and vaulted embankments become visible from above."""
    facing=mat('374058',.181,.719,0,.81,358)
    s.box((.0,-1.,-2049.25),(3200.,2.,1433.5),facing,0)
    # Freestanding arcades spaced along the outer ceremonial road.
    a=Stonework()
    a.add(post([(0.,4.71,4.311),(1.667,4.31,4.131),
                (4.71,3.717,3.69),(8.731,3.171,3.53)]),SLATE)
    a.add(post([(8.481,3.379,3.617),(9.113,3.891,4.173),
                (9.777,3.911,4.271)]),BRONZE)
    a.add(post([(9.727,3.77,3.911),(12.47,3.14,3.17),
                (17.97,1.971,1.819),(21.83,.613,.637)]),ASHLAR)
    a.add(post([(21.67,.731,.719),(24.11,.049,.107)]),BRASS)
    a.lintel(.0,9.117,.0,7.931,.211,8.631,BEAD)
    for k in (-1,1):
        a.lintel(k*3.969,3.79,.0,.241,7.37,.311,BRONZE)
    towers=[]
    for k in (-1,1):
        for j in range(34):
            x=k*(16.47+.019*(24*j))
            z=-309.-24*j
            h=.87+.47*(j%3==0)
            towers.append(T(x,.0,z)@S(1.,h,1.))
        # Broad steps and a low wall flank the processional lane.
        rise=Stonework()
        for y,w,paint in ((.377,17.,SLATE),(1.117,13.71,VERDIGRIS),
                           (1.773,11.771,ASHLAR),(2.117,9.441,TRAVERTINE)):
            rise.lintel(.0,y,.0,w,.91,851.,paint)
        rise.lintel(.0,3.31,.0,3.441,3.731,851.,SLATE)
        rise.lintel(.0,5.21,.0,3.917,.377,851.,BRONZE)
        rise.lintel(-k*1.717,4.7,.0,.171,.171,851.,BRASS)
        install(s,rise.assembly(),[T(k*24.317,.0,-704.)@Y(-.019*k)])
    install(s,a.assembly(),towers)
    # A distant silhouette closes the central gap without covering the
    # low shaft of sunlight between the two towers in the street view.
    ridges=[[],[]]
    rng=np.random.default_rng(4097)
    for j in range(5):
        for i in range(-9,10):
            x=23.91*i+rng.uniform(-7.,7.)
            z=-1341.-j*227.+rng.uniform(-79.,79.)
            r=rng.uniform(11.,27.)
            h=rng.uniform(36.,97.)*(1.+j*.413+abs(i)*.041)
            ridges[(i+j)%2].append(T(x,.0,z)@Y(i*1.67)@S(r,h,r))
    for j,rows in enumerate(ridges):
        s.add(housing(1+j,0),rows,windows(33,31,.31))

def skyline(s,full):
    if full:old_quarter(s)
    rng=np.random.default_rng(967)
    sites=list(survey())
    for i in range(219):
        sites.append((None,rng.uniform(-1251.,1251.),rng.uniform(-2267.,-1531.),
                      rng.uniform(14.,42.),rng.uniform(91.,791.),int(rng.integers(0,5)),None))
    # The civic pair stands back from the light well. Inhabited stair
    # towers form a second, lower silhouette above the street galleries.
    for k in (-1,1):
        turn=.0 if k>0 else pi
        sites.extend([(None,43.*k,-319.,25.,293.-19.*k,3,turn),
                      (None,33.*k,-249.,16.8,137.+k*8.,0,turn),
                      (None,101.*k,-181.,21.,217.,3,turn),
                      (None,137.*k,-283.,26.,188.,2,turn)])
        for j in range(7):
            h=(81.,116.,71.,128.,89.,61.,93.)[j]+rng.uniform(-17.,17.)
            r=rng.uniform(10.43,13.07)
            x=(17.41+r+.83*rng.random())*k
            sites.append((None,x,-221.+40.*j,r,h,(j+2*k)%5,turn+.191*j))
    groups={}
    district={}
    pins=[]
    lights=[]
    for site,x,z,r,h,model,turn in sites:
        ang=turn if turn is not None else rng.uniform(.0,pi)
        power=rng.uniform(.511,1.077)
        tip=rng.uniform(.033,.183)
        key=rng.uniform()
        if not full and site is not None and (z>8. or abs(x)>-z*.79+33. or
                    z< -1171. or (z< -751. and key<.391)):continue
        if not full and turn is None and site is None:continue
        if z< -408.:
            # Protect the shaft of low evening light above the old quarter.
            corridor=(abs(x)-r*.981)/(-z)
            if corridor<.026:continue
            h*=min(1.,.04+4.19*corridor)
        dist=hypot(x,z)
        lod=2 if turn is not None or dist<181. else 1 if dist<(611. if full else 374.) else 0
        if not full and z>0.:continue
        if not full and (turn is None or abs(x)>91.):lod=min(lod,1)
        if turn is not None and z>0:lod=3
        if site:district[site]=(x,z,h)
        mx=T(x,0,z)@Y(ang)
        transform=mx@S(r,h,r)
        n=ELEVATIONS[model][0]
        panes=windows(n*max(2,round(r*tau*.531/n)),round(h/3.11),power)
        groups.setdefault((model,lod),[]).append((transform,panes))
        # Close the raked cap with a finial, its navigation mark set in
        # the very top of the spar. Avoid repeated blinking over the whole city.
        if lod==3:continue
        pin=mx@T(bend(model,1.)*r,h,z=.0)
        rise=h*tip
        pins.append(pin@T(y=-.027*h)@S(r,rise+.027*h,r))
        if key>.73:
            lights.append(pin@T(y=rise)@S(.019*r,.314,.019*r))
    for (model,lod),rows in groups.items():
        transforms,finishes=zip(*rows)
        batch=v(transforms)
        s.add(housing(model,min(lod,2)),batch,v(finishes))
        if lod:install(s,cradle(model,lod),batch)
        else:install(s,high_drum(model),batch[1::3])
    needle=lathe([(.129,.0),(.061,.227),(.021,.34),(.006,1.),(.0,1.)],5)
    s.add(needle,pins,BRONZE)
    if lights:s.add(ball(5,3),lights,RUBY)
    install(s,armature(),[T(0.,47.,-279.3)])
    # Every deck reaches an occupied tower. Keep a clear well through
    # the civic aperture and avoid spanning the processional street.
    links=[[],[]]
    for (i,j),(x,z,h) in district.items():
        if j>21 or (abs(i)<2 and j<13):continue
        for other in ((i+1,j),(i,j+1)):
            if other not in district or abs(other[0])<2 or rng.random()>.51:continue
            x1,z1,h1=district[other]
            dx,dz=x1-x,z1-z
            reach=hypot(dx,dz)
            level=min(h,h1)*rng.uniform(.217,.61)
            rich=abs(x)<327. and z>-471.
            mx=T(x+dx*.5,level,z+dz*.5)@Y(-atan2(dz,dx))
            links[int(rich)].append(mx@S(reach,1.,1.))
    for rich,rows in enumerate(links):
        install(s,span(rich),rows)
