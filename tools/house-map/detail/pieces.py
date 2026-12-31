import numpy as np

from .bake import Mesh, Stamp, View, curve, near, rgb, save, sheet, smooth, tube, unit, within
from .boots import cloud, noise

IMAGE = "pieces.webp"


def flat(color, count):
    return np.tile(rgb(color), (count, 1))


def put(color, hit, shade, strength=1.0):
    color[hit] = color[hit] * (1 - strength) + rgb(shade) * strength


def framed(mesh, toward, up, box, pad=0.1):
    toward, up = np.array(toward, float), np.array(up, float)
    across = np.cross(toward, up)
    points = np.array(mesh.points)
    low = lambda axis: (points @ axis).min() - pad
    size = lambda axis: (points @ axis).max() + pad - low(axis)
    at = across * low(across) + up * low(up) + toward * ((points @ toward).max() + 1)
    return View(at, across * size(across), up * size(up), box)


def printed(page, mesh, paint, faces, color, crease=50, depth=200, least=0.15, **more):
    prints = []
    for toward, up, box, *reach in faces:
        view = framed(mesh, toward, up, box)
        view.draw(page, mesh, paint, least=least)
        prints.append(view.print(IMAGE, page, *(reach or [depth])))
    return mesh.part(color, crease, prints=prints, **more)


def loft(rings, top=True, bottom=True, rise=0.0):
    rings = np.array(rings, float)
    mesh = Mesh()
    side = np.cross(rings[1, 1] - rings[1, 0], rings[2 if len(rings) > 2 else 1, 0] - rings[1 if len(rings) > 2 else 0, 0])
    flip = side @ (rings[1, 0] - rings[1].mean(0)) < 0
    base = mesh.add(rings, closed=True, flip=flip)
    around = rings.shape[1]
    if top:
        mesh.cap(base, around, len(rings) - 1, rings[-1].mean(0) + (0, 0, rise), up=not flip)
    if bottom:
        mesh.cap(base, around, 0, rings[0].mean(0), up=flip)
    return mesh


def extruded(outline, place, levels, middle):
    outline, middle = np.array(outline, float), np.array(middle, float)
    rings = []
    for depth, inset in levels:
        away = outline - middle
        reach = np.linalg.norm(away, axis=1, keepdims=True)
        rings.append([place(a, b, depth) for a, b in middle + away * (1 - inset / reach)])
    rings = np.array(rings)
    mesh = Mesh()
    total = sum(np.cross(rings[0, i], rings[0, (i + 1) % len(outline)]) for i in range(len(outline)))
    flip = total @ (rings[-1].mean(0) - rings[0].mean(0)) < 0
    base = mesh.add(rings, closed=True, flip=flip)
    mesh.cap(base, len(outline), len(rings) - 1, place(*middle, levels[-1][0]), up=not flip)
    mesh.cap(base, len(outline), 0, place(*middle, levels[0][0]), up=flip)
    return mesh


DRIP = np.random.default_rng(11)
LOW, SHOULDER = 1.8, 31


def candle_drips():
    drips = []
    for _ in range(84):
        turn = DRIP.uniform(0, 2 * np.pi)
        degrees = np.degrees(turn)
        cream = min(abs(degrees - 20), 360 - abs(degrees - 20)) < 42
        plum = abs(degrees - 145) < 42
        chalk = abs(degrees - 275) < 28
        if cream and DRIP.random() < 0.62:
            color = DRIP.choice(["#dccb93", "#cfbd88", "#e4d6a8"])
        elif plum and DRIP.random() < 0.7:
            color = DRIP.choice(["#6b5170", "#7d6283", "#5b4562"])
        elif chalk and DRIP.random() < 0.6:
            color = DRIP.choice(["#d7d6da", "#c4c4cb"])
        else:
            color = DRIP.choice(["#8d8f9b", "#777a88", "#a1a2ad", "#5d606d", "#45475a"])
        low = DRIP.choice([DRIP.uniform(2, 9), DRIP.uniform(9, 24)], p=[0.45, 0.55])
        drips.append((turn, DRIP.uniform(0.045, 0.11), low, DRIP.uniform(0.6, 1.5), rgb(color), DRIP.uniform(0, 6)))
    return drips


DRIPS = candle_drips()


def melt(turn, z):
    best, color = np.zeros(turn.shape), np.tile(rgb("#1d1e27"), (*turn.shape, 1))
    blotch = np.sin(z * 1.3 + 5 * np.sin(turn * 3)) * np.sin(turn * 9 + z * 0.4)
    color += (blotch[..., None] > 0.55) * np.array([16, 17, 26])
    for angle, wide, low, out, shade, phase in DRIPS:
        bend = angle + 0.035 * np.sin(z * 0.5 + phase)
        off = (turn - bend + np.pi) % (2 * np.pi) - np.pi
        spread = wide * (1 + 0.7 * np.clip((z - 26) / 6, 0, 1.4))
        bead = 1 + 0.3 * np.sin(z * 2.1 + phase) + 0.14 * np.sin(z * 5.2 + 2 * phase)
        tip = np.sqrt(np.clip((z - low) / 1.6, 0, 1))
        height = out * bead * tip * np.sqrt(np.clip(1 - (off / (spread * (0.75 + 0.25 * bead))) ** 2, 0, 1))
        hit = height > best
        best = np.maximum(best, height)
        color[hit] = (shade * (0.7 + 0.3 * np.clip(height / out, 0, 1.1))[..., None])[hit]
    return best, color


