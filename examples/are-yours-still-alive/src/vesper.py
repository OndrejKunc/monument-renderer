"""Vesper. A processional street, two epochs. All dimensions in metres.

The reflecting plane is the datum for the set. We render a second, inverted
city *under* it so the reflection contains the actual pedestrians, architecture,
lamps and aerial traffic, including things well outside the camera frustum.
"""
from functools import lru_cache
from math import cos,sin,pi,tau
import numpy as np
from monument.geometry import Scene,mat,ball,rim,cube,drum,lathe,ribbon,surface,solid,join
from monument.space import Frame as Camera,v,I,T,S,X,Y,Z,bar,smooth,ease,mix
from vesper_people import people,footfalls,first_steps,INSET,ORIGIN,SPEED
from vesper_memorial import keepsake,elegy,memorial

LIMESTONE=mat('ae9681',.117,.642,0,.79,351)
CARVED=mat('728391',.361,.463,0,.79,351)
TILE=mat('354552',.411,.427,0,.8,351)
OBSIDIAN=mat('1e2937',.51,.384,0,.434,352)
BRASS=mat('c4864c',.813,.311,0,.451,352)
ORICHALCUM=mat('e1af65',.827,.264,0,.413,352)
MICA=mat('91aab3',.69,.251,0,.34,352)
BLUE=mat('47bcf3',0,.51,1.71,.04,353)
GOLD=mat('ffae53',0,.51,1.79,.04,353)
IVORY=mat('ffe1ac',0,.51,3.713,.04,353)
RUBY=mat('ff4217',0,.47,7.77,.04,353)
CUT=mat('d5b275',0,.46,1.1,.16,354)
LENS=mat('fac68c',.417,.36,0,.1,355)
RIBBON=mat('ffc376',.0,.37,0,.04,356)
VEHICLE=mat('a19a91',.718,.27,0,.3,365)
HULL=mat('344456',.731,.416,0,.6,365)
TAIL=mat('ff400c',0,.577,12.41,.2,365)
HEAD=mat('8ad9ff',0,.577,5.61,.2,365)

# Fixtures are 12 m apart. These positions are shared with the volume
# and wet surface passes via c.aux[1].
LAMP_X,LAMP_Y,LAMP_Z,PITCH=6.17,4.631,6.,12.
SHUTTER={'crowds':.475,'procession':.473,'thinning':.503,'windows':.491,
         'keepsake':.497,'elegy':.496,'street':.509,'level':.54,'departure':.51}

def mirrors(s):
    # The static trees have no animated groups. All motion here lives in the
    # mesh shader, so real and virtual sets share each subframe pose exactly.
    invert=S(1,-1,1)
    for mesh,m,material,parent,extra in s.items.copy():
        assert parent==0
        s.add(mesh,invert@v(m),material,extra=extra)

def spaced(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1).reshape(-1,3)

def repeated(s,rows,parts):
    rows=v(rows)
    for mesh,m,material in parts:
        s.add(mesh,rows@m,material)

def contour(thick,h,w=.041,b=.127,count=33):
    # Cantilevered arms of the street lamp. They wrap around the glass
    # and end on a common axis above the head.
    a=np.linspace(0,1,count)
    r=thick*np.sin(pi*a)**.63*(1.+.117*np.sin(a*tau))
    return ribbon(spaced(r,h*a,0),b*(.33+.67*(1.-a)**.371)+w,9)

