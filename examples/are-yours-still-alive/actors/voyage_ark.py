"""The keelless ship. Two counterrotating habitation wheels around a fixed spine.

Distances are in decametres. The forward shield is at −Z; all of the fusion
nozzles open toward +Z. This same assembly is carried from the cradle into
the interstellar crossing; there is no baked ship image or camera-dependent mesh.
"""
from form import *

CERAMIC = mat("e4dece", .37, .334, .0, .068, 710)
CLOUD = mat("b6c8d3", .44, .344, .0, .073, 710)
SLATE = mat("34465a", .57, .354, .0, .119, 710)
CARBON = mat("161e2a", .61, .396, .0, .11, 710)
INK = mat("0c151c", .41, .458, .0, .077, 710)
MICA = mat("ae7951", .84, .371, .0, .144, 710)
COPPER = mat("e99542", .72, .312, .0, .095, 710)
NICKEL = mat("87939e", .832, .285, .0, .096, 710)
SAFFRON = mat("ed7131", .32, .316, .0, .137, 710)
FOIL = mat("e7aa56", .881, .271, .0, .11, 711)
QUARTERS = mat("132637", .412, .319, .0, .042, 712)
FURNACE = mat("c6e7ff", .1, .341, .0, .04, 713)
THYRISTOR = mat("dcefff", .131, .344, .0, .03, 714)
SAPPHIRE = mat("193861", .524, .287, .0, .078, 715)
GANGWAY = mat("26303b", .431, .357, .0, .049, 716)
FROST = lit("a6e5ff", 4.7)
COBALT = lit("458cff", 2.4)
EMBER = lit("ffc476", 4.7)
PORT = lit("ff3b0f", 4.7)
ZAX = X(pi / 2)


def around(n, phi=0):
    return v([Z(phi + tau*i/n) for i in range(n)])


def hoop(s, radius, width, length, z, coat, segments=96, root=I):
    s.add(wheel(round(1.-width/radius, 6), segments),
          root @ T(z=z) @ ZAX @ S(radius, length, radius), coat)


def turn(s, profile, coat, segments=96, root=I):
    s.add(lathe(profile,segments), root @ ZAX, coat)


def box(s, bases, p, sizes, coat, bevel=0):
    s.add(cube(bevel,1), bases @ T(p) @ S(sizes), coat)


def rod(s, bases, a, b, w, coat, faces=7):
    s.add(drum(faces,0), bases @ bar(a,b,w), coat)


def disc(s, bases, p, r, h, coat, n=24):
    s.add(drum(n,0), bases @ T(p) @ ZAX @ S(r,h,r), coat)


