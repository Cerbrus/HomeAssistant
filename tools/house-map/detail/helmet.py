from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from .bake import Mesh, Stamp, View, curve, near, rgb, save, sheet, within
from .cameras import facing, seen

WHITE, GLOSS, CHIN = "#efefec", "#101114", "#17181b"
TOP, MIDDLE, FOOT = 27.1, 17, 2.7
UPPER = np.array([
    (0, 11.9, 15.5, 16.9), (0.12, 11.85, 14.6, 15.8), (0.25, 11.7, 13.8, 14.7), (0.4, 11.25, 12.7, 13.05), (0.55, 10.4, 11.4, 11.4),
    (0.7, 9, 9.75, 9.4), (0.83, 7.2, 7.5, 7.1), (0.93, 4.9, 4.75, 4.8), (0.98, 2.6, 2.4, 2.7),
])
LOWER = np.array([
    (0, 11.9, 15.5, 15), (0.12, 11.9, 16, 15.15), (0.3, 11.7, 16.5, 14.9), (0.5, 10.75, 16.4, 13.85), (0.7, 9.6, 15.9, 12.3), (0.86, 8.7, 13.9, 11.2), (1, 8, 11, 10.4),
])
SHOEI, COMLINK, GT = Stamp("SHOEI", "bahnschrift.ttf", 9), Stamp("SHOEI COMLINK", "bahnschrift.ttf", 6), Stamp("GT-Air3", "ariblk.ttf")