def lamp_globe(parts):
    """Blown glass in a silvered cradle. The eight pinched ribs thin to
    nothing at either socket. All world-space offsets are real dimensions
    so that the same glass striations read in a puddle and overhead."""
    import vesper_arch as stone
    t=np.linspace(0,1,29)[:,None]
    theta=np.arange(64)*tau/64
    def profile(t):
        return .061+.196*np.sin(pi*t)**.77*(1.12-.33*t)
    def twist(t):
        return .26*np.sin(1.38*pi*t)-.21
    a=theta+twist(t)
    radius=profile(t)*(1.-.036*np.cos(8.*theta)*np.sin(pi*t))
    body=surface(radius*np.cos(a),3.939+1.389*t,-radius*np.sin(a),closed=True)
    parts.append((body,I,LENS))
    # Fine, forked copper stays follow the sharp ridges in the glass.
    fillets=[]
    for inv in (False,True):
        u=np.linspace(.0,.301 if inv else .399,12)
        p=1.-u if inv else u
        r=profile(p)+.003
        for side in (-1,1):
            alpha=twist(p)+side*.173*np.sin(pi*u/u[-1])**1.19
            wire=spaced(r*np.cos(alpha),3.939+1.389*p,-r*np.sin(alpha))
            fillets.append(ribbon(wire,.0047+.007*(1.-u/u[-1]),5))
    lattice=join(*fillets)
    parts.append((join(*(lattice.place(Y(i*pi*.25)) for i in range(8))),I,stone.BRONZE))
    socket=lathe([(.041,.0),(.068,.023),(.071,.077),(.116,.097),(.117,.139),
                  (.109,.143),(.117,.154),(.126,.193),(.073,.179)],32,8,.117,True)
    parts.extend([(socket,T(y=3.811),stone.BRASS),
                  (socket,T(y=5.457)@X(pi),stone.BRASS)])
    for y,h in [(3.799,1),(5.466,-1)]:
        parts.append((rim(.079,23,5),T(y=y+.127*h)@S(.123),stone.BEAD))
        parts.append((rim(.137,23,5),T(y=y+.036*h)@S(.071),stone.BRONZE))
    cap=lathe([(.141,3.319),(.163,3.371),(.162,3.483),(.198,3.511),
               (.221,3.537),(.213,3.59)],48,12,.11,True)
    parts.append((cap,I,stone.BRONZE))

