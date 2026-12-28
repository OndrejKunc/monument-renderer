"""Foundry. A line of orbital welding stations in the old city.

The turntable, arc, wrist gimbal, rotary pedestal, hydraulic strut and
ejecta use a single clock and the same contact path. Dimensions in metres.
The first station is modelled in +X from shoulder to torch. The second
station faces it across the conveyor, one full bay farther down the hall.
"""
from functools import lru_cache
from math import acos, atan2, cos, hypot, pi, sin, tau

import numpy as np
from monument.geometry import (
    Scene, Shape, cube, drum, join, lathe, mat, ribbon, rim, solid, surface, wheel,
)
from monument.space import I,T,S,X,Y,Z,v,unit,bar,smooth
from monument.particles import spray


# Paint, rolled steel, machined faces and rubber take different surface
# treatments. The controls and electrodes illuminate their own materials.
IRON=mat('475052',.811,.467,0,.81,481)
GUN=mat('232931',.631,.477,0,.71,481)
CARBON=mat('13161b',.319,.619,0,.93,481)
RUST=mat('76442e',.639,.629,0,.879,481)
BLUE=mat('3c5159',.289,.537,0,.71,482)
CLAY=mat('a34520',.173,.533,0,.757,482)
OCHRE=mat('d48832',.21,.479,0,.59,482)
IVORY=mat('b7ad94',.213,.467,0,.571,482)
STEEL=mat('a29f91',.863,.311,0,.741,483)
BRASS=mat('c69259',.831,.341,0,.691,483)
COPPER=mat('bf693b',.811,.367,0,.697,483)
NICKEL=mat('b8c2c3',.899,.197,0,.623,483)
TREAD=mat('18191f',.076,.483,0,.61,484)
BRAID=mat('525356',.61,.381,0,.91,484)
BEAD=mat('9e8976',.81,.351,0,.37,485)
TUNGSTEN=mat('fda25b',.09,.39,6.61,.17,486)
STRIP=mat('d4eaff',.19,.41,4.76,.11,486)
ARC=mat('bdeaff',.03,.319,23.1,.13,488)
BANDS=mat('c69548',.21,.51,0,.71,487)
INSIGNIA=mat('caba92',.13,.53,0,.57,489)
GLASS=mat('8fb7ca',.21,.397,1.617,.31,490)
FLOOR=mat('3f413f',.297,.641,0,.89,491)
HEAT=mat('a94616',.49,.417,2.1,.573,492)
INDICATOR=mat('66e1d3',.091,.331,2.419,.071,486)
DIODE=mat('fa5726',.131,.36,3.737,.17,486)
CERAMIC=mat('eed9b7',.033,.471,0.,.61,493)
JACKET=mat('d77541',.837,.329,0.,.51,494)
UP=X(pi*.5)

# The welding surface is the top of an annular joint on a clamped stator.
# Each station has its own moving volume. In the complete shot, no part
# of a robot extends more than 1.32 m along the line from its bay centre.
# The rotating platen and all six clamps stay within a radius of 1.34 m.
A,B=2.117,2.041
BASE,HEIGHT=3.186,1.583
BED,TIP,RACE=1.317,1.239,.846
PITCH=5.417
STATIONS=9

def direction(i):
    return -1 if i%2 else 1

def approach(t,i):
    # The rear machines are at different stages of the same operation.
    if i==0:return -.977+.627*t+.036*sin(2.89*t)
    if i==1:return .557-.437*t+.11*sin(1.71*t)
    return .763*sin(.836*t+2.013*i)

def clearance(t,i):
    if i%4==1:return .431*(1.-smooth(-.141,.713,t))
    if i%4==2:return .613*smooth(1.107,1.917,t)
    if i%4==3:return .371*(1.-smooth(.731,1.651,t))
    return 0.

def power(t,i):
    gap=clearance(t,i)
    on=1.-smooth(.0001,.004,gap)
    return on*(.961+.053*sin(83.41*t+1.93*i)+.093*sin(127.71*t-3.011*i)
               +.061*cos(36.731*t+i))

def contact(t,i):
    a=approach(t,i)
    return direction(i)*RACE*sin(a),BED,-PITCH*i+RACE*cos(a)

def rotary(t,i):
    return direction(i)*(-.781*t+.197*i) if i!=1 else -.917*t

@lru_cache(144)
def joints(t,i):
    # First slew in plan, then solve the shoulder and elbow in the
    # vertical plane through the nozzle. Stay on the elbow-up branch.
    path=approach(t,i)
    dx,dz=BASE+RACE*sin(path),RACE*cos(path)
    yaw=-atan2(dz,dx)
    y=BED+TIP-HEIGHT+clearance(t,i)
    run=hypot(dx,dz)
    length=hypot(run,y)
    assert abs(A-B)<length<A+B
    alpha=acos((length**2+A**2-B**2)/(2*A*length))+atan2(y,run)
    beta=atan2(y-A*sin(alpha),run-A*cos(alpha))
    return yaw,alpha,beta,run,y

def cubic(a,b,c,d,steps=17):
    q=np.linspace(0.,1.,steps)[:,None]
    return (1.-q)**3*v(a)+3.*q*(1.-q)**2*v(b)+3.*q*q*(1.-q)*v(c)+q**3*v(d)

def rounded_link(length,r0,r1,count):
    # The two trunnion bearings share external tangents.
    phi=acos((r0-r1)/length)
    left=np.linspace(phi,tau-phi,count)
    right=np.linspace(-phi,phi,count)
    return np.vstack([np.column_stack([r0*np.cos(left),r0*np.sin(left)]),
                      np.column_stack([length+r1*np.cos(right),r1*np.sin(right)])])

def casting(outline,depth,bevel,holes=()):
    """Cast through-holes, bevelled arrises and separate normals on each
    wall. Ambient cavity and edge wear are interpolated from the casting."""
    loops=[v(p) for p in (outline,*holes)]
    # Offset a polygon along the bisector of each corner, with a limited
    # mitre at re-entrant edges. Winding is corrected before triangulation.
    def inset(p,dist):
        q=np.roll(p,-1,axis=0)
        edge=unit(q-p)
        ortho=unit(np.column_stack([-edge[:,1],edge[:,0]]))
        normal=unit(ortho+np.roll(ortho,1,axis=0))
        side=1. if np.sum(p[:,0]*q[:,1]-p[:,1]*q[:,0])>0. else -1.
        return p+side*normal*dist/np.maximum(.393,(normal*ortho).sum(axis=1,keepdims=True))
    faces=[inset(q,bevel*(1 if i==0 else -1)) for i,q in enumerate(loops)]
    cap=solid(faces[0],depth,faces[1:])
    count=sum(map(len,loops))
    # Retain the two triangulated faces. Replace the unchamfered sides.
    sides=[Shape(cap.data[:count*2,:3],cap.indices[:-2*count],cap.data[:count*2,3:6])]
    for i,(p,q) in enumerate(zip(loops,faces)):
        h=depth*.5
        for a,b,y,z,strength in ((p,p,-h+bevel,h-bevel,.79 if not i else .481),
                                 (q,p,-h,-h+bevel,1.137),(p,q,h-bevel,h,1.137)):
            def ring(path,d):
                return np.column_stack([path,np.full(len(path),d)])
            lo=ring(a,y)
            hi=ring(b,z)
            corners=np.stack([lo,np.roll(lo,-1,axis=0),np.roll(hi,-1,axis=0),hi],axis=1)
            ids=np.arange(len(lo))[:,None]*4+np.array([0,1,2,0,2,3])
            sides.append(Shape(corners,ids,ambient=strength))
    return join(*sides)

