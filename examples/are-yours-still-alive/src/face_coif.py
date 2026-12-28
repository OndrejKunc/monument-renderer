"""Woven light for the Earth intelligence.

Meridian sections run from the side part, over the brow or occiput and
down behind the cheek. Interpolate them in both directions. Each lock gets
one lay and one wave, with much finer variation between adjacent fibres.
"""
from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

from form import unit
from mind_voice import face, currents, grains, ease2


# The short side of the part is drawn in towards the temple below. Entries
# are in the same local coordinates as the head, before the performance.
SECTIONS=np.array([
    [[ .166,.636,.578],[-.008,.733,.654],[-.303,.704,.565],
     [-.585,.541,.367],[-.725,.313,.191],[-.778,.075,.094],
     [-.766,-.183,.034],[-.859,-.477,.026],[-.894,-.831,-.096],
     [-.741,-1.163,-.193],[-.809,-1.564,-.308],[-1.064,-1.917,-.277]],
    [[ .152,1.016,.299],[-.071,1.126,.381],[-.373,1.052,.388],
     [-.628,.871,.309],[-.787,.605,.155],[-.849,.227,.029],
     [-.859,-.129,-.034],[-.955,-.526,-.025],[-.942,-.862,-.167],
     [-.848,-1.151,-.342],[-.899,-1.581,-.405],[-1.196,-2.015,-.391]],
    [[ .078,1.226,-.202],[-.122,1.282,-.135],[-.413,1.208,-.111],
     [-.653,1.019,-.088],[-.824,.692,-.139],[-.912,.322,-.24],
     [-.935,-.112,-.343],[-.976,-.548,-.412],[-.853,-.882,-.522],
     [-.806,-1.227,-.637],[-.964,-1.593,-.681],[-1.095,-2.174,-.725]],
    [[ .029,1.057,-.714],[-.177,1.105,-.762],[-.448,.973,-.718],
     [-.674,.742,-.715],[-.793,.436,-.676],[-.861,.104,-.659],
     [-.855,-.257,-.665],[-.871,-.636,-.691],[-.746,-1.004,-.787],
     [-.813,-1.379,-.86],[-.973,-1.758,-.813],[-.951,-2.241,-.791]],
    [[ .003,.586,-1.01],[-.183,.591,-1.057],[-.354,.543,-1.036],
     [-.503,.418,-1.016],[-.59,.195,-1.012],[-.634,-.083,-1.034],
     [-.66,-.362,-1.085],[-.632,-.748,-1.024],[-.613,-1.139,-.967],
     [-.704,-1.488,-.989],[-.752,-1.913,-1.072],[-.729,-2.237,-1.044]]
])


def _loft(controls,t):
    # Evaluate all the guide splines at different arclengths in one batch.
    n=controls.shape[1]
    basis=CubicSpline(np.linspace(0.,1.,n),np.eye(n))(t)
    return np.einsum("ntk,nkj->ntj",basis,controls)


def _body(side,rng):
    # Soft clusters of adjacent strands share the same outward curl.
    n,m=774,67
    u=np.linspace(0.,1.,m)[None,:]
    a=np.sort(rng.uniform(.0,1.,n))
    layer=rng.uniform(-1.,1.,(n,1))
    depth=np.sin(47.*a[:,None]+.59*np.sin(23.*a[:,None]))*.43+layer*.57
    guide=CubicSpline([0.,.216,.472,.763,1.],SECTIONS)(a)
    if side==1:
        origin=guide[:,0,0].copy()
        guide[:,:,0]=-guide[:,:,0]+np.array([.0,.268,.173,.088,.021,.0,.0,
                                                -.013,-.009,.076,.031,-.052])*(1.-a[:,None])**1.31
        guide[:,0,0]=origin+.008
        guide[:,:,1]-=np.array([0.,.026,.082,.092,.057,.0,.017,.041,.09,.08,.04,.0])
        guide[:,:,2]-=np.array([0.,.031,.076,.081,.069,.032,.011,.033,.049,.068,.084,.103])
        # Tuck the shorter wave behind the brow in the opening profile.
        guide[:,1:3,2]-=np.exp(-(a[:,None]/.173)**2)*np.array([.062,.037])
    # Root positions run along a real part. Keep the two sides very close
    # at the roots and let their separate arcs emerge over the crown.
    guide[:,0,0]+=rng.normal(0.,.011,n)
    guide[:,0,1]+=.067*np.exp(-((a-.456)/.22)**2)+.012*layer[:,0]
    phase=22.1*a[:,None]+side*1.173
    run=rng.uniform(.896,1.019,(n,1))+.031*np.sin(phase)
    t=u+(run-1.)*u**2
    p=_loft(guide,t)
    x,y,z=np.moveaxis(p,-1,0)
    # Radial layering gives the roots lift without a crest at the part.
    lifted=ease2(.0,.121,t)
    height=.043+depth*.069+.022*np.sin(2.33*phase+5.41*t)
    head=lifted*ease2(.641,.207,t)
    x+=side*height*head*ease2(0.,.37,t)
    y+=height*head*ease2(.464,.0,t)
    z+=height*head*(.768-a[:,None])
    free=ease2(.209,.713,t)
    wave=13.7*t+phase*.38+.21*layer
    x+=side*(.082+.053*depth)*free*np.sin(wave)
    x+=side*(.029+.137*a[:,None])*ease2(.602,.819,t)
    z+=free*(.137*np.cos(wave)+.066*depth)
    y+=free*(.064*np.cos(wave+.48)+.011*depth)
    # Fine, nearly parallel filaments. Small phase slips break up wide
    # coherent highlights at the glancing angles in the profile shots.
    twist=rng.uniform(-np.pi,np.pi,(n,1))
    grain=.003+.011*lifted+.041*free
    x+=grain*np.sin(21.3*t+twist)
    z+=grain*np.cos(17.1*t+twist+.274)
    y+=grain*.64*np.cos(20.3*t+twist+1.79)
    width=rng.uniform(.00064,.00193,(n,1))
    radius=width*(.32+.81*ease2(0.,.087,u))*(1.-.994*ease2(.643,1.,u))
    power=(.6+.349*depth)*(.76+.21*np.sin(phase*1.76+7.*t))
    return np.stack([x,y,z],axis=-1),radius,power


