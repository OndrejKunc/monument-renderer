"""Mirror trains, the pressure sail and a stellar nursery."""
from math import pi, tau
import numpy as np
from monument.geometry import Scene, Shape, join
from monument.space import T, X, Y, Z, unit, series
from solar_hulls import (
    STEEL,SILVER,TITANIUM,POLISH,COPPER,GOLD,DARK,SHADOW,LUMEN,BLUE,GLOW,
    MIRROR,FOIL,ARC,KEEL,FIN,slices,cylindrical,skin,wire,section,rim,
    cable,lattice,bays,
)

# The close camera tracks in this armature's local chart.
EQUATOR=Z(.34)@Y(-.237)@X(1.34)
NURSERY=(2.51,.0,.0)
GYRO=Z(.117)@Y(-.623)@X(-.321)

def mirrors(s, r, h, n, extent=1., detail=False):
    """Free articulated concave mirrors on a shared trussed backplane."""
    pitch=tau/n
    sectors=slices(n)[:round(extent*n)]
    u=np.linspace(-.5,.5,13 if detail else 8)[:,None]
    def panel(u,v,lift=.0):
        edge=.5-.031-.133*abs(2.*v)**4
        skew=(.33-.081*(2.*v)**2)*v+.024*np.sin(2*pi*u)
        a=pitch*(u*2.*edge+skew)
        z=h*(v+.089*u+.056*np.sin(pi*u))
        radius=np.sqrt(r*r-z*z)+h*(.049-.11*v*v+.25*u*u+.14*u*v)+lift
        return cylindrical(radius,a,z)
    def plate(start,end,lift,metal,sub=2):
        v=np.linspace(start,end,sub)[None,:]
        p=panel(u,v,h*lift)
        uv=np.stack(np.broadcast_arrays((u+.5)*pitch*r,(v+.5)*h),axis=-1)
        s.add(skin(p,uv),sectors,metal)
    def ribs(v,height,thick,paint):
        s.add(wire(panel(u,v,h*height)[:,0],h*thick),sectors,paint)
    plate(-.5,.5,0.,MIRROR if detail else FOIL,9 if detail else 6)
    plate(-.13,-.073,.012,TITANIUM)
    for k in (-1,1):
        ribs(k*.49,.0,.031,STEEL)
        ribs(k*.409,.014,.006,GOLD)
    # Main load path arches gently over each collector.
    v=np.linspace(-.493,.49,9)
    p=panel(-.31,v,.071*h)
    a=np.arctan2(p[:,1],p[:,0])
    right=cylindrical(h*(.023+.043*(1.-4.*v*v)),a+pi*.5,h*.013)
    depth=cylindrical(h*(.037+.036*np.cos(pi*v)),a,.0)
    s.add(section(p,right,depth,FIN),sectors,TITANIUM)
    s.add(wire(p+depth,h*.012),sectors,POLISH)
    if detail:
        plate(.217,.243,.017,STEEL)
        plate(.244,.252,.021,COPPER)
        ribs(-.105,.019,.004,LUMEN)
        ribs(.441,.014,.011,DARK)
        for x in (-.439,.439,.392):
            s.add(wire(panel(x,v,.009*h),.012*h),sectors,GOLD if x<0 else DARK)
        s.add(wire(panel(.431,v,.023*h),.003*h),sectors,SILVER)
        # Fine cast shadows over the open troughs. These conical ribs
        # and the bearing below also read in silhouette on the star.
        for j in (-1,1):
            arc=np.sin(np.linspace(0,pi,len(v)))**.7
            beam=panel(j*.34*(.68+arc*.31),v,(.049+.19*arc)*h)
            s.add(wire(beam,(.012+.019*arc)*h),sectors,STEEL)
            s.add(wire(beam+depth*.39,.006*h),sectors,COPPER)
    lattice(s,n*2,r-.117*h,.0,1.05*h,.086*h,.017*h,STEEL,sweep=.61)
    rim(s,r-.167*h,.0,.077*h,.061*h,TITANIUM,n=n,fraction=.997)
    rim(s,r-.141*h,.03*h,.027*h,.03*h,GOLD,n=n,fraction=.91,taper=.43)
    for k in (-1,1):
        cable(s,r-.16*h,k*.55*h,.044*h,DARK)
        cable(s,r-.19*h,k*.541*h,.016*h,GOLD)
        rim(s,r-.1*h,k*.553*h,.077*h,.16*h,SILVER,n=n,frame=sectors,fraction=.83,taper=.61,tilt=k*.46)
        if detail:
            rim(s,r-.081*h,k*.593*h,.023*h,.091*h,COPPER,n=n,frame=sectors,fraction=.76,taper=.33)
            lattice(s,n*4,r-.17*h,k*.716*h,.269*h,-.213*h,.013*h,TITANIUM)
            cable(s,r+.051*h,k*.853*h,.021*h,STEEL)
            cable(s,r+.081*h,k*.913*h,.007*h,GOLD)
    if detail:
        with s.scope(T(z=-h*1.151)):
            bays(s,44,r+.09*h,.0,h*.433,STEEL,detail=True)
        rim(s,r+.059*h,.898*h,.193*h,.147*h,TITANIUM,n=61,fraction=.91,taper=.73)
        rim(s,r+.129*h,.947*h,.011*h,.019*h,COPPER,n=61,fraction=.69,taper=.51)
        rim(s,r+.157*h,.937*h,.041*h,.05*h,DARK,n=61,fraction=.76,taper=.53)
        rim(s,r+.176*h,.953*h,.004*h,.009*h,LUMEN,n=61,fraction=.271,taper=.14)
        lattice(s,157,r+.091*h,1.039*h,.19*h,-.119*h,.011*h,GOLD)
        cable(s,r+.197*h,1.137*h,.016*h,TITANIUM)
        cable(s,r+.221*h,1.139*h,.006*h,SILVER)
        cable(s,r+.143*h,.31*h,.011*h,COPPER)
        # Cooling banks flank alternate pressure bearings.
        t=np.linspace(-.371,.371,9)
        for k in (-1,1):
            p=cylindrical(r+h*(.16+.11*np.cos(pi*t)),t*pitch,h*(k*.62+.073*t))
            right=cylindrical(.029*h,t*pitch,k*h*(.081-.361*t*t))
            up=cylindrical(h*.037,t*pitch,.0)
            s.add(section(p,right,up,FIN),sectors[::2],STEEL)
            s.add(wire(p+up,.008*h),sectors[::2],POLISH)
            s.add(wire(p+up*.977+right*.49,.004*h),sectors[::2],LUMEN)