class Kit:
    """Bake the rigid subassembly into one draw per finish. Its local
    coordinates remain available for the grain and abrasion in the shader."""
    def __init__(self,lod):
        self.lod=lod
        self.n=(13,21,41)[lod]
        self.parts={}

    def add(self,mesh,m,finish,ao=1.):
        part=mesh.place(m)
        part.data[:,8]*=ao
        self.parts.setdefault(finish,[]).append(part)

    def box(self,p,size,finish,b=.0,rot=I,ao=1.):
        self.add(cube(b,1),T(p)@rot@S(size),finish,ao)

    def spindle(self,profile,finish,m=I,n=None,ao=1.):
        self.add(lathe(profile,n or self.n),m,finish,ao)

    def cylinder(self,p,r,h,finish,rot=I,n=None,b=.0,ao=1.):
        self.add(drum(n or self.n,b),T(p)@rot@S(r,h,r),finish,ao)

    def rail(self,p,q,r,finish,n=9):
        self.add(drum(n,0),bar(p,q,r),finish)

    def beam(self,p,q,w,d,finish):
        self.add(cube(0),bar(p,q,w,d),finish)

    def hose(self,path,r,finish,n=None):
        self.add(ribbon(path,r,n or (6,8,11)[self.lod]),I,finish)

    def bolt(self,m,r=.023,finish=STEEL):
        self.add(drum(6,0),m@S(r,r*.871,r),finish)
        if self.lod==2:
            self.add(drum(11,0),m@T(y=-r*.31)@S(r*1.217,r*.39,r*1.217),GUN)
            self.add(drum(6,0),m@T(y=r*.413)@S(r*.437,r*.111,r*.437),CARBON)

    def circle(self,m,radius,count,r,finish=STEEL):
        for j in range(count):
            self.bolt(m@Y(j*tau/count)@T(x=radius),r,finish)

    def pack(self):
        return tuple((join(*parts),paint) for paint,parts in self.parts.items())

def install(s,parts,m=I,index=0):
    for mesh,finish in parts:
        s.add(mesh,m,finish,extra=(index,direction(index),0.,0.))

def bearing(k,frame,r,paint):
    """Stepped reduction gear with a bolted cover and a separate oil seal.
    The local shaft is +Y. The large cast boss is the load-bearing face."""
    body=frame@S(r)
    k.spindle([(.0,-.17),(.967,-.17),(1.,-.093),(1.,.049),(.947,.111),
               (.857,.111),(.834,.129),(.831,.171),(.0,.171)],paint,body)
    k.add(wheel(.814,k.n),body@T(y=.139)@S(.919,.093,.919),GUN)
    k.spindle([(.011,.147),(.767,.147),(.729,.206),(.69,.249),
               (.49,.249),(.411,.294),(.0,.294)],IRON,body)
    k.add(drum(k.n,0),body@T(y=.289)@S(.367,.057,.367),STEEL)
    k.add(drum(11,0),body@T(y=.323)@S(.231,.039,.231),GUN)
    if k.lod:
        k.circle(body@T(y=.263),.613,9 if k.lod==2 else 6,.063,STEEL)
        k.add(rim(.017,29,5),body@T(y=.181)@S(.811),NICKEL)
        k.add(rim(.051,21,5),body@T(y=.319)@S(.263),BRASS)
        if k.lod==2:
            for j in range(10):
                rim_pose=body@Y(j*tau/10.)
                k.add(cube(0),rim_pose@T(.0,-.013,.987)@S(.091,.141,.069),GUN)
            k.bolt(body@T(y=.36),.113,NICKEL)

@lru_cache(None)
def foundation(lod):
    k=Kit(lod)
    k.box((0.,.107,.0),(1.731,.217,1.687),GUN,.091)
    k.spindle([(.0,.141),(.817,.141),(.831,.241),(.814,.331),(.737,.367),
               (.677,.461),(.641,.681),(.0,.701)],IRON)
    k.cylinder((.0,.62,.0),.706,.174,GUN)
    k.cylinder((.0,.693,.0),.681,.067,STEEL)
    k.cylinder((.0,.411,.0),.691,.084,CLAY)
    if lod:
        k.circle(T(y=.339),.771,17,.039)
        for dx in (-.731,.731):
            for dz in (-.731,.731):
                k.bolt(T(dx,.24,dz),.073,NICKEL)
        # The loom enters through the fixed plinth, clear of the powered
        # ring and the counterbalance. A small footplate protects its bend.
        k.box((-.273,.161,1.083),(.531,.291,.417),BLUE,.123)
        k.box((-.273,.297,1.083),(.479,.077,.337),IRON,.071)
        for series in range(3):
            x=-.419+.137*series
            path=cubic((x,.31,1.077),(x-.137,.917,1.157),
                       (x-.119,.191,.631),(x,.557,.517),17)
            k.hose(path,.041,TREAD if series!=1 else BRAID)
            k.rail(path[0],path[1],.067,BRASS,6)
            k.rail(path[-1],path[-2],.067,STEEL,9)
        for x in (-.57,.571):
            for d in (1.,-1.):
                k.box((x,.159,.831*d),(.171,.121,.043),IRON,.097)
                k.bolt(T(x,.153,.859*d)@X(d*pi*.5),.041,BRASS)
        for j in range(7):
            a=(-.619+.19*j)
            m=Y(a)@T(.0,.551,.69)@X(pi*.5)
            k.add(drum(11,.039),m@S(.043,.079,.043),STEEL)
            k.bolt(m@T(y=.037),.031,GUN)
        for i in range(24):
            k.add(cube(0),Y(i*tau/24.)@T(.0,.491,.687)@S(.061,.191,.071),GUN)
    return k.pack()

