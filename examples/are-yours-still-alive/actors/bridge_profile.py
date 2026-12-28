"""Two side portraits for the rail, in metres looking down negative Z.

The ocular mesh and the rear groom share one scan. Use the complete
mandible, nose and orbits here, since the camera can see around the crew.
"""
from functools import lru_cache
from pathlib import Path

from form import *
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.interpolate import PchipInterpolator
from mind_groom import PIVOT, RADII, chart, hairline, locks, hair
from mind_voice import ease2


SKIN=mat("bd805e",.017,.537,.0,.0,791)
SHADOW=mat("4e251c",.0,.571,.0,.0)
BROW=mat("37211b",.0,.633,.0,.0)
LASH=mat("20171a",.0,.66,.0,.0)
SCLERA=mat("eadac3",.016,.26,.061,.0)
LIMBUS=mat("181517",.07,.24,.0,.0)
IRIS=mat("87623a",.03,.31,.043,.0)
GLINT=mat("fff2d6",.077,.21,2.1,.0)
BINDING=mat("3b2518",.07,.392,.0,.074)


@lru_cache(1)
def model():
    data=Path(__file__).resolve().parents[1]/"assets"/"mind-oculus.npz"
    with np.load(data) as arc:
        p=arc["coordinates"].astype("f")/160000.
        faces=arc["faces"][:,::-1].copy()
    p[:,2]=-p[:,2]-.034
    return p,faces


@lru_cache(1)
def neckline():
    # Find the one complete boundary below the jaw. Reuse its vertex
    # indices so the new skin and the scan share a smooth tangent.
    p,ids=model()
    low=ids[(p[ids,1]<-.124).any(axis=1)]
    pairs=low[:,[0,1,1,2,2,0]].reshape(-1,2)
    pairs=pairs[(p[pairs,1]<-.124).all(axis=1)]
    _,ix,count=np.unique(np.sort(pairs,axis=1),axis=0,return_index=True,return_counts=True)
    rim=pairs[ix[count==1]]
    index,turn=np.unique(rim.ravel(),return_inverse=True)
    strip=turn.reshape(-1,2)+len(p)
    quads=np.column_stack([rim,strip])
    faces=quads[:,[1,0,2,1,2,3]].reshape(-1,3)
    return index,np.vstack((ids,faces))


@lru_cache(2)
def portrait(gathered):
    skin,old=model()
    p=skin.copy()
    x,y,z=p.T
    # Draw the corners of the relaxed mouth up a fraction. The seam
    # follows the little valley between upper and lower vermilion.
    a=np.abs(x)
    smile=np.exp(-((a-.025)/.013)**2-((y+.069)/.015)**2)*ease2(-.058,-.084,z)
    y+=.0032*smile
    z+=.0012*smile
    if gathered:
        profile=ease2(-.009,-.071,z)*ease2(.012,-.018,y)
        cheek=np.exp(-((a-.036)/.023)**2-((y+.031)/.029)**2)
        nose=np.exp(-(a/.018)**2-((y+.035)/.015)**2)
        chin=ease2(-.046,-.104,y)
        z+=profile*(.003+.0041*chin+.0011*nose-.0068*cheek)
        x*=1.-.137*chin-.044*nose
        y+=.0041*nose*profile+.0071*chin
    # The scan ends below the jaw. Roll the neck inwards under the
    # collar, so it remains seated when the actor turns.
    blend=ease2(-.076,-.121,y)*ease2(-.059,-.023,z)
    x*=1.-.142*blend
    z+=blend*(.026-z)*.176
    rim,ids=neckline()
    neck=p[rim].copy()
    neck[:,1]=-.181
    neck[:,0]*=1.124
    neck[:,2]=.02+(neck[:,2]-.026)*1.04
    p=np.vstack((p,neck))
    x,y,z=p.T
    a,b=chart(unit((p-PIVOT)/RADII))
    edge=hairline(a)-b
    ear=(ease2(.066,.081,np.abs(x))*ease2(-.063,-.042,y)
         *ease2(.016,.004,y)*ease2(-.004,.005,z)*ease2(.046,.039,z))
    orbit=np.exp(-((np.abs(x)-.033)/.016)**2-((y-.002)/.011)**2)*ease2(-.036,-.064,z)
    occ=.756+.244*ease2(-.119,-.047,y)-.287*ear-.321*orbit
    uv=np.stack([edge,ear],axis=1)
    whole=Shape(p,ids,uv=uv,ambient=occ)
    # Keep one continuous set of normals through all changes of pigment.
    src=skin[old].mean(axis=1)
    u,vv,d=src.T
    u=np.abs(u)
    pigment=np.zeros(len(old),np.uint8)
    width=np.clip(1.-(u/.026)**2,.0,1.)
    line=vv+.0718-.0037*ease2(.011,.026,u)
    mouth=(u<.026)&(d<-.079)
    pigment[mouth&(line<.011*width+.0017*np.sin(u*417))&(line>-.0103*width)]=1
    pigment[mouth&(np.abs(line)<.00133*width+.00036)]=2
    nostril=((u-.0107)/.0059)**2+((vv+.0424)/.0038)**2
    pigment[(nostril<1.)&(d<-.0855)&(d>-.097)]=2
    part=np.clip((u-.013)/.044,.0,1.)
    arch=.014+.005*np.sin(pi*(part-.12))-.0046*part**2
    height=(.0019+.00139*np.sin(pi*part))*(1.-part**3)
    pigment[(u>.013)&(u<.057)&(np.abs(vv-arch)<height)&(d<-.049)]=3
    pigment=np.pad(pigment,(0,len(ids)-len(old)))
    shapes=[]
    for i,paint in enumerate((SKIN,mat("aa5045" if gathered else "934936",.0,.46,.017,.0),SHADOW,BROW)):
        patch=ids[pigment==i]
        indices,inv=np.unique(patch.ravel(),return_inverse=True)
        shapes.append((Shape(p[indices],inv,whole.data[indices,3:6],uv[indices],occ[indices]),paint))
    return shapes


