"""Installation datums, fabricated structural sections and apron slab."""

from aero_skin import *


WIDTH = 23.76
APERTURE = 15.624
FRONT = 20.513
BACK = -39.127
CROWN = 20.631
HIGH = 11.317
GANTRY = 10.187
RIBS = np.linspace(BACK + 0.579, FRONT - 0.447, 13)
PITCH = float(RIBS[1] - RIBS[0])


def finish(code, metallic=0.631, rough=0.39, style=0.0, scale=1.0):
    return mat(code, metallic, rough, 0.0, 0.0, 341, style, scale)


def paint(code, metallic=0.141, rough=0.472, pattern=0.0):
    return mat(code, metallic, rough, 0.012, 0.0, 342, pattern)


def source(code, energy, group=0.0):
    return mat(code, 0.19, 0.261, energy, 0.0, 343, group)


flooring = mat("444e5c", 0.363, 0.309, 0.0, 0.0, 340)
tarmac = mat("565452", 0.097, 0.787, 0.0, 0.0, 340, 1.0)
sheet = finish("5c6e7c")
cool = finish("9aa7ad", 0.497, 0.371)
panel_blue = finish("304660", 0.513, 0.383)
soffit = finish("293749", 0.626, 0.432)
inkblue = finish("121e2c", 0.651, 0.436)
beams = finish("53616f", 0.68, 0.321)
decking = finish("758091", 0.747, 0.332)
stainless = finish("a1aeb7", 0.826, 0.267, 1.0)
work = finish("184477", 0.517, 0.329)
bronze_line = finish("a06738", 0.819, 0.31, 1.0)
oxide = finish("383e48", 0.416, 0.63)
asphalt = finish("41454d", 0.117, 0.839)
enamel = finish("cbd1d2", 0.193, 0.363)
warning = finish("e98b27", 0.317, 0.356)
livery = finish("c5a147", 0.413, 0.391)
navy = finish("0d3264", 0.241, 0.316)
nitrile = finish("0f151c", 0.111, 0.681)
close_red = finish("aa3026", 0.211, 0.395)
membrane = mat("283e51", 0.581, 0.151, 0.0, 0.0, 345)
honey = source("ffac51", 4.31)
dawn = source("ffbd73", 3.014, 1.0)
work_light = source("c5e0ff", 5.273)
cool_light = source("7dbbff", 3.741)
status = source("56d9ff", 3.917)
strobe = source("ff4223", 12.46, 2.0)
caution = source("ff9818", 9.713, 2.0)
exit_lamp = source("98fdba", 3.697, 3.0)
apron_strip = source("ffb047", 5.191, 4.0)
mark_white = paint("d9dacf")
mark_gold = paint("e2a233")
mark_red = paint("b02a24")
black_strip = paint("161a1c")
grey_mark = paint("81919a")
glazed = mat("486674", 0.488, 0.139, 0.0, 0.0, 345, 1.0)


def station(a, b, start=0.0):
    """Unit frame with local +X along the structural member."""
    x = unit(v(b) - v(a))
    up = v([0.0, 1.0, 0.0]) if abs(x[1]) < 0.98 else v([0.0, 0.0, 1.0])
    z = unit(np.cross(x, up))
    y = np.cross(z, x)
    pose = T(mix(v(a), v(b), start))
    pose[:3, :3] = np.column_stack((x, y, z))
    return pose


def girder(s, m, length, height, width, coat=beams):
    s.add(cube(0.0), m @ S(length, height * 0.937, width * 0.119), coat)
    for k in (-1, 1):
        s.add(cube(0.0), m @ T(0.0, height * 0.464 * k) @ S(length, height * 0.073, width), coat)


def brace(s, poses, a, b, w, d, surf):
    s.add(cube(0.0), poses @ bar(a, b, w, d), surf)


def pipes(s, poses, a, b, r, surf=titanium, sub=12):
    s.add(drum(sub, 0.0), poses @ bar(a, b, r), surf)


def chromatic_panels(s, poses, width, height, depth, base=sheet):
    # Factory modules are folded, flanged and fixed to the same rail.
    s.add(cube(0.008, 1), poses @ S(width, height, depth), base)
    s.add(
        cube(0.0),
        poses @ T(0.0, 0.0, depth * 0.53) @ S(width * 0.953, height * 0.953, depth * 0.073),
        soffit,
    )
    s.add(
        cube(0.008, 1),
        poses @ T(0.0, 0.0, depth * 0.587) @ S(width * 0.913, height * 0.943, depth * 0.114),
        base,
    )


def guard(s, base, length, height=1.073, pitch=1.297, radius=0.027, coat=warning):
    m = v(base).reshape(-1, 4, 4)
    for y in (height * 0.531, height):
        pipes(s, m, (-0.5 * length, y, 0.0), (0.5 * length, y, 0.0), radius, coat, 9)
    n = ceil(length / pitch) + 1
    x = np.linspace(-0.493 * length, 0.493 * length, n)
    t = m[:, None] @ series(np.column_stack((x, x * 0.0, x * 0.0)))[None]
    pipes(s, t.reshape(-1, 4, 4), (0.0, 0.0, 0.0), (0.0, height, 0.0), radius, coat, 9)
    s.add(cube(0.0), m @ T(0.0, 0.061, 0.0) @ S(length, 0.117, 0.037), coat)


