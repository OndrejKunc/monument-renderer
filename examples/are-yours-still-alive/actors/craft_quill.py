"""The writer's grip, cuticles and the gold split nib. Units are decimetres."""
from form import *
from scipy.interpolate import CubicSpline, PchipInterpolator


SHAFT=Z(-.501)@X(.529)
NAIL=mat("bd806d",.009,.357,.0,.013,843)
LIP=mat("b77257",.011,.527,.0,.019,843,1.)
IVORY=mat("d4b69c",.007,.414,.0,.009,843,2.)


def ease01(x):
    u=np.clip(x,.0,1.)
    return u*u*(3.-2.*u)


def weight(x):
    return np.exp(-x*x)


def finger(s,points,radii,dorsal,plate,joints,*,grip=True,detail=174,width=88):
    """Sweep a fingertip and inset its nail in the very same surface.

    d is measured from the tip back to the palm. At each joint two
    asymmetric rolling folds flank the knuckle. The dorsal arc runs down
    the long axis of the plate, while the pad wraps around the barrel.
    """
    pts=v(points)
    knots=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=-1))]
    total=knots[-1]
    path=CubicSpline(knots,pts)
    size=PchipInterpolator(knots,radii)
    tip,root,angle=plate
    basis=SHAFT[:3,:3]
    up=v(dorsal)

    def edges(x):
        return tip+.0081*x*x+.009*x**6,root-.019*x*x-.018*x**6

    def sculpt(d,theta,keratin=False):
        d,theta=np.broadcast_arrays(d,theta)
        u=total-d
        axis=unit(path(u,1))
        tx=unit(np.cross(up,axis))
        ty=unit(np.cross(axis,tx))
        a=np.cos(theta)
        b=np.sin(theta)
        pad=np.maximum(.0,-a)
        x=np.clip(theta/angle,-1.,1.)
        front,back=edges(x)
        # One distance field governs the recess, cuticle and side folds.
        field=np.maximum.reduce([(np.abs(theta)-angle)*.082,front-d,d-back])
        bed=ease01((.009-field)/.013)
        roll=weight((field-.003)/.004)
        t=size(u)
        r=t*(1.+.0131*np.cos(4.*theta+.617)+.0071*np.sin(d*37.+theta*3.))
        for j,joint in enumerate(joints):
            h=d-joint+.007*b+.008*np.sin(2.*theta+.117*j)
            r+=.0046*weight(h/.059)
            arc=h+.0033*np.sin(5.47*theta+3.1*j)
            r-=(.0031+.0024*pad)*weight((arc-.004)/.0053)
            r-=.0026*weight((arc+.012+.004*a)/.0041)
            r-=.0014*weight((h-.021+.005*b)/.0037)
        # Flatten the dorsal side slightly. Flesh rises alongside the nail.
        envelope=ease01((d-.011)/.049)*ease01((root+.047-d)/.069)
        y=r*a-.0084*envelope*np.maximum(a,.0)**4
        if keratin:
            edge=ease01((d-front)/.023)*ease01((back-d)/.019)
            y+=.0013+.0017*edge+.0036*weight((d-front)/.011)
            y+=.00023*np.sin(61.13*theta+.41*d)*weight(theta/.537)
        else:
            y+=.0031*roll-.0037*bed
        p=path(u)+tx*(-r*b)[...,None]+ty*y[...,None]
        if grip:
            # The soft pulp yields against the hard, cylindrical handle.
            # Work in the shaft's cross-section to keep the point fixed.
            c=(path(u)@basis)[...,[0,2]]+v([.0,.009])
            radial=unit(c)
            polar=(p@basis)[...,[0,2]]+v([.0,.009])
            normal=np.sum(polar*radial,axis=-1)
            across=polar[...,0]*radial[...,1]-polar[...,1]*radial[...,0]
            pressure=.0411-6.47*across**2-normal
            relief=.5*(pressure+np.sqrt(pressure**2+.000012))
            move=relief*ease01((.427-d)/.119)
            offset=radial[...,0,None]*basis[:,0]+radial[...,1,None]*basis[:,2]
            p+=move[...,None]*offset
        return p,ty

    # The skin uses anatomical coordinates for the three crease fields.
    theta=np.linspace(-pi,pi,width,endpoint=False)[None,:]
    d=np.linspace(total,.0,detail)[:,None]
    p,_=sculpt(d,theta)
    coords=np.stack(np.broadcast_arrays(np.cos(theta),d),axis=-1)
    skin=mat("a6674b",.012,.573,.0,.051,842,*joints)
    s.add(surface(*np.moveaxis(p,-1,0),uv=coords,closed=True),I,skin)

    # Roll a narrow free edge down to the fingertip. A little flesh is
    # visible at the rounded root, where the clear keratin emerges.
    x=np.linspace(-1.,1.,49)[None,:]
    t=np.linspace(.0,1.,57)[:,None]
    first,last=edges(x)
    h=(1.-t)*last+t*first
    p,normal=sculpt(h,x*angle,True)
    s.add(surface(*np.moveaxis(p,-1,0)),I,NAIL)
    for k in (0,-1):
        rail=np.stack([p[:,k],p[:,k]-.007*normal[:,k]],axis=0)
        s.add(surface(*np.moveaxis(rail,-1,0)),I,LIP)
    free=np.stack([p[-1],p[-1]-.0019*normal[-1],p[-1]-.0047*normal[-1]],axis=0)
    s.add(surface(*np.moveaxis(free,-1,0)),I,IVORY)
    rim=p[0]-.00034*normal[0]
    s.add(ribbon(rim,.00147,7),I,LIP)