EDGE = curve([
    (-60, 240, 1), (292, 262), (340, 300), (400, 336), (460, 364), (540, 394), (620, 411), (700, 422), (760, 425), (797, 437), (823, 464), (839, 500), (838, 540), (826, 575), (808, 599, 1),
    (780, 622), (700, 658), (600, 686), (510, 695), (400, 693), (300, 690), (200, 682), (80, 672), (-60, 672, 1),
], 2)
STRIP = curve([(155, 720, 1), (300, 718), (430, 723), (472, 731, 1), (486, 712), (512, 692, 1), (400, 696), (174, 688, 1)])
UNDER = np.array([(-60, 660), (400, 685), (600, 680), (808, 596), (912, 638), (840, 690), (795, 745), (480, 800), (-60, 800)])
FACE = {
    1: curve([(0, 640, 1), (105, 664), (340, 716), (500, 681), (600, 646), (690, 628, 1), (785, 678, 1), (782, 770, 1), (700, 798), (654, 815, 1), (688, 911, 1), (555, 908, 1), (350, 904), (300, 933, 1), (200, 935), (0, 1000, 1)]),
    -1: curve([(1300, 680, 1), (1050, 712), (750, 728), (560, 682), (440, 621, 1), (335, 652, 1), (410, 700), (450, 765), (474, 850), (477, 902, 1), (600, 905), (780, 915), (855, 963, 1), (1300, 1000, 1)]),
}
WINDOW = {1: np.array([(553, 898), (648, 867), (662, 900)]), -1: np.array([(497, 850), (497, 889), (606, 898)])}
COVER = curve([(470, 745, 1), (502, 704, 1), (600, 688), (700, 660), (808, 602, 1), (912, 638, 1), (850, 672), (740, 735), (640, 795), (570, 822), (530, 812)])
TRIM = np.array([
    (0, 5.9), (39, 5.65), (47, 5.1), (60, 4.4), (90, 4), (120, 4.4), (135, 5), (146, 5.9), (189, 5.75), (200, 4.9), (211, 4.6), (225, 4), (237, 3.65),
    (263, 4.2), (270, 4.3), (280, 3.95), (298, 3.7), (308, 4.1), (325, 4.6), (341, 4.8), (351, 5.9), (360, 5.9),
])
SHOULDER = np.array([
    (208, 13), (209, 15.4), (210, 16.4), (215, 17.3), (224, 17.75), (236, 17.35), (242, 16.4), (246, 15.75), (250, 15.2), (251, 13),
    (287, 13), (288, 15.2), (291, 15.5), (296, 16.4), (300, 16.7), (305, 17.2), (314, 17.6), (324, 17.1), (331, 16.2), (336, 15.2), (337.5, 14.2), (338, 13),
])
RED = np.array([(24.7, 5.95), (27.5, 5.45), (28.7, 5.2), (30.7, 4.95), (32, 4.65), (33.2, 4.6), (35, 4.6)])
MODULE = {1: curve([(362, 988), (410, 946), (590, 946), (656, 996)]), -1: curve([(480, 1000), (530, 958), (710, 958), (780, 1006)])}
BADGE = (26.25, 23.6, 0.764, 0.646)
LETTERING = {1: ((138, 731), (120, 20), 22), -1: ((874, 772), (187, -10), 32)}
SIDE_BLACK = {
    1: curve([(1300, 540, 1), (1195, 548, 1), (1150, 495), (1080, 455), (1010, 444), (930, 463), (870, 505), (830, 553), (798, 630), (780, 710), (781, 790), (808, 868), (862, 914), (930, 925), (1010, 912), (1060, 882), (1100, 800), (1140, 780, 1), (1035, 796, 1), (1062, 700, 1), (1170, 682, 1), (1300, 660, 1)]),
    -1: curve([(20, 500, 1), (84, 512, 1), (140, 448), (200, 432), (248, 452), (273, 492), (278, 530), (266, 573), (228, 609), (178, 620), (131, 612, 1), (148, 712, 1), (202, 713), (270, 736), (330, 782), (357, 838), (344, 882), (305, 899), (255, 890), (212, 858), (190, 830, 1), (20, 700, 1)]),
}
REAR_BLACK = curve([
    (60, 520, 1), (104, 505), (120, 478), (155, 465), (200, 476), (236, 512), (260, 560), (285, 610), (324, 652), (331, 681, 1), (729, 683, 1), (736, 652), (785, 612), (803, 560), (832, 505), (880, 470), (940, 451), (984, 468), (1001, 520), (998, 590), (968, 650), (925, 681), (888, 690, 1), (875, 800, 1), (985, 756), (1040, 740, 1), (950, 860),
    (900, 930), (830, 986), (760, 998), (706, 982), (680, 955), (677, 929, 1), (550, 933, 1), (543, 792, 1), (350, 785), (185, 744, 1), (210, 843, 1), (290, 872), (388, 890, 1), (394, 940), (372, 980), (325, 997), (270, 982), (205, 910), (150, 800), (60, 700, 1),
])
PANEL = curve([(606, 156), (640, 129), (690, 110, 1), (704, 119), (830, 156), (920, 157), (950, 165), (1010, 185), (1069, 216, 1), (1092, 261, 1), (1050, 268), (1000, 286), (965, 309), (945, 325, 1), (800, 318), (720, 306), (644, 289, 1), (624, 220)])
FRAME = curve([
    (700, 98, 1), (655, 102), (600, 120), (586, 129), (574, 148, 1), (543, 152, 1), (501, 196, 1), (500, 205), (508, 240, 1), (570, 213, 1), (592, 222, 1), (628, 350, 1), (633, 355), (700, 362), (800, 372), (930, 381, 1), (939, 364, 1), (926, 362, 1), (921, 370, 1),
    (800, 357), (700, 344), (641, 338, 1), (603, 190), (594, 158), (600, 144), (616, 130), (642, 116), (700, 101, 1),
])
STRIPES = [
    (curve([np.array(a) * (1 - s) + np.array(b) * s for a, b in zip([(511, 240), (530, 300), (538, 314), (552, 325), (626, 349)], [(566, 214), (572, 230), (577, 237), (584, 241), (597, 245)])], closed=False), 0.7 + 2.1 * s)
    for s in np.linspace(0, 1, 10)
]
RIBBON = curve([(704, 98), (712, 109), (830, 141), (900, 140), (935, 144), (1000, 168), (1050, 190), (1084, 209)], closed=False)
TAIL = curve([(1076, 212, 1), (1096, 216, 1), (1104, 232, 1), (1136, 281, 1), (1100, 282), (1050, 289), (1000, 308), (966, 334, 1), (955, 334, 1), (985, 309), (1030, 286), (1075, 272), (1112, 270, 1)])
TICK = np.array([(1126, 243), (1151, 288), (1204, 306)])
SEAM = curve([(728, 103, 1), (820, 133), (900, 133), (935, 140), (1000, 164), (1100, 218), (1160, 259), (1185, 275), (1230, 284, 1)], closed=False)
RIDGE = curve([(560, 142), (640, 144), (700, 149), (800, 167), (900, 199), (1000, 241), (1060, 271), (1130, 322), (1230, 392)], closed=False)
BAR = np.array([(646, 302), (700, 316), (760, 326), (850, 333), (950, 340), (1072, 342), (1024, 367), (1000, 366), (900, 357), (800, 347), (700, 334), (653, 325)])
DASH = np.array([(658, 531), (708, 551), (658, 643), (610, 616)])
LETTER_A = np.array([(515, 594), (718, 849), (691, 911), (650, 925), (520, 915), (378, 890), (420, 830), (460, 840), (525, 725), (505, 695), (523, 655)])
HOLE = np.array([(560, 768), (644, 864), (512, 850)])
LETTER_I = [np.array([(400, 271), (500, 258), (611, 259), (610, 313), (500, 311), (357, 322), (362, 300), (386, 290)]), np.array([(650, 262), (685, 268), (690, 290), (707, 303), (707, 318), (650, 318)])]
LETTER_R = curve([(353, 372, 1), (500, 361), (607, 361, 1), (606, 422, 1), (553, 420, 1), (588, 448), (610, 480), (614, 510, 1), (543, 510, 1), (546, 478), (522, 440), (480, 426), (400, 430), (350, 438, 1)])
SLOTS = [np.array([(487, 662), (458, 706), (428, 768)]), np.array([(750, 806), (722, 852), (693, 910)])]
TONGUES = [
    [(515, 595), (506, 500), (484, 446)], [(306, 900), (314, 938), (350, 934), (424, 850), (432, 780)],
    [(712, 806), (760, 752), (880, 690), (926, 689)], [(604, 1086), (602, 1030), (650, 940), (692, 912)],
]
VENT = np.array([(0, 16.75), (-1.8, 16.7), (-3.7, 16.4), (-5.1, 19), (-3.2, 22.9), (-2.1, 21.9), (-0.9, 22.3), (0, 22.3)])
LID = np.array([(0, 17.35), (-1.8, 17.15), (-3.6, 16.6), (-4.5, 19), (-3.25, 21.2), (-3.1, 20.3), (-2.1, 20.8), (-1, 22.2), (0, 22.5)])
GRILLE = [
    ("#08090a", [(330, 905), (400, 935), (440, 975), (380, 985), (330, 950)]), ("#08090a", [(850, 905), (770, 935), (720, 975), (790, 985), (840, 950)]),
    ("#33353a", [(410, 945), (495, 978), (588, 1012), (690, 978), (742, 940), (722, 1000), (585, 1074), (450, 1020)]),
    ("#0a0b0c", [(425, 900), (520, 905), (530, 985), (440, 965)]), ("#0a0b0c", [(745, 900), (650, 905), (640, 985), (730, 965)]),
    ("#2f3136", [(520, 916), (648, 916), (636, 970), (532, 970)]),
]
CREASES = [np.array(line) for line in ([(290, 884), (380, 1010), (470, 1112)], [(868, 886), (790, 1010), (690, 1108)], [(352, 880), (430, 1000), (462, 1064)], [(806, 880), (735, 1000), (700, 1062)])]


