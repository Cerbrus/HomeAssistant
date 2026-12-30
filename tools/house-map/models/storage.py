import math

from .parts import BIRCH, OAK, OAK_SHELF, OFF_WHITE, STEEL, box, can, disc, model, panel


def bookcase():
    d, h, t = 35, 202, 2
    parts = []
    for x, w, doors in ((0, 80, True), (80, 60, False), (140, 80, True)):
        parts += [
            box(x, 0, 0, t, d, h),
            box(x + w - t, 0, 0, t, d, h),
            box(x + t, 0, 0, w - 2 * t, 1, h),
            box(x + t, 1, h - 5, w - 2 * t, d - 1.5, 5),
            box(x + t, 1, 0, w - 2 * t, d - 1.5, 8),
        ]
        levels = (98, 133, 160) if doors else (41, 68, 98, 133, 160)
        parts += [box(x + t, 1, z, w - 2 * t, d - 1.5, t) for z in levels]
        if not doors:
            continue
        for left in (x + t + 0.5, x + w / 2 + 0.2):
            wide = (w - 2 * t - 1) / 2 - 0.2
            parts += [box(left, d - 2, 8.3, wide, 1.4, 89.4)]
            parts += [
                box(a, d - 0.6, z, b, 0.6, c)
                for a, z, b, c in (
                    (left, 8.3, 5, 89.4),
                    (left + wide - 5, 8.3, 5, 89.4),
                    (left + 5, 8.3, wide - 10, 5),
                    (left + 5, 92.7, wide - 10, 5),
                )
            ]
        parts += [box(x + w / 2 + s, d, 88, 1.2, 1.5, 6, "#8b8f94") for s in (-4, 2.8)]
    return model(220, d, h, parts)


def samla(x, z, w, h, d=37.5):
    clear = {"color": "#b9c6cd", "alpha": 0.42}
    return [box(x, 0.3, z, w, d, h - 1.5, **clear), box(x - 0.3, 0, z + h - 1.5, w + 0.6, d + 0.4, 1.5, "#dfe7eb", alpha=0.75)]


def jonaxel():
    w, d, h, levels = 80, 38, 160, (6, 43, 80, 117, 153)
    parts = [box(x, y, 0, 2, 2, h, OFF_WHITE) for x in (0, w - 2) for y in (0, d - 2)]
    parts += [box(2, 0, z, w - 4, d, 2, OFF_WHITE) for z in levels]
    small, large, narrow = (28, (14, 14)), (28, (28,)), (18, (14, 14))
    rows = ((small, small), (large, small, narrow), (large, small), (small, (28, (14,))))
    for level, row in zip(levels, rows):
        for x, (wide, stack) in zip((2.6, 31.4, 60), row):
            for i, tall in enumerate(stack):
                parts += samla(x, level + 2 + sum(stack[:i]), wide, tall)
    parts += [box(60, 2, levels[2] + 2, 17.5, 34, 13, "#a97f50"), box(60, 3, levels[2] + 15, 17.5, 32, 8, "#25272b")]
    return model(w, d, h, parts)


def pax(door=None, knobs=False):
    w, d, h, wide = 100, 58, 201, 49.4
    parts = [box(0, 0, 0, w, d - 0.5, h), box(0.3, d - 0.5, 2, w - 0.6, 0.5, h - 2.4, "#6f7377")]
    parts += [box(x + 0.3, d, 2.4, wide, 2, 198, **({"color": door} if door else {})) for x in (0, 50)]
    if knobs:
        rows = range(14, 135, 20)
        parts += [box(x + a, d + 2, z, 2, 2, 2, "#f1f2f3") for x in (0, 50) for z in rows for a in (7, 24, 41)]
    else:
        parts += [box(x, d + 2, 92, 2, 1, 5, "#8b8f94") for x in (45, 53)]
    return model(w, d + (4 if knobs else 3), h, parts)


