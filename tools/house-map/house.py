import json
import math
from pathlib import Path

import models as M
from models import box, disc

OAK, STEEL = "#c79f6b", "#1f2023"
W = "#eceef0"

def bookcase():
    d, h, t = 35, 202, 2.5
    parts = []
    for x, w, doors in ((0, 90, True), (90, 60, False), (150, 90, True)):
        parts += [box(x, 0, 0, t, d - 2, h), box(x + w - t, 0, 0, t, d - 2, h), box(x + t, 0, 0, w - 2 * t, 1, h), box(x + t, 1, h - 5, w - 2 * t, d - 3, 5), box(x + t, 1, 0, w - 2 * t, d - 3, 8)]
        parts += [box(x + t, 1, z, w - 2 * t, d - 4, t) for z in ((92, 127, 160) if doors else (33, 60, 92, 127, 160))]
        if not doors: continue
        for left in (x + .4, x + w / 2 + .2):
            wide = w / 2 - .6
            parts += [box(left, d - 2, 8, wide, 1.4, 85)]
            parts += [box(a, d - .6, z, b, .6, c) for a, z, b, c in ((left, 8, 5, 85), (left + wide - 5, 8, 5, 85), (left + 5, 8, wide - 10, 5), (left + 5, 88, wide - 10, 5))]
        parts += [box(x + w / 2 + s, d, 84, 1.2, 1.5, 6, "#8b8f94") for s in (-4, 2.8)]
    return {"size": {"width": 240, "depth": d, "height": h}, "parts": parts}

def rack40():
    w, d, h = 80, 40, 180
    parts = [box(x, y, 0, 2.5, 4, h, W) for x in (0, w - 2.5) for y in (0, d - 4)]
    levels = (8, 42, 76, 110, 144, h - 5)
    parts += [box(2.5, 0, z, w - 5, d, 2.5, W) for z in levels]
    parts += [box(x, 3, z + 2.5, 34, d - 5, 20, "#e4e9ec", alpha=.32) for z in levels[:-1] for x in (4.5, 41.5)]
    parts += [box(x - .5, 2.5, z + 22.5, 35, d - 4, 1.5, "#eaeff2", alpha=.5) for z in levels[:-1] for x in (4.5, 41.5)]
    return {"size": {"width": w, "depth": d, "height": h}, "parts": parts}

def director():
    wood, canvas = "#b98a55", "#d8d0c0"
    parts = [box(x, y, 0, 3, 3, 62, wood) for x in (0, 53) for y in (4, 42)]
    parts += [box(x, 0, 62, 5, 48, 2.5, wood) for x in (-1, 52)]
    parts += [box(x, 0, 2, 3, 48, 3, wood) for x in (0, 53)]
    parts += [box(3, 4, 44, 50, 40, 2, canvas), box(x := 0, 2, 62, 3, 3, 28, wood), box(53, 2, 62, 3, 3, 28, wood), box(2, 2, 72, 52, 2, 17, canvas)]
    return {"size": {"width": 56, "depth": 48, "height": 90}, "parts": parts}

def desk():
    w, d, seam = 230, 80, 160
    front = [[seam * t, d - 10 * 4 * t * (1 - t)] for t in (i / 14 for i in range(15))]
    beech, metal = "#cf9a5c", "#8f959b"
    parts = [{"extrude": {"polygon": [[0, 0], [seam, 0]] + front[::-1], "height": 3}, "position": [0, 0, 71], "color": beech, "concave": True}, box(seam + .3, 0, 71, w - seam - .3, d, 3, beech)]
    for x in (8, w - 14):
        parts += [box(x, 34, 5, 6, 8, 66, metal), box(x - 1, 6, 2, 8, d - 18, 3.5, metal)]
    parts += [box(14, 36, 62, w - 30, 4, 5, metal)]
    return {"size": {"width": w, "depth": d, "height": 74}, "parts": parts}

def panel(x, z, w, h, y, color):
    return {"profile": [[round(x, 2), round(z, 2)], [round(x + w, 2), round(z, 2)], [round(x + w, 2), round(z + h, 2)], [round(x, 2), round(z + h, 2)]], "y": [y - .1, y], "color": color, "plain": True}

def grid(columns, rows, step, part):
    return {"repeat": rows, "step": [0, 0, step[1]], "part": {"repeat": columns, "step": [step[0], 0, 0], "part": part}}

def drawer_cabinet(x, z, mixed):
    w, h, d, cell = 52, 37, 15.4, (6.35, 4.475)
    parts = [box(x, 1, z, w, d, h, "#2b3f86")]
    def drawers(columns, rows, wide, tall, low):
        left, bottom, step = x + .6, z + .6 + low * cell[1], (wide * cell[0], tall * cell[1])
        broad, high = step[0] - .5, step[1] - .5
        pull = min(2, broad * .45) if wide < 4 else 4
        return [grid(columns, rows, step, part) for part in (
            box(left + .25, d + 1, bottom + .25, broad, .5, high, "#9aa5b4"),
            panel(left + step[0] / 2 - pull / 2, bottom + .4, pull, .9, d + 1.6, "#1d2025"),
            panel(left + step[0] / 2 - pull * .6, bottom + high * .62, pull * 1.2, .9, d + 1.6, "#eef0f2"))]
    if not mixed: return parts + drawers(8, 8, 1, 1, 0)
    return parts + drawers(8, 4, 1, 1, 4) + drawers(4, 1, 2, 2, 2) + drawers(2, 1, 4, 2, 0)

def box_rack(x, z):
    w, d, h, black, clear = 32, 25, 29, "#1c1d20", "#e4e9ec"
    parts = [box(x, 2, z, w, d, 1.2, black), box(x, 2, z + h - 1.4, w, d, 1.4, black), box(x + 1, 2, z + 1.2, w - 2, .8, h - 2.6, black)]
    parts += [box(a, b, z + 1.2, 1.4, 4, h - 2.6, black) for a in (x, x + w - 1.4) for b in (2, 2 + d - 4)]
    level = lambda part: {"repeat": 4, "step": [0, 0, 6.6], "part": part}
    parts += [level(box(a, 6, z + 1.2, 1.4, d - 8, 1.2, black)) for a in (x, x + w - 1.4)]
    parts += [level(part) for part in (
        box(x + 2.2, 4, z + 1.9, w - 4.4, d - 3, 3.4, "#b9582f"), box(x + 1.8, 3.6, z + 1.6, w - 3.6, d - 2, 5, clear, alpha=.3), box(x + 1.8, 3.6, z + 6.6, w - 3.6, d - 2, .5, clear, alpha=.45),
        box(x + 7, d + 1.8, z + 3, 1.4, 2.2, 1.2, clear), box(x + w - 8.4, d + 1.8, z + 3, 1.4, 2.2, 1.2, clear), box(x + 7, d + 4, z + 3, w - 14, 1, 1.2, clear),
        box(x + 3, d + 1.8, z + 4.4, 2, .6, 2, clear), box(x + w - 5, d + 1.8, z + 4.4, 2, .6, 2, clear))]
    return parts