def blend(table, at):
    knots, values = table[:, 0], table[:, 1:]
    slope = np.gradient(values, knots, axis=0)
    i = np.clip(np.searchsorted(knots, at) - 1, 0, len(knots) - 2)
    step = (knots[i + 1] - knots[i])[:, None]
    t = (at - knots[i])[:, None] / step
    return (2 * t**3 - 3 * t**2 + 1) * values[i] + (t**3 - 2 * t**2 + t) * step * slope[i] + (3 * t**2 - 2 * t**3) * values[i + 1] + (t**3 - t**2) * step * slope[i + 1]


def ledge(turn):
    return 14 + 1.5 * np.clip(-np.sin(turn), 0, 1) ** 3


def surface(turn, z, out=0.0):
    turn, z, out = (value.ravel() for value in np.broadcast_arrays(np.asarray(turn, float), np.asarray(z, float), np.asarray(out, float)))
    edge = ledge(turn)
    above = z >= edge - 1e-9
    high, low = blend(UPPER, np.clip((z - edge) / (TOP - edge), 0, 0.98)), blend(LOWER, np.clip(1 - z / edge, 0, 1))
    side, front, back = np.where(above[:, None], high, low).T
    c, s = np.cos(turn), np.sin(turn)
    power = np.where(s > 0, np.where(above, 1.88, 1.84), np.where(above, 1.96, 1.85))
    reach = ((np.abs(c) / side) ** power + (np.abs(s) / np.where(s > 0, front, back)) ** power) ** (-1 / power) + out
    return np.stack([13 + reach * c, MIDDLE + reach * s, z], 1)


