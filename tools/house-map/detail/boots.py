import numpy as np

from .bake import Mesh, Stamp, View, curve, near, rgb, save, sheet, smooth, tube, within

AROUND = 40
STEPS = np.linspace(0, 2 * np.pi, AROUND, endpoint=False)
RIDING = [
    (1.6, 0.8, 28.4, 4.2, 1), (3, 0.4, 28.7, 4.6, 1), (4.8, 0.3, 27.6, 4.6, 1), (6.2, 0.4, 24.8, 4.4, 0.9), (7.6, 0.6, 21.4, 4.15, 0.75), (9.2, 0.8, 18, 3.85, 0.5),
    (11, 1.1, 15, 3.6, 0.25), (13.5, 1.5, 12.9, 3.55, 0.1), (17, 1.5, 12.4, 3.8, 0), (22, 1.2, 13, 4.4, 0), (29, 0.9, 14.2, 5, 0), (35, 0.8, 14.7, 5.1, 0), (39.5, 0.8, 14.8, 5.1, 0),
]
HIKING = [
    (2.6, 0.5, 28.6, 4.7, 1), (4, 0.2, 29, 5, 1), (6, 0.1, 28.6, 5, 1), (7.6, 0.1, 27, 4.9, 0.95), (9, 0.2, 24.4, 4.7, 0.85), (10.4, 0.3, 21.6, 4.5, 0.65),
    (12, 0.5, 18.6, 4.3, 0.4), (14, 0.6, 15.6, 4.2, 0.2), (16.4, 0.3, 13.4, 4.2, 0), (18.6, 0.1, 12.6, 4.3, 0), (19.6, 0.5, 12.2, 3.9, 0),
]
EGO, NOMAD = Stamp("EGO7", "arialbd.ttf"), Stamp("NOMAD", "ariblk.ttf")


def footprint(share):
    line = np.array([(0, 0), (0.03, 0.42), (0.1, 0.7), (0.22, 0.8), (0.42, 0.74), (0.6, 0.93), (0.74, 1), (0.86, 0.86), (0.95, 0.56), (0.985, 0.3), (1, 0)])
    return np.interp(share, line[:, 0], line[:, 1])


def ring(level, x, grow=0.0, side=1):
    z, back, front, half, foot = level
    share = (1 + np.sin(STEPS)) / 2
    plan = footprint(share)
    wide = foot * plan + (1 - foot) * np.abs(np.cos(STEPS))
    lean = 0.5 * foot * np.clip(share - 0.55, 0, 1) * -side
    return [(x + np.sign(c) * w * (half + grow) + bend, back - grow + (front - back + 2 * grow) * s, z) for c, w, s, bend in zip(np.cos(STEPS), wide, share, lean)]


def noise(where, size, seed):
    at = np.round(where / size).astype(np.int64) + 1000
    value = (at[:, 0] * 73856093) ^ (at[:, 1] * 19349663) ^ (at[:, 2] * 83492791) ^ seed
    return ((value * 2654435761) % 4294967296 / 4294967296)


def cloud(where, size, seed=1):
    base = np.floor(where / size)
    part = where / size - base
    part = part * part * (3 - 2 * part)
    total = np.zeros(len(where))
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                corner = np.array([i, j, k])
                weight = np.abs(1 - corner - part).prod(1)
                total += weight * noise((base + corner) * 1.0, 1, seed)
    return total


def put(color, hit, shade, strength=1.0):
    color[hit] = color[hit] * (1 - strength) + rgb(shade) * strength


def shine(color, normal, toward, power, sharp):
    toward = np.array(toward, float) / np.linalg.norm(toward)
    glow = np.clip(normal @ toward, 0, 1) ** sharp * power
    return color + (np.array([225, 228, 235]) - color) * glow[:, None]


