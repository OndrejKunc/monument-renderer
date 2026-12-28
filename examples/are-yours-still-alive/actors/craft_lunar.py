"""Earth in the sky over a basalt plain. Metres, sun grazing the local horizon."""
from form import *
import terra

REGOLITH = mat("858388", .035, .81, 0, .42, 803)
ABSORBER = mat("232428", .51, .551, 0, .29)
CANVAS = mat("bcb7aa", .08, .68, 0., .426, 481)
TRIM = mat("545351", .41, .531, 0., .36)


def gaiters(s):
    # Flexible overboots, heel reinforcement, fasteners, gaiter straps and
    # rubber lugs. The axes follow the two feet of the pressure suit.
    from voyage_lookout import boot_frame
    with s.scope(Y(pi)):
        for side in (-1,1):
            frame=boot_frame(side)
            with s.scope(frame):
                s.box((.0,-.061,.012),(.235,.066,.329),TRIM,.32)
                s.box((.0,-.017,-.074),(.224,.095,.154),CANVAS,.34)
                s.box((.0,.029,-.076),(.219,.027,.147),TRIM,.23)
                s.box((.0,.029,-.147),(.071,.047,.021),steel,.132)
                s.box((.0,.029,-.163),(.051,.024,.016),ABSORBER,.13)
                for k in (-1,1):
                    s.box((.087*k,-.05,-.149),(.032,.063,.029),ABSORBER,.25)
                    s.link((.103*k,.118,-.09),(.114*k,-.018,.084),.012,CANVAS)
                    for i in range(8):
                        dz=.04*i-.112
                        s.box((.114*k,-.076,dz),(.014,.048,.023),ABSORBER,.22)
                    for dz in (-.071,-.011,.049):
                        s.cyl((k*.112,.026,dz),.009,.013,steel,Z(pi/2),n=11)
                    s.box((k*.107,.089,0),(.031,.054,.084),silver,.119)
                    s.box((k*.116,.089,0),(.023,.037,.064),TRIM,.154)
                for i in range(6):
                    s.box(((i-2.5)*.032,-.055,-.155),(.021,.058,.021),ABSORBER,.129)

def camera(c):
    u=c.u
    c.type=803.
    c.sun=(-.934,.24,-.371)
    c.key=(6.12,5.86,5.44)
    c.sky=(.003,.009,.019)
    c.horizon=(.002,.003,.006)
    c.fog=(0.,0.,0.)
    c.sunSize=0
    c.density=c.dust=c.cloud=c.rays=0.
    c.shadow=(-2.35,1.17,-5.3,14.61)
    c.ambient=.117
    c.exposure=.879
    c.probe=(9,.086,.055)
    c.env=.158
    c.grit=.86
    c.penumbra=.005
    c.contrast=1.043
    c.lamp(0,(-.94,.104,2.79),(3.68,3.48,3.21),1.87)
    c.lamp(1,(2.75,2.31,-.5),(.496,.931,1.87),.93)
    c.lamp(2,(-5.84,4.73,-7.49),(13.48,15.65,19.37),2.43)
    c.aux[1]=(-.174,.271,-1.,.0)
    c.aux[4]=(31.*rad,8.*rad,116500.,.0)
    c.aux[5,:3]=(1.08,.77,.1)
    c.camera((.98-1.11*u,.21+.26*u,4.84+1.27*u),(.288-.158*u,.83+.14*u,0.),
             36.2-6.3*u,1.94-2.23*u,near=.079,far=430.,aperture=.006)
