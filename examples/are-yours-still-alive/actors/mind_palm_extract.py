"""Sample the unposed left hands of both CC0 adult models in wrist space."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile

import numpy as np


ROOT=Path(__file__).resolve().parents[1]
PALMS=ROOT/"assets"/"mind-palms.npz"


def unit(a):
    return a/np.linalg.norm(a)


def canonical(p,male):
    if male:
        base=np.array([.366,-.069,.893])
        distal=np.array([.351,-.377,-.849])
        wide=np.array([.562,.766,-.372])
    else:
        base=np.array([.335,-.013,.884])
        distal=np.array([.388,-.441,-.834])
        wide=np.array([.611,.711,-.383])
    y=unit(distal)
    z=unit(np.cross(wide,y))
    x=unit(np.cross(y,z))
    transform=np.stack([x,y,z])
    x,y,z=((p-base)@transform.T).T
    x=x-(.012 if male else -.001)
    y=y-(.078 if male else .094)
    # Align the distal metacarpals and unwind the relaxed forearm gradually.
    w=np.clip((y+.052)/.08,.0,1.)
    a=.196+.313*w*w*(3.-2.*w)
    x,z=x*np.cos(a)+z*np.sin(a),z*np.cos(a)-x*np.sin(a)
    return np.stack([x,y,z],axis=1)


def extract(folder):
    import bpy
    with bpy.data.libraries.load(str(folder/"mind-meshes.blend"),link=False) as (_,library):
        library.objects=["GEO-body_male_realistic","GEO-body_female_realistic"]
    for obj in library.objects:
        bpy.context.scene.collection.objects.link(obj)
        obj.hide_viewport=False
        for modifier in obj.modifiers:
            modifier.show_viewport=True
    bpy.context.view_layer.update()
    arrays={}
    for name,obj in zip(("male","female"),library.objects):
        shape=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        p=np.empty(len(shape.data.vertices)*3,"f")
        shape.data.vertices.foreach_get("co",p)
        p=p.reshape(-1,3)
        ids=np.empty(len(shape.data.loop_triangles)*3,np.int32)
        shape.data.loop_triangles.foreach_get("vertices",ids)
        ids=ids.reshape(-1,3)
        q=canonical(p,name=='male')
        keep=(p[:,0]>.27)&(p[:,2]>.571)&(p[:,2]<1.014)&(q[:,1]>-.167)
        ids=ids[np.all(keep[ids],axis=1)]
        assert keep.sum()<65536
        arrays[name+"_tri"]=(np.cumsum(keep)[ids]-1).astype("<u2")
        arrays[name+"_pos"]=np.rint(q[keep]*160000.).astype("<i2")
    PALMS.parent.mkdir(exist_ok=True)
    np.savez_compressed(PALMS,**arrays)


def rebuild():
    from mind_profile import SOURCE,DIGEST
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
                    "--","mind-palms",str(folder)],check=True)


if __name__=="__main__":
    if "--" in sys.argv and sys.argv[-2]=="mind-palms":
        extract(Path(sys.argv[-1]))
    else:
        rebuild()
