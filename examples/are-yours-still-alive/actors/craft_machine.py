"""Cooling aisle inside the first computer."""
from form import *

from scipy.interpolate import PchipInterpolator

GATE=6.431
SHIFT=19.473+GATE
GLIDE=PchipInterpolator([20.20,20.71,21.29,21.76,21.947,22.26,22.54,22.81,22.944,23.01],
                        [29.91,22.37,14.61,8.52,6.178,3.126,1.614,.943,.882,.884])

def bays(s):
    obsidian=mat("1e2c34",.561,.353,0,.421)
    ink=mat("0e1821",.281,.577,0,.216)
    alu=mat("708797",.641,.386,0,.184)
    ribs=mat("384752",.641,.391,0,.373)
    signals=mat("8bb5da",.38,.29,0,.21,807)
    pipe=mat("b87333",.821,.276,0,.156)
    # Seven servo trays per bay. Cable looms arc out from the doors.
    for e in (-1,1):
        for i in range(21):
            z=4-i*1.14
            m=T(e*2.18,0,z)@Y(-pi*.5*e)
            with s.scope(m):
                s.box((0,1.987,-.47),(1.095,3.966,.98),ink,.027)
                for k in (-1,1):
                    s.box((k*.517,1.996,.076),(.046,3.981,.218),ribs,.04)
                    s.box((k*.496,1.996,.207),(.015,3.684,.011),alu,.12)
                    s.cyl((k*.366,2.,.228),.025,3.61,pipe,n=16)
                for j in range(7):
                    y=.52+j*.499
                    s.box((0,y,.07),(.97,.446,.113),obsidian,.027)
                    s.box((0,y,.137),(.731,.391,.033),ink,.04)
                    lines=[T(0,y+.024*h,.16)@S(.673,.009,.019) for h in range(-7,8)]
                    s.add(cube(0),lines, ribs)
                    for k in (-1,1):
                        s.box((k*.406,y,.178),(.073,.389,.038),alu,.057)
                        s.box((k*.406,y,.213),(.046,.271,.039),ink,.031)
                        for l in range(3):
                            s.add(cube(.076,1),T(k*.405,y+.082*(l-1),.233)@S(.023,.026,.008),signals,
                                  extra=(j,i+2.7*e,k,l))
                        s.link((k*.341,y+.117,.17),(k*.364,y+.117,.244),.021,pipe,10)
                    s.box((.0,y-.211,.139),(.859,.018,.021),signals,.017,extra=(j,i*1.3,e,3.))
                for k in range(4):
                    pts=[]
                    for f in np.linspace(0,1,36):
                        pts.append((.19-.069*k+.192*sin(f*3.1),3.7+.591*f,.12+.5*sin(f*2.55)+k*.054))
                    s.pipe(pts,.021,pipe if k==1 else gun,10)
                s.box((0,3.92,.133),(.86,.053,.041),signals,.02,extra=(1.,i,e,4.))
            s.box((e*1.871,.0,z),(.078,.032,1.103),lit("97c9e6",.39))
        for i in range(6):
            s.cyl((e*(.721+.146*i),4.417,-7.42),.074,25.15,pipe if i%2 else ink,X(pi/2),n=18)
    for i in range(21):
        z=4-i*1.14
        s.box((0.,4.51,z),(5.64,.21,1.129),ink)
        s.box((0.,4.43,z),(.81,.321,.651),ribs)
        s.box((0.,4.25,z),(.621,.058,.526),lit("a7dbfd",2.57))
        s.box((0.,4.13,z),(4.55,.131,.086),gun)
        for k in range(-2,3):
            s.box((k*1.01,-.076,z),(1.006,.143,1.133),mat("273345",.716,.226,0,.17))
        s.box((0,.003,z),(.027,.005,1.113),pipe)
    # The inlaid centreline leads directly into the chamber floor.
    for side in (-1,1):
        for i in range(21):
            z=4.-i*1.14
            s.box((side*.941,.017,z),(.149,.023,1.121),ribs,.047)
            s.box((side*.941,.032,z),(.055,.016,.991),ink,.017)
            s.box((side*1.073,.017,z),(.021,.017,.89),signals,.017,extra=(1.,i,side,4.))
            slots=[T(side*.941,.04,z+k*.057)@S(.11,.011,.013) for k in range(-9,10)]
            s.add(cube(.0),slots,alu)
            for y in (.16,3.951):
                for i0 in range(3):
                    path=T(side*(1.71-i0*.066),y-.033*i0,z)@X(pi/2)
                    s.add(drum(16,0),path@S(.033,1.151,.033),pipe if i0==1 else gun)
            # Short transverse conduits light up a rack at a time.
            for j in range(3):
                y=1.012+j*1.01
                st=v([[1.891,y,z-.469],[1.811,y,z-.334],[1.781,y+.312,z-.311],
                      [1.804,y+.407,z-.183],[1.913,y+.41,z+.327]])
                st[:,0]*=side
                s.pipe(st,.0147,gun,8)
                st[:,0]-=.0142*side
                s.pipe(st,.0041,signals,7,extra=(j,i,side,3.))
    for j in range(22):
        z=4.531-j*1.14
        s.add(arch(1.957,2.13,.061,.0,pi,67),T(0,2.08,z),gun)
        if j%3==1:
            s.add(arch(1.953,1.968,.067,.0,pi,67),T(0,2.08,z+.012),signals,extra=(j,j,1.,3.))


