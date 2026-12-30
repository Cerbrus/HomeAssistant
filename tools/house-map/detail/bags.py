import numpy as np

from .bake import Mesh, View, curve, near, rgb, smooth, tube
from .cloth import Canvas

PIXEL, SHELF = 0.0465, 198
SATIN, FABRIC, COTTON = "#a3a19c", "#1d1d1f", "#d3cfca"
PINCH = (1012, 352)


class Sight:
    @staticmethod
    def seen(where):
        return where[:, 0] / PIXEL, 718 - (where[:, 2] - SHELF) / PIXEL


def spot(u, v, y):
    return u * PIXEL, y, SHELF + (718 - v) * PIXEL


def ring(outline, around):
    points = smooth([*outline, outline[0]], 400)
    walked = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    at = np.linspace(0, walked[-1], around, endpoint=False)
    return np.stack([np.interp(at, walked, points[:, i]) for i in (0, 1)], 1)


def sack(outline, levels, heart, wrinkle, around=56, steps=22):
    edge = ring(outline, around)
    turns = np.arctan2(edge[:, 1] - heart[1], edge[:, 0] - heart[0])
    grid = []
    for y, size, hx, hy in smooth([(y, size, *(rest or heart)) for y, size, *rest in levels], steps):
        flat = np.array([hx, hy]) + (edge - (hx, hy)) * size
        push = wrinkle(turns, size, y)
        flat += (edge - (hx, hy)) * push[:, None] * 0.5
        rows = np.array([spot(u, min(v, 717.5), y + p * 9) for (u, v), p in zip(flat, push)])
        grid.append(rows)
    grid = np.array(grid)
    mesh = Mesh()
    flip = np.cross(grid[3, 1] - grid[3, 0], grid[4, 0] - grid[3, 0]) @ (grid[3, 0] - grid[3].mean(0)) < 0
    base = mesh.add(grid, closed=True, flip=flip)
    mesh.cap(base, around, len(grid) - 1, grid[-1].mean(0), up=not flip)
    mesh.cap(base, around, 0, grid[0].mean(0), up=flip)
    return mesh


def satin_paint(c):
    c.color *= (0.92 + 0.16 * np.exp(-(((c.u - 390) / 120) ** 2) - ((c.v - 520) / 130) ** 2))[:, None]
    c.line([(185, 280), (290, 230), (400, 226), (530, 300)], 2, "#8a8883")
    c.line([(150, 360), (250, 392), (330, 382), (420, 380), (500, 340)], 3, "#8d8b86", 0.7)
    c.line([(150, 575), (260, 555), (380, 562), (490, 585)], 3, "#8f8d88", 0.5)
    for path in ([(138, 348), (152, 440), (158, 560), (148, 640), (140, 720)], [(502, 338), (490, 440), (494, 560), (484, 720)], [(190, 276), (165, 320), (138, 348)]):
        c.line(path, 8, "#d7d5cf")
        c.put(np.logical_and(np.floor(c.v / 5) % 2 == 0, close(c, path, 8)), "#9a9893")
    c.drape(0.25, 21)
    settle(c, SATIN)


def close(c, path, reach):
    return near(curve(path, 2, False), c.u, c.v, reach)


def settle(c, base):
    share = np.clip((c.normal[:, 1] - 0.2) / 0.35, 0, 1)[:, None]
    c.color = rgb(base) + (c.color - rgb(base)) * share


def open_paint(c):
    if c.layer:
        return chin_paint(c)
    hollow = [(790, 100), (900, 118), (945, 195), (945, 310), (915, 430), (880, 560), (830, 650), (760, 655), (690, 640), (650, 560), (640, 420), (620, 280), (650, 160)]
    c.patch(hollow, "#0b0b0c")
    c.patch([(650, 150), (790, 118), (960, 160), (940, 178), (790, 142), (665, 175)], "#3d3e41")
    c.patch([(672, 250), (700, 200), (780, 142), (764, 170), (715, 225), (690, 285), (655, 305)], "#2f3033")
    c.patch([(852, 150), (905, 190), (940, 262), (960, 300), (935, 285), (895, 225)], "#36373a")
    c.line([(645, 320), (720, 288), (800, 282), (890, 296), (945, 340)], 5, "#3b3c40")
    c.patch([(712, 335, 1), (790, 312), (880, 322), (925, 352, 1), (918, 412, 1), (850, 380), (780, 372), (716, 392, 1)], "#2b3036")
    dots = (np.hypot((c.u % 12) - 6, ((c.v + 6 * (np.floor(c.u / 12) % 2)) % 12) - 6) < 2.4) & (c.v > 326) & (c.v < 398) & (c.u > 716) & (c.u < 918)
    c.put(dots & (c.where[:, 1] > 30), "#454b53", 0.7)
    c.line([(690, 430), (770, 396), (850, 400), (912, 428)], 6, "#33373c")
    c.patch([(655, 500), (700, 420), (720, 470), (690, 560)], "#1d1f22")
    edge = close(c, hollow + hollow[:1], 13)
    c.put(edge & (np.sin(c.v / 3.2 + c.u / 5) > 0), "#2c2c2f")
    c.drape(0.6, 23)