HEART = np.array([15.8, 18.0])


def candle(page):
    around, rim = 60, 44
    turns, edges = (np.linspace(0, 2 * np.pi, count, endpoint=False) for count in (around, rim))
    profile = [(LOW, 9.6), (4, 8.9), (12, 8.7), (22, 8.6), (28, 9.2), (31, 9.5), (33.4, 8.9), (35.2, 7.1), (36.4, 4.6), (36.9, 2)]
    rings = []
    for z, radius in smooth(profile, 30):
        push, _ = melt(turns, np.full(around, z))
        lump = 0.35 * np.sin(5 * turns + z) * np.clip((z - 30) / 4, 0, 1)
        reach = radius + (push + lump) * min(1, radius / 7)
        rings.append(np.stack([HEART[0] + reach * np.cos(turns), HEART[1] + reach * np.sin(turns), np.full(around, z)], 1))
    column = loft(rings)

    def paint(where, normal):
        turn = np.arctan2(where[:, 1] - HEART[1], where[:, 0] - HEART[0]) % (2 * np.pi)
        _, color = melt(turn, where[:, 2])
        crown = np.clip((where[:, 2] - 32.5) / 2.5, 0, 1)[:, None]
        swirl = cloud(where, 2.2, 5)
        top = np.where((swirl > 0.55)[:, None], rgb("#a6a7b2"), rgb("#8b8d99"))
        top = np.where((cloud(where, 3.1, 9) > 0.62)[:, None], rgb("#7a6180"), top)
        color = color * (1 - crown) + top * crown
        light = np.clip(normal @ unit([0.4, 0.5, 0.75]), 0, 1)
        color *= (0.86 + 0.2 * cloud(where, 0.6, 3))[:, None]
        return color + (255 - color) * (light**14 * 0.35)[:, None]

    top = framed(column, (0, 0, 1), (0, -1, 0), (756, 0, 220, 220))
    top.draw(page, column, paint, least=0.1)
    wide, tall, cut = 750, 330, 35.2
    share, rise = np.meshgrid((np.arange(wide) + 0.5) / wide, 1 - (np.arange(tall) + 0.5) / tall)
    turn, z = (-2 * np.pi * share) % (2 * np.pi), LOW + rise * (37 - LOW)
    where = np.stack([HEART[0] + 9.4 * np.cos(turn), HEART[1] + 9.4 * np.sin(turn), z], -1).reshape(-1, 3)
    around_it = np.stack([np.cos(turn), np.sin(turn), np.zeros(turn.shape)], -1).reshape(-1, 3)
    page[:tall, :wide, :3] = np.clip(paint(where, around_it), 0, 255).reshape(tall, wide, 3)
    page[:tall, :wide, 3] = (z < cut) * 255
    band = {"image": IMAGE, "at": [*HEART.tolist(), LOW], "axis": [0, 0, 37 - LOW], "from": [1, 0, 0], "turn": 360, "area": [round(v / 1024, 5) for v in (0, 0, wide, tall)]}
    parts = [column.part("#7f818d", 80, prints=[top.print(IMAGE, page, 200), band])]
    spike = Mesh()
    path = np.array([(13.6, 14.6, 34), (13.9, 14.4, 37), (14.1, 14.6, 40), (14.3, 15.4, 42.6), (14.5, 16.4, 45.2), (14.6, 17, 46.4)])
    path[:, 2] = 34 + (path[:, 2] - 34) * 0.766
    tube(spike, smooth(path, 12), np.interp(np.linspace(0, 1, 12), [0, 0.3, 0.6, 0.85, 1], [3.4, 1.9, 1.2, 0.55, 0.05]), 12)
    parts.append(spike.part("#6f5876", 60))
    knob = Mesh()
    tube(knob, smooth([(18.2, 14, 33.6), (18.4, 13.8, 36), (18.4, 14, 37.6), (18.3, 14.2, 38.4)], 9), np.array([3.1, 3, 2.9, 2.6, 2.3, 2, 1.6, 1, 0.2]), 12)
    parts.append(knob.part("#57475f", 60))
    dish = []
    for radius, z in ((14.6, 0), (16.2, 0.5), (17, 1.5), (16.9, 1.75), (16.2, 1.4), (15.3, 1.15), (15, 1.1)):
        dish.append(np.stack([17 + radius * np.cos(edges), 17 + radius * np.sin(edges), np.full(rim, z)], 1))
    edge = 13.2 + 0.9 * np.sin(5 * edges + 1) + 0.6 * np.sin(11 * edges)
    for share, z in ((1, 1.12), (0.97, 1.8), (0.88, 2.1), (0.78, 2.5), (0.66, 3.2)):
        dish.append(np.stack([16.8 + edge * share * np.cos(edges), 17.2 + edge * share * np.sin(edges), z + 0.25 * np.sin(7 * edges + share * 9) * (z > 2)], 1))
    plate = loft(dish)

    def pool(where, normal):
        middle = where[:, :2] - (16.8, 17.2)
        reach, turn = np.hypot(*middle.T), np.arctan2(middle[:, 1], middle[:, 0])
        rim = 13.2 + 0.9 * np.sin(5 * turn + 1) + 0.6 * np.sin(11 * turn) + 0.4 * np.sin(19 * turn + 2)
        color = flat("#212227", len(where))
        put(color, noise(where, 0.22, 4) > 0.965, "#a9a9ac")
        wax = reach < rim
        broad, small = cloud(where * (1, 1, 0), 2.6, 3), cloud(where * (1, 1, 0), 1.1, 8)
        put(color, wax, "#565a6a")
        put(color, wax & (broad > 0.52), "#8c8e9b")
        put(color, wax & (small > 0.66), "#3a3d4c")
        put(color, wax & (np.abs(turn - 0.5) < 0.55) & (broad + small > 0.95), "#dfd1a6")
        put(color, wax & (np.abs(turn + 2.4) < 0.5) & (small > 0.45), "#6e5774")
        put(color, wax & (small > 0.78), "#e3e2e4")
        put(color, wax & (reach < 11.8) & (noise(where, 0.3, 6) > 0.72), "#cfcfd3", 0.8)
        return color * (0.9 + 0.2 * cloud(where, 0.7, 2))[:, None]

    parts.append(printed(page, plate, pool, [((0, 0, 1), (0, -1, 0), (756, 222, 268, 250))], "#212227", 40))
    return {"name": "drip candle", "size": {"width": 34, "depth": 34, "height": 43.5}, "parts": parts}