def riding_paint(x, side, logo=False):
    def paint(where, normal):
        a, y, z = (where[:, 0] - x) * side, where[:, 1], where[:, 2]
        color = np.tile(rgb("#19191b"), (len(where), 1))
        color *= (0.94 + 0.12 * cloud(where * (1, 1, 0.35), 1.6, 5))[:, None]
        color = shine(color, normal, (side * 0.8, 0.5, 0.25), 0.2, 9)
        color = shine(color, normal, (-side * 0.6, 0.75, 0.2), 0.12, 12)
        put(color, near(np.array([(21.6, 9), (20.4, 6), (20, 3.4)]), y, z, 0.1) & (z > 3), "#0b0a0a")
        put(color, near(np.array([(15.6, 9.6), (12.5, 8), (9, 7.6), (7.6, 4), (7.4, 2)]), y, z, 0.09), "#0b0a0a")
        for step in range(5):
            put(color, (np.abs(z - 10.2 - 1.5 * step) < 0.18) & (y > 11) & (np.abs(a) < 1.9), "#0c0b0b")
        put(color, (np.abs(np.abs(a) - 2.2) < 0.1) & (y > 10.5) & (z > 8) & (z < 17.4), "#0c0b0b")
        put(color, (np.abs(np.abs(a) - 1.5) < 0.08) & (y < 6) & (z > 11), "#0c0b0b")
        back = (y < 5) & (z > 8.6)
        put(color, back & (np.abs(a) < 0.75), "#121112")
        put(color, back & (np.abs(a) < 0.3) & (z % 0.5 < 0.28), "#6b665f")
        guard = curve([(0, 9.4), (3, 9.6), (4.8, 7.6), (3.4, 4), (1, 2.9), (0, 2.8)])
        put(color, (y < 6) & within(guard, y + 0.2, z), "#222225")
        for step in range(4):
            put(color, (y < 2.4) & (np.abs(z - 4.4 - 1.1 * step) < 0.24) & (np.abs(a) < 1.5), "#0b0b0c")
        put(color, (a > 0) & ((y - 4) ** 2 + (z - 8.2) ** 2 < 0.16), "#a89a78")
        outer = a > 0
        flap = curve([(1, 37.6), (5, 36.6), (10, 34.6), (12.6, 38), (11, 42), (6.6, 43.6)], closed=False)
        put(color, outer & near(flap, y, z, 0.09) & (z > 34), "#0a0909")
        put(color, outer & ((y - 3.6) ** 2 + (z - 38.4) ** 2 < 0.2), "#b7a988")
        along = (8.8 - y) if side > 0 else (y - 5)
        if logo:
            put(color, outer & EGO.at(along / 3.8, (z - 36.8 - 0.12 * (y - 7)) / 1.1), "#b9b9b6")
        put(color, near(np.vstack([guard, guard[:1]]), y + 0.2, z, 0.09) & (y < 6), "#0a0a0b")
        put(color, z < 2, "#141415")
        return color

    return paint


def top_edge(row, x, side):
    result = []
    for px, py, _ in row:
        out = np.clip((px - x) * side / 5, -1, 1)
        rise = 6.4 * np.clip((out + 0.35) / 1.2, 0, 1) ** 1.2 * np.exp(-(((py - 8.6) / 5.2) ** 2))
        result.append((px + 0.05 * out * rise, py, 40.4 + rise))
    return result


def sole(x, side, z, tall, grow, color, low=0.0, high=1.0):
    shares = np.linspace(low, high, max(5, round(26 * (high - low))))
    half = (4.3 + grow) * footprint(np.clip(shares, 0.004, 0.996))
    bend = 0.5 * np.clip(shares - 0.55, 0, 1) * -side
    reach = 0.6 - grow + (28 + 2 * grow) * shares
    points = [(x + w + b, y) for w, b, y in zip(half, bend, reach)] + [(x - w + b, y) for w, b, y in zip(half, bend, reach)][::-1]
    return {"extrude": {"polygon": [[round(px, 2), round(py, 2)] for px, py in points], "height": tall}, "position": [0, 0, z], "color": color, "concave": True}


def cup(rows, x, colors, floor):
    parts = []
    for upper, lower, color in zip(rows, rows[1:], colors):
        mesh = Mesh()
        base = mesh.add([lower, upper], closed=True, flip=True)
        if color == colors[-1]:
            mesh.cap(base, AROUND, 0, (x, floor, lower[0][2]))
        parts.append(mesh.part(color, 80, lining=True))
    return parts


def tiles(box, x, wide, deep, tall):
    left, top = box
    w, h, f = round(deep * 11), round(tall * 10.8), 138
    return {
        "right": View((x + wide, deep, 0), (0, -deep, 0), (0, 0, tall), (left, top, w, h)),
        "left": View((x - wide, 0, 0), (0, deep, 0), (0, 0, tall), (left + w, top, w, h)),
        "back": View((x + wide, 0, 0), (-2 * wide, 0, 0), (0, 0, tall), (left + 2 * w, top, f, h)),
        "front": View((x - wide, deep, 0), (2 * wide, 0, 0), (0, 0, tall), (left + 2 * w + f, top, f, h)),
    }


