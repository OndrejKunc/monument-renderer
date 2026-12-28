"""The cartographer's crimson mantle and its hammered clasp."""
from form import *

DAMASK=mat("741a19",.017,.533,0,.131,849)
VELVET=mat("240f10",.07,.464,0,.061,846)
THREAD=mat("d79946",.591,.332,0,.086,846)
PIN=mat("d89445",.774,.267,0,.073,421)
BRASS=mat("976132",.811,.326,0,.124,421)
LINEN=mat("efd5ac",.03,.616,0,.099,846)


def drape(a,u):
    # The weight of the brooch pulls the left shoulder down, while the
    # right edge curls under itself. Rows are measured from the neck.
    fall=.067*np.cos(a+.317)+.075*np.sin(3.*a-.537)
    side=np.cos(a)
    back=-np.sin(a)
    ripple=.027*np.sin(15.*a+5.23*u)+.016*np.sin(29.*a-9.17*u)
    roll=np.sin(tau*(1.931*u+.231*side+.131*back))
    pleat=.058*roll+.037*np.sin(23.61*u+3.611*side)+.023*np.cos(41.*u+12.87*a)
    cloth=(.034+.147*u)*np.cos(8.*a+.971*u+1.971*np.sin(3.21*a))*(.31+u*.58)
    r=.768+1.823*np.sin(1.521*u)**.815+ripple+.77*cloth+.69*pleat
    z=.846+1.114*np.sin(1.527*u)**.847+ripple+.81*cloth+.757*pleat
    y=2.418-1.531*u**1.397+fall*u+.083*np.sin(3.*a-.721)
    y+=.043*roll+.019*np.cos(27.*a+8.23*u)-.571*u*u*np.maximum(back,.0)**2
    return side*r,y,5.562+z*back+.181*u


def medallion(s):
    # A bronze collet, black enamel, a sixteen-point rose and four cut gems.
    enamel=mat("101c28",.539,.183,0,.0)
    s.cyl((.0,.0,-.013),.352,.13,BRASS,X(pi*.5),n=83)
    s.cyl((.0,.0,.059),.296,.04,enamel,X(pi*.5),n=83)
    for r,w in [(.343,.019),(.298,.011),(.267,.006)]:
        s.hoop((.0,.0,.071),r,w,PIN,X(pi*.5),n=91)
    for j in range(32):
        with s.scope(Z(j*tau/32)):
            s.add(ball(11,7),T(.0,.32,.068)@S(.012,.019,.013),PIN)
            if j%2==0:
                u=np.linspace(.0,1.,11)[:,None]
                y=(.191 if j%4 else .246)*u
                if j%8==0:
                    y=.288*u
                x=.076*(1.-u)**1.691
                for d in (-1,1):
                    s.add(surface(x*d*v([.0,1.]),y,.084+(.041-.027*u)*v([1.,.0])),I,
                          PIN if d==1 else BRASS)
    s.add(ball(31,13),T(z=.116)@S(.087,.087,.033),PIN)


def mantle(s):
    line=np.linspace(.0,tau,301,endpoint=False)[None,:]
    ring=np.linspace(.0,tau,338)[:,None]
    u=np.linspace(.0,1.,119)[:,None]
    x,y,z=drape(line,u)
    s.add(surface(x,y,z,closed=True,flip=True),I,DAMASK)
    # Piping follows the actual sculpted hem. The trim below the outer
    # border reveals the dark silk lining when seen from the reading chair.
    def piping(f,r,col,offset=.0):
        xyz=np.stack(drape(ring,f),axis=-1).reshape(-1,3)
        xyz[:,1]+=offset
        s.pipe(xyz,r,col,9)
    piping(.991,.039,VELVET)
    piping(.969,.013,THREAD,.011)
    piping(.787,.009,THREAD,.011)
    piping(.743,.011,VELVET,.008)
    piping(.109,.033,VELVET)
    piping(.096,.012,THREAD,.008)
    piping(.062,.017,THREAD,.004)
    # Narrow pleats rise behind the coat and disappear into the linen shirt.
    n=np.cos(43.*line+.371)
    border=(.832-.041*u+.022*n)
    s.add(surface(border*np.cos(line),
                  2.071+.413*u+.071*np.sin(line-.927)+.011*n,
                  5.493-.903*border*np.sin(line),closed=True),I,LINEN)
    base=v(drape(3.687,.631))
    with s.scope(T(base)@Y(-1.073)@X(-.713)@Z(.079)@T(z=.066)):
        medallion(s)
