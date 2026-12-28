"""A cross section through a ripe field and the machines that feed a city.

One metre is the common unit. The waving foreground head is mounted on
its own long culm. Behind it, the cutters, moving crop boundary, dust
origins, tyre rotation and reel timing all use the same local clock.
"""
from functools import lru_cache
from math import cos, sin, tau, pi

import numpy as np
from monument.geometry import Scene, ball, cube, drum, join, mat, ribbon, rim, surface, wheel
from monument.space import I,T,S,X,Y,Z,v,series,unit,bar,mix,smooth
from monument.particles import spray
from field_auto import Kit, casting, cubic

# Only the grain scene uses these finishes.
HUSK=mat('ddb05b',.017,.541,0,.61,535)
BRAN=mat('b87732',.011,.517,0,.31,536)
AWN=mat('efcb79',.061,.431,0,.43,537)
LEAF=mat('b39c47',.013,.587,0,.39,538)
SILK=mat('ffe3a3',.047,.491,0,.53,539)
STAND=mat('dfb45e',.017,.531,0,.473,456)
CULM=mat('ae8035',.019,.672,0,.471,457)
LOAM=mat('7f4e27',0,.93,0,.73,458)
BLACK=mat('1e2529',.61,.473,0,.63,540)
IRON=mat('424946',.733,.481,0,.77,540)
STEEL=mat('b7b7ab',.883,.279,0,.639,541)
BRASS=mat('d69853',.817,.299,0,.539,541)
PLATE=mat('cec3a7',.319,.389,0,.59,542)
RED=mat('af3c1b',.213,.441,0,.679,542)
DEEP=mat('6a2818',.179,.521,0,.719,542)
GOLD=mat('e3963b',.273,.453,0,.61,542)
GLASS=mat('193541',.77,.091,0,.27,543)
RUBBER=mat('101417',.053,.713,0,.77,544)
BULB=mat('ffdea4',.061,.31,5.71,.1,545)
AMBER=mat('ff852c',.09,.29,3.19,.1,545)
LIDAR=mat('94edff',.09,.29,4.7,.1,545)
STRIPE=mat('e9a23c',.17,.399,0,.73,546)
GRAIN=mat('cd9447',.01,.687,0,.41,547)
SIDE=Z(-pi*.5)
FRONT=X(pi*.5)

# All nine machines advance along +Z. Each header spans 12.641 m. The
# pitch angle drives the entire pan about its throat, including the two
# bearing centres and the rod ends. The cylinder eyes remain on the cab.
OFFSET=-.387
LANE=13.417
START=-22.619
TRAVEL=2.97
STEP=10.871
HUB=1.793
DRUM=6.131
REEL=.737
PIVOT=(.0,1.861,2.537)
SPEED=TRAVEL*1.173/REEL
ROOT=(-.931,.0,.081)


def tangent(d):
    y=unit(v(d))
    x=unit(np.cross(y,v([0.,0.,1.])))
    return np.column_stack((x,y,np.cross(x,y)))


def stalk(t):
    return T(ROOT)@Z(.071+.047*sin(3.21*t+.639)+.013*sin(9.71*t))@X(-.033+.031*sin(4.09*t))


def centre(t):
    return v((-.013-.037*t-.014*t*t,1.357+.129*t,
              -.043-.017*t+.011*t*t))


def quill(path,base,tip,n=5):
    m=len(path)
    return ribbon(path,np.linspace(base,tip,m),n)