def above_toes(views, x):
    half, low, high = 3.73, 1.5, 43.2
    size = (92, 410)
    return {
        **views,
        "back": View((x + half, 0, low), (-2 * half, 0, 0), (0, 0, high - low), (0, 0, *size)),
        "front": View((x - half, 29, low), (2 * half, 0, 0), (0, 0, high - low), (546, 0, *size)),
    }


def baked(mesh, views, page, name, paint, side):
    order = ("right", "left", "back", "front")
    if side > 0:
        for key in order:
            views[key].draw(page, mesh, paint, least=0.04 if key in ("right", "left") else 0.62, bleed=key in ("right", "left"))
        return [views[key].print(name, page, 40) for key in order]
    twin = {"right": "left", "left": "right"}
    drawn = {key: views[key].print(name, page, 40) for key in order}
    return [{**drawn[key], "area": drawn[twin.get(key, key)]["area"], "mirror": True} for key in order]


def logo(rows, x, side, box, page):
    rows = np.array(rows)
    good = (rows[0, :, 1] > 3) & (rows[0, :, 1] < 11) & ((rows[0, :, 0] - x) * side > 0)
    outer = rows[:, good]
    outer = outer[:, np.argsort(outer[0, :, 1])]
    low, high, back, front = 36.45, 38.2, 4.9, 8.9
    grid = []
    for z in np.linspace(low, high, 3):
        level = [[np.interp(z, outer[:, i, 2], outer[:, i, axis]) for axis in (0, 1)] for i in range(outer.shape[1])]
        out, along = np.array(level).T
        grid.append([(np.interp(y, along, out) + 0.05 * side, y, z) for y in np.linspace(back, front, 7)])
    mesh = Mesh()
    mesh.add(grid, flip=side < 0)
    view = View((x + side * 9, front if side > 0 else back, low), (0, side * (back - front), 0), (0, 0, high - low), box)
    view.draw(page, mesh, riding_paint(x, side, True))
    return mesh.part("#19191b", 70, prints=[view.print("riding-boots.webp", page, 20)])


def riding_boot(x, side, badge, page):
    rows = [ring(level, x, side=side) for level in smooth(RIDING, 26)]
    rows.append(top_edge(rows[-1], x, side))
    mesh = Mesh()
    mesh.add(rows, closed=True)
    prints = baked(mesh, above_toes(tiles((0, 0), x, 5.6, 29, 47), x), page, "riding-boots.webp", riding_paint(x, side), side)
    narrow = lambda row: [(x + (px - x) * 0.92, 7.7 + (py - 7.7) * 0.93, z) for px, py, z in row]
    inner = [[(px, py, z - 0.02) for px, py, z in narrow(rows[-1])], *(narrow(row) for row in rows[-3:-10:-2])]
    rim = Mesh()
    rim.add([rows[-1], inner[0]], closed=True)
    strap = Mesh()
    tube(strap, [(x + side * 1.4, 0.6, 40.6), (x - side * 0.8, 0.1, 39.8), (x - side * 2.6, -0.3, 37), (x - side * 3.6, -0.2, 34)], [(0.25, 1), (0.25, 1.1), (0.25, 1), (0.2, 0.7)], 8)
    return [
        mesh.part("#19191b", 70, prints=prints),
        logo([row for row in rows[:-1] if row[0][2] > 34], x, side, badge, page),
        *cup(inner, x, ("#a9743c", "#8a5e31", "#5d4022", "#2b1e12"), 7.7),
        rim.part("#151414", 30),
        strap.part("#121112", 50),
        sole(x, side, 1, 0.9, 0.25, "#141415"),
        sole(x, side, 0, 1.4, 0.15, "#111112", 0, 0.27),
        sole(x, side, 0.2, 0.9, 0.05, "#0f0f10", 0.5, 1),
    ]