def table():
    w, d = 140, 75
    birch = "#d9c79c"
    parts = [box(0, 0, 70, w, d, 4, birch), box(0, 0, 0, 4, d, 70, birch), box(w - 4, 0, 0, 4, d, 70, birch), box(4, 2, 40, w - 8, 2, 30, birch)]
    parts += [box(18, 20, 74, 94, 53, .4, "#2e7d68"), box(w - 36, 20, 2, 29, 45, 66, "#2a2c30")]
    parts += [box(w - 35, 65, 4 + 10.7 * i, 27, .8, 9.7, "#34373c") for i in range(6)] + [box(w - 26, 65.8, 9.5 + 10.7 * i, 9, 1.4, .8, "#b9bec4") for i in range(6)]
    parts += drawer_cabinet(33, 74, True) + drawer_cabinet(86, 74, True) + drawer_cabinet(33, 111, False) + box_rack(.5, 74) + box_rack(.5, 103)
    return {"size": {"width": w, "depth": d, "height": 148}, "parts": parts}

def cube_cabinet():
    w, d, h, t, black = 40, 40, 147, 3, "#23262b"
    parts = [box(0, 0, 0, t, d, h, black), box(w - t, 0, 0, t, d, h, black), box(t, 0, 0, w - 2 * t, 1.5, h, "#1a1c1f")]
    parts += [box(t, 1.5, z, w - 2 * t, d - 1.5, t, black) for z in (0, 28.8, 57.6, 86.4, 115.2, h - t)]
    parts += [box(t + .4, d - 3, z + t + .4, w - 2 * t - .8, 2, 25, "#2c3036") for z in (0, 28.8)]
    return {"size": {"width": w, "depth": d, "height": h}, "parts": parts}

def bedside():
    w, d, h, t = 40, 40, 55, 4
    parts = [box(0, 0, h - t, w, d, t, W), box(0, 0, 0, t, d, h - t, W), box(w - t, 0, 0, t, d, h - t, W), box(t, 0, 8, w - 2 * t, 1, h - t - 8, W)]
    parts += [box(t, 1, 35, w - 2 * t, d - 4, t / 2, W), box(t, 1, 8, w - 2 * t, d - 2, t, W)]
    return {"size": {"width": w, "depth": d, "height": h}, "parts": parts}

def office_chair():
    gray, black = "#5a5b5c", "#1b1c1e"
    def strut(a, b, z, wide, tall):
        size = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / size * wide / 2, (b[0] - a[0]) / size * wide / 2
        return {"extrude": {"polygon": [[round(x, 2), round(y, 2)] for x, y in ((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny))], "height": tall}, "position": [0, 0, z], "color": gray, "taper": 1}
    feet, hub, inner = [(8, 8), (52, 8), (52, 52), (8, 52)], (30, 30), [(30, 18), (42, 30), (30, 42), (18, 30)]
    parts = [strut(foot, inner[i + k], 8, 2.6, 2.4) for i, foot in enumerate(feet) for k in (0, -1)] + [strut(node, hub, 8, 3.4, 3.4) for node in inner]
    for x, y in feet:
        parts += [{"disc": 3.6, "position": [x, 0, 3.6], "y": [y - 1.6, y + 1.6], "color": black}, {"disc": 1.5, "position": [x, 0, 3.6], "y": [y - 1.8, y + 1.8], "color": "#2b2c2f"}, box(x - 1.1, y - 1.1, 6.6, 2.2, 2.2, 1.8, black)]
    parts += [{"cylinder": {"radius": 3, "height": 28}, "position": [27, 27, 11], "color": gray}, {"cylinder": {"radius": 1.8, "height": 6}, "position": [28.2, 28.2, 36], "color": gray}, box(19, 16, 40, 22, 26, 4, gray)]
    parts += [box(6, 9, 44, 48, 47, 3, gray), box(8.5, 11.5, 47, 43, 42, .6, gray)]
    for side in (1, -1):
        at = lambda x, wide: x if side > 0 else 60 - x - wide
        parts += [box(at(2.5, 17), 29, 41, 17, 5, 3, gray), box(at(1.5, 4), 28, 41, 4, 7, 25, gray), box(at(0, 8), 20, 66, 8, 24, 3, gray)]
        parts += [box(at(13, 2.6), 6, 48, 2.6, 2.6, 24, gray, lean=[-5 * side, -3], taper=1), box(at(8, 2.6), 3, 72, 2.6, 2.6, 35, gray, lean=[4 * side, -6], taper=1), box(at(26, 1.4), 1, 52, 1.4, 1.4, 48, gray, lean=[-11 * side, -5], taper=1)]
        parts += [box(at(26, 1.2), -4, 100, 1.2, 1.2, 18, gray, lean=[0, -1.5], taper=1)]
    parts += [box(15, 6.8, 49, 30, .8, 23, gray, lean=[0, -3], taper=1.3, alpha=.84), box(10.5, 3.8, 72, 39, .8, 34, gray, lean=[0, -6], taper=.82, alpha=.84)]
    parts += [box(14, 6, 48, 32, 2.6, 2.4, gray), box(12, -3, 105, 36, 2.6, 2.4, gray), box(27, -4.5, 88, 6, 3.4, 13, gray)]
    parts += [box(15, -4, 110, 30, 2, 1.8, gray), box(17, -1.5, 124, 26, 2, 1.8, gray), box(15, -4, 111, 1.8, 2, 14, gray, lean=[2, 2.5], taper=1), box(43.2, -4, 111, 1.8, 2, 14, gray, lean=[-2, 2.5], taper=1), box(16.5, -3.4, 111.5, 27, .8, 13, gray, lean=[0, 2.4], taper=.9, alpha=.84)]
    return {"size": {"width": 60, "depth": 60, "height": 126}, "parts": parts}

def printer():
    body, lid, panel, glass = "#26282c", "#1b1d20", "#303339", "#5d6b78"
    parts = [box(0, 0, 0, 40, 30, 11.5, body), box(.6, .6, 11.5, 38.8, 28.8, 1.4, lid, taper=.97), box(2, 1.5, 12.9, 36, 25.5, .7, "#202226", taper=.96), box(8, 1, 13, 24, 3, .9, "#2c2f34")]
    parts += [box(1.5, 30, 3.4, 37, 3.4, 7.6, panel, lean=[0, -2.6], taper=1), box(2, 30, .4, 36, .6, 2.6, "#0f1012"), box(8, 30, .8, 24, 11, .8, "#17181b"), box(13, 41, .8, 14, 3, 1.6, "#17181b")]
    front = lambda x, z, wide, tall, color: box(x, round(33.42 - .342 * (z - 3.4), 2), z, wide, .2, tall, color, lean=[0, round(-.342 * tall, 2)], taper=1, plain=False)
    parts += [front(15.5, 5.2, 7, 4.2, glass), front(3.6, 6.6, 6.4, 1.2, "#d9dcdf")] + [front(24.5 + 2.1 * i, 5.4 + 1.6 * j, 1.1, .8, "#a7adb4") for i in range(3) for j in range(2)] + [front(33, 6.6, 1.2, 1.2, "#d08a4a"), front(12, 6.6, .9, .9, "#7bbf6a")]
    return {"size": {"width": 40, "depth": 44, "height": 13.9}, "parts": parts}

