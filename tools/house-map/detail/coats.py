import numpy as np

from models import wardrobe

from .bake import Mesh, Stamp, View, save, sheet, smooth, tube
from .cloth import Canvas, hang

HOOKS_AT = [(360, 18), (447, 26), (540, 35), (710, 51), (793, 58), (875, 66), (955, 73.5), (1036, 81), (1112, 88)]
ORANGE = "#d9702a"


class Sight:
    @staticmethod
    def seen(where):
        us, xs = zip(*HOOKS_AT)
        return np.interp(where[:, 0], xs, us, left=None) + np.minimum(0, where[:, 0] - xs[0]) * 11 + np.maximum(0, where[:, 0] - xs[-1]) * 11, Sight.down(where[:, 2])

    @staticmethod
    def down(z):
        return 690 + (168 - z) * 6.4

    @staticmethod
    def place(u, v):
        us, xs = zip(*HOOKS_AT)
        x = np.interp(u, us, xs) + min(0, u - us[0]) / 11 + max(0, u - us[-1]) / 11
        return x, 168 - (v - 690) / 6.4


FLIGHT, NORTH = Stamp("INSERT BEFORE FLIGHT", "ARIALNB.TTF"), Stamp("RICHA", "arialbi.ttf")


def gray_shell(c):
    c.line([(345, 715), (330, 790), (300, 850), (285, 960)], 1.6, "#3f434b")
    c.line([(365, 800), (345, 860), (270, 985)], 1.4, "#454952")
    c.fill([(357, 797), (390, 797), (390, 806), (378, 806), (390, 819), (380, 819), (366, 806), (357, 806)], "#3c4048")
    if c.layer == 1:
        c.patch([(282, 1100, 1), (330, 1060), (387, 1015, 1), (390, 1200, 1), (330, 1215), (296, 1180)], "#4c515a")
        for i in range(5):
            c.line([(290 + 2 * i, 1108 + 24 * i), (335, 1082 + 25 * i), (388, 1052 + 27 * i)], 2.2, "#363a41")
        c.fill([(240, 1140), (285, 1130), (285, 1168), (240, 1172)], "#212226")
        c.fill([(284, 1255), (304, 1250), (308, 1270), (288, 1276)], ORANGE)
        c.fill([(240, 1310), (400, 1310), (400, 1400), (240, 1400)], "#25272b")
    c.drape(0.6, 2)


def riding_trousers(c):
    c.fill([(400, 745), (540, 770), (540, 812), (400, 790)], "#26272b")
    c.line([(440, 798), (480, 808), (530, 824)], 2.6, "#8b8d90")
    c.line([(408, 870), (432, 920), (462, 972)], 3, "#33353a")
    c.line([(408, 870), (432, 920), (462, 972)], 1, "#75777b")
    c.fill([(519, 870), (533, 870), (533, 890), (519, 890)], ORANGE)
    c.line([(500, 850), (470, 1010), (440, 1100)], 1.6, "#0c0c0d")
    if c.layer == 2:
        c.text(NORTH, (437, 1130), (18, -110), 14, "#2f3136")
    c.line([(390, 1240), (460, 1215), (530, 1240)], 1.6, "#0c0c0d")
    c.line([(392, 1400), (460, 1385), (530, 1400)], 1.6, "#0c0c0d")
    c.line([(398, 1430), (400, 1600)], 2.4, "#3a3c40")
    c.drape(0.9, 5)


def rain_jacket(c):
    c.fill([(525, 690), (565, 690), (580, 950), (525, 945)], "#cfe02f")
    c.fill([(565, 700), (560, 760), (585, 850), (583, 935), (598, 937), (608, 850), (606, 780)], "#cfe02f")
    c.fill([(548, 715), (566, 760), (578, 850), (576, 890), (560, 800)], "#1c1d20")
    c.fill([(530, 1043), (574, 1048), (574, 1055), (530, 1050)], "#dcdee0")
    c.line([(602, 945), (605, 1100), (598, 1290)], 2.4, "#3c3e43")
    c.line([(620, 930), (680, 965), (722, 1050)], 1.8, "#0d0d0f")
    c.fill([(674, 1342), (690, 1338), (690, 1354), (676, 1356)], "#c93a2b")
    c.drape(1.1, 7)


