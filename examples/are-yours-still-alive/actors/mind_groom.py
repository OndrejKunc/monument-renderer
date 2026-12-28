"""The traveller, seen from behind.

Individual fibres start on a measured scalp. Neighbouring strands follow
shared guides, but vary in length, taper, bend, lift and pigmentation. The
crown sweeps back, the hair grows shorter and finer towards the nape.
"""
from form import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
from stage import ASSETS as MESHES
PILOT=MESHES/'mind-pilot.npz'
from mind_voice import ease2


PIVOT=v([.0,.021,.011])
RADII=v([.079,.091,.101])
EDGE=PchipInterpolator(
    [.0,.213,.447,.626,.814,.957,1.083,1.216,1.443,1.594,1.718,1.804,
     1.923,2.067,2.31,2.473,2.769,pi+.0001],
    [2.361,2.393,2.422,2.361,2.231,2.126,1.971,1.722,1.624,1.699,
     1.942,1.894,1.526,1.344,1.164,1.092,1.087,1.091])


def chart(axis):
    return np.arctan2(axis[...,0],axis[...,2]),np.arccos(np.clip(axis[...,1],-1.,1.))


def hairline(a):
    return EDGE(np.abs(a))+.017*np.sin(16.81*a)+.026*np.cos(9.71*a+.381)


@lru_cache(1)
def source():
    with np.load(PILOT) as data:
        p=data["coordinates"].astype("f")/160000.
        ids=data["faces"]
    return p,ids


@lru_cache(1)
def skin():
    p,ids=source()
    p=p.copy()
    x,y,z=p.T
    lining=ease2(-.112,-.17,y)
    x*=1.-.324*lining
    z[:]=.037+(z-.037)*(1.-.374*lining)
    a,b=chart(unit((p-PIVOT)/RADII))
    edge=hairline(a)-b
    ear=(ease2(.066,.081,np.abs(x))*ease2(-.063,-.042,y)
         *ease2(.016,.004,y)*ease2(-.004,.005,z)*ease2(.046,.039,z))
    occ=.756+.244*ease2(-.119,-.047,y)-.287*ear
    return Shape(p,ids,uv=np.stack([edge,ear],axis=1),ambient=occ)


@lru_cache(1)
def scalp():
    p,_=source()
    x,y,z=p.T
    scaled=(p-PIVOT)/RADII
    a,b=chart(unit(scaled))
    # Average the left and right sides before filling the small area
    # occluded by the ear. The high-resolution auricle remains on the skin.
    auricle=(np.abs(x)>.062)&(y<.014)&(y>-.064)&(z<.044)&(z>.0)
    keep=(y>-.108)&(b<hairline(a)+.342)&~auricle
    r=np.linalg.norm(scaled,axis=1)
    n=256
    i=np.rint(b[keep]*(n-1)/pi).astype(int)
    j=np.rint(np.abs(a[keep])*(n-1)/pi).astype(int)
    field=np.zeros((n,n),"f")
    np.maximum.at(field,(i,j),r[keep])
    back=distance_transform_edt(field==.0,return_distances=False,return_indices=True)
    field=gaussian_filter(field[tuple(back)],2.61)
    return np.clip(field,.913,1.593)


def locks(centre,tangent,size,key):
    """Emit triangular filaments. The tangent drives the hair BRDF."""
    n,m=centre.shape[:2]
    surface_normal=unit((centre-PIVOT)/RADII)
    width=unit(np.cross(surface_normal,tangent))
    normal=np.cross(tangent,width)
    angle=np.arange(3)[None,None,:,None]*(tau/3.)
    offset=width[:,:,None,:]*np.cos(angle)+normal[:,:,None,:]*np.sin(angle)
    points=centre[:,:,None,:]+offset*size[:,:,None,None]
    idx=np.arange(n)[:,None,None]*(m*3)+gridcols(3,m,True)[None]
    u=np.linspace(.0,1.,m)[None,:,None]
    uv=np.stack(np.broadcast_arrays(u+np.zeros((1,1,3)),key[:,None,None]),axis=-1)
    return Shape(points,idx,np.broadcast_to(tangent[:,:,None,:],points.shape),uv)


