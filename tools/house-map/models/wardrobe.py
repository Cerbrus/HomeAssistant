from . import parts as shapes
from .parts import box, can, disc, lettering, loft, model

BLACK, LEATHER, STEEL, DARK = "#17181b", "#212226", "#c9cdd0", "#1b1c1f"
RIBS, BONE, YELLOW, BLUE, HI_VIS = "#34363b", "#e6e5df", "#e3b41c", "#2447a8", "#cfe02f"


def soft(x, y, z, w, d, h, rounding, color, **more):
    return shapes.soft(x, y, z, w, d, h, [rounding] * 3, color, **more)


def plain(color):
    return lambda turn, down, *_: color


def ribbed(down, color=LEATHER):
    return RIBS if int(down / 1.6) % 2 else color


def sleeve_levels(x, y, top, length, wide):
    shape = ((1, 0, 0.82), (0.8, 2.5, 0.92), (0.55, 3.5, 1), (0.25, 1.5, 1.05), (0.08, 0, 1), (0, -1.5, 0.6))
    return [(top - share * length, x, y + out, wide * size, 5.2 * size, 5.2 * size) for share, out, size in shape]


def jacket(x, top, length, wide, sleeve, paint, body, collar=None, middle=32, broad=15, hanger=False, step=4):
    torso = [
        (top - length, x, middle, wide * 0.95, broad, broad),
        (top - length * 0.5, x, middle, wide * 0.9, broad * 0.92, broad * 0.92),
        (top - 12, x, middle, wide, broad * 1.05, broad * 1.05),
        (top - 4, x, middle, wide * 0.8, broad * 0.55, broad * 0.55),
        (top, x, middle, wide * 0.62, broad * 0.34, broad * 0.34),
    ]
    collar = collar or body
    parts = loft(torso, lambda turn, z, *_: collar if z > top - 5 else body, 7, 30)
    front, back = (sleeve_levels(x, middle + side * broad * 0.95, top - 4, sleeve, wide) for side in (1, -1))
    parts += loft(front, lambda turn, z, *_: paint(turn, top - 4 - z), step)
    parts += loft(back, plain(body), 14, 40)
    parts.append(box(x - 0.2, middle - 0.2, top - 1, 0.4, 0.4, 6, STEEL))
    if hanger:
        parts.append(box(x - 0.6, middle - 5, top - 0.5, 1.2, 10, 1.6, "#eceeee"))
    return parts, front


def leg_levels(x, top, foot, middle=28):
    tall = top - foot
    return [(foot + share * tall, x, middle + 7, 4.6 * size, 6.6 * size, 6.6 * size) for share, size in ((0, 0.8), (0.3, 0.95), (0.45, 1.05), (1, 1.15))]


def trousers(x, top, foot, paint, middle=28, step=5):
    levels = leg_levels(x, top, foot, middle)
    behind = [(z, a, b - 13, *rest) for z, a, b, *rest in levels]
    return loft(levels, paint, step) + loft(behind, plain(LEATHER), 30, 40), levels


def blue_jacket():
    return jacket(8, 176, 64, 4.4, 58, lambda turn, down, *_: BLACK if down < 9 else BLUE, "#1c2f78", BLACK, hanger=True, step=9)[0]


def white_shouldered_suit():
    def sleeve(turn, down, *_):
        if down < 9:
            return ribbed(down)
        if down < 23:
            return BONE
        if down < 25:
            return "#0e0f10"
        return BONE if down > 34 and 10 < turn < 90 else RIBS if down < 38 and -50 < turn < 0 else LEATHER

    x = 18
    legs, levels = trousers(x, 122, 32, lambda turn, z, *_: BONE if 50 < turn < 110 and 58 < z < 84 else LEATHER)
    word = lettering(levels, "VANUCCI", x - 3, 67, 0.85, BONE, True, 0.3, -0.12)
    return jacket(x, 177, 62, 5.2, 62, sleeve, LEATHER, hanger=True, step=2)[0] + legs + word