def flotilla(s,r,n,h,phase=.0):
    """Long chains of lenticular reflectors on offset orbits."""
    rotations=slices(n,phase)
    t=np.linspace(-.5,.5,5)[:,None]
    v=np.array([[-.5,.0,.5]])
    q=(.18+.82*np.cos(t*pi))
    p=cylindrical(r+h*(.07-.38*v*v+.12*t),t*tau*.91/n,h*(q*v+.21*t))
    s.add(skin(p),rotations,MIRROR)
    p=cylindrical(r+.08*h,t*tau*.71/n,h*(.12*t-.1*q))
    s.add(wire(p[:,0],.061*h,4),rotations,COPPER)

def heliostat():
    s=Scene()
    # Slightly offset inclinations keep the reflected bands from collapsing
    # onto a single line when the camera drops through the equator.
    trains=(
        (EQUATOR,4.87,.638,42,.083,1.,True),
        (Z(-.961)@X(.981),3.772,.511,47,-.111,.73,False),
        (Z(.941)@X(-.79),3.171,.47,51,.127,.89,False),
        (Z(-.817)@X(1.297),4.243,.211,64,-.064,.64,False),
    )
    for k,(basis,r,h,n,pace,extent,hero) in enumerate(trains):
        with s.scope(lambda c,m=basis,w=pace,i=k:m@Z(.84*i+w*c.aux[2,0])):
            mirrors(s,r,h,n,extent,hero)
            if hero:
                cable(s,r+.34,-.316,.012,SILVER)
                flotilla(s,r+.46,161,.073)
    with s.scope(lambda c:Z(.43)@X(.97)@Z(-.071*c.aux[2,0])):
        bays(s,61,5.699,.0,.18,TITANIUM)
        cable(s,5.81,.223,.008,STEEL)
        flotilla(s,5.97,127,.069)
    for i,(basis,r) in enumerate(((Z(-1.11)@X(.61),2.71),
                                  (Z(.21)@Y(.411)@X(1.07),3.46),
                                  (Z(-.47)@X(-.911),5.41),
                                  (Z(-.141)@X(1.611),6.31))):
        with s.scope(lambda c,m=basis,k=i:m@Z(.073*(-1)**k*c.aux[2,0])):
            cable(s,r,.0,.009,STEEL)
            cable(s,r+.041,.047,.004,COPPER)
            flotilla(s,r+.076,181,.041)
            flotilla(s,r+.087,278,.026,.13)
    return s