def bridge(s, detail):
    # Ablative forward shield, a shallow paraboloid under nested leaves.
    turn(s, [(0.,-106.8),(2.3,-106.5),(5.5,-105.6),(10.,-102.4),
             (13.7,-97.),(15.6,-91.3),(15.6,-90.1),(14.6,-90.1),
             (12.2,-96.),(8.7,-100.),(0.,-100.)], CERAMIC)
    turn(s,[(0.,-112.),(1.37,-108.),(2.,-106.7),(1.72,-104.3),(0.,-104.3)], COPPER, 48)
    turn(s,[(0.,-101.),(10.,-99.),(12.4,-95.),(13.45,-90.),(12.7,-85.),
            (10.45,-80.),(9.9,-77.7),(9.,-74.),(6.,-68.),(0.,-67.)], SLATE)
    roots = around(12,pi/12)
    box(s, roots, (0,12.76,-90.7), (1.42,1.08,9.3), NICKEL,.045)
    rod(s, roots, (0,12.3,-89.),(0,7.3,-71.),.37,MICA)
    # A lit observation band runs under the lip of the forward plates.
    for r,w,h,z,col in [
        (15.8,1.1,.58,-90.,NICKEL),(15.98,1.,.51,-89.49,SAFFRON),
        (15.8,.7,.21,-89.12,COPPER),(14.1,1.7,1.07,-87.66,QUARTERS),
        (14.3,.74,.27,-86.91,NICKEL),(13.8,1.45,.81,-86.16,QUARTERS),
        (13.89,1.4,.51,-85.48,CERAMIC),(13.19,1.13,.37,-83.9,INK),
        (11.57,1.61,1.07,-79.77,CERAMIC),(11.64,1.61,.39,-78.95,COPPER),
        (10.59,1.74,2.1,-76.94,FOIL)]:
        hoop(s,r,w,h,z,col)
    if detail:
        ribs=around(24)
        for (r0,z0),(r1,z1) in zip([(2.17,-106.61),(5.51,-105.66),(10.02,-102.45),
                                      (13.74,-97.03)],[(5.51,-105.66),(10.02,-102.45),
                                      (13.74,-97.03),(15.68,-91.4)]):
            rod(s,ribs,(0,r0,z0),(0,r1,z1),.064,NICKEL,6)
        for x in (-.43,.43):
            rod(s,roots,(x,14.4,-89.1),(x,13.7,-85.14),.117,CLOUD)
        disc(s,roots,(.0,12.71,-84.4),.334,1.88,NICKEL)
        disc(s,roots,(.0,12.71,-83.38),.261,.237,EMBER)
        m=around(6)
        box(s,m,(0,9.334,-74.),(.69,2.61,6.1),NICKEL,.047)
        box(s,m,(0,11.31,-74.),(.43,4.14,1.86),CERAMIC,.044)
        rod(s,m,(0,11.,-73.8),(0,15.5,-81.4),.084,NICKEL)
        rod(s,m,(0,13.16,-73.8),(0,16.3,-72.47),.081,CLOUD)
        disc(s,m,(.0,16.3,-72.47),.143,.211,FROST)


def spine(s,detail):
    # Thin, pressure-free through truss. Integral cryogen tanks nest inside.
    disc(s, I, (0,0,-12.1),4.84,117.,INK,32)
    hexes=around(6)
    disc(s,hexes,(0,5.75,-12.),1.293,119.,NICKEL,16)
    rods=around(12,pi/12)
    rod(s,rods,(0.,7.1,-73.),(0.,7.1,47.),.21,CLOUD)
    for z in (-62.,-49.,-36.,-23.,-10.,3.,16.,29.,42.):
        hoop(s,7.63,2.6,.37,z,NICKEL,48)
        hoop(s,7.7,.53,.144,z+.46,COPPER,48)
        if z>-32. and z<16.:continue
        disc(s,I,(0.,0.,z-5.64),7.04,9.377,FOIL if z in (-62.,29.) else CERAMIC,48)
        for k,sub in enumerate((.71,-1.34,-5.24,-9.41)):
            hoop(s,7.29,1.7,.194,z+sub,CARBON if k<2 else SLATE,48)
    if detail:
        for zi,z in enumerate(np.arange(-70.,45.,5.)):
            x=1.84*(-1)**zi
            rod(s,rods,(-x,6.93,z),(x,6.93,z+5.),.119,NICKEL,6)
            rod(s,rods,(x,6.93,z),(-x,6.93,z+5.),.091,MICA,6)
            box(s,rods,(x,6.98,z),(.43,.39,.61),CLOUD)
    # Pairs of long, veined radiators like banks of oars, tilted at the root.
    for z,length,angle in [(-50.,19.,0.),(26.,15.,pi/6)]:
        bases=around(6,angle) @ T(0,6.6,z)
        outline=[(0,-length*.5),(1.1,-length*.5-1.),(19.7,-length*.5+4.),
                 (21.71,-length*.5+6.),(21.71,length*.5+3.),(20.3,length*.5+4.),
                 (1.4,length*.5+1.),(0,length*.5)]
        s.add(solid(outline,.19),bases @ Y(pi/2) @ Z(pi/2), SAPPHIRE)
        # Plane of the radiator spans local y and z.
        for h in (0.,4.,8.,12.,16.,20.):
            rod(s,bases,(.0,h,-length*.5+.216*h),(.0,h,length*.5+.16*h+.77),.142,COPPER)
        for side in (-1,1):
            rod(s,bases,(0,0,side*length*.5),(0,21.5,side*length*.5+4.37),.29,CLOUD)
            rod(s,bases,(0,1.1,side*length*.5-6.),(0,11.,side*length*.5+2.),.173,SLATE)
        box(s,bases,(0.,21.41,4.5),(.57,.48,length-2.1),NICKEL)
        box(s,bases,(0.,21.71,4.5),(.38,.17,length*.21),FROST)


