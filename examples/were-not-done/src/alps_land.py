"""Terrain tools. The elevation grids are measured in metres on both axes."""
from form import *
import cv2
import hashlib,os

def grad(a,b,x):
    y=np.clip((x-a)/(b-a),0.,1.)
    return y*y*(3.-2.*y)

def relief_noise(seed,u,w):
    # Return a sampler in the two chosen bedding directions. Origins are
    # stable across different mesh densities and camera positions.
    cloud=np.random.default_rng(seed).standard_normal((539,541),dtype=np.float32)
    def sample(period,ratio=1.,offset=0.,cubic=True):
        return cv2.remap(cloud,v(u/period+offset),v(w/(ratio*period)+offset*2.347),
                    cv2.INTER_CUBIC if cubic else cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    return sample

def horizon(x,z,heights,sun,dmin=13.,dmax=9321.,samples=52,blur=.018):
    # Horizon occlusion towards a finite solar disk. Axis values are
    # irregular, so interpolate the inverse map *before* sampling heights.
    sx,sy,sz=sun
    length=np.hypot(sx,sz)
    sx,sy,sz=sx/length,sy/length,sz/length
    ix,iz=np.arange(len(x)),np.arange(len(z))
    shadow=np.ones_like(heights)
    forward=np.empty_like(heights)
    for d in np.geomspace(dmin,dmax,samples):
        u,w=np.meshgrid(v(np.interp(x+d*sx,x,ix)),v(np.interp(z+d*sz,z,iz)))
        cv2.remap(heights,u,w,cv2.INTER_LINEAR,dst=forward,borderMode=cv2.BORDER_REPLICATE)
        projected=(heights-forward+v(d*sy+.046*dmin))/(v(d*blur+.102*dmin))
        np.minimum(shadow,projected+.5,out=shadow)
    return np.clip(shadow,.0,1.)

def normal_map(y,z,x):
    dz,dx=np.gradient(y,z,x)
    return unit(np.stack([-dx,np.ones_like(dx),-dz],axis=2))

def cached_terrain(name,build,*sources):
    """Reuse the light bake between shots and gates. A partial write from a
    concurrent render never becomes an input to a second process.
    """
    digest=hashlib.sha256(Path(__file__).read_bytes())
    for item in sources:digest.update(Path(item).read_bytes())
    filename=CACHE/('alps_'+name+'_'+digest.hexdigest()[:12]+'.npy')
    if filename.exists():
        a=np.load(filename,mmap_mode='r')
    else:
        a=build()
        filename.parent.mkdir(parents=True,exist_ok=True)
        staging=filename.with_suffix('.'+str(os.getpid())+'.tmp')
        with staging.open('wb') as out:np.save(out,a,allow_pickle=False)
        try:staging.replace(filename)
        except PermissionError:
            # A different process may already be reading the identical cache.
            if not filename.exists():raise
            staging.unlink(missing_ok=True)
    shape=Shape.__new__(Shape)
    shape.data=a.reshape(-1,9)
    shape.indices=gridcols(a.shape[1],a.shape[0])[:,::-1]
    return shape
