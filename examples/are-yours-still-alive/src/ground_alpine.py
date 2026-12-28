"""A rocky lakeshore and a glaciated catchment built from elevation data.

The reflected range is a second view of the same mesh below the water
level. Perspective, the overlap of the ridges and their reflection change
with the camera's position. Near trees use physical crowns and boughs.
"""
from functools import lru_cache
import numpy as np
import cv2
from alps_land import normal_map, horizon, relief_noise, grad
from alps_pines import spruce, sedge
from form import ASSETS, Shape, surface, v, mat, I, T, S, X, Y, Z, ball, unit, series

SUN=(-.737,.36,.571)
ROCK=mat('8f9296',.018,.91,0.,.26,324)
PINES=mat('193332',0.,.93,0.,.27,325)
SLATE=mat('4b4b4a',.017,.637,0.,.17,326)
HEATH=mat('544534',.0,.76,0.,.17,327)
REED=mat('696240',0.,.887,0.,.27,328)
WATER=-.296
MIRROR=T(y=2.*WATER)@S(1.,-1.,1.)

def slab(x,z,h,u,b):
    return surface(x[None,:],h,z[:,None],normal_map(h,z,x),
                   uv=np.stack([u,b],axis=2),flip=True)

@lru_cache(2)
def peaks(ancient=True):
    # Offset the centre of the massif from the brightest knot of the
    # Milky Way. Keep the hanging valley between two separate shoulders.
    with np.load(ASSETS/'montblanc.npz') as data:
        heights=data['h'].astype('f')
        centre=data['center']
    x=np.linspace(-857.,819.,1747,dtype='f')
    z=np.linspace(-1098.,-133.,759,dtype='f')
    a,b=np.meshgrid(x,z)
    if ancient:
        px=centre[0]+101.+a*.811-.377*(b+557.)
        pz=centre[1]+.377*a+.811*(b+557.)
    else:
        px=centre[0]-37.-a*.746-.437*(b+618.)
        pz=centre[1]+.437*a-.746*(b+618.)
    dem=cv2.remap(heights,v(px),v(pz),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    rock=relief_noise(3981,a+b*.71,b-a*.71)
    w=rock(13.71,.873)
    ridges=relief_noise(1561,a+.64*w,b+.27*w)
    broken=1.13-abs(ridges(3.43,1.21,.41))-.43*abs(rock(1.71,1.71,17.1))
    horns=np.maximum(0.,dem-(1480. if ancient else 1830.))
    h=(.0447 if ancient else .0573)*horns+grad(1500.,3160.,dem)*(1.61*w+1.23*broken)
    # Submerged foothills turn into a bench at the water's edge.
    h*=grad(-143.,-446.,b)
    h=np.maximum(WATER,h-1.73)
    sun=SUN if ancient else (-.769,.193,-.643)
    visibility=horizon(x,z,h,sun,1.17,439.,41,.014)
    facets=h-cv2.GaussianBlur(h,(31,31),4.77)
    exposure=np.clip(.5+.096*facets,0.,1.)
    mesh=slab(x,z,h,visibility,exposure)
    mesh.indices=mesh.indices[np.max(mesh.data[mesh.indices,1],axis=1)>WATER+.001]
    return mesh

def forest(s,rng):
    # First silhouette and two more folds of the shoreline recede into mist.
    xs=np.linspace(-384.,384.,832,dtype='f')
    zs=np.linspace(-329.,-32.,177,dtype='f')
    x,z=np.meshgrid(xs,zs)
    f=relief_noise(197,x,z)
    bend=27.*np.sin(.017*x)+19.*np.cos(.045*x+.4)
    profile=1.6+f(16.)*.31+f(5.71,.73)*.143
    h=-11.47+np.zeros_like(x)
    for k in range(3):
        curve=89.+k*81.+bend*np.cos(k*2.13)+14.*np.sin(x*.027+k)
        height=6.47+k*6.+4.7*np.sin(.043*x+k*3.1)
        h+=profile*height*np.exp(-((z+curve)/(27.+11*k))**2)
    h+=grad(37.,157.,abs(x))*18.13
    h-=11.*grad(-103.,-27.,z)
    h-=4.31*np.exp(-((x-21.)/81.)**2)
    mirrorY=np.maximum(WATER,h)
    mesh=slab(xs,zs,mirrorY,np.ones_like(h),np.zeros_like(h))
    mesh.indices=mesh.indices[np.max(mesh.data[mesh.indices,1],axis=1)>WATER+.001]
    root=np.stack([I,MIRROR])
    s.add(mesh,root,PINES)
    for i in range(9):
        x=rng.uniform(-333.,319.,3021)
        z=-rng.uniform(41.,291.,len(x))
        y=cv2.remap(h,v(np.interp(x,xs,np.arange(len(xs))))[:,None],
                       v(np.interp(z,zs,np.arange(len(zs))))[:,None],cv2.INTER_LINEAR).ravel()
        keep=(y>WATER+.013)&(abs(x)<-1.6*z)&(y<37.+13.*np.sin(.091*x))
        if not keep.any():continue
        pos=np.stack([x,y-.781,z],axis=1)[keep]
        sizes=rng.uniform(1.82,5.91,len(pos))*(1.17+.267*np.sin(.23*pos[:,0]))
        frames=series(pos,sizes,rng.uniform(0.,6.283,len(pos)))
        s.add(spruce(int(i>6),i+411),np.concatenate([frames,MIRROR@frames]),PINES)

@lru_cache(10)
def stone(i):
    rng=np.random.default_rng(4118+i)
    shell=ball(21,14)
    p=shell.data[:,:3].copy()
    for vec in unit(rng.normal(size=(11,3))):
        cut=np.maximum(0.,p@vec-rng.uniform(.39,1.1))
        p-=cut[:,None]*vec
    p*=rng.normal(1.,.049,(len(p),1))
    p[:,1]+=.061*np.sin(p[:,0]*3.-p[:,2]*7.31)
    return Shape(p,shell.indices)

def waterside(s,rng):
    x=v(3.09*np.sinh(np.linspace(-2.41,2.41,473)))
    z=v(3.41*np.sinh(np.linspace(-1.51,1.06,317)))
    a,b=np.meshgrid(x,z)
    contour=relief_noise(499,a-.3*b,b+.3*a)
    lumpy=.039*contour(.537)+.021*contour(.136,.699)+.006*contour(.041,.736)
    h=-.022+lumpy+grad(1.7,5.71,abs(a))*(.36+.194*contour(1.71))
    h-=.641*grad(-1.946,-5.43,b+.139*a+.199*contour(.691))
    h-=.83*grad(-5.71,-7.41,b)
    # End the land below the lake, below all sight lines to the reflection.
    mesh=slab(x,z,h,np.ones_like(h),np.zeros_like(h))
    s.add(mesh,I,HEATH)
    for i in range(9):
        x=rng.uniform(-7.,6.,471)
        z=rng.uniform(-3.77,3.8,len(x))
        y=-.046+.027*rng.normal(size=len(x))
        r=np.clip(rng.lognormal(-3.27,.849,len(x)),.007,.419)
        r*=.43+.81*grad(1.5,2.71,abs(x))
        y-=.21*grad(-2.,-3.1,z)
        pos=np.stack([x,y,z],axis=1)
        s.add(stone(i),series(pos,r[:,None]*[1.,.676,1.277],rng.uniform(0.,6.283,len(x))),SLATE)
        for side in (-1,1):
            loc=side*rng.uniform(2.84,5.31),rng.uniform(-.12,.01),rng.uniform(-2.81,.61)
            s.add(stone(i),T(loc)@Y(i*1.86)@X(rng.uniform(-.47,.47))@S(.719,.47,.86),SLATE)
    # Thin grasses at the waterline and islands of larger granite.
    for i in range(6):
        x=rng.uniform(-5.1,5.1,401)
        z=rng.uniform(-2.9,1.87,len(x))
        keep=(x*x+z*z>1.3)&((abs(x)>2.1)|(z<-1.907))
        pos=np.stack([x,-.043+.07*np.cos(1.4*x),z],axis=1)[keep]
        s.add(sedge(i+111),series(pos,rng.uniform(.051,.291,len(pos)),rng.uniform(0.,6.28,len(pos))),REED)


def lake(s):
    rng=np.random.default_rng(95179)
    s.add(peaks(),np.stack([I,MIRROR]),ROCK)
    forest(s,rng)
    waterside(s,rng)