def shell(around=72):
    turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
    edge = ledge(turns)
    rows = [surface(turns, FOOT + (edge - FOOT) * share - (2e-6 if share == 1 else 0)) for share in np.linspace(0, 1, 17)]
    rows += [surface(turns, edge + (TOP - edge) * share) for share in np.concatenate([np.linspace(0, 0.8, 15), [0.86, 0.91, 0.95, 0.98]])]
    mesh = Mesh()
    base = mesh.add(rows, closed=True)
    mesh.cap(base, around, len(rows) - 1, (13, MIDDLE, 27.05))
    return mesh


def box(u, v, corner, along, tall):
    along = np.array(along, float)
    length = np.hypot(*along)
    du, dv = u - corner[0], v - corner[1]
    return (du * along[0] + dv * along[1]) / length**2, 1 - (dv * along[0] - du * along[1]) / length / tall


def gloss(color, normal, power=0.2):
    window = np.clip((normal[:, 2] - 0.3) * 4, 0, 1) * np.clip((0.75 - normal[:, 2]) * 4, 0, 1)
    return color + (255 - color) * (window * power)[:, None]


def paint(where, normal):
    a, y, z = where[:, 0] - 13, where[:, 1], where[:, 2]
    spots = where - (13, 0, 0)
    color = np.tile(rgb(WHITE), (len(where), 1))
    faces = {name: facing(name, spots, normal) for name in ("left", "right", "rear", "top")}
    below = z < ledge(np.arctan2(y - MIDDLE, a))
    turn = np.degrees(np.arctan2(y - MIDDLE, a)) % 360
    module = np.zeros(len(where), bool)
    black = ~below & (z < np.interp(turn, SHOULDER[:, 0], SHOULDER[:, 1]))
    beside_rear = np.where(a > 0, faces["left"], faces["right"] * 1.8)
    rear = (y < 12) & np.where(below, faces["rear"] > beside_rear, faces["rear"] > 0.3)
    from_top = z > 22

    def put(hit, shade, strength=1.0):
        color[hit] = color[hit] * (1 - strength) + (rgb(shade) if isinstance(shade, str) else shade[hit]) * strength

    put((z < 3.3) | ((y > 27) & (z < 4)), "#1d1f22")
    put((y > 29.3) & (z >= 4) & (z < 13), CHIN)
    top, back, ahead = (seen(name, spots) for name in ("top", "rear", "front"))
    along, down = (35 - y) / 0.024, (27.9 - z) / 28.4 * 1184
    flank = (np.abs(a) > 1.5) & (z > 15)
    put(flank & within(PANEL, along, down), "#cdccc7")
    put(flank & within(PANEL, along, down) & near(RIDGE, along, down, 9), "#b9b7b0", 0.35)
    put(flank & within(PANEL, along, down) & near(RIDGE - (0, 13), along, down, 2.5), "#fbfbf9", 0.7)
    put(flank & within(FRAME, along, down), "#aeada8")
    for line, wide in STRIPES:
        put(flank & near(line, along, down, wide), "#aeada8")
    put(flank & (near(RIBBON, along, down, 3.4) | within(TAIL, along, down) | within(TICK, along, down)), "#a09f9a")
    put(flank & within(BAR, along, down) & ((along - 0.3 * down) % 6 < 2.9), "#45423e")
    put(flank & near(SEAM, along, down, 3), "#d0d0cc")
    put(flank & near(SEAM, along, down, 0.9), "#7d7c78")
    for side, name in ((1, "left"), (-1, "right")):
        u, v = seen(name, spots)
        here = (a * side > 0) & (faces[name] > 0.12)
        beside = here & ~rear
        black |= beside & below & within(SIDE_BLACK[side], u, v) & (y < 17)
        put(beside & within(UNDER, along, down) & (y > 12), CHIN)
        put(beside & within(FACE[side], u, v) & (y > 10), CHIN)
        put(beside & within(WINDOW[side], u, v), WHITE)
        put(beside & within(COVER, along, down), "#25272b")
        put(beside & near(np.vstack([COVER, COVER[:1]]), along, down, 2.2), "#08090a")
        module |= beside & within(MODULE[side], u, v)
        put(beside & within(STRIP, along, down), WHITE)
        stamp = COMLINK if side > 0 else GT
        put(beside & stamp.at(*box(u, v, *LETTERING[side])), "#e0301f")
    put((y > 25.6) & (z < 5.7), "#1d1f22")
    put((y > 24.7) & (np.abs(z - np.interp(y, RED[:, 0], RED[:, 1])) < 0.13), "#e0301f")
    u, v = back
    black |= rear & below & within(REAR_BLACK, u, v)
    put((z > 9) & (z < 24) & within(EDGE, along, down), "#0c0d0f")
    put((z > 9) & (z < 24) & near(EDGE, along, down, 5), "#1b1c1f")
    put(black, GLOSS)
    put(z < np.interp(turn, TRIM[:, 0], TRIM[:, 1]) - 0.02, "#212327")
    put(module, "#2f3136")
    behind = (y < 9.5) & (z > 14.5)
    for shape in (*LETTER_I, LETTER_R):
        put(behind & within(shape, u, v), "#e0342a")
    ring = curve([(424, 737, 1), (447, 705), (600, 703), (628, 737, 1), (603, 772), (450, 772)])
    put(rear & (z < 14.5) & (near(np.vstack([ring, ring[:1]]), u, v, 3) | SHOEI.at((u - 454) / 145, (759 - v) / 43)), "#d32c30")
    u, v = top
    put(from_top & near(SLOTS[0], u, v, 6), GLOSS)
    put(from_top & near(SLOTS[1], u, v, 6), GLOSS)
    crown = (z > 17) & (faces["top"] > 0.2)
    for line in TONGUES:
        put(crown & near(line, u, v, 6), "#d3d4d0", 0.7)
        put(crown & near(line, u, v, 1.8), "#8e9090")
    put(crown & (y > 7.6) & within(LETTER_A, u, v) & ~within(HOLE, u, v), "#e0342a")
    put(from_top & within(DASH, u, v), "#e0342a")
    u, v = ahead
    brow = (y > 20) & (z > 19)
    across, rise = a * (1 + 0.0035 * a**2), (z - BADGE[1]) * BADGE[3] + (BADGE[0] - y) * BADGE[2]
    ring = np.array([(-4.4, 0), (-3.2, 1.42), (3.2, 1.42), (4.4, 0), (3.2, -1.42), (-3.2, -1.42), (-4.4, 0)])
    put(brow & (near(ring, across, rise, 0.095) | SHOEI.at((across + 3.05) / 6.1, (rise + 0.82) / 1.64)), "#dd2c28")
    chin = (y > 28.5) & (z < 11)
    for shade, shape in GRILLE:
        put(chin & within(curve(shape, 2), u, v), shade)
    for line in CREASES:
        put(chin & near(line, u, v, 3), "#383a40")
    return np.where(black[:, None], gloss(color, normal), color)