def printer_cabinet():
    birch, inner = "#d9c79c", "#b9a679"
    parts = [box(0, 0, 67, 40, 50, 3, birch), box(0, 0, 0, 2.5, 50, 67, birch), box(37.5, 0, 0, 2.5, 50, 67, birch), box(2.5, 0, 0, 35, 1, 67, inner), box(2.5, 1, 3, 35, 48, 2, birch), box(2.5, 1, 50, 35, 47, 1.6, inner)]
    parts += [box(2.8, 47.6, 52, 34.4, 2, 14.6, "#f1f2f3"), box(13, 50.6, 59, 14, 1, 1.2, "#a9aeb3"), box(13, 49.6, 59, 1.2, 1.2, 1.2, "#a9aeb3"), box(25.8, 49.6, 59, 1.2, 1.2, 1.2, "#a9aeb3")]
    return {"size": {"width": 40, "depth": 50, "height": 70}, "parts": parts}

def sword():
    steel, dark, pewter, gold = "#c6cbd0", "#1b1c1f", "#7f858b", "#d9b77a"
    spot = lambda x, y: [round((x - 421) / 26 + 15, 2), round(103 + (832 - y) / 26, 2)]
    both = lambda half: [spot(421 + x, y) for x, y in half] + [spot(421 - x, y) for x, y in half[::-1] if x]
    shape = lambda half, near, far, color, **more: {"profile": both(half), "y": [near, far], "color": color, "concave": True, **more}
    plate = [(0, 465), (79, 452), (134, 428), (179, 415), (207, 430), (239, 480), (276, 530), (276, 560), (239, 600), (219, 650), (213, 720), (211, 810), (224, 850), (251, 895), (249, 960), (234, 1060), (199, 1190), (139, 1320), (70, 1412), (0, 1456)]
    parts = [shape(plate, 0, 1.5, dark), shape(plate, 1.5, 2, "#2a2423", taper=.94)]
    vines = [[(470, 655), (500, 650), (530, 670), (545, 700), (570, 690)], [(480, 640), (505, 610), (530, 595), (550, 600), (545, 615)], [(475, 600), (495, 580), (520, 560), (525, 545)], [(515, 565), (545, 570)], [(475, 700), (500, 690), (512, 705)], [(505, 650), (560, 675), (580, 668)],
             [(515, 940), (525, 960), (548, 955), (550, 930), (535, 908), (555, 900), (580, 920), (588, 950), (570, 980), (545, 1000), (530, 1030), (510, 1080), (492, 1130), (495, 1160), (540, 1215)],
             [(525, 975), (540, 1010), (552, 1050), (545, 1100), (520, 1150), (490, 1175), (475, 1210), (490, 1250), (517, 1272)], [(570, 975), (598, 975), (605, 1000)]]
    leaves = [(485, 515, 7), (508, 518, 8), (546, 635, 8), (564, 640, 7), (585, 660, 7), (575, 712, 8), (553, 575, 7), (537, 885, 13), (565, 1020, 12), (502, 1225, 15)]
    ornaments = []
    for vine in vines:
        for (ax, ay), (bx, by) in zip(vine, vine[1:]):
            size = math.dist((ax, ay), (bx, by))
            dx, dy = (bx - ax) / size, (by - ay) / size
            ornaments.append([(ax - dx - dy * 4.5, ay - dy + dx * 4.5), (bx + dx - dy * 4.5, by + dy + dx * 4.5), (bx + dx + dy * 4.5, by + dy - dx * 4.5), (ax - dx + dy * 4.5, ay - dy - dx * 4.5)])
    ornaments += [[(x, y - 1.6 * r), (x + .7 * r, y), (x, y + 1.6 * r), (x - .7 * r, y)] for x, y, r in leaves]
    parts += [{"profile": [spot(421 + side * (x - 421), y) for x, y in ring], "y": [2, 2.12], "color": gold, "plain": True} for ring in ornaments for side in (1, -1)]
    parts += [{"profile": [[15, 102], [17.3, 102], [16.7, 12], [15, 0]], "y": [3, 3.6], "color": steel}, {"profile": [[12.7, 102], [15, 102], [15, 0], [13.3, 12]], "y": [3, 3.6], "color": "#a2a9b0"}]
    parts += [{"profile": [[14.5, 97], [15.5, 97], [15.3, 36], [15, 33], [14.7, 36]], "y": [3.6, 3.7], "color": "#7c838a"}]
    parts += [box(x, 2, 101.5, .6, 3, 3, "#d5d9dd") for x in (11.7, 17.7)]
    parts += [shape([(0, 812), (99, 818), (229, 822), (269, 812), (307, 785), (324, 800), (336, 832), (324, 862), (307, 878), (274, 850), (229, 843), (99, 848), (49, 858), (19, 885), (0, 902)], 2.6, 4.6, pewter)]
    parts += [{"profile": [spot(421 + side * x, y) for x, y in ((298, 832), (318, 812), (324, 832), (318, 854))], "y": [4.6, 4.72], "color": dark} for side in (1, -1)]
    parts += [shape([(0, 525), (43, 525), (47, 650), (43, 812), (0, 812)], 2.2, 5, "#24272b"), shape([(0, 488), (40, 488), (44, 528), (0, 532)], 2.1, 5.1, steel)]
    parts += [panel(13.3, 104.8 + 1.9 * i, 3.4, .35, 5.1, "#3a3f45") for i in range(5)]
    parts += [shape([(0, 22), (58, 50), (88, 95), (97, 130), (70, 145), (42, 190), (30, 260), (30, 350), (38, 490), (0, 490)], 2.4, 4.8, pewter)]
    parts += [shape([(0, 45), (45, 65), (66, 100), (45, 120), (20, 160), (0, 205)], 4.8, 4.95, dark), shape([(0, 66), (24, 74), (33, 92), (0, 134)], 4.95, 5.05, gold), panel(14.85, 116.2, .3, 10.8, 4.95, "#dfe2e5")]
    return {"size": {"width": 30, "depth": 6, "height": 134.2}, "parts": parts}

def shower():
    chrome = "#c3c8cd"
    parts = [box(5, 14, 208, 28, 28, 1.5, chrome), box(17.5, 0, 210, 2.5, 30, 2, chrome), box(17.5, 4, 108, 2.5, 2.5, 103, chrome), box(17, 0, 176, 3.5, 5, 3, chrome)]
    parts += [box(4, 3, 104, 30, 5, 5, chrome), box(9, 0, 105, 3, 4, 3, chrome), box(26, 0, 105, 3, 4, 3, chrome), box(22, 6, 160, 3, 3, 22, chrome), {"cylinder": {"radius": 5.5, "height": 3}, "position": [18, 6, 181], "color": chrome}]
    return {"size": {"width": 38, "depth": 42, "height": 212}, "parts": parts}

def niche():
    black = "#121315"
    return {"size": {"width": 92, "depth": 5, "height": 32}, "parts": [box(0, 0, 0, 92, .6, 32, black), box(0, .6, 0, 92, 4, 1, "#24262a"), box(0, .6, 31, 92, 1, 1, "#24262a"), box(0, .6, 0, 1, 1, 32, "#24262a"), box(91, .6, 0, 1, 1, 32, "#24262a")]}