def habitat(s,radius,z,phase,detail,side):
    r=radius
    w=4.87 if side>0 else 4.21
    def revolutions(c):
        return T(z=z) @ Z(phase+side*.071*(c.t-140.))
    with s.scope(revolutions):
        # The spokes taper toward the central couplings.
        hoop(s,10.03,3.8,10.83,0,SLATE)
        for d in (-1,1):
            hoop(s,10.74,2.66,.97,d*5.31,CERAMIC)
            hoop(s,10.83,1.43,.39,d*4.38,COPPER)
            hoop(s,9.67,1.87,.36,d*6.11,COBALT)
        spokes=around(6)
        for d in (-1,1):
            beam=solid([(-2.01,8.7),(-1.51,13.7),(-.54,r-12.4),
                        (-1.79,r-5.71),(1.79,r-5.71),(.54,r-12.4),
                        (1.51,13.7),(2.01,8.7)],1.27)
            s.add(beam,spokes @ T(0,0,d*2.7),CERAMIC)
            rod(s,spokes,(2.3*d,8.6,d*2.61),(7.7*d,r-7.9,d*1.13),.291,CLOUD)
            rod(s,spokes,(-.84*d,9.3,-d*1.97),(5.34*d,r-8.3,d*1.71),.197,MICA)
            rod(s,spokes,(1.6*d,9.3,-d*1.97),(.54*d,r-7.,-d*2.14),.137,SLATE)
            box(s,spokes,(.0,13.71,d*3.46),(.864,3.3,.36),SAFFRON,.04)
        box(s,spokes,(.0,r-10.14,.0),(3.3,4.13,5.7),SLATE,.06)
        box(s,spokes,(.0,9.53,.0),(5.21,6.9,6.13),NICKEL,.05)
        # A continuous pressurised annulus, then its living decks and tiles.
        hoop(s,r-1.02,6.79,w*1.74,0,SLATE,144)
        hoop(s,r-.31,2.1,w*1.77,0,CARBON,144)
        hoop(s,r-.14,1.6,w*.253,.0,FOIL,144)
        for d in (-1,1):
            for rr,b,h,o,coat in [
                 (.0,1.61,.49,w-.16,CLOUD),(-.69,.75,.19,w+.22,COPPER),
                 (-1.27,5.81,.57,w-.53,QUARTERS),(-4.37,1.1,.64,w-.18,NICKEL),
                 (-5.78,.41,.42,w-.31,CLOUD),(-6.34,1.49,.37,w-.48,INK),
                 (-6.89,1.11,.48,w-.19,COPPER),(-7.68,.74,.89,w-.67,CLOUD),
                 (-7.81,.31,.33,w-1.61,GANGWAY)]:
                hoop(s,r+rr,b,h,d*o,coat,144)
            hoop(s,r-8.013,.65,.76,d*1.91,QUARTERS,144)
            hoop(s,r-8.19,.25,.13,d*2.51,FROST,144)
        div=48
        sec=around(div)
        dphi=tau/div
        bay=2.*(r-.19)*tan(dphi*.5)
        for d in (-1,1):
            box(s,sec,(0,r-.081,d*w*.563),(bay-.12,.41,w*.73),CERAMIC,.026)
            box(s,sec,(0,r-5.221,d*(w+.13)),(.391,3.91,.713),SLATE)
            box(s,sec,(0,r-3.13,d*(w+.11)),(.239,4.97,.516),NICKEL)
            box(s,sec,(0,r-7.53,d*(w-.61)),(.827,1.87,1.534),MICA,.037)
            if detail:
                box(s,sec,(0,r-3.13,d*(w+.471)),(.071,3.637,.306),COPPER)
                box(s,sec,(.0,r+.157,d*w*.563),(bay*.81,.162,w*.58),CLOUD)
                box(s,sec,(-.036*bay,r+.36,d*w*.563),(bay*.71,.3,w*.123),SLATE)
                box(s,sec,(-.32*bay,r+.524,d*w*.563),(bay*.071,.05,w*.117),EMBER)
                box(s,sec,(.0,r-5.6,d*(w+.013)),(bay*.413,.717,.57),CERAMIC)
                for j in (-1,1):
                    box(s,sec,(j*.186*bay,r-4.3,d*(w-.18)),(.111,4.79,.611),SLATE)
            # Rim guard ribs wrap every fourth pressure module.
            tie=around(12)
            box(s,tie,(0,r-3.38,d*w),(2.37,8.13,2.63),CERAMIC,.103)
            box(s,tie,(0,r-2.99,d*(w+1.24)),(1.674,6.86,.52),SLATE,.049)
            box(s,tie,(0,r-2.61,d*(w+1.64)),(1.3,5.21,.43),NICKEL,.036)
            for y in (-1.27,-1.69,-2.11):
                box(s,tie,(0,r+y,d*(w+1.86)),(1.29,.19,.08),CARBON)
            box(s,tie,(0,r-4.16,d*(w+1.91)),(1.262,.17,.11),FROST if side>0 else EMBER)
        box(s,tie,(0,r+.39,0),(2.31,.84,2*w+1.11),CERAMIC,.092)
        box(s,tie,(0,r+.854,0),(1.96,.28,2*w-.33),SAFFRON,.072)
        box(s,tie,(0,r+1.31,0),(.71,.81,4.1),INK,.1)
        box(s,tie,(0,r+1.69,0),(.47,.37,2.63),EMBER,.061)
        if detail:
            rod(s,tie,(0.,r+1.33,-2.),(.0,r+3.46,-3.69),.071,NICKEL)
            disc(s,tie,(0.,r+3.46,-3.69),.143,.239,PORT)
            for x in (-.571,.571):
                rod(s,tie,(x,r+1.04,-3.),(x,r+1.04,3.),.136,COPPER)
            for i in range(5):
                y=15.1+(r-27.)*i/4.
                for d in (-1,1):
                    a=(-1)**i
                    rod(s,spokes,(d*.68,y,a*2.81),(d*.71,y+(r-27.)/4.,-a*2.8),.096,
                        CLOUD if d<0 else MICA)
            # Aluminium ribs between outer tiles.
            edge=around(div,pi/div)
            box(s,edge,(.0,r+.021,0),(.109,.277,w*1.84),SLATE)