def louvre(s, base, width, height, n=14):
    s.add(cube(0.0), base @ S(width, height, 0.047), graphite)
    ys = np.linspace(-0.46 * height, 0.46 * height, n)
    m = v(base).reshape(-1, 4, 4)
    t = m[:, None] @ series(np.column_stack((ys * 0.0, ys, ys * 0.0 + 0.021)))[None]
    s.add(
        cube(0.0),
        t.reshape(-1, 4, 4) @ X(-0.537) @ S(0.957 * width, 0.607 * height / n, 0.059),
        sheet,
    )


def floor(s):
    # The upper contact plane is exactly DECK for the loaded tyres.
    s.box((0.0, DECK - 0.163, -8.798), (67.4, 0.326, 64.273), flooring, 0.0)
    s.box((0.0, DECK - 0.231, 154.394), (2187.0, 0.421, 713.611), tarmac, 0.0)
    for k in (-1, 1):
        for x, w, color in [
            (9.184, 0.114, mark_gold),
            (9.443, 0.044, mark_gold),
            (13.641, 0.107, mark_white),
            (18.66, 0.111, mark_red),
        ]:
            s.box((x * k, DECK + 0.0018, -9.443), (w, 0.0027, 58.467), color, 0.0)
        # Recessed drain channels and removable gratings.
        for x0 in (8.716, 18.271):
            x = x0 * k
            s.box((x, DECK + 0.0031, -9.447), (0.263, 0.0071, 58.431), inkblue, 0.0)
            for sign in (-1, 1):
                s.box(
                    (x + sign * 0.129, DECK + 0.0061, -9.447),
                    (0.017, 0.0041, 58.431),
                    stainless,
                    0.0,
                )
            z = np.arange(-38.497, 19.727, 0.084)
            m = series(np.stack((z * 0.0 + x, z * 0.0 + DECK + 0.008, z), axis=-1))
            s.add(cube(0.0), m @ S(0.239, 0.0037, 0.047), decking)
        for t in (11.611, -11.71):
            s.box((k * 11.439, DECK + 0.0031, t), (4.247, 0.0037, 0.11), mark_white, 0.0)
            s.box((k * 13.462, DECK + 0.0031, t + 0.037), (0.147, 0.0037, 0.361), mark_white, 0.0)
    z = np.arange(-37.417, 19.843, 3.073)
    p = series(np.stack((z * 0.0, z * 0.0 + DECK + 0.00191, z), axis=-1))
    s.add(cube(0.0), p @ S(0.107, 0.0031, 1.611), mark_gold)
    for z, span in ((6.182, 0.936), (-2.669, 4.619), (10.343, 1.421), (-9.917, 1.421)):
        for k in (-1, 1):
            s.box((k * (span + 0.497), DECK + 0.0029, z), (0.987, 0.0033, 0.0747), mark_gold, 0.0)
            s.box((k * span, DECK + 0.0031, z), (0.073, 0.0047, 0.874), mark_gold, 0.0)
    # Anchor wells in the slab, recessed brass cap and a witness cross.
    x, z = np.meshgrid(np.arange(-17.51, 17.738, 3.87), np.arange(-33.17, 16.801, 4.613))
    p = series(np.stack([x.ravel(), x.ravel() * 0.0 + DECK + 0.0017, z.ravel()], axis=-1))
    s.add(drum(20, 0.014), p @ S(0.127, 0.004, 0.127), inkblue)
    s.add(wheel(0.661, 20), p @ T(0.0, 0.002) @ S(0.107, 0.005, 0.107), stainless)
    s.add(cube(0.0), p @ T(0.0, 0.004) @ S(0.027, 0.009, 0.176), bronze_line)
    # Keep-out hatch at the moving gate, followed by four parallel steel
    # tracks. One sill channel is directly below each telescoping leaf.
    x = np.arange(-APERTURE, APERTURE, 0.537)
    p = series(np.stack([x, x * 0.0 + DECK + 0.0024, x * 0.0 + FRONT - 0.981], axis=-1))
    s.add(cube(0.0), p @ Y(0.543) @ S(0.192, 0.004, 0.747), mark_gold)
    for j in range(4):
        z = FRONT + 0.527 * j
        s.box((0.0, DECK + 0.005, z), (69.0, 0.017, 0.197), graphite, 0.0)
        for k in (-1, 1):
            s.box((0.0, DECK + 0.016, z + 0.069 * k), (69.0, 0.017, 0.022), nickel, 0.0)
        s.box((0.0, DECK + 0.027, z), (69.0, 0.019, 0.051), brushed, 0.0)
    # Exterior edge lines, centreline and in-pavement taxiway lights.
    for k in (-1, 1):
        s.box((k * 12.166, DECK - 0.019, 121.413), (0.153, 0.0067, 196.431), mark_white, 0.0)
        z = np.arange(24.741, 215.314, 5.183)
        p = series(np.stack([z * 0.0 + k * 13.337, z * 0.0 + DECK - 0.013, z], axis=-1))
        s.add(drum(14, 0.03), p @ S(0.157, 0.044, 0.157), graphite)
        s.add(drum(16, 0.05), p @ T(0.0, 0.064) @ S(0.096, 0.126, 0.096), apron_strip)
    z = np.arange(23.857, 223.41, 3.073)
    s.add(
        cube(0.0),
        series(np.stack([z * 0.0, z * 0.0 + DECK - 0.017, z], axis=-1)) @ S(0.107, 0.007, 1.611),
        mark_gold,
    )