def kallax(shelves=()):
    w, d, h, t, inner, black = 42, 39, 147, 3.8, 1.6, "#23262b"
    space = (h - 2 * t - 3 * inner) / 4
    floors = [round(t + i * (space + inner), 2) for i in range(4)]
    parts = [box(0, 0, 0, t, d, h, black), box(w - t, 0, 0, t, d, h, black), box(t, 0, 0, w - 2 * t, 1, h, "#1a1c1f")]
    parts += [box(t, 1, z, w - 2 * t, d - 1, t, black) for z in (0, h - t)]
    parts += [box(t, 1, round(z - inner, 2), w - 2 * t, d - 1.5, inner, black) for z in floors[1:]]
    parts += [box(t, 1, round(floors[i] + (space - 1.6) / 2, 2), w - 2 * t, d - 1.5, 1.6, black) for i in shelves]
    parts += [box(t + 0.4, d - 3, z + 0.4, w - 2 * t - 0.8, 2, round(space - 0.8, 2), "#2c3036") for z in floors[:2]]
    return model(w, d, h, parts)


def lack_table():
    w, h, leg, black = 55, 45, 5, "#23262b"
    legs = [box(x, y, 0, leg, leg, h - leg, black) for x in (0, w - leg) for y in (0, w - leg)]
    return model(w, w, h, [box(0, 0, h - leg, w, w, leg, black), *legs])


def candles(x, z, front, rows):
    parts, r = [], 1.05
    for level, colors in enumerate(rows):
        for i, color in enumerate(colors):
            if color:
                a, b, reach = round(x + r + 2.15 * i + r * level, 2), round(z + r + 1.85 * level, 2), front - (i * 7 % 4) * 0.5
                parts += [disc(a, b, r, reach - 24, reach, color), disc(a, b, 0.9, reach, reach + 1.6, color, 0.35)]
                parts += [disc(a, b, 0.12, reach + 1.6, reach + 2.4, "#e9e6da")]
    return parts


def besta():
    w, d, h, leg, t = 180, 40, 48, 10, 1.6
    black, front, inside = "#23262b", "#25282d", "#0b0c0e"
    top, niche = h - t, h - t - 10.4
    parts = [box(x, 0, leg, 60, d - 2, top - leg, inside) for x in (0, 120)]
    parts += [box(60, 0, leg, 60, d - 2, niche - leg, inside), box(60, 0, niche, 60, 1, top - niche, "#17191c")]
    parts += [box(x, 1, niche, t, d - 1, top - niche, black) for x in (60, 120 - t)]
    parts += [box(60 + t, 1, niche, 60 - 2 * t, d - 1.4, 0.8, "#1d2024")]
    parts += [box(0, 0, top, w, d, t, black)]
    parts += [box(x + 0.3, d - 2, leg, 59.4, 2, top - leg - 0.3, front) for x in (0, 120)]
    parts += [box(60.3, d - 2, leg, 59.4, 2, niche - leg - 0.3, front)]
    cream, sage, navy, plum, teal, white = "#e6e0cb", "#a9b3a0", "#23273a", "#5b1f34", "#1f5a58", "#eeeeea"
    parts += candles(62.6, niche + 0.8, 34, ((cream,) * 5, (cream,) * 3))
    parts += candles(
        86,
        niche + 0.8,
        34.5,
        (
            (sage, sage, sage, sage, plum, plum, plum, plum, plum, navy, teal, teal, teal, teal),
            (sage, sage, sage, navy, plum, plum, plum, plum, navy, None, teal, teal, teal),
            (None, sage, None, navy, white, white, navy, white, None, None, teal, teal),
        ),
    )
    parts += [box(x, y, 0, 3.6, 3.6, leg, "#b9bdc2") for x in (4, 56.6, 62.4, 117.6, 172.4) for y in (2, d - 6)]
    return model(w, d, h, parts)


def helmer():
    w, d, h, high = 28, 43, 69, 10.2
    parts = [can(x, y, 0, 2, 4, "#1b1c1f") for x in (3.5, w - 3.5) for y in (4, d - 5)]
    parts += [box(0, 0, 4, w, d - 1, h - 4)]
    for i in range(6):
        z = round(5 + 10.6 * i, 2)
        parts += [box(0.8, d - 1, z, w - 1.6, 0.6, high), box(w / 2 - 4.5, d - 0.4, z + 6.4, 9, 0.4, 0.9, "#b9bec4")]
    return model(w, d, h, parts)


