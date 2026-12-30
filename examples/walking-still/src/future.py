"""Walking Still, chapters 30-33. The crossing, the new shore, the unfolding road,
and the mirror. Metres, +X along the walk, +Y up, +Z towards the tracking dolly.
"""

from math import sin
from monument.space import T, mix, smooth, v
from score import BY_NAME, travel

# A continuous boulevard in the second city, split for camera and lighting.
# Zero is the crest of the hill. The water and architecture share this origin.
STATIONS = {
    name: travel(BY_NAME[name].time) - travel(BY_NAME["city"].time)
    for name in ("street", "city", "bridge", "ring", "meadow")
}


def build(s, name):
    from future_joins import mark, rise
    from future_city import shoreline
    from future_bridge import span, looking_glass

    # Everything on the shore shares one travelling coordinate, including
    # the assembly machines, the street furniture and the glass itself.
    with s.scope(lambda c: T(-c.future), parent=0):
        if name in {"street", "city"}:
            from future_rain import crossing

            with s.scope(T(STATIONS["street"])):
                first = len(s.items)
                crossing(s)
                mark(s, first, -93.0)
        shoreline(s, name)
        if name != "street":
            with s.scope(T(STATIONS["bridge"])), s.scope(rise(110.73, 113.62, 33.0)):
                span(s)
        if name in {"bridge", "ring"}:
            with s.scope(T(STATIONS["ring"])), s.scope(rise(124.37, 125.26, 5.3)):
                looking_glass(s)
        if name == "ring":
            from landfall import knoll

            with s.scope(T(STATIONS["meadow"])):
                first = len(s.items)
                knoll(s)
                mark(s, first, -94.0)


def rig(c):
    from future_joins import daylight

    c.future = c.travel - travel(BY_NAME["city"].time)
    c.span = c.future - STATIONS["bridge"]
    c.aux[5] = [c.future - STATIONS[key] for key in ("street", "bridge", "ring", "meadow")]
    if c.t <= 104.0:
        _rain(c)
        return
    _sunrise(c)
    if c.t < 106.69:
        from copy import copy

        old = copy(c)
        old.light, old.aux = list(c.light), c.aux.copy()
        _rain(old)
        daylight(c, old, smooth(106.69, 104.0, c.t))
    if c.t > 131.96:
        import beyond

        land = type(c)(BY_NAME["meadow"], c.t, c.ar)
        beyond.rig(land)
        daylight(c, land, smooth(131.96, 133.27, c.t))


def _rain(c):
    x = c.future - STATIONS["street"]
    dawn = smooth(99.75, 105.74, c.t)
    c.sun = (1, 0.149, 0.074)
    c.key = mix(v([0.163, 0.547, 1.31]), v([6.64, 2.381, 0.569]), dawn)
    c.horizon = mix(v([0.021, 0.073, 0.147]), v([1.06, 0.431, 0.163]), dawn)
    c.sky = mix(v([0.004, 0.031, 0.079]), v([0.107, 0.153, 0.35]), dawn)
    c.fog = mix(v([0.018, 0.073, 0.143]), v([0.293, 0.181, 0.231]), dawn)
    c.sunSize = 1.74 * dawn
    c.cloud = 1.21 - 0.049 * dawn
    c.density = 0.0207 - 0.0171 * dawn
    c.rays = 0.107 + 0.113 * dawn
    c.probe = (8, 0.137, 0.055)
    c.bloom = 0.984
    c.shadow = (0.7, 0.87, -0.85, 6.72)
    c.env = 0.517
    c.ambient = 0.647
    c.grit = 0.76
    c.contrast = 1.115
    c.exposure = 0.754 - 0.073 * dawn
    c.reflections = 0.96
    c.bounce = 0.617
    c.aux[1] = [c.future, dawn, 0.0, 0.0]

    # Practical lights share their stage coordinates with the lens streaks.
    # The pair on the left pick out the sole at the start of the crossing.
    c.lamp(2, (1.037 - x, 0.62, -3.73), (6.4, 18.4, 26.7), 0.13, 0.103)
    c.lamp(3, (5.186 - x, 0.62, -4.43), (21.2, 9.77, 3.1), 0.122, 0.087)
    c.lamp(4, (13.77 - x, 4.8, -2.44), (67.0, 28.0, 9.7), 0.41, 0.033)
    c.lamp(5, (8.98 - x, 4.87, 2.81), (19.0, 38.0, 63.0), 0.71, 0.021)


