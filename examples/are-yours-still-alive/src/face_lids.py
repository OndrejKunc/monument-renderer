"""Two adjoining sheets for the waking eye, in units of one globe radius.

The margins share a seam, including both canthi. Their shallow return turns
in under the lashes. Distance from that edge, rather than world height, is
the material coordinate. This lets the eyelid unfold without ever carrying
a second layer of the original socket through its surface.
"""
from functools import lru_cache

import numpy as np
from scipy.interpolate import LinearNDInterpolator, RectBivariateSpline, NearestNDInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from form import Shape, mat, unit, surface, I
from mind_eye import visage
from mind_groom import locks


@lru_cache(1)
def _relief():
    # Keep the actual nose, cheek, brow and temple from the head sculpt.
    # Reject the back of the socket and the underside of overhanging skin
    # before interpolating. The central aperture is modelled analytically.
    a=visage().data
    x,y,z=a[:,:3].T
    p=a[(x>-4.5)&(x<4.2)&(abs(y)<4.)&(z>-6.7)&(a[:,5]>.023),:3]
    tree=cKDTree(p[:,:2])
    _,ids=tree.query(p[:,:2],k=24,distance_upper_bound=.094)
    front=np.r_[p[:,2],-100.][ids].max(axis=1)
    p=p[p[:,2]>front-.241]
    # The original contains the deep fold, its lining and the rear of
    # the orbit. Keep only the outer envelope on this sampling lattice.
    gx=np.arange(-4.06,3.8,.015)
    gy=np.arange(-4.81,4.2,.015)
    x,y=np.meshgrid(gx,gy)
    z=LinearNDInterpolator(p[:,:2],p[:,2])(x,y)
    invalid=~np.isfinite(z)
    z[invalid]=NearestNDInterpolator(p[:,:2],p[:,2])(x[invalid],y[invalid])
    upper=1.054-.17*x-.17*x*x-.041*x**4+.37*(y-.4)
    lower=.929-.05*x-.326*x*x-.098*x**3-.056*x**4-.13*(y+.6)
    weight=np.clip((y+.47)/.84,0.,1.)
    regular=lower+weight*(upper-lower)
    radius=(x/1.2)**2+((y-.056)/.728)**2
    keep=np.clip((radius-.973)/.391,0.,1.)
    z=regular+(z-regular)*keep
    z=gaussian_filter(z,3.1)
    return RectBivariateSpline(gy,gx,z)


def _margin(x,upper):
    # Rest position for the skin texture. The live aperture is in face_geo.
    w=np.clip((np.abs(x)-1.001)/.339,0.,1.)
    t=x+np.sign(x)*(1.173-np.abs(x))*w*w*(3.-2.*w)
    seam=-.419-.035*t+.211*t*t+.066*t**3-.068*np.exp(-((t+.995)*5.31)**2)
    gap=np.maximum(0.,1.-((x+.005)/.981)**2)
    arc=gap*(gap+.027)**(-.26-.109*t)
    width=(.654+.079*t-.126*t*t) if upper else (-.099-.079*t)
    return seam+arc*width