def writing_fingers(s):
    # Thumb, index and middle. Their pulp compresses against the pen at
    # three different heights, leaving a clear line of sight to the nib.
    finger(s,[(.926,.436,1.04),(.714,.388,.831),(.497,.393,.654),
              (.307,.432,.509),(.167,.464,.382),(.127,.481,.296),
              (.119,.484,.256),(.117,.484,.233),(.116,.484,.219)],
           [.149,.203,.151,.117,.103,.096,.081,.057,.001],
           (-.681,.657,.041),(.061,.208,.68),(.346,.611))
    finger(s,[(.763,.571,.711),(.586,.693,.563),(.381,.773,.314),
              (.287,.688,.163),(.241,.531,.149),(.243,.437,.166),
              (.244,.402,.182),(.245,.39,.189),(.246,.383,.193)],
           [.169,.147,.106,.088,.08,.072,.054,.037,.001],
           (-.241,.03,-.971),(.049,.163,.703),(.226,.524))
    finger(s,[(.91,.537,.576),(.784,.478,.324),(.589,.323,.187),
              (.408,.213,.177),(.272,.186,.19),(.201,.203,.229),
              (.181,.216,.238),(.171,.224,.239)],
           [.143,.127,.106,.099,.085,.063,.043,.001],
           (-.13,.263,-.937),(.047,.178,.699),(.263,.483))


@lru_cache(1)
def resting_hand():
    """Relax the CC0 adult palm against the actual open folio.

    The wrist stays in the ivory cuff. Four distinct pad profiles unwind
    the relaxed fingers without losing the webbing or shortening a digit.
    The same measured geometry appears later in the invitation.
    """
    from mind_palm_extract import PALMS
    with np.load(PALMS) as data:
        raw=data["male_pos"].astype("f")/16000.
        tri=data["male_tri"].astype(np.uint32)
    x,y,z=raw.T
    keep=y>-.918
    faces=np.cumsum(keep)[tri[np.all(keep[tri],axis=1)]]-1
    x,y,z=raw[keep].T
    # Positive depth in the measured hand points into the page.
    heights=[-.93,-.7,-.52,-.37,-.21,.0,.137,.24,.31,.414]
    palm=PchipInterpolator(heights,[.256,.239,.278,.327,.344,.261,.191,.144,.137,.11])
    depth=palm(np.clip(y,-.93,.414))
    index,middle,ring=(ease01((x-a)/(b-a)) for a,b in
                       [(-.238,-.176),(.008,.061),(.269,.393)])
    digits=[1.-index,index-middle,middle-ring,ring]
    knots=[.31,.414,.56,.643,.755,.824,.918,1.042,1.165,1.249]
    profiles=[
        [.137,.109,.111,.111,.137,.159,.205,.229,.226,.221],
        [.137,.079,.031,.029,.031,.049,.081,.132,.169,.162],
        [.137,.073,.023,.02,.046,.078,.115,.194,.193,.19],
        [.137,.087,.067,.079,.116,.127,.124,.12,.12,.12]]
    pads=sum(w*PchipInterpolator(knots,p)(np.clip(y,.31,1.249))
             for w,p in zip(digits,profiles))
    depth=mix(depth,pads,ease01((y-.271)/.197))
    thumb=ease01((-x-.263-.49*y)/.173)*ease01((y+.279)/.353)
    ball=PchipInterpolator([-.31,-.17,.0,.137,.239,.311,.397,.51],
                           [.317,.353,.389,.476,.503,.514,.513,.507])
    depth=mix(depth,ball(np.clip(y,-.31,.51)),thumb)

    # Spread the last finger a little less while he holds the sheet.
    lateral=-.871*x-.041-.179*ease01((-y-.041)/.58)
    lateral+=.147*ease01((y-.29)/.551)*ease01((x-.278)/.261)
    lateral+=.081*thumb
    along=-.933*y+.027+.026*x+.049*thumb
    # Project onto the real left leaf in its final position. The wrist
    # and the outer fingers carry on beyond the binding, so the support
    # profile there is extended smoothly instead of bending over the edge.
    a=-.211
    wx=-2.51+cos(a)*lateral+sin(a)*along
    wz=2.447-sin(a)*lateral+cos(a)*along
    u=np.clip(-wx/2.591,.0,1.031)
    t=(wz-.838)/3.478+.5
    support=-2.338+.281+.039+.13*u**.52+.093*np.sin(pi*u)+.021*np.sin(pi*t+.2*u)
    tissue=.889*(depth-z)
    # Under slight pressure the finger pads settle against the paper.
    # Match the derivative of the unconstrained skin as the load eases.
    k=np.clip(tissue/.021,.0,1.)
    tissue=np.where(tissue<.021,.021*k*k*(2.-k),tissue)+.00013
    height=support+1.691+tissue
    wrist=ease01((-y-.209)/.471)
    height=mix(height,.109-.791*z,wrist)
    p=np.stack([lateral,height,along],axis=1)

    # Each nail has its own local axis and width on the dorsal surface.
    end=[1.088,1.248,1.154,.891]
    centres=[-.404,-.1,.204,.625+.293*(y-.806)]
    span=[.063,.062,.059,.051]
    r=sum(w*(x-c)/h for w,c,h in zip(digits,centres,span))
    d=sum(w*(k-y) for w,k in zip(digits,end))
    r=mix(r,((x+.745)*.89+(y-.379)*.49)/.077,thumb)
    d=mix(d,(.411-y)*.89+(x+.751)*.49,thumb)
    return Shape(p,faces,uv=np.stack([r,d],axis=1))


