"""A cemetery outside the city. Distances are in metres.

Two pieces of jewellery from the clasp and the flower offered by the
machine are the measure of the first frame. The wide has precisely the
same arrangements on the common stone. Only the small flame is alive.
"""
from functools import lru_cache
from math import sin, cos, pi, tau, atan2
from types import SimpleNamespace
import numpy as np
from monument.geometry import Scene, mat, ball, rim, drum, lathe, cube, solid, ribbon, surface, join, Shape
from monument.space import T, S, X, Y, Z, v, I, ease, smooth, mix, unit, bar

GNEISS=mat('736e65',.017,.53,0,.35,601)
SLATE=mat('343c47',.077,.371,0,.21,601)
PEARL=mat('908777',.033,.539,0,.18,601)
SHALE=mat('3d403f',.021,.76,0,.33,601)
BRONZE=mat('8d673d',.777,.377,0,.27,602)
INLAY=mat('c6a463',.76,.341,0,.19,602)
GOLD=mat('f4bb66',.854,.197,0,.16,603)
JADE=mat('117e72',.371,.136,0,.21,604)
RUBY=mat('990819',.019,.731,0,.0,605)
LEAF=mat('60542e',.0,.76,0,.19,606)
FIELD=mat('37362c',.0,.881,0,.91,607)
REED=mat('777059',.0,.79,0,.71,608)
CINDER=mat('331a12',.0,.81,.0,.01,609)
FLARE=mat('ffb16c',.0,.71,1.,.0,610)
WAX=mat('e5c597',.019,.61,0,.29,611)
SOOT=mat('180f0d',.03,.82,0,.01,612)
SILHOUETTE=mat('222934',.3,.51,0,.18,613)
EMBER=mat('ffd587',.0,.51,1.,0.,614)

TABLE=.193
WICK=v([.057,TABLE+.157,.368])
# The score is in the recorded time base of the song, including the cut.
LAST=98.031
FIRST=96.30

def candlelight(t):
    # It strains in the breeze, flares once, then goes out on 'died'.
    flare=.571*np.exp(-((t-(LAST-.119))/.057)**2)
    return (1.+.041*cos(21.*t)+.026*sin(49.*t)+.079*sin(9.*t)+flare)*(1.-smooth(LAST-.064,LAST+.053,t))

def plaque(width,top,base,depth,segments=45):
    # A shoulder and a softly rising arch, cut from one piece of stone.
    a=np.linspace(0.,pi,segments)
    h=.321*width
    x=.5*width*np.cos(a)
    y=top-h+h*np.sin(a)**.811
    return solid([(-.5*width,base),(.5*width,base),*zip(x,y)],depth)

def outline(w,top,foot,z,r,steps=49):
    a=np.linspace(0.,pi,steps)
    x=.5*w*np.cos(a)
    y=top-.321*w+.321*w*np.sin(a)**.811
    p=np.column_stack((x,y,x*0.+z))
    path=np.vstack([[.5*w,foot,z],p,[-.5*w,foot,z],[.5*w,foot,z]])
    return ribbon(path,r,9)

def letters(seed,length=.411):
    # Incised short stems, dots and triangles, not a terrestrial alphabet.
    rng=np.random.default_rng(seed)
    strokes=[]
    x=-length*.5
    while x<length*.5-.023:
        w=rng.uniform(.026,.036)
        y=rng.uniform(-.002,.002)
        h=rng.uniform(.027,.047)
        side=rng.choice((-1,1))
        m=T(x+w*.5,y,0.)@S(side,1.,1.)
        w*=.367
        which=int(rng.integers(6))
        path=[[(w,h),(-w,.62*h),(-w,0.)], [(-w,h),(.0,0.),(w,h)],
              [(w,.5*h),(-w,h),(-w,0.),(w,.32*h)], [(-w,h),(-w,0.),(w,.41*h)],
              [(-w,.93*h),(.0,.43*h),(w,h),(.0,.0)], [(w,h),(w,0.),(-w,.0)]][which]
        for a,b in zip(path[:-1],path[1:]):
            strokes.append(drum(7,0.).place(m@bar([*a,0.],[*b,0.],.00237)))
        if rng.random()<.45:
            strokes.append(ball(8,4).place(m@T(.911*w,h*.137,.0)@S(.00367)))
        x+=w*3.46
    return join(*strokes)