def chin_paint(c):
    c.put(c.v > 0, "#6f6b66")
    c.patch([(690, 575, 1), (722, 500, 1), (775, 500, 1), (838, 590, 1), (828, 640), (756, 652), (690, 636, 1)], "#8b8680")
    c.patch([(714, 566, 1), (738, 528, 1), (766, 556, 1), (770, 575, 1)], "#15161a")
    c.line([(714, 568), (738, 530), (768, 558)], 3, "#d8d5cf")
    c.patch([(710, 588, 1), (772, 584, 1), (766, 604, 1), (712, 606, 1)], "#15161a")
    c.patch([(714, 616, 1), (758, 612, 1), (752, 632, 1), (716, 632, 1)], "#15161a")
    c.patch([(780, 588, 1), (814, 596, 1), (800, 626, 1), (770, 634, 1)], "#17181b")
    c.line([(776, 580), (764, 640)], 3, "#c9c6c0")
    c.line([(700, 590), (708, 636)], 3, "#c9c6c0")
    c.color *= (0.8 + 0.3 * np.clip(c.normal[:, 1], 0, 1))[:, None]


def cotton_paint(c):
    du, dv = c.u - PINCH[0], c.v - PINCH[1]
    far, turn = np.hypot(du, dv), np.arctan2(dv, du)
    bend = turn + 0.12 * np.sin(far / 70) + 0.05 * np.sin(far / 31 + 2)
    rays = np.sin(17 * bend + 1.2 * np.sin(3 * turn)) + 0.6 * np.sin(29 * bend + 1)
    c.color *= (1 - 0.17 * np.clip(rays - 0.45, 0, 1.2) * np.clip(1.15 - far / 620, 0, 1) * np.clip(far / 60, 0, 1))[:, None]
    c.color *= (1 - 0.35 * np.exp(-((far / 60) ** 2)))[:, None]
    seam = [(1045, 385), (1120, 430), (1220, 485), (1350, 518), (1480, 530), (1550, 585), (1645, 628)]
    c.line(seam, 5, "#97938d")
    c.line([(u, v - 9) for u, v in seam], 3, "#e6e3de", 0.8)
    c.line([(1645, 628), (1628, 660), (1638, 716)], 4, "#97938d")
    c.line([(1098, 726), (1205, 640), (1212, 612), (1240, 594), (1300, 588), (1356, 592), (1372, 640), (1392, 668), (1384, 700), (1330, 716)], 7, "#1e1e20")
    c.fill([(1252, 612), (1360, 650), (1352, 680), (1244, 640)], "#1e1e20")
    c.fill([(1232, 652), (1250, 658), (1244, 690), (1270, 696), (1278, 664), (1296, 668), (1290, 700), (1316, 704), (1322, 674), (1340, 680), (1334, 722), (1212, 704)], "#1e1e20")
    settle(c, COTTON)


def still(turns, size, y):
    return 0.02 * np.sin(5 * turns + y / 3) + 0.012 * np.sin(11 * turns)


def gathered(turns, size, y):
    near = np.clip(1.15 - size, 0, 1) * np.clip(size * 5, 0, 1) * (y > 36)
    return 0.1 * near * (np.sin(17 * turns) + 0.6 * np.sin(29 * turns + 1)) + 0.012 * np.sin(5 * turns + y / 5)


LEFT = [(300, 717), (110, 712), (82, 600), (78, 420), (118, 345), (190, 272), (290, 232), (380, 226), (470, 262), (540, 318), (526, 450), (512, 600), (500, 712)]
MIDDLE = [(780, 717), (580, 714), (540, 640), (548, 440), (568, 270), (640, 135), (730, 92), (830, 88), (950, 130), (985, 230), (978, 420), (970, 600), (945, 714)]
RIGHT = [(1300, 717), (1030, 714), (992, 600), (988, 480), (1008, 290), (1080, 170), (1210, 90), (1350, 70), (1500, 100), (1640, 215), (1725, 380), (1736, 500), (1700, 620), (1620, 714)]
MIDDLE_HEART = (785, 400)

SACKS = [
    (satin_paint, SATIN, LEFT, [(20, 0.5), (21.5, 0.8), (26, 0.98), (34, 1), (42, 0.99), (45.5, 0.93), (47, 0.8), (47.6, 0.4)], (310, 480), still, (0, 0, 300, 420)),
    (open_paint, FABRIC, MIDDLE, [(20, 0.4), (22, 0.72), (27, 0.93), (35, 1), (44, 0.98), (49, 0.9), (50.5, 0.83), (50, 0.78), (46, 0.75), (40, 0.7), (35, 0.55), (33, 0.25)], MIDDLE_HEART, still, (300, 0, 304, 420)),
    (cotton_paint, COTTON, RIGHT, [(14, 0.35, 1320, 400), (16, 0.68, 1320, 400), (23, 0.93, 1320, 400), (33, 1, 1320, 400), (41, 0.95, 1300, 400), (47, 0.78, 1220, 390), (50.5, 0.52, 1120, 372), (52, 0.26, *PINCH), (52.4, 0.1, *PINCH), (50.5, 0.04, *PINCH)], (1320, 400), gathered, (606, 0, 340, 420)),
]


