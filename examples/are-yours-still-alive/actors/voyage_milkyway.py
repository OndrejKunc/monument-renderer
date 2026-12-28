"""A barred spiral density field, synthesised locally for the ray integrator.

Stored channels are evolved stellar population, hot young clusters, dust
column and emission nebulae. This is a material lookup in the galaxy's own
co-rotating frame. The camera, line-of-sight depth, extinction, bulge,
lighting and perspective are evaluated separately at each shutter sample.
"""
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
from monument.cache import texture

DIM = 4096
DISK = Path(__file__).resolve().parents[1]/".cache"/"voyage-disc-01.npy"


def clamp(x):
    return np.clip(x,0.,1.)


def ease(a,b,x):
    r=clamp((x-a)/(b-a))
    return r*r*(3.-2.*r)


def turbulence(rng,scale,octaves,ratio,dim=DIM):
    out=np.zeros((dim,dim),"f")
    amp=1.
    for i in range(octaves):
        n=round(scale*1.939**i)
        small=rng.standard_normal((n,n),dtype="f")
        out+=cv2.resize(small,(dim,dim),interpolation=cv2.INTER_CUBIC)*amp
        amp*=ratio
    return (out-out.mean())/out.std()


def sample(points,x,y):
    return cv2.remap(points,(x+1.)*(DIM*.5),(y+1.)*(DIM*.5),cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REFLECT_101)


def warp(photo,r):
    """Shear the interstellar wisps along their orbits, avoiding a polar seam."""
    q=(np.arange(DIM,dtype='f')+.5)*(2./DIM)-1.
    x=q[None,:]
    y=q[:,None]
    a=np.log(.089+r)*3.11
    u,v=np.cos(a),np.sin(a)
    return sample(photo,x*u+y*v,y*u-x*v)


def light(rng,field,density,sigma):
    # A clustered mixed-luminosity population. A Poisson draw in each region
    # seeds the bright stellar associations; unresolved light stays diffuse.
    y,x=(rng.random((2,density),dtype='f')*DIM).astype('i')
    d=rng.random(density,dtype='f')
    p=field[y,x]*(.093+.907*d**6.3)
    p*=.91+rng.random(density,dtype='f')*.241
    out=np.zeros_like(field)
    np.add.at(out,(y,x),p)
    return cv2.GaussianBlur(out,(0,0),sigma)


def build():
    rng=np.random.default_rng(59172)
    q=(np.arange(DIM,dtype='f')+.5)*(2./DIM)-1.
    x=q[None,:]
    y=q[:,None]
    r=np.hypot(x,y)
    angle=np.arctan2(y,x)
    curve=turbulence(rng,17,7,.692)
    patch=turbulence(rng,71,7,.871)
    filament=warp(turbulence(rng,47,7,.849),r)
    lane=warp(turbulence(rng,166,5,.883),r)
    halo=warp(turbulence(rng,13,6,.83),r)
    roll=warp(turbulence(rng,99,5,.913),r)
    rad=r*(1.+.037*curve+.013*filament)
    # The pitch angle changes slightly with galactocentric radius. Two
    # dominant arms start at the ends of the bar. Fainter interarm spurs
    # separate and dissolve before they reach the limiting radius.
    phase=angle-.273-3.11*np.log((rad+.077)/.313)+.096*halo
    phase+=.139*np.sin(3.*angle-1.6)+.141*np.sin(5.1*rad+4.*angle)
    width=.249+.103*ease(.41,.84,r)
    major=np.exp(-(np.sin(phase)/width)**2)
    minor=np.exp(-(np.sin(phase+1.53+.35*np.sin(6.*rad))/.351)**2)
    arm=major+.67*minor
    envelope=ease(.133,.351,r)*ease(.967,.487,rad)*(.61+.39*np.exp(-2.*r))
    spiral=arm*envelope
    dust_arc=np.exp(-(np.sin(phase-.019*lane+.112)/(.217+.077*r))**2)
    dust_inner=np.exp(-(np.sin(phase+1.681+.35*np.sin(6.*rad))/.183)**2)
    dust_band=(dust_arc+.71*dust_inner+.141*arm)*envelope
    dust=clamp(.243+.191*filament+.106*lane+.087*curve+.073*halo)
    dust*=ease(.049,.193,r)*ease(1.,.693,rad)*(.476+2.*dust_band)
    dust+=.126*clamp(.27+.211*filament)*envelope
    centres=ease(.067,.277,r)*ease(.989,.654,rad)
    stars=np.exp(-3.71*r)*ease(1.,.644,rad)
    old=(.097*stars+stars*.237*arm*centres)*np.exp(.168*filament+.07*patch)
    young=(.057*stars*centres+.163*spiral)*np.exp(.31*curve+.371*lane+.625*roll)
    young*=ease(0.,.068,r)
    nebula=clamp(.383*patch+.177*curve+.28*filament+.15*halo-.313)**2
    nebula*=(.144*centres+1.73*spiral)
    nebula+=1.17*light(rng,nebula,287941,2.1)
    old+=1.3*light(rng,old,1271886,.481)+.97*light(rng,old,187643,1.671)
    young+=2.46*light(rng,young,1995758,.539)+2.21*light(rng,young,647211,1.67)
    young*=np.exp(.143*patch)
    result=np.empty((DIM,DIM,4),'u1')
    for index,data in enumerate((old*2.7,young*.97,dust,nebula)):
        result[...,index]=np.rint(np.sqrt(clamp(data))*255.).astype('u1')
    return result


@lru_cache(maxsize=1)
def atlas():
    return texture(DISK,(DIM,DIM,4),build)


if __name__=="__main__":
    print(atlas().shape,DISK)
