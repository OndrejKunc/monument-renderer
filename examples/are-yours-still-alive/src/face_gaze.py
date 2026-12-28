"""One glance for the terrestrial projection, in the coordinates of the light field."""
import numpy as np
from copy import copy
from functools import lru_cache

from form import mat,surface
import mind_voice as voice


def seam(x):
    return -.058+.041*voice.bell((x-.46)/.11)+.031*voice.bell((x-.144)/.061)


@lru_cache(1)
def eyes():
    # A shallow cup within the projected orbital rim. The entire surface
    # retracts under the lids, not just its emissive paint.
    meshes=[]
    for side in (-1,1):
        a,b=np.meshgrid(np.linspace(-1.,1.,127),np.linspace(-1.,1.,51))
        x=.341+.184*a
        h=seam(x)
        crown=(1.-a*a)**.878
        arc=crown*(.035+.064*b)
        p=voice.face(side*np.arcsin(x/.732),h)
        # Match the actual calibrated mesh, rather than an ideal ellipse.
        z=p[:,:,2]-.0074+.007*crown*(1.-b*b)+.009*b
        uv=np.stack([a,b],-1)
        if side==-1:
            uv=uv[:,::-1]
            p=p[:,::-1]
            z=z[:,::-1]
            arc=arc[:,::-1]
        meshes.append(surface(p[:,:,0],p[:,:,1]+arc,z,uv=uv))
    return meshes


def install(scene,group):
    # The fibres must be severed at each seam, or the two lids remain
    # stitched together when the upper one rises. Leave the master intact.
    for i,(mesh,basis,material,parent,extra) in enumerate(scene.items):
        if parent!=group or material[7]!=760:
            continue
        strand=copy(mesh)
        x,h=mesh.data[:,:2].T
        x=np.abs(x)
        signed=(h-seam(x))[mesh.indices]
        cuts=(signed.min(1)<0)&(signed.max(1)>=0)
        along=x[mesh.indices].mean(1)
        strand.indices=mesh.indices[~(cuts&(along>.14)&(along<.543))]
        scene.items[i]=(strand,basis,material,parent,extra)
    for side,mesh in zip((-1,1),eyes()):
        scene.add(mesh,surf=mat('030912',.99,.926,0.,0.,799,side),parent=group)