def parasol(s,n):
    """Spherical cap of a photon-pressure engine.

    The large receiving area is carried on pairs of bowed webs. In the gaps
    between sectors one sees the hot reflective side of the opposite wall.
    """
    t=np.linspace(.0,1.,30)[:,None]
    a=tau/n
    port=slices(n)
    def point(u,w,lift=.0):
        theta=.176+u*1.027
        coverage=.967-.211*u**5-.161*(1.-u)**4
        phi=a*(w*coverage+.311*np.sin(pi*u*.69))+u*.221
        r=4.19+u*.36+lift+.121*w*w-.119*np.sin(pi*u)
        return cylindrical(r*np.sin(theta),phi,r*np.cos(theta))
    def foil(lo,hi,relief,paint,count=2):
        v=np.linspace(lo,hi,count)[None,:]
        uv=np.stack(np.broadcast_arrays(t*5.,(v+.5)*1.31),-1)
        s.add(skin(point(t,v,relief),uv),port,paint)
    def stiffener(w,lift,paint,size):
        s.add(wire(point(t,w,lift)[:,0],size),port,paint)
    foil(-.5,.5,.0,MIRROR,14)
    foil(-.293,-.17,.017,TITANIUM)
    foil(-.169,-.147,.021,GOLD)
    foil(.11,.161,.016,DARK)
    foil(.29,.371,.011,FOIL)
    for d in (-1,1):
        stiffener(d*.487,.0,TITANIUM,.034)
        stiffener(d*.497,-.029,GOLD,.011)
        stiffener(d*.489,.04,SILVER,.0087)
        stiffener(d*.406,-.017,COPPER,.016)
        stiffener(d*.417,.021,GOLD,.013)
        stiffener(d*.381,.0,LUMEN,.005)
    # One uninterrupted spine on each sector, proud of the mirror.
    for sign in (-1,1):
        u=t[:,0]
        offset=sign*(.331-.146*np.sin(pi*u))
        p=point(u,offset,.094+.261*np.sin(pi*u))
        az=np.arctan2(p[:,1],p[:,0])
        right=cylindrical(.046+.057*u,az+pi*.5,.0)
        up=p*(.023+.011*np.sin(pi*u[:,None]))
        s.add(section(p,right,up,KEEL),port,STEEL)
        s.add(wire(p+up,.011),port,POLISH)
        ribs=[]
        for j in range(len(u)-1):
            ribs.append(wire(np.stack([p[j],point(u[j+1],offset[j+1],.0)]),.012,4))
        s.add(join(*ribs),port,TITANIUM)
    # Short bridges span the gaps at intervals. Hollow reverse edges read
    # as a staggered series of fine dark notches over the reflected disc.
    strips=[]
    highlights=[]
    for j in range(24):
        u=j/24
        v=np.linspace(-.49,.49,8)
        border=point(u+.016*v,v,-.003)
        strips.append(wire(border,.012 if j%4 else .026))
        if j%3==0:
            highlights.append(wire(point(u+.016*v+.007,v,-.011),.008))
    s.add(join(*strips),port,TITANIUM)
    s.add(join(*highlights),port,GOLD)

def furnace():
    s=Scene()
    with s.scope(Y(pi/2)):
        with s.scope(lambda c:Z(.081*c.aux[2,0])):
            parasol(s,27)
            bays(s,39,4.287,1.631,.414,STEEL,detail=True)
            bays(s,27,.786,4.153,.214,DARK)
            for theta in (.371,.761,1.041):
                r=4.243+.241*theta
                cable(s,r*np.sin(theta),r*np.cos(theta),.044,COPPER)
                cable(s,r*np.sin(theta),r*np.cos(theta)+.057,.011,POLISH)
        with s.scope(lambda c:Z(-.053*c.aux[2,0])):
            bays(s,41,4.614,1.391,.261,TITANIUM,detail=True)
            lattice(s,129,4.873,1.209,.361,.229,.013,GOLD)
            rim(s,4.919,1.073,.137,.127,SILVER,n=57,taper=.43,fraction=.86)
            cable(s,4.976,1.01,.021,STEEL)
            cable(s,4.996,.98,.009,COPPER)
            flotilla(s,5.331,361,.053)
        with s.scope(lambda c:Z(.097*c.aux[2,0])):
            bays(s,33,3.911,.971,.169,GOLD)
            cable(s,3.76,.961,.013,SILVER)
            flotilla(s,3.61,181,.053)
        with s.scope(lambda c:T(z=4.271)@Z(-.091*c.aux[2,0])):
            bays(s,26,.603,.0,.124,STEEL)
            cable(s,.461,-.18,.029,GOLD)
            lattice(s,78,.491,-.09,.18,-.116,.01,TITANIUM)
        with s.scope(lambda c:T(z=-.314)@X(.113)@Z(-.119*c.aux[2,0])):
            mirrors(s,2.911,.138,77,.871)
    return s