def bedside():
    w, d, h, t = 40, 40, 55, 4
    parts = [
        box(0, 0, h - t, w, d, t, OFF_WHITE),
        box(0, 0, 0, t, d, h - t, OFF_WHITE),
        box(w - t, 0, 0, t, d, h - t, OFF_WHITE),
        box(t, 0, 8, w - 2 * t, 1, h - t - 8, OFF_WHITE),
    ]
    parts += [box(t, 1, 35, w - 2 * t, d - 4, t / 2, OFF_WHITE), box(t, 1, 8, w - 2 * t, d - 2, t, OFF_WHITE)]
    return model(w, d, h, parts)


def mikael_cabinet():
    inner = "#b9a679"
    parts = [
        box(0, 0, 67, 40, 50, 3, BIRCH),
        box(0, 0, 0, 2.5, 50, 67, BIRCH),
        box(37.5, 0, 0, 2.5, 50, 67, BIRCH),
        box(2.5, 0, 0, 35, 1, 67, inner),
        box(2.5, 1, 3, 35, 48, 2, BIRCH),
        box(2.5, 1, 50, 35, 47, 1.6, inner),
    ]
    parts += [
        box(2.8, 47.6, 52, 34.4, 2, 14.6, "#f1f2f3"),
        box(13, 50.6, 59, 14, 1, 1.2, "#a9aeb3"),
        box(13, 49.6, 59, 1.2, 1.2, 1.2, "#a9aeb3"),
        box(25.8, 49.6, 59, 1.2, 1.2, 1.2, "#a9aeb3"),
    ]
    return model(40, 50, 70, parts)


def wall_basket():
    w, d, h, t = 56, 20, 90, 2.5
    parts = [box(x, y, 0, t, t, h, STEEL) for x in (0, w - t) for y in (0, d - t)]
    parts += [box(0, y, z, w, t, t, STEEL) for y in (0, d - t) for z in (0, 26, h - t)]
    parts += [box(x, 0, z, t, d, t, STEEL) for x in (0, w - t) for z in (0, 26, h - t)]
    parts += [
        box(t, t, 1, w - 2 * t, d - 2 * t, 1.5, OAK),
        box(t, t, 26.5, w - 2 * t, d - 2 * t, 1.5, OAK),
        box(t, t, h - 2, w - 2 * t, d - 2 * t, 1.5, OAK),
        {**panel(t, 28.5, w - 2 * t, h - 31, 1.2, "#aab3b8"), "mirror": True},
    ]
    return model(w, d, h, parts)


def detolf():
    w, d, h, chrome = 37, 43, 163, "#b4babf"
    parts = [
        box(0, 0, 0, w, d, 5),
        box(0, 0, h - 5, w, d, 5),
        box(0.8, 0.8, 5, w - 1.6, d - 1.6, h - 10, "#bfe3ee", alpha=0.16),
    ]
    parts += [box(x, y, 5, 1, 1, h - 10, chrome) for x in (1.2, w - 2.2) for y in (1.2, d - 2.2)]
    parts += [box(1.6, 1.6, z, w - 3.2, d - 3.2, 0.8, "#a9d6d0", alpha=0.55) for z in (43, 81, 119)]
    return model(w, d, h, parts)


def bottle(x, y, z, r, h, color, cap, **more):
    body, neck = h * 0.62, r * 0.4
    return [
        can(x, y, z, r, body, color, **more),
        can(x, y, z + body, r, h * 0.13, color, 0.4, **more),
        can(x, y, z + h * 0.75, neck, h * 0.17, color, **more),
        can(x, y, z + h * 0.92, neck * 1.15, h * 0.08, cap),
    ]


def rounded(x, y, z, w, d, h, r, color, **more):
    turns = [math.radians(30 * i) for i in range(4)]
    corners = ((w - r, d - r, 0), (r, d - r, 90), (r, r, 180), (w - r, r, 270))
    edge = [[round(cx + r * math.cos(math.radians(start) + turn), 2), round(cy + r * math.sin(math.radians(start) + turn), 2)] for cx, cy, start in corners for turn in turns]
    return {"extrude": {"polygon": edge, "height": h}, "position": [x, y, z], "color": color, **more}


