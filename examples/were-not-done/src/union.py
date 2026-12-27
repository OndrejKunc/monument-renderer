"""Nine beats on Place Charles de Gaulle, between the axle and starting lights."""

from functools import partial
from edit import Shot
from etoile_gala import rally, gala

arch_view = partial(rally, mode="arch")
people = partial(rally, mode="people")
high = partial(rally, mode="high")
cut_p = (
    [
        Shot(76.771, "hoist", arch_view, gala, 11),
        Shot(77.347, "vault", arch_view, gala, 11),
        Shot(78.516, "voices", people, gala, 12),
        Shot(79.32, "avenue", rally, gala, 11),
        Shot(80.84, "standards", rally, gala, 12),
        Shot(81.641, "pride", people, gala, 12),
        Shot(82.841, "chorale", rally, gala, 10),
        Shot(83.858, "radial", high, gala, 10),
        Shot(84.906, "unity", high, gala, 11),
    ],
    86.955,
)