def luminaires(s,far=19):
    # Keep the outline and light clock identical down the avenue. Retain the
    # turned collars, cut ribs and finials on the four nearest pairs.
    import vesper_arch as stone
    rows=[T(k*LAMP_X,.0,LAMP_Z-PITCH*i)@Y(k*pi*.5) for i in range(-1,far) for k in (-1,1)]
    stem=lathe([(0.,0.),(.446,0.),(.451,.09),(.397,.119),(.396,.22),(.342,.29),
        (.31,.321),(.307,.51),(.193,.747),(.144,1.113),(.131,1.17),
        (.127,1.241),(.087,3.26),(.143,3.39),(.149,3.47),(.214,3.58),
        (.21,3.617),(.19,3.66),(.14,3.69)],24)
    parts=[(stem,I,stone.BLACK)]
    for y,r,h,m in [(.133,.407,.071,BRASS),(.331,.323,.064,ORICHALCUM),(.48,.311,.047,BRASS),
                     (.771,.217,.037,RIBBON),(1.149,.169,.103,BRASS),(1.23,.14,.037,ORICHALCUM),
                     (3.17,.141,.127,BRASS),(3.269,.157,.041,RIBBON),(3.433,.171,.089,BRASS),
                     (3.596,.231,.047,RIBBON),(3.657,.207,.041,BRASS),(5.596,.131,.086,ORICHALCUM)]:
        parts.append((drum(19,0),T(y=y)@S(r,h,r),m))
    lamp_globe(parts)
    parts.extend([(drum(13),T(y=4.63)@S(.051,1.98,.051),RIBBON),
                  (ball(15,9),T(y=5.61)@S(.087,.281,.087),BRASS),
                  (ball(11,7),T(y=5.96)@S(.038,.061,.038),RIBBON)])
    for width,m in [(.414,BRASS),(.356,RIBBON)]:
        hanger=contour(width,1.984,.002,.033 if m==BRASS else .009)
        for k in range(4):
            parts.append((hanger,T(y=3.639)@Y(k*pi*.5+pi*.25),m))
    for k in range(6):
        pin=Y(k*tau/6.)
        parts.append((ribbon([(.142,1.16,0),(.128,1.326,0),(.095,2.947,0),
                              (.132,3.263,0)],[.024,.019,.012,.021],7),pin,BRASS))
        parts.append((ball(7,4),pin@T(.387,.104,0)@S(.049,.041,.051),ORICHALCUM))
    foot=lathe([(.331,.213),(.334,.279),(.317,.306),(.313,.504),(.211,.716),
                (.177,.819),(.173,.899),(.161,.98)],48,12,.069,True)
    parts.append((foot,I,stone.BRONZE))
    for y,r,tint in [(.287,.349,BRASS),(.526,.312,ORICHALCUM),
                     (.743,.219,stone.BLACK),(.806,.207,stone.BEAD),
                     (.891,.184,BRASS),(1.069,.159,stone.BEAD),
                     (3.119,.117,stone.BRASS),(3.386,.181,stone.BEAD)]:
        parts.append((rim(.061,24,5),T(y=y)@S(r),tint))
    for q in range(8):
        rot=Y(q*tau/8.)
        relief=solid([(-.037,.249),(.0,.559),(.037,.249),(.0,.159)],.031)
        parts.append((relief,rot@T(z=.321),stone.BRASS))
    repeated(s,rows[:8],parts)
    if len(rows)>8:
        shaft=lathe([(.441,.0),(.411,.171),(.33,.273),(.314,.514),(.173,.841),
                     (.139,1.187),(.091,3.239),(.127,3.387),(.203,3.617)],11)
        bracket=contour(.401,1.984,.011,.029,count=11)
        simple=[(shaft,I,stone.BLACK),
                (drum(11,0),T(y=.41)@S(.339,.091,.339),stone.BRASS),
                (drum(11,0),T(y=.771)@S(.217,.061,.217),RIBBON),
                (drum(11,0),T(y=3.619)@S(.217,.113,.217),stone.BRASS),
                (drum(11,0),T(y=3.619)@S(.229,.039,.229),RIBBON),
                (ball(11,8),T(y=LAMP_Y)@S(.241,.68,.241),LENS),
                (drum(8,0),T(y=4.63)@S(.051,1.98,.051),RIBBON),
                (ball(9,4),T(y=5.61)@S(.083,.271,.083),stone.BRASS)]
        lining=contour(.356,1.984,.002,.013,count=11)
        for k in range(4):
            simple.append((bracket,T(y=3.639)@Y(k*pi*.5+pi*.25),stone.BRASS))
            simple.append((lining,T(y=3.639)@Y(k*pi*.5+pi*.25),RIBBON))
        repeated(s,rows[8:],simple)