def canister(x, floor, share, food):
    w, d, h, r = 8, 17, 25, 2.2
    return [
        rounded(x + 0.5, 5.5, floor, w - 1, d - 1, round(h * share, 2), r - 0.4, food),
        rounded(x, 5, floor, w, d, h, r, "#dfe8ec", alpha=0.25),
        rounded(x - 0.2, 4.8, floor + h, w + 0.4, d + 0.4, 1.6, r, "#f1f1ee"),
    ]


def rack_contents(floor):
    parts = []
    for x, share, food in ((8.5, 0.28, "#8a6a48"), (17.5, 0.62, "#e3d9c4"), (26.3, 0.8, "#dba44a")):
        parts += canister(x - 4, floor, share, food)
    parts += [box(30.8, 4, floor, 2.8, 18, 28, "#141517"), box(30.9, 22, floor + 15, 2.6, 0.2, 12, "#f1f1ee")]
    parts += bottle(94.5, 12, floor, 3.2, 27, "#24402c", "#141517") + bottle(102.5, 14, floor, 4, 28, "#9c4a2c", "#e8e0cc")
    parts += [disc(102.5, floor + 9, 3, 17.9, 18.2, "#e8dcc0"), can(118.5, 9, floor, 5, 13, "#17181a")]
    parts += bottle(110.8, 14, floor, 3.3, 22, "#b08a3a", "#c9a14a") + [can(125.8, 14, floor, 3.6, 12, "#ececea", 0.6)]
    parts += [can(136.5, 13, floor, 3.9, 16, "#a9adb1"), can(136.5, 13, floor + 16, 4, 1.4, "#17181a")]
    return parts


def wall_rack():
    w, d, h, t = 145, 25, 37, 3
    posts = [0, 34, 87, w - t]
    parts = [box(x, y, 0, t, t, h, STEEL) for x in posts for y in (0, d - t)]
    parts += [box(t, y, z, w - 2 * t, t, t, STEEL) for y in (0, d - t) for z in (0, h - t)]
    parts += [box(x, t, z, t, d - 2 * t, t, STEEL) for x in posts for z in (0, h - t)]
    parts += [box(t, t, z, w - 2 * t, d - 2 * t, 1.5, OAK_SHELF) for z in (1, h - 2.5)]
    parts += [box(37, 1, 3, 50, d - 1.5, h - 6, OAK_SHELF), box(38.5, d - 0.5, 4.5, 47, 1, h - 9, OAK_SHELF)]
    return model(w, d, h, parts + rack_contents(2.5))


def coat_rack():
    w, d, h, pipe = 101, 38, 193, "#17181b"
    edge = [[w, 30], [88, 30.5], [74, 32.5], [58, 36], [44, 38], [28, 37.5], [12, 36], [1, 36]]
    post = lambda x, y, z, tall, r=1.7: {
        "cylinder": {"radius": r, "height": tall},
        "position": [x - r, y - r, z],
        "color": pipe,
    }
    parts = [
        {"extrude": {"polygon": [[0, 0], [w, 0], *edge], "height": 5}, "position": [0, 0, 188], "concave": True},
        post(8, 28, 0, 188),
        post(8, 28, 0, 1.2, 4.5),
        post(8, 28, 186.5, 1.5, 4.5),
        post(8, 28, 170.5, 6, 2.6),
        post(8, 8, 172, 16),
        post(8, 8, 186.5, 1.5, 4.5),
        post(94, 26, 172, 16),
        post(94, 26, 186.5, 1.5, 4.5),
        box(8, 26.5, 172, w - 8, 3, 3, pipe),
        box(6.5, 0, 172, 3, 28, 3, pipe),
        box(w - 1.2, 23.5, 169, 1.2, 9, 9, pipe),
        box(3.5, 0, 169, 9, 1.2, 9, pipe),
    ]
    return model(w, d, h, parts)


def window_sill(width, depth, start, end, reach):
    shape = [
        [start, 0],
        [end, 0],
        [end, reach],
        [width, reach],
        [width, reach + depth],
        [0, reach + depth],
        [0, reach],
        [start, reach],
    ]
    return model(width, reach + depth, 4, [{"extrude": {"polygon": shape, "height": 4}, "concave": True}])
