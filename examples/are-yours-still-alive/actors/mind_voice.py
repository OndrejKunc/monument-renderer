"""Three-dimensional calligraphy for the second singer.

A meridian, cheek contour and hairline guide individual lines and flecks
of light. No skin or eye surfaces are drawn. Width, height and reach are
expressed in the natural frame of the portrait.
"""
from form import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from stage import ASSETS as MESHES
TABLE=MESHES/'mind-meridian.npz'


def ease2(a,b,x):
    y=np.clip((x-a)/(b-a),0.,1.)
    return y*y*(3.-2.*y)


def bell(x):
    return np.exp(-x*x)


# Height, half breadth, depth of the central meridian, cheek curvature.
# The hidden loft is sampled in three independent families of light strokes.
SECTION=v([
    (-1.173,.012,.162,.26),(-1.147,.185,.347,.38),(-1.107,.249,.469,.47),
    (-1.047,.321,.551,.55),(-.978,.392,.576,.61),(-.893,.458,.551,.66),
    (-.767,.538,.571,.687),(-.594,.603,.604,.717),(-.46,.657,.607,.737),
    (-.26,.734,.644,.736),(-.167,.743,.642,.711),(-.064,.729,.609,.706),
    (.043,.731,.622,.696),(.139,.747,.683,.703),(.294,.758,.714,.772),
    (.511,.751,.681,.869),(.75,.699,.554,.891),(.9,.626,.393,.852),
    (1.116,.41,.109,.673),(1.222,.228,-.062,.581),(1.264,.014,-.226,.385)])
LOFT=PchipInterpolator(SECTION[:,0],SECTION[:,1:])
# Five soft bends define the bridge and alae. The separate vermilion and
# chin contours share the same centre line and disappear toward the cheek.
RIDGE=PchipInterpolator([-.562,-.511,-.462,-.418,-.376,-.344,-.305,-.226,-.142,-.037,
                         .025,.104,.179,.311],
                       [.0,.037,.119,.196,.221,.214,.188,.143,.104,.071,.061,.048,.019,.0])


@lru_cache(1)
def guide():
    with np.load(TABLE) as file:
        return file["radius"].astype("f")/40000.


def face(u,y):
    # The jaw rises toward the ear. Plane sweeps are curved to cooperate
    # with cheekbones, lips and eyelids rather than slicing them straight.
    u,y=np.broadcast_arrays(u,y)
    y1=np.clip(y,-1.172,1.261)
    w,z,rx=np.moveaxis(LOFT(y1),-1,0)
    x=w*np.sin(u)
    xx=np.abs(x)
    s=np.cos(u)
    h=y1+.037*(1.-s)*ease2(-.43,-1.13,y1)
    z=z-rx*(1.-s)
    # A shallow, gently concave bridge, followed by the tip and alae.
    taper=.102+.036*bell((h-.043)/.16)+.047*bell((h+.399)/.11)
    z+=RIDGE(np.clip(h,-.561,.31))*bell(x/taper)
    z+=.079*bell((xx-.131)/.06)*bell((h+.406)/.076)
    z-=.019*bell((xx-.114)/.039)*bell((h+.469)/.032)
    # Separate the slightly lifted corners of the mouth by a dark seam.
    line=h+.672-.024*bell((xx-.22)/.074)+.009*bell((xx-.082)/.048)
    cupid=bell(xx/.194)
    fullness=bell((xx-.067)/.089)
    z+=cupid*(.067*bell((line-.039)/.053)+.079*bell((line+.047)/.057))
    z+=.017*fullness*bell((line-.073)/.048)
    z-=.006*bell(line/.016)*cupid
    z-=.019*bell((xx-.226)/.029)*bell(line/.047)
    z+=.025*bell((xx-.118)/.192)*bell((h+.634)/.187)
    z+=.011*bell(xx/.234)*bell((h+.964)/.12)
    # Lid, orbital rim, arch and cheek planes. The lid remains shut.
    eyelid=h+.058-.041*bell((xx-.46)/.11)-.031*bell((xx-.144)/.061)
    z+=.08*bell((xx-.338)/.174)*bell(eyelid/.085)
    z+=.034*bell((xx-.341)/.251)*bell((h-.137)/.071)
    z+=.052*bell((xx-.411)/.191)*bell((h+.262)/.151)
    z-=.027*bell((xx-.51)/.178)*bell((h+.503)/.17)
    # A softened meridian chart of a neutral adult face by Dan Ulrich.
    # Its influence ends gradually before the hair and lower edge of the
    # jaw, where the outline opens out into the projected stream.
    h0=(h+1.184)*269./2.33
    a0=np.abs(u)*269./pi
    radius=map_coordinates(guide(),np.stack([h0,a0]),order=3,mode="nearest")
    blend=ease2(-1.144,-.811,h)*ease2(1.086,.526,h)*ease2(1.222,.627,np.abs(u))
    blend*=.924-.21*bell((h+.344)/.14)*bell(x/.181)
    dx=radius*np.sin(u)-x
    dz=radius*np.cos(u)-.212-z
    jaw=ease2(-.18,-.846,h)
    cheek=bell((h+.291)/.221)*bell((xx-.432)/.213)
    cleft=h+.693-.021*bell((xx-.209)/.083)+.008*bell((xx-.076)/.049)
    subtle=(.013*bell((cleft+.055)/.031)-.036*bell(cleft/.023))*bell(xx/.175)
    subtle-=.032*bell((h+.327)/.129)*bell(xx/.113)
    return np.stack([(x+blend*dx)*(1.-.068*jaw-.024*cheek),h,
                     z+blend*dz-.012*cheek-.016*jaw+subtle],axis=-1)