def ogee(radius,height,w,d,seg=26):
    """Right half of the hall vault. The thin inlay is threaded through
    the ribs, leaving the full depth of the bronze soffit exposed."""
    from vesper_arch import archway
    if height<1.:
        profile=[(.0,-d*.33),(w,-d*.5),(w,d*.41),(.31*w,d*.5),(.0,d*.31)]
        return archway(radius,height,.0,profile,13,.0,1.,.317,[.57,.79,.97,.99,.67])
    meshes=[]
    def parts(section,occ=1.,n=seg+1,lo=.0,hi=1.):
        meshes.append(archway(radius,height,.0,section,n,lo,hi,.57,occ))
    if w<.2:
        for sign in (-1,1):
            for depth,width in ((d*.491,.033),(d*.291,.061)):
                z=depth*sign
                parts([(.0,z-width),(.091,z-width),(.091,z+width),(.0,z+width)])
    elif w<1.:
        # A returning ogee in section, with a bright lip above its rebate.
        for sign in (-1,1):
            z=.5*d*sign
            parts([(.0,.0),(.0,.43*z),(.037,.57*z),(.057,.617*z),(.041,.773*z),
                   (-.019,.847*z),(-.029,.939*z),(.0,.977*z),(.089,z),
                   (.27,.9*z),(.391,.931*z),(.43,z),(.47,.917*z),(w,.861*z),(w,.0)],
                  [.61,.91,.79,.51,.73,.81,.97,.99,.93,.49,.79,.99,.71,.67,.5])
            for j in range(13):
                middle=(j+.5)/13
                parts([(-.049,.0),(.113,.0),(.17,.991*z),(-.081,1.017*z)],
                      [.91,.63,.79,.93],2,middle-.0031,middle+.0031)
    else:
        parts([(.0,-d*.49),(w,-d*.4),(w,.41*d),(w*.81,.499*d),
               (w*.41,.499*d),(w*.33,.417*d),(.0,.447*d)],
              [.63,.79,.79,.971,.94,.61,.41])
        for j in range(13):
            middle=(j+.5)/13
            parts([(.43,-.497*d),(w*.89,-.497*d),(w*.89,.497*d),(w*.83,.543*d),
                   (.49,.543*d),(.43,.497*d)],
                  [.71,.81,.89,.97,.89,.63],4,middle-.0379,middle+.0379)
    return join(*meshes)

def colonnade(s,far=22,interior=False):
    from vesper_arch import boulevard
    boulevard(s,far,interior,LAMP_Z,PITCH)

def skyline(s,full):
    import vesper_arch_sky
    vesper_arch_sky.skyline(s,full)

def bridge(s,z,y,wide=1.):
    from vesper_arch import install,viaduct
    install(s,viaduct(z> -90.),[T(0.,y,z)@S(wide,1.,1.)])

def traffic(s,full):
    from vesper_arch import railcars
    railcars(s,full)

def waiting():
    from vesper_machine import add
    s=Scene()
    skyline(s,False)
    colonnade(s,18)
    luminaires(s,17)
    bridge(s,-56.,19.941)
    bridge(s,-155.,31.713)
    people(s,leaving=True)
    add(s)
    mirrors(s)
    return s

def avenue(wide,living):
    s=Scene()
    skyline(s,wide)
    colonnade(s,18)
    luminaires(s,17)
    bridge(s,-56.,19.941)
    bridge(s,-155.,31.713)
    bridge(s,-218.,24.1)
    if living:people(s,wide)
    if living:traffic(s,wide)
    if not wide:mirrors(s)
    else:
        s.box((0.,-1.,-431.),(3200.,2.,1803.),mat('374058',.181,.719,0,.81,358),0)
    return s

def upper():return avenue(True,True)
def street_full():return avenue(False,True)
def street_empty():return avenue(False,False)
def lower():return avenue(True,False)