GRAY_SIDE = curve([(9.2, 5.6, 1), (10, 8.6), (12.6, 10.2), (17, 9), (21.6, 6.6, 1), (17, 5), (12, 5)])
CUFF = curve([(0, 15.9, 1), (6, 15.4), (10, 16.8), (11.4, 20.4, 1), (0, 20.4, 1)])
BAND = curve([(0, 13.6, 1), (4, 13.4), (8, 15.6), (6, 15.9), (0, 15.9, 1)])
LACING = curve([(12.4, 18.6, 1), (13.4, 14.4), (17, 10.8), (22.4, 8.2), (25, 8.6, 1), (19, 14, 1), (14, 20, 1)])


def hiking_paint(x, side):
    def paint(where, normal):
        a, y, z = (where[:, 0] - x) * side, where[:, 1], where[:, 2]
        color = np.tile(rgb("#8d745b"), (len(where), 1))
        color *= (0.8 + 0.34 * cloud(where, 2.2) + 0.12 * noise(where, 0.16, 3))[:, None]
        dust = np.clip((7 - z) / 5, 0, 1)
        color += (rgb("#7a6650") - color) * (dust * 0.5)[:, None]
        put(color, near(np.array([(23.4, 8.4), (21.6, 6.4), (20.6, 3)]), y, z, 0.1), "#4e3f31")
        put(color, near(np.array([(8.6, 15.8), (9.6, 11), (8.6, 8), (7.2, 3)]), y, z, 0.08), "#5a4938")
        for step in range(5):
            put(color, (y < 3) & (np.abs(z - 6 - 1.3 * step) < 0.07) & (np.abs(a) < 3.6), "#6a5641")
        panel = within(GRAY_SIDE, y, z)
        put(color, panel, "#8d918f")
        put(color, panel & (np.abs((y + 0.7 * z) % 3 - 1.5) < 0.1), "#5e615f")
        put(color, near(np.vstack([GRAY_SIDE, GRAY_SIDE[:1]]), y, z, 0.1), "#5a4938")
        put(color, within(BAND, y, z), "#8b9095")
        put(color, within(CUFF, y, z), "#34322d")
        put(color, within(LACING, y, z) & (np.abs(a) < 3.3 + (z < 14) * 0.2), "#3e3a30")
        put(color, z < 3.2, "#4c4436")
        return color * (0.82 + 0.18 * np.clip(normal[:, 2] + 0.9, 0, 1))[:, None]

    return paint


def tongue(x):
    rows = []
    for y, z, wide in ((21, 9.4, 2.4), (18, 12.4, 2.7), (15.4, 15.6, 3), (14, 18.8, 3.3), (13.9, 21.4, 3.5), (14.3, 23, 3.3), (14.5, 23.7, 2.6)):
        rows.append([(x + wide * s, y - 0.55 * abs(s) ** 2 * 2, z - 0.4 * abs(s) ** 3) for s in np.linspace(-1, 1, 9)])
    front, back = Mesh(), Mesh()
    front.add(rows, flip=True)
    back.add([[(px, py - 0.9, pz) for px, py, pz in row] for row in rows])
    edge = Mesh()
    line = [row[0] for row in rows] + list(rows[-1][1:-1]) + [row[-1] for row in rows[::-1]]
    tube(edge, [(px, py - 0.45, pz) for px, py, pz in line], 0.55, 6)
    return front, back, edge


def tongue_paint(x):
    def paint(where, normal):
        a, z = where[:, 0] - x, where[:, 2]
        color = np.tile(rgb("#35332d"), (len(where), 1))
        patch = (np.abs(a) < 2.5) & (z > 17.6) & (z < 22.6)
        put(color, patch, "#94775b")
        color *= (0.85 + 0.3 * cloud(where, 1.1))[:, None]
        put(color, (a / 1.7) ** 2 + ((z - 20.2) / 1.1) ** 2 < 1, "#1b1b1a")
        put(color, NOMAD.at((a + 1.3) / 2.6, (z - 19.8) / 0.75), "#77736a")
        return color

    return paint