def likeness(s,k):
    # Cast the actual nape and overlapping crest plates of each of the
    # pair in low relief. Gold is reserved for the edges of the shell.
    from vesper_people import head,HEAD,GILT
    portrait=T(0.,.963,.132)@S(.889,.787,.214)@Y(pi+.317*k)@T(0.,-1.91,.094)
    def push(shape,surf,bone,*args):
        if bone==HEAD:
            s.add(shape,portrait,GOLD if np.array_equal(surf,GILT) else BRONZE)
    head(push,2,int(k<0))

def monument(s,k):
    # Marble is light enough to read after the flame dies. The bronze
    # print sits in a dark oval cut under the stone's lip.
    with s.scope(T(.453*k,.0,-.038)@Y(-.066*k)@S(1.,1.+.021*k,1.)):
        s.add(plaque(.756,1.417,.141,.196),I,GNEISS)
        s.add(plaque(.713,1.399,.216,.039),T(z=.096),PEARL)
        s.add(plaque(.649,1.369,.231,.019),T(z=.114),GNEISS)
        s.add(outline(.671,1.378,.249,.116,.0057),I,BRONZE)
        s.add(outline(.619,1.353,.277,.124,.0021),I,INLAY)
        s.add(outline(.747,1.416,.227,.097,.0081),I,GNEISS)
        for side in (-1.,1.):
            r=.34*side
            s.cyl((r,.712,.104),.019,.911,PEARL,n=21)
            for y in (.282,.307,1.116,1.143):
                s.hoop((r,y,.104),.019,.0027,BRONZE,n=19)
        c=T(.0,.964,.128)@X(pi*.5)@S(.178,.019,.219)
        s.add(drum(97),c,SLATE)
        for r,tint,t in ((1.046,BRONZE,.029),(1.003,INLAY,.016),(.971,BRONZE,.021)):
            s.add(rim(t,107,9),T(.0,.964,.136)@X(pi*.5)@S(.178*r,.211,.219*r),tint)
        likeness(s,k)
        s.add(letters(273+k),T(0.,.599,.125)@S(1.09,1.19,1.),BRONZE)
        s.add(letters(37+k),T(0.,.511,.125)@S(.831,.717,1.),SLATE)
        s.add(letters(91+k),T(0.,.463,.125)@S(.591,.674,1.),SLATE)
        for y in (.69,.388):
            for side in (-1.,1.):
                s.pipe([(side*x,y+.004*sin(19.3*x),.125) for x in np.linspace(.029,.213,14)],
                       np.linspace(.0027,.00067,14),INLAY,7)
            s.add(ball(11,7),T(.0,y,.126)@S(.017,.006,.0037),BRONZE)
            s.add(ball(11,7),T(.0,y,.126)@S(.006,.017,.0037),BRONZE)
        for h,w,d,y,m in [(.063,.864,.408,.182,SLATE),(.047,.836,.361,.237,GNEISS),
                            (.013,.814,.339,.26,BRONZE),(.041,.791,.321,.283,PEARL)]:
            s.box((.0,y,.0),(w,h,d),m,.097)

def shared_stone(s):
    # Two burial beds, a common sill and a single, small votive lamp.
    for k in (-1,1):
        monument(s,k)
        s.box((.453*k,.062,.627),(.867,.149,1.751),SHALE,.077)
        s.box((.453*k,.129,.711),(.819,.066,1.561),GNEISS,.097)
        s.box((.453*k,.157,.997),(.717,.022,.813),SLATE,.151)
        s.box((.453*k,.161,.997),(.678,.023,.774),SHALE,.161)
    s.box((0.,.101,.129),(1.846,.171,.893),SLATE,.067)
    s.box((0.,TABLE-.027,.137),(1.876,.054,.913),GNEISS,.093)
    s.box((0.,TABLE-.049,.591),(1.811,.003,.0019),BRONZE,.041)
    # A narrow inset metal line and two stone cut lines.
    for z in (.543,.508,.513):
        s.box((0.,TABLE,z),(1.676,.0014,.0021),BRONZE if z==.543 else SLATE,.143)
    lamp=T(WICK)@T(y=-.157)
    with s.scope(lamp):
        s.add(lathe([(.0,0.),(.043,.0),(.049,.005),(.045,.013),(.033,.017),
                     (.031,.029),(.037,.042),(.048,.051),(.051,.057),
                     (.053,.063),(.047,.065),(.039,.057),(.0,.031)],97,18,.019),I,BRONZE)
        for radius,y,t in [(.047,.007,.0021),(.034,.016,.0011),(.033,.037,.0013),(.051,.061,.0011)]:
            s.hoop((0.,y,0.),radius,t,GOLD,n=81)
        s.add(lathe([(.0,.039),(.029,.04),(.028,.114),(.028,.151),(.026,.154),(.017,.144),(.0,.143)],
                    89,9,.017,True),I,WAX)
        for i in range(13):
            m=Y(i*tau/13)
            h=.009+.016*(cos(1.61*i)+1.)
            s.add(ball(15,9),m@T(.027,.151-h*.5,0.)@S(.0023,.563*h,.0042),WAX)
        s.pipe([(0,.142,0),(.0,.151,.0),(.003,.158,0),(.004,.162,.001)],.00179,SOOT,9)
        s.add(ball(15,9),T(.004,.162,.001)@S(.0026),CINDER)