def pincers(s,n):
    """Magnetic compression heads coupled to the two polar annuli."""
    t=np.linspace(0.,1.,19)
    a=t*.381
    x=.561+.34*t+.451*np.sin(pi*t)
    z=2.197-.961*t
    p=cylindrical(x,a,z)
    d=np.sin(t*pi)
    right=cylindrical(.079+.162*d,a+pi/2,.017)
    up=cylindrical(.099+.081*d,a,.071)
    m=slices(n)
    s.add(section(p,right,up,KEEL),m,STEEL)
    s.add(wire(p+up,.017),m,GOLD)
    for side in (-1,1):
        s.add(wire(p+side*right*.74+up*.86,.011),m,TITANIUM)
        s.add(wire(p+side*right*.6+up*.931,.003),m,LUMEN)
        s.add(wire(p+side*right*.81-up*.61,.013),m,GLOW)

def ejecta(s):
    """Two showers of fine material. Launch delays and velocities are in
    emitter space. The vertex stage follows the expanding live surface.
    """
    rng=np.random.default_rng(8151)
    n=2147
    # Tapered needle along local +Z, closed to retain its end-on glint.
    shape=Shape([(-1,0,0),(.5,.866,0),(.5,-.866,0),(0,0,-1),(0,0,.071)],
                [(0,1,3),(1,2,3),(2,0,3),(0,4,1),(1,4,2),(2,4,0)])
    factors=rng.uniform(.0,1.,n)**2
    directions=unit(rng.normal(size=(n,3)))
    x=unit(np.cross(directions,[0,1,0]))
    y=np.cross(directions,x)
    size=(.001+.006*factors)[:,None]
    m=series(np.broadcast_to(NURSERY,(n,3)))
    m[:,:3,0]=x*size
    m[:,:3,1]=y*size
    m[:,:3,2]=directions
    materials=np.tile(ARC,(n,1))
    materials[:,7]=208
    materials[:,10]=rng.normal(3.13,.263,n)
    materials[:,11]=rng.uniform(.43,3.8,n)
    s.add(shape,m,materials)

def ember():
    from solar_induction import trumpet,heat_exchangers,stator
    s=Scene()
    ejecta(s)
    with s.scope(T(NURSERY)@Z(-.417)@X(1.137)):
        for side in (-1,1):
            with s.scope(X(pi if side<0 else .0)):
                trumpet(s)
                heat_exchangers(s)
            with s.scope(lambda c,j=side:X(pi if j<0 else .0)@Z(.161*c.aux[2,0])):
                pincers(s,13)
                bays(s,24,.651,2.041,.31,TITANIUM,detail=True)
                cable(s,.421,2.29,.029,GOLD)
                cable(s,.393,2.329,.008,LUMEN)
                lattice(s,53,.811,1.993,.61,.41,.018,STEEL)
                rim(s,1.321,1.76,.19,.231,SILVER,n=26,fraction=.917,taper=.63)
                cable(s,1.413,1.741,.021,COPPER)
                cable(s,1.146,1.291,.021,TITANIUM)
                cable(s,1.109,1.276,.009,GLOW)
        with s.scope(lambda c:Z(-.171*c.aux[2,0])):
            bays(s,36,2.031,.0,.213,STEEL,detail=True)
            cable(s,2.146,.211,.024,GOLD)
            cable(s,2.16,-.211,.011,SILVER)
            lattice(s,93,2.147,.0,.461,.016,.009,TITANIUM)
            flotilla(s,2.311,161,.061)
    with s.scope(T(NURSERY)@GYRO):
        stator(s)
    with s.scope(lambda c:T(NURSERY)@GYRO@Z(.123*c.aux[2,0])):
        bays(s,51,2.617,.0,.191,TITANIUM,burn=BLUE)
        cable(s,2.743,.0,.017,SILVER)
        cable(s,2.803,.0,.007,GOLD)
        flotilla(s,3.287,127,.069)
    return s