def wall_tap():
    return {"size": {"width": 16, "depth": 24, "height": 12}, "parts": [box(0, 3, 0, 16, 4, 4), box(2, 0, 1, 2, 3, 2), box(12, 0, 1, 2, 3, 2), box(7, 5, 4, 2, 2, 6), box(7, 5, 9, 2, 18, 2)]}

PIPE = [(647, 397), (607, 397), (607, 549), (576, 549), (576, 412), (209, 412), (209, 504), (484, 504), (484, 641), (882, 641), (882, 458), (760, 458), (760, 549), (729, 549), (729, 427), (913, 427), (913, 672), (454, 672), (454, 534), (147, 534), (147, 504), (178, 504), (178, 412), (147, 412), (147, 381), (622, 381), (622, 350), (117, 350), (117, 430), (147, 430), (147, 487), (117, 487), (117, 565), (423, 565), (423, 703), (944, 703), (944, 397), (699, 397), (699, 580), (790, 580), (790, 489), (837, 489), (837, 611), (515, 611), (515, 473), (239, 473), (239, 443), (545, 443), (545, 580), (638, 580), (638, 428), (647, 428)]
PIPE_SCALE = [(95, 287), (411, 201), (647, 90), (677, 80), (962, 0)]

def floor_heating():
    w, d, r = 287, 128, 5
    def across(x):
        for (a, p), (b, q) in zip(PIPE_SCALE, PIPE_SCALE[1:]):
            if x <= b: return p + (x - a) * (q - p) / (b - a)
    points = [(across(x), d - (y - 338) * d / 383) for x, y in PIPE]
    path = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        inn, out = math.dist(a, b), math.dist(b, c)
        s = min(r, inn / 2, out / 2)
        p = [b[k] + (a[k] - b[k]) * s / inn for k in (0, 1)]
        q = [b[k] + (c[k] - b[k]) * s / out for k in (0, 1)]
        path += [tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * b[k] + t * t * q[k] for k in (0, 1)) for t in (0, .25, .5, .75, 1)]
    path.append(points[-1])
    path = [p for i, p in enumerate(path) if i == 0 or math.dist(p, path[i - 1]) > .05]
    parts, half = [], 1.3
    normals = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        size = math.dist(a, b)
        normals.append((-(b[1] - a[1]) / size * half, (b[0] - a[0]) / size * half))
    side = lambda s: [[round(p[0] + s * n[0], 2), round(p[1] + s * n[1], 2)] for p, n in zip(path, normals)]
    ring = side(1) + side(-1)[::-1]
    parts = [{"extrude": {"polygon": ring, "height": 1.4}, "position": [0, 0, 0], "concave": True},
             {"extrude": {"polygon": [[0, 0], [201, 0], [201, 46], [w, 46], [w, d], [0, d]], "height": .1}, "position": [0, 0, 0], "concave": True, "hidden": True}]
    return {"size": {"width": w, "depth": d, "height": 1.4}, "parts": parts}

def vitrine():
    w, d, h, chrome = 37, 43, 163, "#b4babf"
    parts = [box(0, 0, 0, w, d, 5), box(0, 0, h - 5, w, d, 5), box(.8, .8, 5, w - 1.6, d - 1.6, h - 10, "#bfe3ee", alpha=.16)]
    parts += [box(x, y, 5, 1, 1, h - 10, chrome) for x in (1.2, w - 2.2) for y in (1.2, d - 2.2)]
    parts += [box(1.6, 1.6, z, w - 3.2, d - 3.2, .8, "#a9d6d0", alpha=.55) for z in (43, 81, 119)]
    return {"size": {"width": w, "depth": d, "height": h}, "parts": parts}

def monitor():
    foot, black, w = "#c2c6ca", "#15171a", 53
    parts = [box(16, 1, 0, 21, 20, 1.2, foot), box(24, 3, 1.2, 5, 2.5, 34, foot), box(21.5, 5.5, 24, 10, 3.5, 10, "#3a3e43")]
    parts += [box(.3, 9, 13, w - .6, 2.5, 32, "#a4a9ae"), box(0, 11.5, 13, w, .6, 32, black), box(.8, 12.1, 15, w - 1.6, .3, 29.4, "#27395c"), box(0, 12.1, 13, w, .2, 1.7, "#a4a9ae")]
    return {"size": {"width": w, "depth": 22, "height": 45}, "parts": parts}

def laptop():
    black, w, slope = "#17181b", 31.2, .3
    def slab(x, z, wide, tall, near, thick, color):
        return box(x, round(17 - slope * z + near, 2), z, wide, thick, tall, color, lean=[0, round(-slope * tall, 2)], taper=1)
    parts = [slab(0, .3, w, 20.6, -1.2, 1.2, black), slab(.4, 20.9, w - .8, 1.2, -1.6, 1.2, "#0e0f11"), slab(0, 22.1, w, 20.4, -.8, .8, black)]
    for z in (1.4, 22.8):
        parts += [slab(.6, z, w - 1.2, 18.8, 0, .12, "#2a3550"), slab(.6, z, w - 1.2, 1, .12, .1, "#1d2638"), slab(.6, z + 1, 4.4, 17.8, .12, .1, "#1a2233"), slab(6, z + 2.4, 22.5, 14, .12, .1, "#8d9bb4")]
    parts += [box(9, 2, 0, 13, .8, 17, "#2b2d31", lean=[0, 8.6], taper=1)]
    return {"size": {"width": w, "depth": 22, "height": 42.5}, "parts": parts}

def keyboard():
    dark, key = "#33373c", "#1f2226"
    parts = [box(0, 0, 0, 31, 21, .6, dark), box(1, 1, .6, 29, .9, .2, key)]
    parts += [box(1 + 2.42 * i, 2.4 + 2.05 * j, .6, 2.1, 1.75, .25, key) for i in range(12) for j in range(4)]
    parts += [box(1, 10.6, .6, 6.7, 1.75, .25, key), box(8.3, 10.6, .6, 12, 1.75, .25, key), box(20.6, 10.6, .6, 9.2, 1.75, .25, key), box(9, 13.2, .6, 13, 7, .1, "#2a2d32")]
    return {"size": {"width": 31, "depth": 21, "height": .85}, "parts": parts}

def desk_lamp():
    black = "#1a1b1e"
    tube = lambda x, y, z, r, h, taper=1, lean=(0, 0), color=black: {"cylinder": {"radius": r, "height": h}, "position": [x - r, y - r, z], "color": color, "taper": taper, "lean": list(lean)}
    parts = [tube(8, 14, 0, 3.6, 3.4), tube(8, 14, 3.4, 1.1, 2), box(5.6, 12.9, 5, 4.8, 2.2, 2.2, black), tube(8, 14, 6.5, .9, 33, lean=(-2, -2)), tube(6, 12, 37, 1.2, 3.2), box(3.6, 10.8, 39.4, 4.8, 2.4, 2.4, black)]
    parts += [box(4.6, 11, 41, 2.6, 2, 23, black, lean=[29, 8], taper=1), box(33, 18.4, 63, 4.4, 3.4, 3, black), box(35.6, 19.4, 64, 2.2, 2.2, 2, black, lean=[4, 2.4], taper=1)]
    parts += [tube(47, 27.5, 52, 8.6, 12, .95, (-2, -2.5)), tube(45, 25, 64, 8.17, 4.5, .84, (-.6, -.8)), tube(44.4, 24.2, 68.5, 6.86, 2.6, .55, (-.3, -.4)), tube(47, 27.5, 51.8, 7.9, .3, color="#f1ede0")]
    return {"size": {"width": 60, "depth": 40, "height": 71.1}, "parts": parts}

