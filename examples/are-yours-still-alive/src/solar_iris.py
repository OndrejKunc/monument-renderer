"""Coronagraph, cold bearing, iris leaves and central optical receiver."""
from math import pi, tau
import numpy as np

from monument.geometry import Scene, ball, join
from monument.space import T, S, Z
from solar_hulls import (
    STEEL, SILVER, TITANIUM, POLISH, COPPER, GOLD, DARK, SHADOW, LUMEN, BLUE,
    GLOW, SPHERE, MIRROR, KEEL, slices, cylindrical, skin, wire, section, rim,
    cable, lattice, bays,
)

def feathers(s,n,tip,root,sweep,z,rise,breadth,phase,finish,hinge=0.,detail=False):
    """Sickle vanes. Fluted nickel collector on a separate hollow spar.

    All pieces on a given leaf turn on one outboard hinge at radius 'root'.
    A rib follows the leading edge and the near side carries a return flange.
    """
    t=np.linspace(0.,1.,46 if hinge and detail else 30)[:,None]
    pitch=tau/n
    pivots=slices(n,phase)@T(z=z)
    def add(shape,material):
        if hinge:
            material=(*material[:8],root,hinge,.0,.0)
        s.add(shape,pivots,material)
    def coords(u,w,lift=0.):
        q=tip+(root-tip)*u
        forward=1.-u
        bow=np.sin(np.pi*u)
        # Chamfer the tips. Leave narrow gaps near the hinge between leaves.
        extent=breadth*(.8+.2*np.sin(np.pi*u*.91)+.19*forward**4)
        width=(w-.5)*extent*pitch
        a=sweep*forward**1.67+width
        r=q+.21*bow*(w-.61)+.067*forward**8*(2.*w-1.)**2
        height=rise*bow+.089*np.sin(w*3.99)*bow+.29*q*width+.11*forward+lift
        return cylindrical(r,a,height)
    def line(w,lift,thick,paint):
        add(wire(coords(t,w,lift)[:,0,:],thick),paint)
    def sheet(left,right,lift,paint):
        if right-left>.5:
            w=np.array([.0,.021,.071,.29,.51,.73,.941,.982,1.])[None,:]
            v=w*(right-left)+left
            relief=lift+np.minimum(1.,np.minimum(w,1.-w)*37.)*.032
        else:
            v=np.array([[left,right]])
            relief=lift
        uv=np.stack(np.broadcast_arrays(t*(root-tip)*1.44,v*root*breadth*pitch),-1)
        add(skin(coords(t,v,relief),uv,.59+.41*np.sin(pi*v)**.44),paint)
    sheet(.0,1.,.0,finish)
    line(.017,.041,.018 if detail else .026,GOLD if hinge else SILVER)
    line(.968,.027,.039,DARK)
    sheet(.081,.123,.039,DARK)
    sheet(.133,.157,.041,POLISH if detail else COPPER)
    if not detail:
        return
    line(.979,.069,.009,SILVER)
    line(.105,.046,.004,GLOW)
    sheet(.737,.821,.037,TITANIUM)
    sheet(.826,.848,.041,GOLD)
    sheet(.882,.934,.038,SHADOW)
    line(.926,.061,.009,STEEL)
    # Array of staggered cooling veins and ceramic standoffs in the relief.
    centers=np.linspace(.067,.942,23)[:,None]
    for stride,left,right,turn,lift,finish in [
        (.003,.0,.323,.063,.047,TITANIUM),(.003,.71,.99,.063,.058,POLISH),
        (.0017,.702,.768,.061,.061,LUMEN)]:
        w=np.linspace(left,right,6)[None,:]
        u=centers+(w-left)*turn
        if finish==LUMEN:
            u=u[np.arange(len(u))%5!=4]
        a=coords(u,w,lift)
        b=coords(u+stride,w,lift+.009)
        p=np.stack([a,b],-2).reshape((-1,6,2,3))
        add(join(*(skin(row) for row in p)),finish)
    spine=coords(t,.921,.076)[:,0]
    rad=np.arctan2(spine[:,1],spine[:,0])
    right=cylindrical(.029+.043*t[:,0],rad+pi/2,.016)
    height=np.broadcast_to(np.array([.0,.0,.076]),right.shape)
    add(section(spine,right,height,KEEL),STEEL)
    line(.921,.154,.006,COPPER)
    if not hinge:
        return
    # The folded edges of each service channel stand proud of the foil.
    # A thin bus runs underneath, interrupted by nonuniform access ports.
    sheet(.307,.384,.048,DARK)
    sheet(.32,.357,.051,COPPER)
    line(.362,.056,.005,SILVER)
    line(.311,.058,.004,GOLD)
    line(.591,.049,.004,STEEL)
    line(.63,.051,.003,COPPER)
    line(.69,.049,.007,DARK)
    t0=np.linspace(.041,.933,41)
    end=.011+.017*np.sin(17.*t0)**2
    taps=[]
    for q,width in zip(t0,end):
        r=np.linspace(q,q+width,3)[:,None]
        taps.append(skin(coords(r,np.array([[.33,.348]]),.059)))
    add(join(*(p for i,p in enumerate(taps) if i%6)),POLISH)
    add(join(*taps[::6]),LUMEN)
    # A turned lip, heat-shielded tip and copper clamping plate.
    for q,width,paint in [(.016,.023,DARK),(.053,.006,GOLD),(.073,.017,STEEL)]:
        w=np.linspace(.04,.96,14)[None,:]
        u=np.array([[q],[q+width]])+.024*w
        add(skin(coords(u,w,.057)),paint)
    line(.864,.067,.007,TITANIUM)
    line(.885,.066,.004,GOLD)

