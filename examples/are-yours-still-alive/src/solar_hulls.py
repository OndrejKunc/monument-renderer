"""Swept sections and repeating bays shared by the four solar sets.

Local +Z points along a rotor's axle. UVs follow the curved hull in material
coordinates, so machining marks and service lights travel with the metal.
"""
from functools import lru_cache
from math import cos, sin, tau

import numpy as np
from monument.geometry import Shape, gridcols, mat, ribbon, surface
from monument.space import I, T, Z, bar, unit, v

SILVER = mat('d5d9d9', .93, .26, 0, .13, 201)
STEEL = mat('929ba6', .91, .32, 0, .26, 201)
TITANIUM = mat('616971', .86, .38, 0, .34, 201)
POLISH = mat('fff7e2', .99, .151, 0, .09, 201)
COPPER = mat('af6634', .87, .28, 0, .19, 202)
GOLD = mat('ecc78c', .86, .253, 0, .24, 202)
DARK = mat('2e3945', .77, .39, 0, .29, 205)
SHADOW = mat('11171c', .71, .43, 0, .32, 205)
LUMEN = mat('ffd9ac', 0, .2, 4.1, 0, 203)
BLUE = mat('b7edff', 0, .2, 3.9, 0, 203)
GLOW = mat('ff8939', 0, .2, 6.7, 0, 203)
SPHERE = mat('192537', .91, .27, 0, .19, 204)
MIRROR = mat('e0e6ea', .97, .175, 0, .07, 206)
FOIL = mat('adafb5', .96, .215, 0, .13, 206)
ARC = mat('ffd683', 0, .2, 6.5, 0, 207)

def slices(n, phase=0.):
    return np.stack([Z(float(a)) for a in phase+np.arange(n)*tau/n])

def cylindrical(r, a, z):
    return np.stack(np.broadcast_arrays(r*np.cos(a),r*np.sin(a),z),axis=-1)

def skin(p, uv=None, ao=1.):
    q=surface(*np.moveaxis(p,-1,0),uv=uv)
    q.data[:,8]=np.broadcast_to(ao,p.shape[:2]).ravel()
    return q

def wire(p, r, sides=5):
    return ribbon(p, r, sides)

def section(p, right, up, profile):
    """Sweep a polygon, splitting the normals at each chine.

    The first coordinate of each profile point scales the cross-hull vector.
    The second controls relief from the deck. End caps use the same material.
    """
    pts=v(p)[:,None,:]+right[:,None,:]*v(profile)[None,:,0:1]+up[:,None,:]*v(profile)[None,:,1:]
    rail=np.linalg.norm(np.diff(pts,axis=0),axis=-1)
    crossed=np.linalg.norm(np.diff(pts,axis=1,append=pts[:,0:1]),axis=-1)
    u=np.r_[0,np.cumsum(rail.mean(axis=1))]
    w=np.r_[0,np.cumsum(crossed.mean(axis=0))]
    count=len(profile)
    ids=np.column_stack([np.arange(count),(np.arange(count)+1)%count]).ravel()
    cross=np.repeat(w,2)[1:-1]
    uv=np.stack(np.meshgrid(cross,u),axis=-1)[...,::-1]
    # Duplicate the corners to retain the sharp facets between bevels.
    a=pts[:,ids]
    h,m=a.shape[:2]
    faces=gridcols(m,h).reshape(h-1,m-1,2,3)[:,::2].reshape(-1,3)
    tangent=np.gradient(a,axis=0)
    width=np.repeat(a[:,1::2]-a[:,::2],2,axis=1)
    normal=unit(np.cross(width,tangent))
    ends=pts[[0,-1]]
    centre=ends.mean(axis=1)
    fan=np.arange(count)
    caps=np.stack([fan,(fan+1)%count,fan*0+count],axis=-1)
    head=np.concatenate([ends,centre[:,None,:]],axis=1)
    head_n=np.broadcast_to(unit(tangent[[0,-1],:1]),head.shape)
    plane=v([*profile,[0.,0.]])*.13
    return Shape(np.vstack([a.reshape(-1,3),head.reshape(-1,3)]),
                 np.vstack([faces,caps+h*m,caps+h*m+count+1]),
                 np.vstack([normal.reshape(-1,3),head_n.reshape(-1,3)]),
                 np.vstack([uv.reshape(-1,2),plane,plane]))