def keepsakes(s):
    from vesper_hand import torc,rough_in,WRIST
    # Measure the band's contact with the shelf. It is the same
    # double twist with nineteen stones that was fitted on each wrist.
    skin,_=rough_in(.00133)
    ornaments=list(torc(skin))
    centre=WRIST+.0041*v([.596,-.803,0.])
    for k in (-1,1):
        pose=Y(-.29*k)@X(-.197)@Z(atan2(.596,-.803))@T(-centre)
        parts=[(piece.place(pose),name) for piece,name in ornaments]
        low=min(float(p.data[:,1].min()) for p,_ in parts)
        m=T(k*.047+.003,TABLE-low,.472+k*.003)
        for mesh,kind in parts:
            s.add(mesh,m,JADE if kind=='jade' else GOLD)

def rose(s):
    from field_hand import flower,CALYX,foliate
    from scipy.interpolate import CubicSpline
    # Reuse the unfurling rose down to each rolled edge. Lose the fresh
    # dew, curl down the guards and turn its face towards the stone.
    fresh=Scene()
    flower(fresh)
    c=SimpleNamespace(t=91.,local=1.96,u=1.)
    poses=[None]
    for parent,pose in fresh.transforms[1:]:
        if not callable(pose) and np.allclose(pose,CALYX):
            poses.append(I)
        elif poses[parent] is None:poses.append(None)
        else:poses.append(poses[parent]@(pose(c) if callable(pose) else pose))
    seat=Y(-.479)@X(.879)@S(.0241,.0237,.0223)
    parts=[]
    for mesh,m,material,index,extra in fresh.items:
        tag=material[7]
        if poses[index] is None or tag==521:continue
        model=poses[index]@v(m)
        if tag==463:
            j=extra[0]
            if j<.5 and extra[1] in (3,6):continue
            model=model@Z(-.171*(1.-j/7.)**2)
        piece=mesh.place(seat@model)
        parts.append((piece,RUBY if tag in (463,523) else LEAF,extra))
    low=min(p.data[:,1].min() for p,_,_ in parts)
    bud=v([-.139,TABLE-low-.0011,.414])
    for mesh,material,extra in parts:
        s.add(mesh,T(bud),material,extra=extra)
    pts=v([bud,bud+v([.023,-.01,-.013]),(-.027,TABLE+.011,.312),
           (.051,TABLE+.003,.288),(.134,TABLE+.005,.266),(.24,TABLE+.003,.211)])
    stalk=CubicSpline([.0,.07,.36,.57,.79,1.],pts)
    u=np.linspace(.0,1.,137)
    s.pipe(stalk(u),.0023+.0017*np.exp(-19.*u),LEAF,17)
    for i,(q,ang,g) in enumerate(((.229,2.733,.024),(.337,.927,.025),(.649,-.617,.032),(.69,1.16,.024))):
        leaves=Scene()
        foliate(leaves,I,1.,i*1.41)
        m=T(stalk(q))@Y(ang)@Z(.23)@S(g)
        for mesh,pose,_,_,extra in leaves.items:
            s.add(mesh,m@pose,LEAF,extra=extra)
    # A rim of fallen petals has curled in on itself. Their undersides
    # follow the stone rather than penetrating it.
    rng=np.random.default_rng(411)
    for i,(x,z) in enumerate([(-.182,.51),(-.107,.523),(-.159,.563),(.132,.435),(.217,.344),
                              (-.212,.369),(.216,.496),(-.387,.473),(-.226,.483),(.397,.319),(.691,.351)]):
        t=np.linspace(0.,1.,45)[:,None]
        u=np.linspace(-1.,1.,47)[None,:]
        w=(np.sin(2.371*t)**.641*.811+.177)*(1.-.311*u*u*t)
        lx=.023*w*u
        lz=.031*t*(1.-.274*abs(u)**3)+.003*cos(i)*u*u
        ly=(.009+.003*cos(i))*(.041+u*u)*t**1.41+.0011*np.sin(7.7*t+i)+.0023*t**5*np.cos(7.9*u+i)
        mesh=surface(lx,ly-ly.min()+.00004,lz,uv=np.stack(np.broadcast_arrays(.5+.5*u,t),axis=2))
        rest=T(x,TABLE,z)@Y(i*2.39)@S(rng.uniform(.77,1.393))
        if i==1:
            # One guard petal lets go and tips about its point of contact.
            # Sample the floor support function for each pose, including
            # the little recoil as the rolled tip touches down.
            def falling(c,rest=rest,mesh=mesh):
                t=c.t-FIRST
                q=smooth(.137,.614,t)
                h=smooth(.336,.651,t)
                tap=(1.-h)+.123*sin(pi*smooth(.65,.847,t))
                rot=Y(1.47*(1.-q))@Z(-1.073*tap)@X(-.31*(1.-q))
                a=rot@rest
                lower=np.min(mesh.data[:,:3]@a[1,:3])
                air=.059*(1.-smooth(.231,.651,t))+.0031*sin(pi*smooth(.65,.847,t))
                a[:3,3]=rest[:3,3]+v([-.041*(1.-q),air-lower,-.037*(1.-q)])
                return a
            rest=falling
        s.add(mesh,rest,RUBY,extra=(1.,i,i+.177,i))

