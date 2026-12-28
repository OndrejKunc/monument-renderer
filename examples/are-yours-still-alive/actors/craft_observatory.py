"""An instrument on the meridian, in a dome opened by its observers.

The telescope points along local +Z, on trunnions 8 metres off the floor.
The shutter leaves, altitude carriage and the crew's handwheel keep a
single continuous clock over the objective detail and the wide reveal.
"""
from form import *
from embers import spray

PIVOT=8.04
BRASS=mat("cf863d",.81,.273,.0,.32,421)
GOLD=mat("ffcf78",.864,.231,.0,.162,421)
GREEN=mat("26595c",.62,.34,.0,.49,421)
BLUE=mat("123444",.497,.273,.0,.47)
IRON=mat("252936",.673,.375,.0,.47)
STEEL=mat("a6abaf",.853,.263,.0,.327)
EBONY=mat("1e191d",.21,.416,.0,.36,420)
OAK=mat("75492f",.113,.417,.0,.53,420)
TIMBER=mat("643923",.077,.369,.0,.17,840)
BLACK=mat("100f13",.573,.481,.0,.346)
LENS=mat("0a2542",.45,.16,.0,.0,832)
BULB=mat("ffe2a8",.07,.363,7.1,.07,833)
STONE=mat("aca39c",.0,.746,.0,.68,2)
STEAM=mat("3a424e",.38,.503,.0,.47)
COBALT=mat("161b2a",.13,.478,.0,.672)
ENAMEL=mat("e9d8b8",.33,.291,.0,.212)
R=18.41
DRUM=5.28
OPEN=6.41

def sweep(t):
    return smooth(57.28,64.12,t)

def opening(t):
    return .671+6.48*smooth(57.22,63.26,t)

def alignment(t):
    return .371+.229*sweep(t)

def aim(c):
    return T(0,PIVOT,0)@X(-alignment(c.t))

def band(s,at,outer,width,thickness,color,rot=I,n=128):
    s.add(wheel(1.-width/outer,n),T(at)@rot@S(outer,thickness,outer),color)

def bolts(s,root,n,radius,size,finish=STEEL):
    parts=[root@Z(tau*(i+.5)/n)@T(x=radius) for i in range(n)]
    s.add(drum(6),v(parts)@X(pi/2)@S(size,size*.96,size),finish)
    s.add(drum(16),v(parts)@T(z=-.4*size)@X(pi/2)@S(1.37*size,size*.31,1.37*size),BLACK)

def dial(s,at,r,root=I,steps=216):
    with s.scope(T(at)@root):
        band(s,(0,0,0),r,r*.199,.053,EBONY,X(pi/2))
        for a,b,col in [(.992,.013,BRASS),(.943,.006,GOLD),(.859,.003,GOLD),(.816,.011,BRASS)]:
            s.hoop((0,0,.027),a*r,b*r,col,X(pi/2),n=161)
        p=np.arange(steps)
        line=np.where(p%12==0,.09,np.where(p%3==0,.051,.028))
        ticks=[Z(tau*i/steps)@T(r*(.934-.5*w),0.,.032)@S(r*w,r*.004,.009) for i,w in enumerate(line)]
        s.add(cube(0),ticks,ENAMEL)
        for i in range(0,steps,12):
            with s.scope(Z(tau*i/steps)@T(0.,r*.963,.036)):
                s.add(ball(11,7),S(.011*r),GOLD)
                for k in (-1,1):
                    s.link((k*.004*r,-.008*r,.0),(k*.022*r,.002*r,.0),r*.0021,BRASS,6)

def lantern(s,m,scale=1.):
    with s.scope(m@S(scale)):
        s.add(lathe([(.0,-.021),(.198,-.021),(.212,.043),(.143,.073),(.141,.117),(.103,.134)],28),I,IRON)
        s.add(ball(27,15),T(y=.284)@S(.118,.192,.118),BULB)
        for y in (.137,.431,.461):
            s.hoop((0,y,0),.141,.012,BRASS,n=25)
        s.add(lathe([(.15,.468),(.182,.51),(.072,.553),(.05,.603),(.0,.631)],26),I,BRASS)
        for k in range(6):
            a=tau*k/6.
            s.cyl((.133*cos(a),.289,.133*sin(a)),.008,.341,IRON,n=7)