def quilted(c):
    c.ribs([(800, 690, 1), (930, 690, 1), (935, 790, 1), (795, 790, 1)], "#454b45", "#626960", 9)
    for v in range(960, 1420, 74):
        c.line([(715, v + 14), (830, v + 2), (950, v + 10)], 2, "#3b403b")
        c.line([(715, v + 19), (830, v + 7), (950, v + 15)], 1.2, "#6b7269", 0.6)
    c.line([(850, 940), (838, 1100), (846, 1300)], 2, "#3b403b")
    c.line([(885, 940), (888, 1200), (870, 1400)], 1.6, "#3b403b")
    c.oval((775, 1278), 9, 9, 0, "#2b2f2c")
    c.oval((775, 1278), 5, 5, 0, "#8b8f8a")
    c.drape(0.55, 9)


def hood(c):
    c.line([(705, 806), (780, 848), (850, 900), (925, 902), (968, 830)], 2.4, "#373c37", closed=False)
    c.line([(705, 812), (780, 854), (850, 906), (925, 908), (968, 836)], 1.2, "#6b7269", 0.6)
    c.line([(850, 740), (838, 800), (846, 895)], 2, "#3b403b")
    c.fill([(700, 842), (780, 890), (850, 936), (930, 936), (970, 880), (970, 960), (700, 960)], "#2c302c", 0.55)
    c.drape(0.7, 11)


def strap(c):
    c.line([(960, 700), (965, 900)], 2, "#1b1c1f")
    c.drape(0.5, 13)


def orange_fleece(c):
    grain = np.random.default_rng(4).random(len(c.where))
    c.color *= (0.93 + 0.14 * grain)[:, None]
    c.line([(972, 916), (1068, 922)], 2, "#8e2f1c")
    c.line([(958, 1092), (1040, 1094)], 1.6, "#8e2f1c")
    c.line([(968, 930), (958, 1100), (952, 1320)], 2.6, "#7b2817")
    c.line([(1085, 940), (1100, 1100), (1112, 1280)], 2.6, "#7b2817")
    for i, wide in enumerate((22, 30, 18) if c.layer == 0 else ()):
        c.fill([(1040 - wide, 1012 + 8 * i), (1040, 1012 + 8 * i), (1040, 1017 + 8 * i), (1040 - wide, 1017 + 8 * i)], "#e9c8b8")
    c.fill([(1005, 1338), (1112, 1338), (1112, 1390), (1005, 1390)], "#a53722")
    c.drape(0.5, 15)


def flat(value):
    return lambda v: value


def body(top, deep, back=28):
    return {"deep": lambda v: 1.4 + (deep - 1.4) * min(1, max(0, (v - top) / 260)) ** 0.8, "y": lambda v: back + 3 * max(0, 1 - (v - top) / 160), "steps": 18}


GARMENTS = [
    (gray_shell, "#5d626c", [
        {**body(705, 10), "rows": [(705, 345, 378), (760, 322, 398), (860, 300, 420), (1000, 282, 425), (1200, 270, 420), (1330, 275, 415)]},
        {"rows": [(800, 312, 385), (850, 288, 392), (960, 262, 392), (1080, 252, 390), (1180, 250, 386), (1290, 268, 384), (1360, 300, 372)], "y": lambda v: 39 + 1.5 * np.sin(v / 90), "deep": flat(5.2), "steps": 20},
    ]),
    (riding_trousers, "#1c1d20", [
        {**body(715, 10), "rows": [(715, 425, 470), (745, 418, 540), (800, 410, 545), (950, 395, 545), (1150, 388, 552), (1300, 400, 560)]},
        {"rows": [(1080, 470, 590), (1250, 480, 592), (1400, 500, 592), (1540, 530, 588)], "y": flat(24), "deep": flat(6), "steps": 12},
        {"rows": [(1000, 392, 540), (1150, 386, 538), (1300, 384, 536), (1450, 384, 534), (1612, 386, 530)], "y": lambda v: 33 + 1.5 * np.sin(v / 100), "deep": flat(7), "steps": 18},
    ]),
    (rain_jacket, "#1d1e21", [
        {**body(690, 11), "rows": [(690, 532, 556), (740, 530, 600), (850, 535, 650), (950, 540, 690), (1100, 545, 720), (1250, 555, 715), (1385, 570, 640)]},
        {"rows": [(930, 610, 672), (980, 602, 712), (1100, 598, 725), (1250, 600, 718), (1340, 628, 712), (1382, 660, 700)], "y": lambda v: 37 + np.sin(v / 80), "deep": flat(4.8), "steps": 18},
    ]),
    (quilted, "#565c55", [
        {**body(695, 10), "rows": [(695, 850, 885), (715, 822, 915), (780, 790, 935), (950, 740, 945), (1150, 735, 948), (1300, 750, 945)]},
        {"rows": [(910, 770, 830), (1000, 752, 838), (1100, 738, 830), (1200, 722, 812), (1300, 722, 802), (1322, 750, 800)], "y": flat(34), "deep": flat(4.6), "steps": 18},
        {"rows": [(880, 850, 920), (960, 838, 936), (1100, 834, 938), (1250, 826, 930), (1360, 816, 904), (1412, 818, 890)], "y": flat(39.5), "deep": flat(5), "steps": 18},
    ]),
    (hood, "#5b6159", [{"rows": [(742, 812, 912), (770, 768, 940), (800, 736, 955), (828, 713, 961), (855, 712, 961), (882, 732, 958), (912, 768, 948), (940, 808, 925)], "y": lambda v: 36 + 3 * np.sin((v - 735) / 200 * np.pi), "deep": lambda v: 4 + 4.5 * np.sin(max(0.05, (v - 735) / 205) * np.pi), "steps": 14, "sleeve": False}]),
    (strap, "#303237", [{**body(692, 7, 22), "rows": [(692, 945, 968), (800, 935, 985), (1000, 930, 990), (1300, 925, 975)]}]),
    (orange_fleece, "#c3462b", [
        {**body(735, 9), "rows": [(735, 1012, 1068), (800, 998, 1088), (900, 972, 1092), (1050, 958, 1102), (1200, 950, 1112), (1325, 950, 1108)]},
        {"rows": [(900, 1040, 1085), (1000, 1030, 1098), (1150, 1020, 1112), (1300, 1008, 1110), (1378, 1015, 1100)], "y": flat(35), "deep": flat(4.6), "steps": 16},
        {"rows": [(740, 1016, 1080), (800, 1000, 1090), (870, 982, 1080), (922, 970, 1068)], "y": flat(37), "deep": flat(3.2), "steps": 8, "sleeve": False},
    ]),
]