def visor(rows=11, columns=65):
    def span(turn):
        heights = np.linspace(9.5, 22.6, 500)
        spots = surface(turn, heights)
        good = heights[within(EDGE, (35 - spots[:, 1]) / 0.024, (27.9 - heights) / 28.4 * 1184)]
        if not len(good):
            return None
        off = abs(13 - spots[np.abs(heights - good.max()).argmin(), 0])
        ease = np.clip((10.9 - off) / 5, 0, 1) * (np.sin(turn) > 0.3)
        ease = ease**2 * (3 - 2 * ease)
        return good.min(), good.max() * (1 - ease) + (21.68 - 0.0225 * off**2) * ease

    open_turns = [turn for turn in np.linspace(np.pi / 2 - 1.9, np.pi / 2 + 1.9, 700) if span(turn)]
    low, high = open_turns[0], open_turns[-1]
    share = np.linspace(-1, 1, columns)
    turns = (low + high) / 2 + (high - low) / 2 * (0.55 * share + 0.45 * np.sin(share * np.pi / 2))
    turns = np.concatenate([[low], turns, [high]])
    shares = np.concatenate([[0], np.linspace(0, 1, rows), [1]])
    raised = np.concatenate([[0], np.ones(rows), [0]])
    grid = []
    for turn, end in zip(turns, np.concatenate([[0], np.ones(columns), [0]])):
        bottom, top = span(np.clip(turn, low, high))
        lift = 0.02 + 0.2 * end * raised
        grid.append(surface(turn, bottom + (top - bottom) * shares, lift))
    mesh = Mesh()
    mesh.add(np.array(grid).transpose(1, 0, 2))
    return mesh