NIB=mat("cf9952",.827,.206,.0,.013,844,.0)
FEED=mat("120e0f",.113,.317,.0,.013,844,1.)
GRIP=mat("372022",.173,.294,.0,.023,844,2.)
GILT=mat("edbd73",.883,.193,.0,.016,844,3.)
BRONZE=mat("b87938",.77,.274,.0,.034,844,3.)
FLOW=mat("19141a",.156,.129,.0,.0,844,4.)


def split_nib(s):
    """Two thin tines curve over the feed. A real hole terminates the slit."""
    h=np.linspace(.0,.207,221)[:,None]
    t=np.linspace(.0,1.,48)[None,:]
    wide=PchipInterpolator([.0,.013,.043,.067,.102,.127,.146,.164,.175,.194,.207],
                           [.0021,.006,.014,.025,.043,.053,.058,.061,.059,.046,.039])(h)
    throat=np.sqrt(np.maximum(.0,.0093**2-(h-.124)**2))
    slot=(.00083+.00044*weight((h-.049)/.046))*(1.-ease01((h-.119)/.009))
    near=np.maximum(slot,throat)
    x=near+t*(wide-near)
    back=.024*(1.-np.exp(-h*16.43))
    z=back-.446*x*x/wide
    bevel=.0011*weight((t-.993)/.036)+.00074*weight(t/.041)
    for k in (-1,1):
        p=np.stack(np.broadcast_arrays(x*k,h,z-bevel),axis=-1)
        under=p-v([.0,.0,.0029])
        s.add(surface(*np.moveaxis(p,-1,0),flip=k<0),I,NIB)
        s.add(surface(*np.moveaxis(under,-1,0),flip=k>0),I,BRONZE)
        for j in (0,-1):
            wall=np.stack([p[:,j],under[:,j]],axis=1)
            s.add(surface(*np.moveaxis(wall,-1,0)),I,BRONZE)
    # The reservoir is dark through the circular vent and slit.
    y=np.linspace(.007,.187,71)
    z=.024*(1.-np.exp(-y*16.43))-.0057
    s.add(ribbon(np.stack([.0*y,y,z],axis=-1),.0029,10),I,FLOW)
    s.add(ball(36,19),T(.0,.127,.0041)@S(.023,.055,.013),FEED)
    s.add(ball(31,16),T(.0,.003,.0)@S(.0043,.006,.0033),FLOW)
    for k in range(7):
        y=.114+k*.0091
        s.add(ball(34,12),T(.0,y,-.008)@S(.024+.0023*k,.0021,.017),FEED)


def reservoir(s):
    with s.scope(Y(-1.173)):
        split_nib(s)
    with s.scope(T(z=-.009)):
        # Ebonised walnut is polished smooth where the thumb rests.
        s.add(lathe([(.024,.18),(.047,.191),(.041,.312),(.042,.393),(.041,.513),
                     (.041,.596),(.044,.749),(.047,.798),(.035,.841)],86,
                    smoothness=True),I,GRIP)
        s.add(lathe([(.031,.158),(.041,.161),(.049,.173),(.049,.183),(.048,.19),
                     (.052,.206),(.049,.229),(.045,.236),(.041,.259),(.041,.286),
                     (.045,.32),(.041,.349)],152,19,.041),I,BRONZE)
        for y,r,tube in [(.166,.044,.0021),(.191,.051,.0037),(.197,.051,.0016),
                         (.222,.052,.0027),(.229,.049,.0017),(.309,.045,.0027),
                         (.322,.047,.004),(.333,.044,.0016),(.352,.042,.0011),
                         (.737,.044,.0011),(.743,.044,.0017),(.811,.048,.0021)]:
            s.hoop((0.,y,.0),r,tube,GILT,n=74)
        s.add(lathe([(.044,.255),(.045,.261),(.045,.279),(.044,.286)],83),I,FEED)
        for y in (.258,.284):
            s.hoop((0.,y,.0),.044,.0017,GILT,n=79)
        s.add(lathe([(.044,.761),(.047,.769),(.049,.785),(.049,.816),
                     (.044,.833),(.02,.842),(.014,.847)],101,13,.027),I,BRONZE)