def glass(s):
    # The lens is a shallow spherical cap. A multi-coated bevel, internal
    # stops and the engraved bezel preserve the star between the shots.
    t=np.linspace(0,tau,281)[None,:]
    u=np.linspace(.0,1.,77)[:,None]
    s.add(surface(u*np.cos(t),u*np.sin(t),.077*(1.-u**2),flip=True),T(z=7.431)@S(1.467,1.467,1.),LENS)
    for i in range(13):
        band(s,(0,0,7.412+.018*i),1.511+.006*i,.057,.027,TRIM if i%4==0 else BLACK,X(pi/2),192)
    dial(s,(.0,.0,7.627),1.897,I,360)
    for r,z,d,w,col in [(1.572,7.637,.044,.023,BRASS),(1.646,7.606,.039,.037,IRON),
                        (1.886,7.637,.071,.036,GOLD),(1.926,7.578,.236,.071,BRASS),
                        (1.879,7.384,.22,.038,BLACK),(1.85,7.251,.219,.119,BRASS)]:
        band(s,(.0,.0,z),r,w,d,col,X(pi/2),172)
    bolts(s,T(z=7.705),48,1.893,.018)
    for i in range(18):
        with s.scope(Z(i*tau/18)@T(1.91,.0,7.31)):
            s.box((.0,.0,.0),(.103,.163,.427),BRASS,.094)
            for k in (-1.,1.):
                s.cyl((.061,.0,k*.122),.036,.046,STEEL,Z(pi/2),n=8)

TRIM=mat("ba743a",.746,.238,0,.261,421)

def tube(s):
    # Sections of rolled brass with laced trusses and matching finder.
    s.add(lathe([(.029,-8.182),(.28,-8.1),(.34,-7.72),(.71,-7.47),
                 (.794,-6.27),(1.133,-5.941),(1.239,-4.543),
                 (1.364,-2.36),(1.491,-.081),(1.524,7.292)],144),X(pi/2),GREEN)
    for z,r,h,dye in [(-7.914,.34,.32,IRON),(-7.55,.411,.28,BRASS),(-6.919,.814,1.1,OAK),
                       (-5.172,1.187,1.49,BRASS),(-2.427,1.412,3.54,BLUE),(.0,1.611,1.52,IRON),
                       (2.37,1.561,3.31,BRASS),(5.27,1.587,2.52,BLUE),(6.853,1.75,.71,BRASS)]:
        s.cyl((0.,0.,z),r,h,dye,X(pi/2),n=137,b=.019)
        for k in (-1,1):
            band(s,(0.,0.,z+h*.44*k),r*1.061,.143*r,.111*r,IRON,X(pi/2))
            s.hoop((0,0,z+h*.445*k),r*1.053,.017*r,GOLD,X(pi/2),n=144)
    for z in (-4.2,-2.35,.716,2.172,3.911,5.48,6.43):
        r=1.532 if z<0. else 1.714
        band(s,(.0,.0,z),r,.136,.172,BRASS,X(pi/2))
        for d in (-.086,.072):
            s.hoop((.0,.0,z+d),r,.018,GOLD,X(pi/2))
        bolts(s,T(z=z+.103),30,r-.061,.028)
    for i in range(12):
        with s.scope(Z((i+.5)*tau/12)):
            s.link((1.758,0.,.617),(1.758,0.,7.28),.026,STEEL)
            s.link((1.512,0.,-.611),(1.178,0.,-5.73),.023,BRASS)
            for j in range(4):
                z0,z1=[.63,2.17,3.911,5.48,6.43][j:j+2]
                for k in (-1.,1.):
                    s.link((1.712,.377*k,z0),(1.747,-.381*k,z1),.012,IRON,n=8)
                s.box((1.697,.0,z1),(.21,.149,.213),BRASS,.095)
                s.cyl((1.818,.0,z1),.046,.043,STEEL,Z(pi/2),n=6)
    with s.scope(Z(-.48)):
        for z in (-4.72,-1.481):
            s.box((.0,1.616,z),(.11,.891,.246),GOLD,.051)
            s.hoop((0,1.917,z),.207,.034,BRASS,X(pi/2))
        s.cyl((0,1.915,-2.981),.186,5.917,BLUE,X(pi/2),n=64)
        for z in (-5.947,-5.681,-.419,-.313,-.078):
            s.cyl((0.,1.915,z),.213,.097,BRASS,X(pi/2),n=64)
    glass(s)