def currents(lines, thickness, phases, normals=None, lanes=None):
    """Triangular optical fibres. Normals indicate the larger light field."""
    n,m=lines.shape[:2]
    tangent=unit(np.gradient(lines,axis=1))
    w=unit(np.cross(tangent,v([.071,.978,.181])))
    b=np.cross(tangent,w)
    a=np.arange(3)[None,None,:,None]*tau/3.
    d=w[:,:,None,:]*np.cos(a)+b[:,:,None,:]*np.sin(a)
    q=lines[:,:,None,:]+d*np.broadcast_to(thickness,(n,m))[:,:,None,None]
    idx=np.arange(n)[:,None,None]*(m*3)+gridcols(3,m,True)[None]
    u=np.linspace(.0,1.,m)[None,:,None]
    uv=np.stack(np.broadcast_arrays(u+np.zeros((1,1,3)),phases[:,None,None]),axis=-1)
    if normals is not None:d=np.broadcast_to(normals[:,:,None,:],q.shape)
    if lanes is None:lanes=np.ones((n,m))
    ao=np.broadcast_to(lanes[:,:,None],(n,m,3))
    return Shape(q,idx,d,uv,ao)


def normals_at(u,y):
    a=face(u+.012,y)-face(u-.012,y)
    b=face(u,y+.009)-face(u,y-.009)
    # At the two clamped ends the finite difference can collapse. Supply
    # an axial normal there so a zero vector never reaches the shader.
    n=unit(np.cross(a,b))
    rim=np.sign(y)[...,None]*v([.0,1.,.0])
    return np.where(np.sum(n*n,axis=-1,keepdims=True)<.01,rim,n)


def field(u,y):
    p=face(u,y);x,h,z=np.moveaxis(p,-1,0)
    xx=np.abs(x)
    # Suppress the underside, the temples and two intentional breaks.
    line=h+.693-.021*bell((xx-.209)/.083)+.008*bell((xx-.076)/.049)
    brow=h+.058-.041*bell((xx-.46)/.11)-.031*bell((xx-.144)/.061)
    lips=(1.-.89*bell(line/.014)*bell(xx/.228))
    aperture=1.-.973*bell(brow/.041)*bell((xx-.329)/.174)
    arch=1.-.65*bell((brow-.184)/.049)*bell((xx-.374)/.179)
    nostril=1.-.951*bell((xx-.113)/.052)*bell((h+.47)/.049)
    occ=aperture*lips*arch*nostril*(1.-.238*bell((h+.604)/.159)*bell(xx/.231))
    rolloff=ease2(1.63,.88,np.abs(u))*ease2(1.26,.41,h)*ease2(-1.166,-1.022,h)
    return p,normals_at(u,y),occ*rolloff


@lru_cache(1)
def tracery():
    rng=np.random.default_rng(11641)
    n,m=198,141
    y=np.linspace(-1.165,1.20,n)[:,None]
    u=np.linspace(-1.627,1.627,m)[None,:]
    lane=np.clip((y+.73)/1.8,.0,1.)
    # Streams curve away from the closed eyes, rise into the hairline,
    # and flatten gently on the chin.
    h=y+.168*(1.-np.cos(u))+(.042*np.sin(4.17*y+.2)*np.sin(2.94*u))*lane
    h+=.029*np.sin(4.11*u)*np.cos(8.76*y+.442)
    h+=.015*np.cos(5.18*u)*np.sin(5.1*y)
    h+=rng.normal(0.,.0021,(n,1))
    p,norm,wt=field(u,h)
    radius=rng.uniform(.00073,.00189,(n,1))*(.2+.88*wt)
    strands=currents(p,radius,rng.random(n),norm,wt)
    # A stroke that crosses the lip seam must break there. Otherwise a
    # vowel would draw a fine vertical line between the two moving lips.
    x,h=strands.data[:,:2].T
    signed=cleft(x,h)[strands.indices]
    cut=(signed.min(axis=1)<.0)&(signed.max(axis=1)>=.0)
    strands.indices=strands.indices[~(cut&(np.abs(x[strands.indices[:,0]])<.276))]
    return strands