DRIVE_Z = 71.9
DRIVE_R = 14.7
DRIVE_OFFSETS = [tuple((Z(a) @ v([0,DRIVE_R,DRIVE_Z,1.]))[:3])
                 for a in np.arange(4)*tau/4.+pi/4.]


def drive(s,detail):
    turn(s,[(7.45,35.),(10.,37.73),(10.1,45.),(11.5,47.5),(11.5,52.),
            (9.74,54.1),(7.57,58.),(6.7,61.1),(0.,61.1)],SLATE)
    for z,col in [(39.,NICKEL),(40.1,FOIL),(43.,CLOUD),(48.,COPPER),(49.,INK),(51.,CLOUD)]:
        hoop(s,10.94 if z<45 else 12.02,1.84,.77,z,col)
    pods=around(4,pi/4.)
    box(s,pods,(0,9.37,46.6),(7.19,11.9,14.3),CLOUD,.086)
    box(s,pods,(0,10.3,40.5),(6.34,7.17,4.1),SLATE,.095)
    for side in (-1,1):
        rod(s,pods,(2.79*side,6.,34.),(4.31*side,13.9,48.),.511,CERAMIC)
        rod(s,pods,(2.79*side,7.,41.),(4.31*side,13.9,56.),.293,COPPER)
    n=pods @ T(y=DRIVE_R)
    # Common combustion volume, gimballed skirts and ceramic injector throats.
    turn(s,[(0,36.3),(3.87,37.1),(5.4,40.),(5.43,54.),(5.86,55.),
            (5.1,58.),(3.41,60.),(3.01,63.4),(4.36,67.),(5.57,71.9),
            (4.91,71.9),(3.74,67.1),(2.36,63.1),(0.,62.6)],CARBON,56,n)
    for r,z,h,col in [(5.47,44.,8.,CERAMIC),(5.54,48.74,.94,COPPER),
                       (5.56,50.43,1.74,FOIL),(5.67,53.,1.37,CLOUD),
                       (6.,55.,1.1,NICKEL),(5.94,55.96,.39,COPPER),
                       (4.93,57.72,.7,SLATE),(4.,59.62,.68,CLOUD),
                       (3.77,60.81,.371,THYRISTOR),(3.64,62.,.98,NICKEL),
                       (4.73,67.4,.74,CERAMIC),(5.48,69.9,.37,THYRISTOR),
                       (5.91,71.73,.63,CLOUD)]:
        hoop(s,r,1.,h,z,col,48,n)
    disc(s,n,(0,0,70.67),4.66,.37,FURNACE,96)
    if detail:
        sp=(n[:,None] @ around(16)[None,:]).reshape(-1,4,4)
        rod(s,sp,(0,5.59,46.),(.0,5.73,54.7),.141,NICKEL)
        rod(s,sp,(0,5.73,54.7),(.0,3.67,61.),.194,MICA)
        rod(s,sp,(0,3.47,63.71),(.0,5.61,71.49),.177,NICKEL)
        box(s,sp,(.0,5.46,45.1),(.41,.44,3.61),SLATE,.04)
        box(s,sp,(.0,5.77,45.1),(.227,.23,1.83),CLOUD)
        hoop(s,5.83,.77,.13,72.05,COPPER,112,n)
        hoop(s,5.79,.141,.161,72.137,THYRISTOR,112,n)
        hoop(s,5.46,.21,.19,72.141,CARBON,112,n)
        box(s,sp,(.0,5.373,72.24),(.36,.43,.127),NICKEL,.041)
        for y in (4.31,3.47,2.42):
            hoop(s,y,.243,.171,70.89,COPPER,96,n)
            hoop(s,y-.071,.104,.239,70.971,THYRISTOR,96,n)
        hoop(s,21.1,.97,.94,54.3,NICKEL)
        hoop(s,21.1,1.02,.37,53.42,COPPER)
        for sign in (-1,1):
            rod(s,pods,(sign*4.1,14.31,51.),(sign*11.51,16.83,54.3),.217,CLOUD)
            rod(s,pods,(sign*4.1,14.31,52.),(sign*11.51,16.83,54.3),.16,MICA)


def build_ark(s,detail=True,emblem=None):
    bridge(s,detail)
    spine(s,detail)
    for side,z,r,a in [(1,-20.3,38.1,.24),(-1,2.8,43.3,-.07)]:
        habitat(s,r,z,a,detail,side)
    drive(s,detail)
    if detail:
        # A service hatch on the cold end of the fixed spine. The same
        # ferryman's mark is set into its cap as on the pressure garment.
        hoop(s,7.36,1.31,.417,59.86,MICA)
        hoop(s,6.91,.73,.339,61.27,NICKEL)
        hoop(s,6.39,.51,.181,61.43,COPPER)
        hoop(s,5.87,.94,.331,61.54,CARBON)
        disc(s,I,(.0,.0,61.41),5.03,.47,INK,96)
        bolts=around(24)
        box(s,bolts,(.0,5.41,61.73),(.73,.81,.41),SLATE,.077)
        disc(s,bolts,(.0,5.41,61.94),.141,.163,NICKEL,6)
        if emblem is not None:
            emblem(s,T(z=61.73) @ S(4.139))
