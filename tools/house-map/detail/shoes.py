import numpy as np

from .bake import Mesh, Stamp, View, curve, near, rgb, save, sheet, smooth, tube, within
from .boots import cloud, noise, put

AROUND = 48
SCRIPT = Stamp("Australian", "segoescb.ttf", 4)
PUMA, SOFTRIDE = Stamp("PUMA", "ariblk.ttf", 6), Stamp("SOFTRIDE", "bahnschrift.ttf")
SHARES, WIDTHS = smooth([(0, 0), (0.006, 0.2), (0.025, 0.4), (0.06, 0.56), (0.13, 0.66), (0.28, 0.67), (0.44, 0.72), (0.6, 0.9), (0.72, 1), (0.82, 0.97), (0.9, 0.82), (0.95, 0.63), (0.98, 0.42), (0.995, 0.2), (1, 0)], 160).T
TURNS = np.linspace(0, 2 * np.pi, AROUND, endpoint=False)
ALONG, ACROSS = (1 - np.cos(TURNS)) / 2, np.sin(TURNS)


def outline(long, half, back=0.0, grow=0.0):
    share = ALONG
    wide = np.interp(share, SHARES, WIDTHS)
    bend = -0.55 * np.clip(share - 0.5, 0, 1)
    return np.stack([np.sign(ACROSS) * wide * (half + grow) + bend, back - grow + (long + 2 * grow) * share], 1)


def weave(where, normal, fine):
    a, y, z = where.T
    level = np.abs(normal[:, 2]) > 0.55
    across = np.where(level, a, z)
    return np.sin(y * fine) * np.sin(across * fine) > 0.15


def closed(line):
    return np.vstack([line, line[:1]])


class Shoe:
    def __init__(self, image, long, half, floor, rim, throat, collar, puff):
        self.image, self.long, self.half, self.throat, self.collar, self.puff = image, long, half, throat, collar, puff
        self.floor, self.rim = np.array(floor, float).T, np.array(rim, float)

    def top(self, y):
        return np.interp(y, *self.floor)

    def half_open(self, y):
        return np.interp(y, self.rim[:, 0], self.rim[:, 1])

    def level(self, y):
        return np.interp(y, self.rim[:, 0], self.rim[:, 2])

    def base(self):
        edge = outline(self.long, self.half)
        return np.column_stack([edge, self.top(edge[:, 1])])

    def opening(self):
        y = self.collar + (self.throat - self.collar) * ALONG
        half = self.half_open(y)
        round_back = np.sqrt(np.clip(1 - (1 - np.clip((y - self.collar) / 3.4, 0, 1)) ** 2, 0, 1))
        round_front = np.sqrt(np.clip(1 - (1 - np.clip((self.throat - y) / 1.1, 0, 1)) ** 2, 0, 1))
        return np.column_stack([np.sign(ACROSS) * half * round_back * round_front, y, self.level(y)])

    def rows(self):
        base, rim = self.base(), self.opening()
        rows = []
        for turn in np.linspace(0, np.pi / 2, 13):
            over, up = 1 - np.cos(turn) ** 1.05, np.sin(turn) ** 0.92
            row = base.copy()
            row[:, :2] += (rim - base)[:, :2] * over
            row[:, 2] += (rim - base)[:, 2] * up
            swell = self.puff * np.sin(2 * turn)
            out = row[:, :2] - [0, self.long / 2]
            row[:, 0] += swell * np.sign(ACROSS) * np.abs(ACROSS) ** 0.5
            row[:, 1] -= swell * 0.6 * np.cos(TURNS) * (np.abs(out[:, 1]) > self.long * 0.3)
            rows.append(row)
        return np.array(rows)


def placed(points, side, x, y):
    points = np.array(points, float)
    return points * [side, 1, 1] + [x, y, 0]


def views(long, wide, tall, behind, down=0):
    side, deep, across = round(long * 14), round(tall * 14), round(2 * wide * 14)
    return {
        "top": ((-wide, long - behind, 40), (2 * wide, 0, 0), (0, -long, 0), (side, down, across, side)),
        "right": ((wide, long - behind, 0), (0, -long, 0), (0, 0, tall), (0, down, side, deep)),
        "left": ((-wide, -behind, 0), (0, long, 0), (0, 0, tall), (0, down + deep, side, deep)),
        "back": ((wide, -5, 0), (-2 * wide, 0, 0), (0, 0, tall), (side + across, down, across, deep)),
    }