def aperture(t):
    return smooth(20.961,21.894,t)


def leaves(s):
    """Eighteen sliding sectors. Each retracts by its own width into the wall.
    Both lips of the door catch the moving light from the guide channel."""
    iron=mat("344552",.781,.39,.0,.162,837)
    black=mat("0c1a28",.74,.226,.0,.161,837)
    chrome=mat("899da7",.784,.219,.0,.101)
    amber=mat("ae723a",.831,.267,.0,.116)
    ring=mat("26a7e1",.427,.307,.0,.067,838)
    n=18
    phi=tau/n
    clock=.081
    with s.scope(T(.0,2.114,GATE)):
        for ax,ay in ((-1,0),(1,0),(0,-1),(0,1)):
            s.box((ax*3.897,ay*3.897,-.183),
                  (3.349,9.,.615) if ax else (5.0,3.349,.615),black,.031)
        # Chased concentric bezels conceal the edge seals as they open.
        for r,outer,z,d,skin in [(1.722,3.761,.119,.419,iron),(1.708,2.132,.311,.117,black),
                (1.789,1.896,.427,.161,chrome),(1.927,2.021,.39,.146,amber),
                (1.743,1.759,.519,.071,ring),(1.618,1.721,.33,.083,amber),
                (1.624,1.643,.38,.034,ring),(1.651,1.737,-.107,.11,black)]:
            s.add(wheel(r/outer,193),T(z=z)@X(pi/2)@S(outer,d,outer),skin)
        for i in range(n):
            angle=phi*i
            with s.scope(Z(angle)):
                s.box((.0,1.96,.471),(.467,.116,.096),black,.087)
                s.box((.0,1.924,.533),(.214,.031,.023),ring,.071)
                for k in (-1,1):
                    s.cyl((k*.169,1.96,.53),.027,.023,chrome,X(pi/2),n=11)
                    s.box((k*.164,1.824,.518),(.057,.104,.047),black,.064)
                s.cyl((0.,1.828,.533),.053,.091,amber,X(pi/2),n=13)
            start=(-phi*.5-clock*.1)
            end=(phi*.5+clock*.1)
            def slide(c,theta=angle,i=i):
                travel=aperture(c.t)
                return Z(theta+.591*travel)@T(1.924*travel,.391*travel,-.013*(i%2)-.009)
            with s.scope(slide):
                s.add(arch(.001,1.96,.071,start,end,13),I,iron if i%2 else black)
                for r,r0 in [(.133,.163),(.416,.443),(.912,.941),(1.296,1.317),(1.361,1.397)]:
                    s.add(arch(r,r0,.023,start,end,17),T(z=.052),chrome)
                    s.add(arch(r-.047,r-.027,.011,start,end,17),T(z=.059),ring)
                s.add(arch(.113,1.692,.009,start+.017,start+.026,3),T(z=.063),amber)
                for j in range(12):
                    s.box((1.023,.022*j-.132,.064),(.067,.016,.018),black,.041)
                for j in range(5):
                    s.box((1.464,.066*j-.132,.051),(.059,.046,.017),ring if not j%2 else chrome,.067)
        s.add(arch(1.682,1.947,.11,pi*.94,pi*1.19,64),T(z=.553),black)


