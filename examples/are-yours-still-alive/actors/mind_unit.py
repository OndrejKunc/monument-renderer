"""Projector lighting in the server room."""
from form import *


def illuminate(c):
    t=c.t
    life=smooth(27.475,29.24,t)
    c.type=700.
    c.aux[0]=[life,.0,.0,.0]
    c.aux[1]=[.0,smooth(29.,33.,t),1.35,.86]
    close=c.name in ('mind_reply','mind_offer')
    c.aux[2,0]=float(close)
    c.aux[2,1]=.034+.071*smooth(25.733,28.31,t)
    c.sky=(.004,.012,.023)
    c.horizon=(.006,.019,.032)
    c.interior=1.
    c.sun=(-.677,.643,-.481)
    c.key=(.71,1.24,2.11)
    c.cloud=c.dust=c.sunSize=0.
    c.fog=(.004,.013,.024)
    c.density=.039 if not close else .026
    c.ambient=.41
    c.probe=(0,.171,.094)
    c.env=.136
    c.shadow=(0.,2.7,-3.6,6.)
    c.exposure=.941
    c.contrast=1.073
    c.bloom=1.097
    c.rays=.19
    c.lamp(0,(-2.44,4.86,-4.12),(2.78,8.52,12.41),.664,.003)
    c.lamp(1,(2.57,2.72,-6.14),(16.53,7.88,1.77),.35,.007)
    c.lamp(2,(-.63,2.12,-6.61),(2.13,8.26,13.),.34,.002)
    c.lamp(3,(.361,1.719,-.287),(2.683,1.253,.411),.214,.0001)
    c.lamp(4,(-.577,1.73,-.84),(.97,2.17,4.76),.35,.002)
    c.lamp(5,(-.367,1.571,.734),(.337,.396,.613),.247,.0)
    if close:
        c.key=(.061,.144,.212)
        c.env=.027
        c.ambient=.061
        c.light=[(.0,.0,.0,.0,.0,.0,.0,.0)]*6
        c.rays=.0