def plaque_spot(u, v):
    return (u - 697 - (v - 600) * 0.01) / 30.8, 103 + (935 - v) / 30.8


PLATE = [(0, 480), (60, 478), (120, 462), (180, 443), (205, 440), (225, 452), (270, 500), (310, 550), (328, 580), (327, 602), (305, 640), (275, 690), (262, 760), (258, 850), (270, 910), (290, 960), (313, 1000), (316, 1040), (310, 1120), (290, 1230), (255, 1340), (200, 1460), (130, 1570), (50, 1665), (15, 1687), (0, 1690)]
TRUNK = [(0, 690), (-12, 715), (-40, 735), (-25, 765), (-20, 800), (-20, 900), (-22, 980), (-30, 1015), (-48, 1038), (-30, 1052), (0, 1046)]
VINES = [
    ([(697, 700), (695, 660), (694, 622)], 11),
    ([(694, 640), (690, 620), (675, 602), (665, 589), (668, 578), (678, 581)], 7),
    ([(696, 690), (686, 672), (681, 655)], 4),
    ([(690, 702), (670, 675), (640, 655), (600, 648), (580, 630), (568, 608), (552, 602)], 11),
    ([(578, 626), (582, 600), (595, 590), (604, 597), (598, 606)], 6),
    ([(660, 665), (668, 640), (655, 628), (640, 635), (645, 645)], 5),
    ([(640, 655), (642, 675), (648, 690)], 4),
    ([(625, 645), (625, 615), (640, 590), (648, 570), (640, 558), (625, 560), (626, 575), (636, 575)], 6),
    ([(685, 737), (650, 715), (610, 712), (595, 690), (580, 668), (560, 655), (540, 660), (535, 675), (545, 681)], 10),
    ([(612, 712), (580, 725), (550, 742), (520, 748), (508, 738)], 9),
    ([(520, 748), (508, 765), (512, 782), (522, 788)], 5),
    ([(570, 735), (555, 770), (540, 785), (532, 778), (540, 768)], 6),
    ([(592, 722), (592, 740), (600, 752)], 4),
    ([(690, 762), (655, 755), (630, 765), (605, 785), (588, 785), (588, 772)], 8),
    ([(650, 760), (632, 780), (635, 798), (645, 804)], 6),
    ([(680, 1040), (650, 1048), (625, 1048), (610, 1055), (618, 1065)], 8),
    ([(672, 1045), (665, 1070), (668, 1085), (655, 1090)], 6),
    ([(692, 1045), (692, 1068), (682, 1086), (686, 1094)], 6),
    ([(655, 1050), (640, 1060), (632, 1069)], 5),
    ([(520, 1078), (545, 1080), (568, 1060), (565, 1030), (545, 1015), (515, 1020), (492, 1045), (488, 1075), (500, 1100), (530, 1130), (550, 1165), (572, 1220), (580, 1270), (575, 1320), (555, 1355), (527, 1380)], 8),
    ([(556, 1100), (545, 1130), (525, 1170), (518, 1210), (535, 1260), (575, 1300), (603, 1340), (603, 1370), (580, 1410), (553, 1442)], 5.5),
    ([(505, 1103), (475, 1105), (458, 1120), (462, 1135), (472, 1135)], 5),
]
LEAVES = [(578, 555, 14, -15), (580, 575, 13, 5), (607, 550, 9, 100), (540, 630, 13, 35), (531, 707, 13, 75), (545, 702, 13, 95), (499, 723, 13, -65), (495, 741, 11, -15), (496, 787, 9, 40), (510, 800, 9, 70), (541, 989, 24, 65), (503, 1156, 21, 48), (570, 1382, 31, 50)]