def vigil(s,wide):
    # A fluted oil lamp in the further rows, with small live flames receding
    # across the cemetery. Only the centre lamp survives on 'voices'.
    if not wide:return
    rng=np.random.default_rng(368)
    near,mid,far,lights=[],[],[],[]
    for row in range(47):
        z=-row*2.301
        count=min(54,round(6.-.81*z))
        for i in range(-count,count+1):
            if row==0 and abs(i)<2:continue
            # A double plot interrupts the cadence of the burial rows.
            x=1.157*(i+(.41 if row%2 else -.083))
            x+=.197*sin(.61*row)
            y=.019*row-.00017*row*row
            depth=z-.031*abs(x)-.0061*min(31.,abs(x))**2
            m=T(x,y-.027,depth)@Y(-.0079*x+rng.normal()*.093)@S(rng.uniform(.817,1.191),rng.uniform(.67,1.059),1.)
            group=near if row<5 and abs(i)<9 else mid if row<15 else far
            group.append(m)
            if row<13 and rng.random()<.681:
                lights.append(m@T(.0,.317,.424))
    for lod,group in enumerate([far,mid,near]):
        rows=v(group)
        steps=[7,13,28][lod]
        s.add(plaque(.761,1.31,.0,.181,steps),rows,GNEISS)
        s.add(cube(.047 if lod else .0),rows@T(.0,.041,.641)@S(.907,.163,1.826),SLATE)
        if lod==0:continue
        s.add(plaque(.681,1.266,.2,.031,steps),rows@T(z=.096),PEARL)
        s.add(drum(31),rows@T(0.,.857,.119)@X(pi*.5)@S(.169,.019,.213),SLATE)
        s.add(cube(.053),rows@T(0.,.174,.0)@S(.857,.111,.434),GNEISS)
        s.add(cube(.073),rows@T(0.,.121,.844)@S(.779,.037,1.193),SHALE)
        s.add(cube(.073),rows@T(0.,.14,.844)@S(.733,.012,1.139),SLATE)
        if lod==2:
            s.add(outline(.63,1.239,.261,.113,.0057),rows,BRONZE)
            s.add(rim(.041,33,5),rows@T(0.,.857,.128)@X(pi*.5)@S(.153,.126,.19),INLAY)
            from vesper_people import head,HEAD
            for style in range(5):
                def cast(shape,surf,bone,*args):
                    if bone==HEAD:
                        matrix=T(.0,.857,.137)@S(.71,.681,.191)@Y(pi+.211*(style-2.))@T(0.,-1.91,.094)
                        s.add(shape,rows[style::5]@matrix,BRONZE)
                head(cast,1,style)
            s.add(letters(609),rows@T(.0,.509,.111),SLATE)
            s.add(letters(619),rows@T(.0,.427,.111)@S(.771),BRONZE)
    taps=v(lights)
    s.add(drum(13),taps@T(y=-.09)@S(.041,.181,.041),BRONZE)
    s.add(rim(.1,19,6),taps@T(y=-.016)@S(.041),INLAY)
    s.add(drum(13),taps@T(y=.007)@S(.029,.033,.029),WAX)
    s.add(drum(7),taps@T(y=.031)@S(.003,.017,.003),SOOT)
    s.add(ball(11,7),taps@T(y=.069)@S(.021,.051,.021),EMBER)
    # The common field rises by less than a metre over the entire valley.
    s.box((.0,-.273,-48.),(247.,1.17,129.),FIELD,.0,rot=X(.0069))
    # A few long dried stems lying across older plots.
    brush=np.random.default_rng(413)
    for k,item in enumerate(near):
        if k%4==0:continue
        pos=brush.uniform(-.234,.179)
        length=brush.uniform(.263,.41)
        angle=brush.uniform(-.777,.777)
        m=item@T(pos,.153,brush.uniform(.689,.953))@Y(angle)
        s.add(drum(9),m@X(.5*pi)@S(.0043,length,.0043),LEAF)
        s.add(lathe([(.0,.0),(.044,.014),(.056,.067),(.017,.086),(.0,.083)],23,7,.197,True),
              m@T(0.,.019,length*.41)@X(1.144)@S(.741),LEAF)
        for j in range(7):
            a=tau*j/7
            t=m@T(.026*cos(a),.036+.021*sin(a),length*.51)@Z(a)@X(1.117)
            s.add(ball(11,7),t@S(.023,.037,.021),RUBY if k%5 else LEAF)
        s.add(ball(11,7),m@T(.017,.006,-.047)@Y(-.493)@S(.013,.006,.051),LEAF)
        s.add(ball(11,7),m@T(-.017,.006,.01)@Y(.421)@S(.013,.006,.051),LEAF)
    s.box((0.,-.156,-.091),(19.,.3,9.),FIELD,0.)
    s.box((0.,-.17,-247.),(714.,1.43,277.),SILHOUETTE,0.)
    # Living grass is still seeding between the empty graves.
    for seed in range(4):
        blades=[]
        for i in range(119):
            p=rng.normal(size=2)*[.059,.091]
            high=rng.uniform(.039,.217)
            u=rng.uniform(0.,tau)
            t=np.linspace(.0,1.,6)
            a=t**1.811*high*rng.uniform(.177,.774)
            mids=np.column_stack([p[0]+sin(u)*a,high*t,p[1]+cos(u)*a])
            width=(.0011+.0031*rng.random())*(1.-t**2.39)
            edge=width[:,None]*v([cos(u),.13,-sin(u)])
            blades.append(surface(*np.stack((mids-edge,mids+edge),1).transpose(2,0,1)))
        locations=[]
        for j in range(231):
            xx=rng.choice((-1,1))*rng.uniform(.84,9.)
            zz=rng.uniform(-7.,3.)
            if abs(xx)<1.07 and zz>-.34:xx=np.sign(xx)*(.967+.19*rng.random())
            if -.27<zz<1.6 and abs(xx)<1.01:continue
            # Reserve the volume of each burial plot, including its
            # yaw, before sowing the independently moving stalks.
            if zz<1.61 and any(abs(xx-m[0,3])<.611 and -.49<zz-m[2,3]<1.621 for m in near):continue
            locations.append(T(xx,-.021,zz)@Y(rng.uniform(0.,tau))@S(rng.uniform(.461,1.371)))
        # Successive plantings below each bed break up the bare aisle.
        for j in range(93):
            x=rng.uniform(-3.31,3.31)
            z=rng.uniform(1.58,2.77)
            locations.append(T(x,-.041,z)@Y(tau*rng.random())@S(rng.uniform(.49,1.43)))
        s.add(join(*blades),v(locations),REED)
    # Keep the outline of the familiar inhabited district. No windows
    # are on. Its spires are beyond the rim of the burial ground.
    from vesper_arch_sky import housing,bend,cradle
    for model in range(5):
        shapes=[]
        needles=[]
        for i in range(27):
            x=rng.uniform(-267.,267.)
            z=rng.uniform(-281.,-139.)
            h=rng.uniform(7.,37.)*(.373+.627*min(1.,abs(x+11.)/83.))
            radius=rng.uniform(1.51,4.31)
            turn=rng.uniform(.0,pi)
            m=T(x,.37,z)@Y(turn)
            shapes.append(m@S(radius,h,radius))
            tip=.19+.36*rng.random()
            needles.append(m@T(bend(model,1.)*radius,h*.987,.0)@S(radius,tip*h,radius))
        s.add(housing(model,1),v(shapes),SILHOUETTE)
        for mesh,_ in cradle(model,1):
            s.add(mesh,v(shapes),SILHOUETTE)
        s.add(lathe([(.107,0.),(.027,.37),(.0,1.)],7),v(needles),SILHOUETTE)