@lru_cache(None)
def turret(lod):
    k=Kit(lod)
    k.spindle([(.0,.721),(.643,.721),(.674,.771),(.673,.897),
               (.577,1.051),(.531,1.106),(.0,1.106)],BLUE)
    k.cylinder((.0,.783,.0),.689,.061,IRON)
    k.cylinder((.0,.834,.0),.677,.029,BRASS)
    # The shoulder fork sits outside the central moving link.
    face=[(-.516,.871),(.581,.871),(.579,1.251),(.414,1.69),(.273,1.871),
          (.011,1.924),(-.24,1.86),(-.401,1.67),(-.513,1.221)]
    plate=casting(face,.184,.023) if lod else solid(face,.184)
    for sign in (-1,1):
        k.add(plate,T(z=.337*sign),CLAY)
        m=T(.0,HEIGHT,.443*sign)@X(pi*.5*sign)
        bearing(k,m,.389,OCHRE)
        if lod:
            k.box((.0,1.037,.431*sign),(.769,.163,.043),IRON,.061)
            for x in (-.29,-.181,.181,.29):
                k.cylinder((x,1.043,.467*sign),.029,.056,STEEL,UP,6)
    k.cylinder((.0,HEIGHT,.0),.141,.86,IRON,UP)
    k.box((-.441,1.017,.0),(.399,.419,.719),GUN,.087)
    k.box((-.644,1.013,.0),(.061,.294,.614),BANDS,.03)
    # Ground-side pivot of the piston is a true through-shaft.
    k.box((.496,.967,.393),(.347,.267,.311),GUN,.11)
    k.cylinder((.511,.973,.563),.111,.29,STEEL,UP)
    if lod:
        # Service manifold and two protected pressure lines. Both route
        # along the outside of the yoke to the hydraulic swivel.
        k.box((-.417,1.034,.414),(.247,.279,.139),BLUE,.115)
        k.box((-.417,1.034,.486),(.23,.241,.043),GUN,.091)
        for row in range(2):
            h=.967+.103*row
            path=cubic((-.419,h,.487),(-.49,h,.97),
                       (.411,h-.121,.741),(.414,.926+.093*row,.601),19)
            k.hose(path,.027 if row else .031,BRAID if row else TREAD)
            k.rail(path[0],path[1],.049,BRASS,6)
            k.rail(path[-1],path[-2],.039,STEEL,9)
        for x in (-.521,-.317):
            k.bolt(T(x,.947,.509)@UP,.019,BRASS)
        for way in (-1,1):
            m=T(.0,HEIGHT,.566*way)@X(pi*.5*way)
            k.add(drum(31,.043),m@S(.137,.031,.137),IRON)
            k.add(wheel(.819,31),m@T(y=.019)@S(.119,.027,.119),OCHRE)
            k.bolt(m@T(y=.029),.053,STEEL)
        for i in range(6):
            k.box((-.63,.937+.051*i,.007),(.111,.027,.51),BLUE,.061)
        k.cylinder((.511,.973,.729),.069,.071,BRASS,UP,9)
        for i in range(5):
            k.box((-.667,1.03,-.21+.103*i),(.047,.217,.063),IRON,.04)
        k.box((-.301,1.14,.483),(.129,.13,.087),CARBON,.07)
        k.cylinder((-.297,1.141,.534),.036,.031,INDICATOR,UP,11)
    return k.pack()

@lru_cache(None)
def lever(lod):
    k=Kit(lod)
    body=rounded_link(A,.371,.299,(5,9,16)[lod])
    # Cast cheeks surround a pocket with a raised strengthening web.
    pocket=[(.291,-.139),(.403,-.217),(1.681,-.161),(1.813,-.049),
            (1.789,.049),(1.59,.189),(.594,.239),(.339,.171)]
    k.add(casting(body,.391,.031,[pocket]) if lod else solid(body,.391),I,OCHRE)
    k.add(solid(pocket,.193),I,GUN,.59)
    for sign in (-1,1):
        k.beam((.411,-.18,.131*sign),(1.153,.179,.131*sign),.087,.097,IRON)
        k.beam((1.123,.171,.131*sign),(1.637,-.131,.131*sign),.091,.091,IRON)
        if lod:
            # Thin exposed machined edges and the grease manifold.
            k.rail((.313,.323,.09*sign),(1.756,.286,.09*sign),.033,STEEL)
            k.rail((.331,-.313,.13*sign),(1.739,-.283,.13*sign),.043,GUN)
            for x in (.331,.471,.767,1.381,1.649,1.723):
                y=.29-.037*x
                for way in (-1,1):
                    k.bolt(T(x,y*way,.197*sign)@X(sign*pi*.5),.017,STEEL)
    # The counterbalance strut is pinned through the reinforced neutral axis.
    k.cylinder((1.107,.0,.316),.116,.581,IRON,UP)
    k.cylinder((1.107,.0,.406),.124,.193,OCHRE,UP)
    k.cylinder((1.107,.0,.719),.067,.079,BRASS,UP,9)
    k.cylinder((A,.0,.0),.261,.71,GUN,UP)
    if lod:
        # Protected tubes run along the outside of the elbow and terminate
        # on the rotating union, so there is no loose end at either joint.
        for j in range(4 if lod==2 else 2):
            z=-.179+.111*j
            line=cubic((.047,.333,z),(.419,.866-j*.037,z),
                       (1.769,.443,z),(1.97,.241,z),17)
            k.hose(line,.043 if j%2==0 else .03,BRAID if j==2 else TREAD)
            for i in (0,-2):
                k.rail(line[i],line[i+1],.063,BRASS if j==1 else STEEL)
        for x,y in ((.41,.551),(1.171,.489),(1.626,.381)):
            k.box((x,y,.0),(.059,.121,.451),GUN,.071)
            k.box((x,y-.087,.0),(.044,.27,.11),IRON)
        k.box((.481,.376,.0),(.347,.114,.341),GUN,.043)
        k.box((.471,.427,.0),(.311,.041,.33),BANDS,.041)
    return k.pack()

@lru_cache(None)
def forearm(lod):
    k=Kit(lod)
    outer=rounded_link(B,.309,.163,(6,10,19)[lod])
    cut=[(.339,-.094),(.437,-.16),(1.671,-.091),(1.791,-.016),
         (1.79,.026),(1.551,.104),(.547,.167),(.41,.121)]
    cheek=casting(outer,.133,.019,[cut]) if lod else solid(outer,.133)
    for sign in (-1,1):
        k.add(cheek,T(z=.313*sign),IVORY)
        # Oil-cooled servomotor projects from the outside of the fork.
        m=T(.0,.0,.399*sign)@X(pi*.5*sign)
        bearing(k,m,.311,IRON)
        k.cylinder((B,.0,.313*sign),.174,.161,BLUE,UP)
        if lod:
            bearing(k,T(B,.0,.419*sign)@X(.5*pi*sign),.141,STEEL)
            k.rail((.29,.251,.347*sign),(1.807,.156,.347*sign),.031,GUN)
            k.rail((.29,-.233,.366*sign),(1.883,-.141,.366*sign),.023,BRASS)
            for x in (.393,.614,1.117,1.297,1.437,1.693):
                k.bolt(T(x,.216-.051*x,.384*sign)@X(pi*.5*sign),.014)
    # A segmented motor housing fills the web between the castings.
    # End the web short of the spindle to leave the last 50 mm clear
    # even when the wrist bends up past horizontal in the rear bays.
    k.rail((.574,.0,.0),(1.641,.0,.0),.179,IRON,17)
    k.rail((.687,.0,.0),(1.339,.0,.0),.207,GUN,17)
    k.rail((1.641,.0,.0),(1.714,.0,.0),.133,NICKEL,17)
    k.cylinder((B,.0,.0),.113,.713,IRON,UP)
    if lod:
        for i in range(9 if lod==2 else 4):
            k.cylinder((.713+.069*i,.0,.0),.23,.023,GUN,Z(pi*.5),23)
        for j in range(4):
            z=-.163+.107*j
            q=cubic((.493,.181,z),(.677,.393,.97*z),(1.73,.266,z),(1.986,.114,z))
            k.hose(q,.031,COPPER if j==0 else BRAID if j==2 else TREAD)
            k.rail(q[-2],q[-1],.049,BRASS)
        for x,y in ((.561,.257),(1.07,.261),(1.743,.181)):
            k.box((x,y,.0),(.063,.141,.577),IRON,.051)
            k.box((x,y+.061,.0),(.061,.063,.527),STEEL,.061)
        k.box((.869,.0,.411),(.613,.173,.047),BLUE,.049)
        k.box((.869,.0,.443),(.523,.117,.037),INSIGNIA)
        # Machined lugs tie the inspection plate into the upper edge
        # of the transmission window. The feed pipe runs in a recess.
        for x in (.619,1.119):
            for direction_y in (-1,1):
                k.box((x,.127*direction_y,.377),(.041,.177,.063),IRON,.129)
                k.bolt(T(x,.171*direction_y,.419)@UP,.013,BRASS)
            k.bolt(T(x,.0,.464)@UP,.014,NICKEL)
        for side in (-1,1):
            for j in range(2):
                tube=cubic((.497,-.093+.173*j,.319*side),
                           (.731,-.183+.341*j,.317*side),
                           (1.311,-.117+.241*j,.291*side),
                           (1.703,-.053+.091*j,.307*side),13)
                k.hose(tube,.017 if j else .023,BRASS if j else GUN)
            for x in (1.314,1.471,1.573):
                k.box((x,.0,.297*side),(.031,.207,.077),BLUE,.087)
                k.cylinder((x,.0,.344*side),.019,.043,STEEL,UP,7)
            k.add(wheel(.913,37),T(.0,.0,.443*side)@UP@S(.29,.061,.29),CLAY)
    return k.pack()