def alcoves(s,cases):
    """Three small traces of the occupants, set into the clear space
    between each luminous blind and its railing. The last room keeps
    a miniature of the solar armature seen in the city skyline.
    """
    rng=np.random.default_rng(7441)
    pots=[]; books=[]; pendants=[]
    for base in cases:
        x,y,z=base[:3,3]
        if abs(x)>42. or y<14. or y>59.:continue
        side=rng.choice([-1.,1.])
        last=abs(x)<1. and abs(y-40.)<1.
        if rng.random()<.54 and not last:
            pots.append(base@T(side*rng.uniform(.64,1.271),-1.534,.071)@Y(rng.uniform(-1.,1.))@S(rng.uniform(.79,1.29)))
        if rng.random()<.316:
            books.append(base@T(-side*.91,-1.471,-.137)@S(rng.uniform(.83,1.19)))
        if last or rng.random()<.191:
            pendants.append(base@T(.11 if last else rng.uniform(-.581,.783),1.511,-.27)
                            @Y(.31 if last else rng.uniform(-.6,.6))@S(1.09 if last else rng.uniform(.68,1.07)))
    # Fluted cups and a fan of winglike leaves.
    cup=lathe([(.16,0.),(.163,.19),(.217,.416),(.227,.447),(.173,.477)],17,7,.069,True)
    leaves=[]; stems=[]
    for j in range(13):
        t=np.linspace(0,1,13)[:,None]
        u=np.array([-1.,-.3,0.,.3,1.])
        w=np.sin(pi*t)*(.041+.061*rng.random())
        h=rng.uniform(.841,1.196)
        length=rng.uniform(.19,.62)
        leaf=surface(w*u,.387+h*t-.744*length*t*t*t,length*t*t+.029*np.abs(u)*np.sin(pi*t))
        pin=Y(j*2.39)@S(1.,1.,.817)
        leaves.append(leaf.place(pin))
        stems.append(ribbon(spaced(.0,.387+h*t-.744*length*t*t*t,length*t*t),
                            .008*(1.-t)+.0017,4).place(pin))
    repeated(s,pots,[(cup,I,TILE),(rim(.073,21,6),T(y=.4)@S(.201),BRASS),
                     (join(*leaves),I,OBSIDIAN),(join(*stems),I,CARVED)])
    # Shelves, stepped stacks and the silhouette of a narrow vessel.
    box=cube(0)
    shelf=[(box,T(y=.491)@S(.927,.129,.317),OBSIDIAN),
           (box,T(y=.217)@S(.43,.48,.214),TILE),
           (ball(13,9),T(.207,.811,0)@S(.111,.293,.123),CARVED),
           (drum(11),T(.207,1.079,0)@S(.047,.163,.047),BRASS)]
    for j in range(4):
        h=rng.uniform(.287,.417)
        shelf.append((box,T(-.337+.079*j,.551+.5*h,0)@Z(-.191 if j==3 else 0.)@S(.061,h,.184),BRASS if j==2 else TILE))
    repeated(s,books,shelf)
    orbit=T(0,-.933,0)
    instrument=[(drum(9),T(y=-.33)@S(.014,.73,.014),BRASS),
                (ball(21,13),orbit@S(.136),OBSIDIAN),
                (ball(11,7),orbit@T(.219,.041,0)@S(.057),BRASS)]
    for j in range(3):
        instrument.append((rim(.046,41,7),orbit@Z(j*.813)@X(pi*.5-.33*j)@S(.389-.061*j),BRASS))
    repeated(s,pendants,instrument)

def loggias(s,rows):
    """The same fluted capitals as on the public viaduct, scaled down
    for private balconies. Blue bronze separates the storeys. A fan
    of narrow arcades frames the last collector hanging in the window.
    """
    import vesper_arch as a
    kit=a.Stonework()
    a.voussoirs(kit,1.773,.841,.659,.471,.231,13,.311,.223,False)
    # Mouldings cross the keystone and the tapered end blocks of each
    # arch. Their burnished edges catch a last trace of the room behind.
    for r,h,z,width,tint in [(1.722,.803,.546,.021,a.BEAD),(1.981,1.01,.481,.037,a.BRONZE)]:
        u=np.linspace(-1.,1.,37)
        arc=a.arch(u,r,h,.659,.311)
        arc[:,2]=z
        kit.pipe(arc,width,tint,6)
    for k in (-1,1):
        a.fluted(kit,k*1.897,.579,.133,-1.534,.682,False)
        a.fluted(kit,k*1.722,.377,.063,-1.534,.691,False)
        kit.lintel(k*1.877,.7,.573,.467,.071,.399,a.BRASS)
        kit.lintel(k*1.877,.609,.613,.374,.043,.346,a.BLACK)
        # Splayed corbels below the window box.
        profile=[(-.113,-1.671),(.113,-1.671),(.093,-1.889),
                 (.031,-2.337),(-.021,-2.34),(-.099,-1.877)]
        kit.add(solid(profile,.319),a.BRONZE,T(1.357*k,0,.99)@X(-.42)@T(z=-.67))
    kit.lintel(.0,-1.63,.843,3.951,.181,.659,a.BASALT)
    kit.lintel(.0,-1.577,1.149,3.977,.049,.097,a.BRASS)
    kit.lintel(.0,-1.753,1.041,3.893,.047,.097,a.BRONZE)
    for y,r,tint in [(-.681,.047,a.BRONZE),(-.746,.019,a.BRASS),(-1.423,.014,a.BRASS)]:
        kit.add(drum(11,0),tint,T(.0,y,.763)@Z(pi*.5)@S(r,3.457,r))
    for j in range(-4,5):
        x=j*.379
        for sign in (-1,1):
            t=np.linspace(0,1,13)
            pts=a.points(x+sign*.137*np.sin(t*pi)**.77,-1.443+.711*t,
                         .788+.193*np.sin(t*pi))
            kit.pipe(pts,.017,a.BRONZE,5)
        kit.add(ball(11,6),a.BRASS,T(x,-1.093,.941)@S(.047,.149,.061))
    a.sunburst(kit,T(0,-1.694,1.161),.169,False)
    a.install(s,kit.assembly(),[m for m in rows if -27.<m[0,3]<34. and 12.<m[1,3]<62.])

