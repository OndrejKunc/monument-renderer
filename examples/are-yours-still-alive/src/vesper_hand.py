"""An unfurled and a clasped pose of the same four-digit hand.

The bind space for both hands is the *closed* grip. The common palm plane
is X = 0. Opposite hands are related by a half turn about vertical Y,
placing their three fingers in alternate spaces along the shared Z axis.
Distances in metres. The three bent fingers are opened at each joint
in citizenPose and in relaxed() below.
"""
from functools import lru_cache
import numpy as np
from numpy import sin, cos, pi
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from monument.geometry import Shape, surface, ribbon, ball, join
from monument.space import T, S, Z, v, unit

WRIST=v([-.087,0.,-.009])
ROOT=.061
RADIUS=.044
FINGERS=(-.064,-.0128,.0384)


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)


def ramp(a,b,t):
    f=np.clip((t-a)/(b-a),0.,1.)
    return f*f*(3.-2.*f)


def coords(p):
    """Continue the skin coordinates around the bent knuckles. The thumb
    and the broad heel of the palm are outside the three curling arcs."""
    x,y,z=p.T
    theta=np.arctan2(-y-ROOT,.022-x)
    thumb=ramp(-.039,-.013,x)*ramp(.05,.058,z)*ramp(-.098,-.083,y)
    tip=(x>.022)&(z<.056)&(y<-.021)
    angle=np.where(tip&(theta<0.),theta+2.*pi,np.maximum(theta,0.))
    length=np.where((y<-ROOT)|tip,ROOT+RADIUS*angle,-y)
    length+=thumb*(-y-length)
    # Store the open spread across the palm in v. The distal pads move
    # into the other hand's grooves before curling toward the wrist.
    level=np.clip((y+.101)/.055,0.,1.)
    fan=level[:,None]*v([.021,-.0062,-.0094])
    branch=np.argmin(abs(z[:,None]-(v(FINGERS)+fan)),axis=-1)
    spread=fan[np.arange(len(y)),branch]*ramp(.151,.181,length)
    # Turn the transverse coordinate around the base of the thumb.
    # Projecting a straight line would stretch the skin over its nail.
    u=z-spread+thumb*.901*(x+.021)
    return np.stack([length,u],axis=-1)


def surface_net(field,stride,origin):
    # Each edge that crosses skin contributes one vertex to each of four
    # adjacent cells. Connect the cell means with outward-facing quads.
    mask=field<0
    faces=[]
    hits=[]
    steps=np.array([field.shape[1]*field.shape[2],field.shape[2],1])
    for axis in range(3):
        others=np.roll(steps,-axis)
        idx=np.stack(np.nonzero(np.diff(mask,axis=axis)),-1)
        cell=idx@steps
        around=cell[:,None]-np.array([0,others[1],others[1]+others[2],others[2]])
        a=field.flat[cell]
        b=field.flat[cell+steps[axis]]
        q=v(idx)
        q[:,axis]+=a/(a-b)
        faces.append(np.where((a<0.)[:,None],around,around[:,::-1]))
        hits.append(q)
    quads=np.concatenate(faces)
    cells,indices,count=np.unique(quads.reshape(-1),return_inverse=True,return_counts=True)
    pos=np.zeros((len(cells),3),'f')
    samples=np.concatenate(hits)
    for i in indices.reshape(-1,4).T:
        np.add.at(pos,i,samples)
    pos/=count[:,None]
    def field_at(volume,p):
        return map_coordinates(volume,p.T,order=1,mode='nearest')
    normals=unit(np.stack([field_at(g,pos) for g in np.gradient(field)],-1))
    # Curvature-weighted contact darkening in the hollows between knuckles.
    ao=np.ones(len(pos),'f')
    for radius,weight in [(2.4,.31),(5.7,.24),(9.7,.16)]:
        value=field_at(field,pos+radius*normals)/(radius*stride)
        ao-=weight*np.clip(1.-value,0.,1.)
    p=origin+stride*pos
    uv=coords(p)
    tris=indices.reshape(-1,4)[:,[0,1,2,2,3,0]]
    return Shape(p,tris,normals,uv),ao


