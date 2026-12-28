"""An orbital lookout. All coordinates in metres, fixed rail facing −Z."""
from pathlib import Path
from voyage_ark import *
import eva_shell
import evasuit_life
import evasuit_shell
import evasuit_arms as arms
import evasuit_hands as hands


# The pressure garment is cut in independent pieces. The waist and shoulder
# fittings and the soles are the registration points for the new pattern.
BELT=-.711
HIP=.137
HELMET=.823
GARMENT=T(y=.138) @ S(.839,1.027,.861)
PELVIS=T(y=.138+1.027*BELT) @ S(.839,1.117,.861) @ T(y=-BELT)
NECK=(GARMENT @ T(y=-.154))[:3,3]
EYES=NECK+v([.0,.154*HELMET,.0])


def boot_frame(side):
    """Level sole. Shared by the boot, overboot, lugs and sample tool."""
    return T(side*.189,-1.637,.137*side-.011) @ Y(side*.203) @ S(.821,.913,.861)


def rose(s,root=I,facets=None):
    """The ferryman's mark. Four folded facets, set inside a fine brass bezel."""
    hoop(s,1.,.049,.048,0,COPPER,128,root)
    hoop(s,.949,.009,.019,.016,FOIL,128,root)
    hoop(s,1.016,.009,.017,.007,CLOUD,128,root)
    for i in range(4):
        m=root @ Z(i*pi/2.)
        bronze,light=facets or (COPPER,mat("ffd487",.47,.289,.021,.017))
        for k,col in [(-1,bronze),(1,light)]:
            s.add(Shape([(0,.0,.117),(0,.876,.017),(k*.154,.154,.014)],
                        [(0,1,2)] if k<0 else [(0,2,1)]),m,col)


def pack(s):
    # The original pressure garment faces +Z. This cassette is attached to
    # a real exposed face of the PLSS. It reads even in the eclipse.
    m=T(0.,-.319,-.357) @ Y(pi)
    dark=mat("091a30",.11,.48,.0,.13)
    stone=mat("c5c6bb",.37,.37,.0,.16)
    box(s,m,(0,.0,.0),(.392,.665,.038),stone,.079)
    box(s,m,(0,.012,.021),(.372,.602,.015),SLATE,.07)
    box(s,m,(0,.051,.035),(.351,.502,.029),CARBON,.078)
    box(s,m,(0,.051,.048),(.321,.477,.019),dark,.076)
    rose(s,m @ T(.0,.065,.0589) @ S(.1247))
    for sign in (-1,1):
        for x in (-1,1):
            disc(s,m,(x*.167,sign*.282,.0367),.0064,.0041,NICKEL,16)
        box(s,m,(sign*.176,.046,.039),(.0071,.387,.01),CERAMIC,.019)
        box(s,m,(sign*.136,.338,.013),(.071,.041,.046),NICKEL,.09)
        box(s,m,(sign*.136,.338,.037),(.047,.017,.0097),FROST,.07)
        rod(s,m,(sign*.189,.236,.001),(sign*.189,.347,.013),.0067,NICKEL)
        box(s,m,(sign*.093,-.222,.041),(.151,.049,.021),NICKEL,.038)
        for i in range(9):
            box(s,m,(sign*(.031+i*.015),-.222,.053),(.01,.033,.007),INK)
        for j in range(6):
            box(s,m,(sign*(.012+j*.013),-.121,.057),(.011,.005,.002),
                EMBER if j>3 else COBALT)
    box(s,m,(0,.257,.059),(.081,.019,.006),SLATE,.031)
    box(s,m,(0,.257,.063),(.067,.009,.003),COPPER)
    box(s,m,(0,-.158,.06),(.289,.003,.001),MICA)


def along_segment(a,b,c,d,thickness):
    """Match both joint centres while keeping cross-sections circular."""
    direction=v([1.,.0,.0])
    h=float(np.linalg.norm(d-c)/np.linalg.norm(b-a))
    source=arms.along(a,b-a,direction)
    target=arms.along(c,d-c,direction)
    return target @ S(thickness,h,thickness) @ np.linalg.inv(source)


