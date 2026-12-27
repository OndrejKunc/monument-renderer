"""Cantilever stands, spectators, timing suites and the pit lane."""

from apex_park import *
from city import banner


def part(mesh, cls):
    p = mesh.place(I)
    p.data[:, 6] = cls
    p.data[:, 8] = np.clip(0.431 + 0.349 * p.data[:, 1], 0.394, 1.0)
    return p


@lru_cache(None)
def fan(index):
    layers = []
    # Shared garment-space charts identify jeans, team colours, hair, face,
    # gloves and caps. The face is always well behind the safety fence.
    h = 0.0 if index not in (2, 7) else -0.121
    torso = lathe(
        [(0.139, 0.644), (0.19, 0.807), (0.171, 1.121), (0.223, 1.391), (0.096, 1.477)],
        7,
        smoothness=True,
    )
    layers.append(part(torso.place(T(y=h) @ S(1.121, 1.0, 0.809)), 0.0))
    for sign in (-1, 1):
        a = (sign * 0.139, 0.0, 0.017)
        b = (sign * 0.09, 0.86 + h, 0.0)
        layers.append(part(drum(5, 0).place(bar(a, b, 0.093)), 3.0))
    head = lathe(
        [(0.057, 1.446), (0.109, 1.51), (0.118, 1.641), (0.087, 1.722), (0.0, 1.757)],
        7,
        smoothness=True,
    )
    layers.append(part(head.place(T(0.0, h, 0.024) @ S(0.937, 1.0, 1.02)), 1.0))
    hairstyle = lathe(
        [(0.114, 1.627), (0.124, 1.693), (0.074, 1.758), (0.0, 1.774)], 7, smoothness=True
    )
    layers.append(
        part(hairstyle.place(T(0.0, h, 0.0) @ S(1.0, 1.0, 1.113)), 4.0 if index % 3 == 0 else 2.0)
    )
    if index % 3 == 0:
        layers.append(
            part(cube(0).place(T(0.0, 1.637 + h, 0.13) @ X(0.112) @ S(0.221, 0.031, 0.13)), 4.0)
        )
    for k in (-1.0, 1.0):
        root = (k * 0.193, 1.394 + h, 0.0)
        if index in (1, 6) or index == 3 and k > 0.0:
            middle = (k * 0.334, 1.67 + h, 0.03)
            wrist = (k * 0.421, 1.951 + h, 0.081)
        elif index == 5:
            middle = (k * 0.311, 1.367 + h, 0.291)
            wrist = (k * 0.113, 1.621 + h, 0.441)
        elif index in (4, 8):
            middle = (k * 0.304, 1.573 + h, 0.129)
            wrist = (k * 0.121, 1.893 + h, 0.231)
        else:
            middle = (k * 0.256, 1.079 + h, 0.027)
            wrist = (k * 0.237, 1.007 + h, 0.273)
        layers.append(part(drum(5, 0).place(bar(root, middle, 0.087)), 0.0))
        layers.append(part(drum(5, 0).place(bar(middle, wrist, 0.067)), 1.0 if index % 3 else 0.0))
        layers.append(part(cube(0).place(T(wrist) @ X(-0.21) @ S(0.109, 0.13, 0.101)), 1.0))
    if index == 6:
        layers.append(part(cube(0).place(T(0, 1.981 + h, 0.081) @ S(0.967, 0.116, 0.039)), 5.0))
    if index == 5:
        layers.append(part(cube(0).place(T(0, 1.632 + h, 0.441) @ S(0.241, 0.137, 0.061)), 3.0))
    return join(*layers)


def crowd(s, start, end, sign, rows):
    rng = np.random.default_rng(round(613 * end))
    swatches = (
        "0d2867",
        "ffffff",
        "b22221",
        "161d2e",
        "f2ce49",
        "e84816",
        "122c5a",
        "485c7b",
        "b8aea0",
        "71432b",
        "205791",
        "532f32",
    )
    palette = v([mat(z, 0.021, 0.68, 0.0, 0.084, 200) for z in swatches])
    u, k = np.meshgrid(np.arange(start + 0.422, end - 0.341, 0.683), np.arange(rows))
    pitch = (u - start) / 28.1
    keep = (abs(pitch - np.round(pitch)) > 0.027) & (rng.random(u.shape) > 0.043)
    u, k = u[keep], k[keep]
    amount = len(u)
    pos = sign * (18.21 + 0.811 * k)
    h = 1.534 + 0.451 * k
    base = basis(u + rng.uniform(-0.082, 0.082, amount), pos, h)
    # Face the track with a modest bias towards the approaching cars.
    m = base @ series(
        np.zeros((amount, 3)),
        rng.uniform(0.884, 1.119, amount),
        -sign * (pi / 2 + rng.uniform(-0.147, 0.513, amount)),
    )
    tone = rng.integers(len(palette), size=amount)
    blocks = np.sin((u - start) * 0.433 + 0.31 * k)
    tone = np.where(rng.random(amount) < 0.147, np.where(blocks > 0.0, 0, 2), tone)
    ink = palette[tone]
    ink[:, 8] = rng.uniform(0.0, tau, amount)
    ink[:, 9] = rng.uniform(0.781, 1.214, amount)
    motion = rng.uniform(0.0, 1.0, (amount, 4))
    kind = rng.integers(0, 9, amount)
    for i in range(9):
        j = kind == i
        s.add(fan(i), m[j], ink[j], extra=motion[j])