def plaque_paint(where, normal):
    off, z = -np.abs(where[:, 0] - 15), where[:, 2]
    glow = np.clip(1 - np.abs(z - 98) / 24, 0, 1)
    color = flat("#1a1617", len(where)) + glow[:, None] * np.array([20, 5, 3])
    gold = np.zeros(len(where), bool)
    for path, wide in VINES:
        line = curve(np.array([plaque_spot(*point) for point in path]), 2, False)
        gold |= near(line, off, z, wide / 61.6)
    trunk = np.array([(u / 30.8, 103 + (935 - v) / 30.8) for u, v in TRUNK] + [(0.4, 95)] + [(0.4, 110)])
    gold |= within(trunk, off, z)
    for u, v, size, tilt in LEAVES:
        x, y = plaque_spot(u, v)
        turn = np.radians(tilt)
        along = (off - x) * np.cos(turn) + (z - y) * np.sin(turn)
        aside = (z - y) * np.cos(turn) - (off - x) * np.sin(turn)
        half = size / 30.8
        belly = 0.4 * np.clip(1 - (along / half) ** 2, 0, 1) * (1 - 0.35 * along / half)
        split = (size > 20) & (np.abs(aside) < 0.05) & (along < half * 0.2)
        gold |= (np.abs(aside) < belly * half) & ~split
    worn = cloud(where * (1, 0, 1), 0.34, 21) > 0.87
    color[gold & ~worn] = rgb("#dbb476")
    return color * (0.94 + 0.12 * cloud(where, 0.5, 2))[:, None]


def metal(shade, seed=1):
    def paint(where, normal):
        color = flat(shade, len(where))
        side = np.clip(normal @ unit([0.6, 0.6, 0.5]), 0, 1)
        dark = np.clip(-normal @ unit([0.8, 0.1, 0.4]), 0, 1)
        color += (255 - color) * (side**5 * 0.75)[:, None]
        return color * (1 - 0.55 * dark)[:, None] * (0.96 + 0.08 * cloud(where, 0.8, seed))[:, None]

    return paint


def hilt_paint(where, normal):
    color = metal("#868b90")(where, normal)
    x, z = where[:, 0] - 15, where[:, 2]
    dark = [(0, 66), (30, 80), (72, 112), (52, 130), (24, 168), (0, 232)]
    inner = [(0, 88), (27, 97), (38, 112), (0, 146)]
    ring = lambda half: np.array([(a / 26, 103 + (832 - b) / 26) for a, b in half] + [(-a / 26, 103 + (832 - b) / 26) for a, b in half[::-1]])
    put(color, within(ring(dark), x, z), "#26282b")
    put(color, near(curve(ring(dark), 1), x, z, 0.12), "#eceef0")
    put(color, within(ring(inner), x, z), "#b99a5b")
    put(color, near(curve(ring(inner), 1), x, z, 0.09), "#f1e6c4")
    put(color, (np.abs(x) < 0.12) & (z < 126) & (z > 116), "#eef0f2")
    return color