def lower(s,posted=False,stance=None):
    shell=mat("d3dcdb",.08,.531,.0,.015,481)
    rubber=mat("303744",.39,.517,.0,.071)
    for side in (-1.,1.):
        base=T(side*.126,-1.1,-.027) @ Z(.091*side) @ Y(.131*side)
        if posted:
            # One boot is set forward, heel planted. The shin has its own
            # local system so the seal meets the boot at the ankle.
            hips,sole=stance(side) if stance else (PELVIS,boot_frame(side))
            knee=(hips@T(.117*side,-1.132,-.019))[:3,3]
            ankle=sole[:3,3]
            base=along_segment(v([.0,.0,.0]),v([.0,-.531,.0]),knee,ankle,.821)
        h=np.linspace(-.527,.071,151)[:,None]
        a=np.linspace(0.,tau,67,endpoint=False)[None,:]
        radius=np.interp(h,[-.527,-.45,-.407,-.296,-.207,-.121,-.037,.031,.071],
                          [.081,.098,.091,.109,.116,.112,.127,.122,.069])
        ridge=.0041*np.sin(107.*h+.37*np.cos(5.*a)+1.87*np.sin(2.*a))
        ridge+=.0031*np.sin(147.*h+1.93*np.sin(3.*a))+.0021*np.sin(27.*a+46.*h)
        shape=surface((radius+ridge)*np.cos(a),h,-1.27*(radius+ridge)*np.sin(a),closed=True)
        s.add(shape,base,shell)
        foot=sole if posted else base@T(y=-.531)@Z(-.091*side)
        box(s,foot,(.0,.021,.029),(.211,.19,.329),shell,.273)
        box(s,foot,(.0,-.011,.133),(.207,.13,.237),shell,.269)
        box(s,foot,(.0,-.069,.055),(.222,.069,.389),rubber,.146)
        box(s,foot,(.0,.111,.0),(.21,.031,.261),rubber,.18)
        box(s,foot,(.0,.069,.0),(.211,.027,.263),SLATE,.177)
        for i in range(10):
            box(s,foot,(.0,-.111,-.1+.034*i),(.216,.019,.027),INK,.1)
        if posted:
            # Compression tapes follow the pressure folds instead of crossing
            # through the fabric. A narrow tab fastens on the outer seam.
            for j,(center,width) in enumerate([(-.063,.043),(-.097,.013),
                                              (-.207,.034),(-.407,.027)]):
                body=np.linspace(center-width*.5,center+width*.5,21)[:,None]
                hoop=np.linspace(.0,tau,148,endpoint=False)[None,:]
                profile=np.interp(body,[-.527,-.45,-.407,-.296,-.207,-.121,-.037,.031,.071],
                                   [.081,.098,.091,.109,.116,.112,.127,.122,.069])
                r=profile+.0113-.0027*np.cos((body-center)*tau/width)
                cloth=surface(r*np.cos(hoop),body,-1.27*r*np.sin(hoop),closed=True)
                s.add(cloth,base,hands.BRIM if j!=1 else hands.BAND)
                closure=base@T(x=side*float(r.mean()),y=center)@Y(side*pi/2.)
                box(s,closure,(.0,.0,.0),(.061,width,.007),NICKEL,.09)
                box(s,closure,(.0,.0,.004),(.049,.67*width,.003),SLATE,.09)
            box(s,base,(.0,-.013,.143),(.149,.161,.043),shell,.193)
            box(s,base,(.0,-.019,.157),(.123,.127,.031),rubber,.211)
        else:
            box(s,base,(.0,-.176,-.129),(.137,.157,.046),shell,.234)
            box(s,base,(.0,-.18,-.147),(.109,.13,.032),rubber,.264)
            for j in range(5):
                box(s,base,(.0,-.216+.017*j,-.163),(.097,.009,.013),NICKEL,.173)
            for j in range(3):
                s.add(drum(24),base@T(y=-.087*j)@S(.122,.021,.159),rubber)


def sample_tool(s,handle):
    """The handle is in the left hand. The bit almost touches the regolith."""
    rod(s,handle,(-.103,0,0),(.091,0,0),.01597,SLATE,24)
    for x in (-.097,.081):
        s.add(drum(24),handle@T(x=x)@Z(pi/2)@S(.023,.017,.023),COPPER)
    mount=T((handle@v([-.103,.0,.0,1.]))[:3])@X(-.231)@Z(-.247)
    rod(s,mount,(0,0,0),(0,-.947,0),.011,CLOUD,16)
    s.add(ball(31,17),mount@S(.029),NICKEL)
    for y,h,r,col in [(-.066,.084,.021,NICKEL),(-.137,.041,.016,SAFFRON),
                      (-.587,.034,.017,COPPER),(-.851,.147,.019,SLATE)]:
        s.add(drum(24),mount@T(y=y)@S(r,h,r),col)
    box(s,mount,(0,-.951,.017),(.076,.056,.177),NICKEL,.097)
    box(s,mount,(0,-.936,.021),(.067,.029,.149),SLATE,.071)