def sewing_machine():
    cream, navy = "#ebe7da", "#262b45"
    parts = [box(0, 3, 6, 14, 15, 2.5, cream), box(1.5, 4, 0, 1.2, 1.2, 6, cream), box(1.5, 15.5, 0, 1.2, 1.2, 6, cream), box(12, 1, 0, 38, 17, 8.5, cream)]
    parts += [box(37, 1, 8.5, 13, 16, 13, cream), box(12, 1, 21.5, 38.5, 16, 8.5, cream), box(12, 3, 16, 9, 12, 5.5, cream)]
    parts += [box(12.3, 17, 23.6, 38, .4, 4.6, "#1c2023"), box(12.3, 17, 21.8, 38, .4, 1.6, navy), box(38, 17, 9.5, 11, .4, 11.4, navy), box(39.5, 17.4, 17.2, 6, .2, 2.6, "#93a08f")]
    parts += [box(38.8 + 1.65 * i, 17.4, 10.2 + 1.5 * j, 1.25, .2, 1.1, "#a9aec6") for i in range(6) for j in range(4)]
    parts += [box(16, 9, 8.6, .8, .8, 7.6, "#aab0b6"), box(13.5, 6, 8.5, 9, 9, .2, "#aab0b6"), box(12, 18, .8, 37, .2, .9, "#6b3345"), box(50.5, 5, 23, 1.6, 7, 5.5, cream), box(18, 6, 30, 1, 1, 1.5, "#aab0b6")]
    return {"size": {"width": 52, "depth": 20, "height": 31}, "parts": parts}

def basket():
    w, d, h, t = 42, 30, 90, 2.5
    parts = [box(x, y, 0, t, t, h, STEEL) for x in (0, w - t) for y in (0, d - t)]
    parts += [box(0, y, z, w, t, t, STEEL) for y in (0, d - t) for z in (0, 26, h - t)]
    parts += [box(x, 0, z, t, d, t, STEEL) for x in (0, w - t) for z in (0, 26, h - t)]
    parts += [box(t, t, 1, w - 2 * t, d - 2 * t, 1.5, OAK), box(t, t, 26.5, w - 2 * t, d - 2 * t, 1.2, "#a8cfc6"), box(t, t, h - 2, w - 2 * t, d - 2 * t, 1.5, OAK)]
    return {"size": {"width": w, "depth": d, "height": h}, "parts": parts}

def hat(colour):
    return {"size": {"width": 30, "depth": 12, "height": 30}, "parts": [disc(15, 15, 15, 0, 1.5, colour), disc(15, 15, 8.5, 1.5, 11, colour, 0.8)]}

def tap():
    return {"size": {"width": 4, "depth": 16, "height": 20}, "parts": [box(0, 0, 0, 4, 4, 20), box(0.5, 4, 14, 3, 12, 2.5)]}

HEATING = floor_heating()
NEW = {"floor-heating": HEATING, "cube-cabinet": cube_cabinet(), "bedside": bedside(), "office-chair": office_chair(), "sword": sword(), "printer": printer(), "vitrine": vitrine(), "printer-cabinet": printer_cabinet(), "keyboard": keyboard(), "desk-lamp": desk_lamp(), "sewing-machine": sewing_machine(), "rain-shower": shower(), "shower-niche": niche(), "wall-tap": wall_tap(), "bookcase": bookcase(), "storage-rack": rack40(), "director": director(), "office-desk": desk(), "side-desk": table(), "monitor": monitor(), "laptop": laptop(),
       "wall-basket": basket(), "hat-brown": hat("#4a3527"), "hat-black": hat("#1c1d20"), "hat-tan": hat("#7a6242"), "tap": tap()}
BODY = {"rect": [0, 0, 100, 100]}
curve = [[160 * t / 2.3, 100 - 12.5 * 4 * t * (1 - t)] for t in (i / 14 for i in range(15))]
SHAPES = {"office-desk": [{"polygon": [[0, 0], [100, 0]] + [[100, 100]] + [[round(a, 1), round(b, 1)] for a, b in curve[::-1]]}, {"line": [69.6, 0, 69.6, 100]}],
          "bookcase": [BODY, {"line": [37.5, 0, 37.5, 100]}, {"line": [62.5, 0, 62.5, 100]}], "floor-heating": [{"polygon": [[0, 0], [70, 0], [70, 36], [100, 36], [100, 100], [0, 100]]}], "laptop": [BODY, {"line": [0, 50, 100, 50]}], "tap": [BODY]}
SYMBOLS = {name: M.symbol(name, model, SHAPES.get(name, [BODY])) for name, model in NEW.items()}

X = lambda x: round(40 + (x - 30) * 600 / 597, 1)
Y = lambda y: round(345 + (y - 30) * 620 / 627, 1)

class Floor:
    def __init__(self, prefix):
        self.prefix, self.walls, self.openings, self.areas, self.furniture, self.items = prefix, [], [], [], [], []

    def name(self, kind):
        return f"{self.prefix}-{kind}{len(getattr(self, {'w': 'walls', 'o': 'openings', 'a': 'areas', 'f': 'furniture'}[kind]))}"

    def wall(self, x1, y1, x2, y2, thickness, **more):
        self.walls.append({"id": self.name("w"), "x1": x1, "y1": y1, "x2": x2, "y2": y2, "thickness": thickness, **more})

    def between(self, x0, y0, x1, y1, **more):
        a, b, c, d = X(x0), Y(y0), X(x1), Y(y1)
        if c - a > d - b:
            t = d - b
            self.wall(round(a + t / 2, 2), round((b + d) / 2, 2), round(c - t / 2, 2), round((b + d) / 2, 2), round(t, 2), **more)
        else:
            t = c - a
            self.wall(round((a + c) / 2, 2), round(b + t / 2, 2), round((a + c) / 2, 2), round(d - t / 2, 2), round(t, 2), **more)

    def shell(self):
        for ends in ((25, 330, 25, 980), (25, 330, 655, 330), (655, 330, 655, 980), (25, 980, 655, 980)):
            self.wall(*ends, 30)

    def door(self, x0, y0, x1, y1):
        flat = x1 - x0 > y1 - y0
        self.openings.append({"id": self.name("o"), "type": "door", "x": round((X(x0) + X(x1)) / 2, 1), "y": round((Y(y0) + Y(y1)) / 2, 1), "length": round(max(x1 - x0, y1 - y0), 1), "angle": 0 if flat else 90, "motion": "fixed", "inactiveColor": "#3a3f45"})

    def window(self, x0, x1, y, panes, sill, height):
        a, b = X(x0), X(x1)
        for i in range(panes):
            self.openings.append({"id": self.name("o"), "type": "window", "x": round(a + (b - a) * (i + .5) / panes, 2), "y": y, "length": round((b - a) / panes, 2), "angle": 0, "motion": "fixed", "sill": sill, "openingHeight": height})

    def area(self, name, points, color="#b08d62", size=18):
        self.areas.append({"id": self.name("a"), "name": name, "points": [{"x": X(x), "y": Y(y)} for x, y in points], "color": color, "opacity": 1, "labelSize": size})

    def put(self, kind, x0, y0, x1, y1, low, tall, color="#9e9e9e", **more):
        turned = more.get("angle", 0) % 180 == 90
        w, h = x1 - x0, y1 - y0
        self.raw(kind, X((x0 + x1) / 2), Y((y0 + y1) / 2), *((h, w) if turned else (w, h)), low, tall, color, **more)

    def raw(self, kind, x, y, w, h, low, tall, color="#9e9e9e", **more):
        self.furniture.append({"id": more.pop("id", self.name("f")), "type": kind, "x": x, "y": y, "w": round(w, 2), "h": round(h, 2), "height3d": tall, "color": color, "elevation": {"from": low}, **more})

    def item(self, id, entity, kind, icon, name, x, y, low, size=28, states=None, mapped=True, **more):
        entry = {"id": id, "kind": kind, "icon": icon, "name": name, "size": size, "showState": False, "x": X(x) if mapped else x, "y": Y(y) if mapped else y, "elevation": {"from": low}, **more}
        if entity: entry["entity"] = entity
        if states: entry["stateColor"] = states
        self.items.append(entry)