def sword(page):
    place = lambda side, u, v: (15 + side * u / 30.8, 103 + (935 - v) / 30.8)
    outline = [place(1, *point) for point in PLATE] + [place(-1, *point) for point in PLATE[-2:0:-1]]
    board = extruded(outline, lambda a, b, depth: (a, depth, b), [(0, 0.2), (1.2, 0), (1.6, 0.25), (1.9, 0.9)], (15, 101.5))
    parts = [printed(page, board, plaque_paint, [((0, 1, 0), (0, 0, 1), (0, 332, 330, 500))], "#1b1819", 35)]
    rows = []
    for z, wide in ((102.5, 2.35), (60, 2.05), (14, 1.65), (6, 1.05), (0, 0.05)):
        groove = min(0.42, wide * 0.4) if z > 30 else 0.02
        deep = 0.22 if z > 30 else 0
        rows.append([(15 - wide, 3.2, z), (15 - groove - 0.12, 3.85, z), (15 - groove, 3.85 - deep, z), (15 + groove, 3.85 - deep, z), (15 + groove + 0.12, 3.85, z), (15 + wide, 3.2, z), (15, 2.6, z)])
    steel = loft(np.array(rows)[::-1])
    parts.append(steel.part("#c3c9cf", 12))
    guard = Mesh()
    path = [(3.2 + 23.6 * t, 3.6, 103 + 0.1 * np.sin(t * np.pi)) for t in np.linspace(0, 1, 15)]
    sizes = [(0.78, 0.7)] * 15
    tube(guard, path, sizes, 10)
    parts.append(guard.part("#7d8288", 45))
    for side in (-1, 1):
        tip = [(0, 0.9), (0.7, 1.0), (1.4, 1.35), (2.0, 1.95), (2.35, 1.85), (2.75, 1.0), (2.85, 0)]
        ring = [(15 + side * (11.2 + a), 103 + b) for a, b in tip] + [(15 + side * (11.2 + a), 103 - b) for a, b in tip[-2::-1]]
        fan = extruded(ring, lambda a, b, depth: (a, depth, b), [(2.8, 0.3), (3.2, 0), (4.0, 0), (4.4, 0.4)], (15 + side * 12.9, 103))
        parts.append(fan.part("#8a8f94", 35))
        gem = extruded([(15 + side * 12.6, 103), (15 + side * 13.5, 103.6), (15 + side * 13.5, 102.4)], lambda a, b, depth: (a, depth, b), [(4.3, 0), (4.5, 0.05)], (15 + side * 13.2, 103))
        parts.append(gem.part("#d8c58d", 20))
        hook = Mesh()
        tube(hook, smooth([(15 + side * 3.4, 1.8, 102), (15 + side * 3.4, 3.4, 101.7), (15 + side * 3.4, 4.6, 102.1), (15 + side * 3.4, 4.9, 103), (15 + side * 3.4, 4.8, 104.2)], 11), 0.24, 7)
        parts.append(hook.part("#d5d9dd", 60))
    rows = [(99.2, 0.12), (100.4, 0.55), (101.6, 1.5), (102.4, 2.4), (103.4, 2.6), (104.1, 1.9)]
    turns = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    collar = loft([[(15 + w * np.cos(t), 3.7 + min(1.15, w * 0.7 + 0.2) * np.sin(t), z) for t in turns] for z, w in rows])
    parts.append(collar.part("#7a7f85", 45))
    grip = []
    for z in np.linspace(103.9, 115, 34):
        wide = 1.72 - 0.14 * (z - 104) / 11 + 0.055 * np.sin((z - 104) * 2 * np.pi / 0.95)
        grip.append([(15 + wide * np.cos(t), 3.7 + (wide - 0.35) * np.sin(t), z) for t in turns])
    parts.append(loft(grip).part("#202329", 30))
    handle = []
    for z, wide, deep in smooth([(114.8, 1.85, 1.5), (115.6, 1.9, 1.55), (116.2, 1.7, 1.4), (117, 1.55, 1.3), (121, 1.2, 1.15), (125.5, 1.15, 1.1), (127.2, 1.6, 1.1), (128.8, 2.7, 1.05), (130.1, 3.75, 0.95), (131.2, 3.55, 0.85), (132.6, 2.6, 0.75), (133.6, 1.35, 0.6), (134.1, 0.3, 0.4)], 34):
        handle.append([(15 + wide * np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.8, 3.7 + deep * np.sin(t), z) for t in turns])
    parts.append(printed(page, loft(handle), hilt_paint, [((0, 1, 0), (0, 0, 1), (978, 0, 46, 220))], "#868b90", 60))
    return {"name": "sword", "size": {"width": 30, "depth": 6, "height": 134.2}, "parts": parts}


LOGO, SMALL = Stamp("Whirlpool", "ariali.ttf"), Stamp("6TH SENSE", "arialbd.ttf")


def hob_paint(where, normal):
    x, y = where[:, 0], where[:, 1]
    color = flat("#0b0c0d", len(where))
    line = "#c6cacd"
    for cx, cy, wide in ((15.5, 14, 21), (43.5, 11.5, 15.5), (15.5, 34, 15), (43.5, 33, 22)):
        put(color, (np.abs(y - cy) < 0.1) & (np.abs(x - cx) < wide / 2), line, 0.85)
        put(color, (np.abs(x - cx) < 0.1) & (np.abs(y - cy) < wide * 0.42) & (y % 1.1 < 0.35), line, 0.7)
        put(color, np.hypot(x - cx, y - cy) < 0.32, "#f0f2f3")
    put(color, LOGO.at((x - 3) / 7.2, 1 - (y - 42.6) / 2.2), "#d8dbdd")
    put(color, SMALL.at((x - 52.5) / 5, 1 - (y - 1.2) / 0.9), "#8d9194")
    for cx, cy in ((20.6, 45.2), (24.4, 43), (24.4, 47.4), (35.8, 43), (35.8, 47.4), (39.6, 45.2)):
        square = np.maximum(np.abs(x - cx), np.abs(y - cy))
        put(color, (square < 0.85) & (square > 0.68), line)
    for cx, cy in ((24.4, 43), (24.4, 47.4), (35.8, 43), (35.8, 47.4)):
        put(color, (np.abs(np.abs(x - cx) - 0.34) < 0.17) & (np.abs(np.abs(y - cy) - 0.34) < 0.17), line)
        put(color, (np.abs(y - cy) < 0.09) & (np.abs(x - cx - 1.6) < 0.35), line)
    ring = np.hypot(x - 20.6, y - 45.2)
    put(color, (np.abs(ring - 0.42) < 0.09) & ~((np.abs(x - 20.6) < 0.16) & (y < 45.2)), line)
    put(color, (np.abs(x - 20.6) < 0.08) & (y < 45.2) & (y > 44.6), line)
    dial = np.hypot(x - 30, y - 45.4)
    put(color, (np.abs(dial - 0.7) < 0.1) | ((np.abs(x - 30) < 0.09) & (y < 45.4) & (y > 44.9)), line)
    put(color, (np.abs(y - 45.2) < 0.1) & (np.abs(x - 27.4) < 0.45), line)
    put(color, ((np.abs(y - 45.2) < 0.1) & (np.abs(x - 32.7) < 0.45)) | ((np.abs(x - 32.7) < 0.1) & (np.abs(y - 45.2) < 0.45)), line)
    put(color, (np.abs(np.hypot(x - 39.6, y - 45.2) - 0.35) < 0.12), line)
    return color