def wire_feed(k):
    # The cast yoke carries a pair of opposed pinch rollers. Below the
    # feed cassette a crimped, insulated neck guides the wire into the cup.
    shell=[(.121,-.429),(.171,-.517),(.187,-.637),(.233,-.679),
           (.301,-.671),(.353,-.601),(.347,-.469),(.296,-.389),(.193,-.354)]
    k.add(casting(shell,.193,.017),I,BLUE)
    k.cylinder((.237,-.397,.0),.067,.237,GUN,UP,b=.047)
    k.cylinder((.237,-.399,.0),.049,.241,STEEL,UP,b=.039)
    face=[(.163,-.481),(.213,-.637),(.249,-.661),(.316,-.627),
          (.361,-.564),(.347,-.467),(.287,-.449),(.23,-.453)]
    k.add(casting(face,.221,.013),I,IRON)
    for sign in (-1,1):
        m=X(sign*pi*.5)
        for x,y,r in ((.243,-.531,.052),(.317,-.547,.034)):
            axle=T(x,y,.111*sign)@m
            k.add(drum(25,.061),axle@S(r,.029,r),GUN)
            k.add(drum(25,.071),axle@T(y=.013)@S(.937*r,.013,.937*r),BRASS)
            k.add(wheel(.51,21),axle@T(y=.021)@S(.771*r,.009,.771*r),STEEL)
            k.bolt(axle@T(y=.023),.371*r,IRON)
        for x,y in ((.317,-.487),(.267,-.623),(.207,-.481),(.241,-.401)):
            k.bolt(T(x,y,.123*sign)@m,.011 if y<-.414 else .021,NICKEL)
        m=T(.327,-.447,.077*sign)@m
        k.add(drum(19,.091),m@S(.029,.073,.029),CARBON)
        k.add(drum(19,.091),m@T(y=.037)@S(.023,.013,.023),NICKEL)
        k.add(drum(19,.037),m@T(y=.049)@S(.017,.017,.017),INDICATOR)
    # A single axis for the conduit and its five replaceable ferrules.
    m=T(.279,-.609,.0)@Z(pi-atan2(.122,.404))
    k.spindle([(.0,.0),(.049,.0),(.057,.071),(.066,.093),(.063,.127),
               (.044,.139),(.041,.391),(.023,.411),(.011,.423),(.0,.423)],STEEL,m)
    k.spindle([(.043,.144),(.053,.151),(.057,.171),(.057,.237),(.061,.244),
               (.061,.261),(.049,.274),(.043,.389),(.036,.391)],JACKET,m)
    for y,r,h,finish in ((.097,.069,.023,GUN),(.14,.059,.011,NICKEL),
                          (.17,.059,.011,IRON),(.244,.063,.013,STEEL),
                          (.277,.053,.013,CARBON),(.29,.051,.011,GUN),
                          (.313,.049,.007,GUN),(.37,.044,.014,IRON)):
        k.add(drum(29,.073),m@T(y=y)@S(r,h,r),finish)
    for j in range(7):
        a=tau*j/7
        k.add(cube(.119,1),m@Y(a)@T(.0,.203,.057)@S(.014,.047,.003),IRON)
    k.rail((.157,-1.013,.0),(.009,-1.227,.0),.007,COPPER,11)
    # The narrow line is the pilot wire. The heavier jacket returns
    # coolant to a pair of hexagonal unions on the back of the cassette.
    for j in range(2):
        z=.097+.037*j
        p=cubic((.176,-.297,z),(.273,-.287,z+.019),
                (.349,-.471,z+.077),(.333,-.561,z-.017),17)
        k.hose(p,.009 if j else .013,COPPER if j else BRAID)
        k.rail(p[-1],p[-3],.019,BRASS,6)


def heat_shield(k):
    # Scalloped heat shield around the water jacket. The small vent slots
    # stand off from the inner tube and reveal the blackened sleeve below.
    k.cylinder((0.,-.669,0.),.171,.227,GUN,b=.041)
    for i in range(21):
        m=Y(i*tau/21)
        k.add(cube(.141,1),m@T(.0,-.669,.173)@S(.033,.183,.017),IRON)
    for i in range(7):
        r=.197-.003*i
        k.spindle([(.157,-.011),(r-.013,-.009),(r,-.002),(r,.003),
                   (r-.003,.006),(.161,.009)],NICKEL if i==0 else STEEL,
                  T(y=-.547-.029*i))
    for j in range(11):
        m=Y(j*tau/11)@T(.0,-.473,.221)@X(pi*.5)
        k.add(drum(17,.011),m@S(.029,.013,.029),GUN)
        k.bolt(m@T(y=.011),.019,NICKEL)
    # Quick-release shield clamped over the ceramic separator.
    for i in range(9):
        m=Y(i*tau/9)
        k.add(cube(.097,1),m@T(.0,-.827,.163)@S(.041,.079,.023),BLUE)
        k.bolt(m@T(.0,-.827,.174)@X(.5*pi),.013,STEEL)
    k.cylinder((0.,-.873,.0),.149,.013,GUN,b=.153)
    k.cylinder((0.,-.907,.0),.126,.017,BRASS,b=.117)
    for j in range(3):
        k.cylinder((.0,-.917-.007*j,.0),.124,.003,IRON)
    # Replaceable serrated copper gas nozzle.
    for j in range(13):
        m=Y(j*tau/13)
        k.add(cube(0),m@T(.0,-1.135,.069)@S(.009,.051,.007),IRON)
    k.add(rim(.113,37,8),T(y=-1.173)@S(.067),GUN)
    k.cylinder((.0,-1.187,.0),.064,.009,NICKEL,b=.173)