def lanterns():
    s=Scene()
    # Flats are exposed in cross-section. Real overhangs, glazing bars,
    # railings, soffit lights, ledges and mullions surround each recessed pane.
    close=[]; frames=[]; soffit=[]; rooms=[]; metal=[]; beading=[]
    for row in range(-2,16):
        for lane in range(-16,17):
            x=lane*4.79
            z=.616*np.cos(.81*lane)
            y=18.41+4.317*row
            m=T(x,y,z)
            close.append(m)
            rooms.append(m@T(z=-.611)@S(3.557,3.211,.117))
            frames.append(m@T(z=-.89)@S(4.793,4.317,.33))
            frames.append(m@T(-2.141,0,-.331)@S(.831,4.317,1.97))
            frames.append(m@T(0,-1.841,.097)@S(4.843,.65,2.171))
            soffit.append(m@T(0,1.601,.171)@S(4.643,.077,1.661))
            for k in (-1,1):
                metal.append(m@T(1.731*k,0,.079)@S(.166,3.091,.967))
                metal.append(m@T(.733*k,0,-.469)@S(.086,3.161,.207))
                beading.append(m@T(2.117*k,0,.731)@S(.076,4.317,.121))
                for j in range(4):
                    metal.append(m@T(k*(.297+j*.371),-1.11,.721)@S(.037,.917,.051))
            for y1 in [-1.537,-.714,1.271]:
                metal.append(m@T(0,y1,.691)@S(3.631,.071,.113))
    s.add(cube(.061,1),frames,TILE)
    s.add(cube(0),metal,BRASS)
    s.add(cube(0),beading,CARVED)
    s.add(cube(.043,1),soffit,OBSIDIAN)
    s.add(cube(0),rooms,mat('9da5be',.42,.211,0,.547,359))
    alcoves(s,close)
    loggias(s,close)
    repeated(s,close,[(ogee(1.61,.71,.18,.419),T(0,.944,-.041),BRASS),
                      (ogee(1.61,.71,.18,.419),T(0,.944,-.041)@Y(pi),BRASS)])
    s.box((0,37.,-2.117),(163.,73.,.713),OBSIDIAN,0)
    return s

