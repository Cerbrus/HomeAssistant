import math

from .parts import box, can, disc, model

GRANITE, STEEL = "#2b2825", "#a9acb0"
STROKES = {
    "a": (0, 1.8, 1, 0.2),
    "b": (0.8, 1, 0.2, 1),
    "c": (0.8, 0, 0.2, 1),
    "d": (0, 0, 1, 0.2),
    "e": (0, 0, 0.2, 1),
    "f": (0, 1, 0.2, 1),
    "g": (0, 0.9, 1, 0.2),
}


SINK = (192, 24, 44, 42)
BRUSHED, CHROME = "#b7bbbe", "#c3c8cd"


def around_sink(w, d, z, h, color, **more):
    x, y, wide, deep = SINK
    middle = x + wide / 2
    left = [[0, 0], [middle, 0], [middle, y], [x, y], [x, y + deep], [middle, y + deep], [middle, d], [0, d]]
    right = [[w, d], [middle, d], [middle, y + deep], [x + wide, y + deep], [x + wide, y], [middle, y], [middle, 0], [w, 0]]
    shape = {"position": [0, 0, z], "color": color, "concave": True, **more}
    return [{"extrude": {"polygon": half, "height": h}, **shape} for half in (left, right)]


def sink_bowl():
    x, y, w, d = SINK
    low, top, t = 73, 92.3, 1.5
    tall = top - low
    return [
        box(x, y, low, w, d, 1, BRUSHED),
        box(x, y, low + 1, w, t, tall - 1, BRUSHED),
        box(x, y + d - t, low + 1, w, t, tall - 1, BRUSHED),
        box(x, y + t, low + 1, t, d - 2 * t, tall - 1, BRUSHED),
        box(x + w - t, y + t, low + 1, t, d - 2 * t, tall - 1, BRUSHED),
        can(x + w / 2, y + 13, low + 1, 4.6, 0.4, "#8f9397"),
        box(x + w / 2 - 3, y + t, top - 5, 6, 0.2, 1.4, "#3a3d40"),
    ]


def kitchen_tap():
    middle, bend, z = 11, 5.6, 21.5
    turn = lambda r, i: [round(2.6 + bend - r * math.cos(math.pi * i / 12), 2), round(z + r * math.sin(math.pi * i / 12), 2)]
    arc = [turn(bend + 1.1, i) for i in range(13)] + [turn(bend - 1.1, i) for i in range(12, -1, -1)]
    parts = [
        can(2.6, middle, 0, 2.6, 0.8, CHROME),
        can(2.6, middle, 0.8, 2.1, 9.2, CHROME),
        can(2.6, middle, 10, 1.1, z - 10, CHROME),
        {"profile": arc, "y": [middle - 1.1, middle + 1.1], "color": CHROME, "concave": True},
        can(2.6 + 2 * bend, middle, z - 4, 1.2, 4, CHROME),
        disc(2.6, 5.5, 1.5, 2.6, middle, CHROME),
        can(2.6, 3.2, 6.5, 0.45, 7, CHROME),
    ]
    return model(15.2, 13.6, 28.3, parts)


def coffee_machine():
    w, d, h, black, dark, metal = 19, 31, 31, "#17181a", "#26282b", "#8d9194"
    middle, back = w / 2, 9.4
    edge = [[round(middle + 8 * math.cos(math.pi * i / 12), 2), round(back + 2.4 - 10 * math.sin(math.pi * i / 12), 2)] for i in range(13)]
    parts = [
        {"extrude": {"polygon": edge, "height": 16}, "position": [0, 0, 0], "color": black},
        can(middle, back, 16, 8.1, 13, black, 1.15),
        can(middle, back, 29, 9.35, 1, dark),
        box(middle - 3.4, 3, 30, 6.8, 15, 0.5, black),
        box(middle - 5, back + 2.4, 5, 10, 0.3, 11, metal),
        box(middle - 3, back + 2.7, 13, 6, 6.6, 8, dark),
        box(middle - 2.8, back + 5, 9.6, 1.6, 3.2, 3.4, metal),
        box(middle + 1.2, back + 5, 9.6, 1.6, 3.2, 3.4, metal),
        box(w - 2.2, back + 1, 18, 1.2, 3, 7, metal),
        can(middle, 22, 0, 8.4, 5, black),
        can(middle, 22, 5, 7.6, 0.3, metal),
    ]
    parts += [can(middle + x, 22, 5.3, 0.9, 0.1, black) for x in (-1.8, 1.8)]
    return model(w, d, h, parts)


