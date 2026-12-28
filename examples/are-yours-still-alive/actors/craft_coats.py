"""The people at the meridian circle, modelled in metres."""
from form import *
from craft_observatory import BRASS, GOLD, OAK, IRON, EBONY, STEEL, BLUE, ENAMEL
from bridge_profile import features

WOOD=mat("542818",.136,.336,.0,.317,420)
WOOL=mat("25262b",.014,.711,.0,.117,841)
HOSE=mat("443630",.0,.613,.0,.163,841)
LEATHER=mat("44251b",.074,.427,.0,.119,846)
TARNISH=mat("a66739",.623,.361,0,.137,421)
VELVET=mat("771a14",.014,.639,0,.19,841)
STITCH=mat("d1933b",.511,.437,0,.161,841)
LINEN=mat("d6c6a7",.013,.663,0,.064,841)
HIDE=mat("251712",.081,.341,0,.067,846)
VEST=mat("832515",.027,.61,0,.097,841)


def heads(s,task,number):
    grey=(.54,.014,.39,.189,.71)[number]
    with s.scope(S(.974 if task==1 else 1.)):
        # The gantry camera sees the operators from behind and in profile.
        # Keep the whole face, neck and hairline together as the head turns.
        features(s,grey,task==1)
        if task==1:
            s.link((-.067,.029,.143),(.059,.002,.148),.0021,GOLD,9)
            s.add(ball(11,7),T(-.065,.029,.143)@S(.0057),BRASS)
        if number in (2,3):
            s.add(lathe([(.108,.029),(.109,.041),(.103,.091),(.096,.126),(.069,.143),(.0,.153)],43,11,.026),S(1.,1.,1.16),WOOL)
            s.cyl((0.,.047,.0),.137,.009,HIDE,n=52)
            s.cyl((0.,.069,.0),.111,.034,VEST,n=51)
            s.hoop((0.,.089,.0),.11,.003,BRASS,n=41)


def shoes(s,number):
    for k in (-1,1):
        # The operators lean into their forward foot.
        z=(.112 if number!=2 else .019)*k
        x=(.157 if number!=1 else .131)*k
        knee=v([x*.97,.459,z*.67+.096])
        hip=v([k*.107,.838,.0])
        ankle=v([x,.093,z])
        s.add(drum(25,.216),bar(hip,knee,.086)@S(1.,1.056,1.),HOSE)
        s.add(ball(22,16),T(knee)@S(.087,.091,.087),HOSE)
        s.add(drum(19),bar(ankle,knee,.066),HOSE)
        with s.scope(bar(ankle,knee,.077)):
            s.add(lathe([(.783,-.491),(.754,-.346),(.821,-.274),(.993,.177),
                        (1.,.303),(1.029,.401),(.94,.411)],36,12,.044),S(1.,1.,1.047),LEATHER)
            for y,r,t in [(.367,1.064,.081),(.264,1.033,.017),(-.346,.877,.146),(-.22,.91,.047)]:
                s.cyl((.0,y,.0),r,t,HIDE,n=29)
        with s.scope(T(x,.0,z)@Y(k*.194)):
            s.box((.0,.016,.044),(.139,.033,.284),HIDE,.17)
            s.box((.0,.018,-.054),(.133,.036,.091),WOOL,.136)
            s.add(ball(28,16),T(.0,.062,.047)@S(.071,.047,.154),LEATHER)
            s.add(ball(24,12),T(.0,.093,.017)@X(.593)@S(.061,.053,.108),HIDE)
            s.box((k*.066,.104,.038),(.013,.029,.052),TARNISH,.073)


def braid(s,number):
    # A narrowly cut standing collar and a chain of office. Facing backs
    # echo the four points on the navigator's cloak.
    dye=VELVET if number in (0,2,4) else WOOL
    s.add(lathe([(.109,1.425),(.138,1.454),(.117,1.49),(.117,1.537),(.109,1.559),
                 (.097,1.568)],81,17,.017),T(z=.013)@S(1.,1.,1.027),dye)
    for h,r,col in [(1.464,.136,HIDE),(1.497,.12,STITCH),(1.552,.115,STITCH)]:
        s.hoop((0.,h,.013),r,.0037,col,n=69)
    for k in (-1,1):
        # Small shoulder tabs lie directly on the sloping coat.
        with s.scope(T(.169*k,1.474,.004)@Z(-k*.377)):
            s.box((.0,.0,.0),(.143,.018,.112),dye,.143)
            for z in (-.051,.051):
                s.box((.0,.01,z),(.14,.009,.006),STITCH,.194)
            s.add(ball(12,9),T(k*.044,.014,.0)@S(.011,.005,.011),GOLD)
            for j in range(3+number%2):
                s.box((k*(.011-.016*j),.013,.0),(.005,.007,.101),TARNISH,.091)
    # A curved braided seam gives shape to the shoulder blades.
    x=np.linspace(-.199,.199,103)
    z=-np.sqrt(np.maximum(.0,1.-(x/.234)**2))*.171
    y=1.307+1.361*x*x
    for offset in (0.,.018):
        s.pipe(np.column_stack((x,y+offset,z)),.0037,STITCH if offset else HIDE,6)
    if number in (0,3):
        for k in (-1,1):
            t=np.linspace(.0,1.,63)
            x=k*.167*t
            y=1.27+.18*t*t
            z=-.186+.072*t**3
            s.pipe(np.column_stack((x,y,z)),.0043,TARNISH,7)
        with s.scope(T(.0,1.266,-.19)@Y(pi)):
            s.cyl((0.,.0,.0),.064,.012,BRASS,X(pi/2),n=59)
            s.cyl((0.,.0,.007),.056,.009,BLUE,X(pi/2),n=57)
            s.hoop((0.,.0,.014),.049,.0024,GOLD,X(pi/2),n=53)
            for i in range(4):
                t=np.linspace(.0,1.,11)[:,None]
                s.add(surface(.011*(1.-t)**1.39*v([-1.,.0,1.]),.054*t,
                              .017+.007*(1.-t)*v([0.,1.,0.])),Z(i*pi*.5),STITCH)
    s.add(drum(67),T(y=1.021)@S(.199,.069,.156),LEATHER)
    for h in (.99,1.053):
        s.add(rim(.009,67),T(y=h)@S(.2,.2,.16),STITCH)
    for k in (-1,1):
        s.add(ball(11,8),T(.091*k,1.021,-.139)@S(.007),GOLD)
        s.box((.183*k,1.019,-.05),(.026,.093,.026),HIDE,.093)
    # A field case for brass dividers and a small leather-bound log.
    if number in (0,1,4):
        with s.scope(T(-.197,.923,-.066)@Y(.79)@Z(-.13)):
            s.box((.0,.0,.0),(.143,.169,.069),HIDE,.081)
            s.box((.0,.04,-.033),(.144,.081,.017),LEATHER,.081)
            s.add(ball(16,12),T(.0,.021,-.043)@S(.011),BRASS)
            s.box((.0,.054,.03),(.083,.109,.039),HIDE,.057)
