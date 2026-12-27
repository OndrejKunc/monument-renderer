"""Launch surroundings and ground, authored for the low morning sun."""

from shore_port import campus
from shore_woods import vegetation
from shore_site import site, grade, lanes, junctions
from shore_service import service


def install(s):
    previous = s.parent
    s.under(0)
    plan = site()
    cast = vegetation(s, plan)
    grade(s, plan, cast)
    lanes(s, plan, cast)
    junctions(s, plan, cast)
    campus(s)
    service(s, plan)
    s.under(previous)
    return s