def tribune(s, start, end, sign):
    # Every tread follows the banking. The large cantilever is carried by
    # rear compression posts and triangulated trusses, not by the front lip.
    rows = 15
    for j in range(rows):
        x = 17.793 + j * 0.811
        y = 1.529 + j * 0.451
        course(
            s,
            start,
            end,
            [(sign * x, y - (1.771 if not j else 0.47)), (sign * x, y), (sign * (x + 0.824), y)],
            iron if not j else fence,
            1.71,
        )
    u = station(start, end, 7.23)
    rear = basis(u, sign * 30.317)
    s.add(cube(0.017, 1), rear @ T(y=5.981) @ S(0.451, 12.613, 0.416), concrete)
    s.add(cube(0), rear @ T(y=3.47, x=sign * 0.317) @ S(0.231, 7.317, 0.291), fence)
    s.add(cube(0), rear @ bar((0.0, 6.03, 0.0), (-sign * 4.067, 10.981, 0.0), 0.146, 0.146), alloy)
    course(s, start, end, [(sign * 30.471, -0.217), (sign * 30.471, 11.771)], navy, 1.633)
    # Folded metal roof and leading-edge strip lights.
    front = 16.09
    course(
        s,
        start - 0.69,
        end + 0.69,
        [
            (sign * front, 13.07),
            (sign * 30.741, 11.501),
            (sign * 30.741, 11.917),
            (sign * front, 13.476),
            (sign * front, 13.07),
        ],
        white_shell,
        1.57,
    )
    guide(
        s,
        start - 0.69,
        end + 0.69,
        sign * (front - 0.031),
        sign * (front - 0.031),
        12.741,
        13.58,
        navy,
    )
    guide(
        s,
        start - 0.69,
        end + 0.69,
        sign * (front - 0.047),
        sign * (front - 0.047),
        12.723,
        12.821,
        glow,
    )
    rib = basis(u, sign * front)
    s.add(cube(0), rib @ bar((0.0, 13.0, 0.0), (sign * 14.61, 11.391, 0.0), 0.141, 0.089), alloy)
    s.add(cube(0), rib @ bar((0.0, 12.73, 0.0), (sign * 14.61, 10.271, 0.0), 0.149, 0.119), fence)
    for j in range(10):
        x0 = 1.421 * j
        x1 = x0 + 1.421
        h0 = 12.981 - x0 * 0.11 if j % 2 == 0 else 12.739 - x0 * 0.168
        h1 = 12.981 - x1 * 0.11 if j % 2 else 12.739 - x1 * 0.168
        s.add(cube(0), rib @ bar((sign * x0, h0, 0.0), (sign * x1, h1, 0.0), 0.074, 0.083), alloy)
    for j in range(3):
        q = sign * (front + 3.717 * (j + 1))
        y = 12.241 - (j + 1) * 0.471
        guide(s, start, end, q, q + 0.237, y, y, ice)
    # Front walkway, intermittent aisle rails and flags bolted to the fascia.
    guard = basis(station(start, end, 3.713), sign * 17.651)
    s.add(drum(7, 0), guard @ T(y=1.919) @ S(0.039, 1.476, 0.039), alloy)
    for y in (1.747, 2.097, 2.647):
        guide(s, start, end, sign * 17.667, sign * 17.667, y, y + 0.047, alloy, 0.871)
    direction = (0, 5, 0, 3, 7, 0, 4, 0, 2, 9, 0, 5)
    for i, u0 in enumerate(np.arange(start + 7.13, end, 18.241)):
        y = 1.034
        g = s.parent
        s.under(s.group(basis(u0, 17.713 * sign, y) @ Y(-1.133 + 0.121 * sin(u0 * 0.036))))
        s.box((0.0, 0.186, 0.0), (0.217, 0.441, 0.214), fence, 0.0)
        banner(
            s,
            h=1.193 + 0.263 * (i % 3 == 1),
            height=4.841 + 0.657 * sin(u0),
            phase=1.047 * i,
            detail=0,
            rope=True,
            flag=direction[i % len(direction)],
        )
        s.under(g)
    crowd(s, start, end, sign, rows)


