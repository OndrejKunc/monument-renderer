"""Small-scale structure for the star-forming cloud.

This is a periodic material, not a backdrop. Four channels describe
extinction, gas at the shock front, sheared strands and a second population
of dense clumps. Several distinct depths use it in the light pass.
"""
from functools import lru_cache
import cv2
import numpy as np
from stage import CACHE
from monument.cache import texture

SIZE=4096


def unit(x):
    return (x-x.mean())/max(x.std(),.00001)


def remap(a,x,y):
    return cv2.remap(a,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)


def pigment(field):
    return np.clip(128.+46.3*unit(field),0.,255.).astype('u1')


def build():
    cv2.setNumThreads(1)
    rng=np.random.default_rng(358529)
    s=SIZE
    q=np.arange(s,dtype='f')
    def wind(side,expansion=.75,count=8,stretch=1.):
        v=np.zeros((s,s),'f')
        for i in range(count):
            nx=round(side*1.98**i)
            ny=round(side*stretch*1.98**i)
            nx=min(nx,s);ny=min(ny,s)
            small=rng.standard_normal((ny,nx),dtype='f')
            if s==nx==ny:
                v+=small*expansion**i
                break
            # Explicit wrap-around at each octave avoids border smearing.
            ix=np.broadcast_to(q[None,:]*(nx/s),(s,s))
            iy=np.broadcast_to(q[:,None]*(ny/s),(s,s))
            a=cv2.remap(small,ix,iy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
            v+=a*expansion**i
        return unit(v)
    # Large eddies advect smaller disturbances. Keep the highest octave
    # out of the first advection to avoid a field of disconnected pixels.
    x=q[None,:]+59.*wind(6,.59,6)+7.*wind(41,.52,6)
    y=q[:,None]+67.*wind(7,.58,6)+9.*wind(51,.54,6)
    w=remap(wind(11,.664,8),x,y)
    v=remap(wind(17,.683,8),x,y)
    j=x+v*26.7
    k=y+w*19.7
    gas=wind(21,.79,8)
    fine=wind(124,.86,6)
    out=np.empty((s,s,4),'u1')
    out[:,:,0]=pigment(.641*w+.56*remap(gas,j,k)+.26*remap(fine,x,y)+.09*fine)
    # Interlocking rims where two flows meet. Variation in their width
    # prevents the wisps from looking like contour lines.
    front=remap(gas,x+.43*w,y+.49*v)+v*.741
    rift=remap(wind(38,.68,7),j,k)
    arc=np.exp(-np.abs(front+.21*rift)*(.73+.23*rift)**2*4.77)
    out[:,:,1]=pigment(.73*v+1.23*arc+.19*rift+.376*remap(fine,j,k))
    fibre=wind(8,.74,8,7.3)
    raw=remap(fibre,x+4.7*rift,y+1.941*rift)
    lacy=remap(fibre,x+17.61*gas,y+w*13.39)
    out[:,:,2]=pigment(.91*raw+.41*lacy+.133*fine+.267*v)
    green=wind(13,.716,8)
    warp=remap(green,j+3.01*fine,k-1.67*rift)
    out[:,:,3]=pigment(.571*warp+.357*green+.31*rift+.16*gas+.087*fine)
    return out


@lru_cache(1)
def nursery():
    return texture(CACHE/'dust-material-01.npy',(SIZE,SIZE,4),build)


if __name__=='__main__':
    a=nursery()
    print(a.shape,a.reshape(-1,4).mean(axis=0))