def glass(where, normal):
    a, y, z = where[:, 0] - 13, where[:, 1], where[:, 2]
    color = np.tile(rgb("#0d0e11"), (len(where), 1))
    shine = lambda at, wide: np.exp(-(((a - at) / wide) ** 2))
    fade = np.clip((z - 11) / 4, 0, 1) * np.clip((21.5 - z) / 2, 0, 1)
    light = 0.3 * shine(4.6, 0.7) * fade + 0.1 * shine(-5.6, 1.5) * fade + 0.1 * np.clip((z - 17) / 5, 0, 1)
    color += (np.array([190, 200, 215]) - color) * light[:, None]
    for sign in (1, -1):
        color[(np.sign(a) == sign) & ((y - 24.6) ** 2 + (z - 14.7) ** 2 < 0.05)] = rgb("#3b3e43")
    return color


def height(x, y):
    turn = np.arctan2(y - MIDDLE, x)
    reach = np.hypot(x, y - MIDDLE)
    levels = np.linspace(18, 26.85, 200)
    spots = surface(turn, levels) - (13, MIDDLE, 0)
    return float(np.interp(-reach, -np.hypot(spots[:, 0], spots[:, 1]), levels))


def mirrored(half):
    return np.vstack([half, half[-2:0:-1] * (-1, 1)])[::-1]


def dense(points, step=0.55):
    result = []
    for a, b in zip(points, np.roll(points, -1, 0)):
        pieces = max(1, round(np.hypot(*(b - a)) / step))
        result += [a + (b - a) * i / pieces for i in range(pieces)]
    return np.array(result)


def plate(half, lift, color):
    points = dense(mirrored(half))
    middle = np.array([0, 19.4])
    rows = [[(13 + x, y, height(x, y) + min(raised, 0) if raised < 0 else height(x, y) + lift(y) * raised) for x, y in middle + (points - middle) * size] for size, raised in ((1, -0.4), (1, 0.75), (0.965, 1), (0.6, 1.02), (0.25, 1.04))]
    mesh = Mesh()
    base = mesh.add(rows, closed=True)
    mesh.cap(base, len(points), len(rows) - 1, (13, middle[1], height(0, middle[1]) + lift(middle[1]) * 1.05))
    return mesh.part(color, 40)


def chin_vent():
    turns = np.pi / 2 + np.linspace(-0.36, 0.36, 13)
    share = np.abs(np.linspace(-1, 1, 13))
    rows = [surface(turns, z + drop * share, out * np.clip((1 - share) * 4, 0, 1)) for z, drop, out in ((4.6, 4.6, -0.05), (5.4, 4.2, 0.35), (7.6, 2.2, 0.8), (8.1, 1.9, 0.75), (8.2, 1.9, 0.1))]
    shelf = [surface(turns, z, out * np.clip((1 - share) * 5, 0, 1)) for z, out in ((9.1, -0.05), (9.2, 0.6), (10.3, 0.75), (10.6, 0.1))]
    latch = [surface(np.pi / 2 + np.linspace(-0.12, 0.12, 5), z, np.array([0, 1, 1, 1, 0]) * out) for z, out in ((8.3, 0), (8.5, 1.1), (9.8, 1.15), (10, 0))]
    parts = []
    for grid, color in ((rows, "#1f2125"), (shelf, "#191a1d"), (latch, "#34363b")):
        mesh = Mesh()
        mesh.add(grid, flip=True)
        parts.append(mesh.part(color, 35))
    return parts