@lru_cache(None)
def torch(lod):
    k=Kit(lod)
    # Indexer inside the fork. The water jacket and spool below it
    # maintain a vertical axis independently of swivel, lift and reach.
    k.cylinder((.0,.0,.0),.193,.449,GUN,UP)
    k.spindle([(.0,-.469),(.141,-.469),(.197,-.417),(.191,-.093),
               (.147,.021),(.0,.021)],IRON)
    k.cylinder((.0,-.261,.0),.216,.181,IVORY,b=.037)
    k.cylinder((.0,-.349,.0),.211,.031,STEEL)
    k.cylinder((.0,-.417,.0),.19,.079,GUN)
    k.cylinder((.0,-.479,.0),.223,.071,JACKET,b=.159)
    k.spindle([(.0,-.901),(.093,-.901),(.141,-.787),(.164,-.73),
               (.164,-.51),(.0,-.51)],IRON)
    k.cylinder((.0,-.781,.0),.167,.117,BLUE)
    k.cylinder((.0,-.853,.0),.159,.057,NICKEL)
    k.cylinder((.0,-.871,.0),.137,.041,BRASS)
    # Tapered ceramic insulator, copper gas cup and recessed electrode.
    k.spindle([(.01,-1.119),(.063,-1.119),(.091,-.976),(.123,-.939),
               (.121,-.887),(.0,-.887)],CERAMIC)
    k.spindle([(.031,-1.191),(.061,-1.191),(.067,-1.153),(.073,-1.139),
               (.089,-1.049),(.061,-1.039),(.047,-1.097),(.031,-1.191)],JACKET)
    k.cylinder((.0,-1.171,.0),.026,.091,GUN)
    k.cylinder((.0,-1.201,.0),.031,.017,ARC)
    if not lod:
        for i in range(4):
            k.cylinder((.0,-.547-.047*i,.0),.191-.003*i,.014,STEEL)
    else:
        heat_shield(k)
        k.circle(T(y=-.433),.202,11,.014,STEEL)
        for i in range(5):
            k.cylinder((.0,-1.057-.017*i,.0),.091-.0037*i,.009,BRASS)
        for y,ri in ((-.213,.219),(-.311,.219),(-.61,.189),(-.796,.169),(-.937,.121)):
            k.add(rim(.037,31,5),T(y=y)@S(ri),GUN)
        wire_feed(k)
        for j in range(3 if lod==2 else 1):
            z=-.121+j*.127
            path=cubic((.09,-.111,z),(.483,.107,z),
                       (.591,-.217,z),(.279,-.431,z),23)
            k.hose(path,.033 if j!=1 else .043,TREAD if j!=1 else BRAID)
            for i in (0,-3):
                k.rail(path[i],path[i+1],.049,STEEL)
            path=cubic((-.163,-.349,z),(-.487,-.449,z),
                       (-.317,-.947,z),(-.087,-.907,.27*z),21)
            k.hose(path,.027 if j!=0 else .039,COPPER if j==2 else TREAD)
            k.rail(path[0],path[2],.053,BRASS)
            k.rail(path[-1],path[-3],.041,STEEL)
        for i in range(13):
            m=Y(i*tau/13)@T(.0,-.402,.191)
            k.add(cube(0),m@S(.023,.077,.031),IRON)
        for sign in (-1,1):
            k.box((.0,-.251,.211*sign),(.219,.093,.027),GUN,.019)
            k.box((.0,-.251,.227*sign),(.171,.066,.013),BANDS)
    return k.pack()

@lru_cache(None)
def pressure(lod):
    k=Kit(lod)
    k.cylinder((.0,.0,.0),.126,.167,GUN,UP)
    k.cylinder((.0,.046,.0),.099,.213,STEEL)
    k.cylinder((.0,.521,.0),.094,.817,CLAY)
    k.cylinder((.0,.613,.0),.087,.713,GUN)
    for y,h,finish in [(.159,.09,STEEL),(.241,.057,BLUE),(.797,.061,BLUE),
                        (.877,.071,STEEL),(.931,.036,GUN)]:
        k.cylinder((.0,y,.0),.107,h,finish)
    if lod:
        k.box((.061,.451,.061),(.071,.487,.069),GUN,.037)
        k.rail((.0,.159,.131),(.0,.813,.131),.017,STEEL)
        for j in range(2):
            sign=1 if j else -1
            q=cubic((.0,.151,.093),(.167*sign,.237,.103),
                    (.117*sign,.673,.137),(.0,.819,.093),15)
            k.hose(q,.011,BRAID if j else COPPER)
            for a in (0,-2):k.rail(q[a],q[a+1],.019,BRASS,6)
        for b in (-1,1):
            k.box((b*.083,.551,.011),(.027,.379,.077),IRON,.097)
        k.box((.0,.531,.089),(.117,.271,.019),BANDS,.079,rot=Z(pi*.5))
        for y in (.173,.433,.761):
            k.box((.0,y,.114),(.061,.053,.069),IRON,.047)
    return k.pack()

@lru_cache(None)
def rod_end(lod):
    k=Kit(lod)
    k.cylinder((.0,-.473,.0),.057,.917,NICKEL)
    k.cylinder((.0,-.157,.0),.079,.113,STEEL)
    k.cylinder((.0,.0,.0),.107,.11,IRON,UP)
    k.cylinder((.0,.0,.073),.071,.066,BRASS,UP,9)
    return k.pack()

def strut(t,i):
    a=joints(t,i)[1]
    dx,dy=1.107*cos(a)-.511,1.107*sin(a)+HEIGHT-.973
    frame=T(.511,.973,.641)@Z(atan2(-dx,dy))
    return frame,frame@T(y=hypot(dx,dy))

def robot(s,i,lod):
    root=T(-direction(i)*BASE,.0,-PITCH*i)@S(direction(i),1.,1.)
    install(s,foundation(lod),root,i)
    # Separate stations and a slew bearing. No translation of the
    # shoulder pivot is required to follow the circular seam.
    with s.scope(lambda c:root@Y(joints(c.local,i)[0])):
        install(s,turret(lod),index=i)
        with s.scope(lambda c:T(y=HEIGHT)@Z(joints(c.local,i)[1])):
            install(s,lever(lod),index=i)
        def elbow(c):
            _,a,b,_,_=joints(c.local,i)
            return T(A*cos(a),HEIGHT+A*sin(a),.0)@Z(b)
        with s.scope(elbow):
            install(s,forearm(lod),index=i)
        def gimbal(c):
            _,_,_,reach,rise=joints(c.local,i)
            return T(reach,HEIGHT+rise,.0)
        with s.scope(gimbal):
            install(s,torch(lod),index=i)
        with s.scope(lambda c:strut(c.local,i)[0]):
            install(s,pressure(lod),index=i)
        with s.scope(lambda c:strut(c.local,i)[1]):
            install(s,rod_end(lod),index=i)

@lru_cache(None)
def cradle(lod):
    k=Kit(lod)
    # A machined fixture on a fixed slew base. The rails and stock
    # remain clear of the cooling circuit below the platen.
    k.box((.0,.247,.0),(2.93,.441,3.319),GUN,.031)
    k.box((.0,.456,.0),(2.853,.146,3.247),IRON,.031)
    k.spindle([(.0,.41),(1.341,.41),(1.341,.549),(1.29,.633),
               (1.187,.659),(1.171,.736),(.0,.736)],BLUE,n=(19,37,77)[lod])
    k.cylinder((.0,.663,.0),1.221,.053,STEEL)
    k.add(wheel(.966,(23,43,89)[lod]),T(y=.729)@S(1.251,.083,1.251),GUN)
    k.cylinder((.0,.735,.0),.9,.012,IRON)
    if lod:
        k.circle(T(y=.577),1.287,23,.031)
        for sign in (-1,1):
            for x in (-1.211,-1.041,1.041,1.211):
                k.bolt(T(x,.543,sign*1.41),.043)
            k.box((.0,.409,1.643*sign),(1.261,.119,.047),BANDS)
            for j in range(2):
                k.box((sign*1.281,.407,(-1+2*j)*1.569),(.287,.126,.187),GUN)
                k.box((sign*1.281,.43,(-1+2*j)*1.658),(.176,.037,.036),INDICATOR)
    return k.pack()