def rounded(wide, tall, radius, steps=5):
    points = []
    for cx, cy, start in ((wide - radius, tall - radius, 0), (radius, tall - radius, 90), (radius, radius, 180), (wide - radius, radius, 270)):
        points += [(cx + radius * np.cos(np.radians(start + a)), cy + radius * np.sin(np.radians(start + a))) for a in np.linspace(0, 90, steps)]
    return points


def hob(page):
    glass = extruded(rounded(60, 52, 1.1), lambda a, b, depth: (a, b, depth), [(0, 0), (0.45, 0), (0.65, 0.35)], (30, 26))
    return {"name": "Whirlpool hob", "size": {"width": 60, "depth": 52, "height": 0.65}, "parts": [printed(page, glass, hob_paint, [((0, 0, 1), (0, -1, 0), (332, 474, 440, 380))], "#0b0c0d", 30)]}


def grain(where, light, dark, seed, pitch=1.1):
    a, b = where[:, 1], where[:, 2]
    bend = a + 1.3 * np.sin(b / 17 + seed) + 0.5 * np.sin(b / 6.1 + 2 * seed)
    ring = 0.5 + 0.5 * np.sin(2 * np.pi * bend / pitch + 1.5 * cloud(where * (1, 1, 0.12), 1.6, seed) * 4)
    fine = cloud(where * (1, 1, 0.06), 0.28, seed + 4)
    mix = np.clip(0.55 * ring + 0.55 * fine - 0.05, 0, 1)[:, None]
    return rgb(light) * (1 - mix) + rgb(dark) * mix


def pierced(outline, place, thick, a0, b0, wide, half=1.1, around=28):
    middle = np.array([a0, b0])
    turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
    corners = np.array(outline)
    turns = np.sort(np.concatenate([turns, np.arctan2(*(corners - middle).T[::-1]) % (2 * np.pi)]))
    outer, inner = [], []
    for turn in turns:
        ray = np.array([np.cos(turn), np.sin(turn)])
        reach = 0
        for start, end in zip(corners, np.roll(corners, -1, axis=0)):
            matrix = np.array([ray, start - end]).T
            if abs(np.linalg.det(matrix)) > 1e-9:
                far, share = np.linalg.solve(matrix, start - middle)
                if far > 0 and -1e-6 <= share <= 1 + 1e-6:
                    reach = max(reach, far)
        outer.append(middle + ray * reach)
        steps = ray * np.linspace(0, wide, 400)[:, None]
        apart = np.hypot(np.maximum(np.abs(steps[:, 0]) - (wide / 2 - half), 0), steps[:, 1])
        inner.append(middle + steps[np.argmax(apart > half)])
    outer, inner = np.array(outer), np.array(inner)
    inset = middle + (outer - middle) * (1 - 0.3 / np.linalg.norm(outer - middle, axis=1, keepdims=True))
    layers = [(inner, 0), (outer, 0), (outer, thick - 0.3), (inset, thick), (inner, thick), (inner, 0)]
    rings = np.array([[place(a, b, depth) for a, b in ring] for ring, depth in layers])
    side = np.cross(rings[1, 1] - rings[1, 0], rings[2, 0] - rings[1, 0])
    mesh = Mesh()
    mesh.add(rings, closed=True, flip=side @ (rings[1, 0] - rings[1].mean(0)) < 0)
    return mesh


def board_part(page, outline, middle, base, lean, thick, paint, box, color, extra=(), hole=None):
    cosine = 1 / np.hypot(1, lean)

    def place(a, b, depth):
        return base - b * cosine * lean + depth * cosine, a, b * cosine + depth * cosine * lean

    if hole:
        mesh = pierced(outline, place, thick, *hole)
    else:
        mesh = extruded(outline, place, [(0, 0.3), (0.25, 0.06), (thick - 0.3, 0), (thick, 0.3)], middle)
    toward, up = unit(np.array([1, 0, lean])), unit(np.array([-lean, 0, 1]))
    local = lambda where: (where[:, 1], (where - (base, 0, 0)) @ np.array(up))
    draw = lambda where, normal: paint(where, *local(where))
    return printed(page, mesh, draw, [*extra, (toward, up, box)], color, 35)


