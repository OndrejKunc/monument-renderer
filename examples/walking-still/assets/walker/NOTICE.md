# Walking Still · actor meshes

The two original fictional adult travellers are built from the realistic male
and female bodies in [Blender Studio Human Base Meshes 1.4.1](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip),
by Dan Ulrich and Blender Studio, released under
[Creative Commons Zero 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

The source archive has SHA-256 digest
`811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515`.
Only the two fitted, clothed, rigged derivatives are shipped here. They are in
metres with +Y up, +X forward and +Z to the actor's right. The original source
archive and intermediate Blender geometry do not ship with the film.

The preprocessing in [walker_extract.py](../../src/walker_extract.py) evaluates
the original sculpt detail, builds a linen underlayer, adjusts the finger fan
and sole, reduces topology and bakes hemispherical accessibility. The resulting
compressed arrays contain positions at micrometre resolution, delta-coded
triangle indices, four skin weights per vertex and a cavity channel.

To rebuild the derivatives, run this from the film directory using Monument's
Python environment, the optional `fast-simplification` package and a local copy of the archive.

```powershell
python src/walker_extract.py path/to/archive.zip --blender path/to/blender.exe
```

The renderer does not require Blender. The performance, clothing, hair, eye
surfaces and props are built independently in the film's `src/walker*.py`
modules and painted by Monument.

## Motion data

The two TSV files are periodic curves fitted to our skeletons. They contain
128 samples each. Only the derived motion curves are required at render time.
The sample layout is in [walker_stride.py](../../src/walker_stride.py).

The data used in this project was obtained from mocap.cs.cmu.edu. The database
was created with funding from NSF EIA-0196217. The five source walks are
`07_01`, `07_02`, `08_01`, `12_01` and `82_09`, from the
[CMU Graphics Lab](https://mocap.cs.cmu.edu/) via Bruce Hahne’s
[2010 BVH conversion](https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871/data).
See the [conversion notes](https://github.com/una-dinosauria/cmu-mocap/blob/09a07f54f3bbb58797325f009282d0b2048a2871/READMEFIRST.txt).
Put those five BVH files in one directory and run the fitter to reproduce the tables.

```powershell
python src/walker_retarget.py path/to/bvh
```

The fitter detects heel strikes, aligns the paths, pairs opposite footfalls
and removes marker chatter. It solves a closed cycle for both legs together
in metres, with a moving heel and toe pivot and continuous pelvis velocity.
The playback step rate and the world-space floor displacement share one clock.
