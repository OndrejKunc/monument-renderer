"""The Loom. A rotating induction hall and the pilot's service bridge.

Metres, +Y up, the pilot looks down negative Z. Every encoder and bracket
shares the phase of its carrier, including the thin stripes of light.
"""
from form import *

axis = 2.67
pewter = mat("83909a", .861, .347, .0, .279)
china = mat("abb9bf", .373, .387, .0, .131)
cast = mat("273545", .793, .361, .0, .313)
enamel = mat("212635", .566, .457, .0, .122)
copper = mat("c78351", .938, .291, .0, .187)
brass = mat("d2a162", .886, .313, .0, .186)
ice = mat("79d9ff", .34, .343, 4.3, .0, 755, .0)
arc = mat("a5e5ff", .28, .394, 7.6, .0, 755, .0)
torch = mat("ffae51", .23, .343, 6.46, .0, 755, 1.)
glow = mat("ffdca2", .23, .263, 9.26, .0, 755, 1.)
trans = X(pi/2)


def carousel(n, phase=0.):
    return v([Z(phase+tau*i/n) for i in range(n)])


def disk(s,inner,outer,z,d,surf,seg=224):
    s.add(wheel(round(inner/outer,6),seg), T(0.,0.,z)@trans@S(outer,d,outer),surf)


def cursors(s,r,wd,z,n=240,phase=.0):
    sets=carousel(n,phase)
    keys=sets[::6]
    s.add(cube(0.),sets@T(r+wd*.57,0.,z)@S(wd*.57,.014,.026),pewter)
    s.add(cube(.014,1),keys@T(r+wd*.527,0.,z+.013)@S(wd,.053,.077),brass)
    s.add(cube(.0),keys@T(r+wd*.413,0.,z+.054)@S(wd*.477,.02,.004),torch)


def bearings(s):
    # The control barrel carries an axial encoder and forty-two terminals.
    disk(s, 3.78,4.23,.0,.364,cast)
    disk(s, 3.94,4.17,.179,.104,copper)
    disk(s, 3.955,4.14,.212,.049,enamel)
    disk(s, 3.86,3.911,.174,.071,brass)
    disk(s, 3.849,3.862,.188,.053,ice)
    disk(s, 3.795,3.849,.182,.047,pewter)
    disk(s, 4.203,4.219,.162,.09,copper)
    cursors(s,3.962,.164,.243,336)
    guide=carousel(42)
    s.add(cube(.051,2),guide@T(4.427,0.,-.04)@S(.456,.427,.537),cast)
    s.add(cube(.04,1),guide@T(4.474,0.,.144)@S(.314,.359,.288),china)
    s.add(cube(.035,1),guide@T(4.463,0.,.242)@S(.203,.31,.141),enamel)
    # Opposite clips and contact straps.
    for sign in (-1.,1.):
        s.add(drum(9,.04),guide@T(4.303,sign*.173,.223)@trans@S(.036,.073,.036),brass)
        s.add(cube(.008,1),guide@T(4.435,sign*.21,.086)@S(.412,.04,.339),copper)
    # The fairing slopes away behind the face and reveals an active copper coil.
    for j in range(7):
        x=j-3
        s.add(cube(.0),guide@T(4.469,.039*x,.316)@S(.182,.013,.047),pewter)
        s.add(cube(.0),guide@T(4.334,.039*x,.28)@S(.038,.018,.041),
              torch if j in (0,1,2) else brass)
    pins=guide[1::3]
    s.add(cube(.013,1),pins@T(4.763,0.,.012)@S(.63,.097,.241),cast)
    s.add(cube(.013,1),pins@T(4.783,0.,.14)@S(.49,.026,.057),ice)