def vanes(k):
    # Three-dimensional, twisted turbine passages inside the casing.
    u=np.linspace(.0,1.,7)[:,None]
    t=np.linspace(.0,1.,6)[None,:]
    r=.173+.343*u
    a=.46*u+.319*t*(1.-.311*u)
    y=.859+.327*t+.047*u
    x,z=r*np.cos(a),r*np.sin(a)
    blade=surface(x,y,z)
    top=np.column_stack([x[:,-1],y[:,-1],z[:,-1]])
    bead=ribbon(top,.008,5)
    for j in range(17):
        m=Y(tau*j/17)
        k.add(blade,m,STEEL,.637)
        k.add(bead,m,NICKEL,.914)

@lru_cache(None)
def stator(lod):
    k=Kit(lod)
    n=(27,65,123)[lod]
    k.spindle([(.0,.741),(1.193,.741),(1.209,.801),(1.237,.81),
               (1.237,.877),(1.181,.911),(.0,.911)],IRON,n=n)
    k.cylinder((.0,.787,.0),1.244,.029,STEEL,n=n)
    k.cylinder((.0,.889,.0),1.191,.046,GUN,n=n)
    k.spindle([(.481,.899),(1.04,.899),(1.09,.927),(1.09,1.003),
               (.973,1.059),(.951,1.219),(1.01,1.241),(1.01,1.294),
               (.999,BED),(.889,BED),(.88,BED-.009),(.881,1.261),
               (.68,1.261),(.627,1.227),(.517,1.227),(.483,1.207),(.481,.899)],IRON,n=n)
    # Split lips on either side of the groove, with a slightly raised bead.
    k.spindle([(.697,1.227),(.793,1.227),(.817,1.294),(.807,BED),
               (.737,BED),(.717,1.299),(.697,1.227)],STEEL,n=n)
    k.spindle([(.809,1.271),(.893,1.271),(.889,BED),(.866,BED+.002),
               (.853,BED+.006),(.84,BED+.006),(.819,BED+.002),(.804,BED)],BEAD,n=n)
    k.spindle([(.489,1.163),(.609,1.179),(.636,1.217),(.639,1.291),
               (.593,1.317),(.537,1.31),(.483,1.237),(.489,1.163)],COPPER,n=n)
    k.cylinder((.0,1.009,.0),.193,.26,GUN)
    k.spindle([(.0,1.031),(.216,1.031),(.213,1.144),(.167,1.201),
               (.09,1.246),(.0,1.246)],STEEL)
    k.cylinder((.0,1.241,.0),.093,.053,GUN,n=11)
    if lod:
        k.add(rim(.01,n,5),T(y=1.253)@S(1.007),NICKEL)
        k.add(rim(.019,n,5),T(y=1.081)@S(.971),RUST)
        k.circle(T(y=1.309),.946,24,.023,GUN)
        k.circle(T(y=1.239),.151,7,.014,BRASS)
        vanes(k)
    for j in range((9,17,23)[lod]):
        m=Y(tau*j/(9,17,23)[lod])
        k.add(cube(0),m@T(.0,1.127,.989)@S(.043,.266,.114),IRON)
        if lod==2:
            k.add(cube(0),m@T(.0,1.171,1.047)@S(.017,.1,.047),STEEL)
    # Positive clamps below the hot joint, captive even during rotation.
    jaw=solid([(1.017,.867),(1.291,.917),(1.267,1.077),(1.087,1.159),
               (1.021,1.047)],.159)
    for j in range(6):
        m=Y(tau*j/6)
        k.add(jaw,m,BLUE)
        k.add(cube(.09,1),m@T(1.176,.981,.0)@S(.317,.127,.241),GUN)
        if lod:
            k.add(cube(0),m@T(1.084,1.091,.0)@S(.147,.14,.181),STEEL)
            k.bolt(m@T(1.183,1.113,.0),.043,NICKEL)
    return k.pack()

@lru_cache(None)
def conveyor(lod):
    k=Kit(lod)
    k.box((.0,.049,.0),(3.477,.231,PITCH),IRON)
    for sign in (-1,1):
        x=1.617*sign
        k.box((x,.31,.0),(.227,.576,PITCH),GUN)
        k.box((x,.557,.0),(.247,.081,PITCH),STEEL)
        k.box((x,.623,.0),(.167,.077,PITCH),IRON)
        k.box((x,.667,.0),(.129,.017,PITCH),NICKEL)
        k.box((x+sign*.127,.391,.0),(.031,.083,PITCH),CLAY)
        k.box((x+sign*.131,.261,.0),(.073,.057,PITCH),RUST)
        for q in (-1,1):
            z=q*1.871
            k.box((x,.671,z),(.273,.171,.39),BLUE,.049)
            k.box((x,.741,z),(.191,.081,.271),GUN)
            k.box((x,.779,z),(.141,.031,.191),BANDS)
            k.cylinder((x+sign*.124,.657,z),.053,.091,STEEL,Z(pi*.5),9)
            if lod:k.bolt(T(x,.774,z+.109),.019,NICKEL)
    # Free rollers show through the intervals between work cradles.
    for j in range(5):
        z=1.781+.202*j
        for sign in (-1,1):
            k.cylinder((.0,.411,z*sign),.093,3.307,IRON if j%2 else STEEL,Z(pi*.5),13)
            for x in (-1.359,1.359):
                k.cylinder((x,.411,z*sign),.1005,.097,GUN,Z(pi*.5),13)
    return k.pack()

def steel_post(k,x,z,y,h,w,d):
    k.box((x,y,z),(w,.98*h,d*.14),IRON)
    for sign in (-1,1):
        k.box((x+sign*.451*w,y,z),(w*.13,h,d),BLUE)
        k.box((x+sign*.449*w,.437,z),(w*.217,.871,d*1.11),GUN)
    k.box((x,.077,z),(w*1.419,.154,d*1.483),IRON)