def hand_scanner():
    black, orange = "#17181a", "#d9532c"
    return model(9, 17, 22, [
        box(0.5, 0, 0, 8, 6, 1.4, black),
        box(2, 6, 0, 5, 10.5, 1, black),
        box(2.6, 3, 1.4, 3.8, 5, 3, black),
        can(4.5, 7, 3.6, 2, 1.2, orange),
        can(4.5, 7, 4.8, 1.8, 11.2, black, lean=[0, -1.6]),
        box(1.2, 0.6, 16, 6.6, 11.4, 4.6, black),
        box(1.8, 1.4, 20.6, 5.4, 9.4, 0.8, black),
        box(1, 1.6, 17, 0.2, 3.2, 2, orange),
        box(7.8, 1.6, 17, 0.2, 3.2, 2, orange),
    ])


def induction_hob():
    glass, line, sign = "#08090a", "#8f9396", "#c9ccce"
    parts = [box(0, 0, 0, 60, 52, 0.6, glass), box(0, 0, 0.6, 60, 4, 0.05, "#1a1c1e")]
    for x, y, wide in ((15.5, 13, 21), (43.5, 12, 15.5), (15.5, 35, 15), (43.5, 34, 19)):
        parts.append(box(x - wide / 2, y - 0.1, 0.6, wide, 0.25, 0.05, line))
        parts += [box(x - 0.1, y + step, 0.6, 0.25, 0.6, 0.05, line) for step in range(-9, 10, 2)]
    parts += [box(x, y, 0.6, 1, 1, 0.05, sign) for x, y in ((21, 46), (24, 44.6), (24, 47.4), (31, 44.6), (31, 47.4), (34, 46), (36.6, 46))]
    parts += [box(x, 46.4, 0.6, 1, 0.25, 0.05, sign) for x in (26.4, 28.8)]
    return model(60, 52, 0.65, parts)


def spice_rack():
    w, d, h, black = 33, 12, 29, "#17181a"
    parts = [box(x, y, 0, 0.6, 0.6, h, black) for x in (0, w - 0.6) for y in (0, d - 0.6)]
    for z in (1.5, 8.7, 15.9, 23.1):
        parts += [box(0, y, z, w, 0.6, 0.6, black) for y in (0.6, 9.5)]
        for i in range(7):
            x = 3 + 4.5 * i
            parts += [disc(x, z + 2.8, 2.1, 1.5, 9.5, "#7d5a38"), disc(x, z + 2.8, 2.2, 9.5, 11.4, "#b9bdc0")]
            if z > 2 or i < 3:
                parts.append(disc(x, z + 2.8, 1.7, 11.4, 11.6, "#232528"))
    return model(w, d, h, parts)


def soap_pump():
    return model(7, 7, 18, [
        can(3.5, 3.5, 0, 3.3, 12, "#232528"),
        can(3.5, 3.5, 12, 3.3, 1, "#232528", 0.5),
        can(3.5, 3.5, 13, 1.5, 1.6, CHROME),
        can(3.5, 3.5, 14.6, 0.5, 2, CHROME),
        box(2.7, 2.7, 16.6, 1.6, 4.3, 1.2, CHROME),
    ])


def knife_block():
    wood, handle = "#c79a5f", "#17181a"
    top = lambda x: 18 - 5 * x / 13
    parts = [{"profile": [[0, 0], [13, 0], [13, top(13)], [0, top(0)]], "y": [0, 8], "color": wood}]
    for x, long, places in ((9, 7.5, (0.7, 3.3, 5.9)), (3, 8.5, (1.6, 4.9))):
        end = [x + 0.36 * long, top(x) + 0.93 * long]
        grip = [[x, top(x)], [x + 2.4, top(x + 2.4)], [end[0] + 2.4, end[1] - 0.92], end]
        parts += [{"profile": [[round(v, 2) for v in spot] for spot in grip], "y": [y, y + 1.5], "color": handle} for y in places]
    parts += [box(13, y, 7, 1, 2.9, 3, handle) for y in (0.9, 4.2)]
    return model(14, 8, 26, parts)


