"""West side of the border. The same geometry spans all five beats."""

from edit import Shot
from abbey_east import berlin, breakwater

cut_f = (
    [
        Shot(44.08, "divide", berlin, breakwater, 11),
        Shot(45.16, "berlin", berlin, breakwater, 9),
        Shot(46.31, "cement", berlin, breakwater, 10),
        Shot(47.24, "fracture", berlin, breakwater, 13, 0.64),
        Shot(47.805, "freedom", berlin, breakwater, 11, 0.59),
    ],
    48.65,
)