@lru_cache(None)
def bay(kind,near):
    """High-bay crane shop. Sawtooth glazing above pipe racks, service
    walks below the gantry and small inspection doors into the hot wall."""
    k=Kit(int(near))
    for sign in (-1,1):
        x=sign*5.81
        steel_post(k,x,.0,5.631,11.413,.611,.683)
        # Diagonal knee braces carry the overhead crane girder.
        for dz in (-.127,.127):
            k.beam((x,5.73,dz),(sign*2.761,8.941,dz),.19,.079,IRON)
        k.beam((x,5.73,.0),(sign*2.761,8.941,.0),.081,.341,GUN)
        k.box((x,6.271,.0),(.783,.579,.767),BLUE,.019)
        k.box((x-sign*.319,5.11,.0),(.121,1.031,.453),BANDS)
        # Closed service cabinets and return pipes under the walkway.
        left=kind==1 or (kind==2 and sign==-1)
        k.box((7.941*sign,2.027,.0),(.291,4.173,PITCH),CARBON)
        k.box((7.713*sign,2.067,.0),(.271,3.831,PITCH-.237),GUN)
        for row in range(3):
            z=(row-1)*1.653
            k.box((7.511*sign,1.913,z),(.231,3.31,1.417),BLUE,.031)
            k.box((7.371*sign,2.371,z),(.091,1.631,1.177),CARBON)
            hot=left and row!=0
            k.box((7.31*sign,2.367,z),(.031,1.397,.931),HEAT if hot else IRON)
            for u in range(7):
                k.box((7.23*sign,1.793+.211*u,z),(.139,.099,1.039),GUN,rot=Z(.234*sign))
            k.box((7.39*sign,.937,z),(.131,.221,.713),BANDS)
            if near:
                k.box((7.276*sign,1.153,z),(.107,.133,.617),IRON)
                for i in range(4):
                    k.cylinder((7.199*sign,1.161,z+.093*i-.131),.026,.067,
                               DIODE if (i+kind)%3==0 else GUN,Z(pi*.5),9)
        for j in range(4):
            h=.389+j*.363
            k.cylinder((sign*6.993,h,.0),.149,PITCH,RUST if j==2 else IRON,UP,13)
            if near:
                for z in (-2.11,.317):
                    k.cylinder((sign*6.993,h,z),.189,.137,GUN,UP,13)
        # Maintenance walk. The open railing casts long broken shadows.
        k.box((sign*6.149,4.037,.0),(2.901,.241,PITCH),GUN)
        k.box((sign*4.719,4.041,.0),(.113,.373,PITCH),BLUE)
        k.box((sign*4.66,4.166,.0),(.047,.079,PITCH),OCHRE)
        for h in (4.729,5.207):
            k.cylinder((sign*4.812,h,.0),.041,PITCH,STEEL if h<5. else OCHRE,UP,7)
        for j in range(4):
            z=(j-1.5)*PITCH/4
            k.cylinder((sign*4.817,4.627,z),.049,1.179,IRON,n=7)
            k.beam((x,3.03,z),(sign*4.831,3.991,z),.083,.113,IRON)
        # Pipes behind the walkway, carried by saddles at the steel columns.
        for j in range(4):
            k.cylinder((sign*6.731,4.613+.483*j,.0),.181,PITCH,
                       RUST if j==0 else IRON,UP,11)
            k.cylinder((sign*6.731,4.613+.483*j,.0),.237,.117,GUN,UP,11)
        # Glazed upper wall with structural mullions and crossing stays.
        k.box((7.833*sign,5.37,.0),(.441,2.417,PITCH),GUN)
        k.box((7.831*sign,8.911,.0),(.187,4.613,PITCH),GLASS)
        for j in range(5):
            z=PITCH*(.2*j-.5)
            k.box((7.717*sign,8.921,z),(.139,4.667,.131),IRON)
        for y in (6.739,8.443,10.231):
            k.box((7.703*sign,y,.0),(.241,.143,PITCH),IRON)
        k.beam((7.431*sign,6.671,-2.61),(7.431*sign,11.117,2.61),.129,.151,GUN)
        # Hooded task lamps, staggered by bay.
        cap=sign*5.237
        z=.571 if sign>0 else -.731
        k.box((cap,3.77,z),(.571,.291,1.391),IRON,.061)
        k.box((cap-sign*.251,3.674,z),(.121,.119,1.111),
              TUNGSTEN if sign<0 else STRIP,.061)
        if near:
            # Bolted web splices, rivets and guardrail clamps show scale
            # even when the end of the shed falls outside the focal plane.
            inner=sign*4.631
            for z0 in (-2.541,-.037,2.573):
                k.box((inner,4.039,z0),(.049,.31,.217),GUN,.061)
                for h in (3.947,4.147):
                    for z1 in (z0-.067,z0+.067):
                        m=T(inner-.031*sign,h,z1)@Z(pi*.5*sign)
                        k.bolt(m,.027,STEEL)
            for i in range(4):
                z0=(i-1.5)*PITCH/4
                k.box((sign*4.801,4.213,z0),(.163,.221,.131),IRON,.087)
                k.cylinder((sign*4.801,4.293,z0),.077,.091,STEEL,n=9)
                k.cylinder((sign*4.801,4.729,z0),.061,.193,GUN,UP,9)
            # Hanging loops of insulated power cable stay beneath the deck.
            for j in range(2):
                r=sign*(4.873+.073*j)
                loop=cubic((r,3.911,.417),(r,3.571+.113*j,.671),
                           (r,3.493+.073*j,1.417),(r,3.93,2.317),17)
                k.hose(loop,.021,CLAY if j else TREAD)
            # Flush drainage grate in the service aisle.
            center=4.311*sign
            k.box((center,.011,.0),(.237,.021,PITCH),GUN)
            k.box((center,.022,.0),(.197,.013,PITCH),CARBON)
            for j in range(43):
                z1=PITCH*((j+.5)/43.-.5)
                k.box((center,.031,z1),(.191,.019,.043),IRON,rot=Y(.27))
            for j in range(5):
                z1=PITCH*(.163*j-.367)
                k.box((sign*4.497,.013,z1),(.073,.021,.633),CLAY)
            for j in range(6):
                k.box((cap-.331*sign,3.707,z-.487+j*.186),(.051,.269,.031),GUN)
            for dx in (-.211,.211):
                k.rail((x+dx,.473,.419),(x+dx,4.37,.419),.091,GUN)
            k.rail((x-.297*sign,.511,-.43),(x-.297*sign,5.813,-.43),.069,COPPER)
        # A compact heat-exchanger bank, with reflected light under the canopy.
        if left:
            k.box((sign*5.391,2.067,-1.837),(.397,2.173,1.317),GUN,.041)
            k.box((sign*5.17,2.271,-1.829),(.121,1.211,.817),HEAT)
            for i in range(7):
                k.box((sign*5.081,1.691+.174*i,-1.827),(.117,.079,.931),IRON)
    # Riveted roof truss. Leave the slot over the production line open
    # to the light from the tall sawtooth windows.
    k.box((.0,8.926,.0),(11.811,.171,.37),IRON)
    k.box((.0,10.091,.0),(11.811,.211,.441),GUN)
    for j in range(-5,5):
        x=j*1.163
        k.beam((x,8.947,0.),(x+.573,10.147,.0),.111,.131,IRON)
        k.beam((x+.573,10.147,.0),(x+1.163,8.947,.0),.111,.131,IRON)
    if kind==1:
        k.box((.0,7.719,.0),(10.917,.713,.751),CLAY,.053)
        k.box((.0,7.943,.413),(10.711,.091,.143),OCHRE)
        k.box((.0,7.391,.387),(10.717,.137,.119),GUN)
        k.box((-1.531,7.393,.0),(2.41,.917,1.341),GUN,.073)
        k.box((-1.531,6.917,.0),(1.731,.121,.94),IRON)
        for x in (-2.091,-.991):
            k.rail((x,6.991,.0),(x,5.71,.0),.023,STEEL)
        k.box((-1.541,5.661,.0),(1.443,.243,.441),BANDS)
    return k.pack()