# A truncated keel, two return bevels and a long shallow deck.
KEEL=((-1,-.28),(-.58,-1),(.67,-1),(1,-.46),(1,.26),(.74,.87),(-.53,1),(-1,.34))
FIN=((-1,-.26),(-.24,-1),(1,-.55),(.78,.74),(-.57,1))

@lru_cache(None)
def collar(radius, z, width, thick, span, divisions, taper, rake, tilt, keel):
    t=np.linspace(-.5,.5,divisions+1)
    a=t*span
    extent=np.minimum(1.,np.maximum(.0,1.-(2.*abs(t))**4)*1.59)
    edge=1.-taper*(1.-extent)
    half=width*.5*edge
    depth=thick*.5*(.31+.69*edge)
    r=radius+rake*extent
    p=cylindrical(r,a,z)
    right=cylindrical(half*sin(tilt),a,half*cos(tilt))
    up=cylindrical(depth*cos(tilt),a,-depth*sin(tilt))
    return section(p,right,up,keel)

def rim(s, r, z, width, thick, metal, *, n=1, frame=None, phase=0., fraction=1.,
        taper=0., rake=0., tilt=0., detail=None, keel=FIN):
    if frame is None:
        frame=slices(n,phase)
    count=detail or max(4, round(260*fraction/n), 6 if taper or rake else 0)
    shell=collar(r,z,width,thick,fraction*tau/n,count,taper,rake,tilt,keel)
    s.add(shell,frame,metal)

def cable(s, r, z, width, metal, count=297):
    # A continuous rail avoids thousands of sub-pixel fittings in the distance.
    a=np.linspace(0,tau,count+1)
    s.add(wire(cylindrical(r,a,z),width),I,metal)

@lru_cache(None)
def strut():
    p=np.array([0,1.])[:,None]
    t=np.linspace(0,tau,6)[None,:]
    return surface(np.sin(t),p-.5,np.cos(t))

def lattice(s, n, r, z, h, depth, width, metal, angle=0., sweep=.45):
    # Two families of diagonal compression members. Near and far chord
    # radii differ, giving the beams depth when seen edge-on.
    frame=slices(n,angle)
    start=(r,-.0,z-h*.5)
    for k in (-1,1):
        a=k*tau/n*sweep
        finish=((r-depth)*cos(a),(r-depth)*sin(a),z+h*.5)
        s.add(strut(),frame@bar(start,finish,width),metal)

def bays(s, n, r, z, h, metal=STEEL, phase=0., burn=LUMEN, detail=False):
    """Annular thrust bearing. Sleeves, angled pressure housings and open truss."""
    xx=slices(n,phase)
    pitch=tau/n
    def shell(pos, level, width, depth, finish, extent=1., taper=.0, camber=.0,
              offset=0., each=1, tilt=.0):
        rim(s,r+h*pos,z+h*level,h*width,h*depth,finish,n=n,frame=xx[::each]@Z(pitch*offset),
            fraction=extent,taper=taper,rake=camber*h,tilt=tilt,keel=KEEL if detail else FIN)
    shell(-.19,.02,.72,.24,DARK,.996)
    shell(.03,.07,.87,.45,metal,.886,.71,.18)
    shell(.21,.21,.33,.32,TITANIUM,.64,.76,.14,-.051)
    shell(.31,.18,.081,.11,GOLD,.54,.67,.2,-.067)
    shell(.33,-.177,.013,.024,burn,.41,.13,.166,.06,2)
    shell(.31,-.317,.11,.165,SILVER,.461,.71,.119,.034)
    cable(s,r+h*.073,z+h*.552,.037*h,STEEL)
    cable(s,r-h*.14,z-h*.543,.053*h,SILVER)
    lattice(s,n*3,r-.12*h,z,h*1.11,-.2*h,.021*h,COPPER,phase)
    if detail:
        lattice(s,n*4,r+.071*h,z,h, .41*h,.016*h,SILVER,phase)
        shell(.17,.61,.12,.19,DARK,.98,.12,.03)
        shell(.24,.687,.025,.06,POLISH,.83,.62,.03)
        shell(.11,-.66,.111,.117,SILVER,.92,.4,.037)
        shell(.121,-.72,.017,.041,burn,.281,.11,.097,-.26,3)
        shell(.219,-.1,.017,.217,SILVER,.17,.81,.19,-.29)
        shell(.04,.04,.47,.23,COPPER,.19,.83,.06,-.47,3)
        shell(.1,.0,.12,.31,SILVER,.12,.7,.073,-.47,3)
        shell(.151,.0,.041,.271,burn,.04,.0,.15,-.47,3)