@lru_cache(2)
def hair(dense=True):
    rng=np.random.default_rng(90743)
    # A loose cluster has a darker inner section and brighter tapered tips.
    groups,per,m=(1814,9,16) if dense else (981,6,12)
    theta=rng.uniform(-2.401,2.401,groups)
    phi=np.arccos(rng.uniform(np.cos(hairline(theta)+.052),1.))
    centre=np.stack([np.sin(theta)*np.sin(phi),np.cos(phi),np.cos(theta)*np.sin(phi)],axis=1)
    a0=np.repeat(centre,per,axis=0)
    n=len(a0)
    def guide(mean,spread):
        return np.repeat(rng.normal(mean,spread,groups),per)
    root=unit(a0+rng.normal(.0,.032,(n,3)))
    a,b=chart(root)
    edge=hairline(a)-b
    crown=ease2(1.861,.461,b)
    room=ease2(-.071,.596,edge)
    halo=rng.random(n)**38
    # The slight off-centre part is drawn backwards and to his left.
    x,y,z=root.T
    direction=np.stack([-.277-.16*y+.173*np.sin(z*5.31)-.133*x,
                        -.433-1.42*z-.171*x,1.18-.274*z],axis=1)
    direction+=np.repeat(rng.normal(.0,.114,(groups,3)),per,axis=0)
    direction+=rng.normal(.0,.043,root.shape)
    tangent=unit(direction-root*np.sum(root*direction,axis=1)[:,None])
    lateral=unit(np.cross(tangent,root))
    spread=guide(.29,.067)+.323*crown+.114*room
    length=np.clip(spread*(.21+.786*room)*rng.uniform(.839,1.183,n),.044,.991)
    u=np.linspace(.0,1.,m)[None,:]
    ukey=guide(.0,2.71)[:,None]
    wave=guide(.047,.036)[:,None]
    side=(wave*np.sin(5.41*u+ukey)+.017*np.cos(10.3*u-ukey*.661))*u
    side+=u*rng.normal(.0,.027,(n,1))
    side*=.423+.731*room[:,None]
    track=length[:,None]*u
    aim=(root[:,None,:]*np.cos(track)[:,:,None]+tangent[:,None,:]*np.sin(track)[:,:,None]
         +lateral[:,None,:]*side[:,:,None])
    aim=unit(aim)
    azimuth,colatitude=chart(aim)
    rr=map_coordinates(scalp(),np.stack([colatitude,np.abs(azimuth)])*(255./pi),order=1,mode="nearest")
    lift=(guide(.0083,.0021)+.0123*crown+.0127*halo)*(.283+.717*room)
    curve=(1.-np.exp(-7.74*u))*(1.-.497*u**3)
    lift=lift[:,None]*curve*(.876+.263*np.sin(u*5.351+ukey))
    lift+=rng.normal(.0,.00161,(n,1))*u
    lift-=.00187*(1.-u)**4
    pos=PIVOT+aim*(RADII*rr[:,:,None]+lift[:,:,None])
    direction=unit(np.gradient(pos,axis=1))
    width=rng.uniform(.000102,.000217,(n,1))*(1.027-u**1.773)
    width*=.431+.671*ease2(-.061,.238,edge[:,None])
    if not dense:width*=1.83
    key=np.clip(.673*guide(.519,.283)+.327*rng.random(n),.0,.999)
    return locks(pos,direction,width,key)


def traveller(s,grey=.0):
    """Unadorned portrait in metres, looking down -Z. Grey runs from 0 to 1."""
    s.add(skin(),I,mat("bc7658",.018,.586,.0,.0,791))
    s.add(hair(),I,mat("50372e",.017,.526,.0,.0,792,grey))