def rope(points, size, color, steps=26):
    mesh = Mesh()
    tube(mesh, smooth(points, steps), size, 7)
    return mesh.part(color, 60)


def chin():
    mesh = Mesh()
    grid = []
    for y, size in ((36, 0.95), (43, 1), (46.5, 0.9), (47.6, 0.6)):
        outline = np.array([(684, 640), (686, 575), (722, 500), (775, 498), (838, 588), (828, 642), (756, 654)], float)
        middle = np.array([758, 590])
        grid.append([spot(*(middle + (point - middle) * size), y) for point in outline])
    grid = np.array(grid)
    flip = np.cross(grid[0, 1] - grid[0, 0], grid[1, 0] - grid[0, 0]) @ (grid[0, 0] - grid[0].mean(0)) < 0
    base = mesh.add(grid, closed=True, flip=flip)
    mesh.cap(base, 7, 3, grid[3].mean(0), up=not flip)
    return mesh


def bags(page, name):
    parts = []
    for paint, base, outline, levels, heart, wrinkle, box in SACKS:
        meshes = [(sack(outline, levels, heart, wrinkle), box)] + ([(chin(), (948, 0, 76, 90))] if paint is open_paint else [])
        for layer, (mesh, spare) in enumerate(meshes):
            points = np.array(mesh.points)
            low, high = points.min(0) - 0.2, points.max(0) + 0.2
            view = View((low[0], 64, low[2]), (high[0] - low[0], 0, 0), (0, 0, high[2] - low[2]), spare)

            def cover(where, normal, paint=paint, base=base, layer=layer):
                canvas = Canvas(where, normal, Sight, base, layer)
                paint(canvas)
                return canvas.color

            view.draw(page, mesh, cover, least=0.08)
            parts.append(mesh.part("#6f6b66" if layer else base, 55, prints=[view.print(name, page, 64)]))
    black, white = "#161618", "#dedcd8"
    parts += [
        rope([spot(800, 90, 48), spot(765, 110, 51.5), spot(740, 330, 51.5), spot(722, 520, 51), spot(690, 568, 50)], 0.28, black),
        rope([spot(812, 90, 48), spot(832, 115, 51.5), spot(848, 340, 51.5), spot(850, 470, 51), spot(780, 570, 50), spot(690, 572, 50)], 0.28, black),
        rope([spot(722, 640, 49.5), spot(722, 690, 54), spot(720, 730, 58.6), spot(720, 850, 59), (33.6, 58, 182), (34.6, 48, 177), (33.6, 40, 176)], 0.24, black, 30),
        rope([spot(734, 640, 49.5), spot(734, 690, 54), spot(733, 730, 58.8), spot(732, 850, 59.2), (34.4, 58, 182), (35.6, 48, 178), (34.4, 40, 175.6)], 0.24, black, 30),
        rope([spot(1010, 340, 52), spot(985, 310, 54), spot(955, 400, 55), spot(925, 600, 56), spot(905, 740, 59), spot(925, 860, 59.4), spot(965, 892, 59.4), spot(1005, 860, 59.4), spot(1010, 740, 59), spot(985, 600, 56), spot(978, 420, 55), spot(1000, 320, 54), spot(1012, 350, 52)], 0.5, white, 44),
        rope([spot(1005, 322, 53), spot(1100, 262, 50.8), spot(1220, 195, 48), spot(1330, 118, 43.5), spot(1430, 84, 36), spot(1500, 104, 30)], 0.45, white),
        rope([spot(1012, 336, 53), spot(1105, 280, 51.2), spot(1225, 212, 48.6), spot(1340, 134, 44.2), spot(1440, 94, 36.6), spot(1510, 114, 30)], 0.45, white),
    ]
    return parts


def laundry():
    parts = []
    for x, y, z, wide, seed, color in ((62, 43, 13, 15, 1, "#46586b"), (66, 49, 15, 19, 4, "#1c2740"), (59.5, 50, 12, 13, 7, "#5a6672")):
        turns = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        grid = []
        for up, size in smooth([(0, 1), (0.4, 0.92), (0.75, 0.62), (1, 0.12)], 11):
            reach = wide / 2 * size * (1 + 0.1 * np.sin(4 * turns + seed + 3 * up) + 0.05 * np.sin(9 * turns - 5 * up))
            grid.append(np.stack([x + reach * np.cos(turns), y + reach * np.sin(turns), z + 13 * up + 1.2 * np.sin(3 * turns + seed) * up], 1))
        mesh = Mesh()
        base = mesh.add(np.array(grid), closed=True)
        mesh.cap(base, 24, len(grid) - 1, grid[-1].mean(0))
        parts.append(mesh.part(color, 45))
    return parts
