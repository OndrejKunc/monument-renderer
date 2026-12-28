"""Human light. New coverage on the shared Star to Star sets.

The observatory and desk have their own mechanical clocks. A character
performance however always uses X-A time. There is no second film's audio,
text, pilot or silhouette baked into the chamber or cornea.
"""
from functools import lru_cache
from weakref import ref
from math import sin,pi
import numpy as np
from scipy.interpolate import PchipInterpolator
from space import Frame as Camera, v, X, Y, Z, T, S, I, norm, mix, ease, smooth, unit
from form import Scene, mat
import terra
from stage import install_earth
import mind_voice as voice
import mind_unit
import craft_lunar as moon
import mind_eye
import mind_engine
import craft_machine as racks
import craft_observatory as dome
import archive_winter as observatory
import craft_gallery as library
from mind_speech import STOPS
from atlas_page import atlas,ink
from embers import spray

SHUTTER={'servers':.59,'rush':.56,'lookback':.38,'reckoning':.431,'engraving':.37,'human':.41}
def planet():
    s=Scene()
    install_earth(s)
    s.box((0,5,0),(.01,.01,.01),mat('000000'),0)
    return s

def orbit(c,lat,lon,height,azimuth,sun,aim,el,fov,roll,lights,clouds):
    c.type=324.
    c.key=(2.91,2.52,1.87)
    c.sky=(.003,.009,.021)
    c.horizon=(.015,.026,.057)
    c.fog=(0.,0.,0.)
    c.cloud=c.dust=c.sunSize=c.density=c.rays=.0
    c.ambient=.421
    c.probe=(3,.22,.11)
    c.env=.187
    c.bloom=.85
    c.exposure=.91
    c.contrast=1.054
    c.warm=.061
    c.grit=.52
    c.lens_grade=.29
    c.bounce=.377
    c.reflections=.269
    c.penumbra=.00471
    c.vignette=.793
    terra.orbit(c,lat,lon,height,azimuth,terra.horizon(height)+sun,clouds,lights,3.)
    c.camera((0,0,0),terra.direction(aim,terra.horizon(height)+el),fov,roll,near=.2,far=81.)

def marble(c):
    u=c.u
    orbit(c,29.+.65*u,8.+2.14*u,1630.,6.,-.91+2.36*u,-2.4,-7.+1.2*u,
          33.2-2.7*u+15*c.tall,-17.4+5.1*u,2.57,.82)
    c.bloom=.93
    c.exposure=.98-.21*smooth(.337,.947,u)

def home(c):
    u=c.u
    orbit(c,37.5+1.79*u,11.+1.21*u,1120.,-33.,6.81,-3.,-14.+6.*u,39.+13*c.tall,12.-6.*u,3.,.69)
    c.exposure=1.047

def aisle():
    s=Scene()
    from archive_relay import patch
    with s.scope(T(0,.084,racks.SHIFT)):
        racks.bays(s)
        patch(s)
    racks.leaves(s)
    return s

def anteroom():
    # The iris at the end of the service aisle opens on the same actor
    # and induction drum as the reverse shot. The near gates remain in
    # front, masking the reveal until the mechanical leaves retract.
    from face_coif import install
    s=aisle()
    with s.scope(T(0.,-.357,-.171)):
        mind_engine.engine(s)
        def distant(c):
            return T(0.,3.126+.037*sin(1.43*139.),-5.86)@Y(.391)@X(.139)@Z(-.065)@S(1.812,1.694,1.836)
        voice.portrait(s,distant,.191)
        group=next(i for i,(_,f) in enumerate(s.transforms) if f is distant)
        install(s,group)
        # At this distance the separate glitter beads are subpixel.
        # The chamber's close lens alone resolves their tiny billboards.
        s.items=[(mesh,m,(*pigment[:9],.081,*pigment[10:]) if pigment[7]==763 else pigment,parent,extra)
                 for mesh,m,pigment,parent,extra in s.items
                 if not (pigment[7]==763 and pigment[9]>2.5)]
    return s

def servers(c):
    u=c.u
    c.t=20.282+.91*u
    racks.race(c)
    z=28.6-12.47*u
    approach=.59*u+.41*ease(u)
    c.camera((1.239-1.11*approach,1.467+.59*u,z),(.076,2.1,z-8.91),
             57.4+17*c.tall,-6.61+5.94*u,aperture=.017,focus=5.17+2.03*u,far=72.)
    c.lamp(5,(.561,2.11,z-2.46),v([.87,4.76,9.87])*(1.+c.pulse),.41,.006)
    c.exposure=.89
    c.lens_grade=.12