class Skin:
    """Union the soft pads and their knuckles within the skin volume.
    Each segment only touches the bounded patch around its centreline.
    """
    def __init__(self,pitch):
        self.pitch=pitch
        self.origin=v([-.169,-.189,-.119])
        self.shape=np.ceil(v([.281,.267,.242])/pitch).astype(int)
        self.field=np.full(self.shape,.137,'f')
        self.axes=[v(np.arange(n)*pitch+o) for n,o in zip(self.shape,self.origin)]

    def bounds(self,low,high):
        start=np.maximum(0,np.floor((low-self.origin)/self.pitch).astype(int))
        end=np.minimum(self.shape,np.ceil((high-self.origin)/self.pitch).astype(int)+1)
        ix=tuple(slice(i,j) for i,j in zip(start,end))
        x,y,z=np.ix_(*(a[i] for a,i in zip(self.axes,ix)))
        return self.field[ix],x,y,z

    @staticmethod
    def merge(field,d,blend):
        f=np.maximum(0.,blend-np.abs(field-d))
        field[:]=np.minimum(field,d)-(.25/blend)*f*f

    def tube(self,path,blend):
        for a,b in zip(path,path[1:]):
            padding=max(a[3],b[3])+blend+.012+2.*self.pitch
            h,x,y,z=self.bounds(np.minimum(a,b)[:3]-padding,np.maximum(a,b)[:3]+padding)
            u=b[:3]-a[:3]
            x,y,z=x-a[0],y-a[1],z-a[2]
            t=np.clip((x*u[0]+y*u[1]+z*u[2])/np.dot(u,u),0.,1.)
            distance=np.sqrt((x-t*u[0])**2+(y-t*u[1])**2+(z-t*u[2])**2)
            self.merge(h,distance-a[3]-t*(b[3]-a[3]),blend)

    def palm(self):
        # Section along the metacarpals. The transverse pads flatten
        # where they bear on the opposite palm.
        bands=v([[-.046,-.121,.009,.009],[-.033,-.112,.032,.031],
                 [-.012,-.096,.036,.034],[.009,-.08,.034,.038],
                 [.031,-.062,.033,.049],[.052,-.044,.031,.061],
                 [.068,-.031,.028,.066],[.078,-.025,.0257,.068],
                 [.084,-.023,.0207,.064],[.089,-.025,.013,.047],
                 [.093,-.025,.001,.006]])
        h,x,y,z=self.bounds(v([-.163,-.137,-.111]),v([.044,.071,.091]))
        q=np.clip(-y,bands[0,0],bands[-1,0])
        center,r,w=np.moveaxis(v(PchipInterpolator(bands[:,0],bands[:,1:])(q)),-1,0)
        across=(z+.009+.004*ramp(.0,.069,q))/w
        across=across*(1.-.103*ramp(.03,.081,q))
        depth=((x-center)/r)**2+across**2
        d=(np.sqrt(depth)-1.)*r
        self.merge(h,np.maximum(d,np.abs(-y-q)-.001),.006)
        # Long dorsal tendons from the cuff into the raised knuckles.
        for j,f in enumerate(FINGERS):
            z=f+.0128
            tendon=v([[-.114,.012,z*.23-.009,.0051],
                      [-.091,-.029,z*.49-.01,.0054],
                      [-.063,-.061,z*.783-.012,.0051],
                      [-.045,-.084,f,.0071]])
            tendon[1:3,0]+=.009*abs(j-1)
            self.tube(tendon,.011)

    def offset(self,p,n,maximum):
        # Fit a keratin plate directly onto the underlying pad. Trace
        # radially outwards, including the small bulges at each joint.
        low=np.zeros_like(p[...,0])
        high=low+maximum
        for _ in range(10):
            t=.5*(low+high)
            coord=(p+t[...,None]*n-self.origin)/self.pitch
            inside=map_coordinates(self.field,np.moveaxis(coord,-1,0),order=1,mode='nearest')<0.
            low=np.where(inside,t,low)
            high=np.where(inside,high,t)
        return low


def digit(j,t):
    """Four skeletal landmarks per finger, with soft arcs through the two
    interphalangeal joints. The spread tapers near the tips, after they
    have passed through the spaces between the other hand's knuckles.
    """
    base=v([-.026,-.076,FINGERS[j]])
    proximal=v([.017,(-.112,-.118,-.115)[j],FINGERS[j]])
    distal=v([(.049,.065,.059)[j],(-.098,-.103,-.101)[j],FINGERS[j]])
    tip=v([(.0799,.0915,.0893)[j],(-.049,-.044,-.047)[j],(-.043,-.019,.029)[j]])
    def corner(x,width):
        f=np.clip(x/width,-1.,1.)
        return .25*width*(1.+f)**2+np.maximum(.0,x-width)
    a=1.27
    b=2.31
    lo=(proximal-base)/a
    mid=(distal-proximal)/(b-a)
    hi=(tip-distal)/(3.71-b)
    return (base+lo*t[...,None]+(mid-lo)*corner(t-a,.279)[...,None]
            +(hi-mid)*corner(t-b,.24)[...,None])