def pedestal(s):
    # Circular floor, massive declination trunnions and their azimuth scale.
    for y,r,h,col in [(.297,4.87,.61,COBALT),(.664,4.619,.147,BRASS),(.938,4.453,.44,IRON),
                      (1.244,4.471,.164,BRASS),(1.481,4.195,.318,BLUE),(1.711,3.911,.149,IRON)]:
        s.cyl((0,y,0),r,h,col,n=122)
    for k in (-1,1):
        with s.scope(T(x=k*2.347)):
            for h,r,col in [(2.13,1.52,BLUE),(2.39,1.437,BRASS),(2.51,1.29,IRON)]:
                s.box((.0,h,.0),(1.22,.27,2*r),col,.059)
            s.add(lathe([(1.281,2.52),(1.203,2.92),(.731,6.712),(.956,7.263),(1.016,PIVOT)],63,18,.046),
                  S(.452,1.,1.),BLUE)
            for i in (-1.,1.):
                s.beam((.0,2.49,2.116*i),(.0,7.996,.421*i),.424,.29,IRON)
                s.link((.0,2.64,2.513*i),(.0,7.01,.881*i),.071,GOLD)
                s.link((.0,2.641,2.716*i),(.0,4.916,3.108*i),.074,BRASS)
                s.link((.0,4.916,3.108*i),(.0,6.186,.0),.057,BRASS)
            with s.scope(T(y=PIVOT)@Y(k*pi/2)):
                s.cyl((0,0,-.262),.776,2.29,IRON,X(pi/2),n=83)
                s.cyl((0,0,.0),1.368,.772,BRASS,X(pi/2),n=96)
                s.hoop((0,0,.243),1.36,.063,GOLD,X(pi/2))
                dial(s,(.0,.0,.409),1.363)
                bolts(s,T(z=.422),21,1.024,.048)
                with s.scope(lambda c,k=k:Z(k*alignment(c.t))):
                    for i in range(8):
                        s.add(cube(.041),Z(pi*i/4)@T(x=.64,z=.424)@S(.737,.119,.114),BLUE)
                    s.cyl((0,0,.481),.542,.213,IRON,X(pi/2),n=64)
                    s.cyl((0,0,.692),.483,.211,BRASS,X(pi/2),n=64)
                    s.cyl((0,0,.813),.293,.384,GOLD,X(pi/2),n=10)
        # Counterweights by the front carriage.
        for z in (-2.681,2.681):
            s.cyl((k*2.347,3.2,z),.485,1.221,STEEL,n=48)
            for y in np.arange(2.612,3.89,.165):
                s.cyl((k*2.347,y,z),.52,.053,IRON,n=37)