def rail_hook(x):
    ring, hook = Mesh(), Mesh()
    tube(ring, [(x - 1.3, 28, 173.3), (x + 1.3, 28, 173.3)], 2.3, 16)
    tube(hook, [(x, 30, 173), (x, 31.2, 171.4), (x, 30.6, 169.6), (x, 30.4, 168), (x, 31.4, 166.9), (x, 32.9, 167.1), (x, 33.6, 168.6)], 0.5, 7)
    return [ring.part("#18191b", 50), hook.part("#18191b", 60)]


SCARVES = [
    ("#2c2a2e", 1.8, 11, 145.5), ("#4a4536", 9.2, 15, 143.5), ("#2f8391", 14.4, 25.2, 146), ("#a5352f", 24.4, 27.6, 152),
]


def scarf_paint(index):
    def paint(where, normal):
        base = [np.array(v) for v in ((42, 40, 44), (78, 72, 56), (47, 131, 145), (165, 53, 47))][index]
        color = np.tile(base.astype(float), (len(where), 1))
        y, z = where[:, 1], where[:, 2]
        if index == 2:
            size = 1.5
            row = np.round(z / (size * 1.5))
            offset = (row % 2) * size * 0.87
            col = np.round((y - offset) / (size * 1.74))
            du, dv = np.abs(y - offset - col * size * 1.74), np.abs(z - row * size * 1.5)
            inside = np.maximum(du / 0.87, du * 0.575 + dv) < size * 0.8
            color[inside & (y > 17.2)] = (36, 66, 76)
        if index == 1:
            blotch = np.sin(y * 2.1 + 1.7 * np.sin(z * 0.9)) + np.sin(z * 1.6 + 1.3 * np.sin(y * 1.3))
            color[blotch > 0.7] = (52, 48, 38)
            color[blotch < -0.9] = (101, 94, 74)
        if index == 0:
            blotch = np.sin(y * 1.2 + 1.5 * np.sin(z * 0.45)) + np.sin(z * 0.8)
            color[blotch > 0.9] = (62, 57, 62)
        fold = np.sin(2 * np.pi * (y / 2.6 + z / 60 + 0.25 * np.sin(z / 5)))
        return color * (1 + 0.13 * fold)[:, None]

    return paint