def plate(skin,p,n,span,relief):
    # A tapered leaf with a low central keel and a cuticle sunk just
    # beneath the skin. Return its curved top as a continuous patch.
    rows=len(p)
    t=np.linspace(.0,1.,rows)[:,None]
    s=np.linspace(-1.,1.,11)
    across=unit(np.cross(unit(np.gradient(p,axis=0)),n))
    arch=np.maximum(0.,sin(pi*t))
    width=arch**.57*(1.231-.478*t)
    b=p[:,None]+across[:,None]*((width*s*span)[...,None])
    axis=np.broadcast_to(n[:,None],b.shape)
    root=skin.offset(b,axis,.037)
    keel=.67+.36*np.exp(-25.*s*s)+.059*cos(21.*s+.67*t)
    height=relief*(1.-s*s)*arch**.56*keel
    q=b+axis*(root+height-.00049)[...,None]
    shape=surface(*np.moveaxis(q,-1,0))
    nn=shape.data[:,3:6].reshape(q.shape)
    if np.mean(np.sum(nn[:,5]*n,-1))<0.:
        nn*=-1.
        shape.indices=shape.indices[:,::-1]
    return shape


def finger_plates(skin,j):
    # The long nail is followed by two smaller overlapping scutes.
    for a,b,w,d in ((2.877,3.663,.0073,.00279),
                     (2.4,2.931,.0057,.00197),
                     (.411,1.091,.0059,.00169)):
        t=np.linspace(a,b,24)
        p=digit(j,t)
        dx,dy,_=np.gradient(p,axis=0).T
        yield plate(skin,p,unit(xyz(dy,-dx,.0)),w,d)


def rough_in(pitch):
    skin=Skin(pitch)
    skin.palm()
    for j in range(3):
        t=np.linspace(.0,3.71,39)
        centers=digit(j,t)
        # Thin flexion grooves, rounded phalanges and a flared pad under
        # each nail. The roots are webbed into the metacarpals.
        r=PchipInterpolator([0.,.241,.931,1.25,1.466,2.091,2.311,2.537,2.91,3.31,3.73],
            [.0167,.0143,.0107,.0126,.0102,.0093,.0111,.0097,.0087,.0101,.0077])(t)
        path=np.c_[centers,r]
        roots=v([[-.038,-.057,.71*FINGERS[j]-.003,.0159],
                 [-.032,-.068,.947*FINGERS[j],.0171]])
        skin.tube(v(np.vstack([roots,path])),.0021)
    # Opposable fourth digit folds across the near edge of the other
    # hand. The other thumb does the same on the far side.
    thumb=v([[-.051,-.047,.017,.021],[-.046,-.054,.031,.0191],
             [-.038,-.061,.051,.0167],[-.023,-.068,.064,.0141],
             [-.008,-.073,.078,.0127],[.007,-.071,.0894,.0117],
             [.018,-.066,.0993,.0121],[.032,-.057,.0954,.0103],
             [.046,-.042,.0777,.0077]])
    curve=PchipInterpolator(np.arange(len(thumb)),thumb)
    skin.tube(v(curve(np.linspace(0.,8.,33))),.0039)
    return skin,curve


def torc(skin):
    # A slim torque follows the wrist section, held by a dark boss.
    a=np.linspace(0.,2.*pi,241)
    outward=xyz(-.803*cos(a),-.596*cos(a),sin(a))
    axis=v([.596,-.803,0.])
    center=WRIST+.0041*axis
    points=np.broadcast_to(center,outward.shape)
    ray=skin.offset(points,outward,.067)
    band=points+(ray+.00031)[:,None]*outward
    yield ribbon(band,.0023,11),'metal'
    yield ribbon(band+.0051*axis,.00119,7),'metal'
    for sign in (-1.,1.):
        wave=.0027+.00231*sign*cos(25.*a)
        wire=.00161+.00064*sign*sin(25.*a)
        yield ribbon(band+wave[:,None]*axis+wire[:,None]*outward,.00071,6),'metal'
    i=49
    m=T(band[i]+.002*axis)
    m[:3,:3]=np.column_stack((-outward[i],axis,np.cross(-outward[i],axis)))
    yield ball(27,15).place(m@S(.00471,.0097,.0131)),'metal'
    yield ball(23,13).place(m@T(x=-.0039)@S(.0031,.0063,.0097)),'jade'
    for a in np.linspace(.0,2.*pi,19,endpoint=False):
        bead=m@T(-.0031,.0069*sin(a),.0101*cos(a))
        yield ball(9,6).place(bead@S(.00129)),'metal'


