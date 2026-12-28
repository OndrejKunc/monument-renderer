"""Optical distribution, strain relief and coolant returns on the two runs."""
from math import sin,cos,pi,tau
import numpy as np
from monument.space import I,T,S,X,Y,Z,v
from monument.geometry import ribbon,lathe,mat,cube,drum,rim,join

FERRULE=mat('938775',.874,.247,0.,.177,1481)
JACKET=mat('1e2931',.213,.393,0.,.241,1481)
TUBE=mat('876449',.671,.311,0.,.421,1481)
TRACER=mat('265771',.189,.343,.0,.061,1482)
LIGHT=mat('739eb1',.341,.273,.0,.07,1483)
SHROUD=mat('334756',.61,.297,0.,.247,1481)

def patch(s):
    # The signal is carried by a fan of fibres between two physical
    # ferrules on adjoining units. A shallow service loop is left below
    # each outlet. The boots and their crimps are tapered revolutions.
    ends=[]
    runs=[]
    dials=[]
    clamps=[]
    caps=[]
    for side in (-1,1):
        for i in range(21):
            z=4.-i*1.14
            m=T(2.18*side,.0,z)@Y(-pi*.5*side)
            for k in (-1,1):
                for j in range(7):
                    y=.52+j*.499
                    if j%2==0:
                        rings=m@T(.365*k,y-.089,.226)
                        clamps.append(rings)
                        dials.append(m@T(.239*k,y+.063,.187)@X(pi*.5))
                    for f in (-1,1):
                        caps.append(m@T(.409*k,y+f*.171,.197)@X(pi*.5))
            for j in [0,2,4,5]:
                if (i+j*3+side)%5==0:continue
                k=1 if (i+side+j//2)%2==0 else -1
                y=.481+.499*j
                runs.append(m@T(.0,y,.226)@S(k,1.,1.))
                for u in (-1.,1.):
                    ends.append(m@T(k*.291,y+.239+.19*u,.178)@X(pi*.5))
    s.add(drum(11),v(caps)@S(.0129,.009,.0129),FERRULE)
    s.add(drum(6),v(caps)@T(y=.0049)@S(.006,.002,.006),JACKET)
    s.add(lathe([(.0,-.013),(.072,-.013),(.073,.004),(.066,.016),
                 (.057,.016),(.053,.01),(.048,.011),(.047,.021),(.0,.021)],35),
          v(dials),SHROUD)
    s.add(rim(.063,33,5),v(dials)@T(y=.021)@S(.046),FERRULE)
    s.add(drum(27),v(dials)@T(y=.022)@S(.031,.004,.031),JACKET)
    marks=join(*[cube(0).place(Y(tau*j/17)@T(.036,.024,0.)@S(.007,.0019,.0021)) for j in range(17)])
    s.add(marks,v(dials),LIGHT)
    s.add(cube(.039),v(clamps)@S(.083,.039,.083),SHROUD)
    for k in (-1.,1.):
        s.add(drum(6),v(clamps)@T(.026*k,0.,.047)@X(pi*.5)@S(.007,.014,.007),FERRULE)
    sockets=v(ends)
    s.add(lathe([(.061,-.017),(.063,.006),(.057,.019),(.043,.027),(.046,.044),
                  (.037,.056),(.029,.069),(.0,.069)],21,7,.051),sockets,FERRULE)
    s.add(lathe([(.033,.061),(.035,.076),(.026,.119),(.019,.121),(.0,.121)],21),
          sockets,JACKET)
    for h in (.071,.081,.091,.101):
        s.add(rim(.077,19,6),sockets@T(y=h)@S(.035-(h-.071)*.104),TUBE if h==.071 else JACKET)
    t=np.linspace(.0,1.,51)
    samples=v(runs)
    for i in range(7):
        a=tau*i/7.
        b=a+3.717*t
        envelope=np.sin(pi*t)**1.511
        slack=.133+.0117*i
        points=np.column_stack([.291-(.161+.009*i)*envelope+.017*np.cos(b),
                    .049+.38*(.5-.5*np.cos(pi*t))-.181*envelope+.009*np.sin(b),
                    .064+slack*np.sin(pi*t)+.014*np.cos(b)*envelope])
        s.add(ribbon(points,.0059,8),samples,TRACER if i in (0,4) else JACKET,
              extra=(i,.0,.0,.0))
    # A machined saddle keeps the pair of return pipes together. Curved
    # collars run around both tubes, and two recessed nuts lock the band.
    rows=v([T(e*(1.71-.066),y-.033,4.-j*1.14+.43) for e in (-1.,1.) for j in range(21) for y in (.16,3.951)])
    s.add(cube(.093),rows@S(.277,.037,.057),SHROUD)
    for e in (-1.,1.):
        s.add(drum(9),rows@T(.113*e,.024,.0)@S(.013,.031,.013),FERRULE)
    for j in range(3):
        q=rows@T(.066*(j-1),.033*(j-1),.0)@X(pi*.5)
        s.add(drum(17),q@S(.041,.067,.041),SHROUD)
        for k in (-1.,1.):s.add(rim(.083,17,5),q@T(y=.031*k)@S(.041),TUBE)