def utensils():
    black, soft, wood, cream = "#17181a", "#232528", "#c79a5f", "#e6e0d2"
    parts = [box(x, y, 0, 0.6, 0.6, 12, black) for x in (0, 8.4) for y in (0, 8.4)]
    parts += [box(0, y, z, 9, 0.5, 0.6, black) for y in (0, 8.5) for z in (0, 3.8, 7.6, 11.4)]
    parts += [box(x, 0, z, 0.5, 9, 0.6, black) for x in (0, 8.5) for z in (0, 3.8, 7.6, 11.4)]
    parts += [box(0.4, 0.4, 0, 8.2, 8.2, 0.5, black)]
    parts += [box(x, y, 0.5, 1, 0.8, 18, color, lean=[lean, 0]) for x, y, lean, color in ((3, 6.5, -1.5, soft), (5.4, 2.4, 1, soft), (3.4, 2.4, -2, wood), (6.4, 4.6, 1.6, wood))]
    parts += [box(6.6 + 0.8 * i, 6.8, 0.5, 0.6, 0.6, 19, cream, lean=[1 + 0.6 * i, 0]) for i in range(2)]
    parts += [box(-0.6, 6.4, 18.5, 5.6, 0.7, 9.5, soft), box(-0.4, 2.4, 18.5, 4.2, 0.7, 8, wood), disc(8.4, 20.8, 2.6, 4.6, 5.3, wood)]
    parts += [box(x, 2.4, 18.5, 0.9, 0.7, 9.5, soft) for x in (4.6, 6.1, 7.6)]
    parts += [box(4.6, 2.4, z, 3.9, 0.7, 1.2, soft) for z in (17.4, 27.8)]
    return model(9, 9, 29, parts)


def paper_roll():
    black = "#17181a"
    parts = [box(0, 0, 0, 14, 14, 1.4, black), box(6.2, 6.2, 1.4, 1.6, 1.6, 30, black), can(7, 7, 1.8, 5.8, 23, "#f1f1ee")]
    return model(14, 14, 31.4, parts)


def leaning_board(x, y, thick, wide, z, h, color, tilt):
    return box(round(x - tilt * z, 2), y, z, thick, wide, h, color, lean=[round(-tilt * h, 2), 0])


def paddle(x, y, wide, blade, tall, color, tilt):
    grip = 3.8
    return [leaning_board(x, y, 1.8, wide, 0, blade, color, tilt), leaning_board(x, y + (wide - grip) / 2, 1.8, grip, blade, tall - blade, color, tilt)]


def cutting_boards():
    tall, columns, rows = 38, 7, 9
    wide, high = 26 / columns, tall / rows
    parts = paddle(12, 2.2, 16, 52, 70, "#a0683a", 0.14) + paddle(16, 3.4, 13, 36, 48, "#c79a5f", 0.18)
    parts += [
        leaning_board(9, round(21 + wide * i, 2), 3, round(wide, 2), round(high * j, 2), round(high, 2), "#8d6038" if (i + j) % 2 else "#c79a5f", 0.18)
        for i in range(columns)
        for j in range(rows)
    ]
    parts.append(leaning_board(12.2, 20.4, 0.9, 25, 0, 34, "#2f3234", 0.18))
    parts += [leaning_board(14 + 1.1 * i, 19, 0.9, 16, 0, 23.5, "#17191b", 0.2) for i in range(4)]
    return model(19, 48, 70, parts)


def kitchen_units():
    w, d, seam = 310, 72, 0.4
    parts = [
        box(0, 0, 0, w, 62, 12, "#5a5754"),
        box(0, 0, 12, w, 66, 61, "#1f2022"),
        *around_sink(w, 66, 73, 15, "#1f2022"),
        *around_sink(w, d, 88, 4, GRANITE, texture="quartz"),
        *sink_bowl(),
        box(0, 0, 92, w, 2, 14, GRANITE, texture="quartz"),
        box(0, 2, 92, 2, 68, 14, GRANITE, texture="quartz"),
        box(w - 2, 2, 92, 2, 68, 14, GRANITE, texture="quartz"),
    ]
    fronts = [(0, 124, 13, 35.5), (0, 124, 51.5, 35), (124, 62, 13, 73.5), (186, 62, 13, 73.5), (248, 62, 13, 73.5)]
    parts += [box(x + seam, 66, z, wide - 2 * seam, 2, tall, texture="concrete") for x, wide, z, tall in fronts]
    return model(w, d, 106, parts)


def black_cabinet(w, fronts):
    d, h, inside = 58, 237, "#17191c"
    parts = [box(0, 0, 0, w, d - 6, 10, inside), box(0, 0, 10, w, d - 2.4, h - 10, inside)]
    parts += [box(0.3, d - 2.4, low, w - 0.6, 2.4, high - low, texture="ash") for low, high in fronts]
    return model(w, d, h, parts)


def oven_cabinet():
    return black_cabinet(60, [(10.5, 133.8), (180.3, 236.5)])


def fridge_cabinet():
    return black_cabinet(39, [(10.5, 236.5)])