def gyroscope(s):
    """Two active crowns move past the stationary spine. The two axes only
    coincide after the visitor has chosen to engage."""
    def phase(c,rate):
        t=c.t
        sync=smooth(113.89,116.94,t)
        return rate*t+sync*.82*rate
    def pose(c):
        return Z(phase(c,.067))@X(.174*sin(.614*c.t)*(1.-smooth(113.94,116.51,c.t)))
    with s.scope(pose):
        bearings(s)
    with s.scope(lambda c:Z(.36+phase(c,-.107))@Y(.149*cos(.241*c.t)*(1.-smooth(113.78,116.4,c.t)))):
        disk(s,3.61,3.721,.08,.173,enamel)
        disk(s,3.661,3.697,.147,.098,pewter)
        disk(s,3.628,3.637,.168,.061,arc)
        # Interleaved conductors.
        arc0=arch(3.553,3.611,.112,.0,tau/14.-.032,22)
        s.add(arc0,carousel(14),copper)
        slots=carousel(98)
        s.add(cube(.0),slots@T(3.656,0.,.192)@S(.070,.017,.041),brass)
        s.add(cube(.0),slots[::7]@T(3.529,0.,.047)@S(.132,.076,.305),torch)
    disk(s,4.73,5.62,-.991,.812,enamel)
    disk(s,4.805,4.937,-.602,.171,pewter)
    disk(s,4.923,4.94,-.506,.071,ice)
    disk(s,5.287,5.41,-.54,.18,copper)
    disk(s,5.418,5.512,-.491,.187,cast)
    for i in range(4):
        disk(s,5.012+.051*i,5.04+.051*i,-.503,.201,brass)
    shuttle=carousel(84)
    s.add(cube(.0),shuttle@T(5.749,0.,-.766)@S(.72,.058,.356),pewter)
    s.add(cube(.022,1),shuttle[::2]@T(5.699,0.,-.711)@S(.46,.19,.527),cast)
    s.add(cube(.0),shuttle[::2]@T(5.761,0.,-.448)@S(.26,.021,.017),arc)
    s.add(cube(.0),shuttle[::7]@T(5.203,0.,-.227)@S(.81,.133,.43),brass)
    s.add(cube(.0),shuttle[::7]@T(5.203,0.,-.018)@S(.534,.032,.066),glow)
    disk(s,5.904,6.372,-.52,.392,cast)
    disk(s,5.994,6.278,-.287,.271,enamel)
    disk(s,6.167,6.187,-.14,.047,torch)
    # Receding thin rings are broken up by the radial guides in front.
    for r,z in [(3.791,-1.62),(4.221,-2.14),(4.411,-2.84),(4.19,-3.76),(4.13,-4.42)]:
        disk(s,r,r+.42,z,.37,cast)
        disk(s,r+.07,r+.119,z+.19,.027,copper)
        disk(s,r+.062,r+.073,z+.211,.016,ice)


def ribcage(s):
    """Segmented service shell. Everything is built around the optic axis."""
    cage=carousel(18,pi/18)
    tube=arch(8.81,9.783,34.,.0,tau/18.-.009,11)
    s.add(tube,cage@T(0.,0.,-1.),enamel)
    for n,r,z in [(14,6.524,-11.),(22,7.88,-9.6),(14,7.924,-3.06),(28,8.086,3.11)]:
        with s.scope(T(0.,0.,z)):
            ring=carousel(n,pi/n)
            disk(s,r,r+.22,.0,.64,cast)
            disk(s,r-.04,r+.045,.302,.172,copper)
            disk(s,r,r+.029,.391,.11,ice)
            s.add(cube(.013,1),ring@T(r+.44,.0,.0)@S(.92,.61,.812),cast)
            s.add(cube(.0),ring@T(r+.41,.0,.38)@S(.59,.487,.117),pewter)
            s.add(cube(.0),ring@T(r+.25,.0,.442)@S(.166,.25,.033),enamel)
            s.add(cube(.0),ring@T(r+.231,.0,.461)@S(.091,.133,.013),torch)
    # Service trunks and longitudinal arcs.
    for x,r,z in [(8.123,.133,10.6),(7.673,.094,6.44),(8.417,.243,9.21)]:
        s.add(drum(16,0),cage@T(x,0.,-.22)@trans@S(r,z*2,r),cast)
    for sign in (-1.,1.):
        s.add(cube(.0),cage@T(8.63,.18*sign,-1.46)@S(.22,.067,21.),pewter)
        s.add(cube(.0),cage@T(8.481,.19*sign,-1.46)@S(.064,.037,20.8),ice)
    # The transverse busbars are also the closest parallax references in
    # the long pullback at the end of the second verse.
    for i in range(3):
        slots=carousel(42,pi/42+i*.08)
        z=-8.83+i*3.23
        s.add(cube(.0),slots@T(7.7,.0,z)@S(.78,.32,1.79),enamel)
        s.add(cube(.0),slots@T(7.278,.0,z)@S(.11,.131,1.29),pewter)
        s.add(cube(.0),slots@T(7.211,.0,z)@S(.04,.053,.87),torch if i==1 else ice)
    # Arc segments catch small moving glints as the camera moves.
    for j in range(7):
        r=8.14+.052*j
        arcs=arch(r,r+.026,.092,.0,tau/36-.026,11)
        s.add(arcs,carousel(36)@T(.0,.0,1.32-.117*j),brass)
    for side in (-1.,1.):
        # Paired galleries several metres across the chasm, behind the bridge.
        x=6.128*side
        for y in (-2.66,-.48,2.77):
            s.box((x,y,-3.),(2.6,.251,20.6),cast)
            s.box((x-1.28*side,y+.036,-3.),(.061,.039,20.5),torch)
            s.link((x-1.17*side,y+.88,-12.9),(x-1.17*side,y+.88,6.9),.041,pewter)
            for i in range(10):
                z=-12.+i*2.
                s.cyl((x-1.17*side,y+.445,z),.029,.882,pewter,n=9,b=0)
                s.box((x,y-.78,z),(.61,1.39,.359),cast,b=.0)
                s.box((x-.312*side,y-.69,z),(.028,.761,.029),ice,b=.0)
    # The light well continues behind the aperture, without a far wall.
    for i in range(7):
        z=-13.72-3.1*i
        r=4.46-.092*i
        disk(s,r,r+3.46,z,1.1,enamel,144)
        disk(s,r+.038,r+.095,z+.668,.127,cast,144)
        disk(s,r+.056,r+.068,z+.78,.127,ice,144)