def time_of_day(c,scene,night,population=0.,lamps=0.,mirror=True):
    # aux[0]   blue hour / living population / advancing light front / reflection
    # aux[1]   common positions of street lamps
    # aux[2]   pedestrian time / gallery / rain / shifting bank of mist
    # aux[3]   angular position and radius of the satellite
    # aux[4]   window cascade / persistent sidelight / eye adaptation
    c.type=scene
    c.aux[0]=[night,population,lamps,float(mirror)]
    c.aux[1]=[LAMP_X,LAMP_Y,LAMP_Z,PITCH]
    c.aux[2]=[c.local,0.,0.,c.t]
    c.aux[3]=[.106,.201,-1.,.139]
    c.aux[4]=[0.,.11,1.,0.]
    c.sky=mix(v([.119,.249,.379]),v([.026,.061,.116]),night)
    c.horizon=mix(v([.829,.437,.243]),v([.106,.199,.313]),night)
    c.sun=(-.067,.129,-1.)
    c.key=mix(v([5.67,3.019,1.311]),v([.121,.343,.76]),night)
    c.ambient=.793
    c.env=.187
    c.density=.0
    c.fog=(.137,.191,.24)
    c.contrast=1.117
    c.grit=.497
    c.exposure=1.-.171*(1.-night)
    c.vignette=.717
    c.bloom=.943
    c.glow=1.07
    c.penumbra=.029
    c.stars=.0
    c.shadow=(0,5.,-6.,27.)

def crowds(c):
    u=c.u
    time_of_day(c,401.,.026,1.,0.,False)
    glide=1.-(1.-u)**1.39
    y=87.71-76.11*glide
    c.camera((-9.731+11.03*glide,y,61.73-77.19*u),
             (6.917-9.731*glide,y-23.73+29.7*glide,-119.-29.*u),
             66.3-12.7*u+15.41*c.tall,-7.631+8.47*glide,near=.31,far=2811.)
    c.shadow=(0,23.,-71.,94.)
    # Two broad openings cut into the arcade admit sky light. Their
    # penumbrae are cast by the same posed mesh as the sun shadow.
    for i,depth in enumerate((-36.11,-78.79)):
        c.lamp(i,(.061,15.71,depth),(.0,.0,.0),radius=5.91)
        c.shade(i,spread=.94,target=(.0,.0,depth-.39),radius=19.17)

def north_light(c,z):
    # The last light slot is reserved for the broad patch of sky between
    # towers. Its blurred shadow pins hems to the polished paving. Slots
    # zero through four still contain the ten closest pairs of footprints.
    c.lamp(5,(-2.41,12.67,z),(.0,.0,.0),radius=3.31)
    c.shade(5,spread=.896,target=(.0,.0,z-2.67),radius=12.71)

def procession(c):
    u=c.u
    time_of_day(c,402.,.253,1.)
    # Enter the clear central aisle just behind the two mantles. Never
    # cross their shoulders. The silhouettes of the vaults lead the eye.
    ease_in=smooth(-.21,1.14,u)
    z=ORIGIN-SPEED*c.local
    distance=3.017-.99*u-.346*ease_in+1.017*c.tall
    x=-.136+.359*ease_in
    y=1.583+.241*u+.741*smooth(.337,1.143,u)
    eye=v((x,y,z+distance))
    aim=v((.133-.21*ease_in,2.781+2.139*u,z-17.71+6.9*u))
    focus=distance+.119+.91*ease_in+12.43*smooth(.513,1.067,u)
    c.camera(eye,aim,48.73+6.117*u+13.671*c.tall,.717-1.173*u,
             aperture=.0137-.0117*ease_in,focus=focus,near=.073,far=1997.)
    c.shadow=(0,2.21,z-4.1,14.7)
    c.key=v(c.key)*1.417
    c.sun=(-.016,.134,-1.)
    c.penumbra=.029
    c.contrast=1.153
    c.aux[5,0]=c.local
    c.aux[5,1]=1.
    footfalls(c)
    north_light(c,1.73)