def laces(x, side):
    mesh = Mesh()
    spots = [(14.6 + 1.9 * i, 15.9 - 1.6 * i) for i in range(5)]
    for i, ((ya, za), (yb, zb)) in enumerate(zip(spots, spots[1:])):
        for sign in (1, -1):
            tube(mesh, [(x - sign * 2.5, ya, za - 0.1), (x - sign * 1, (ya * 2 + yb) / 3 + 0.35, (za * 2 + zb) / 3 + 0.6), (x + sign * 1, (ya + yb * 2) / 3 + 0.35, (za + zb * 2) / 3 + 0.6), (x + sign * 2.5, yb, zb - 0.1)], 0.2, 6)
    (y, z), (ya, za) = spots[-1], spots[0]
    tube(mesh, [(x - 2.5, y, z - 0.1), (x - 1, y + 0.3, z + 0.6), (x + 1, y + 0.3, z + 0.6), (x + 2.5, y, z - 0.1)], 0.2, 6)
    knot = (x, ya + 1, za + 0.9)
    for sign in (1, -1):
        tube(mesh, [(x + sign * 2.5, ya, za - 0.1), (x + sign * 1.2, ya + 0.6, za + 0.5), knot], 0.2, 6)
        loop = [knot, (x + sign * 1.4, ya + 1.7, za + 1.5), (x + sign * 3, ya + 1.9, za + 0.9), (x + sign * 3.5, ya + 1.8, za - 0.7), (x + sign * 2.5, ya + 1.9, za - 0.9), (x + sign * 1.1, ya + 1.7, za + 0.2), knot]
        tube(mesh, smooth(loop, 18), 0.19, 6)
        end = [knot, (x + sign * 0.8, ya + 2.1, za - 0.4), (x + sign * 1.5, ya + 3.4, za - 2.2), (x + sign * 1.9, ya + 5, za - 3.8)]
        tube(mesh, smooth(end, 10), 0.18, 6)
    tube(mesh, [(x - 0.6, ya + 1, za + 0.8), (x, ya + 1.3, za + 1), (x + 0.6, ya + 1, za + 0.8)], [0.32, 0.5, 0.32], 7)
    return mesh.part("#4b4b47", 60)


def hiking_boot(x, side, page):
    rows = [ring(level, x, side=side) for level in smooth(HIKING, 26)]
    mesh = Mesh()
    mesh.add(rows, closed=True)
    prints = baked(mesh, tiles((0, 0), x, 5.6, 29.4, 24), page, "hiking-boots.webp", hiking_paint(x, side), side)
    inner = [[(x + (px - x) * size, 6.4 + (py - 6.4) * size, z - drop) for px, py, z in rows[-1]] for drop, size in ((0, 1), (0.6, 0.86), (4, 0.8), (9, 0.8))]
    front, back, edge = tongue(x)
    face = View((x - 3.8, 25, 9), (7.6, 0, 0), (0, 0, 15), (930, 0, 94, 180))
    if side > 0:
        face.draw(page, front, tongue_paint(x))
    metal = []
    for step in range(5):
        for sign in (1, -1):
            metal.append({"cylinder": {"radius": 0.36, "height": 0.5}, "position": [round(x + sign * 2.6 - 0.36, 2), round(14.2 + 1.9 * step, 2), round(15 - 1.6 * step, 2)], "color": "#a7aaa8"})
    return [
        mesh.part("#8d745b", 70, prints=prints),
        *cup(inner, x, ("#5d5f54", "#45463e", "#1a1a17"), 6.4),
        front.part("#35332d", 80, lining=True, prints=[face.print("hiking-boots.webp", page, 30)]),
        back.part("#55574d", 80, lining=True),
        edge.part("#2b2a26", 60),
        laces(x, side),
        sole(x, side, 1.2, 2, 0.75, "#4c4436"),
        *[sole(x, side, 0, 1.4, 0.55, "#3a342a", low, low + 0.085) for low in (0, 0.105, 0.21, 0.42, 0.525, 0.63, 0.735, 0.84)],
        *metal,
        {"box": [1.4, 0.5, 3.4], "position": [round(x - 0.7, 2), -0.4, 14.4], "color": "#1c1c1a"},
    ]


def build():
    page = sheet(638, 512)
    riding = riding_boot(17.4, 1, (93, 2, 56, 24), page) + riding_boot(6, -1, (93, 28, 56, 24), page)
    save("riding-boots.webp", page)
    page = sheet(1024, 270)
    hiking = hiking_boot(6, -1, page) + hiking_boot(17.8, 1, page)
    save("hiking-boots.webp", page)
    return {
        "riding-boots": {"name": "Ego7 riding boots", "size": {"width": 23.4, "depth": 29, "height": 47}, "parts": riding},
        "mountain-boots": {"name": "Nomad hiking boots", "size": {"width": 23.8, "depth": 29.4, "height": 24}, "parts": hiking},
    }