def combi_oven():
    w, d, h, strip, glass = 59.5, 6.5, 45.5, 35.2, "#0b0d10"
    parts = [
        box(0, 0, 0, w, 2, h, "#050607"),
        box(0, 2, 0, w, 0.6, strip - 0.8, glass),
        box(0, 2, strip + 0.8, w, 0.6, h - strip - 0.8, glass),
        box(5, 2.6, strip - 5.6, 1.5, 2.6, 2.4, STEEL),
        box(w - 6.5, 2.6, strip - 5.6, 1.5, 2.6, 2.4, STEEL),
        box(4, 5.2, strip - 6.2, w - 8, 1.3, 3.6, STEEL),
        disc(w / 2, strip + 5.6, 2.6, 2.6, 5, STEEL, 0.94),
        disc(w / 2, strip + 5.6, 2.1, 5, 5.1, "#101214"),
    ]
    dots = [((38.35, z, 0.2, 0.2), 28) for z in (0.5, 1.3)]
    segments = [
        ((x + a, z, wide, tall), 7 * place + index)
        for place, x in enumerate((35, 36.7, 39, 40.7))
        for index, (a, z, wide, tall) in enumerate(STROKES.values())
    ]
    for (x, z, wide, tall), row in dots + segments:
        low, high = strip + 4.6 + z, strip + 4.6 + z + tall
        corners = [[x, low], [x + wide, low], [x + wide, high], [x, high]]
        digit = {"color": glass, "texture": "digit", "row": row, "plain": True}
        parts.append({"profile": corners, "y": [2.6, 2.7], **digit})
    return model(w, d, h, parts)


def door_mat():
    w, d, edge = 98, 77, 3
    return model(w, d, 1, [box(0, 0, 0, w, edge, 0.5, "#2a2b2d"), box(0, edge, 0, w, d - edge, 1, texture="doormat")])


GROOVE = "#a9adb0"


def utility_units():
    w, d, h = 128, 62, 89
    parts = [
        box(0, 0, 0, w, 56, 10),
        box(0, 0, 10, w, 59.6, h - 10),
        box(0.4, 59.6, 10.4, w - 0.8, 0.4, h - 11, GROOVE),
    ]
    parts += [box(0.4, 60, 11, 63.2, 2, 36), box(0.4, 60, 50.5, 63.2, 2, 35.5), box(64.4, 60, 11, 63.2, 2, 75)]
    return model(w, d, h, parts)


def utility_drawers():
    w, d, h = 60, 38, 89
    parts = [
        box(0, 0, 0, w, 32, 10),
        box(0, 0, 10, w, 35.6, h - 10),
        box(0.4, 35.6, 10.4, w - 0.8, 0.4, h - 11, GROOVE),
    ]
    parts += [box(0.4, 36, 11, w - 0.8, 2, 36), box(0.4, 36, 50.5, w - 0.8, 2, 35.5)]
    return model(w, d, h, parts)


def tall_cabinet():
    w, d, h = 62, 68, 225
    parts = [box(0, 0, 0, w, 62, 8), box(0, 0, 8, w, 65.6, h - 8), box(0.4, 65.6, 8.4, w - 0.8, 0.4, h - 9, GROOVE)]
    parts += [box(0.4, 66, 9, w - 0.8, 2, 88), box(0.4, 66, 100.5, w - 0.8, 2, h - 100.5)]
    return model(w, d, h, parts)


def boiler_cabinet_doors():
    w, d, h = 62.2, 0.8, 216
    parts = [box(0, 0, 88, w, 0.3, 3.5, GROOVE), box(0, 0, 0, w, d, 88), box(0, 0, 91.5, w, d, h - 91.5)]
    return model(w, d, h, parts)


def utility_sink():
    w, d, h, t, rim = 48, 40, 25, 3, "#8b8f94"
    parts = [
        box(0, 0, 0, w, d, t),
        box(0, 0, t, w, t, h),
        box(0, d - t, t, w, t, h - t - 1),
        box(0, t, t, t, d - 2 * t, h - t - 1),
        box(w - t, t, t, t, d - 2 * t, h - t - 1),
        box(0, d - t, h - 1, w, t, 1, rim),
        box(0, t, h - 1, t, d - 2 * t, 1, rim),
        box(w - t, t, h - 1, t, d - 2 * t, 1, rim),
    ]
    return model(w, d, h, parts)


def sliding_rail():
    w, d, h = 183, 7, 22
    parts = [box(0, 2, 5, w, 1, 5)]
    for x in (14, 70):
        parts += [{**part, "moves": True} for part in (box(x, 5.4, 0, 6, 0.8, 16), disc(x + 3, 15, 4.5, 2, 5, "#101113"))]
    return model(w, d, h, parts)