@lru_cache(2)
def _sheet(upper):
    xx=np.r_[np.linspace(-3.9,-1.27,66,endpoint=False),
             np.linspace(-1.27,1.27,401),np.linspace(1.29,3.54,89)]
    dd=np.r_[np.linspace(-.19,-.016,10),np.linspace(-.012,.068,20,endpoint=False),
             np.linspace(.07,.96,101,endpoint=False),np.linspace(.96,3.83,75)]
    x,d=np.meshgrid(xx,dd)
    a=np.clip((d-.061)/(.523-.061),0.,1.)
    fade=a*a*(3.-2.*a)
    y=(1.-fade)*_margin(x,upper)+fade*(.263 if upper else -.562)+(d if upper else -d)
    z=_relief().ev(y-np.minimum(d,.0)*(1. if upper else -1.),x)
    # The normal channel carries the two derivatives of the relief and
    # signed distance into the sheet. Shading normals come from the posed
    # tangents, recomputed at every shutter sample.
    dzdd,dzdx=np.gradient(z,dd,xx)
    p=np.stack([x,y,z],axis=-1)
    stream=np.stack([dzdx,dzdd,d],axis=-1)
    uv=np.stack([np.maximum(0.,d)+np.maximum(.0,np.abs(x)-.974),x],axis=-1)
    ao=(1.-.32*np.exp(-((y-.11)/1.07)**2-(x/1.26)**2)
        -.21*np.exp(-((x+.93)/.183)**2-((y+.14)/.26)**2))
    i=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
    n=x.shape[1]
    faces=(i[:,None]+np.array([0,1,n,1,n+1,n])).reshape(-1,2,3)
    # End the return at the corners, leaving no collapsed or superposed
    # triangles in the two regions where the sheets form continuous skin.
    faces=faces[(d.ravel()[i]>=0.)|(np.abs(x.ravel()[i])<1.014)]
    return Shape(p,faces if upper else faces[:,:,::-1],stream,uv,ao)


@lru_cache(2)
def _fringe(upper):
    # Fibre offsets are relative to the surface point at the follicle.
    # Keep their roots, their lengths and their individual twists fixed
    # as the whole lash line rolls forward with the upper tarsal plate.
    rng=np.random.default_rng(5768+int(upper))
    n,m=(172,15) if upper else (89,11)
    u=np.linspace(.0,1.,m)[None,:]
    root=np.sort(rng.uniform(-.757,.898,(n,1)),axis=0)
    thick=rng.uniform(.0024,.0051,(n,1))*(.823 if upper else .69)
    taper=thick*(1.03-u**1.283)
    length=(.459 if upper else .289)*(.42+.58*np.exp(-((root-.327)/.74)**2))
    length*=rng.uniform(.67,1.23,(n,1))
    angle=.719*root+.146+.063*np.sin(47.*root)+rng.normal(.0,.178,(n,1))
    x=length*np.sin(angle)*u
    if upper:
        y=length*u*(rng.normal(-.107,.11,(n,1))+.385*u)
        z=length*np.cos(angle)*u*(1.16-.17*u*u)
    else:
        y=length*u*(rng.normal(-.612,.133,(n,1))+.164*u)
        z=length*np.cos(angle)*u*(1.21-.339*u)
    p=np.stack([x,y,z],axis=-1)
    mesh=locks(p,unit(np.gradient(p,axis=1)),taper,rng.random(n))
    mesh.data[:,8]=np.repeat(.84+.1*root,m*3)
    return mesh


@lru_cache(1)
def _canthus():
    # The small crescent of moist tissue between the nasal commissure and
    # the globe sits under both lids, behind the line of closure.
    u=np.linspace(-1.568,1.568,53)[:,None]
    a=np.linspace(0.,2.*np.pi,58,endpoint=False)[None,:]
    j=np.sin(u)
    x=-.922+.21*j+.0*a
    y=-.304+.078*np.cos(u)*np.sin(a)+.03*j
    z=.424+.141*np.cos(u)*np.cos(a)+.009*np.sin(8.7*j+2.3*np.sin(a))+.051*j
    return surface(x,y,z,uv=np.stack([.023+.015*j+.0*x,x],axis=-1),closed=True)


def articulate(scene):
    # The earlier push into the pupil retains the photographed open pose.
    # Both cuts share a single scene, cornea, brow and gaze rig.
    scene.items[:]=[item for item in scene.items
                    if not (item[2][7]==797 and item[2][8]==2.)]
    scene.add(_canthus(),I,mat("a75b42",.0,.571,.0,.0,795,0,2.))
    for upper in (True,False):
        side=1 if upper else -1
        scene.add(_sheet(upper),I,mat("a75b42",.0,.571,.0,.0,795,0,side))
        scene.add(_fringe(upper),I,mat("281a12",.03,.47,.0,.0,797,0,side))
