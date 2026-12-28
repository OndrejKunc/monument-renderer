"""The outstretched hand on the avenue. Pose at the last exposure of care.

One physical model crosses the edit. The aisle has static mirror geometry,
so freeze the last phalanx angles and petal matrices before instancing it.
The rose attaches to the same point in the socket in both sets.
"""
from functools import lru_cache
from math import cos,sin,pi,tau
from types import SimpleNamespace
import numpy as np
from monument.geometry import Scene, mat, drum, ball, rim, lathe, cube
from monument.space import I,T,S,X,Y,Z,v,bar
from field_hand import cradle,flower
from field_materials import GRAPHITE,STEEL,CHROME,COPPER,BRASS,IVORY,STEAM,OIL

ARM_MOUNT=T(1.043,1.22,8.12)@Z(-.047)
WRIST=S(.034)@T(-3.17,-1.23,0.)@Z(-.046)@X(.077)
# Convert the last joint from the pianist's centimetres and palm-down
# bind pose into the street's upright metric frame. The replacement
# forearm shares the exact axis of the white ceramic cuff.
BEARING=WRIST@Y(.5*pi)@Z(pi)@X(.176)@S(1/.034)@Y(-pi*.5)@X(pi)@T(.288,0.,0.)

def foundation(s):
    # The casing is plumb even though the hand is inclined. The shoulder
    # rotates inside this socket. Power conduits descend into the footing.
    base=(ARM_MOUNT@BEARING@T(1.63,-.389,.0))[:3,3]
    height=base[1]
    foot=np.linalg.inv(ARM_MOUNT)@T(base[0],0.,base[2])
    with s.scope(foot):
        s.add(lathe([(.0,.004),(.438,.004),(.438,.045),(.411,.067),
                     (.397,.127),(.277,.197),(.214,.297),(.198,height-.341),
                     (.261,height-.271),(.309,height-.22),(.303,height-.117),(.0,height-.117)],
                    69,13,.013),I,GRAPHITE)
        for radius,y,h,finish in [(.441,.027,.039,STEEL),(.409,.091,.017,COPPER),
                    (.364,.13,.017,BRASS),(.231,.24,.059,STEEL),
                    (.261,height-.319,.023,COPPER),(.301,height-.233,.031,STEEL),
                    (.317,height-.171,.051,IVORY),(.324,height-.137,.013,BRASS)]:
            s.cyl((0.,y,0.),radius,h,finish,n=71)
        for a in np.arange(16)*tau/16.:
            with s.scope(Y(a)):
                s.link((.261,.119,0.),(.223,height-.251,0.),.017,CHROME,n=13)
                s.link((.313,.113,0.),(.182,height-.33,0.),.027,GRAPHITE,n=13)
                s.pipe([(.311,.091,.0),(.287,.191,.016),(.251,height-.391,.043),
                        (.283,height-.253,.073),(.317,height-.213,.073)],.009,COPPER)
                s.cyl((.367,.136,.0),.019,.037,STEEL,n=6)
                s.cyl((.367,.157,.0),.009,.008,OIL,n=6)
        for a in np.arange(9)*tau/9.:
            # Overlapping pressed leaves from the socket down to the rib.
            with s.scope(Y(a)):
                s.link((.231,height-.474,0.),(.237,height-.251,0.),.069,IVORY,n=19)
                s.add(ball(17,9),T(.231,height-.476,0.)@S(.067,.097,.069),IVORY)
                s.cyl((.297,height-.491,.0),.013,.009,BRASS,Z(pi*.5),n=11)
                s.box((.299,height-.364,.0),(.011,.127,.013),GRAPHITE,.099)
        s.hoop((0.,height-.123,0.),.31,.0037,STEAM,I,n=71)

