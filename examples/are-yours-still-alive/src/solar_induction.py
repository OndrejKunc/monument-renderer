"""Nested magnetic horns of the replacement star.

The turbine vanes are swept over a curved manifold. A gap between the
rotors lets the camera look through the cooler as the charge passes from
the outer receiver to the inner contact shoe.
"""
from math import pi,tau
import numpy as np
from monument.space import T,Z,smooth
from monument.geometry import join,mat
from solar_hulls import (GLOW,COPPER,SHADOW,DARK,STEEL,GOLD,POLISH,TITANIUM,
                         SILVER,KEEL,FIN,BLUE,slices,lattice,cable,section,rim,
                         cylindrical,wire)

def ion(color,power,delay):
    return (*mat(color,0,.2,power,0,203)[:10],delay,0.)

INLET=ion('ffbb73',5.13,.061)
EXCITED=ion('ffd8a1',4.17,.449)
DISCHARGE=ion('fff5df',7.31,.793)
DECK=ion('80c5ff',4.91,1.04)

def trumpet(s):
    # Outer pressure bearing. Fine mesh and the bell below revolve in
    # opposite directions. The fit is checked against the outer hoop.
    with s.scope(lambda c:Z(.43*c.aux[2,0]+.734*smooth(1.37,3.54,c.aux[2,0]))):
        for h,r,w,depth,b in ((2.311,.385,.079,.047,SHADOW),
                              (2.349,.391,.021,.023,INLET),
                              (2.371,.406,.047,.021,COPPER),
                              (2.411,.434,.071,.061,TITANIUM),
                              (2.457,.473,.071,.057,SHADOW),
                              (2.489,.489,.033,.031,SILVER)):
            rim(s,r,h,w,depth,b)
        rim(s,.448,2.426,.043,.033,SILVER,n=23,fraction=.761,taper=.61,tilt=.671)
        rim(s,.456,2.43,.017,.024,INLET,n=23,fraction=.43,taper=.41)
        lattice(s,69,.399,2.417,.141,-.087,.0063,GOLD)
        rim(s,.39,2.409,.159,.033,POLISH,n=69,fraction=.819,taper=.61,tilt=.61)
        rim(s,.341,2.366,.091,.022,INLET,n=69,fraction=.37,taper=.41,tilt=.44)
        cable(s,.48,2.5,.008,INLET)
    # Segmented throat, from the gathering annulus to the plasma.
    with s.scope(lambda c:Z(-.181*c.aux[2,0]-.247*smooth(1.86,3.41,c.aux[2,0]))):
        u=np.linspace(0,1,16)
        a=.37*u+.179*np.sin(pi*u)
        r=.429-.239*u+.226*np.sin(pi*u)
        z=2.313-.947*u
        p=cylindrical(r,a,z)
        up=cylindrical(.017+.029*np.sin(pi*u),a,.013-.021*u)
        width=cylindrical(r*(.109-.041*u**4),a+pi*.5,.014)
        b=slices(24)
        s.add(section(p,width,up,KEEL),b,TITANIUM)
        s.add(wire(p+up,.011),b,COPPER)
        s.add(wire(p-up,.011),b,EXCITED)
        s.add(wire(p+up*.9+width*.73,.006),b,SILVER)
        for j in (.07,.131,.217,.34,.51,.73,.77,.81,.938,1.):
            rr=.429-.239*j+.226*np.sin(pi*j)
            zz=2.313-.947*j
            cable(s,rr-.049,zz,.01,SILVER if j<=.93 else DISCHARGE)
        rim(s,.196,1.381,.031,.071,STEEL,n=29,fraction=.926,taper=.3)
        rim(s,.231,1.387,.011,.029,DISCHARGE,n=29,fraction=.63,taper=.3)