@lru_cache(1)
def distant_hand():
    """Keep the four separate tips on silhouettes down the avenue.
    Use a handful of sections along the same bent skeleton.
    """
    palm=ribbon([[-.101,.021,0.],[-.086,.0,0.],[-.043,-.051,.0],
                 [-.026,-.079,.0],[-.024,-.093,.0]],
                [.032,.034,.032,.024,.002],7)
    palm.data[:,2]=palm.data[:,2]*np.repeat(v([1.,1.16,1.9,2.77,1.]),7)-.011
    parts=[palm]
    for j,f in enumerate(FINGERS):
        pads=digit(j,v([0.,1.27,2.31,3.54,3.71]))
        joint=v([-.041,-.05,.71*f])
        parts.append(ribbon(np.vstack([joint,pads]),[.017,.017,.013,.011,.009,.002],5))
    parts.append(ribbon([[-.053,-.043,.021],[-.027,-.064,.061],[.019,-.066,.099],
                         [.041,-.049,.084],[.046,-.042,.078]],
                        [.022,.017,.013,.009,.002],5))
    hand=join(*parts)
    hand.data[:,6:8]=coords(hand.data[:,:3])
    return hand


@lru_cache(3)
def specimen(detail):
    pitch=(.0073,.00341,.00133)[detail]
    skin,thumb=rough_in(pitch)
    base,ao=surface_net(skin.field,pitch,skin.origin)
    if detail==2:
        # Soft contact darkening on the pads touching the opposite hand.
        other=base.data[:,:3]*v([-1.,1.,-1.])
        distance=map_coordinates(skin.field,((other-skin.origin)/pitch).T,
                                 order=1,mode='constant',cval=1.)
        ao*=1.-.361*np.exp(-(distance/.009)**2)
    parts=[(base,'skin',ao)]
    if detail:
        def add(shape,label,shade=.921):
            shape.data[:,6:8]=coords(shape.data[:,:3])
            parts.append((shape,label,shade))
        for j in range(3):
            for i,scute in enumerate(finger_plates(skin,j)):
                if not i or detail==2:
                    add(scute,'nail' if not i else 'scale')
        # A graduated row along the thumb continues the keratin ridges
        # behind the fingers and the ornament in the cranial shell.
        for a,b,w,d in ((6.11,7.97,.0073,.00287),
                        (5.34,6.19,.0051,.00191),
                        (4.49,5.41,.0047,.00171)):
            t=np.linspace(a,b,24)
            p=thumb(t)[:,:3]
            dx,_,dz=np.gradient(p,axis=0).T
            n=unit(xyz(-dz,.007*dx,dx))
            add(plate(skin,p,n,w,d),'nail' if b>7. else 'scale')
        for form,label in torc(skin):
            add(form,label)
        if detail==2:
            from scipy.spatial import cKDTree
            ornaments=np.concatenate([q.data[:,:3] for q,_,_ in parts[1:]],axis=0)
            distance,_=cKDTree(ornaments).query(base.data[:,:3],distance_upper_bound=.014)
            ao*=1.-.487*np.exp(-(distance/.0049)**2)
    return parts

def relaxed(shape,k,style):
    """Use the same knuckles for the hand hanging from the other sleeve.
    Unwind a little more or less at each wrist. The palm and forearm
    axes meet in the centre of the cuff.
    """
    relax=sin(1.71*style+.913*k)
    length=shape.data[:,6]
    x,y,z=shape.data[:,:3].T
    lane=ramp(-.064,.0384,z)
    thumb=ramp(.031,.067,z)*(1.-ramp(.061,.099,length))
    def bend(p,angle):
        x,y,z=p.T
        return xyz(cos(angle)*x-sin(angle)*y,sin(angle)*x+cos(angle)*y,z)
    q=shape.data[:,:3]
    turn=.0
    # Open from the fingertips back to the palm. The distal joint has
    # a shorter lever arm on the outer finger.
    for joint,weight,angle in (
        (xyz(.05+.011*lane,-.1,z),ramp(.148,.178,length),.371),
        (xyz(.017,-.115,z),ramp(.11,.142,length),.717),
        (xyz(-.026,-.076,z),ramp(.057,.092,length)*(1.-thumb),.207)):
        delta=-angle*weight*(1.+.117*relax+.061*lane)
        q=joint+bend(q-joint,delta)
        turn+=delta
    saddle=xyz(-.009,-.064,z)
    thumb_arc=(-.537+.093*relax)*thumb*ramp(-.032,.009,x)
    q=saddle+bend(q-saddle,thumb_arc)
    turn+=thumb_arc
    q[:,2]+=.009*thumb
    q[:,1]+=.004*thumb
    q[:,2]+=.831*(shape.data[:,7]-z)*ramp(.121,.147,length)
    yaw=.759+.119*cos(style*1.713+k)
    wrist=T(k*.277,.812,.017)
    wrist[:3,:3]=v([[-k*cos(yaw),0.,k*sin(yaw)],[0.,1.,0.],[sin(yaw),0.,cos(yaw)]])
    base=wrist@S(.937)@Z(-.579)
    mesh=Shape(q-WRIST,shape.indices,bend(shape.data[:,3:6],turn),shape.data[:,6:8])
    mesh=mesh.place(base)
    if k>0:
        mesh.indices=mesh.indices[:,::-1]
    return mesh