def rush(c):
    u=c.u
    c.t=20.48+1.21*u
    racks.race(c)
    z=26.3-16.7*u
    c.camera((-.31+.31*u,2.38-.371*u,z),(.0,2.067,5.51),57.1-9.83*u+15*c.tall,
             3.17*(1.-u),near=.048,aperture=.019,focus=5.81)
    reveal=smooth(.6,.993,u)
    c.exposure=.967-.162*reveal
    c.density*=1.-.651*reveal
    c.aux[0,0]=1.
    c.aux[2,0]=.871
    c.lamp(4,(0,2.3,7.77),v([1.54,8.31,22.17])*(.41+3.1*u*u)*(1.-.54*reveal),1.01,.003)
    c.lamp(5,(-.61,1.18,z-3.1),v([1.3,4.36,8.41])*(1.+c.pulse),.471,.006)

def telescope(c):
    c.u=.031+.956*c.u
    c.t=60.62+3.98*c.u
    dome.rise(c)
    # A slow rack from the cartographer's head to the objective.
    k=.713*c.u+.287*ease(c.u)
    e=v([-3.217-2.116*k,3.519+.744*k,-10.217-5.146*k])
    t=mix(v([-1.327,3.971,-7.296]),v([.161,7.53,1.67]),ease(c.u))
    c.camera(e,t,48.47+11.64*k+21*c.tall,roll=1.13-2.033*k,
             near=.051,far=195.,aperture=.019+.011*k)
    c.focus=float(norm(e-mix(v([-2.446,3.81,-8.396]),v([.0,7.31,-.571]),smooth(.01,.83,c.u)))[0])
    c.key=(1.34,2.447,4.471)
    c.exposure=.661
    c.env=.271
    c.lamp(0,(-6.37,9.81,6.617),(102.,56.1,17.1),1.533,.006)
    c.lamp(1,(6.187,4.37,-3.583),(72.,39.1,9.4),1.371,.004)
    c.lamp(2,(-2.741,3.98,-6.11),(23.43,11.31,2.91),.746,.013)
    c.lamp(3,(1.89,4.06,-6.03),(26.1,13.3,3.23),.52,.012)
    c.lamp(5,(-3.773,4.264,-9.46),(2.93,2.246,2.137),.81,.009)

def optic(c):
    c.u=.031+.791*c.u
    c.t=57.25+3.37*c.u
    dome.optic(c)
    c.fov+=15*c.tall

def scholar(c):
    c.u=.114+.78*c.u
    c.t=73.64+4.52*c.u
    library.mortal(c)
    c.fov-=4.13
    c.fov+=15*c.tall

def engraving(c):
    c.t=80.596+2.251*c.u
    library.inscription(c)
    k=ease(c.u)
    lead=smooth(.76,1.,c.u)
    eye=v([.68+.616*k,-.831+.52*k,1.57-.527*k])
    # Let the hand cross the paper independently of the crane move.
    aim=v([1.363-.067*k,-1.834-.006*k,1.011-.0745*k])
    c.camera(eye,aim,28.17-6.1*lead+11*c.tall,roll=-5.4+5.4*k,near=.018,
             aperture=.014-.011*k,focus=float(norm(eye-mix(ink(c.t),aim,k))[0]))

# Coarticulation for the close shots of the terrestrial intelligence.
PHRASES=[
    [(4.56,'_'),(4.72,'air'),(4.837,'AA'),(4.916,'I'),(4.97,'W'),(5.064,'UH'),
     (5.16,'S'),(5.27,'B'),(5.364,'I'),(5.46,'T'),(5.56,'O'),(5.67,'N'),
     (5.746,'EH'),(5.887,'R'),(6.042,'TH'),(6.214,'air'),(6.314,'T'),(6.376,'U'),
     (6.469,'F'),(6.582,'AA'),(6.668,'I'),(6.734,'N'),(6.818,'EE'),(6.92,'U'),(7.21,'_')],
    [(15.19,'_'),(15.33,'U'),(15.424,'M'),(15.518,'EE'),(15.599,'N'),(15.673,'TH'),
     (15.72,'UH'),(15.755,'W'),(15.836,'AH'),(15.919,'N'),(16.04,'S'),(16.1,'U'),
     (16.19,'M'),(16.292,'EH'),(16.364,'T'),(16.446,'M'),(16.555,'EE'),(16.82,'air'),
     (17.34,'_')],
    [(41.42,'_'),(41.55,'W'),(41.61,'AH'),(41.697,'T'),(41.79,'AE'),(41.861,'B'),
     (41.963,'EH'),(42.031,'N'),(42.104,'T'),(42.18,'U'),(42.27,'TH'),(42.33,'W'),
     (42.43,'AH'),(42.531,'N'),(42.67,'S'),(42.933,'air'),(43.574,'_'),
     (43.916,'air'),(44.06,'U'),(44.154,'K'),(44.251,'EH'),(44.383,'F'),
     (44.471,'U'),(44.548,'L'),(44.663,'AA'),(44.734,'I'),(44.897,'F'),(45.16,'_')],
    [(75.754,'_'),(75.892,'TH'),(75.984,'EH'),(76.059,'N'),(76.134,'W'),(76.193,'AH'),
     (76.252,'T'),(76.31,'I'),(76.362,'T'),(76.413,'U'),(76.5,'T'),(76.589,'U'),
     (76.683,'T'),(76.75,'TH'),(76.827,'EH'),(76.929,'M'),(77.29,'_')],
    [(140.67,'_'),(140.925,'air'),(141.044,'EH'),(141.143,'F'),(141.208,'R'),
     (141.268,'EE'),(141.340,'TH'),(141.414,'I'),(141.488,'N'),(141.587,'_')]
]