@lru_cache(None)
def glove_shell():
    """Pad the open hand fitted from the film's male pilot mesh."""
    with np.load(Path(__file__).resolve().parents[1]/"assets"/"mind-palms.npz") as data:
        p=data["male_pos"].astype("f")/160000.
        faces=data["male_tri"].astype(np.uint32)
    p[:,1]+=.076
    p[:,2]-=.011
    faces=faces[np.all(p[faces,1]>-.029,axis=1)]
    normal=normals(p,faces)
    p+=normal*.00291
    p[:,0]*=1.071
    p[:,2]*=1.13
    # A resting hand curls into the palm at the two distal joints.
    f=np.maximum(p[:,1]-.114,.0)
    p[:,2]+=f*f*3.47
    p[:,1]-=f*f*1.117
    y=p[:,1]
    trim=(p[faces,1].mean(axis=1)>.151)&(p[faces,2].mean(axis=1)>.003)
    return Shape(p,faces[~trim]),Shape(p,faces[trim])


def relaxed(s,side,wrist,direction,inward):
    m=arms.along(wrist,direction,inward) @ arms.mirror(side)
    shell,pad=glove_shell()
    s.add(shell,m,hands.CROWN)
    s.add(pad,m,hands.KEVLAR)
    s.add(ball(39,23),m@T(y=.011)@S(.043,.029,.037),hands.DIMPLE)
    for y,r,w,col in [(.008,.053,.019,hands.BRIM),(.017,.051,.003,COPPER),
                      (.021,.047,.006,hands.KEVLAR)]:
        s.add(drum(61,.027),m@T(y=y)@S(r,w,r*.941),col)


RAIL=v([.239,-.591,.359])


def reach(s,side,lunar):
    """Fit the sleeves between the shoulder gimbal, elbow and a fixed grip."""
    sign=v([side,1.,1.])
    anchor=v([.278,-.247,.009])*sign
    shoulder=(GARMENT @ T(anchor))[:3,3]
    rest=arms.ELBOW*sign
    hold=hands.ORIGIN*sign
    if lunar:
        elbow=v([.289*side,-.39,-.051-.046*side])
        grip=v([.29*side,-.74+.031*side,.087-.041*side])
    else:
        elbow=v([.279*side,-.412,.029+.013*side])
        grip=RAIL*sign
    with s.scope(GARMENT):
        arms.shoulder(s,side)
    with s.scope(along_segment(anchor,rest,shoulder,elbow,.839)):
        arms.upper(s,side)
    if lunar and side>0:
        wrist=v([.267,-.667,.008])
        fore=along_segment(rest,arms.WRIST*sign,elbow,wrist,.849)
        with s.scope(fore):
            arms.lower(s,side)
            arms.wrist(s,side)
        relaxed(s,side,wrist,unit(wrist-elbow),v([-1.,.0,.173]))
        return
    fore=along_segment(rest,hold,elbow,grip,.849)
    with s.scope(fore):
        arms.lower(s,side)
        arms.wrist(s,side)
        base=arms.mirror(side) @ T(hands.ORIGIN)
        for coat,mesh in hands.leather(side):
            s.add(mesh,base,coat)
    if lunar and side<0:
        sample_tool(s,fore@T(hold))


def bearing(s,side,stellar=False):
    """Flush ceramic bearings, a shallow control lever and an optical port."""
    e=eva_shell
    frame=T(.179*side,.0,.017) @ Y(side*pi/2.)
    for radius,z,h,finish in [
        (.0741,-.002,.016,e.VITON),(.071,.004,.014,e.MILK),(.0637,.0107,.009,e.SLATE),
        (.0601,.015,.008,e.MILK),(.0548,.019,.005,e.TITANIUM),(.0503,.022,.005,e.PIN),
        (.0481,.024,.004,e.SLATE),(.0462,.026,.004,e.BLUE),(.0377,.028,.004,e.ALLOY),
        (.0343,.031,.007,e.VITON),(.031,.035,.005,e.MILK),(.027,.036,.006,e.MILK)]:
        s.add(drum(112,.014),frame@T(z=z)@X(pi/2)@S(radius,h,radius),finish)
    pins=frame@v([Z(j*tau/36.) for j in range(36)])
    s.add(cube(.18),pins@T(.034,.0,.0321)@S(.0047,.00236,.0026),e.TITANIUM)
    e.fasten(s,pins[::4]@T(.0431,.0,.0281),.00233)
    e.fasten(s,pins[::6]@T(.06631,.0,.0117),.00268)
    lever=frame@Z(side*.491)
    box(s,lever,(.0,.0,.04),(.058,.016,.018),e.TITANIUM,.17)
    box(s,lever,(.0,.0,.048),(.047,.006,.0031),e.PIN,.177)
    bracket=T(.169*side,.029,.094) @ Y(side*.719) @ Z(-side*.107)
    for z,dim,coat in [(.0,(.046,.078,.049),e.TITANIUM),(.009,(.041,.076,.044),e.MILK),
                       (.031,(.037,.067,.007),e.VITON),(.035,(.036,.063,.003),e.ALLOY)]:
        s.add(cube(.149,4),bracket @ T(z=z) @ S(dim),coat)
    for j in (-1,1):
        m=bracket @ T(.0,j*.013,.037)
        for r,z,w,material in [(.011,.0,.004,e.VITON),(.0097,.0019,.003,e.PIN),
                               (.0087,.003,.0017,e.SLATE),(.0071,.004,.001,e.LENS)]:
            disc(s,m,(.0,.0,z),r,w,material,47)
        lens=e.OPTIC if stellar or j<0 else e.DIODE
        s.add(ball(31,17),m @ T(z=.0043) @ S(.0067,.0067,.0019),lens)
        s.add(ball(17,9),m @ T(-.0014,.0021,.0061) @ S(.00077),e.DIODE)
    e.fasten(s,v([bracket @ T(.013*x,.027*y,.0369) for x in (-1,1) for y in (-1,1)]),.00143)