def pedestal(s):
    # The outer actuator terminates in a gimballed shoulder. Porcelain scales
    # hinge apart to clear a row of exposed bronze tendons under the elbow.
    p=(1.03,-.036,0.)
    joint=T(p)@X(pi/2)
    s.add(ball(41,23),T(p)@S(.214,.196,.183),GRAPHITE)
    for r,start,end,surf in [(.108,.403,.57,IVORY),(.117,.523,.55,BRASS),
                             (.113,.567,.678,STEEL),(.128,.648,.761,GRAPHITE),
                             (.134,.72,.739,STEAM),(.143,.766,.977,IVORY)]:
        s.cyl(((start+end)/2,.0,0.),r,end-start,surf,Z(pi/2),n=47)
    for i in range(24):
        a=tau*i/24
        l=.72-.032*cos(3*a)
        u,vv=cos(a),sin(a)
        s.link((.621,.107*u,.107*vv),(l,.129*u,.129*vv),.009,COPPER if i%2 else STEEL,9)
        s.link((.732,.124*u,.124*vv),(.897,.149*u,.149*vv),.005,CHROME,9)
    for side in (-1,1):
        for r,z,t,m in [(.187,.147,.06,STEEL),(.169,.173,.038,GRAPHITE),(.15,.193,.026,BRASS),
                        (.129,.206,.037,OIL),(.107,.217,.024,STEEL),(.084,.226,.018,IVORY),
                        (.058,.235,.012,GRAPHITE),(.036,.246,.01,STEAM)]:
            s.add(drum(56,.046),joint@T(y=side*z)@S(r,t,r),m)
        bolts=[joint@Y(t)@T(.157,side*.202,0.)@S(.007,.018,.007) for t in np.arange(18)*tau/18]
        s.add(drum(6,.015),bolts,CHROME)
    for j in range(9):
        x=1.124+.023*j
        s.pipe([(x,-.062,.081),(x+.071,-.26,.076),(x+.27,-.389,.118),
                (x+.418,-.419,.121),(x+.691,-.471,.134)],.012,BRASS if j%2 else GRAPHITE,8)
    for i in range(2):
        s.link((1.04,-.11,.082-.164*i),(1.541,-.387,.11-.22*i),.071,IVORY,21)
        s.link((1.17,-.28,.071-.142*i),(1.571,-.492,.094-.188*i),.033,STEEL,18)
    s.add(ball(36,21),T(1.63,-.389,0.)@S(.37,.309,.341),GRAPHITE)
    for k in (-1,1):
        for j in range(4):
            x=.797+.047*j
            with s.scope(T(x,.0,k*.1377)):
                s.cyl((0.,0.,0.),.011,.023,GRAPHITE,X(.5*pi),n=7)
                s.cyl((0.,0.,k*.011),.005,.007,BRASS,X(.5*pi),n=6)
        for a in np.arange(12)*tau/12.:
            s.add(cube(.088),joint@Y(a)@T(.132,k*.212,0.)@S(.031,.013,.008),STEEL)
        for i in range(3):
            s.pipe([(1.137,-.111,(.114+.021*i)*k),(1.246,-.291,(.187+.023*i)*k),
                    (1.51,-.387,(.213+.027*i)*k),(1.696,-.491,.073*k)],
                    .017,COPPER if i==1 else GRAPHITE,13)
    for j in range(9):
        s.add(rim(.042,47,7),T(1.63,-.47+j*.021,0.)@S(.341+.01*sin(pi*j/9)),COPPER if j%3 else STEEL)

@lru_cache(1)
def assembly():
    s=Scene()
    # The flower and sprung retainers have the same dimensions here
    # as on the hand at the preceding cut.
    with s.scope(WRIST):
        cradle(s)
        # The previous macro insert uses a long studio shaft behind the
        # cuff. The wrist here terminates at the first bearing instead.
        s.items=[part for part in s.items
                 if not (np.ndim(part[1])==2 and part[1][2,3]>23.)]
        flower(s)
    with s.scope(BEARING):
        pedestal(s)
    foundation(s)
    c=SimpleNamespace(local=(5459.5-5345)/60.,u=114.5/115.,aux=np.zeros((8,4),'f'))
    c.aux[1,2]=1.
    transforms=[I]
    for parent,pose in s.transforms[1:]:
        transforms.append(transforms[parent]@(pose(c) if callable(pose) else pose))
    parts=[]
    for shape,m,material,index,extra in s.items:
        tag=material[7]
        if tag==463:
            layer=extra[0]
            material=mat(('b80627','b60a1a','bd0a23','a30615','ac0719','8c0114','9a0011','730611')[int(layer)],.011,.777,.107,.17,463)
        elif tag==465:
            material=mat('ffce56',0,.47,.77,.24,465)
        parts.append((shape,transforms[index]@v(m),material,extra))
    return parts

def add(s):
    for shape,m,material,extra in assembly():
        s.add(shape,ARM_MOUNT@v(m),material,extra=extra)
