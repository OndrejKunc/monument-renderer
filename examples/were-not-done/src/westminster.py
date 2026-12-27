"""The west bank unit shares one physical scene across three camera moves."""

from form import Scene
from abbey_tower import clock_tower
from abbey_palace import palace
from abbey_city import cityscape
from abbey_quay import embankment
from abbey_streets import parliament_street
from abbey_lights import barrage


def london(small=False):
    s = Scene(small)
    clock_tower(s)
    palace(s)
    cityscape(s)
    embankment(s)
    parliament_street(s)
    barrage(s)
    return s