def head(c):
    if c.name=="craft_moon":
        yaw,pitch=-14.71+17.1*ease(c.u),2.71-17.*smooth(.031,.93,c.u)
    elif c.name=="voyage_lookout":
        yaw,pitch=-36.+17.*smooth(.0,.813,c.u),6.-12.1*smooth(.0,.67,c.u)
    else:
        u=(c.t-152.32)/(161.21-152.32)
        yaw,pitch=11.-28.*smooth(.07,.513,u),-3.1-9.*smooth(.137,.561,u)
    # Pitch takes place about the neck joint, not the centre of the helmet.
    return T(NECK) @ Y(rad*yaw) @ X(rad*pitch) @ T(y=.154*HELMET) @ S(HELMET)


def astronaut(s,lunar=False,front=False,stellar=False):
    with s.scope(Y(pi)):
        for side in (-1.,1.):
            reach(s,side,lunar)
        with s.scope(GARMENT):
            core=evasuit_shell.core()
            s.add(core.mesh,I,evasuit_shell.THERMAL)
            evasuit_shell.restraints(s,core)
            evasuit_shell.waist(s)
            evasuit_shell.collar(s)
            if front:
                evasuit_life.chest(s)
        with s.scope(PELVIS):
            evasuit_shell.lower_body(s)
        with s.scope(T(y=-.059)@S(.787,.743,.839)):
            evasuit_life.pack(s)
            pack(s)
        if not lunar:
            with s.scope(T(RAIL)@S(1.,.911,.911)@T(-v([.239,arms.AXIS_Y,arms.AXIS_Z]))):
                evasuit_life.rail(s)
        lower(s,posted=True)
        with s.scope(head):
            eva_shell.blanket(s)
            eva_shell.visor(s)
            for k in (-1,1):
                bearing(s,k,stellar)
            eva_shell.pressure_mask(s)


def railing(s):
    # Forward railing, deck clips, anchor runs and warm guide lights.
    for sign in (-1,1):
        base=T(sign*.747,RAIL[1],-RAIL[2])
        disc(s,base,(0,-.007,0),.043,.121,NICKEL)
        for y in (-.013,-.064,-.861,-.943):
            s.add(drum(21),base @ T(y=y) @ S(.046,.036,.046),COPPER)
        rod(s,base,(0,0,0),(0,-1.102,0),.031,CERAMIC,18)
        rod(s,base,(0,0,0),(sign*2.5,0,.0),.027,CLOUD,18)
        rod(s,base,(0,-.54,0),(sign*2.5,-.54,.0),.021,SLATE,16)
        for j in range(4):
            q=base @ T(x=sign*(.11+.66*j))
            rod(s,q,(0,0,0),(0,-1.102,0),.028,NICKEL,16)
            rod(s,q,(0,-.151,0),(0,-.194,-.127),.027,MICA,16)
            box(s,q,(.0,-.203,-.127),(.123,.041,.081),SLATE,.11)
            box(s,q,(.0,-.221,-.101),(.093,.016,.047),EMBER,.081)
    for i in range(33):
        x=(i-16)*.193
        box(s,I,(x,-1.783,.53),(.19,.084,2.1),CARBON,.046)
        for j in range(4):
            box(s,I,(x,-1.741,j*.54-.28),(.164,.011,.47),SLATE,.038)