def bake(mesh, page):
    name, (wide, tall, views) = page
    pixels = sheet(wide, tall)
    for view, least, bleed in views:
        view.draw(pixels, mesh, paint, least=least, bleed=bleed)
    save(name, pixels)
    return [view.print(name, pixels, 45) for view, _, _ in views]


def build():
    top, eyes = shell(), visor()
    left = View((27, 35, -0.5), (0, -36, 0), (0, 0, 28.4), (0, 0, 1024, 808))
    right = View((-1, -1, -0.5), (0, 36, 0), (0, 0, 28.4), (0, 0, 1024, 808))
    rear = View((26.6, -1, -0.5), (-27.2, 0, 0), (0, 0, 21), (0, 0, 1024, 640))
    front = View((-0.6, 35, -0.5), (27.2, 0, 0), (0, 0, 10.2), (0, 640, 1024, 384))
    crown = View((-0.6, 31.5, 27), (27.2, 0, 0), (0, -32, 0), (0, 0, 870, 1024))
    pages = {"helmet-left.webp": (1024, 808, [(left, 0.05, True)]), "helmet-right.webp": (1024, 808, [(right, 0.05, True)]), "helmet-ends.webp": (1024, 1024, [(rear, 0.55, False), (front, 0.6, False)]), "helmet-top.webp": (870, 1024, [(crown, 0.42, False)])}
    with ProcessPoolExecutor(4) as pool:
        prints = [entry for entries in pool.map(partial(bake, top), pages.items()) for entry in entries]
    page = sheet(512, 366)
    ahead = View((-0.6, 36, 5), (27.2, 0, 0), (0, 0, 19.4), (0, 0, 512, 366))
    ahead.draw(page, eyes, glass)
    save("helmet-visor.webp", page)
    shells = split(top, prints)
    parts = [
        *shells,
        eyes.part("#0d0e11", 80, prints=[ahead.print("helmet-visor.webp", page, 45)], lining=True),
        plate(VENT, lambda y: 0.32, "#131417"),
        plate(LID, lambda y: 0.45 + 0.05 * np.clip(y - 17, 0, 6), WHITE),
        *chin_vent(),
    ]
    for part in parts:
        points = part["mesh"]["points"]
        points[2::3] = [round(z - FOOT, 2) for z in points[2::3]]
        if "prints" in part:
            part["prints"] = [{**entry, "at": [*entry["at"][:2], round(entry["at"][2] - FOOT, 3)]} for entry in part["prints"]]
    return {"helmet": {"name": "Shoei GT-Air 3", "size": {"width": 26, "depth": 34.4, "height": 25.4}, "parts": parts}}


def split(top, prints):
    left, right, rear, front, crown = prints
    low, high = Mesh(), Mesh()
    points = np.array(top.points)
    for mesh, keep in ((low, lambda z: z < 18), (high, lambda z: z >= 18)):
        mesh.points = top.points
        mesh.quads = [quad for quad in top.quads if keep(points[quad][:, 2].mean())]
        mesh.triangles = [face for face in top.triangles if keep(points[face][:, 2].mean())]
        used = sorted({corner for face in mesh.quads + mesh.triangles for corner in face})
        index = {corner: i for i, corner in enumerate(used)}
        mesh.points = [top.points[corner] for corner in used]
        mesh.quads = [[index[corner] for corner in quad] for quad in mesh.quads]
        mesh.triangles = [[index[corner] for corner in face] for face in mesh.triangles]
    return [low.part(WHITE, 62, prints=[left, right, rear, front]), high.part(WHITE, 75, prints=[left, right, rear, crown])]