def printed(shoe, rows, paint, color, faces, page, side, x, y, least, crease=60, finish=None):
    plain = Mesh()
    plain.add(rows, closed=True)
    if finish:
        finish(plain)
    at, across, up, box = faces["right"]
    drawn = {**faces, "outer": (at, across, up, (box[0], box[1] + 2 * box[3], *box[2:]))}
    if side > 0:
        for key, spec in drawn.items():
            View(*spec).draw(page, plain, lambda where, normal: paint(where, normal, key == "outer"), least=least.get(key, 0.05), bleed="top" not in faces or key == "top")
    mesh = Mesh()
    mesh.points = [tuple(point) for point in placed(plain.points, side, x, y)]
    mesh.quads = [quad[::side] for quad in plain.quads]
    mesh.triangles = [face[::side] for face in plain.triangles]
    prints = []
    for key, (at, across, up, box) in faces.items():
        twin = {"right": "left", "left": "outer"}.get(key, key) if side < 0 else key
        at = np.array(at, float)
        entry = View(at + [x, y, 0], across, up, drawn[twin][3]).print(shoe.image, page, 60)
        prints.append({**entry, "mirror": True} if side < 0 and key != "back" else entry)
    return mesh.part(color, crease, prints=prints)


def flipped(mesh, side, x, y):
    result = Mesh()
    result.points = [tuple(point) for point in placed(mesh.points, side, x, y)]
    result.quads = [quad[::side] for quad in mesh.quads]
    result.triangles = [face[::side] for face in mesh.triangles]
    return result


def lining(rim, floor, color, dark, side, x, y):
    parts = []
    middle = rim.mean(0)
    levels = [(0, 1.0), (0.12, 0.94), (-0.25, 0.86), (-1.6, 0.84), (-4.6, 0.86)]
    rows = []
    for drop, size in levels:
        row = rim.copy()
        row[:, :2] = middle[:2] + (rim[:, :2] - middle[:2]) * size
        row[:, 2] = np.maximum(rim[:, 2] + drop, floor)
        rows.append(row)
    cuff, inside = Mesh(), Mesh()
    cuff.add(rows[:4], closed=True)
    base = inside.add(rows[3:], closed=True)
    inside.cap(base, AROUND, 1, (*middle[:2], floor))
    return [flipped(cuff, side, x, y).part(color, 80, lining=True), flipped(inside, side, x, y).part(dark, 80, lining=True)]


def sole(shoe, levels, paint, color, faces, page, side, x, y, least):
    rows = []
    for z, grow, back in levels:
        edge = outline(shoe.long, shoe.half, grow=grow)
        lift = z(edge[:, 1])
        rows.append(np.column_stack([edge[:, 0], edge[:, 1] - back * np.clip(1 - edge[:, 1] / 5, 0, 1), lift]))
    def finish(mesh):
        mesh.cap(0, AROUND, 0, rows[0].mean(0), up=False)
        mesh.cap(0, AROUND, len(rows) - 1, rows[-1].mean(0))
    return printed(shoe, np.array(rows), paint, color, faces, page, side, x, y, least, 40, finish)


