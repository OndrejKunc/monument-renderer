"""Solar sets. Lengths are in units of half the reference star's radius.

Uniform layout
  aux[0]       primary position and radius
  aux[1]       primary and secondary luminosity and colour temperature
  aux[2]       time, iris position, actuator power and running lights
  aux[3]       secondary position and radius
  aux[4].x     displacement of the sail in the ambient gas
"""
from math import exp, pi, sin, cos, sqrt
from monument.space import Frame as Camera, Z, smooth, v

from solar_iris import coronagraph
from solar_orbits import EQUATOR, NURSERY, ember, furnace, heliostat

SHUTTER={'silver':.47,'spine':.51,'close':.53,'moving':.51,'collapse':.46,'kindle':.46}

def solar(c,radius=1.971,energy=1.,temp=.047):
    c.sun=(-.561,.417,.541)
    c.sky=(.00039,.00091,.0023)
    c.horizon=(.013,.023,.047)
    c.fog=(.007,.019,.037)
    c.density=.0017
    c.stars=.517
    c.bloom=.91
    c.contrast=1.061
    c.lens_grade=.171
    c.vignette=.903
    c.grit=.631
    c.penumbra=.027
    c.shadow=(0,0,1.41,7.61)
    c.aux[0]=[0.,0.,0.,radius]
    c.aux[1]=[energy,temp,.0,.0]
    c.aux[2]=[c.local,1.,0.,1.]
    c.type=101.

def silver(c):
    u=c.u
    k=smooth(.013,.473,u)
    breath=smooth(.09,.81,u)
    solar(c,1.973,.063+k*(.916+.071*c.pulse),.041)
    c.aux[2]=[c.local,.02+.84*k+.16*breath,0,.49+.51*k]
    c.camera((-2.471*(1.-u)**2,.464*(1.-u),10.41+10.71*(1.-(1.-u)**1.85)),
             (-.164*(1.-u),-.04-.261*u,2.973),41.14-5.31*u+24*c.tall,
             -7.41*(1.-u),near=.27,far=81.)
    c.bloom=.86
    c.exposure=.57+.474*smooth(.031,.59,u)

def last(c):
    u=c.u
    solar(c,1.99,1.41-.62*smooth(.0,.91,u),.13)
    c.aux[2]=[5.+c.local*.73,1.,0.,1.-.91*smooth(.13,.93,u)]
    c.camera((11.3-7.31*u,2.11-2.31*u,15.61-5.1*u),(-1.13+1.67*u,.41,1.346),
             33.61-4.13*u+16*c.tall,13.4-9.71*u,near=.16,far=144.)
    c.vignette=1.19
    c.exposure=1.071-.18*u

def question(c):
    u=c.u
    k=.07+.93*smooth(.14,.91,u)
    solar(c,1.874,1.28-.94*k,.06)
    c.aux[2]=[8.+.41*c.local,1.-.953*k,0.,.67-.51*k]
    c.camera((.33*(1.-u),.0,12.81-4.61*u),(.0,.0,1.37),
             33.6-2.71*u+13*c.tall,0.,near=.17,far=67.)
    c.bloom=.731
    c.vignette=1.31

def eclipse(c):
    u=c.u
    solar(c,2.117,.81,.047)
    c.camera((1.461-1.83*u,.147+3.921*u,7.293),(.527+.494*u,-.17+.627*u,-.091),
             32.14+16*c.tall,-9.+9.*u,near=.047,far=64.)
    c.aux[2,0]=1.7+c.local
    c.exposure=.721

def close(c):
    u=c.u
    solar(c,2.041,1.134,.211)
    c.aux[2,0]=3.1+c.local
    basis=(EQUATOR@Z(2.07+.737*u))[:3,:3]
    c.camera(basis@v([5.431+.961*u,-.46,.687+.761*u]),
             basis@v([2.391-.641*u,2.97-.471*u,.127-.09*u]),
             55.17-6.31*u+17*c.tall,4.31-5.31*u,aperture=.004,focus=1.+1.67*u,
             near=.038,far=77.)
    c.exposure=1.041

