"""Rebuild the tiny radial measurement table used in mind_voice.

Supply Blender Studio's CC0 Human Base Meshes 1.4.1 archive from
https://download.blender.org/demo/asset-bundles/human-base-meshes/
The body asset is by Dan Ulrich. Only the polar measurement of one cheek,
brow, nose and jaw at rest is retained. The renderer never opens a blend.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
TABLE=ROOT/"assets"/"mind-meridian.npz"
SOURCE="human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend"
DIGEST="811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515"


def extract(folder):
    """Blender-side data read, with file scripts and startup settings disabled."""
    import bpy
    with bpy.data.libraries.load(str(folder/"mind-meshes.blend"),link=False) as (_,target):
        target.objects=["GEO-body_female_realistic"]
    obj=target.objects[0]
    bpy.context.scene.collection.objects.link(obj)
    obj.hide_viewport=False
    for modifier in obj.modifiers:
        modifier.show_viewport=True
    bpy.context.view_layer.update()
    shape=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    points=np.empty(len(shape.data.vertices)*3,"f")
    shape.data.vertices.foreach_get("co",points)
    points=points.reshape(-1,3)
    keep=(points[:,2]>1.39)&(np.abs(points[:,0])<.115)&(points[:,1]<-.015)
    np.save(folder/"mind-face-points.npy",points[keep])


def measure(points):
    from scipy.ndimage import gaussian_filter,distance_transform_edt,grey_closing
    x,z,y=points.T
    x=x*10.51-.004
    y=(y-1.5346)*10.13
    z=(-z-.0831)*10.13
    height=y-.077*(z-.546)
    depth=z+.077*y
    angle=np.arctan2(x,depth+.212)
    radius=np.hypot(x,depth+.212)
    size=539
    ix=np.rint((angle+np.pi/2)*(size-1)/np.pi).astype("i")
    iy=np.rint((height+1.184)*(size-1)/2.33).astype("i")
    keep=(ix>=0)&(ix<size)&(iy>=0)&(iy<size)
    out=np.zeros((size,size),"f")
    np.maximum.at(out,(iy[keep],ix[keep]),radius[keep])
    back=distance_transform_edt(out==0.,return_distances=False,return_indices=True)
    full=out[tuple(back)]
    full=gaussian_filter(grey_closing(full,size=(11,9)),(2.72,2.36))
    full=.5*(full+full[:,::-1])
    h=np.linspace(-1.184,1.146,size)[:,None]
    u=np.linspace(-np.pi/2,np.pi/2,size)[None,:]
    eyeline=np.exp(-((np.abs(u)-.441)/.224)**2-(h/.102)**2)
    def ease2(a,b,v):
        t=np.clip((v-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)
    # Interpolate closed lids from the lower cheek to the orbital arch.
    lid=full[241:242,:]+(full[305:306,:]-full[241:242,:])*ease2(-.147,.14,h)
    full+=(lid+.035*eyeline-full)*ease2(.043,.326,eyeline)
    return np.rint(full[::2,269::2]*40000).astype("<u2")


def rebuild():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--blender",default="blender")
    args=p.parse_args()
    folder=ROOT/".cache"
    folder.mkdir(exist_ok=True)
    if hashlib.sha256(args.archive.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("Unexpected Human Base Meshes archive")
    with zipfile.ZipFile(args.archive) as source:
        (folder/"mind-meshes.blend").write_bytes(source.read(SOURCE))
    subprocess.run([args.blender,"-b","--factory-startup","--disable-autoexec",
                    "--python-exit-code","1","--python",str(Path(__file__).resolve()),
                    "--","mind-measure",str(folder)],check=True)
    TABLE.parent.mkdir(exist_ok=True)
    np.savez_compressed(TABLE,radius=measure(np.load(folder/"mind-face-points.npy")))


if __name__=="__main__":
    if "--" in sys.argv and sys.argv[-2]=="mind-measure":
        extract(Path(sys.argv[-1]))
    else:
        rebuild()
