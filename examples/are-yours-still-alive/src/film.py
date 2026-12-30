"""The camera score. Frame numbers are absolute and the upper bound is exclusive."""
from stage import CACHE, FPS, SCORE, SHADERS, SOURCE, ASSETS, setup, surfaces
from dataclasses import dataclass, replace
from functools import lru_cache
import csv
import numpy as np
from importlib import import_module

from monument.engine import Projector
from monument.program import Program
from monument.sequence import sample_state
from ending import CUT, END_TIME, START, performance

END=round(END_TIME*FPS)
STAGES={'earth':'terra','archive':'craft','face':'mind'}
SHEETS={'archive':'borrowed','face':'borrowed','earth':'borrowed'}

@dataclass(frozen=True)
class Cut:
    first:int
    last:int
    name:str
    unit:str
    rig:str
    spp:int
    description:str

    @property
    def n(self):
        return self.last-self.first

    @property
    def stage(self):
        return STAGES.get(self.unit,self.unit)

    @property
    def module(self):
        return SOURCE/(SHEETS.get(self.unit,self.unit)+'.py')

    def department(self):
        setup()
        return import_module(self.module.stem)

    def state(self,i,ar,phase=0):
        scene=self.department()
        cam=getattr(scene,self.rig)
        return sample_state(self.first,self.last,i,phase,ar,fps=FPS,
                            shutter=getattr(scene,'SHUTTER',{}).get(self.rig,.435),
                            name=self.name,rig=cam,factory=scene.Camera,pulse=pulse)

class Answer(Cut):
    """Resample the 3D performance at every shutter sample, including the lips."""
    def state(self,i,ar,phase=0):
        scene=self.department()
        def play(c):
            c.t=performance(c.t)
            c.pulse=pulse(c.t)
            getattr(scene,self.rig)(c)
        return sample_state(self.first,self.last,i,phase,ar,fps=FPS,
                            shutter=getattr(scene,'SHUTTER',{}).get(self.rig,.435),
                            name=self.name,rig=play,factory=scene.Camera)

def edit():
    with (SCORE/'monument.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    marks=[int(row['frame']) for row in rows]+[END]
    cuts=[Cut(a,b,row['shot'],row['unit'],row['rig'],int(row['spp']),row['direction'])
          for a,b,row in zip(marks,marks[1:],rows)]
    assert cuts[0].first==0 and all(q.n>0 and q.spp>0 and q.name.isidentifier() for q in cuts)
    assert len({q.name for q in cuts})==len(rows)
    answer,black=cuts[-2:]
    assert (answer.first,black.first)==(round(START*FPS),round(CUT*FPS))
    cuts[-2]=Answer(**vars(answer))
    return cuts

@lru_cache(1)
def envelope():
    """A single 200 Hz curve drives lighting and facial expression."""
    return np.load(ASSETS/'light.npy',allow_pickle=False)

def pulse(t):
    m=envelope()
    k,d=divmod(t*200,1)
    j=min(len(m)-2,max(0,int(k)))
    return float(m[j]*(1.-d)+m[j+1]*d)

# Retain the original insertion order for shared declarations and fragments.
LAYERS={
    'earth':(
    ),
    'archive':(
        'craft_crown_lens',
        'craft_crown_rotunda_lens',
        'craft_crown_surface',
        'craft_geo',
        'craft_lander_surface',
        'craft_lens',
        'craft_loom_surface',
        'craft_mantle_surface',
        'craft_mare_surface',
        'craft_massif_surface',
        'craft_memory_geo',
        'craft_memory_surface',
        'craft_photons_geo',
        'craft_photons_surface',
        'craft_standard_surface',
        'craft_surface',
        'craft_tailor_surface',
        'craft_wing_geo',
        'craft_wing_surface',
        'craft_writer_surface',
        'star_aurora_lens',
        'mind_geo',
        'mind_surface',
        'mind_pilot_surface',
        'mind_wake_geo',
        'mind_wake_surface',
    ),
    'face':(
        'mind_eye_geo',
        'mind_eye_lens',
        'mind_eye_surface',
        'mind_geo',
        'mind_neuron_geo',
        'mind_neuron_lens',
        'mind_neuron_surface',
        'mind_palm_geo',
        'mind_palm_lens',
        'mind_palm_surface',
        'mind_pilot_surface',
        'mind_regard_lens',
        'mind_surface',
        'mind_tree_geo',
        'mind_tree_lens',
        'mind_tree_surface',
        'mind_wake_geo',
        'mind_wake_surface',
    ),
}

def files_for(unit):
    if unit in STAGES:
        for name in LAYERS[unit]:
            yield SHADERS/(name+'.wgsl')
    else:
        yield from sorted(SHADERS.glob('ether_*.wgsl'))
    yield from sorted(SHADERS.glob(unit+'_*.wgsl'))

def program(unit):
    setup()
    if unit in STAGES:
        from engine import film_program
        base = replace(film_program(), material_library=surfaces)
    else:
        base = Program(folder=SHADERS,
                       paint=(0,1,2,3,4,5,11,14,15), light=(0,4,5,8,9,10,11))
    return base.with_modules(files_for(unit))

def projector(unit,w,h,shadow):
    return Projector(w,h,shadow,program=program(unit),cache=CACHE)