def cutting_boards(page):
    def plank(where, a, b):
        color = grain(where, "#8a5631", "#5c351d", 1, 2.6)
        return color

    def paddle(where, a, b):
        color = grain(where, "#d1a469", "#b98549", 3, 1.5)
        frame = np.maximum(np.abs(a - 9.5) - 4.9, np.abs(b - 18) - 15.4)
        put(color, np.abs(frame) < 0.32, "#94642f", 0.75)
        put(color, np.hypot(a - 9.5, b - 45.4) < 0.75, "#2a1c10")
        put(color, np.abs(np.hypot(a - 9.1, b - 42.8) - 1.9) < 0.16, "#17181a")
        return color

    def blocks(where, a, b):
        a, b = np.clip(a - 21, 0.2, 25.8), np.clip(b, 0.2, 37.8)
        cell = (np.floor(a / 2.6) + np.floor(b / 3.17)) % 2
        light, dark = grain(where, "#d3a767", "#c09050", 5, 0.8), grain(where, "#8f5d34", "#6f4424", 6, 0.8)
        color = np.where(cell[:, None] > 0, light, dark)
        put(color, (a % 2.6 < 0.09) | (b % 3.17 < 0.09), "#5b3a1f", 0.6)
        return color

    def plastic(shade):
        return lambda where, a, b: flat(shade, len(where)) * (0.9 + 0.22 * noise(where, 0.16, 7))[:, None]

    shift = lambda points, da: [(a + da, b) for a, b in points]
    body = [(1, 0), (12, 0), (13, 1), (13, 33), (12.2, 35.4), (9.6, 37), (8.7, 38.6), (8.6, 44.5), (8.2, 46.6), (6.5, 47.6), (4.8, 46.6), (4.4, 44.5), (4.3, 38.6), (3.4, 37), (0.8, 35.4), (0, 33), (0, 1)]
    checker = shift(rounded(26, 38, 2), 21)
    parts = [
        board_part(page, shift(rounded(16, 70, 0.8), 4.5), (12.5, 35), 12.4, 0.14, 2, plank, (332, 856, 90, 168), "#7a4a29"),
        board_part(page, shift(body, 3), (9.5, 33), 15.6, 0.17, 1.8, paddle, (424, 856, 100, 168), "#c5965a"),
        board_part(page, checker, (34, 19), 9.6, 0.18, 3, blocks, (526, 856, 120, 168), "#b08350", [((0, 0, 1), (-1, 0, 0), (0, 834, 160, 24), 2.6), ((0, 1, 0), (0, 0, 1), (300, 834, 24, 190), 2.6), ((0, -1, 0), (0, 0, 1), (274, 834, 24, 190), 2.6)]),
        board_part(page, shift(rounded(25, 34, 1.4), 20.6), (33, 17), 12.4, 0.18, 0.9, plastic("#3a3d40"), (648, 856, 122, 168), "#3a3d40", hole=(33.1, 30.6, 5)),
    ]
    for i in range(3):
        parts.append(board_part(page, shift(rounded(16, 23.5, 1), 25.6 - 0.5 * i), (33.6 - 0.5 * i, 12), 14 + 1.25 * i, 0.2, 0.9, plastic("#1c1e20"), (0, 860, 110, 164), "#1c1e20", hole=(33.6 - 0.5 * i, 20.8, 4)))
    return {"name": "cutting boards", "size": {"width": 19, "depth": 48, "height": 70}, "parts": parts}