def lacing(shoe, spots, spread, size, color, bow, side, x, y):
    mesh, half = Mesh(), lambda at: shoe.half_open(at) + spread
    for i, (a, b) in enumerate(zip(spots, spots[1:])):
        for sign in (1, -1):
            over = 0.28 if sign > 0 else 0.16
            points = [(-sign * half(a), a, shoe.level(a) + 0.05), (-sign * half(a) * 0.45, a + (b - a) * 0.28, shoe.level(a) + 0.38 + over), (sign * half(b) * 0.45, a + (b - a) * 0.72, shoe.level(b) + 0.38 + over), (sign * half(b), b, shoe.level(b) + 0.05)]
            tube(mesh, smooth(points, 8), size, 6)
    last, first = spots[-1], spots[0]
    tube(mesh, smooth([(-half(last), last, shoe.level(last)), (-0.6, last + 0.1, shoe.level(last) + 0.45), (0.6, last + 0.1, shoe.level(last) + 0.45), (half(last), last, shoe.level(last))], 8), size, 6)
    knot = np.array([0, first + 0.5, shoe.level(first) + 0.75])
    for sign in (1, -1):
        tube(mesh, smooth([(sign * half(first), first, shoe.level(first)), (sign * half(first) * 0.5, first + 0.2, shoe.level(first) + 0.5), knot], 7), size, 6)
        loop = knot + bow * np.array([(0, 0, 0), (sign * 1.5, 0.5, 0.6), (sign * 3.1, 0.9, 0.1), (sign * 3.7, 1.3, -1), (sign * 2.8, 1.5, -0.9), (sign * 1.3, 0.9, 0), (0, 0, 0)])
        tube(mesh, smooth(loop, 18), size, 6)
        tail = knot + bow * np.array([(0, 0, 0), (sign * 1.1, 1.2, 0.1), (sign * 2.4, 2.4, -0.9), (sign * 3.2, 3.6, -2.5)])
        tube(mesh, smooth(tail, 10), size, 6)
    tube(mesh, [knot + (-0.45, 0, 0), knot + (0, 0, 0.12), knot + (0.45, 0, 0)], [0.24, 0.38, 0.24], 7)
    return flipped(mesh, side, x, y).part(color, 60)


def tongue(shoe, tip, half, thick, shares=(0, 1)):
    front, tall = shoe.throat, np.array(tip, float)
    rows = []
    for share in np.linspace(*shares, 9):
        at = front + 0.6 + (tall[0] - front - 0.6) * share
        rim = shoe.level(at)
        z = rim - 0.35 + share**3 * (tall[1] - rim + 0.35)
        wide = half * (0.8 + 0.35 * share) * (1 - 0.4 * max(0, share - 0.9) * 10)
        rows.append([(wide * s, at + 0.25 * s * s, z + 0.1 - 0.75 * share * abs(s) ** 2.4) for s in np.linspace(-1, 1, 9)])
    lower = [[(px, py - thick * 0.35, pz - thick) for px, py, pz in row] for row in rows]
    rings = [[*row, *under[::-1]] for row, under in zip(rows, lower)]
    mesh = Mesh()
    base = mesh.add(rings, closed=True, flip=False)
    mesh.cap(base, 18, 0, np.mean(rings[0], 0), up=False)
    mesh.cap(base, 18, 8, np.mean(rings[-1], 0) + (0, -0.12, 0.12))
    return mesh


def side_points(points, long, scale, ground):
    return [((long - (px - ground[0]) / scale), (ground[1] - py) / scale, *more) for px, py, *more in points]


def spot(points):
    return side_points(points, 29.4, 25, (15, 437))


AUSTRALIAN = Shoe(
    "runner.webp", 28.6, 4.35, [(0, 2.9), (8, 2.6), (18, 2.1), (24, 2.2), (28.6, 3.1)],
    [(0.5, 1.7, 10.6), (2, 2.4, 10.4), (4.5, 2.9, 9.1), (7.5, 3.1, 8.7), (10, 2.9, 9.8), (12.4, 2.35, 11.3), (14, 1.9, 10.8), (17, 1.65, 9), (20, 1.7, 7.3), (21.4, 1.5, 6.7)],
    21.4, 0.45, 0.32,
)
CAP = curve(spot([(0, 330, 1), (40, 300), (90, 300), (135, 312), (190, 328), (232, 345), (262, 385), (290, 412, 1), (0, 440, 1)]))
GUARD = curve(spot([(0, 300, 1), (55, 283), (110, 282), (180, 312), (228, 332), (262, 330), (252, 298), (222, 286), (272, 262), (296, 282), (332, 372), (300, 385, 1), (270, 440, 1), (0, 440, 1)]))
STRIP = curve(spot([(205, 268), (228, 236), (290, 200), (350, 140), (400, 118, 1), (472, 120, 1), (492, 165), (470, 192), (405, 196), (372, 196), (322, 232), (278, 262), (222, 272)]))
COLLAR = curve(spot([(398, 192, 1), (472, 188), (500, 150, 1), (640, 180, 1), (690, 240, 1), (640, 252), (592, 274), (520, 252), (470, 205)]))
WHITE = curve(spot([(655, 236, 1), (684, 190), (690, 120, 1), (780, 120, 1), (780, 262, 1), (694, 238)]))
HEEL = curve(spot([(505, 390, 1), (545, 372), (590, 296), (602, 272, 1), (694, 238), (780, 262, 1), (780, 400, 1)]))
FOXING = curve(spot([(268, 376, 1), (420, 342), (560, 306), (580, 312), (545, 372), (505, 390, 1), (290, 420, 1)]))
STRIPE = np.array(spot([(332, 236), (378, 206), (472, 324), (412, 336)]))