def turret(s):
    """A smoked glass occluder with two independent focus sleeves."""
    with s.scope(lambda c:Z(.081*c.aux[2,0])@T(z=3.63)):
        s.add(ball(146,81),S(.633,.633,.449),SPHERE)
        rim(s,.637,.031,.243,.124,SHADOW)
        rim(s,.622,.123,.141,.064,TITANIUM,n=36,fraction=.9,taper=.32)
        rim(s,.616,.16,.031,.067,GOLD)
        cable(s,.604,.19,.004,GLOW)
        cable(s,.588,.196,.007,TITANIUM)
        cable(s,.574,.208,.002,STEEL)
        rim(s,.576,.214,.009,.021,COPPER,n=41,fraction=.63,taper=.47)
        rim(s,.571,.214,.013,.012,LUMEN,n=13,fraction=.19)
    with s.scope(lambda c:Z(-.13*c.aux[2,0])@T(z=3.65)):
        bays(s,28,.694,.0,.077,STEEL,burn=GLOW)
        lattice(s,93,.73,.053,.092,.057,.003,TITANIUM)
        rim(s,.677,.092,.017,.024,SILVER,n=39,fraction=.83,taper=.55)
        cable(s,.727,.018,.0027,LUMEN)
        cable(s,.764,-.017,.006,STEEL)

def coronagraph():
    s=Scene()
    # Broad turning foils behind an open, buttressed outer retaining wall.
    with s.scope(lambda c:Z(.019*c.aux[2,0])):
        feathers(s,36,2.41,7.37,-.69,-1.34,.83,.97,.18,TITANIUM)
        bays(s,42,6.17,-.41,.844,DARK,detail=True)
        rim(s,6.827,.0,.196,.281,STEEL,n=56,fraction=.839,taper=.67)
        lattice(s,131,5.81,.43,1.867,-1.06,.029,STEEL)
        cable(s,6.79,1.36,.061,GOLD)
        cable(s,6.87,1.4,.027,TITANIUM)
    with s.scope(lambda c:Z(-.031*c.aux[2,0]+.061*c.aux[2,1])):
        feathers(s,28,2.17,6.49,.77,.31,.89,.86,.271,SILVER,detail=True)
        bays(s,64,5.63,1.121,.576,STEEL,burn=BLUE)
        cable(s,5.841,1.5,.019,COPPER)
        lattice(s,173,5.59,1.8,.51,.46,.017,TITANIUM)
        rim(s,5.23,1.99,.23,.68,DARK,n=31,fraction=.99,taper=.3,tilt=1.04)
    # Each leaf rotates rigidly about its pivot in the vertex stage. The
    # undersides of adjacent layers have opposite handedness.
    with s.scope(lambda c:Z(-.24+.047*c.aux[2,0]-.171*c.aux[2,1])):
        feathers(s,29,.412,4.24,-.67,1.96,.29,1.11,.173,COPPER,.406)
        feathers(s,21,.496,4.11,1.023,2.59,.374,.974,.0,MIRROR,-.368,True)
        bays(s,42,4.13,2.57,.412,TITANIUM,.11,detail=True)
        lattice(s,111,3.61,3.21,.19,-.417,.014,STEEL)
        rim(s,3.79,3.341,.123,.357,DARK,n=42,fraction=.991,taper=.11,tilt=1.311)
        rim(s,3.84,3.41,.108,.13,SILVER,n=42,fraction=.824,taper=.6,tilt=1.41)
        rim(s,3.82,3.49,.051,.136,TITANIUM,n=42,fraction=.511,taper=.51)
        rim(s,3.836,3.513,.023,.021,COPPER,n=42,fraction=.381,taper=.11)
        cable(s,3.623,3.317,.034,GOLD)
        cable(s,3.567,3.311,.018,STEEL)
        cable(s,3.543,3.331,.004,LUMEN)
        cable(s,3.974,3.36,.017,TITANIUM)
    with s.scope(lambda c:Z(.21-.069*c.aux[2,0])):
        # Forward arches cast shadows across the counter-rotating vanes.
        feathers(s,18,4.09,6.17,-.481,2.82,.724,.49,.0,TITANIUM,detail=True)
        lattice(s,169,4.43,2.31,.861,-.76,.013,GOLD)
        rim(s,4.49,2.69,.176,.237,SILVER,n=36,fraction=.67,taper=.71)
        bays(s,36,5.943,2.59,.571,STEEL,.061,detail=True)
        rim(s,6.13,2.94,.131,.291,COPPER,n=54,fraction=.841,taper=.45)
    with s.scope(lambda c:Z(.13+.083*c.aux[2,0])):
        cable(s,6.847,.74,.014,STEEL)
        cable(s,6.964,.76,.007,BLUE)
        rim(s,7.21,.86,.093,.162,TITANIUM,n=89,fraction=.71,taper=.85)
        rim(s,7.26,.9,.029,.047,POLISH,n=89,fraction=.43,taper=.91)
    turret(s)
    return s