def pits(s, origin, slots):
    # Recessed garages, steel shutters, office galleries and equipment.
    pitch = 7.683
    centers = origin + pitch * np.arange(slots)
    boxes = basis(centers, 23.91)
    s.add(cube(0), boxes @ T(x=3.07, y=5.36) @ S(13.71, 10.96, pitch + 0.031), concrete)
    s.add(cube(0.014, 1), boxes @ T(x=-3.86, y=2.339) @ S(0.17, 4.683, 7.13), inlet)
    s.add(cube(0), boxes @ T(x=-4.856, y=4.749) @ S(2.31, 0.393, pitch), fence)
    s.add(cube(0), boxes @ T(x=-4.487, y=4.46) @ S(1.16, 0.19, 7.141), iron)
    s.add(cube(0), boxes @ T(x=-5.417, y=4.489) @ S(0.069, 0.077, 6.981), ice)
    for k in (-1.0, 1.0):
        s.add(cube(0), boxes @ T(x=-4.99, y=2.28, z=k * 3.613) @ S(2.114, 4.694, 0.33), alloy)
        s.add(
            cube(0.071, 1), boxes @ T(x=-5.98, y=2.382, z=k * 3.617) @ S(0.171, 4.94, 0.317), navy
        )
        # Repeated stacks of racing slicks and mobile tool chests in shadow.
        s.add(
            cube(0.061, 1), boxes @ T(x=-4.19, y=0.737, z=k * 2.514) @ S(0.773, 1.407, 1.578), iron
        )
        for j in range(5):
            s.add(
                cube(0),
                boxes @ T(x=-4.61, y=0.31 + j * 0.231, z=k * 2.514) @ S(0.071, 0.061, 1.421),
                alloy,
            )
        for j in range(3):
            s.add(
                drum(16, 0.067),
                boxes @ T(x=-4.431, y=0.177 + j * 0.354, z=k * 1.169) @ S(0.373, 0.347, 0.373),
                rubber,
            )
    s.add(cube(0.039, 1), boxes @ T(x=-5.767, y=5.321) @ S(0.711, 0.941, 7.68), navy)
    for i, u in enumerate(centers):
        glyph, w = legend(f"{i + 1:02d}", 0.017, 830, font)
        s.add(
            glyph,
            basis(u, 17.762, 5.313)
            @ Y(-pi / 2)
            @ S(0.793 / w, 0.534 / np.ptp(glyph.data[:, 1]), 0.033),
            white_shell,
        )
    for y in (6.882, 9.313):
        s.add(cube(0.009, 1), boxes @ T(x=-5.16, y=y) @ S(0.891, 2.714, 7.671), glass)
        for z in np.arange(-3.787, 3.8, 1.913):
            s.add(cube(0), boxes @ T(x=-5.691, y=y, z=z) @ S(0.17, 2.397, 0.084), alloy)
        s.add(cube(0), boxes @ T(x=-5.91, y=y + 0.876) @ S(0.11, 0.097, pitch), glow)
        s.add(
            cube(0), boxes @ T(x=-5.973, y=y + 1.204) @ S(1.611, 0.401, pitch + 0.057), white_shell
        )
    s.add(
        cube(0),
        boxes @ T(x=-4.31, y=10.981) @ Z(-0.071) @ S(6.14, 0.453, pitch + 0.147),
        white_shell,
    )
    for j in range(5):
        s.add(
            cube(0),
            boxes @ T(x=-6.271, y=10.718, z=-3.631 + 1.537 * j) @ Z(-0.071) @ S(2.57, 0.097, 0.083),
            fence,
        )
    s.add(cube(0.089, 1), boxes @ T(x=1.041, y=11.39) @ S(1.827, 1.061, 4.393), fence)
    tower = basis(centers[min(slots - 1, slots // 2 + 2)], 24.727)
    s.add(cube(0.077, 2), tower @ T(y=14.193) @ S(8.783, 7.481, 12.334), white_shell)
    for y in (12.817, 16.321):
        s.add(cube(0.076, 2), tower @ T(y=y) @ S(9.113, 2.441, 12.63), glass)
        s.add(cube(0.059, 2), tower @ T(y=y + 1.284) @ S(11.13, 0.321, 14.31), alloy)
        s.add(cube(0), tower @ T(x=-5.54, y=y + 1.197) @ S(0.091, 0.081, 13.34), glow)
    s.add(drum(18, 0), tower @ T(y=20.72) @ S(0.14, 6.386, 0.14), alloy)
    s.add(ball(11, 7), tower @ T(y=24.037) @ S(0.177), lit("ff3923", 7.4))