def chair(page):
    line = smooth([(40.6, 45.2), (36.5, 47), (28, 46), (18, 45.3), (10, 46.6), (6, 50.8), (4.2, 57), (3.2, 64), (2.3, 71), (1.8, 77.6)], 26)
    wide = smooth([(15.5, 0), (18.4, 0), (19.5, 0), (19.9, 0), (20.1, 0), (20.5, 0), (20.9, 0), (21, 0), (19.8, 0), (17.6, 0)], 26)[:, 0]
    across = np.linspace(-1, 1, 13)
    front, along = [], np.gradient(line, axis=0)
    for i, ((y, z), half) in enumerate(zip(line, wide)):
        back = np.clip((z - 47) / 12, 0, 1)
        seat = 1 - back
        rise = np.clip((z - 68) / 10, 0, 1)
        front.append([(21 + half * u * (1 - 0.03 * u * u), y + back * 7.5 * abs(u) ** 2.4, z + seat * 3.4 * abs(u) ** 3 + rise * 4.2 * abs(u) ** 1.7 * (1 if abs(u) < 0.9 else 0.72)) for u in across])
    front = np.array(front)
    du, dt = np.gradient(front, axis=1), np.gradient(front, axis=0)
    outward = unit(np.cross(du, dt))
    if outward[13, 6] @ (0, 0, 1) < 0 and outward[-1, 6] @ (0, 1, 0) < 0:
        outward = -outward
    thick = 2.6 * (1 - 0.55 * np.abs(across) ** 4)[None, :, None]
    behind = front - outward * thick
    rings = np.concatenate([front, behind[:, ::-1]], 1)
    mesh = Mesh()
    side = np.cross(rings[8, 5] - rings[8, 4], rings[9, 4] - rings[8, 4]) @ outward[8, 4]
    flip = side < 0
    base = mesh.add(rings, closed=True, flip=flip)
    count = rings.shape[1]
    for row, up in ((len(rings) - 1, True), (0, False)):
        for j in range(12):
            quad = [base + row * count + k for k in (j, j + 1, count - 2 - j, count - 1 - j)]
            mesh.quads.append(quad if up != flip else quad[::-1])
    def leather(where, normal):
        x, y, z = where.T
        tone = cloud(where, 5, 3) * 0.6 + cloud(where, 1.6, 8) * 0.4
        color = rgb("#8d4c30") * (0.78 + 0.42 * tone)[:, None]
        color *= (0.94 + 0.12 * noise(where, 0.18, 5))[:, None]
        seam = np.abs(x - 21)
        behind = (normal[:, 1] < 0) & (normal[:, 2] < 0.4)
        put(color, behind & (seam < 0.14), "#3b1c10", 0.9)
        put(color, behind & (np.abs(seam - 0.45) < 0.14), "#a8623f", 0.7)
        put(color, behind & (seam > 0.6) & (seam < 0.78) & (z % 1.1 < 0.7), "#5a2d1a", 0.6)
        put(color, ~behind & (y < 9) & (z > 50) & (seam < 0.12), "#4b2415", 0.8)
        return color

    parts = [printed(page, mesh, leather, [((0, -1, 0), (0, 0, 1), (774, 474, 250, 230)), ((0, 1, 0), (0, 0, 1), (774, 706, 250, 170)), ((0, 0, 1), (0, -1, 0), (774, 878, 250, 146))], "#8d4c30", 60, least=0.3)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            leg = Mesh()
            tube(leg, [(21 + sx * 9, 22 + sy * 8, 45), (21 + sx * 13, 22 + sy * 12.2, 24), (21 + sx * 17.6, 22 + sy * 17.4, 0.3)], [1.55, 1.3, 0.95], 10)
            parts.append(leg.part("#1b1c1f", 60))
        brace = Mesh()
        tube(brace, smooth([(21 + sx * 10.6, 22 - sx * 9.6, 36), (21 + sx * 5, 22 - sx * 4.5, 42), (21 - sx * 5, 22 + sx * 4.5, 42), (21 - sx * 10.6, 22 + sx * 9.6, 36)], 12), 0.5, 7)
        parts.append(brace.part("#1b1c1f", 60))
    return {"name": "dining chair", "size": {"width": 42, "depth": 42, "height": 82}, "parts": parts}


def bowl_ring(half, front, z, back=0.0, square=2.5):
    turns = np.linspace(0, np.pi, 19)
    arc = min(half * 1.15, (front - back) * 0.6)
    shape = [(18 + half * np.sign(np.cos(t)) * abs(np.cos(t)) ** (2 / square), front - arc + arc * np.sin(t) ** (2 / square)) for t in turns]
    sides = [(18 - half, front - arc - (front - arc - back) * k) for k in (0.35, 0.7)]
    corner = [(18 - half, back + 0.6), (18 - half + 0.6, back), (18 - half * 0.5, back), (18, back), (18 + half * 0.5, back), (18 + half - 0.6, back), (18 + half, back + 0.6)]
    others = [(18 + half, front - arc - (front - arc - back) * k) for k in (0.7, 0.35)]
    return [(x, y, z) for x, y in [*shape, *sides, *corner, *others]]


def toilet():
    white = "#f1f2f3"
    bowl = [(6.4, 7, 26), (6.8, 9.6, 31), (8.2, 11.8, 35.5), (11, 13.6, 39.4), (16, 15.4, 43.6), (23, 16.7, 47.6), (30, 17.5, 50.6), (35.5, 17.9, 52.2), (37.4, 17.9, 52.4), (38, 17.5, 52)]
    body = loft([bowl_ring(half, front, z) for z, half, front in smooth(bowl, 20)])
    seat = [(38.35, 17.3, 51.8), (38.5, 17.8, 52.6), (39.6, 17.9, 52.8), (40, 17.6, 52.4)]
    lid = [(40.25, 17.5, 52.3), (40.5, 17.9, 52.9), (41.4, 17.8, 52.8), (42.1, 17, 51.8), (42.6, 14, 48), (42.9, 8, 40)]
    parts = [body.part(white, 45)]
    parts.append(loft([bowl_ring(half, front, z, 4.5) for z, half, front in seat]).part("#e9eaec", 45))
    parts.append(loft([bowl_ring(half, front, z, 4 + (17.9 - half) * 0.8) for z, half, front in lid]).part("#f5f6f7", 45))
    gap = loft([bowl_ring(half, front, z, 5) for z, half, front in ((37.9, 16.8, 51), (38.2, 16.8, 51), (40.4, 16.8, 51))])
    parts.append(gap.part("#8e9296", 45))
    for x in (10.5, 25.5):
        hinge = Mesh()
        tube(hinge, [(x - 1.6, 3.4, 39.6), (x + 1.6, 3.4, 39.6)], 0.9, 10)
        parts.append(hinge.part("#d9dcdf", 60))
    return {"name": "wall-hung toilet", "size": {"width": 36, "depth": 53, "height": 43}, "parts": parts}


def build():
    page = sheet()
    models = {"sword": sword(page), "drip-candle": candle(page), "induction-hob": hob(page), "cutting-boards": cutting_boards(page), "chair": chair(page), "wall-toilet": toilet()}
    save(IMAGE, page)
    return models