def thinning(c):
    u=c.u
    time_of_day(c,403.,.23+.417*ease(u),1.)
    c.aux[2,0]=4.*u
    c.aux[4,0]=.31*u
    elapsed,walk=first_steps(u)
    c.aux[5,:3]=[elapsed,walk,1.773]
    footfalls(c,True)
    north_light(c,4.71)
    # Move in with the invitation. Hold focus through the last thumb
    # closing, then rise onto their glance without crossing either back.
    glance=smooth(.262,.471,u)
    leave=smooth(.311,1.069,u)
    reach=smooth(.001,.197,u)
    close=smooth(.136,.235,u)
    y=mix(.381+.176*close,1.661,glance)+.467*leave
    x=mix(.021+.127*reach,-.093,glance)+.583*leave
    distance=mix(.737-.147*reach,2.443,glance)+4.661*leave
    z=ORIGIN-SPEED*elapsed
    eye=(x,y,ORIGIN+distance)
    tilt=glance*(.293+.707*glance)
    aim=(.113*leave,mix(.756+.093*reach,1.604,tilt)-.056*leave,z-.019*(1.-glance))
    fov=mix(31.1-3.1*reach,46.42,glance)+3.01*leave+c.tall*(38.-4.7*glance-15.31*leave)
    focus=float(np.linalg.norm(v(eye)-v(aim)))
    c.camera(eye,aim,fov,.737*(1.-glance),aperture=.0043+.0061*glance,
             focus=focus,near=.037,far=1997.)
    c.shadow=(0.,1.5,z,8.9)
    c.sun=(-.374,.211,-1.)
    c.key=v(c.key)*1.241
    c.penumbra=.034

def windows(c):
    u=c.u
    time_of_day(c,404.,.87+.13*u,mirror=False)
    c.aux[4,0]=1.016*(u**1.38)
    c.aux[2,2]=.167
    c.camera((16.43-9.04*u,18.61+13.71*u,13.61+1.91*u),
             (2.37-4.11*u,24.71+15.67*u,.0),
             45.71+5.73*u+16.1*c.tall,-9.41+4.413*u,aperture=.027,
             focus=18.41-1.23*u,near=.61,far=148.)
    c.sun=(.736,.171,.413)
    c.key=(.236,.361,.71)
    c.shadow=(3.,34.,.0,33.)

def street(c):
    u=c.u
    time_of_day(c,406.,1.,0.,mix(-1.,15.,smooth(.046,.929,u)))
    c.aux[2,2]=.87
    c.aux[4,0]=1.
    c.camera((-.41+.37*u,3.936-.819*u,18.931-3.314*u),
             (.131-.3*u,6.91-.81*u,-49.),47.637-3.17*u+13.31*c.tall,.0,
             aperture=.0091,focus=21.11-9.16*u,near=.171,far=1997.)
    c.shadow=(0.,3.71,-7.,29.)

def level(c):
    u=c.u
    time_of_day(c,407.,1.,0.,19.)
    c.aux[2,2]=.827
    c.aux[4,0]=1.
    c.camera((-3.867+1.467*u,.631+.841*u,11.337-4.617*u),
             (1.147-.37*u,3.713+1.71*u,-18.31),54.77-5.31*u+16.77*c.tall,-1.23+1.647*u,
             aperture=.0131,focus=7.17+12.17*u,near=.119,far=1997.)
    c.shadow=(0.,3.71,-7.,29.)

def departure(c):
    u=c.u
    time_of_day(c,408.,.991,0.,19.,False)
    c.aux[4,0]=1.
    f=4.14**(2.*u)-1.
    c.camera((.37-3.131*f,9.7+24.813*f,15.31+7.13*f),
             (2.1*f,10.719+(16.17+5.73*smooth(.337,.981,u))*f,-142.-24.71*f),
             56.+11.91*u+13.77*c.tall,-1.647+11.13*u*u,near=.51+1.77*u,far=2941.)
    c.aux[2,2]=.81*(1.-smooth(11.,41.,c.eye[1]))
    c.shadow=(0.,21.+86.*u,-136.,197.)

BUILD={'crowds':upper,'procession':street_full,'thinning':waiting,
       'windows':lanterns,'keepsake':lambda:memorial(False),'elegy':lambda:memorial(True),
       'street':street_empty,'level':street_empty,
       'departure':lower}