def swarm(c):
    u=c.u
    k=.317*u+.683*(1.-(1.-u)**1.747)
    solar(c,2.014,1.237,.116)
    c.aux[2,0]=5.29+c.local
    r=7.81+11.49*k
    a=-.441+.911*u
    c.camera((r*sin(a),2.741-5.31*u,r*cos(a)),(.127-.241*u,-.093-.151*u,0.),
             51.17-11.13*u+22*c.tall,-15.1+23.71*k,near=.181,far=170.)
    c.bloom=.96

def sail(c):
    # The near edge of the mirror wipes the field, revealing the live disc.
    # One trajectory continues through the cut into the receding wide view.
    t=c.t-3029/60.
    u=t/(301/60.)
    wake=smooth(.076,.631,u)
    solar(c,2.067,1.103,.137)
    c.type=102.
    c.aux[2]=[t,1.,wake,1.]
    c.aux[4,0]=t*5.17
    side=(.091 if c.tall else .17)*sin(2.1*pi*u)*(1.-u)
    c.camera((1.981-9.21*u,.346+4.71*sin(4.217*u),5.139+1.961*u+23.17*u*u),
             (0.,0.,0.),61.13-23.11*smooth(.0,.691,u)+(13.+5.*u)*c.tall,
             21.3-44.11*smooth(.0,.941,u),near=.048+.111*u,far=136.,
             shift=(side-.133*sin(pi*u),.031+.049*u))
    c.shadow=(3.81,0,.71,5.631)
    c.exposure=1.03

spine=moving=sail

def relic(c):
    u=c.u
    solar(c,1.833,1.171,.417)
    c.aux[2,0]=17.8+c.local*.81
    c.camera((-6.831-14.813*u,1.171+7.23*u,4.891-9.11*u),(.37*u,.119,.411),
             51.11-16.3*u+20*c.tall,33.4-24.*u,near=.103,far=191.)
    c.exposure=.889
    c.bloom=.817

def binary(c):
    # A single orbit. The first photosphere keeps its scale throughout
    # the exposure. Flowing gas reveals the machine before it lights up.
    t=c.t-4270/60.
    u=t/(280/60.)
    release=smooth(.178,1.94,t)
    shock=exp(-((t-.72)/.238)**2)
    power=.007+(1.-release)**1.11*(.872+.616*shock)
    seed=smooth(2.567,3.719,t)
    ignition=exp(-((t-3.42)/.141)**2)
    squeeze=smooth(1.71,2.978,t)*(1.-smooth(3.233,4.163,t))
    solar(c,1.913,power,.061)
    c.type=103.
    c.aux[0,0]=-3.281
    c.aux[1,2:]=[.001+.843*seed*seed+2.071*ignition,.079+.91*smooth(3.09,3.871,t)]
    c.aux[2]=[t,0.,squeeze,.13+.87*smooth(1.18,2.569,t)]
    c.aux[3]=[*NURSERY,.149+.177*smooth(1.98,2.94,t)+.921*smooth(2.939,3.683,t)+.119*ignition]
    c.aux[4]=[shock,seed,ignition,release]
    arc=smooth(.07,3.877,t)
    move=smooth(.04,1.741,t)
    push=smooth(2.531,4.99,t)
    # Begin close enough to resolve the gas at the limb. Turn, carry
    # the eye along the luminous stream and bank over the polar pump.
    eye=(-1.541+5.734*u+2.661*push,-1.387+3.46*u+.573*sin(1.3*t)-1.317*push,8.796+6.674*move-5.111*push)
    aim=(-3.098+2.193*move+3.03*smooth(1.116,3.707,t)+.411*push,-.373+.114*sin(t)+.244*push,.1)
    angle=30.931+1.997*move+5.139*push
    roll=-13.21+23.47*arc-14.91*push
    if c.tall:
        angle+=12.+22.*sin(pi*arc)
        roll-=59.-22.*push
    c.camera(eye,aim,angle,roll,near=.24,far=104.)
    c.shadow=(*NURSERY,4.117)
    c.sun=(-.781,.214,.491)
    c.penumbra=.019
    c.exposure=1.061+.157*release-.297*seed-.263*ignition
    c.bloom=.913+.121*seed
    c.stars=.227+.157*release-.189*seed

collapse=kindle=binary

BUILD={'silver':coronagraph,'last':coronagraph,'question':coronagraph,
       'eclipse':heliostat,'close':heliostat,'swarm':heliostat,'relic':heliostat,
       'spine':furnace,'moving':furnace,'collapse':ember,'kindle':ember}