def meridian(s):
    # Boards under the walkway and many columns up to the moving dome.
    s.cyl((0.,-.25,0.),R,.5,OAK,n=161)
    for i in range(10):
        band(s,(0.,.019,0.),4.57+1.29*i,.047,.034,BRASS)
    for i in range(36):
        yaw=i*tau/36
        with s.scope(Y(yaw)):
            s.box((0,DRUM*.5,R),(.179*R,DRUM,.331),COBALT,.021)
            for j in range(6):
                s.box((-.232+j*.086,2.22,R-.29),(.046,4.49,.18),IRON,.073)
            for h,r,w in [(.33,.56,.091),(4.31,.327,.122),(4.91,.516,.12)]:
                s.box((.0,h,R-.16),(.186*R,w,r),BRASS,.036)
            s.link((.0,.037,5.61),(.0,.037,R-.32),.018,BRASS)
            lantern(s,T(.0,3.119,R-.49),1.31)
            s.box((.0,3.107,R-.28),(.51,.176,1.276),BRASS)
    for r,h,col in [(R-.39,DRUM-.164,BRASS),(R-.32,DRUM-.024,GOLD),(R-.436,DRUM-.276,IRON)]:
        s.hoop((0.,h,0.),r,.091,col,n=238)
    # Parallel meridians, the arc of each shutter and the shutter tracks.
    positions=np.linspace(asin(OPEN/R),.5*pi,93)[:,None]
    arcs=np.linspace(.0,pi,130)[None,:]
    for k in (-1.,1.):
        s.add(surface(k*R*np.sin(positions),DRUM+R*np.cos(positions)*np.sin(arcs),
                      R*np.cos(positions)*np.cos(arcs),flip=k<0),I,STEAM)
        for i in range(10):
            a=asin(OPEN/R)+i*.119
            with s.scope(T(k*(R-.32)*sin(a),DRUM,.0)@Y(pi/2)):
                r=(R-.34)*cos(a)
                s.add(arch(r-.327,r+.488,.282,n=90),I,IRON)
                s.add(arch(r-.37,r-.306,.327,n=88),I,BRASS)
                for j in range(23):
                    s.add(cube(.042),Z(pi*j/22)@T(x=r-.2)@S(.491,.286,.418),IRON)
        for j in range(19):
            a=j*pi/18
            for d,w,col in [(.673,.157,IRON),(.81,.021,BRASS)]:
                s.add(arch(R-d-w,R-d+w,.193,asin(OPEN/R),.5*pi,n=48),
                    T(y=DRUM)@X(pi/2-a)@Z(pi*.5)@S(1.,k,1.),col)
        midr=sqrt(R**2-OPEN**2)
        with s.scope(lambda c,k=k:T(k*opening(c.t),DRUM,0.)):
            b=np.linspace(.0,pi,117)[:,None]
            x=np.linspace(.0,OPEN,8)[None,:]*k
            r=midr-1.024
            s.add(surface(x,np.sin(b)*r,np.cos(b)*r,flip=k<0.),I,BLUE)
            for j in range(28):
                m=X(-pi*j/27)
                s.add(cube(.02),m@T(k*OPEN*.5,.0,r-.09)@S(OPEN,.091,.314),IRON)
                for xx in (.42,3.1,5.71):
                    s.add(cube(.041),m@T(k*xx,.0,r-.27)@S(.137,.213,.082),BRASS)
            for a in [.0,.41,3.0,5.8]:
                s.add(arch(r-.387,r,.24,n=91),T(x=k*a)@Y(pi/2),BRASS if a==0 else IRON)
                s.add(arch(r-.435,r-.357,.086,n=91),T(x=k*a)@Y(pi/2),GOLD)
            for a in np.arange(.16,2.98,.33):
                s.add(ball(11,7),X(-a)@T(k*.07,.0,r-.518)@S(.064),BULB)

def rail(s,a,b,n=9):
    a,b=v(a),v(b)
    for t in np.linspace(.0,1.,n):
        pt=mix(a,b,t)
        s.link(pt,pt+v([.0,1.113,.0]),.038,IRON)
        s.add(ball(13,9),T(pt+v([0,1.116,0]))@S(.066),GOLD)
        for d in (.14,.593,1.04):
            s.cyl(pt+v([.0,d,.0]),.049,.106,BRASS,n=11)
    for d,r,col in [(1.116,.046,BRASS),(.572,.024,IRON),(.183,.017,IRON)]:
        high=v([0.,d,0.])
        s.link(a+high,b+high,r,col)

def deck(s):
    s.box((0,1.91,-8.71),(13.672,.31,5.46),IRON)
    for j in range(23):
        s.box((.0,2.1,-11.27+.233*j),(13.431,.083,.231),TIMBER,.03)
    for k in (-1.,1.):
        for x in (3.17,6.47):
            for z in (-6.257,-10.78):
                s.cyl((k*x,.93,z),.16,1.864,IRON,n=13)
        rail(s,(1.76*k,2.13,-6.041),(6.721*k,2.13,-6.041))
        rail(s,(6.721*k,2.13,-6.041),(6.721*k,2.13,-11.24))
        for j in range(12):
            with s.scope(T(6.96*k+.327*j*k,2.037-.177*j,-8.967)):
                s.box((0.,.0,.0),(.368,.105,2.479),OAK,.042)
                s.box((.13*k,.036,.0),(.031,.035,2.468),BRASS)
        rail(s,(k*6.79,2.13,-10.13),(k*10.689,.0,-10.13),9)
        for x in (1.746,6.716):
            lantern(s,T(k*x,3.271,-6.044),1.1)

