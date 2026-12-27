"""Hermes II. A fictional European winged orbiter in a local metre frame.

+Z points toward the nose. The same structurally complete vehicle is used
for the ground sequence, launcher and free-flight views. In-flight operation
does not sample an image atlas or reserve any scene uniforms.
"""

from form import *
from aero_body import body
from aero_wing import wing
from aero_propulsion import propulsion, NOZZLES, AFT_HARDPOINTS, BELLY_HARDPOINTS
from aero_gear import gear


def shuttle(s, flight=False):
    start = len(s.items)
    body(s, flight)
    for k in (-1, 1):
        wing(s, k, flight)
    propulsion(s)
    gear(s, flight)
    # Merge identity-basis charts without disturbing the parent's other
    # geometry, draw ordering at material boundaries or moving hinge groups.
    packed = []
    buckets = {}
    for mesh, transform, surf, gid, extra in s.items[start:]:
        if transform is I and extra is None:
            key = (surf, gid)
            if key not in buckets:
                buckets[key] = []
                packed.append(key)
            buckets[key].append(mesh)
        else:
            packed.append((mesh, transform, surf, gid, extra))
    for i, record in enumerate(packed):
        if len(record) != 2:
            continue
        surf, gid = record
        chunks = buckets[record]
        obj = chunks[0] if len(chunks) == 1 else join(*chunks)
        packed[i] = (obj, I, surf, gid, None)
    s.items[start:] = packed