def workshed(s):
    s.box((.0,-.153,-18.41),(19.91,.307,71.73),FLOOR,0)
    s.box((.0,5.471,-49.37),(18.71,11.71,.41),GUN,0)
    for sign in (-1,1):
        s.box((4.631*sign,.019,-19.),(.11,.037,63.),OCHRE,0)
        s.box((3.717*sign,11.31,-19.),(4.971,.417,66.),GUN,0)
        s.box((4.721*sign,7.991,-19.),(.571,.477,66.),IRON,0)
        s.box((4.671*sign,7.78,-19.),(.639,.066,66.),CLAY,0)
        s.box((3.737*sign,4.937,-49.149),(3.313,7.371,.17),GLASS,0)
        for j in range(7):
            s.box((3.737*sign,1.617+1.07*j,-49.013),(3.47,.221,.471),IRON,0)
        for j in range(-1,STATIONS):
            if (j+sign)%3:
                s.box((4.791*sign,6.361,-PITCH*j),(.319,.239,2.537),GUN,.027)
                s.box((4.653*sign,6.279,-PITCH*j),(.121,.104,2.39),STRIP,.027)
    for j in range(-2,STATIONS+1):
        install(s,bay(j%3,-1<=j<=3),T(z=-PITCH*j))
    # A low rolling fog above the grating catches the backlight behind
    # the weld. Individual flecks drift independently of the contact arcs.
    spray(s,1417,pos=(.0,2.61,-9.41),spread=(4.61,2.69,11.71),
          vel=(.17,.33,.079),variation=(.141,.163,.143),
          g=(.04,-.071,.0),color=(.771,.491,.261),r=.007,life=2.77,seed=773)

def spatter(s,i):
    # Evaluate each droplet at its own birth. A scatter of short, bright
    # arcs punctuates the longer, cooler showers escaping the spinning cup.
    rng=np.random.default_rng(31173+191*i)
    count=(4277,2137,1347,771,471)[min(i,4)]
    times=rng.uniform(-.57,2.75,count)
    bursts=rng.uniform(-.3,2.67,23)
    times[:count//3]=rng.choice(bursts,count//3)+rng.normal(.0,.017,count//3)
    times=times[np.array([power(t,i)>.1 for t in times])]
    n=len(times)
    a=np.array([contact(t,i) for t in times])
    angle=rng.normal(.73*direction(i),1.41,n)
    vx=rng.uniform(.34,5.417,n)*np.sin(angle)
    vz=rng.uniform(.47,4.21,n)*np.cos(angle)
    vy=rng.gamma(2.04,.873,n)+.207
    # A thin, faster fraction draws long hot filaments on the exposure.
    needles=rng.random(n)<.117
    speed=np.hypot(vx,vz)
    bearing=np.column_stack([vx,vz])/speed[:,None]
    speed=np.where(needles,rng.uniform(7.13,13.07,n),speed)
    spread=speed[:,None]*bearing
    vy=np.minimum(vy,.713*speed)
    origin=a.copy()
    origin[:,[0,2]]+=.013*bearing
    origin[:,1]+=.008
    # The ejected metal begins at the hot edge of the pool. Add the
    # movement of the electrode before the droplet enters free flight.
    rate=np.array([(approach(t+.005,i)-approach(t-.005,i))*100.*direction(i)
                   for t in times])
    spread[:,0]+=rate*(a[:,2]+i*PITCH)
    spread[:,1]-=rate*a[:,0]
    vel=np.column_stack([spread[:,0],vy,spread[:,1]])
    g=9.81
    # Clip at the first return to the rotating stock. Beyond the rim,
    # clip against the lower platen or let the particle fall to the deck.
    def fall(distance):
        return (vy+np.sqrt(vy**2+2.*g*distance))/g
    def inside(t,r):
        q=origin[:,[0,2]]+t[:,None]*spread
        q[:,1]+=PITCH*i
        return (q**2).sum(axis=1)<r*r
    ret=fall(.008)
    base=fall(origin[:,1]-.91)
    end=fall(origin[:,1])
    limit=np.where(inside(ret,1.027),ret,np.where(inside(base,1.237),base,end))
    hotlife=np.where(needles,rng.uniform(.039,.157,n),rng.uniform(.071,.737,n))
    life=np.minimum(hotlife,limit)
    temp=rng.random(n)**2
    tint=np.column_stack([np.ones(n),.159+.49*temp,.023+.211*temp])
    alpha=rng.lognormal(3.091,.817,n)*np.where(needles,4.319,1.)
    if i:alpha*=.771
    particles=np.zeros((n,16),'f')
    particles[:,:3]=origin
    particles[:,3]=times
    particles[:,4:7]=vel
    particles[:,7]=life
    particles[:,8:11]=tint*alpha[:,None]
    particles[:,11]=np.clip(rng.lognormal(-6.07,.529,n),.00079,.0067)*np.where(needles,.73,1.)
    particles[:,13]=-g
    particles[:,15]=1
    s.particles.append(particles)

def foundry():
    s=Scene()
    workshed(s)
    for i in range(STATIONS):
        lod=2 if i==0 else 1 if i<=2 else 0
        frame=T(z=-PITCH*i)
        install(s,conveyor(lod),frame,i)
        install(s,cradle(lod),frame,i)
        with s.scope(lambda c,m=frame,j=i:m@Y(rotary(c.local,j))):
            install(s,stator(lod),index=i)
        robot(s,i,lod)
        if i<6:spatter(s,i)
    return s

def works(c):
    u,t=c.u,c.local
    c.type=513.
    c.t=t
    c.sky=(.109,.173,.231)
    c.horizon=(.173,.096,.041)
    c.sun=(.243,.713,-.941)
    c.key=(2.713,3.414,4.379)
    c.penumbra=.029
    c.shadow=(-.47,2.097,-2.131,7.739)
    c.ambient=.581
    c.env=.317
    c.grit=.561
    c.bloom=.749
    c.glow=.877
    c.contrast=1.231
    c.exposure=.977
    c.vignette=.913
    c.fog=(.033,.057,.091)
    c.density=.0211
    c.aux[0]=[t,RACE,PITCH,BED]
    c.aux[5]=[direction(i)*100.*(approach(t+.005,i)-approach(t-.005,i))
              for i in range(4)]
    dolly=.43*u+.57*smooth(.0,1.027,u)
    eye=(.491+1.381*dolly+.271*sin(pi*u),1.837+2.041*dolly,
         2.471+3.183*dolly)
    aim=(-.677+.367*dolly,1.53+.537*dolly,.344-1.491*dolly)
    focus=np.linalg.norm(v(eye)-v(aim))-.261*dolly
    c.camera(eye,aim,34.41+8.027*dolly+19.*c.tall,-2.619+4.173*dolly,
             aperture=.017+.019*dolly,focus=focus,near=.053,far=81.)
    for i in range(4):
        x,y,z=contact(t,i)
        arc=power(t,i)
        c.aux[1+i]=[x,y+.023,z,arc]
        c.lamp(i,(x,y+.067,z+.031),v([.413,1.913,3.93])*arc,.131)
    c.lamp(4,(-3.43,3.861,-1.67),(77.13,27.47,7.919),.739)
    c.lamp(5,(1.039,6.11,.941),(21.613,33.73,49.19),1.071)
    c.shade(4,.57,(-1.37,1.61,.0),3.61)
    c.shade(5,.69,(-1.17,1.43,.0),3.711)