PING = [{"state": "on", "color": "#66bb6a"}, {"state": "off", "color": "#ef5350"}, {"color": "#8c98a8"}]
PRESENT = [{"state": "unavailable", "color": "#8c98a8"}, {"state": "unknown", "color": "#8c98a8"}, {"state": "triggered", "color": "#ef5350"}, {"color": "#66bb6a"}]
INFO = {"tap_action": {"action": "more-info"}}
HEAT = {"entity": "climate.heating_zone", "activeColor": "#ff8a50", "tap_action": {"action": "more-info"}}
TOGGLE = {"tap_action": {"action": "toggle"}, "hold_action": {"action": "more-info"}, "activeColor": "#ffd54f"}

f = Floor("first")
f.shell()
for rect in ((349, 30, 359, 299), (349, 289, 627, 299), (391, 289, 401, 529), (30, 388, 401, 398), (396, 519, 522, 529), (512, 519, 522, 575), (512, 565, 627, 575), (526, 299, 536, 354), (526, 344, 627, 354), (64, 346, 68, 388), (30, 346, 68, 350), (593, 299, 597, 344)):
    f.between(*rect)
TILES = "#7c776c"
f.between(301, 519, 311, 657, leftColor=TILES)
f.between(391, 597, 401, 657, rightColor=TILES)
f.between(301, 519, 401, 529, rightColor=TILES)
for rect in ((428, 289, 514, 299), (537, 289, 592, 299), (391, 304, 401, 386), (391, 404, 401, 492), (417, 519, 505, 529)):
    f.door(*rect)
f.window(31, 258, 330, 3, .28, 150)
f.window(398, 625, 330, 3, .28, 150)
f.window(30, 300, 980, 3, .28, 150)
f.window(470, 552, 980, 1, .56, 78)
f.area("Bedroom", [(30, 30), (354, 30), (354, 294), (396, 294), (396, 393), (30, 393)])
f.area("Den", [(354, 30), (627, 30), (627, 294), (354, 294)])
f.area("Office", [(30, 393), (396, 393), (396, 524), (306, 524), (306, 657), (30, 657)])
f.area("Landing", [(396, 294), (627, 294), (627, 354), (531, 354), (531, 524), (396, 524)], size=12)
f.area("Bathroom", [(396, 524), (517, 524), (517, 570), (627, 570), (627, 657), (396, 657)], "#7f8286", 12)
f.area("Shower", [(306, 524), (396, 524), (396, 657), (306, 657)], "#8a8272", 12)

f.put("block", 34, 80, 243, 256, 4, 26, "#1d1f23")
f.put("block", 30, 80, 34, 256, 0, 93, "#1d1f23")
f.put("block", 35, 88, 235, 248, 30, 18, "#d9dadc")
f.put("block", 88, 86, 236, 250, 32, 20, "#74777d")
for y in (94, 174): f.put("block", 40, y, 86, y + 68, 48, 9, "#f1f1f0")
f.put("vitrine", 309, 34, 346, 77, 0, 163, "#e4e6e8")
f.put("bedside", 309, 81, 349, 121, 0, 55, W, angle=90)
f.put("director", 294, 127, 346, 183, 0, 90, angle=90)
for x in (68, 118, 168, 218):
    f.put("block", x + .4, 329, x + 49.6, 388, 0, 201, W)
    f.put("block", x + (45 if x % 100 == 68 else 3), 328, x + (47 if x % 100 == 68 else 5), 329, 92, 5, "#8b8f94")
f.put("block", 30, 304, 58, 346, 0, 72, "#6f757c")
for y, kind in ((328, "hat-black"), (300, "hat-brown"), (272, "hat-tan")): f.put(kind, 30, y - 15, 42, y + 15, 165, 30, angle=270)
f.put("block", 36, 34, 262, 44, 12, 45, "#7a5548", **HEAT)
f.put("block", 31, 22, 258, 50, 66, 3, W)
f.put("block", 268, 71, 270, 73, 0, 0.1, W)
f.furniture.pop()
f.put("block", 305, 94, 319, 108, 0, 4, "#f7f7f7", id="ics-2000")
f.put("round", 145, 189, 185, 229, 243, 7, "#2b2d31", entity="light.lamp", activeColor="#ffd54f")
f.put("round", 148, 192, 182, 226, 242, 2, "#f1efe6", entity="light.lamp", activeColor="#ffe9a8")

f.put("bookcase", 359, 38, 394, 278, 0, 202, W, angle=270)
f.put("block", 569, 80, 627, 180, 0, 201, W)
for y in (80, 130): f.put("block", 567, y + .4, 569, y + 49.6, 4, 196, "#23262b")
f.put("block", 396, 34, 618, 44, 12, 45, "#7a5548", **HEAT)
f.put("block", 398, 22, 625, 50, 66, 3, W)
f.put("round", 473, 205, 513, 245, 243, 7, "#2b2d31")
f.put("round", 476, 208, 510, 242, 242, 2, "#f1efe6")
f.put("block", 536, 302, 593, 344, 185, 3, W)
f.put("block", 536, 320, 593, 322, 172, 2, "#8b8f94")

f.put("block", 412, 310, 480, 450, 0, 1, "#1d1e20")
for y, h in ((321, 14), (344, 11), (364, 12), (385, 11), (405, 11), (425, 14)): f.put("block", 412, y, 480, y + h, .2, 1.3, "#b7a468")
f.put("block", 522, 430, 531, 565, -26, 116, W)
f.put("block", 520, 428, 533, 519, 90, 4, OAK)
f.put("block", 520, 428, 533, 431, 0, 90, OAK)
f.put("block", 529, 354, 531, 430, -26, 25.5, W)
f.put("block", 531, 344, 627, 354, -26, 25.4, W)
f.put("block", 531, 557, 627, 565, -26, 20, W)
f.put("block", 531, 555, 627, 565, -6, 6, OAK)