def cleft(x,h):
    return h+.693-.021*bell((np.abs(x)-.209)/.083)+.008*bell((np.abs(x)-.076)/.049)


@lru_cache(1)
def vermilion():
    """Thread the two edges of the mouth independently, including the
    shallow bow above the upper lip. The tips join a little before the
    cheek so even a wide vowel has a motionless corner to resolve into.
    """
    u=np.linspace(-.316,.316,125)
    y=np.full_like(u,-.693)
    for _ in range(3):
        x,h,z=face(u,y).T
        y-=cleft(x,h)
    taper=np.sin(np.linspace(.0,pi,len(u)))**.68
    arch=.011*bell((np.abs(x)-.078)/.044)
    paths=[]
    weights=[]
    for side in (-1.,1.):
        for i in range(4):
            edge=.016+.011*i
            if side>0.:
                edge+=arch*(.29+.22*i)
            hi=y+side*(.004+edge*taper)
            p=face(u,hi)
            p[:,2]+=.0045*taper
            paths.append(p)
            weights.append((.83-.11*i)*taper)
    thick=.0031*np.array(weights)
    return currents(np.array(paths),thick,np.array([.56,.91,.31,.72,.82,.39,.61,.43]))


def grains(center,normals,weight,radius,ids):
    """Spark centres and their apparent angular size. Camera-oriented
    hexagons are evaluated by the same shutter-sampled geometry pass."""
    count=len(center)
    angle=np.arange(6)[None,:]*tau/6.
    uv=np.stack([np.broadcast_to(angle,(count,6)),np.broadcast_to(radius[:,None],(count,6))],axis=2)
    ix=np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]])[None]+np.arange(count)[:,None,None]*6
    pos=np.repeat(center,6,axis=0)
    norm=np.repeat(normals,6,axis=0)
    # The phase is encoded in the fractional digits of the radius: its
    # actual orientation is constant for all vertices of a grain.
    uv[:,:,0]+=ids[:,None]
    return Shape(pos,ix,norm,uv,np.repeat(weight,6))


@lru_cache(1)
def dust():
    rng=np.random.default_rng(31317)
    count=60431
    u=rng.uniform(-1.57,1.57,count)
    y=rng.uniform(-1.173,1.23,count)
    pos,normal,weight=field(u,y)
    rad=np.minimum(.00587,rng.lognormal(-5.96,.367,count))
    jitter=.003+.051*rng.random(count)**7
    pos+=normal*(jitter*rng.normal(0.,1.,count))[:,None]
    return grains(pos,normal,weight,rad,rng.uniform(0.,tau,count))


@lru_cache(1)
def lids():
    rng=np.random.default_rng(1473)
    points=[]
    for side in (-1.,1.):
        x=np.linspace(.152,.584,104)
        y=-.058+.041*bell((x-.46)/.11)+.031*bell((x-.144)/.061)
        for i in range(3):
            p=face(side*np.arcsin(x/.732),y+.008*i+.003)
            p[:,2]+=.008
            points.append(p)
        for i in range(2):
            p=face(side*np.arcsin(x/.746),.154+.041*bell((x-.354)/.148)+.007*i-.048*ease2(.45,.58,x))
            points.append(p)
    points=np.array(points)
    width=.00317*np.sin(np.linspace(.0,pi,104))[None,:]**.63
    return currents(points,width,rng.random(len(points)))