@lru_cache(1)
def visemes():
    return [(line[0][0],line[-1][0],PchipInterpolator([t for t,k in line],[STOPS[k] for t,k in line]))
            for line in PHRASES]

def speech(s,group):
    data=ref(s)
    rows=None
    def animate(c,objects,base):
        nonlocal rows
        if rows is None:rows=np.flatnonzero(data().groups==group)
        for a,b,shape in visemes():
            if a<=c.t<=b:
                jaw,rounding,width,seal=shape(c.t)
                objects[rows,7]=((.98 if c.t>140 else .86)*jaw,rounding,width,seal)
                objects[rows,6,2:]=(.23+.71*jaw,.067+c.pulse*.21)
                break
    s.events.append(animate)

def head(c):
    u=c.u
    # Both sections of the final move share an optical axis and a performance.
    linger=smooth(139.,141.18,c.t)
    resolve=(.391-.429*linger,.139-.19*linger+.033*smooth(141.12,141.65,c.t),-.065+.077*linger)
    yaw,tilt,roll={
        'thinking':resolve, 'answer':resolve,
        'voice':(.1-.131*u,.093-.146*ease(u),.043-.086*u),
        'clarify':(.476-.31*u,.113-.184*ease(u),-.047),
        'fate':(-.453+.371*u,.026+.114*ease(u),.021),
        'accusation':(.071-.167*u,.024+.173*ease(u),-.02),
    }[c.name]
    return T(0,3.126+.037*sin(1.43*c.t),-5.86)@Y(yaw)@X(tilt)@Z(roll)@S(1.812,1.694,1.836)

def intelligence(glance=False):
    s=Scene()
    mind_engine.engine(s)
    voice.portrait(s)
    # The only actor is our AI. Keep the three-dimensional fibres, replace its pose and voice.
    group=next(i for i,(_,f) in enumerate(s.transforms) if f is voice.attitude)
    s.transforms[group]=(s.transforms[group][0],head)
    speech(s,group)
    from face_coif import install as coiffure
    coiffure(s,group)
    if glance:
        from face_gaze import install
        install(s,group)
    spray(s,1603,pos=(0.,2.8,-5.7),spread=(4.,3.,1.4),vel=(.12,.31,-.23),
          life=3.12,color=(.81,1.641,3.86),r=.006,seed=431)
    spray(s,247,pos=(0.,1.3,-2.61),spread=(3.,1.23,1.21),vel=(.062,.037,-.086),
          life=4.26,color=(2.18,1.048,.234),r=.004,seed=462)
    return s

def reflection():
    return intelligence(True)

def portrait(c,eye,aim,angle,isolated,roll=0,gold=0):
    mind_unit.illuminate(c)
    c.aux[0]=[1.,0.,gold,0.]
    c.aux[1]=[0.,.11,1.64,.979]
    c.aux[2]=[isolated,.094,0,0]
    c.camera(eye,aim,angle+int(c.tall)*11,roll=roll,aperture=.029,near=.034)
    c.shadow=(.0,2.7,-5.7,6.)
    c.bloom=1.21
    c.exposure=1.054
    c.grit=.716
    c.contrast=1.023
    c.density=.028
    c.rays=.039
    k=1.-.969*isolated
    c.key=v(c.key)*k
    c.env*=k
    c.ambient*=k
    c.light=[(*lamp[:4],*(v(lamp[4:7])*k),lamp[7]) for lamp in c.light]

def projection(c):
    u=c.u
    portrait(c,(-4.81+1.58*u,2.74+.37*u,-4.29+3.06*u),
             (-.371+.21*u,2.493+.251*u,-4.617),53.4-5.7*u,.59+.31*u,-2.1+2.1*u)

def question(c):
    u=c.u
    portrait(c,(1.337+1.074*u,3.34-.38*u,.83+1.3*u),(.18,2.86,-5.113),
             42.31+4.*u,.167+.29*u,1.17-u)