def stitched(color, shape, y, z, wide=0.05, dash=0.42):
    line = closed(shape)
    put(color, near(line, y, z, 0.07), "#4b4740", 0.55)
    put(color, near(line, y, z, wide) & ((y * 0.8 + z) % dash < dash * 0.62), "#cfc6b2")


def australian(where, normal, twin=False):
    a, y, z = where.T
    color = np.tile(rgb("#c3b7a2"), (len(where), 1))
    color *= (0.95 + 0.09 * weave(where, normal, 11))[:, None]
    grainy = (0.86 + 0.2 * cloud(where, 0.7, 3) + 0.1 * noise(where, 0.12, 7))[:, None]
    for shape, shade in ((GUARD, "#8a7f70"), (COLLAR, "#8d8170"), (FOXING, "#b5a288")):
        hit = within(shape, y, z)
        color[hit] = (rgb(shade) * grainy)[hit]
        stitched(color, shape, y, z)
    outer = a > 0.8
    stripe = within(STRIPE, y, z) & outer
    first, second = STRIPE[0], STRIPE[3]
    down = (first[1] - z) / (first[1] - second[1])
    front, back = first[0] + (second[0] - first[0]) * down, STRIPE[1][0] + (STRIPE[2][0] - STRIPE[1][0]) * down
    share = (front - y) / np.maximum(front - back, 0.1)
    put(color, stripe, "#e9e4d9")
    put(color, stripe & (share > 0.16) & (share < 0.86), "#17323a")
    put(color, stripe & (share > 0.16) & (share < 0.86) & SCRIPT.at((down * 2.1) % 1.05, (0.72 - share if twin else share - 0.32) / 0.4), "#d9dfdc")
    hit = within(STRIP, y, z) | ((y > 19) & (np.hypot(a / 2.75, (y - 20) / 2.9) < 1))
    color[hit] = (rgb("#4a5564") * grainy)[hit]
    stitched(color, STRIP, y, z)
    for shape, shade in ((CAP, "#2b323d"), (HEEL, "#232a34")):
        hit = within(shape, y, z)
        color[hit] = (rgb(shade) * (0.9 + 0.2 * cloud(where, 1.2, 5))[:, None])[hit]
        if shape is HEEL:
            put(color, hit & ((np.floor(y * 2.4) + np.floor(z * 2.4)) % 2 == 0), "#2c3540")
        stitched(color, shape, y, z)
    put(color, within(WHITE, y, z), "#ebe6dc")
    put(color, near(closed(WHITE), y, z, 0.05) & (z < 9.8), "#8f8676")
    tab = (y < 2.4) & (np.abs(a) < 2.3 - 0.12 * (8.2 - z)) & (z > 6.3 + 0.12 * a * a) & (z < 8.1)
    put(color, tab, "#b8a78e")
    put(color, tab & SCRIPT.at((1.75 - a) / 3.5, (z - 6.75) / 1.1), "#1f2a3a")
    return color * (0.84 + 0.18 * np.clip(normal[:, 2] + 0.6, 0, 1))[:, None]


def australian_sole(where, normal, twin=False):
    a, y, z = where.T
    color = np.tile(rgb("#e4ddcd"), (len(where), 1)) * (0.95 + 0.08 * cloud(where, 1.4, 2))[:, None]
    under = AUSTRALIAN_FLOOR(y)
    put(color, z < under + 0.62 + 0.1 * (y % 0.9 < 0.45), "#4a382c")
    put(color, (z < under + 0.62) & (y < 11), "#2b2a29")
    put(color, (z < under + 1) & (y > 18) & (y < 21.5), "#7a573e")
    put(color, (y > 27) & (z < under + 1.8 - 0.35 * a * a), "#7a573e")
    put(color, np.abs(z - under - 1.5) < 0.04, "#b9ae99")
    put(color, (z > 2.5) & (y < 9), "#20262f")
    return color