def the_wick(s):
    # This geometry actually lights the stem and the brass. The camera
    # lens adds the thin, backlit oil smoke left by the broken string of gas.
    t=np.linspace(.0,1.,43)[:,None]
    a=np.linspace(.0,tau,49,endpoint=False)[None,:]
    r=.0151*np.sin(pi*t)**.693*(1.71-1.471*t)
    x=r*np.cos(a)+.0029*np.sin(5.41*t+.31)
    z=-r*np.sin(a)
    flame=surface(x,.103*t,z,closed=True)
    def drift(c):
        k=max(.00001,candlelight(c.t))
        shape=1.-smooth(LAST-.029,LAST+.043,c.t)
        left=.037+.067*sin(18.47*c.t)+.046*sin(37.1*c.t)+.59*smooth(LAST-.17,LAST+.03,c.t)
        return T(WICK)@T(.003,.0,.0)@Z(-left)@S(shape,.843*k*shape,shape)
    s.add(flame,drift,FLARE)

@lru_cache(2)
def memorial(wide):
    s=Scene()
    shared_stone(s)
    keepsakes(s)
    rose(s)
    vigil(s,wide)
    the_wick(s)
    return s

def night(c):
    from vesper import time_of_day
    time_of_day(c,405.,.973,mirror=False)
    c.aux[2]=[c.t-FIRST,0.,0.,c.t]
    c.aux[3]=[.319,.16,-1.,.071]
    c.aux[4]=[1.,candlelight(c.t),LAST,c.t]
    c.aux[5]=[*WICK,1.]
    c.sky=(.103,.187,.277)
    c.horizon=(.237,.411,.531)
    c.sun=(-.667,.419,-1.)
    c.key=(.391,.677,1.171)
    c.bloom=.719
    c.vignette=.61
    c.exposure=.93
    c.glow=.769
    c.penumbra=.037
    # A finite source near the crown casts the penumbra of the calyx,
    # loose petals and the two pieces of jewellery onto the slab.
    c.lamp(0,tuple(WICK+v([.003,.057,.046])),(.0,.0,.0),radius=.019)
    c.shade(0,spread=.77,target=(.0,TABLE,.439),radius=.391)
    c.lamp(1,(-.21,1.083,.424),(.0,.0,.0),radius=.347)
    c.shade(1,spread=.731,target=(.0,TABLE,.41),radius=.571)

def keepsake(c):
    night(c)
    u=.63*c.u+.37*ease(c.u)
    eye=v([-.203+.239*u,.594+.021*u,.938+.071*u])
    aim=v([-.051+.041*u,.287,.432])
    c.camera(eye,aim,36.16+1.031*u+27.1*c.tall,-3.17+2.01*u,aperture=.0061,
             focus=float(np.linalg.norm(eye-v([-.071+.087*u,.22,.46]))),near=.019,far=11.)
    c.shadow=(-.031,.277,.391,.787)

def elegy(c):
    night(c)
    u=.619*c.u+.381*ease(c.u)
    eye=v([.481-.591*u,1.671+1.366*u,3.521+2.957*u])
    aim=v([.0,.746+.479*u,.0])
    c.camera(eye,aim,37.93+4.79*u+6.1*c.tall,.0,aperture=.0127,
             focus=float(np.linalg.norm(eye-v([0.,.746,.11]))),near=.131,far=641.)
    c.shadow=(0.,.591,-.717,5.317)