def husk(k,pose,length,radius,phase,detail,side,beard):
    # A keeled lemma cups each kernel, thin enough to transmit the low sun.
    # Its two wing margins meet at the base of a tapering, curving awn.
    u=np.linspace(0.,1.,17 if detail else 6)[:,None]
    w=np.linspace(-1.,1.,19 if detail else 7)[None,:]
    taper=np.sin(.133+2.981*u)**.623*(1.17-.38*u)
    bend=radius*(.29*np.sin(pi*u)+.37*u*u)
    a=2.037*w
    x=bend+radius*taper*(np.cos(a)+.21*np.exp(-12.*np.abs(w)))
    y=u*length-.14*radius*w*w
    z=.973*radius*taper*np.sin(a)+.39*radius*u*u*side
    ribs=.027*np.cos(23.1*w+.51*np.sin(pi*u))
    x+=ribs*radius*taper
    sheet=surface(x,y,z)
    sheet.data[:,8]=np.broadcast_to(.517+.519*u+.061*abs(w),x.shape).ravel()
    k.add(sheet,pose,HUSK)
    if detail:
        for i in (0,5,9,13,18):
            p=np.column_stack([x[:,i],y[:,i],z[:,i]])
            k.add(quill(p,.000124 if i==9 else .000071,.000019,5),pose,SILK if i!=9 else HUSK)
        # The grain has a shallow longitudinal ventral groove and an
        # asymmetric brush at its upper end. The palea cradles its seam.
        a=np.linspace(.0,tau,21,endpoint=False)[None,:]
        h=np.linspace(.0,1.,15)[:,None]
        r=radius*np.sin(.043+3.031*h)**.617*(.861-.231*h)
        seam=np.exp(-17.*(np.cos(a)+1.))
        seed=surface(.217*radius+r*(np.cos(a)+.371*seam),length*(.029+.831*h),
                     r*np.sin(a)*.917,closed=True)
        k.add(seed,pose,BRAN,.711)
        # A much thinner fold wraps the inside of the grain.
        f=surface(-.081*radius-.93*radius*taper*np.cos(1.49*w),
                  y*.87,z*.871)
        k.add(f,pose,HUSK,.791)
        # Scruffy fibres break up the translucent edge instead of giving
        # the bracts a machined silhouette. They grow from measured points
        # on each folded surface, inclining in the direction of the tip.
        rng=np.random.default_rng(7741+phase*131+side)
        for j in range(13):
            row=rng.integers(6,len(u)-1)
            col=rng.choice([0,2,7,9,13,16,18])
            origin=v([x[row,col],y[row,col],z[row,col]])
            delta=v([rng.uniform(-.00031,.00061),rng.uniform(.00049,.00219),
                     rng.uniform(-.00039,.00041)])
            k.add(quill([origin,origin+delta*.43+v([.000093,.0,.0]),origin+delta],
                         .000043,.000009,3),pose,SILK,.811)
        if side:
            m=pose@T(.0,length*.856,.0)@Z(-.181)
            k.add(ball(7,5),m@S(.000611,.001891,.000711),BRAN)
    if beard:
        t=np.linspace(.0,1.,15 if detail else 5)
        start=v((x[-2,len(w[0])//2],y[-2,len(w[0])//2],z[-2,len(w[0])//2]))
        off=beard*np.column_stack((.119*t-.277*t*t,.971*t,
                         side*(.091*t+.09*t*t)+.079*np.sin(.717*t+phase)*t))
        k.add(quill(start+off,.000291,.000063,7 if detail else 3),pose,AWN)


def ear(full=True):
    k=Kit(2 if full else 0)
    rng=np.random.default_rng(413)
    curve=np.array([centre(u) for u in np.linspace(.0,.967,21)])
    k.add(quill(curve,.00271,.00071,11),I,LEAF)
    # Opposite ranks along the rachis. The terminal spikelets are smaller,
    # thinner and closer to the axis. Several florets nest on every joint.
    for i in range(19):
        u=(i+rng.uniform(-.11,.11))/19.
        size=(1.-.411*u**3)*rng.uniform(.93,1.071)
        tangent_y=centre(u+.017)-centre(u-.017)
        frame=T(centre(u))
        frame[:3,:3]=tangent(tangent_y)
        frame=frame@Y((i%2)*pi+.411+.231*sin(i*1.917)+.217*sin(u*4.371)+rng.normal(.0,.131))
        tilt=.477-.263*u+rng.uniform(-.103,.103)
        for side in (-1,1,0):
            scale=.91 if side else 1.141
            pose=frame@T(.001*(1+int(side==0)),.00141*int(side==0),.00127*side)
            pose=pose@Y(-.311*side)@Z(-tilt-.127*int(side==0))@X(.091*side)
            length=size*scale*rng.uniform(.0193,.0261)
            width=.004391*size*rng.uniform(.831,1.193)
            beard=rng.uniform(.027,.069)*(.81+.37*u) if side or i%3 else .0
            husk(k,pose,length,width,i,full,side,beard)
            if full and side:
                # Slender, silver marginal bristles catch the light obliquely.
                p=cubic((.021*width,.0,side*.091*width),(.0,.011,side*.0067),
                        (.0009,.019,side*.0057),(.002,.033,side*.0031),11)
                k.add(quill(p,.00019,.000019),pose,SILK)
        if full:
            # Glumes project from the base on either flank. Each clasps
            # two florets and folds back along a raised midrib.
            for way in (-1,1):
                u0=np.linspace(.0,1.,15)[:,None]
                w0=np.linspace(-1.,1.,13)[None,:]
                r=.0049*size*np.sin(.061+2.99*u0)**.731
                ridge=.51+.137*np.cos(13.71*w0)+.37*np.exp(-17.*abs(w0))
                x0=.0031*np.sin(pi*u0)+r*w0+.0071*u0
                y0=.0211*size*u0-.0007*abs(w0)
                z0=way*(r*(1.17-.43*w0*w0+.271*ridge)+.0027*u0)
                covering=surface(x0,y0,z0)
                covering.data[:,8]=np.broadcast_to(.363+u0*.599,x0.shape).ravel()
                k.add(covering,frame,HUSK)
                edge=np.stack([x0[:,6],y0[:,6],z0[:,6]],axis=1)
                k.add(quill(edge,.000193,.000037),frame,SILK)
                tip=edge[-1]
                extra=v([.00083,.0071*size,.00071*way])
                k.add(quill([tip,tip+extra*.47,tip+extra],.000121,.000017),frame,AWN)
            k.add(ball(11,7),frame@S(.00391*size,.00413,.00373*size),LEAF,.711)
    stem=np.linspace(.0,1.,37)
    path=np.column_stack([-.013*stem**19,1.357*stem,-.043*stem**2.91])
    k.add(quill(path,.00491,.00251,19),I,LEAF)
    for h in (.33,.716,1.071):
        k.cylinder((-.013*(h/1.357)**19,h,-.043*(h/1.357)**2.91),.00431,.009,HUSK,b=.117)
    for i,h in enumerate((.479,.786,1.051)):
        u=np.linspace(.0,1.,27)[:,None]
        w=np.linspace(-1.,1.,11)[None,:]
        r=.014*np.sin(.01+3.121*u)**.519
        x=.417*u**1.73+.017*np.sin(7.*u)
        y=.557*u-.449*u**2.317+.007*np.sin(17.*u)+.311*r*abs(w)
        z=.031*np.sin(9.*u)+r*w
        k.add(surface(x,y,z),T(-.013*(h/1.357)**19,h,-.043*(h/1.357)**2.91)@Y(i*2.319+.23),LEAF)
    return k.pack()


def install(s,parts,m=I):
    for mesh,skin in parts:
        s.add(mesh,m,skin)


def spikelet(lod):
    # Keep a notched outline and individual barbs beyond the close row.
    t=np.linspace(.0,.953,7 if lod==2 else 4)[:,None]
    x=.041*t*t
    z=.019*t
    if lod:
        stem=ribbon(np.column_stack([x,t,z]),.0049,4 if lod==2 else 3)
    else:
        stem=surface(x+v([-.021,.021]),t,z)
    parts=[stem]
    head=[]
    if lod:
        for sign in (-1,1):
            u=np.linspace(.0,1.,7 if lod==2 else 3)[:,None]
            w=np.array([-.019,.019])[None,:]*np.sin(.031+3.07*u)**.613
            parts.append(surface(sign*.179*u**1.117+.011,.31+.19*(sign+1)+.51*u-.29*u**2.93,
                                 .049*np.sin(u*4.7)+w))
    if lod==2:
        for j in range(14):
            sign=1 if j%2 else -1
            q=j/14
            m=T(.043+.046*q,.917+.151*q,.017)@Z(-.29)@Y(.191 if sign==1 else pi+.19)
            u=np.array([.0,.41,.81,1.])[:,None]
            w=np.array([-.96,.0,.96])[None,:]
            r=.0141*np.sin(.13+2.91*u)**.679*(1.-.317*q)
            head.append(surface(.013*u+r*(1.-w*w),.047*u,r*w).place(m))
            awn=surface(.011+v([-.00093,.00093])[None,:],
                        v([.039,.039+.081+.029*cos(j)])[:,None],
                        v([.0,.037*sin(j)])[:,None])
            head.append(awn.place(m@Z(-.113)))
        a=np.arange(4)*tau/4
        t=np.linspace(.0,1.,11)[:,None]
        r=(.011+.004*np.cos(t*27.17))*np.sin(.221+2.911*t)**.639
        head.append(surface(.042+.047*t+r*np.cos(a),.911+.187*t,.017+r*np.sin(a),closed=True))
    else:
        t=np.linspace(.0,1.,8 if lod else 4)[:,None]
        r=(.023 if lod else .041)*np.sin(.211+2.819*t)**.543
        a=np.arange(4 if lod else 3)*tau/(4 if lod else 3)
        head.append(surface(.042+.047*t+r*np.cos(a),.887+.213*t,.017+r*np.sin(a),closed=True))
        if lod:
            for j in (-1,0,1):
                head.append(surface(v([-.0017,.0017])[None,:]+.086+.014*j,
                            v([1.051,1.164])[:,None],v([.01,.0])[:,None]))
    return [(join(*parts),CULM),(join(*head),STAND)]


def swath(s,terrain,hills):
    rng=np.random.default_rng(61731)
    with s.scope(lambda c:stalk(c.local)):
        install(s,ear())
    # Long-stemmed neighbours appear in front of the soft distant canopy.
    close=ear(False)
    for i in range(17):
        x,z=rng.uniform(-2.41,.671),rng.uniform(-1.333,-.29)
        h=rng.uniform(.819,.949)
        m=T(x,.0,z)@Y(rng.uniform(.0,tau))@S(h)
        with s.scope(lambda c,m=m,i=i:m@Z(.061*sin(4.37*c.local+i))@X(.079)):
            install(s,close)
    # Avoid cameras clipping the top of a stray ear during the macro
    # move. This short access path lies above the shorter foreground crop.
    for lod,outer,inner,num in [(2,(7.61,-12.17,1.437),None,11637),
                              (1,(17.17,-22.1,2.17),(7.61,-12.17,1.437),30937),
                              (0,(53.,-63.,4.11),(17.17,-22.1,2.17),56713)]:
        w,f,b=outer
        x=rng.uniform(-w,w,num)
        z=rng.uniform(f,b,num)
        if inner:
            keep=(abs(x)>inner[0])|(z<inner[1])|(z>inner[2])
            x=x[keep];z=z[keep]
        n=len(x)
        x+=.029*np.sin(2.41*z)-.019*np.cos(23.17*x)
        y=.011+.027*np.cos(x*7.+z*.311)
        height=1.073+.064*rng.normal(size=n)+.039*np.sin(1.61*x+2.17*z)+.039*np.sin(7.13*x)
        height=np.clip(height,.791,1.281)
        pocket=np.sqrt((x+1.)**2+(z-.211)**2)
        height=np.minimum(height,1.031+.171*pocket)
        # Outside the cutting sweep only the cut stems can be seen.
        lane=np.rint((x-OFFSET)/LANE)
        left=np.abs(x-OFFSET-lane*LANE)
        alive=(z>START-STEP*abs(lane)+5.811)|(left>5.63)
        m=series(np.column_stack([x,y,z]),height,rng.uniform(0,tau,n))
        extra=rng.uniform(.0,1.,(n,4))
        for mesh,skin in spikelet(lod):
            if skin==STAND:s.add(mesh,m[alive],skin,extra=extra[alive])
            else:s.add(mesh,m,skin,extra=extra)
    a=np.linspace(-1.,1.,427)[None,:]
    b=np.linspace(.0,1.,339)[:,None]
    x=a*(12.+397.*a*a)
    z=13.-b*(19.+487.*b)
    d=np.hypot(x,z)
    contour=terrain(x,z,413,31.)
    relief=np.maximum(.0,d-38.)*.013*contour
    y=.063+.027*np.sin(x*6.79)+.047*terrain(x,z,731,1.21)
    y+=np.clip((d-37.)*.027,.0,1.)*.47+relief
    # The crop terraces are level under the working rows. Keep the
    # hills only beyond the machinery and keep a fine weathered grade.
    lane=np.rint((x-OFFSET)/LANE)
    depth=z-(START-STEP*abs(lane))
    flat=np.clip(np.minimum(depth+21.,31.-depth)/7.,.0,1.)
    y=y*(1.-flat)+(.061+.0027*np.sin(x*5.31+z*.37))*flat
    s.add(surface(x,y,z),I,LOAM)
    hills(s,True)


def loft(k,sections,skin,x0=.0,n=None):
    """Rounded section tooling. Each ring gives elevation, half breadth,
    half depth, longitudinal station and corner shape of the pressed shell."""
    theta=np.linspace(0.,tau,n or (17,35,67)[k.lod],endpoint=False)[None,:]
    y,w,d,z,e=v(sections).T[:,:,None]
    def power(a):return np.sign(a)*np.abs(a)**e
    x=x0+w*power(np.cos(theta))
    z=z+d*power(np.sin(theta))
    k.add(surface(x,y,z,closed=True),I,skin)


def lens(k,m,r,lamp):
    k.add(drum(19,.091),m@S(r,.77*r,r),BLACK)
    k.add(wheel(.819,23),m@T(y=.387*r)@S(.937*r,.147*r,.937*r),STEEL)
    k.add(ball(17,7),m@T(y=.431*r)@S(.717*r,.231*r,.717*r),lamp)


def service_deck(k):
    # The hopper lid and actuator enclosure are pressed skins on an
    # exposed skeleton. The line of standing-seam stiffeners carries
    # through to the platform below, above the wheel clearance.
    x0=-.241
    loft(k,[(4.709,2.211,1.681,2.061,.47),(4.741,2.229,1.697,2.073,.47),
            (4.779,2.211,1.683,2.071,.47)],IRON,x0)
    loft(k,[(4.813,2.209,1.631,2.081,.47),(4.876,2.149,1.591,2.079,.46),
            (4.891,2.123,1.587,2.079,.46)],RED,x0)
    for way in (-1,1):
        m=T(x0+way*1.317,4.963,2.171)
        k.add(cube(.129,1),m@S(.919,.117,1.671),BLACK)
        for j in range(13):
            k.add(cube(0),m@T(.0,.071,-.699+j*.117)@X(-.317)@S(.813,.057,.091),IRON)
        for z in (1.517,2.731):
            k.bolt(T(x0+way*1.769,5.011,z),.061,STEEL)
        # Recessed strip of driving lights and its ribbed shield.
        for j in range(9):
            x=x0+way*(.147+.129*j)
            k.box((x,4.637,3.639),(.109,.041,.117),BULB if j%4 else BLACK,.069)
        p0=(x0+way*1.887,4.531,2.797)
        arc=cubic(p0,(x0+way*2.311,4.197,2.57),
                  (x0+way*2.173,3.937,1.171),(x0+way*1.873,3.611,1.177))
        k.hose(arc,.051,RUBBER)
        # Hard cases with access panels behind the drop-down ladder.
        x=way*3.077
        for j in range(4):
            z=-3.117+1.231*j
            k.box((x,2.979,z),(.193,.773,1.131),DEEP,.071)
            k.box((x+.101*way,3.119,z),(.061,.337,.891),IRON,.071)
            for l in range(8):
                k.box((x+.16*way,3.121,z-.363+.107*l),(.041,.231,.063),BLACK,.043,rot=X(.191))
            for z0 in (-.431,.431):
                k.bolt(T(x+.149*way,2.793,z+z0)@Z(-way*pi*.5),.041,STEEL)
        for j in range(7):
            z=-3.173+.391*j
            x=way*2.681
            k.beam((x-way*.071,4.331,z),(x+way*.047,5.531,z),.081,.151,RED)
            k.rail((x,4.371,z),(x+way*.113,5.437,z),.031,STEEL)
        # A castellated cap on each intake and a high-pressure return hose.
        x=way*2.901
        for j in range(19):
            a=Y(j*tau/19)
            k.add(cube(0),T(x,4.667,1.149)@a@T(x=.441)@S(.067,.141,.029),BLACK)
            k.add(cube(0),T(x,4.909,1.149)@a@T(x=.317)@S(.061,.117,.037),IRON)
        k.cylinder((x,5.057,1.149),.341,.057,BLACK)
        k.circle(T(x,5.087,1.149),.263,9,.027,STEEL)
        for i in range(2):
            q=cubic((x,4.311,1.631),(x+.371*way,4.437,1.643),
                    (x+.311*way,3.937,1.769),(x+.173*way,3.601,2.11))
            q[:,2]+=.119*i
            k.hose(q,.041,IRON if i else RUBBER)
            for j in (0,-2):k.rail(q[j],q[j+1],.059,BRASS,7)
        # Hinged cheek rails and the front air cleaner.
        for j in range(8):
            k.box((x,3.831,2.031+.127*j),(1.159,.063,.071),IRON,.079)
        for off in (-.537,.537):
            k.beam((x+off,3.031,3.169),(x+off,3.857,3.169),.093,.131,IRON)
            k.rail((x+off,3.217,3.241),(x+off,3.777,3.241),.029,STEEL)
        k.box((x,3.789,3.139),(1.331,.087,.371),PLATE,.127)
        # Offset inspection cover over the reduction gears, shoulder
        # fasteners and the basal seal of the glass.
        for ip in range(5):
            k.bolt(T(x-.381+.191*ip,3.773,3.317)@FRONT,.027,STEEL)
        k.box((x+way*.673,3.301,2.691),(.083,.579,.613),IRON,.091)
        m=T(x+way*.711,3.291,2.691)@Z(-way*pi*.5)
        k.add(drum(27,.091),m@S(.229,.057,.229),BLACK)
        k.add(wheel(.739,23),m@T(y=.037)@S(.209,.037,.209),STEEL)
        k.circle(m@T(y=.067),.183,7,.029,IRON)
        k.bolt(m@T(y=.049),.091,BRASS)
        for item in range(11):
            a=.21+.109*item
            h=3.477+.071*sin(a)
            x1=way*1.93*cos(a)**.481+x0
            z1=2.131+1.273*sin(a)**.481
            k.add(drum(7,.0),T(x1,h,z1)@Y(way*(pi*.5-a))@FRONT@S(.017,.041,.017),STEEL)
        # Intake power takeoff below the cab.
        x=1.617*way
        for j in range(4):
            q=cubic((x+.071*j*way,2.96,2.917),(x+.337*way,2.741,3.539),
                    (x+.517*way,2.227,3.11),(x-.171*way,2.151,2.917))
            q[:,2]-=j*.071
            k.hose(q,.049,RUBBER if j else BRASS)
        k.rail((x,2.281,3.461),(x,2.981,3.341),.091,IRON)
        for y in (2.319,2.677,2.917):
            k.cylinder((x,y,3.411),.107,.097,STEEL)
    # A segmented dust cowl protects the optical array.
    k.box((x0,3.193,3.523),(2.719,.319,.189),BLACK,.113)
    k.box((x0,3.347,3.563),(2.977,.067,.381),PLATE,.093)
    for j in range(21):
        x=x0-1.231+.1231*j
        k.box((x,3.169,3.631),(.067,.137,.039),STEEL if j%4 else BRASS,.11)
    lens(k,T(x0,3.213,3.667)@FRONT,.147,LIDAR)
    for j in range(8):
        x=x0-.783+.223*j
        k.bolt(T(x,4.817,3.707)@FRONT,.023,IRON)


def wing_service(k,side):
    # Counterbalance truss and flexible control loom between the intake
    # case and the outboard bearing. This whole section moves with the pan.
    sign=side
    x=side*5.961
    m=Z(-sign*pi*.5)
    for i in range(3):
        q=cubic((sign*2.417,2.117,3.417),(sign*2.819,3.017,3.147),
                (sign*4.091,2.917,3.867),(sign*5.817,1.913,3.437))
        q[:,1]+=.071*i-.157
        q[:,2]-=.57+.081*i
        k.hose(q,.047,IRON if i==0 else RUBBER)
        k.rail(q[-2],q[-1],.061,BRASS,7)
    link=[(1.617,2.071),(2.279,2.491),(3.247,2.831),(4.137,2.713),
          (5.631,2.073),(5.731,1.917),(5.371,1.871),(3.791,2.371),(2.881,2.171)]
    cut=[(2.341,2.34),(3.251,2.711),(3.931,2.631),(4.711,2.293),
         (3.733,2.531),(3.131,2.41)]
    k.add(casting(link,.161,.027,[cut]),T(z=2.981)@S(sign,1.,1.),IRON)
    k.rail((sign*3.237,2.811,3.071),(sign*5.419,2.011,3.071),.057,STEEL,11)
    for j in range(9):
        x1=sign*(3.571+.227*j)
        k.bolt(T(x1,2.634-.077*j,3.077)@FRONT,.027,BRASS)
    # Final drive casing and guard. A ring of exposed fasteners gives the
    # passing end of the reel a focus as the camera travels past it.
    plate=[(4.157,1.051),(4.227,1.463),(4.857,1.873),(5.739,2.117),
           (6.211,2.161),(6.331,1.371),(5.217,.991),(4.619,.881)]
    k.add(casting(plate,.097,.027),T(x=x+sign*.137)@Y(-pi*.5),DEEP)
    for j in range(11):
        z=4.771+j*.091
        k.add(cube(.097,1),T(x+sign*.19,1.417+j*.031,z)@X(.409)@S(.073,.379,.043),IRON)
    k.add(rim(.019,51,7),T(x+sign*.194,HUB,DRUM)@m@S(.439),STEEL)
    for j in range(11):
        shaft=T(x+sign*.271,HUB,DRUM)@m@Y(tau*j/11)
        k.add(cube(.111,1),shaft@T(.291,.0,.0)@Y(.17)@S(.129,.051,.041),IRON)
    lens(k,T(x,.947,6.581)@FRONT,.077,AMBER)
    k.rail((x,.971,6.291),(x,.947,6.59),.097,BLACK)
    # Mounts on top of the feeder apron.
    for j in range(4):
        x1=sign*(2.371+j*.911)
        k.box((x1,2.103,3.437),(.543,.121,.359),IRON,.041)
        k.box((x1,2.167,3.449),(.479,.033,.297),STRIPE)
        for d in (-.171,.171):k.bolt(T(x1+d,2.197,3.461),.027,STEEL)


def boom(k):
    # The unloading screw folds to port, protecting the mouth with
    # a rubber bellows. The concentric external bands are real couplings.
    a,b=v((-3.219,5.113,-3.11)),v((-5.079,5.973,2.117))
    k.cylinder((-3.079,4.133,-3.071),.433,2.37,DEEP,b=.093)
    for h in (3.191,3.713,4.719,5.107):
        k.cylinder((-3.079,h,-3.071),.479,.143,IRON,b=.071)
    k.rail(a,b,.297,RED,13 if k.lod==0 else 31)
    k.add(ball(17,11),T(b)@S(.319),RED)
    for t in (.037,.193,.231,.651,.723,.81,.939):
        k.rail(a+(b-a)*t,a+(b-a)*(t+.017),.331,IRON if t<.7 else STEEL,17)
    k.cylinder(b-v([0.,.451,0.]),.287,.971,BLACK,b=.057)
    for j in range(6):
        k.cylinder(b-v([.0,.307+.097*j,.0]),.323,.043,RUBBER)
    k.cylinder(b-v([0.,.947,0.]),.327,.101,GOLD)
    k.rail((-2.619,3.447,-2.61),a+.673*(b-a),.081,STEEL)
    k.rail((-2.619,3.447,-2.61),mix(v([-2.619,3.447,-2.61]),a+.673*(b-a),.651),.141,BLACK)
    if k.lod:
        for i in range(2):
            path=cubic((-3.271,3.221,-2.87),(-3.79,4.07,-2.241),
                       (-3.81,5.017,-2.419),a+.211*(b-a)+v([.0,.061*i,.0]))
            k.hose(path,.041,BLACK if i else BRASS)
        for t in (.49,.52,.56):
            k.rail(a+(b-a)*t,a+(b-a)*(t+.011),.313,GOLD,19)


def hopper(k):
    sections=[(3.851,1.739,1.039,-1.911,.47),(4.113,1.97,1.177,-1.911,.43),
              (5.417,2.673,1.817,-1.991,.357),(5.537,2.791,1.871,-1.997,.341),
              (5.634,2.797,1.873,-1.991,.349),(5.667,2.761,1.843,-1.991,.35),
              (5.657,2.631,1.741,-1.991,.35),(5.567,2.603,1.703,-1.991,.351),
              (4.031,1.771,1.017,-1.931,.419)]
    loft(k,sections,DEEP)
    for h,r,w,z,skin in [(4.31,2.117,1.317,-1.931,IRON),(4.41,2.153,1.383,-1.931,RED),
                         (5.191,2.61,1.731,-1.967,RED),(5.471,2.797,1.889,-1.993,BLACK),
                         (5.617,2.811,1.891,-1.991,PLATE)]:
        loft(k,[(h-.069,r-.071,w-.039,z,.36),(h-.041,r,w,z,.36),
                (h+.041,r+.021,w+.019,z,.36),(h+.083,r-.041,w-.041,z,.36)],skin)
    for sign in (-1,1):
        for j in range(5):
            k.beam((1.811*sign,4.179,-2.79+.449*j),(2.704*sign,5.471,-3.347+.681*j),
                   .103,.077,BLACK)
        if k.lod:
            for j in range(4):
                k.beam((1.973*sign,4.431,-2.737+.531*j),(2.531*sign,5.249,-3.017+.667*j),
                       .043,.037,STEEL)
    q=np.linspace(.001,1.,39 if k.lod else 9)[:,None]
    a=np.linspace(.0,tau,71 if k.lod else 21,endpoint=False)[None,:]
    x=q*2.519*np.cos(a)
    z=q*1.639*np.sin(a)
    rng=np.random.default_rng(3491)
    y=5.439+.487*(1.-q**1.331)+.061*np.sin(3.71*x+.761*z)+.039*np.sin(7.7*z)
    y+=rng.uniform(-.041,.033,y.shape)
    k.add(surface(x,y,z-1.991,closed=True),I,GRAIN)
    if k.lod==2:
        for j in range(219):
            i=rng.integers(8,len(q))
            h=rng.integers(71)
            m=T(x[i,h],y[i,h],z[i,h]-1.991)@Y(j*2.39)
            k.add(ball(5,3),m@S(.043,.021,.027),GRAIN)


def canopy(k):
    # A wraparound smoked optical canopy, recessed under a deep weather
    # visor. The little scanning lens sits on the longitudinal centreline.
    xc=-.241
    loft(k,[(3.039,1.281,.951,2.119,.483),(3.173,1.813,1.121,2.139,.471),
            (3.383,1.91,1.229,2.139,.471),(3.591,1.931,1.231,2.127,.471)],BLACK,xc)
    loft(k,[(3.499,1.79,1.191,2.121,.481),(3.601,1.911,1.239,2.117,.481),
            (3.791,1.969,1.314,2.097,.493),(4.537,2.007,1.43,2.049,.457),
            (4.671,1.979,1.371,2.019,.411),(4.717,1.84,1.213,2.0,.437)],GLASS,xc)
    for y in (3.519,3.583):
        loft(k,[(y,1.903,1.251,2.137,.487),(y+.047,1.937,1.277,2.137,.487),
                (y+.083,1.911,1.261,2.127,.487)],IRON if y<3.55 else STEEL,xc)
    loft(k,[(4.573,1.961,1.413,2.061,.471),(4.659,2.139,1.601,2.061,.473),
            (4.729,2.199,1.657,2.071,.461),(4.781,2.197,1.663,2.067,.46)],BLACK,xc)
    loft(k,[(4.757,2.219,1.661,2.077,.471),(4.871,2.173,1.597,2.079,.443),
            (4.981,1.841,1.327,2.037,.501),(5.023,1.319,1.117,1.973,.47),
            (5.031,.001,.001,1.971,.61)],PLATE,xc)
    k.box((xc,3.301,3.419),(1.671,.193,.231),IRON,.137)
    k.box((xc,3.271,3.547),(1.311,.123,.039),GLASS,.11)
    lens(k,T(xc,3.287,3.571)@FRONT,.103,LIDAR)
    for side in (-1,1):
        for a in (.339,.753,1.271):
            path=[]
            for h,w,d,z in [(3.471,1.951,1.291,2.131),(3.737,1.991,1.347,2.117),
                            (4.397,2.061,1.447,2.071),(4.693,2.097,1.457,2.051)]:
                path.append((xc+side*w*cos(a)**.477,h,z+d*sin(a)**.477))
            k.hose(path,.047 if a<1. else .027,IRON)
        lens(k,T(xc+side*1.591,4.711,3.561)@FRONT,.091,AMBER)
    x=xc+.691
    k.cylinder((x,5.067,1.76),.287,.153,IRON)
    for y,r,h,skin in [(5.177,.239,.131,BLACK),(5.311,.297,.149,GLASS),
                       (5.41,.331,.089,STEEL),(5.49,.207,.079,PLATE)]:
        k.cylinder((x,y,1.76),r,h,skin,b=.171)
    if k.lod:
        lens(k,T(x,5.307,2.057)@FRONT,.051,LIDAR)
        for j in range(3):
            x1=xc-1.09-.17*j
            k.cylinder((x1,5.231,.997),.039,.761+.113*j,IRON,n=9)
            k.cylinder((x1,5.613+.057*j,.997),.047,.057,AMBER,n=11)
        # Offset sweep arms park against the bottom rail.
        for j in range(2):
            x0=xc-1.027+j*1.231
            k.rail((x0,3.519,3.421),(x0+.527,3.747,3.451),.023,IRON)
            k.rail((x0+.117,3.677,3.451),(x0+1.091,3.839,3.489),.019,BLACK)
            k.cylinder((x0,3.541,3.429),.057,.091,IRON,FRONT,n=11)

def gallery(k,side):
    x=side*2.901
    # Recessed cheek with work lamps and individual aerofoil louvers.
    k.box((x,3.259,2.431),(1.331,.991,1.217),RED,.173)
    k.box((x,3.329,3.071),(1.139,.837,.219),BLACK,.129)
    for j in range(6):
        k.box((x,3.071+.073*j,3.217),(.971,.051,.131),IRON,.053,rot=X(-.41))
    for j in range(3):
        lens(k,T(x-.327+j*.327,3.573,3.201)@FRONT,.131 if j!=1 else .099,BULB if j!=1 else AMBER)
    k.cylinder((x,4.003,1.149),.477,1.447,IRON,b=.077)
    for y,r,h,skin in [(3.911,.49,.617,RED),(4.319,.514,.163,BLACK),(4.487,.411,.217,STEEL),
                       (4.701,.453,.17,IRON),(4.853,.311,.237,BLACK),(4.987,.413,.13,PLATE)]:
        k.cylinder((x,y,1.149),r,h,skin,b=.081)
    if not k.lod:return
    for j in range(11):
        k.cylinder((x,3.779+j*.057,1.149),.493,.017,IRON)
    path=cubic((x,4.61,.969),(x-.071*side,4.719,-.073),
               (x-.439*side,3.869,-.211),(x-.539*side,3.171,-.317))
    k.hose(path,.149,RUBBER,13)
    for j in (2,7,11,15):
        k.rail(path[j],path[j+1],.181,STEEL,17)
    k.box((x,3.391,.0),(1.31,.119,5.917),IRON,.037)
    for j in range(15):
        k.box((x,3.451,-2.761+j*.351),(1.117,.079,.297),BLACK,.053)
    edge=3.507*side
    for j in range(6):
        k.cylinder((edge,3.931,-2.611+j*.979),.033,.967,IRON,n=9)
    for y in (3.839,4.381):
        k.hose([(edge-.31*side,y,-2.73),(edge,y,-2.59),(edge,y,2.317),
                (edge-.13*side,y,2.469),(edge-.437*side,y,2.491)],.029,STEEL)
    if side>0:
        for z in (-1.691,-1.081):
            k.rail((3.749,.69,z),(edge,3.447,z),.059,IRON)
        for i in range(9):
            h=.691+i*.307
            k.rail((3.807-h*.091,h,-1.691),(3.807-h*.091,h,-1.081),.043,STEEL)
        # Folded footstep, hinge pins and a lower ladder stay between
        # the two wheel wells.
        for h in (.771,2.447,3.319):
            for z1 in (-1.691,-1.081):
                x1=3.817-h*.091
                k.rail((x1,h,z1),(1.389,h+.211,z1),.061,BLACK,11)
                k.cylinder((x1,h,z1),.093,.149,IRON,SIDE,n=17)
                k.bolt(T(x1+.073,h,z1)@SIDE,.067,BRASS)
        k.box((3.761,.673,-1.389),(.431,.073,.791),IRON,.071)
        k.box((3.761,.719,-1.389),(.391,.027,.69),STRIPE,.079)
        for z1 in (-1.691,-1.081):
            k.hose([(3.561,3.191,z1),(3.791,3.617,z1),(3.791,4.217,z1),
                    (3.731,4.331,z1),(3.517,4.331,z1)],.047,GOLD)
    for i in range(8):
        k.bolt(T(x-.473+i*.137,3.001,3.191)@FRONT,.019,BRASS)


@lru_cache(None)
def chassis(lod):
    k=Kit(lod)
    loft(k,[(.691,.961,2.673,-1.137,.519),(.891,1.277,3.261,-1.041,.419),
            (1.477,1.469,3.677,-.93,.389),(2.543,1.477,3.711,-.907,.39),
            (2.917,2.861,3.807,-.877,.371),(3.197,3.019,3.813,-.861,.37)],BLACK)
    loft(k,[(2.839,2.641,3.717,-.851,.47),(3.103,3.111,3.861,-.831,.423),
            (3.273,3.131,3.891,-.831,.419),(3.719,3.119,3.619,-.713,.479),
            (4.117,2.671,3.211,-.737,.513),(4.209,.011,.011,-.731,.691)],RED)
    canopy(k)
    if lod:service_deck(k)
    hopper(k)
    boom(k)
    for side in (-1,1):
        gallery(k,side)
        # Protective fender over each front tyre.
        a=np.linspace(-1.217,1.117,33 if lod else 9)[:,None]
        x=side*(2.341+v([-.861,-.739,.637,.739,.81])[None,:])
        r=v([1.397,1.531,1.577,1.541,1.349])[None,:]
        k.add(surface(x,1.477+np.cos(a)*r,.853+np.sin(a)*r),I,PLATE)
        for z,h in ((.853,1.393),(-2.731,1.011)):
            k.rail((.0,h,z),(side*2.291,h,z),.393,IRON,17)
        if lod:
            for angle in (-.913,-.479,.019,.423,.937):
                m=T(2.341*side,1.477,.853)@X(angle)
                k.add(cube(.117,1),m@T(y=1.537)@S(1.461,.083,.169),BLACK)
            for i in range(3):
                x=side*(1.521+.179*i)
                k.hose(cubic((x,2.917,2.869),(x,3.31,3.311),
                             (x,2.713,3.091),(x,2.109,2.613)),.031,RUBBER)
    # Flared throat in front of the elevator.
    k.box((.0,2.314,2.917),(3.771,1.417,.787),RED,.141,rot=X(-.19))
    k.box((.0,2.419,3.357),(3.171,.941,.193),BLACK,.077,rot=X(-.19))
    for i in range(12):
        k.box((-1.39+i*.251,2.479,3.47),(.093,.867,.143),IRON,.073,rot=X(-.19))
    return k.pack()


@lru_cache(None)
def tyre(lod):
    k=Kit(lod)
    # Unit radius including the tread, axle aligned with +Y. Handed,
    # rounded agricultural chevrons grip the ground as the wheels turn.
    k.spindle([(.331,-.409),(.709,-.403),(.846,-.36),(.927,-.297),
               (.938,.241),(.919,.321),(.861,.393),(.683,.439),
               (.49,.431),(.417,.341),(.409,.091),(.331,-.409)],RUBBER)
    k.cylinder((0.,.0,.0),.511,.661,IRON,b=.077)
    k.cylinder((.0,.351,.0),.427,.173,RED,b=.081)
    k.cylinder((.0,.427,.0),.331,.131,BLACK,b=.093)
    k.cylinder((.0,.483,.0),.197,.143,STEEL,b=.173)
    count=29 if lod else 19
    for i in range(count):
        m=Y(i*tau/count)
        for sign in (-1,1):
            k.add(cube(.137,1) if lod else cube(0),
                  m@T(.013,.161*sign,.949)@Z(-sign*.441)@S(.124,.377,.097),RUBBER)
    if lod:
        for h,r in ((.399,.781),(.437,.679),(.434,.581),(.491,.321)):
            k.add(rim(.019,37,5),T(y=h)@S(r),RUBBER if r>.5 else STEEL)
        k.circle(T(y=.499),.269,11,.039,STEEL)
        k.circle(T(y=.427),.437,17,.017,BRASS)
    return k.pack()


@lru_cache(None)
def auger(lod):
    # Two opposite helical flights converge on the feeder in the middle.
    k=Kit(lod)
    k.cylinder((.0,.0,.0),.269,11.71,IRON,SIDE,b=.017)
    for side in (-1,1):
        a=np.linspace(.0,tau*4.113,(49,103,179)[lod])[:,None]
        r=v([.251,.547,.547,.251])[None,:]
        x=side*(.579+a*.193+v([.0,.0,.041,.041])[None,:])
        y=r*np.cos(a)
        z=r*np.sin(a)
        k.add(surface(x,y,z),I,RED)
        k.hose(np.column_stack([x[:,1],y[:,1],z[:,1]]),.017,STEEL,5)
        for t in (1.19,3.713,5.039):
            k.cylinder((t*side,.0,.0),.297,.043,BLACK,SIDE)
    for j in range(7):
        m=X(tau*j/7)
        k.add(cube(.069,1),m@T(y=.339)@S(1.007,.191,.047),STEEL)
    return k.pack()


@lru_cache(None)
def carriage(lod):
    k=Kit(lod)
    # A snaking grain pan carries the material under the pick-up and up
    # to the mouth of the transverse auger. Bounds leave both drives clear.
    sidewall=[(3.043,.479),(3.511,.311),(6.671,.311),(6.711,.397),
              (6.191,.469),(4.311,.511),(4.071,.573),(3.741,.919),
              (3.703,1.379),(3.673,1.947),(3.311,2.097),(3.079,1.783)]
    for sign in (-1,1):
        m=T(x=sign*3.743)@Y(-pi*.5)
        k.add(casting(sidewall,4.223,.031),m,BLACK)
        k.box((sign*3.743,.571,3.417),(4.343,.413,.531),RED,.053)
        k.box((sign*3.743,.919,3.379),(4.349,.471,.417),DEEP,.071,X(-.271))
        k.box((sign*3.743,1.991,3.417),(4.327,.147,.471),RED,.041)
        k.box((sign*3.743,2.073,3.437),(4.329,.057,.379),STEEL,.037)
        k.box((sign*1.659,1.201,3.651),(.191,1.657,.241),RED,.073)
    k.box((.0,.383,5.119),(3.287,.127,2.974),BLACK,.067)
    k.box((.0,1.733,2.553),(3.197,.633,1.419),IRON,.073,X(.113))
    k.cylinder(PIVOT,.259,3.723,BLACK,SIDE)
    # Centre throat. The flexible flights feed into the inclined apron,
    # whose cleats carry the sheaves up the inside of the machine.
    k.box((.0,1.181,3.43),(3.067,1.84,.319),RUBBER,.061,X(-.31))
    for j in range(9):
        y=.471+j*.191
        k.box((.0,y,3.817-.061*j),(3.043,.061,.071),IRON,.073,X(-.311))
    if lod:
        for j in range(17):
            x=-5.547+.693*j
            if abs(x)<1.717:continue
            k.box((x,1.347,3.731),(.083,1.19,.119),DEEP,.041)
            k.bolt(T(x,1.873,3.811)@FRONT,.027,STEEL)
    # The long outside shoes part the stand and guard the outboard gears.
    for sign in (-1,1):
        if lod:wing_service(k,sign)
        shoe=sign*5.963
        plate=[(2.897,.46),(4.177,.179),(6.943,.189),(7.667,.427),
               (7.697,.547),(6.217,1.019),(4.819,1.629),(3.817,1.913),
               (3.019,1.719)]
        k.add(casting(plate,.277,.051),T(x=shoe)@Y(-pi*.5),RED)
        # A tapered polished crop divider with a rounded nose.
        y=v([.0,.111,.319,.417,.517,.61,.697,.793,.931,1.])[:,None]
        radius=.239*(1.021-y)**.671
        a=np.linspace(0,tau,27 if lod else 9,endpoint=False)[None,:]
        x=sign*(5.967+.037*y)+radius*np.cos(a)
        z=5.411+2.457*y
        h=1.211-.711*y+.977*radius*np.sin(a)
        k.add(surface(x,h,z,closed=True),I,PLATE)
        # Rear longitudinal pivot and links to the reel centre shaft.
        brace=[(3.167,1.811),(3.711,1.563),(5.951,1.591),(6.311,1.677),
               (6.379,1.871),(6.177,2.081),(3.731,2.267),(3.271,2.249)]
        window=[(4.047,1.811),(5.557,1.747),(5.677,1.913),(4.091,2.081)]
        k.add(casting(brace,.241,.027,[window]),T(x=shoe)@Y(-pi*.5),GOLD)
        k.rail((shoe,1.843,3.71),(shoe,1.827,6.073),.091,BLACK)
        k.rail((shoe,1.843,4.417),(shoe,1.827,5.571),.093,STEEL)
        for j in range(3):
            # Corrugated shield behind the final drive.
            z=4.997+.311*j
            k.box((sign*6.171,.673,z),(.093,.419,.247),IRON,.073)
            k.bolt(T(sign*6.231,.677,z)@Z(-sign*pi*.5),.041,STEEL)
        for j in range(23):
            m=T(shoe,HUB,DRUM)@X(tau*j/23.)@T(.0,.463,.0)
            k.add(cube(.079,1),m@S(.311,.049,.043),BLACK)
            if lod:
                k.add(cube(0),m@T(sign*.083,.029,.0)@S(.133,.011,.029),IRON)
        for y,z,r in [(1.167,4.427,.551),(1.791,3.773,.291),(HUB,DRUM,.467)]:
            k.cylinder((shoe,y,z),r,.387,IRON,SIDE,b=.061)
            k.cylinder((shoe+.183*sign,y,z),.841*r,.137,BLACK,SIDE,b=.073)
            k.cylinder((shoe+.253*sign,y,z),.661*r,.083,RED,SIDE,b=.073)
            k.cylinder((shoe+.309*sign,y,z),.313*r,.097,STEEL,SIDE,n=13)
            if lod:
                k.circle(T(shoe+.301*sign,y,z)@Z(-sign*pi*.5),.519*r,11,.067*r,STEEL)
                k.add(rim(.041,37,5),T(shoe+.244*sign,y,z)@SIDE@S(.719*r),BRASS)
        if lod:
            for j in range(4):
                x=sign*(5.981-.041*j)
                path=cubic((x,2.091,3.813),(x,2.519-.079*j,4.111),
                           (x,2.133,5.397),(x,2.039,6.011),19)
                k.hose(path,.021 if j else .037,RUBBER)
            for x in (4.031,5.297):
                k.rail((sign*x,2.107,3.417),(sign*(x+.167),2.431,3.437),.047,IRON)
                lens(k,T(sign*(x+.167),2.431,3.427)@FRONT,.121,AMBER)
            for i in range(8):
                k.bolt(T(6.11*sign,.441,3.881+.369*i)@Z(-sign*pi*.5),.043,STEEL)
    # Stationary pointed fingers. The moving knife runs immediately below.
    k.box((.0,.399,6.561),(11.647,.083,.231),IRON,.037)
    count=81 if lod else 43
    for j in range(count):
        x=(j-.5*(count-1))*(11.437/(count-1))
        m=T(x,.459,6.457)
        k.add(casting_finger(),m,STEEL)
        if lod==2:k.bolt(m@T(.0,.027,.059),.017,BLACK)
    return k.pack()


@lru_cache(None)
def casting_finger():
    # The guard is a wedge in plan, tapered in height at its working edge.
    # The sliding knife clears its underside by at least 6 mm.
    q=v([.0,.171,.419,.519])[:,None]
    w=v([.057,.069,.027,.003])[:,None]
    a=np.linspace(0.,tau,7,endpoint=False)[None,:]
    return surface(w*np.cos(a),.023*np.sin(a)-.059*q,q,closed=True)


@lru_cache(None)
def shear_bar(lod):
    k=Kit(lod)
    k.box((.0,.379,6.803),(11.417,.031,.141),BLACK)
    count=79 if lod else 41
    for j in range(count):
        x=(j-.5*(count-1))*(11.149/(count-1))
        k.add(casting_finger(),T(x,.389,6.735)@S(1.,.51,.41),BRASS)
    return k.pack()


SLATS=(-5.619,-4.213,-2.811,-1.403,.0,1.403,2.811,4.213,5.619)


@lru_cache(None)
def skeleton(lod):
    k=Kit(lod)
    k.cylinder((0.,.0,.0),.173,11.691,RED,SIDE,b=.019)
    if lod:
        # Split centre tube. Longitudinal stiffeners and the coupling
        # rings help the eye read the reel's angular speed.
        for bay,(x0,x1) in enumerate(zip(SLATS,SLATS[1:])):
            for p in (x0+.173,x1-.173):
                k.cylinder((p,.0,.0),.193,.037,IRON,SIDE,n=19)
                k.cylinder((p+.037,.0,.0),.181,.027,BRASS,SIDE,n=19)
            for j in range(3):
                m=T((x1+x0)*.5,.0,.0)@X(tau*j/3.+.419*bay)
                k.add(cube(.119,1),m@T(y=.171)@S(.936,.027,.047),DEEP)
                k.add(cube(0),m@T(y=.186)@S(.833,.013,.011),STEEL)
                if j==1:
                    k.add(cube(0),m@T(y=.197)@S(.219,.017,.043),GOLD)
    for x in SLATS:
        m=T(x,.0,.0)@SIDE
        k.cylinder((x,0.,.0),.261,.107,DEEP,SIDE,b=.047)
        k.cylinder((x+.067,.0,.0),.209,.057,BLACK,SIDE)
        k.add(wheel(.949,47 if lod else 19),m@S(.763,.073,.763),RED)
        if lod:k.add(rim(.017,41,5),m@S(.781),STEEL)
        for j in range(6):
            bat=T(x,.0,.0)@X(tau*j/6)
            k.add(cube(0),bat@T(y=.423)@S(.061,.56,.091),IRON)
            k.add(cube(0),bat@T(.0,.459,.093)@X(-.297)@S(.053,.619,.059),RED)
            k.add(drum(11,.039),bat@T(y=REEL)@SIDE@S(.081,.091,.081),DEEP)
            if lod==2:
                k.add(drum(7,.0),bat@T(.051,REEL,.0)@SIDE@S(.041,.033,.041),STEEL)
    return k.pack()


@lru_cache(None)
def rake(lod):
    k=Kit(lod)
    k.cylinder((.0,.0,.0),.047,11.363,BLACK,SIDE,n=11)
    k.box((.0,-.041,.0),(11.173,.073,.051),RED)
    for x0,x1 in zip(SLATS,SLATS[1:]):
        for x in np.linspace(x0+.127,x1-.127,10 if lod else 5):
            if lod:
                tooth=cubic((x,-.013,.0),(x,-.147,.017),
                            (x,-.317,.033),(x,-.461,-.139),7)
                k.hose(tooth,.0097,STEEL,5)
                k.cylinder((x,-.041,.0),.023,.117,BRASS,n=6)
            else:
                k.rail((x,-.041,.0),(x,-.459,-.091),.017,STEEL,4)
    return k.pack()


@lru_cache(None)
def damper(lod,rod):
    k=Kit(lod)
    if rod:
        k.cylinder((0.,-1.071,.0),.087,2.071,STEEL,b=.017)
        k.cylinder((0.,-.157,.0),.137,.179,IRON,b=.037)
    else:
        k.cylinder((0.,1.129,.0),.139,2.197,DEEP,b=.019)
        for y,r,h,skin in [(.311,.179,.231,IRON),(.591,.161,.141,BRASS),
                           (1.333,.161,.151,IRON),(2.117,.181,.227,BLACK)]:
            k.cylinder((.0,y,.0),r,h,skin,b=.067)
        for z in (-.139,.139):
            k.rail((.0,.317,z),(.0,2.119,z),.031,STEEL)
        if lod:
            for j in (0,1):
                k.hose(cubic((.121,.411,.0),(.241,.611,-.091),
                             (.319,1.117,.041*j),(.129,1.917,.057*j)),.019,RUBBER)
    k.cylinder((0.,.0,.0),.207,.357,IRON,SIDE)
    k.cylinder((0.,.0,.0),.139,.431,STEEL,SIDE,n=11)
    return k.pack()


def head_angle(t,index):
    return .0171*sin(3.117*t+index)+.0081*sin(6.17*t+index*.417)


@lru_cache(144)
def head(t,index):
    return T(PIVOT)@X(head_angle(t,index))@T(-v(PIVOT))


def strut(t,index,side,rod):
    p=v([side*3.017,3.367,2.547])
    q=(head(t,index)@v([side*5.941,1.911,4.627,1.]))[:3]
    m=bar(p,q)
    m[:3,1]=unit(m[:3,1])
    m[:3,3]=q if rod else p
    return m


def teeth(t,index,phase):
    a=t*SPEED+.537*index+phase
    # Eccentric bats counter-rotate so the tips point down on entry and
    # release the strand as the reel lifts away on its back stroke.
    return T(.0,HUB+REEL*cos(a),DRUM+REEL*sin(a))@X(.057+.117*cos(a))


def sheaves(s,index):
    # Short clumps of cut stalks ride the pan. A single time parameter
    # follows each clump from the cutting edge to the underside of the screw.
    rng=np.random.default_rng(85577+index)
    n=2217 if not index else 691
    x=rng.uniform(-5.511,5.511,n)
    origin=np.column_stack([x,np.full(n,.481),np.full(n,6.817)])
    m=series(origin)
    extra=rng.uniform(.0,1.,(n,4))
    straw=[]
    for j in range(4):
        x1=rng.uniform(-.041,.041)
        path=cubic((x1,.0,.0),(x1+.017,.027,-.121),
                   (x1-.019,.053,-.231),(x1+.043,.059,-rng.uniform(.279,.427)),5)
        straw.append(quill(path,.0049,.0021,3))
    s.add(join(*straw),m,mat('d6a64f',.03,.651,0,.37,548),extra=extra)


def combine(s,lod,index):
    install(s,chassis(lod))
    for side in (-1,1):
        for z,h,r,x in ((.853,1.393,1.347,2.341),(-2.731,1.011,.961,2.271)):
            with s.scope(lambda c,z=z,h=h,r=r,x=x,sign=side:
                         T(x*sign,h,z)@X(TRAVEL*c.local/r)@Z(-sign*pi*.5)@S(r)):
                install(s,tyre(lod))
        for rod in (True,False):
            with s.scope(lambda c,way=side,moving=rod:strut(c.local,index,way,moving)):
                install(s,damper(lod,rod))
    with s.scope(lambda c:head(c.local,index)):
        install(s,carriage(lod))
        if lod:sheaves(s,index)
        install(s,shear_bar(lod),lambda c:T(x=.071*sin(43.071*c.local+index)))
        with s.scope(lambda c:T(.0,1.167,4.427)@X(7.617*c.local+.73*index)):
            install(s,auger(lod))
        with s.scope(lambda c:T(.0,HUB,DRUM)@X(SPEED*c.local+.537*index)):
            install(s,skeleton(lod))
        for j in range(6):
            with s.scope(lambda c,phase=tau*j/6:teeth(c.local,index,phase)):
                install(s,rake(lod))


def harvest_field(terrain,hills):
    s=Scene()
    swath(s,terrain,hills)
    for i in range(-4,5):
        x=OFFSET+LANE*i
        z=START-STEP*abs(i)
        with s.scope(lambda c,x=x,z=z:T(x,0.,z+TRAVEL*c.local)):
            combine(s,2 if not i else 1 if abs(i)==1 else 0,i)
        if abs(i)<3:
            origin=4066./60.
            # Seed cases ejected at the moving teeth keep the launch
            # velocity of the line, then arc back down into cut straw.
            shell=spray(s,6891 if not i else 2611,at=origin-.71,span=4.27,mode=1,
                        pos=(x,1.091,z+6.563),spread=(5.641,.137,.157),vel=(.79,2.77,3.319),
                        variation=(.63,1.131,.77),g=(.04,-8.171,-.13),
                        color=(2.491,1.117,.321),r=.0073,life=.827,seed=421+i)
            shell[:,2]+=TRAVEL*(shell[:,3]-origin)
    for j in range(2):
        spray(s,1863,pos=(.0,1.913,-6.71+5.*j),spread=(8.,1.31,5.6),vel=(1.87,.31,.31),
              variation=(.61,.39,.61),g=(.0,-.146,.21),color=(2.913,1.373,.441),r=.0047,life=2.631,seed=711+j)
    return s


def harvest_lens(c):
    u,t=c.u,c.local
    reveal=smooth(.091,.619,u)
    passing=smooth(.279,1.217,u)
    lift=smooth(.243,1.171,u)
    # First travel with the stalk. As the ear slips below the frame,
    # pull focus through the field to the advancing reel, then climb.
    near=(stalk(t)@np.r_[centre(.611),1.])[:3]
    eye=v((near[0]+.119-.23*u+.351*reveal+9.77*passing,
           near[1]-.029+.531*reveal+4.63*lift,
           near[2]+.413+.491*reveal-2.491*passing))
    aim=near+v((.019,.003,.0))
    mid=v((-.33+.67*lift,2.211+.397*lift-.391*passing,START+TRAVEL*t+4.291))
    a=unit(aim-eye)
    a[1]=max(a[1],-.019)
    b=unit(mid-eye)
    glance=smooth(.011,.379,u)
    aim=eye+unit(a*(1.-glance)+glance*b)
    close=max(.137,float(np.dot(near-eye,aim-eye)))
    far=float(np.linalg.norm(mid-eye))
    rack=smooth(.114,.351,u)
    focus=close*(far/close)**rack
    fov=29.71+12.71*reveal+9.37*passing
    c.camera(eye,aim,fov+19.*c.tall,-3.117+4.19*reveal-2.93*passing,
             aperture=.0033+.0197*rack+.0091*lift,focus=focus,near=.023,far=1997.)
    c.sun=(-.351,.177,-1.)
    c.key=(6.79,3.791,1.383)
    c.sky=(.117,.241,.371)
    c.horizon=(.657,.467,.26)
    c.shadow=(.0,2.497,-11.071,22.73)
    c.aux[1]=[OFFSET,LANE,START+TRAVEL*t,STEP]
    c.aux[3]=[.177,.141,-1.,.139]
    c.aux[4]=[reveal,lift,rack,passing]
    c.contrast=1.19+.13*rack
    c.exposure=.757+.061*rack
    c.env=.271
    c.penumbra=.0177
    c.vignette=.937
    c.grit=.497
    c.bloom=.714