AUSTRALIAN_FLOOR = lambda y: np.interp(y, [0, 2, 8, 19, 25, 29], [0.25, 0, 0, 0, 0.45, 1.5])


def puma_spot(points):
    return side_points(points, 29.6, 22.4, (62, 452))


PUMA_SHOE = Shoe(
    "trainer.webp", 29, 4.55, [(0, 4.6), (6, 4.3), (12, 3.1), (20, 2.9), (25, 3.2), (29, 4.1)],
    [(0.3, 1.5, 11.6), (1.8, 2.3, 11.3), (4, 2.9, 9.2), (6.5, 3.2, 8.9), (9, 3.1, 10), (11.4, 2.7, 11.2), (13.6, 2.3, 10.9), (16.5, 2.1, 9.8), (18.6, 1.9, 8.8), (19.6, 1.6, 8.3)],
    19.6, 0.2, 0.42,
)
OVERLAY = curve(puma_spot([(200, 395, 1), (225, 330), (262, 255), (300, 205, 1), (470, 170, 1), (520, 240), (600, 268), (700, 272, 1), (695, 296, 1), (620, 298), (618, 318), (560, 345), (500, 350), (440, 400, 1)]))
FLASH = [np.array(puma_spot(line)) for line in (
    [(258, 386), (272, 352), (300, 330), (340, 319), (400, 316), (470, 318), (560, 311), (620, 299), (613, 313), (560, 324), (500, 328), (450, 334), (424, 343), (414, 356), (414, 372)],
)]


def puma(where, normal, twin=False):
    a, y, z = where.T
    color = np.tile(rgb("#29292c"), (len(where), 1))
    color *= (0.9 + 0.3 * weave(where, normal, 10))[:, None]
    shell = within(OVERLAY, y, z) & (np.abs(normal[:, 0]) > 0.12)
    color[shell] = rgb("#1f1f22") * (0.95 + 0.1 * cloud(where, 1.5, 4))[shell][:, None]
    put(color, near(closed(OVERLAY), y, z, 0.06) & (np.abs(a) > 1), "#0b0b0c")
    for line in FLASH:
        put(color, near(smooth(line, 90), y, z, 0.13) & (np.abs(a) > 1), "#c9bfae")
    zigzag = (y > 0.7) & (y < 2.6) & (np.abs(z - 8 - 0.22 * np.sign(np.sin(y * 18))) < 0.09)
    put(color, zigzag & (np.abs(a) > 1.2), "#b9b0a2")
    behind = normal[:, 1] < -0.3
    put(color, behind & (np.abs(a) < 0.75) & (z > 5), "#1b1b1d")
    put(color, behind & PUMA.at((9.2 - z) / 3.3, (a + 0.45) / 0.9), "#c9c1b4")
    return color * (0.88 + 0.2 * np.clip(normal[:, 2] + 0.4, 0, 1))[:, None]


PUMA_FLOOR = lambda y: np.interp(y, [0, 2.5, 8, 19, 24, 29], [0.9, 0.05, 0, 0, 0.5, 2])


def puma_sole(where, normal, twin=False):
    a, y, z = where.T
    color = np.tile(rgb("#1d1d1f"), (len(where), 1)) * (0.93 + 0.14 * cloud(where, 1.2, 6))[:, None]
    under = PUMA_FLOOR(y)
    put(color, z < under + 0.5, "#111112")
    side = np.abs(normal[:, 0]) > 0.4
    put(color, side & near(np.array([(0, 3.7), (3, 3.4), (8, 3.1), (14, 1.9), (22, 2.1), (28, 3.2)]), y, z, 0.06), "#0e0e0f")
    for at, high, r in ((2.6, 2.3, 0.75), (5.6, 2, 0.62), (8.3, 1.7, 0.5)):
        far = np.hypot(y - at, z - high)
        put(color, side & (far < r), "#0a0a0b")
        put(color, side & (np.abs(far - r) < 0.07), "#38383b")
    behind = normal[:, 1] < -0.5
    put(color, behind & (np.abs(a) < 1.7) & (np.abs(z - 2.2) < 0.45), "#0c0c0d")
    put(color, behind & SOFTRIDE.at((1.35 - a) / 2.7, (z - 2) / 0.42), "#a7a29a")
    return color