def white_striped_suit():
    def sleeve(turn, down, *_):
        if 5 < down < 14 and -70 < turn < 10:
            return "#b4b3ac" if 6.5 < down < 12.5 and -50 < turn < -10 else "#8b8c8a"
        return BONE if 20 < turn < 60 else LEATHER

    def leg(turn, z, *_):
        if z > 64:
            return BONE if turn < 35 or 50 < turn < 70 else LEATHER
        if z > 56:
            return ribbed(z)
        return BONE if -60 < turn < 40 else LEATHER

    x = 29
    legs, levels = trousers(x, 122, 30, leg, step=4)
    return jacket(x, 177, 62, 5.4, 60, sleeve, LEATHER, BONE, hanger=True)[0] + legs + lettering(levels, "DAINESE", x - 3.4, 67, 0.85, "#141517", True, 0.3)


def yellow_suit():
    def sleeve(turn, down, *_):
        if 7 < down < 15 and -70 < turn < 10:
            return "#b79c4c" if (int(down / 1.4) + turn // 20) % 2 else "#8a7a48"
        if 38 < down < 45 and turn > -30:
            return YELLOW if int(down / 1.4) % 2 else "#b98f10"
        return YELLOW if 60 < turn < 110 and 10 < down < 34 else LEATHER

    def leg(turn, z, *_):
        if z > 66 or not -60 < turn < 50:
            return LEATHER
        return YELLOW if z < 58 or int(z / 1.6) % 2 else "#b98f10"

    x = 40
    arms, levels = jacket(x, 175, 62, 5.4, 60, sleeve, LEATHER, YELLOW, hanger=True, step=1.8)
    legs, thigh = trousers(x, 122, 28, leg, step=2.4)
    word = lettering(levels, "DAINESE", x - 4.6, 144, 0.24, YELLOW, proud=0.35) + lettering(thigh, "DAINESE", x - 3, 70, 0.8, "#a88b3a", True, 0.3)
    return arms + legs + word


def black_leather_jacket():
    sleeve = lambda turn, down, *_: ribbed(down, BLACK) if 28 < down < 38 or 48 < down < 57 else BLACK
    return jacket(51, 176, 62, 5.8, 62, sleeve, BLACK, hanger=True, step=1.6)[0]


def black_white_trousers():
    x = 57
    legs, levels = trousers(x, 118, 28, lambda turn, z, *_: "#2c2e33" if z < 54 else BLACK, step=8)
    return legs + lettering(levels, "DAINESE", x - 2.8, 62, 0.8, BONE, True, 0.3)


def riding_boot(x, y):
    leather, worn, inner = "#17171a", "#1c1b1c", "#8f6a38"
    shaft = [(5, x + 5, y + 7.5, 4, 5, 5), (12, x + 5, y + 7, 3.9, 4.4, 4.6), (27, x + 5, y + 7, 5.2, 5.4, 5.6)]
    zipper = []
    for z in range(10, 42, 2):
        back = 5.35 + 0.018 * (z - 27) if z >= 27 else shapes.between(shaft, z + 1)[5]
        zipper.append(box(x + 4.6, round(y + 6.85 - back, 2), z, 0.8, 0.6, 2, "#3c3a39"))
    foot = [(1.6, x + 5, y + 13, 4.6, 14.5, 12), (5, x + 5, y + 13, 4.8, 14.2, 12), (8.5, x + 5, y + 11, 4.4, 11, 9.6), (11, x + 5, y + 9, 3.6, 6.4, 6.6)]
    return [
        soft(x + 0.2, y + 0.6, 1, 9.6, 27.4, 1.6, 0.7, "#0f0e0d"),
        *loft(foot, plain(worn), 1.7, 30),
        *loft(shaft, plain(leather), 6, 30),
        can(x + 5, y + 7, 27, 4.7, 0.3, "#3d2c17"),
        {"cylinder": {"radius": 5.3, "height": 18.5}, "position": [x - 0.3, y + 1.7, 27], "taper": 1.06, "color": leather, "lining": True},
        {"cylinder": {"radius": 4.9, "height": 18.4}, "position": [x + 0.1, y + 2.1, 27], "taper": 1.06, "color": inner, "lining": True},
        box(x + 3.4, y + 0.4, 39, 3.2, 0.7, 5, "#0f0e0d"),
        *zipper,
        box(x - 1, y + 3.4, 40, 0.6, 3, 2.2, "#0f0e0d"),
        box(x + 10.4, y + 3.4, 40, 0.6, 3, 2.2, "#0f0e0d"),
        box(x + 0.3, y + 1.6, 7.6, 9.4, 11, 2, "#141210"),
    ]


def mountain_boot(x, y):
    suede, sole, lace = "#77716a", "#1a1a1a", "#141414"
    parts = [
        soft(x, y, 0, 10.4, 28, 3.4, 1.4, sole),
        soft(x + 0.4, y + 0.5, 2.8, 9.6, 27, 6.5, 2.8, suede),
        soft(x + 0.8, y + 0.6, 6, 8.8, 13, 11, 3, suede),
        soft(x + 0.6, y + 0.4, 14.6, 9.2, 12.6, 3, 1.4, "#3d3f3a"),
        soft(x + 0.7, y + 21.5, 3, 9, 6.2, 4, 1.8, "#2b2b2a"),
    ]
    return parts + [box(x + 2.4, y + 12.5 + 2 * i, 13 - 1.5 * i, 5.6, 0.7, 0.7, lace) for i in range(4)]


def shoe(x, y, upper, sole):
    return [
        soft(x, y, 1, 9.5, 28, 2.6, 1.2, sole),
        soft(x + 0.4, y + 0.6, 2.8, 8.7, 26, 5, 2.4, upper),
        soft(x + 0.8, y + 14, 5, 7.9, 12.5, 5.5, 2.6, upper),
        soft(x + 2, y + 16, 9.2, 5.5, 8.5, 1.5, 0.7, "#2a2c2f"),
    ]


def bag(x, y, z, w, d, h, color, folds=0.6):
    return soft(x, y, z, w, d, h, min(w, d, h) * 0.45, color, bulge=0.5, folds=folds)


def tray(x, y, w, d):
    rims = ((x, y, w, 1), (x, y + d - 1, w, 1), (x, y + 1, 1, d - 2), (x + w - 1, y + 1, 1, d - 2))
    return [box(x, y, 0, w, d, 0.8, "#232528"), *(box(a, b, 0.8, c, e, 1.2, "#2f3236") for a, b, c, e in rims)]


def basket(x, y):
    wicker = {"cylinder": {"radius": 13.5, "height": 34}, "position": [x - 13.5, y - 13.5, 0], "taper": 1.2, "color": BLACK, "lining": True}
    ribs = [can(x, y, z, 13.7 * (1 + 0.2 * z / 34), 0.7, "#2a2b2e", lining=True) for z in (8, 16, 24, 33)]
    return [wicker, *ribs, can(x, y, 0.2, 13, 1, BLACK)]


HELMET = [
    (0, 13, 17, 8.5, 9.6, 12.1),
    (2, 13, 17, 10, 13.8, 12.3),
    (4, 13, 17, 11, 15.6, 12.5),
    (7, 13, 17, 12.2, 16.6, 13.8),
    (10, 13, 17, 12.9, 16.8, 14.9),
    (13, 13, 17, 13, 16.3, 16),
    (15, 13, 17, 12.9, 15.7, 16.7),
    (17, 13, 17, 12.5, 14.8, 16.7),
    (19, 13, 17, 11.6, 13.7, 15.5),
    (21, 13, 17, 10.3, 12.2, 13.6),
    (23, 13, 17, 8.4, 10.6, 10.7),
    (25, 13, 17.5, 6, 7.7, 7.5),
    (26.5, 13, 18, 3.6, 5, 4.6),
    (27.3, 13, 18.5, 1.6, 2.5, 2.5),
]
VISOR = [(40, 21.8), (29.2, 21.8), (26.3, 16.8), (22.2, 14.4), (17.4, 13.4), (14.5, 12.1), (13.5, 10), (14.1, 8.2), (17, 6.8), (21.1, 6.1), (25.5, 6.4), (32.5, 8.2), (40, 8.4)]
FLASH = [(21.1, 6.1), (25.5, 6.4), (32.5, 8.2), (32, 7.4), (25.5, 5.5), (22, 5.3)]
CHIN = {
    1: [(40, 8.4), (25.5, 6.5), (14.1, 8.4), (10.4, 7.1), (11.3, 5), (15.2, 3.75), (14.5, 1.8), (25.7, 1.2), (40, 1)],
    -1: [(40, 8.4), (25.5, 6.5), (14.5, 8.7), (10.7, 8.9), (13.6, 6.6), (14.8, 4.6), (15.2, 1.8), (25.7, 1.2), (40, 1)],
}
PANEL = [(21.1, 22.9), (18.2, 24.3), (15.2, 22.6), (8.6, 22.1), (5.6, 19.3), (8.9, 17), (19.6, 17)]
FRAME = [(22, 23.6), (18.2, 25.2), (15, 23.4), (8.2, 22.9), (4.4, 19.4), (8.4, 16.3), (20.4, 16.3)]
SCOOP = [(24, 21), (22, 23.6), (20.4, 16.3), (23, 17.2)]


def inside(shape, y, z):
    hit = False
    for (ay, az), (by, bz) in zip(shape, shape[1:] + shape[:1]):
        if (az > z) != (bz > z) and y < ay + (z - az) * (by - ay) / (bz - az):
            hit = not hit
    return hit


def rear_paint(side, y, z, x):
    gloss = "#121316"
    across = x - 13
    if y < 4 and abs(across) < 9.5:
        if 9.6 < z < 13.9:
            return gloss
        if 6.2 < z <= 9.6:
            return None if across > 0 else gloss
        if 4.4 < z <= 6.2:
            return gloss if abs(across) > 4 else None
        return None
    if side > 0:
        hub = [(-1, 13.8), (0.8, 13.8), (4.5, 15), (7.1, 13.6), (9.3, 11), (10.8, 7.9), (11.3, 5), (10, 2.9), (7.8, 2.9), (4.9, 5.2), (4.9, 6.4), (2.3, 9.6), (-1, 9.6)]
        return gloss if inside(hub, y, z) else None
    if ((y - 4.6) / 4.2) ** 2 + ((z - 12.6) / 3.3) ** 2 < 1 or ((y - 7.4) / 3.8) ** 2 + ((z - 4.9) / 2.3) ** 2 < 1:
        return gloss
    return None


def helmet_paint(turn, z, x, y):
    side = 1 if x > 13 else -1
    if z < 1.1 + max(0, 13 - y) * 0.16:
        return "#1a1b1e"
    if y > 24.5 and 1.9 < z < 2.6:
        return "#d93a28"
    if inside(FLASH, y, z) and abs(x - 13) > 5:
        return "#ededeb"
    if inside(VISOR, y, z):
        return "#090a0c"
    if 26 < y < 30.5 and 4.2 < z < 4.8 and abs(x - 13) > 5:
        return "#d93a28"
    if inside(CHIN[side], y, z):
        return "#141518"
    if 14.2 < y < 20 and 1.8 < z < 2.5:
        return "#ededeb"
    if inside(PANEL, y, z):
        return "#c6c3b8"
    if inside(FRAME, y, z):
        return "#8f9298"
    if inside(SCOOP, y, z):
        return "#b9bcc1"
    return rear_paint(side, y, z, x) or "#ededeb"


def crown_height(x, y):
    for step in range(280, 120, -1):
        z = step / 10
        _, cx, cy, side, front, back = shapes.between(HELMET, z)
        if z <= HELMET[-1][0] and (abs(x - cx) / side) ** 2.27 + (abs(y - cy) / (front if y > cy else back)) ** 2.27 <= 1:
            return z
    return None


def crown_word():
    letter_a = ["##...........", "#####........", "..######.....", "....#######..", "....##..#####", "....##....###", "....##..#####", "....#######..", "..######.....", "#####........", "##..........."]
    letter_i = ["#########..##", "#########..##", "#########..##"]
    letter_r = ["#########....", "#########....", "#########....", ".....###.....", "......###....", "......###....", "......##....."]
    rows = [*letter_a, "", "", *letter_i, "", "", *letter_r]
    parts, size, y, walked = [], 0.62, 15.4, 0
    path = [y]
    while len(path) <= len(rows):
        following = y - 0.05
        rise = crown_height(13, y) - (crown_height(13, following) or 0)
        walked += (0.05**2 + max(0, rise) ** 2) ** 0.5
        y = following
        if walked >= size:
            path.append(y)
            walked = 0
        if y < 0.8:
            break
    for (far, near), row in zip(zip(path, path[1:]), rows):
        column = 0
        while column < len(row):
            end = column
            while end < len(row) and row[end] == "#":
                end += 1
            for start in range(column, end, 3):
                stop = min(end, start + 3)
                left, right = 13 + 4 - stop * size, 13 + 4 - start * size
                height = crown_height((left + right) / 2, (far + near) / 2)
                if height:
                    drop = max(0.5, crown_height(13, far) - crown_height(13, near) + 0.2)
                    parts.append(box(round(left, 2), round(near, 2), round(height - drop + 0.25, 2), round(right - left, 2), round(far - near, 2), round(drop, 2), "#d93a28"))
            column = max(end, column + 1)
    return parts


def badge(cx, z, size, behind):
    word = lettering(HELMET, "SHOEI", cx - 13.5 * size, z, size, "#d32c3a", proud=0.18, behind=behind)
    wide, tall = 16 * size, 11 * size
    low = z - 2 * size
    bars = [(cx - wide, low, 2 * wide, size), (cx - wide, low + tall - size, 2 * wide, size)]
    for sign in (-1, 1):
        bars += [(cx + sign * (wide + step * size) - size / 2, low + step * size, size, 1.4 * size) for step in (1, 2, 3)]
        bars += [(cx + sign * (wide + 4 * size) - size / 2, low + 4 * size, size, tall - 8 * size)]
        bars += [(cx + sign * (wide + step * size) - size / 2, low + tall - (step + 1.4) * size, size, 1.4 * size) for step in (1, 2, 3)]
    outlines = []
    for left, bottom, w, h in bars:
        pieces = 6 if w > 3 * size else 1
        for i in range(pieces):
            x = left + w * i / pieces
            _, middle, cy, side, front, back = shapes.between(HELMET, bottom + h / 2)
            reach = (back if behind else front) * (1 - min(0.98, abs(x + w / pieces / 2 - middle) / side) ** 2.2) ** 0.45
            y = cy - reach - 0.18 if behind else cy + reach - 1.3
            outlines.append(box(*(round(value, 2) for value in (x, y, bottom, w / pieces, 1.48, h)), "#d32c3a"))
    return word + outlines


def slab(points, low, high, color):
    return {"extrude": {"polygon": [[13 + x, y] for x, y in points], "height": round(high - low, 2)}, "position": [0, 0, low], "color": color, "concave": True}


def helmet():
    vents = [
        slab([(-5.6, 24.6), (-3, 23), (3, 23), (5.6, 24.6), (5.4, 19.5), (3.6, 16.6), (-3.6, 16.6), (-5.4, 19.5)], 24.4, 27.2, "#17181b"),
        slab([(-4.7, 22.6), (-2, 23.6), (2, 23.6), (4.7, 22.6), (5, 19.6), (3.4, 16.2), (-3.4, 16.2), (-5, 19.6)], 27.2, 28.2, "#ededeb"),
        box(12.2, 15.7, 27, 1.6, 2.4, 0.35, "#d93a28"),
        soft(8.8, 32, 6.2, 8.4, 2.6, 2, 0.8, "#2a2c30"),
        soft(9.8, 31.6, 3.8, 6.4, 2.4, 2, 0.8, "#1f2124"),
        box(-0.15, 19.4, 9.6, 1, 0.9, 0.9, STEEL),
        box(25.15, 19.4, 9.6, 1, 0.9, 0.9, STEEL),
        soft(23, 14, 0.6, 2.2, 10, 2.4, 0.9, "#26282c"),
    ]
    return model(26, 34, 28.4, [*loft(HELMET, helmet_paint, 0.6, 6), *badge(13, 21.6, 0.26, False), *badge(13, 10.9, 0.17, True), *crown_word(), *vents])


def riding_boots():
    return model(23, 29, 46, riding_boot(0.5, 0) + riding_boot(12, 0.6))


def mountain_boots():
    return model(23, 29, 18, mountain_boot(0.5, 0) + mountain_boot(12, 0.8))


def riding_gear():
    parts = [*blue_jacket(), *white_shouldered_suit(), *white_striped_suit(), *yellow_suit(), *black_leather_jacket(), *black_white_trousers()]
    parts += jacket(62, 177, 92, 6, 78, plain("#50545a"), "#474b50", step=13)[0]
    parts += jacket(72, 175, 76, 4.8, 62, plain(BLACK), BLACK, step=10)[0]
    parts += tray(1, 11, 34, 53) + basket(65, 46)
    parts += [bag(10, 20, 198, 20, 26, 21, "#a9aaac"), bag(29, 22, 198, 21, 28, 27, BLACK, 0.3), bag(47, 16, 198, 33, 36, 28, "#b4b4b7")]
    parts.append(box(2, 54, 198, 6, 6, 6, "#0f1012"))
    return model(82, 64, 228, parts)


HOOKS = (18, 26, 35, 51, 58, 66, 73.5, 81, 88)
HOOK_TIP, HOOK_FRONT = 167.6, 32.2


def rail_hook(x):
    return [
        box(x - 1.3, 26, 171.2, 2.6, 4, 4.2, BLACK),
        box(x - 0.5, 29.6, HOOK_TIP, 1, 1, 4, BLACK),
        box(x - 0.5, 29.6, HOOK_TIP - 0.6, 1, 4.2, 1, BLACK),
        box(x - 0.5, 33, HOOK_TIP - 0.6, 1, 0.9, 2.2, BLACK),
    ]


def hung(hook, x, bottom, side, depth, paint, step=6, y=28):
    tall = HOOK_TIP + 0.6 - bottom
    shape = ((0, 1, 1, 0), (0.45, 1.04, 1, 0), (0.72, 0.9, 0.9, 0.2), (0.9, 0.62, 0.66, 0.6), (0.97, 0.3, 0.32, 1), (1, 0.12, 0.12, 1))
    levels = [(bottom + share * tall, x + (hook - x) * near, y + (HOOK_FRONT - y) * near, side * wide, depth * deep, depth * deep) for share, wide, deep, near in shape]
    return loft(levels, paint, step)


def arm(x, y, top, bottom, side, paint, out=3, step=3):
    tall = top - bottom
    shape = ((0, 0.72, out), (0.35, 0.95, out), (0.6, 1, out * 0.6), (0.9, 0.95, 0), (1, 0.55, -1))
    return loft([(bottom + share * tall, x, y + forward, side * wide, side * wide, side * wide) for share, wide, forward in shape], paint, step)


def neck_warmers():
    teal, scale = "#2f8391", "#1f4f59"
    parts = [
        soft(5, 2, 147, 6.4, 9, 27, 1.8, "#2c292e", folds=0.4),
        soft(4.8, 2.6, 147.4, 6.8, 7.6, 7, 1.6, "#6f625f", folds=0.4),
        soft(4.8, 5, 168, 6.8, 5, 5, 1.4, "#8e3b42", folds=0.4),
        soft(5.4, 9.5, 144, 5.6, 5.4, 30, 1.6, "#4a4536", folds=0.4),
        soft(4.8, 14.6, 148, 6.8, 10.6, 26, 1.8, teal, folds=0.3),
        soft(5.2, 23.4, 152, 5.6, 3, 21, 1.2, "#a5352f", folds=0.4),
    ]
    for row in range(6):
        for column in range(3):
            y, z = 16 + 2.9 * column + 1.4 * (row % 2), 150 + 3 * row
            if y < 23.4:
                parts.append(box(4.6, y, z, 7.2, 1.7, 1.9, scale))
    return parts


def teddy():
    fur, light, dark, stripe = "#c9a27c", "#e2c8a6", "#3a271c", "#8d9196"
    return model(18, 17, 22, [
        soft(4.6, 2, 0, 8.8, 7.6, 11.5, 3.6, fur),
        soft(4.2, 1.7, 3.4, 9.6, 8.3, 7.4, 3.2, HI_VIS),
        box(5.6, 9.4, 4.6, 6.8, 0.7, 0.8, stripe),
        box(5.6, 9.4, 6.4, 6.8, 0.7, 0.8, stripe),
        soft(4.2, 2, 10.6, 9.6, 8.6, 9, 4.1, fur),
        soft(3.2, 4.6, 17, 3.8, 2.4, 3.8, 1.1, fur),
        soft(11, 4.6, 17, 3.8, 2.4, 3.8, 1.1, fur),
        soft(4, 6.3, 17.8, 2.2, 1, 2.2, 0.4, light),
        soft(11.8, 6.3, 17.8, 2.2, 1, 2.2, 0.4, light),
        soft(6.8, 8.8, 11.6, 4.4, 3.2, 3.8, 1.5, light),
        soft(8, 11.6, 13.9, 2, 0.9, 1.3, 0.4, dark),
        disc(7, 16, 0.5, 9.6, 10.6, dark),
        disc(11, 16, 0.5, 9.6, 10.6, dark),
        soft(1, 4, 5.4, 4.6, 5.4, 4, 1.8, fur),
        soft(12.4, 4, 5.4, 4.6, 5.4, 4, 1.8, fur),
        soft(1.6, 6, 0, 5.4, 10, 5, 2.3, fur),
        soft(11, 6, 0, 5.4, 10, 5, 2.3, fur),
        soft(2, 15.2, 0.4, 4.6, 1.2, 4.8, 0.5, light),
        soft(11.4, 15.2, 0.4, 4.6, 1.2, 4.8, 0.5, light),
    ])


def hall_coats():
    middle, top, shelf = 28, 166, 193
    gray, elbow = "#555a64", "#3e424b"
    moss, seam = "#50564f", "#3f443e"
    rust, dark_rust = "#c4462c", "#a33722"
    quilt = lambda turn, z, *_: seam if z % 11 < 1.4 else moss
    zipped = lambda turn, z, *_: dark_rust if -24 < turn < 0 else rust
    vest = lambda turn, z, *_: HI_VIS if z > 126 and (-70 < turn < -30 or 10 < turn < 50) else "#c5c8ca" if 112 < z < 113.6 and -70 < turn < 10 else "#1b1c20"
    parts = hung(HOOKS[0], 15.5, 72, 8.4, 11, plain("#474b55"))
    parts += arm(16.5, middle + 8, top - 8, 64, 5.6, lambda turn, z, *_: elbow if 88 < z < 108 and int(z / 2.2) % 2 else BLACK if z < 68 else gray, step=2.2)
    parts += [box(11.6, middle + 13.6, 146, 2.4, 0.6, 3, "#2c2f36"), box(9.6, middle + 13, 74, 1.4, 1, 3, "#d8702c")]
    parts += hung(HOOKS[1], 28, 92, 7.6, 10.4, lambda turn, z, *_: "#3a3c41" if 148 < z < 154 else BLACK, 6)
    parts += loft([(26, 24.5, middle + 5, 4.8, 5.6, 5.6), (62, 25, middle + 5, 5.4, 6.4, 6.4), (112, 25.5, middle + 4, 6, 7, 7)], lambda turn, z, *_: "#26282c" if 60 < z < 78 else BLACK, 8)
    parts += loft([(32, 33.5, middle - 4, 4.8, 5.6, 5.6), (62, 33, middle - 4, 5.4, 6.4, 6.4), (112, 31.5, middle - 3, 6, 7, 7)], plain("#131417"), 20)
    parts += hung(HOOKS[2], 42, 66, 8, 11, vest, 1.4)
    parts += arm(47, middle + 6, top - 34, 62, 4.6, lambda turn, z, *_: "#c23a2c" if z < 64.5 else "#202226", step=2.5)
    parts += [bag(38, 4, 124, 24, 17, 42, "#1c1d20", 0.3)]
    parts += hung(HOOKS[5], 66.5, 72, 9.4, 11, quilt, 1.4)
    parts += arm(69.5, middle + 8, top - 20, 58, 5.4, quilt, step=1.4) + arm(59.5, middle + 5, top - 24, 68, 4.4, quilt, step=1.4)
    parts += [soft(58, middle + 5, top - 29, 17, 9.5, 12, 3.6, "#596058", folds=0.6, lean=[0, -3]), soft(62.4, middle + 1, top - 15, 8, 6.5, 8, 2.6, "#4a5049", folds=0.4)]
    parts += hung(HOOKS[6], 77.5, 96, 3.4, 8, plain("#2f3237"), 12, 22)
    parts += hung(HOOKS[7], 85, 66, 7.4, 10, zipped, 7)
    parts += arm(89, middle + 6, top - 34, 60, 4.2, lambda turn, z, *_: dark_rust if z < 66 else rust, step=6)
    parts += [bag(79.5, middle, top - 34, 11, 12, 28, "#cd4d32", 0.6)]
    parts += [box(HOOKS[8] - 0.8 + 0.7 * i, 32 + 0.6 * i, 153 - 4 * i, 0.4, 1.4 + 0.4 * i, 11 + 4 * i, color) for i, color in enumerate((STEEL, "#7fb1d8", "#c23a2c"))]
    parts += [part for x in HOOKS for part in rail_hook(x)]
    parts += neck_warmers()
    parts += [bag(4, 4, shelf, 34, 27, 12, DARK), soft(5, 5, shelf + 9, 30, 25, 17, 6, "#1f2023", folds=0.7, bulge=0.4), bag(27, 17, shelf, 14, 15, 9, BLACK)]
    parts += [soft(8 + 5.5 * i, 28 + (i % 2), shelf + 0.4, 6.4, 1.2, 1.1, 0.5, "#2c2e32") for i in range(5)]
    parts += [soft(0.6, 2, shelf, 7, 15, 1.8, 0.7, "#b9a58e"), box(0.4, 21, shelf, 4, 12, 2.4, "#222428"), box(0.3, 22, shelf + 0.6, 0.3, 4, 1.2, "#8d9196")]
    parts += [bag(44, 1, shelf, 15, 19, 24, BLACK), bag(61, 1, shelf, 11, 18, 23, "#1b1c20"), bag(40, 24, shelf, 8, 9, 6, DARK)]
    parts += tray(46, 4, 48, 42)
    for x in (55, 65.5):
        parts += shoe(x, 12, "#1f2023", "#0f1011")
    for x in (75, 84.6):
        parts += shoe(x, 14, "#8f959c", "#eeefef")
    return model(101, 48, 222, parts)