f.put("side-desk", 30, 398, 170, 473, 0, 148)
f.put("storage-rack", 172, 398, 252, 438, 0, 180)
f.put("cube-cabinet", 254, 398, 294, 438, 0, 147)
f.put("block", 30, 398, 254, 424, 192, 5, W)
f.put("block", 30, 424, 56, 625, 192, 5, W)
f.put("sword", 295, 536, 301, 566, 72, 134.2, angle=90)
f.put("office-chair", 190, 525, 250, 585, 0, 123, angle=8)
f.put("printer-cabinet", 30, 588, 70, 638, 0, 70, angle=180)
f.put("printer", 30, 591, 70, 635, 70, 13.9, angle=180, entity="sensor.canon_ts5100_series")
f.put("office-desk", 72, 577, 302, 657, 0, 74, angle=180)
f.put("monitor", 191, 633.5, 244, 655.5, 74, 45, angle=180)
f.raw("monitor", X(165.5), Y(637.4), 53, 22, 74, 45, angle=196)
f.raw("laptop", X(260), Y(631.5), 31.2, 22, 74, 42.5, angle=158)
f.raw("desk-lamp", X(270), Y(632), 60, 40, 74, 71.1, angle=180)
f.put("block", 160, 587.5, 250, 627.5, 74, .4, "#1b1d20", id="desk-mat")
f.put("keyboard", 200, 598, 231, 619, 74.4, .85, angle=180)
f.put("block", 181.5, 600, 189, 612, 74.4, 3.6, "#2c2f34", id="mouse")
f.put("block", 211.5, 642, 226, 649, 75.2, 2.6, "#202226", id="thinkpad-dock")
f.put("block", 219, 635, 225.5, 638.4, 75.2, 1.5, "#1b1c1f", id="pi-hole-2-box")
f.put("block", 219.6, 635.4, 223.8, 638, 76.7, .15, "#f4f6f7", id="pi-hole-2-screen")
f.put("block", 208, 637, 210, 646, 75.2, 1.4, "#b3282d")
f.put("sewing-machine", 85, 609, 137, 629, 74, 31, angle=180)
f.put("block", 36, 643, 294, 653, 12, 45, "#7a5548", **HEAT)
f.put("block", 30, 637, 300, 665, 66, 3, W)
f.put("round", 160, 485, 200, 525, 243, 7, "#2b2d31", entity="switch.lights_office", activeColor="#ffd54f")
f.put("round", 163, 488, 197, 522, 242, 2, "#f1efe6", entity="switch.lights_office", activeColor="#ffe9a8")

f.put("glassbox", 394.5, 529, 397, 597, 2, 200, "#9fb4c0")
f.put("block", 394, 529, 397.5, 531, 0, 203, STEEL)
f.put("block", 394, 595, 397.5, 597, 0, 203, STEEL)
f.put("block", 394, 531, 397.5, 595, 201, 2, STEEL)
f.put("rain-shower", 332, 615, 370, 657, 0, 212, angle=180)
f.put("shower-niche", 311, 563, 316, 655, 118, 32, angle=270)
f.put("block", 322, 638, 382, 645, 0, .6, "#b9bec4")
f.put("block", 401, 598, 441, 656, 32, 50, "#b9803f")
f.put("block", 401, 597, 443, 657, 82, 4, "#f4f5f6")
f.put("block", 415, 604, 439, 650, 86, .5, "#d3d7db")
f.put("tap", 402, 625, 418, 629, 86, 20, "#b9bec4", angle=270)
f.put("wall-basket", 401, 606, 431, 648, 128, 90, angle=270)
f.put("block", 598, 575, 627, 657, 0, 115, "#1f2422")
f.put("block", 596, 575, 627, 657, 115, 4, OAK)
f.put("block", 597, 607, 598, 627, 92, 14, "#c3c8ce")
f.put("wall-toilet", 545, 599, 598, 635, 0, 43, "#f4f5f6", angle=90)
f.put("block", 470, 648, 552, 665, 138, 3, OAK)
f.put("floor-heating", 311, 529, 598, 657, .1, 1.4, "#d9d6cc", **HEAT)
f.put("round", 377, 531, 391, 545, 246, 3, W, entity="switch.bathroom_fan", activeColor="#4fc3f7")
f.put("round", 606, 578, 620, 592, 246, 3, W, entity="switch.bathroom_fan", activeColor="#4fc3f7")

f.item("light-bedroom", "light.lamp", "light", "mdi:lightbulb", "Bedroom light", 165, 209, 236, **TOGGLE)
f.item("light-office", "switch.lights_office", "light", "mdi:lightbulb", "Office light", 180, 505, 236, **TOGGLE)
f.item("ics-2000-marker", None, "generic", "mdi:remote", "KaKu ICS-2000", 310, 101, 8, 20)
f.item("printer", "sensor.canon_ts5100_series", "sensor", "mdi:printer", "Printer", 51, 612, 92, states=PRESENT, **INFO)
f.item("pi-hole-2", "binary_sensor.pi_hole_2_online", "binary_sensor", "mdi:pi-hole", "Pi-hole 2", 222.2, 636.7, 79, 20, PING, tap_action={"action": "navigate", "navigation_path": "/cerbrus-home/pis"})
FAN = {"tap_action": {"action": "call-service", "service": "script.turn_on", "service_data": {"entity_id": "script.toggle_bathroom_fan"}}, "hold_action": {"action": "more-info"}, "activeColor": "#4fc3f7"}
f.item("fan-shower", "switch.bathroom_fan", "fan", "mdi:fan", "Bathroom fan, shower", 384, 538, 240, 24, **FAN)
f.item("fan-toilet", "switch.bathroom_fan", "fan", "mdi:fan", "Bathroom fan, toilet", 613, 585, 240, 24, **FAN)

PITCH = {"eave": 10, "ridge": 235, "from": 315, "to": 995}
a = Floor("attic")
a.shell()
for rect in ((349, 30, 359, 299), (349, 289, 401, 299), (391, 289, 401, 657)): a.between(*rect)
a.openings.append({"id": "attic-passage", "type": "passage", "x": X(396), "y": round((Y(334) + Y(417)) / 2, 1), "length": 82, "angle": 90, "openingHeight": 130})
a.area("Storage", [(30, 30), (354, 30), (354, 294), (396, 294), (396, 657), (30, 657)])
a.area("Storage", [(354, 30), (627, 30), (627, 657), (396, 657), (396, 294), (354, 294)])
a.put("block", 424, 346, 496, 471, 0, 1, W)
a.put("block", 428, 350, 492, 467, .5, 1.5, OAK)
a.put("block", 414, 621, 430, 633, 3, 4, "#f4f5f6")
a.put("block", 446, 621, 472, 633, 0, 4, "#3a7d4f")
a.item("access-point-attic", "binary_sensor.access_point_attic", "binary_sensor", "mdi:access-point", "Access point attic", 422, 627, 14, states=PING, **INFO)
a.item("switch-attic", "binary_sensor.switch_attic", "binary_sensor", "mdi:switch", "Switch attic", 459, 627, 14, states=PING, **INFO)