LEAST = {"top": 0.02, "right": 0.5, "left": 0.5, "outer": 0.5, "back": 0.66}


def upper_and_sole(shoe, layers, paints, colors, faces, page, side, x, y):
    body, bottom = faces(13, 0), faces(6, 552)
    del bottom["top"]
    rows = shoe.rows()
    return rows[-1], [
        printed(shoe, rows, paints[0], colors[0], body, page, side, x, y, LEAST),
        sole(shoe, layers, paints[1], colors[1], bottom, page, side, x, y, {"back": 0.6}),
    ]


def australian_shoe(page, side, x, y):
    shoe, floor = AUSTRALIAN, AUSTRALIAN_FLOOR
    layers = [(floor, 0.1, 0), (lambda at: floor(at) + 0.4, 0.3, 0.1), (lambda at: (floor(at) + shoe.top(at)) / 2, 0.36, 0.25), (lambda at: shoe.top(at) - 0.05, 0.22, 0.1), (lambda at: shoe.top(at) + 0.1, 0.02, 0)]
    rim, parts = upper_and_sole(shoe, layers, (australian, australian_sole), ("#a89c88", "#ded6c5"), lambda tall, down: views(30, 5.4, tall, 0.6, down), page, side, x, y)
    flap = [flipped(tongue(shoe, (11.2, 12.7), 1.8, 0.55, shares), side, x, y).part(color, 60) for shares, color in (((0, 0.8), "#36414f"), ((0.8, 1), "#e6e1d7"))]
    plate = {"box": [2.2, 0.75, 0.18], "position": [round(x - 1.1, 2), round(y + 19.6, 2), 8.2], "color": "#e8dcc6"}
    return [*parts, *lining(rim, 3.4, "#d8d2c6", "#a29c90", side, x, y), *flap, lacing(shoe, [12.7, 14.4, 16.1, 17.8, 19.5], 0.35, 0.2, "#d8cdb8", 0.8, side, x, y), plate]


def puma_shoe(page, side, x, y):
    shoe, floor = PUMA_SHOE, PUMA_FLOOR
    layers = [
        (floor, -0.1, 0), (lambda at: floor(at) + 0.5, 0.3, 0.3), (lambda at: (floor(at) + shoe.top(at)) / 2, 0.5, 0.9),
        (lambda at: shoe.top(at) - 0.5, 0.42, 1), (lambda at: shoe.top(at) + 0.05, 0.15, 0.3), (lambda at: shoe.top(at) + 0.12, -0.2, 0),
    ]
    rim, parts = upper_and_sole(shoe, layers, (puma, puma_sole), ("#1c1c1e", "#1b1b1d"), lambda tall, down: views(31.4, 5.6, tall, 1.6, down), page, side, x, y)
    pull, label = Mesh(), Mesh()
    pull.add([[(s * 0.65, py, pz) for s in (-1, 1)] for _, py, pz in smooth([(0, 0.5, 11.4), (0, -0.5, 11.9), (0, -1.5, 11.6), (0, -1.6, 10.9), (0, -0.6, 10.3), (0, 0.2, 9.8)], 12)])
    label.add([[(s * 0.6, py, pz) for s in (-1, 1)] for py, pz in ((14, 11.35), (12, 12.15), (10.6, 12.95), (9.7, 13.2), (9.3, 12.8))], flip=True)
    return [
        *parts, *lining(rim, 5, "#2a2a2c", "#0e0e0f", side, x, y), flipped(tongue(shoe, (9.8, 13), 2.2, 0.8), side, x, y).part("#2a2a2c", 60),
        lacing(shoe, [12.2, 13.8, 15.4, 17, 18.6], 0.3, 0.21, "#121213", 0.95, side, x, y),
        flipped(pull, side, x, y).part("#161617", 60, lining=True), flipped(label, side, x, y).part("#121213", 60, lining=True),
    ]


def pair(make, shoe, left, right, y):
    page = sheet()
    parts = make(page, 1, left, y) + make(page, -1, right, y)
    save(shoe.image, page)
    return parts


def hall_shoes():
    return pair(puma_shoe, PUMA_SHOE, 64, 52.6, 10) + pair(australian_shoe, AUSTRALIAN, 87, 76, 10.6)