@lru_cache(1)
def streaming_hair():
    """Hundreds of swept trajectories form a broad undulating wake.
    Some streams turn under and fall behind the projected shoulders."""
    rng=np.random.default_rng(1834)
    n,m=483,74
    angle=rng.uniform(-1.57,1.57,(n,1))
    height=.738-.82*(np.abs(angle)/1.57)**2.12+rng.normal(0.,.042,(n,1))
    t=np.linspace(0.,1.,m)[None,:]
    x,y,z=np.moveaxis(face(angle,height),-1,0)
    side=np.sign(angle)
    s=np.abs(angle)/1.57
    phase=rng.uniform(-.26,.26,(n,1))
    volume=rng.uniform(.31,1.,(n,1))
    arc=.887-.873*s**2+.117*volume
    direction=3.12*angle+.136*np.sin(11.*angle)+phase
    curve=9.427*t+direction
    radial=t**1.67*(.61+2.7*s)
    x=x+side*(.183*np.sin(4.*t)*s+radial*.617)+.471*t**2
    x+=.322*t*np.cos(curve)+.081*t*phase
    y=y+arc*(1.-np.exp(-5.46*t))-.37*t-.35*t*t
    y-=4.13*s**1.674*t**1.214*volume
    y+=t*(.551*np.sin(curve)+.174*np.sin(curve*2.15))
    z=z-3.161*t**1.4-.49*t-.26*t*np.cos(curve)
    radius=rng.uniform(.00131,.00348,(n,1))*(.12+np.sin(t*pi)**.61)
    return currents(np.stack([x,y,z],axis=-1),radius,rng.random(n))


@lru_cache(1)
def voice_lines():
    rng=np.random.default_rng(348)
    # These curves rise directly from the collimator to the throat.
    n=364
    a=np.linspace(-1.473,1.473,n)[:,None]+rng.normal(0.,.009,(n,1))
    t=np.linspace(.0,1.,62)[None,:]
    x=.344*np.sin(a)*(1.+3.34*ease2(.293,.843,t))
    y=-.632-1.446*t-.774*ease2(.5,1.02,t)+.152*t*np.cos(4.61*a)
    z=-.51+.673*np.cos(a)-.233*t+.237*ease2(.57,.98,t)
    x+=.013*np.sin(12.31*t+19.2*a)
    y+=.061*ease2(.43,.88,t)*np.sin(11.71*t+5.23*a)
    phase=rng.random(n)
    radius=rng.uniform(.00093,.00281,(n,1))*(.013+np.sin(pi*t)**.64)
    return currents(np.stack([x,y,z],axis=-1),radius,phase)


def attitude(c):
    # The voice is facing the pilot, three quarters to either camera.
    t=c.t
    center=.0
    height=3.12
    if c.name in ('mind_question','mind_doubt'):
        yaw=-.967
        tilt=.092
        roll=.021
        center=.196
    elif c.name=='mind_stars':
        # Follow her gaze from the pilot to the stars above him.
        w=smooth(32.39,36.73,t)
        tilt=mix(.147,-.137,w)
        yaw=mix(.946,1.102,w)
        roll=mix(.047,.006,w)
        center=-.189
    elif t<50.:
        w=smooth(27.29,32.62,t)
        tilt=mix(.153,.051,w)-.14*smooth(32.,35.88,t)
        yaw=mix(.042,.231,w)
        roll=mix(-.033,.061,w)
    elif t<95.:
        w=smooth(84.86,90.23,t)
        tilt=.084+.038*sin((t-85.)*.773)
        yaw=mix(.958,1.271,w)
        center=-.267
        roll=-.016+.066*w
    else:
        tilt=.11-.13*smooth(109.,111.36,t)+.12*smooth(111.48,114.21,t)
        yaw=-.137+.108*smooth(108.4,113.78,t)
        roll=.029-.038*smooth(110.,113.82,t)
    head=T(center,height+.052*sin(1.34*t),-5.86)
    if c.name=='mind_doubt':
        head=T(-.27,-.11,.39)@head
    return head@Y(yaw)@X(tilt)@Z(roll)@S(1.812,1.694,1.836)


def portrait(s,pose=None,gold=.0):
    """The Loom by default. An explicit local pose makes a self-lit cameo.

    The face looks down +Z, eyes at Y=0, head approximately 2.4 units high.
    Cameos leave all of the host scene's animation uniforms untouched.
    """
    fixed=float(pose is not None)
    with s.scope(attitude if pose is None else pose):
        s.add(tracery(), I, mat("0a141e",.92,.793,0.,.0,760,fixed,gold))
        s.add(dust(), I, mat("091322",.93,.772,0.,.0,761,fixed,gold))
        s.add(lids(), I, mat("060c18",.93,.743,0.,.0,762,fixed,gold))
        s.add(vermilion(), I, mat("060c18",.93,.743,0.,.0,765,fixed,gold))
        s.add(streaming_hair(), I, mat("071223",.91,.714,0.,.0,763,fixed,gold))
        s.add(voice_lines(), I, mat("071223",.91,.714,0.,.0,764,fixed,gold))