def facade(floor):
    white, green, zinc = "#f0f1f2", "#1f3a2e", "#8f959b"
    return white, green, zinc

white, green, zinc = facade(None)
OUT = {"outside": True}
g = Floor("outside-ground")
g.raw("block", 499.5, 162, 353, 316, 248, 29, "#5a6268", **OUT)
g.raw("block", 499.5, 163, 341, 306, 277, 1, "#7b8084", **OUT)
g.raw("block", 192, 1001, 300, 12, 230, 26, white, **OUT)
g.raw("block", 167, 309, 250, 12, 230, 26, white, **OUT)
g.raw("block", 192, 1000, 300, 12, 57, 3, "#5f3b31", **OUT)
g.raw("block", 464, 6, 112, 12, 214, 22, white, **OUT)
chrome = "#c3c8cd"
g.raw("tap", 621, 560, 5, 20, 92, 26, chrome, id="tap-kitchen", angle=90)
g.raw("wall-tap", 361, 279, 16, 24, 98, 12, chrome, id="tap-utility-room", angle=270)
g.raw("tap", 539, 953, 4, 13, 86, 16, chrome, id="tap-toilet", angle=270)
g.raw("block", 588, 962, 52, 24, 142, 3, OAK, id="toilet-sill")
g.raw("block", 553, 999, 34, 9, 88, 34, "#26292d", id="mailbox", outside="always")
g.raw("block", 524, 999, 9, 9, 196, 12, "#c9a24a", **OUT)

u = Floor("outside-first")
u.raw("block", 176, 996.5, 285, 3, -19, 88, green, **OUT)
u.raw("block", 176, 1001, 285, 12, 217, 26, white, **OUT)
u.raw("block", X(144.5), 309, 242, 12, 217, 26, white, **OUT)
u.raw("block", X(511.5), 309, 242, 12, 217, 26, white, **OUT)
u.raw("block", 340, 1020, 664, 14, 262, 11, zinc, **OUT)
u.raw("block", 340, 290, 664, 14, 262, 11, zinc, **OUT)
u.raw("block", 660, 1000, 8, 8, -275, 537, "#dfe2e4", **OUT)

h = Floor("house")
chimney = "#7d4a3b"
for x, w in ((33, 46), (640, 52)):
    h.raw("block", x, 655, w, 48, 760, 100, chimney)
    h.raw("block", x, 655, w + 6, 54, 860, 5, "#8f9296")
    h.raw("round", x, 655, 18, 18, 865, 16, "#6b6f73")
h.raw("block", 340, 655, 660, 680, 0, 1, "#b8613f", flat=True, id="roof-plan")
h.raw("block", 499.5, 162, 341, 306, 0, 1, "#7b8084", flat=True, id="flat-roof-plan")
h.raw("block", 340, 655, 660, 6, 0, 1, "#9a4e33", flat=True, id="ridge-plan")
PANELS = {"rows": 2, "columns": 5, "x": 60, "width": 113, "height": 172, "gap": 2, "top": 24}
for row in range(2):
    for col in range(5): h.raw("block", 60 + 115 * col + 56.5, 655 + .834 * (24 + 174 * row + 86), 113, 143, 0, 1, "#1c2430", flat=True, id=f"panel-plan-{row}-{col}")

HERE = Path(__file__).resolve().parent
card = json.loads((HERE / 'ground-floor.json').read_text(encoding='utf-8'))
KEYS = ('walls', 'openings', 'areas', 'furniture', 'items', 'texts')
ground = {k: card.pop(k, []) for k in KEYS}
for piece in ground['furniture']:
    if piece.get('entity') == 'climate.heating_zone': piece['tap_action'] = {'action': 'more-info'}
DOOR = {"outside": green, "inside": "#eef0f1", "frame": "#f0f1f2"}
for opening in ground['openings']:
    half = opening['length'] / 2
    if opening['id'] == 'o4': opening.update(offset=-6, leaf={**DOOR, "out": -1, "panels": 5, "handle": -1, "glass": {"low": 84, "high": 192, "panes": [[17 - half, half - 17]]}})
    if opening['id'] == 'o5': opening.update(offset=6, leaf={**DOOR, "out": 1, "panels": 1, "handle": 1, "glass": {"low": 92, "high": 192, "panes": [[18 - half, -7], [7, half - 18]]}})
ground['furniture'] = [{**p, 'type': 'vitrine', 'w': 37, 'height3d': 163, 'elevation': {'from': 0}, 'color': '#e4e6e8'} if p['id'] == 'f43' else p for p in ground['furniture'] if p['id'] not in ('f42', 'f44')]
ground['areas'] = [e for e in ground['areas'] if e['name'] != 'Meter cupboard'] 
ground['areas'].append({"id": "meter-cupboard", "name": "Meter cupboard", "points": [{"x": x, "y": y} for x, y in ((408, 660), (453, 660), (453, 749), (408, 749))], "color": "#8f9296", "opacity": 1, "labelSize": 8})
for item in ground['items']:
    if item['id'] == 'i13': item.update(name="Set to", showName=True, readings=[{"attribute": "temperature"}], labelPosition="right")
house_items = []
for item in ground['items']:
    if item['id'] in ('shutter-back', 'shutter-front', 'i8', 'i12'):
        house_items.append({**item, 'id': 'house-' + item['id'], 'facing': [0, -1 if item['id'] == 'shutter-back' else 1]})
layer = lambda floor: {k: getattr(floor, k, []) for k in KEYS}
first = layer(f); first['furniture'] = first['furniture'] + u.furniture
card['floors'] = [
    {"id": "ground-floor", "name": "Ground floor", "short": "Ground", "base": 0, "storey": 275, **ground, "furniture": ground['furniture'] + g.furniture},
    {"id": "first-floor", "name": "First floor", "short": "First", "base": 275, "storey": 275, **first},
    {"id": "attic", "name": "Attic", "short": "Attic", "base": 550, "storey": 235, "height": 235, "pitch": PITCH, **layer(a)},
    {"id": "house", "name": "Whole house", "short": "House", "whole": True, "height": 800, "roof": {"base": 550, "pitch": PITCH, "sides": [8, 672], "overhang": 28, "thickness": 14, "courses": 13, "panels": PANELS}, **layer(h), "items": house_items},
]
card['defaultFloor'] = 'ground-floor'
card['floorSwitcher'] = {"style": "buttons", "layout": "horizontal"}
card['symbols'].update(SYMBOLS)
build = HERE / 'build'
build.mkdir(exist_ok=True)
view = {"title": "House", "path": "house", "icon": "mdi:home", "type": "panel", "cards": [card]}
(build / 'config.json').write_text(json.dumps({"views": [view]}, ensure_ascii=False), encoding='utf-8', newline='\n')
(build / 'models.json').write_text(json.dumps({**M.MODELS, **NEW}, separators=(',', ':')), encoding='utf-8', newline='\n')
print({x['id']: [len(x[k]) for k in KEYS] for x in card['floors']})