def _hairline(side,rng):
    # Short, fine strokes anchored to the calibrated skin guide soften the
    # transition from the horizontal facial contours to the coiffure.
    n,m=189,37
    u=np.linspace(0.,1.,m)[None,:]
    a=np.sort(rng.uniform(0.,1.,n))
    b=.224+(side*1.493-.224)*a
    h=.653-.181*(b/1.49)**2-.584*(b/1.49)**6+.036*np.sin(5.1*b)
    h+=rng.normal(0.,.033,n)
    root=face(b,h)
    guide=np.array([[.086,.701,.597],[-.269,.779,.511],[-.581,.717,.343],
                    [-.745,.456,.222],[-.817,.133,.071],[-.814,-.154,.017]])
    if side==1:
        guide[:,0]=-guide[:,0]+np.array([.361,.193,.054,.013,.0,.0])
        guide[:,1]-=.051
    via=CubicSpline(np.linspace(0.,1.,len(guide)),guide)(a)
    layer=rng.uniform(-1.,1.,n)
    via[:,0]+=side*(.031*layer+.023)
    via[:,1]+=.046*layer
    via[:,2]+=.047*layer
    ear=np.stack([side*(.82+.038*layer),.347-.691*a,-.173+.083*layer],axis=1)
    rear=np.stack([side*(.771+.058*layer),-.056-.762*a,-.585+.142*layer],axis=1)
    nodes=np.stack([root,via,ear,rear],axis=1)
    lines=PchipInterpolator([0.,.201,.617,1.],nodes,axis=1)(u[0])
    radius=rng.uniform(.00053,.00131,(n,1))*(.12+np.sin(np.pi*u)**.613)
    return lines,radius,np.broadcast_to((.491+.18*layer[:,None]),(n,m))


def _sweep(side,rng):
    # A shorter section fans out from the front of the part. Parameterise
    # these curves on the skull itself, keeping every strand clear of the
    # eyes even at the two extreme angles of the projection.
    n,m=162,47
    u=np.linspace(.0,1.,m)[None,:]
    lane=np.sort(rng.uniform(.0,1.,(n,1)),axis=0)
    angle=.212+side*(.079*lane+rng.normal(.0,.018,(n,1)))
    end=side*rng.uniform(1.49,1.829,(n,1))
    a=angle+(end-angle)*u
    lock=np.cos(21.1*lane+3.16*u)
    height=.569-.101*a*a-.072*a**4+.021*np.cos(5.1*a)
    height+=.127*lane+.061*np.sin(np.pi*u)+.014*lock
    height+=rng.normal(0.,.016,(n,1))-.058*ease2(.02,.381,u)*(side<0)
    p=face(a,height)
    lift=ease2(.0,.073,u)*(.043+.054*lane+.013*lock+rng.uniform(-.021,.013,(n,1)))
    p[:,:,0]+=lift*np.sin(a)
    p[:,:,1]+=lift*.59
    p[:,:,2]+=lift*np.cos(a)
    width=rng.uniform(.00061,.00148,(n,1))*(.11+np.sin(np.pi*u)**.613)
    return p,width,.36+.17*lock+.27*lane


@lru_cache(1)
def _layers():
    rng=np.random.default_rng(41345)
    layers=[]
    for method in (_body,_hairline,_sweep):
        data=[method(side,rng) for side in (-1,1)]
        p,radius,power=(np.concatenate(a) for a in zip(*data))
        tangent=unit(np.gradient(p,axis=1))
        layers.append(currents(p,radius,rng.random(len(p)),tangent,power))
        if method is _body:
            # Fine, scattered light attached to the same curves. Distance
            # along the physical fibre also controls the free-end motion.
            count=9736
            idx=rng.integers(0,len(p),count)
            u=rng.uniform(.016,.874,count)
            cell=(p.shape[1]-1)*u
            j=cell.astype(int)
            r=(cell-j)[:,None]
            q=p[idx,j]*(1.-r)+p[idx,j+1]*r
            q+=rng.normal(0.,.007,q.shape)
            rad=np.minimum(.0053,rng.lognormal(-6.147,.354,count))
            scintilla=grains(q,tangent[idx,j],u,rad,rng.uniform(0.,2.*np.pi,count))
    return [*layers,scintilla]


def install(scene,group):
    for i,(_,basis,material,parent,extra) in enumerate(scene.items):
        if parent==group and material[7]==763:
            for layer,mesh in enumerate(_layers()):
                pigment=(*material[:9],float(layer),*material[10:])
                if layer==0:
                    scene.items[i]=(mesh,basis,pigment,parent,extra)
                else:
                    scene.add(mesh,basis,pigment,parent)
            return
    raise RuntimeError("The projection is missing its hair group")