def heat_exchangers(s):
    # Three rows of fluted radiators. Recess each chevron under the cap
    # rail and place smaller inspection lights at alternate intersections.
    with s.scope(lambda c:Z(.11-.089*c.aux[2,0]+.487*smooth(1.563,3.491,c.aux[2,0]))):
        n=26
        positions=slices(n)
        u=np.linspace(0,1,19)
        v=np.sin(pi*u)
        r=.857+.437*u+.343*v
        a=.267*u-.111*v
        z=2.219-1.071*u
        p=cylindrical(r,a,z)
        up=cylindrical(.043+.041*v,a,.057-.061*u)
        side=cylindrical(.071+.061*v,a+pi*.5,.031*v)
        s.add(section(p,side,up,KEEL),positions,SHADOW)
        s.add(section(p+.717*up,.681*side,.617*up,FIN),positions,TITANIUM)
        s.add(wire(p+1.417*up,.0131),positions,POLISH)
        s.add(wire(p+.93*up+.679*side,.007),positions,EXCITED)
        s.add(wire(p+1.373*up-.531*side,.0091),positions,GOLD)
        blades=[]
        for j in range(2,17):
            t=np.linspace(-.793,.539,6)[:,None]
            q=p[j]+t*side[j]+up[j]*(1.353+.36*np.cos(pi*t))
            blades.append(wire(q,.008,4))
        s.add(join(*blades),positions,COPPER)
        rim(s,1.36,1.122,.077,.11,STEEL,n=52,fraction=.87,taper=.61,tilt=.61)
        rim(s,1.387,1.094,.023,.047,SILVER,n=52,fraction=.781,taper=.41)
        rim(s,1.401,1.091,.011,.023,DISCHARGE,n=52,fraction=.39,taper=.471)
        cable(s,1.34,1.113,.011,GOLD)
        cable(s,1.279,1.164,.013,DISCHARGE)
        lattice(s,104,.924,2.117,.171,.221,.008,TITANIUM)
        rim(s,.921,2.222,.143,.151,DARK,n=26,fraction=.937,taper=.371,tilt=.873)
        rim(s,.887,2.292,.04,.113,SILVER,n=26,fraction=.781,taper=.37)
        rim(s,.834,2.317,.026,.067,EXCITED,n=26,fraction=.641,taper=.41)
        cable(s,.994,2.21,.021,COPPER)
        cable(s,1.016,2.171,.011,POLISH)

def stator(s):
    # Long meridian rails and a finer, counter-rotating bank of collectors.
    with s.scope(lambda c:Z(-.083*c.aux[2,0]-.317*smooth(1.147,3.77,c.aux[2,0]))):
        rim(s,2.473,0.,.397,.103,DARK,n=67,fraction=.967,taper=.69)
        for k in (-1,1):
            rim(s,2.483,k*.166,.127,.099,STEEL,n=67,fraction=.887,taper=.513,tilt=k*.44)
            rim(s,2.516,k*.214,.064,.043,SILVER,n=67,fraction=.881,taper=.321)
            rim(s,2.539,k*.211,.013,.017,DECK,n=67,fraction=.431,taper=.423)
            lattice(s,201,2.424,k*.193,.213,-.114*k,.007,TITANIUM)
            cable(s,2.493,k*.299,.013,GOLD)
            cable(s,2.496,k*.337,.009,STEEL)
        rim(s,2.533,0.,.046,.023,EXCITED,n=67,fraction=.627,taper=.481)
    with s.scope(lambda c:Z(.041*c.aux[2,0]+.14*smooth(1.73,3.41,c.aux[2,0]))):
        u=np.linspace(-.5,.5,19)
        n=17
        places=slices(n)
        arc=tau*u/n
        power=np.cos(pi*(u-.119))**2
        p=cylindrical(2.831+.043*power,arc,.051*u)
        up=cylindrical(.031+.061*power,arc,.0)
        right=cylindrical(.0,arc,.093+.137*power)
        s.add(section(p,right,up,KEEL),places,TITANIUM)
        s.add(section(p+up*.78,right*.87,up*.511,FIN),places,SHADOW)
        s.add(wire(p+up*1.336,.013),places,SILVER)
        for k in (-1,1):
            s.add(wire(p+up*.97+k*right*.691,.007),places,DECK if k>0 else COPPER)
            s.add(wire(p+up*.569+k*right*.899,.011),places,POLISH)
            lattice(s,124,2.786,k*.124,.241,-k*.071,.011,COPPER)
        rim(s,2.861,.0,.173,.129,STEEL,n=93,fraction=.815,taper=.461)
        cable(s,2.961,0.,.016,SILVER)
        cable(s,2.978,.011,.007,DECK)
        rim(s,3.037,.006,.173,.089,TITANIUM,n=54,fraction=.937,taper=.467)
        rim(s,3.097,.017,.041,.039,COPPER,n=54,fraction=.719,taper=.737)
        lattice(s,127,3.019,.011,.277,.157,.007,STEEL)
        lattice(s,127,3.123,.013,.147,.093,.003,GOLD)
        cable(s,3.117,-.061,.014,TITANIUM)
        cable(s,3.127,.093,.008,POLISH)
        for k in (-1,1):
            t=np.linspace(.0,1.,19)
            bow=np.sin(pi*t)
            phase=1.617*t-.113
            s.add(wire(cylindrical(3.03+.086*bow,phase,k*(.074+.341*bow)),.019),slices(4),STEEL)
            s.add(wire(cylindrical(3.03+.097*bow,phase,k*(.071+.363*bow)),.006),slices(4),GOLD)
            s.add(wire(cylindrical(3.03+.104*bow,phase,k*(.083+.382*bow)),.005),slices(4),SILVER)