def race(c):
    # The last camera, aperture and lamps are identical to the next take.
    # Only the last few centimetres of the dolly differ at the cut.
    from mind_unit import illuminate
    illuminate(c)
    u=c.u
    t=c.t
    wake=aperture(t)
    home=smooth(21.86,22.966,t)
    rim=smooth(21.08,21.94,t)
    c.aux[5,2]=wake
    c.key=mix(v([.211,.363,.73]),v(c.key),home)
    c.bloom=mix(.819,c.bloom,home)
    c.exposure=mix(.637,c.exposure,home)
    c.density=mix(.026,c.density,home)
    c.contrast=mix(1.107,c.contrast,home)
    c.bounce=mix(.713,c.bounce,home)
    c.penumbra=mix(.037,c.penumbra,home)
    c.reflections=mix(.711,c.reflections,home)
    c.rays=mix(.061,c.rays,home)*(1.-.946*smooth(21.28,21.64,t)*(1.-smooth(22.27,22.72,t)))
    z=float(GLIDE(t))
    travelling=[
        ((0,3.857,24.14),(2.21,5.11,9.21),1.031,.066),
        ((0,3.857,17.64),(2.21,6.11,9.21),1.031,.066),
        ((0,3.857,11.02),(2.21,6.11,9.21),1.031,.066),
        ((1.561,3.376,GATE+.61),(2.91,7.37,16.3),.91,.039),
        (mix(v([-1.436,3.456,GATE-1.071]),v([-.341,2.117,-.712]),rim),
         mix(v([2.31,9.1,14.7]),v([.916,3.437,5.871]),rim),.533,.006),
        ((-1.481+.369*cos(u*3.),3.09,z-4.913),v([3.86,1.91,.73])*(1.171+.39*c.pulse),.46,.027*(1.-rim))]
    for i,(p,color,r,j) in enumerate(travelling):
        c.light[i]=mix(v([*p,r,*color,j]),v(c.light[i]),home)
    cabin_camera(c,False)


def cabin_camera(c,tall):
    t=c.t
    u=c.u
    handoff=smooth(21.93,23.009,t)
    eye=v([.833*(1.-u)**2-.39*handoff,
           1.327+.883*smooth(20.2,21.7,t)-.709*smooth(21.59,23.,t),GLIDE(t)])
    aim=mix(v([-.093+.089*u,2.114,GATE-.889]),v([.013,1.463,.0]),smooth(21.32,21.96,t))
    # Ease to the starting tangent of the next arc, including its focus rack.
    final_eye=v([-.441,1.477,.883])+v([.248,-.021,.123])*(t-23.)
    final_aim=v([.0,1.496,.0]) if tall else v([.013,1.463,.0])+v([.026,.022,.0])*(t-23.)
    snap=smooth(22.54,23.,t)
    eye=mix(eye,final_eye,snap)
    aim=mix(aim,final_aim,snap)
    follow=smooth(21.724,22.463,t)
    fov=mix(61.72+22.*int(tall),44. if tall else 33.,handoff)
    near=mix(.063,.028,snap)
    aperture=mix(.021,.011,smooth(21.7,22.71,t))
    depth=np.linalg.norm(eye-v([.0,1.53,.071]))
    focus=mix(4.3+.74*u,float(depth),follow)
    c.camera(eye,aim,fov,mix(-9.7*(1.-u)**2,-1.6,handoff),near=near,aperture=aperture,focus=focus)