def bridge(s):
    """A narrow spine into the machine. Relieved steel, brass and clear space
    around the silhouette in the over-the-shoulder cuts."""
    s.box((0.,-.218,6.6),(1.99,.321,15.92),enamel,.063)
    s.cyl((0.,-.117,.0),1.348,.247,cast,n=148)
    s.cyl((0.,-.018,.0),1.146,.074,enamel,n=148)
    s.hoop((0.,.021,.0),1.143,.016,brass,n=154)
    s.hoop((0.,.024,.0),1.082,.006,torch,n=154)
    s.hoop((0.,.011,.0),1.256,.006,ice,n=154)
    for j in range(20):
        z=j*.663+1.23
        s.box((.0,-.041,z),(1.92,.075,.65),cast,.013)
        for side in (-1.,1.):
            x=.831*side
            s.box((x,.001,z),(.022,.014,.64),brass,.0)
            s.box((x-.038*side,.0,z+.171),(.017,.014,.241),torch,.0)
            s.box((x+.116*side,.0,z),(.087,.113,.646),pewter,.0)
            s.box((x+.116*side,.021,z),(.087,.134,.061),cast,.0)
            if j%2==1:
                s.link((x+.123*side,.043,z),(x+.123*side,.49,z),.021,cast,n=9)
                s.cyl((x+.123*side,.476,z),.034,.061,torch,n=12,b=.0)
    for side in (-1.,1.):
        x=.953*side
        s.link((x,.491,1.88),(x,.491,14.01),.026,copper,n=16)
        s.link((x,.497,1.88),(x,.497,14.01),.027,pewter,n=16)
        s.link((x+.029*side,.467,1.88),(x+.029*side,.467,14.01),.009,torch,n=8)
        s.link((x,.261,1.88),(x,.261,14.01),.013,cast,n=12)
        # A soft catenary running under the bridge.
        for j in range(3):
            a=np.linspace(0.,1.,44)
            line=np.column_stack([.628*side+.119*side*j+.193*side*np.sin(a*7.7),
                                  -.13-(.66+.22*j)*np.sin(pi*a)**.82,
                                  .32-6.64*a])
            s.pipe(line,.031,brass if j==1 else cast,n=8)


def engine(s):
    with s.scope(T(0.,axis,.0)):
        ribcage(s)
        with s.scope(T(.0,.0,-7.88)):
            gyroscope(s)
    bridge(s)