def hall():
    s=Scene()
    meridian(s)
    pedestal(s)
    with s.scope(aim):
        tube(s)
    deck(s)
    from craft_observers import astronomers
    astronomers(s)
    spray(s,4468,pos=(.0,6.,-.17),spread=(14.,10.,22.),vel=(.127,.059,.011),
          variation=(.08,.04,.031),color=(1.68,.78,.31),life=7.,r=.0037,mode=0,seed=2181)
    return s

def illumination(c):
    f=sweep(c.t)
    c.type=832.
    c.key=(2.76+1.611*f,4.51+1.881*f,7.36+1.816*f)
    c.sun=(-.197,.69,.851)
    c.sky=(.019,.043,.107)
    c.horizon=(.217,.273,.418)
    c.fog=(.041,.071,.121)
    c.cloud=c.dust=0
    c.density=.011
    c.ambient=.24
    c.penumbra=.022
    c.interior=1.
    c.stars=1.
    c.rays=.067
    c.shadow=(.0,7.,-.81,18.3)
    c.env=.37
    c.probe=(1,.561,.148)
    c.bloom=.51
    c.contrast=1.121
    c.exposure=.641
    c.shade(0,.71,(.0,5.,-.47),8.)
    c.lamp(0,(-6.37,9.81,6.617),(296.,129.7,37.78),1.533,.006)
    c.lamp(1,(6.187,4.37,-3.583),(128.,61.1,14.4),1.371,.004)
    c.lamp(2,(-2.741,3.98,-6.11),(44.8,19.1,5.1),.746,.013)
    c.lamp(3,(1.89,4.06,-6.03),(36.1,16.3,4.23),.52,.012)
    c.lamp(4,(.0,13.43,-2.81),(91.3,136.5,271.4),2.484,.012)
    c.lamp(5,(4.07,8.107,6.894),(131.,153.9,346.7),2.09,.009)
    c.aux[4]=[opening(c.t),f,alignment(c.t),.0]

def optic(c):
    illumination(c)
    u=c.u
    k=.47*u+.53*ease(u)
    place=aim(c)
    def world(x,y,z):
        return (place@v([x,y,z,1.]))[:3]
    c.lamp(5,(1.714,14.871,8.417),(53.,91.,157.),1.389,.006)
    eye=world(.0+4.841*k*k,.03+1.291*k,8.491+6.029*k-1.719*k*k)
    target=world(-.01+.348*k,.03-.46*k,7.497-3.871*k*k)
    c.camera(eye,target,40.31+4.1*u,roll=-.31-10.81*k,near=.044,far=210.,aperture=.019+.064*k)
    c.focus=float(norm(eye-world(.37*k,.03,7.481-.847*k))[0])
    c.aux[4,3]=k
    # Carry the bearing of the sea camera into the first air-to-glass
    # surface. The projected point on the moving cap, in the local units
    # of glass(), is the same one used by the coating shader.
    dx,dy,dz=axes(v([16.02,-47.504,-29.17]),1.233*rad)
    span=tan((49.41+7.*int(c.tall))*.5*rad)
    c.aux[0]=[*(dx*span),c.ar]
    c.aux[1,:3]=dy*span
    c.aux[2,:3]=-dz
    c.aux[5,:3]=unit(-dz+.16*span*dy)
    px,py=-.0068-.47*k,.059-.36*k
    c.aux[3,:3]=world(px*1.467,py*1.467,7.431+.077*(1.-px*px-py*py))
    through=smooth(57.25,57.816,c.t)
    c.exposure=mix(.859,c.exposure,through)
    c.bloom=mix(.674,c.bloom,through)
    c.lens_grade=.236*(1.-through)
    c.grit=mix(.713,c.grit,through)

def rise(c):
    illumination(c)
    u=c.u
    k=.711*u+.289*ease(u)
    eye=v([-4.113-2.007*k,3.268+1.01*k,-10.491-5.61*k])
    target=v([-1.571+2.112*k,4.181+4.043*ease(u),-7.411+8.621*k])
    c.camera(eye,target,57.9+5.82*u,roll=1.711-2.948*u,near=.064,far=195.,aperture=.027+.011*k)
    c.aux[4,3]=1.
    c.focus=float(norm(eye-mix(v([-2.14,3.81,-8.46]),v([.0,8.04,.0]),smooth(.03,.81,u)))[0])
    c.exposure=.727
    c.shade(2,.851,(.0,3.1,-7.),6.09)