def _sunrise(c):
    x = c.future
    crest = smooth(105.4, 110.1, c.t)
    # One sun crosses the towers. The cloud shadow traverses the camera
    # during the helmet close-up. The last arch lifts it off the valley.
    storm = smooth(111.63, 117.51, c.t)
    clear = smooth(125.83, 130.61, c.t)
    shade = storm * (1.0 - clear)
    finale = smooth(127.25, 133.43, c.t)
    meadow = smooth(131.39, 133.47, c.t)

    def light(sunrise, shadow, evening, field):
        return mix(mix(mix(v(sunrise), v(shadow), storm), v(evening), clear), v(field), meadow)

    c.sun = (
        mix(0.963, 0.23, crest),
        0.149 + 0.032 * crest + 0.46 * finale,
        mix(0.074, -0.951 + 0.131 * finale, crest),
    )
    c.key = light(
        [6.64 + 1.47 * crest, 2.38 + 1.06 * crest, 0.569 + 0.77 * crest],
        [2.83, 4.761, 5.34],
        [8.36, 3.117, 0.918],
        [6.43, 3.83, 1.62],
    )
    c.horizon = light(
        [1.06, 0.431, 0.163], [0.193, 0.437, 0.477], [0.837, 0.326, 0.18], [0.963, 0.674, 0.417]
    )
    c.sky = light(
        [0.107, 0.153, 0.35], [0.02, 0.108, 0.198], [0.123, 0.061, 0.197], [0.124, 0.317, 0.52]
    )
    c.fog = light(
        [0.358, 0.197, 0.197], [0.036, 0.153, 0.183], [0.317, 0.124, 0.157], [0.477, 0.533, 0.583]
    )
    c.density = 0.00206 + 0.00059 * shade - 0.00044 * finale
    c.sunSize = 1.716 - 0.371 * shade + 0.584 * meadow
    c.cloud = 1.161 + 0.137 * shade + 0.039 * clear
    c.rays = 0.127 - 0.071 * shade + 0.111 * meadow
    c.probe = (2, 0.299 - 0.143 * shade, 0.113 - 0.042 * shade)
    c.bloom = 0.897 - 0.073 * shade
    c.shadow = (0.61, 0.8, -0.65, 6.073)
    c.env = 0.589 - 0.059 * meadow
    c.ambient = 0.672 - 0.082 * shade - 0.192 * meadow
    c.exposure = 0.703 + 0.043 * shade + 0.067 * meadow
    c.contrast = 1.117 - 0.043 * meadow
    c.bounce = 0.716
    c.reflections = 0.866
    c.grit = 0.714 - 0.094 * meadow
    c.aux[1] = [x, crest, finale, shade]
    if 110.28 < c.t < 114.636:
        # The return from the glazed towers warms his cheek and falls away
        # as he leaves the built terrace for the open span.
        glint = smooth(110.28, 112.07, c.t) * (1.0 - smooth(113.53, 114.636, c.t))
        if glint > 0.0:
            slide = smooth(111.29, 114.57, c.t)
            c.lamp(3, (1.13 - 1.11 * slide, 1.94, 0.985), v([1.62, 1.957, 2.51]) * glint, 0.594)
            c.lamp(4, (-0.86, 2.14, 0.36), v([0.951, 0.783, 0.713]) * glint, 0.71)
            c.lamp(5, (0.846, 1.147, 0.17), v([0.338, 0.193, 0.109]) * glint, 0.531)
    if 114.64 <= c.t < 124.71:
        # The welding head chases the next gap in the top flange.
        active = smooth(0.04, 0.85, c.span) * smooth(12.74, 11.36, c.span)
        pulse = active * (0.877 + 0.114 * sin(83.0 * c.t) + 0.083 * sin(143.37 * c.t))
        c.lamp(2, (1.18, -0.07, -0.15), v([0.41, 3.24, 6.46]) * pulse, 0.116, 0.175)
        c.lamp(3, (0.79, 0.29, -0.59), v([6.86, 1.53, 0.16]) * pulse, 0.173, 0.058)
    if c.t >= 124.71:
        from future_orbit import berth

        c.lamp(
            2,
            (4.38 - (x - STATIONS["ring"]), 1.73, -1.27),
            v([4.37, 2.47, 1.26]) * smooth(124.71, 125.44, c.t),
            0.52,
            0.023,
        )
        chase = smooth(129.43, 130.07, c.t)
        traveller = berth(c.t)[:3, 3] - v([x, 0.0, 0.0])
        c.lamp(3, traveller, v([214.0, 113.0, 36.0]) * chase, 3.17, 0.097 * chase)
    # A bronze jamb rakes across his cheek, opposite the cool glow of
    # the rising shutter. Catch the new profile before its double appears.
    if 124.42 < c.t < 126.61:
        skim = smooth(124.42, 124.85, c.t) * smooth(126.61, 125.67, c.t)
        c.lamp(4, (0.952, 1.71, -0.62), v([11.46, 4.35, 1.32]) * skim, 0.318)
        c.lamp(5, (-1.174, 0.817, -0.573), v([1.13, 7.92, 12.41]) * skim, 0.521)