def scarves(page, name):
    parts = []
    for i, (color, front, back, low) in enumerate(SCARVES):
        rows = [(low, 2.9), (low + 1, 3.3), (150 if low < 149 else 156, 3.1), (165, 2.9), (171, 3.1), (174, 3.0), (175.6, 1.7)]
        table = smooth(rows, 12)
        middle, half = (front + back) / 2, (back - front) / 2
        grid = []
        for z, deep in table:
            turns = np.linspace(0, 2 * np.pi, 18, endpoint=False)
            wave = 0.35 * np.sin(5 * turns + z / 7)
            slim = 0.7 if i == 3 else 1
            grid.append([(8.2 + np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.6 * (deep + w) * slim, middle + np.sign(np.sin(t)) * abs(np.sin(t)) ** 0.6 * half * (1 - 0.12 * max(0, (z - 165) / 10)), z + 0.5 * np.sin(2 * t + i)) for t, w in zip(turns, wave)])
        mesh = Mesh()
        base = mesh.add(np.array(grid), closed=True)
        mesh.cap(base, 18, len(grid) - 1, np.array(grid[-1]).mean(0) + (0, 0, 0.3))
        mesh.cap(base, 18, 0, np.array(grid[0]).mean(0), up=False)
        points = np.array(mesh.points)
        lo, hi = points.min(0) - 0.1, points.max(0) + 0.1
        prints = []
        view = View((0, lo[1], lo[2]), (0, hi[1] - lo[1], 0), (0, 0, hi[2] - lo[2]), (904 if i % 2 else 784, 256 * (i // 2), 118, 254))
        view.draw(page, mesh, scarf_paint(i), least=0.1, bleed=True)
        prints.append(view.print(name, page, 40))
        parts.append(mesh.part(color, 70, prints=prints))
    return parts


def baked(seed, garment, box, page, name):
    paint, base, shapes = garment
    left, top, wide, tall = box
    share = wide / len(shapes)
    result = []
    for i, shape in enumerate(shapes):
        mesh = hang(shape["rows"], Sight, shape["y"], shape["deep"], shape["steps"], folds=0.5, seed=seed + i, sleeve=shape.get("sleeve", i > 0))
        points = np.array(mesh.points)
        low, high = points.min(0) - 0.2, points.max(0) + 0.2
        view = View((low[0], 60, low[2]), (high[0] - low[0], 0, 0), (0, 0, high[2] - low[2]), (round(left + i * share), top, int(share) - 2, tall))

        def cover(where, normal, i=i):
            canvas = Canvas(where, normal, Sight, base, i)
            paint(canvas)
            return canvas.color

        view.draw(page, mesh, cover, least=0.12, bleed=True)
        result.append(mesh.part(base, 70, prints=[view.print(name, page, 60)]))
    return result


def string(points, size, color):
    mesh = Mesh()
    tube(mesh, points, size, 7)
    return mesh.part(color, 60)


def drawstring_bag(x, y, z, wide, deep, tall, seed, color="#1b1c1f"):
    rows = [(0, 0.8), (0.06, 0.94), (0.3, 1), (0.6, 0.94), (0.8, 0.68), (0.9, 0.34), (0.95, 0.2), (1, 0.3)]
    turns = np.linspace(0, 2 * np.pi, 26, endpoint=False)
    grid = []
    for up, size in smooth(rows, 18):
        pleat = (0.03 + 0.16 * max(0, up - 0.55)) * np.sin(9 * turns + seed) + 0.05 * np.sin(3 * turns + seed + up * 5)
        reach = size * (1 + pleat)
        grid.append(np.stack([x + wide / 2 * reach * np.cos(turns), y + deep / 2 * reach * np.sin(turns), np.full(26, z + tall * up) + 0.4 * np.sin(4 * turns + seed) * (up > 0.93)], 1))
    mesh = Mesh()
    base = mesh.add(np.array(grid), closed=True)
    mesh.cap(base, 26, len(grid) - 1, grid[-1].mean(0) - (0, 0, 1))
    neck = z + tall * 0.945
    reach = wide * 0.115
    loop = [(x + reach * np.cos(t), y + deep * 0.13 * np.sin(t), neck) for t in np.linspace(0, 2 * np.pi, 13)]
    tail = [(x + reach, y, neck), (x + reach + 2, y + 2, neck - 1), (x + reach + 3.5, y + deep * 0.4, neck - tall * 0.25), (x + reach + 2.5, y + deep * 0.52, z + tall * 0.25)]
    return [mesh.part(color, 45), string(loop, 0.4, "#111214"), string(tail, 0.35, "#111214")]


def slumped_bag(x, y, z, wide, deep, tall, seed):
    turns = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    grid = []
    for up, size in smooth([(0, 0.86), (0.12, 0.98), (0.4, 1), (0.7, 0.86), (0.9, 0.55), (1, 0.2)], 14):
        crumple = 0.05 * np.sin(5 * turns + seed + 4 * up) + 0.035 * np.sin(11 * turns - 7 * up)
        around = size * (1 + crumple)
        lift = 0.1 * tall * np.sin(2 * turns + seed) * up
        grid.append(np.stack([x + wide / 2 * around * np.cos(turns), y + deep / 2 * around * np.sin(turns), z + tall * up + lift], 1))
    mesh = Mesh()
    base = mesh.add(np.array(grid), closed=True)
    mesh.cap(base, 28, len(grid) - 1, grid[-1].mean(0) + (0, 0, 0.3))
    return mesh.part("#1c1d20", 45)


def shelf():
    top = 193
    return [
        slumped_bag(20, 17, top, 34, 28, 13, 1),
        slumped_bag(23, 15, top + 9, 27, 24, 18, 3),
        *drawstring_bag(30, 25, top, 15, 13, 14, 2),
        *drawstring_bag(14, 27, top, 14, 12, 13, 5),
        *drawstring_bag(44, 27, top, 9, 9, 8, 4),
        *drawstring_bag(52, 11, top, 16, 17, 27, 7),
        *drawstring_bag(67, 10, top, 13, 15, 25, 9),
        string([(20, 30, top + 6), (22, 33.5, top + 3), (26, 34.5, top + 0.6), (31, 34, top + 0.6), (35, 33, top + 0.6)], 0.4, "#111214"),
        wardrobe.soft(0.6, 2, top, 7, 15, 1.8, 0.7, "#b9a58e"),
        wardrobe.box(0.4, 21, top, 4, 12, 2.4, "#222428"),
        wardrobe.box(0.3, 22, top + 0.6, 0.3, 4, 1.2, "#8d9196"),
    ]


def keys(page, name):
    x = 88
    parts = []
    for i, (color, tilt) in enumerate((("#b9bcc0", -0.8), ("#9da1a6", 0.1), ("#6fa6d2", 1.1), ("#c4c7ca", 0.6))):
        parts.append(string([(x + 0.3 * i - 0.5, 33.2, 166.6), (x + tilt, 33.6, 163), (x + tilt * 1.6, 33.8, 159 - i % 2)], [(0.75, 0.2)] * 3, color))
    tag = Mesh()
    grid = np.array([[(x + sx, 34 + dy, z) for sx, dy in ((-1.5, 0), (-1.5, 0.3), (1.5, 0.3), (1.5, 0))] for z in (139.5, 158.5)])[:, ::-1]
    base = tag.add(grid, closed=True)
    tag.cap(base, 4, 1, grid[1].mean(0))
    tag.cap(base, 4, 0, grid[0].mean(0), up=False)
    view = View((x - 1.5, 60, 139.5), (3, 0, 0), (0, 0, 19), (784, 516, 60, 380))

    def paint(where, normal):
        color = np.tile(np.array([196.0, 42, 34]), (len(where), 1))
        along, down = (where[:, 2] - 140.3) / 17.4, ((x + 0.75) - where[:, 0]) / 1.5
        color[FLIGHT.at(along, down)] = (240, 236, 230)
        return color

    view.draw(page, tag, paint, bleed=True)
    parts.append(tag.part("#c42a22", 30, prints=[view.print(name, page, 60)]))
    parts.append(string([(x + 0.4, 33.2, 166.8), (x + 0.6, 34, 163), (x, 34.1, 158.4)], 0.2, "#c42a22"))
    return parts


def build():
    name = "hall-coats.webp"
    page = sheet()
    boxes = [(0, 0, 260, 512), (260, 0, 300, 512), (560, 0, 220, 512), (0, 512, 380, 512), (380, 512, 130, 200), (380, 714, 130, 308), (512, 512, 268, 512)]
    parts = [part for _, x in HOOKS_AT for part in rail_hook(x)]
    for i, (garment, box) in enumerate(zip(GARMENTS, boxes)):
        parts += baked(30 * i + 2, garment, box, page, name)
    parts += scarves(page, name) + keys(page, name)
    parts.append(string([(80.2, 33, 167), (78.5, 34, 165.6), (77.8, 34.5, 163.6), (80, 34.5, 164.6), (82, 33.6, 165)], (0.5), "#e9e9e6"))
    parts.append(slumped_bag(48, 13, 125, 25, 17, 41, 6))
    parts += shelf()
    parts += wardrobe.tray(46, 4, 48, 42)
    for x in (55, 65.5):
        parts += wardrobe.shoe(x, 12, "#1f2023", "#0f1011")
    for x in (75, 84.6):
        parts += wardrobe.shoe(x, 14, "#8f959c", "#eeefef")
    save(name, page)
    return {"hall-coats": {"name": "Hall coats", "size": {"width": 101, "depth": 48, "height": 222}, "parts": parts}}