def doubt(c):
    u=c.u
    # Clear the wave behind the ear while holding the same distance from
    # the projection and arriving at the original final camera position.
    turn=.479*(1.-u)
    x,z=4.61-1.54*u,.45+3.16*u
    sn,cs=sin(turn),np.cos(turn)
    eye=(x*cs-z*sn,3.29-.51*u,x*sn+z*cs-5.86)
    portrait(c,eye,(.136,2.682,-4.724),48.16-4.1*u,.927,1.4-2.7*u,.13*u)

def alarm(c):
    u=c.u
    portrait(c,(-1.631+.87*u,2.84+.27*u,-.67-.87*u),(-.21,2.55,-4.49),
             48.6-5.21*u,.97,0.,.27+.11*u)

def reckoning(c):
    # The eyes lift before the answer. Retreating light takes the choir
    # out of the room, leaving only the colour of the opening speaker.
    u=(c.t-139.)/2.65
    a=1.-(1.-u)**1.56
    colour=.191*(1.-smooth(139.76,141.1,c.t))
    portrait(c,(-2.41+2.18*a,2.72-.11*a,1.371-2.067*a),
             (-.094+.11*a,2.646-.169*a,-4.43),
             38.43-1.17*a,.811+.182*a, -1.86+1.86*a,colour)
    c.aux[1,2:]=(2.197,1.33)
    c.aux[3]=(.0,smooth(140.486,140.923,c.t),1.,u)
    c.aperture=.0167
    c.bloom=1.09
    c.exposure=1.113
    c.grit=.476

def shore():
    # Keep a solitary explorer in the foreground. In the following cut
    # our ancestors stand like this, backs to us, looking at the sky.
    from voyage_lookout import astronaut, head as helmet
    from types import SimpleNamespace
    s=Scene()
    install_earth(s)
    import archive_mare
    archive_mare.terrain(s)
    with s.scope(T(1.17,1.743,.0)@Y(.347)):
        astronaut(s,lunar=True)
        moon.gaiters(s)
        archive_mare.equipment(s)
    joint=next(i for i,(_,f) in enumerate(s.transforms) if f is helmet)
    def raise_head(c):
        return helmet(SimpleNamespace(name='craft_moon',u=c.u))
    s.transforms[joint]=(s.transforms[joint][0],raise_head)
    with s.scope(I,parent=joint):
        archive_mare.cap(s)
    return s

def lookback(c):
    import archive_mare
    moon.camera(c)
    c.sun=archive_mare.SUN
    u=c.u
    k=ease(u)
    e=v([1.042-.852*u,1.754-.523*u,1.307+2.914*u])
    a=v([1.004-.527*u,1.783+.176*u,-.219])
    if c.tall:
        a[0]+=.241*u
        a[1]+=.224
    c.aux[1]=(-.157 if not c.tall else -.035,.282 if c.tall else .226,-1.,0.)
    c.camera(e,a,35.81-6.64*k+18*c.tall,roll=-3.17+3.89*u,
             near=.048,far=430.,aperture=.00091,focus=float(norm(e-a)[0]))
    c.shadow=(.13,.91,-7.41,16.3)
    c.grit=.573
    c.exposure=.921
    c.lamp(3,(-.491,1.415,2.76),(2.14,2.586,3.019),1.37)

def eye():
    from face_lids import articulate
    s=Scene()
    mind_eye.ocular(s)
    articulate(s)
    return s

def iris(c):
    u=c.u
    c.t=115.236+1.04*u
    mind_eye.witness(c)
    c.aux[5,1]=.78*smooth(.16,.88,u)
    c.fov+=6*c.tall

def human(c):
    u=c.u
    t=c.t
    c.t=115.251+.41*u
    mind_eye.witness(c)
    c.type=707.
    c.t=t
    c.aux[4,0]=1.-smooth(134.37,134.79,t)
    c.aux[5,1]=0.
    c.aux[5,2]=smooth(134.6,134.91,t)*.86+.069*smooth(135.81,135.96,t)
    c.camera((-1.171+.924*u,.379-.441*u,8.941-2.779*u),(-.171+.211*u,-.046,1.06),
             21.7-1.8*u+8*c.tall,-2.17+2.3*u,aperture=.027,near=.017,far=47.)
    c.exposure=.471+.611*smooth(.0,.47,u)
    c.lamp(0,(-3.1,2.7,4.6),v([21.36,9.17,4.77])*(.631+.65*u),1.313)
    c.lamp(1,(3.86,.547,1.61),(.93,4.6,11.21),.736)
    c.grit=.47

BUILD={'marble':planet,'home':planet,'servers':aisle,'rush':anteroom,
       'telescope':observatory.hall,'optic':observatory.hall,'scholar':atlas,'engraving':atlas,
       'projection':intelligence,'question':intelligence,'doubt':intelligence,'alarm':intelligence,
       'lookback':shore,'reckoning':reflection,'iris':eye,'human':eye}