@lru_cache(1)
def forelocks():
    """Comb the exposed hairline back over the crown into the rear groom."""
    p,_=model()
    q=(p-PIVOT)/RADII
    a,b=chart(unit(q))
    keep=(b<hairline(a)+.21)&(np.abs(a)>1.71)&(p[:,1]>.005)
    field=np.zeros((192,192),"f")
    loc=np.rint(np.stack([b[keep],np.abs(a[keep])])*(191./pi)).astype(int)
    np.maximum.at(field,tuple(loc),np.linalg.norm(q[keep],axis=1))
    nearest=distance_transform_edt(field==.0,return_distances=False,return_indices=True)
    field=gaussian_filter(field[tuple(nearest)],1.86)
    rng=np.random.default_rng(85531)
    n=1792
    az=rng.choice([-1.,1.],n)*rng.uniform(1.964,pi,n)
    el=hairline(az)-rng.uniform(.0,.413,n)**1.331+rng.normal(.0,.017,n)
    root=np.column_stack([np.sin(az)*np.sin(el),np.cos(el),np.cos(az)*np.sin(el)])
    sweep=v([-.277,.894,1.36])+rng.normal(0.,.143,root.shape)
    tan=unit(sweep-root*(sweep*root).sum(axis=1)[:,None])
    u=np.linspace(.0,1.,15)[None,:]
    along=rng.uniform(.66,1.1,(n,1))*u
    aim=(root[:,None,:]*np.cos(along)[:,:,None]+tan[:,None,:]*np.sin(along)[:,:,None])
    a,b=chart(aim)
    depth=map_coordinates(field,np.stack((b,np.abs(a)))*(191./pi),order=1,mode="nearest")
    lift=rng.uniform(.0049,.0171,(n,1))*np.sin(u*2.83)**.711-.0017*(1.-u)**4
    pos=PIVOT+aim*(RADII*depth[:,:,None]+lift[:,:,None])
    sizes=rng.uniform(.000196,.00049,(n,1))*(1.021-u**1.54)
    return locks(pos,unit(np.gradient(pos,axis=1)),sizes,rng.uniform(.183,.88,n))


@lru_cache(1)
def bun():
    """Hair gathered above the nape, the copper fastening tucked inside."""
    u=np.linspace(0.,tau,75)[None,:]
    b=np.linspace(.009,pi-.009,45)[:,None]
    twist=2.83*b+u
    depth=.982+.046*np.sin(11.*twist)+.014*np.cos(26.*twist)+.018*np.sin(4.*u+.831*b)
    f=np.sin(b)*depth
    return surface(.054*np.sin(u)*f,.048*np.cos(b)*depth,.059*np.cos(u)*f,flip=True)


def features(s,grey,gathered,bun_dye=None):
    for mesh,dye in portrait(gathered):
        s.add(mesh,I,dye)
    hair_dye=mat("5f4135",.021,.537,.0,.0,792,grey)
    s.add(hair(False),I,hair_dye)
    s.add(forelocks(),I,hair_dye)
    if gathered:
        s.add(bun(),T(-.004,.012,.124)@X(-.491),BINDING if bun_dye is None else bun_dye)
    # The arc is sampled in millimetres from the upper lid of this scan.
    curve=v([[-9.6,-1.04,-9.36],[-7.2,1.01,-10.54],[-4.8,2.58,-12.17],
             [-2.4,3.396,-12.876],[.0,3.564,-12.828],[2.4,3.468,-12.3],
             [4.8,2.964,-11.65],[7.2,2.232,-10.57],[9.6,1.188,-8.424],
             [12.,-1.068,-3.924]])
    arc=PchipInterpolator(curve[:,0],curve)(np.linspace(-9.57,11.91,31))*.001
    for side in (-1.,1.):
        with s.scope(T(side*.03288154,.0,-.065822864)):
            s.add(ball(32,22),S(.012),SCLERA)
            gaze=X(.029)@Y(.019*side)
            s.add(ball(28,15),gaze@T(.0,.0,-.01039)@S(.00639,.00639,.00231),LIMBUS)
            s.add(ball(28,15),gaze@T(.0,.0,-.01089)@S(.00547,.00547,.00214),IRIS)
            s.add(ball(23,14),gaze@T(.0,.0,-.0121)@S(.00354,.00354,.00119),LIMBUS)
            s.add(ball(12,9),gaze@T(.0027*side,.00117,-.01284)@S(.00081),GLINT)
            lid=arc*v([side,1.,1.])+v([.0,.00013,-.00047])
            s.pipe(lid,.00071,LASH,7)
            for i,root in enumerate(lid[4:-2]):
                end=v([side*(.00031+.000097*i),.00057,-.0031])
                s.pipe(np.stack((root,root+.6*end-v([.0,.00072,.0]),root+end)),.000173,LASH,4)
