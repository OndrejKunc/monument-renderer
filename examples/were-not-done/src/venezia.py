"""Venice. Morning on the basin to the gilt vane at dusk.

The chapter stays on its original 60 fps boundaries. For geographic
sources and publication credits see assets/lagoon-credits.md.
"""

from edit import Shot
from lagoonstage import squero, venice, rooftop, serene

cut_n = (
    [
        Shot(69.69, "ferro", squero, serene, 12),
        Shot(70.596, "lagoon", venice, serene, 11),
        Shot(72.041, "piazza", rooftop, serene, 10),
        Shot(72.991, "dusk", rooftop, serene, 10),
    ],
    74.12,
)
