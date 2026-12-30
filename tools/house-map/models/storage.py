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


def storage_rack():
    w, d, h = 80, 40, 180
    parts = [box(x, y, 0, 2.5, 4, h, OFF_WHITE) for x in (0, w - 2.5) for y in (0, d - 4)]
    levels = (8, 42, 76, 110, 144, h - 5)
    parts += [box(2.5, 0, z, w - 5, d, 2.5, OFF_WHITE) for z in levels]
    parts += [box(x, 3, z + 2.5, 34, d - 5, 20, "#e4e9ec", alpha=0.32) for z in levels[:-1] for x in (4.5, 41.5)]
    parts += [
        box(x - 0.5, 2.5, z + 22.5, 35, d - 4, 1.5, "#eaeff2", alpha=0.5) for z in levels[:-1] for x in (4.5, 41.5)
    ]
    return model(w, d, h, parts)


def wardrobe_knobs():
    return model(50, 2, 122, [box(x, 0, z, 2, 2, 2, "#f1f2f3") for z in range(0, 121, 20) for x in (7, 24, 41)])


def cube_cabinet():
    w, d, h, t, black = 40, 40, 147, 3, "#23262b"
    parts = [box(0, 0, 0, t, d, h, black), box(w - t, 0, 0, t, d, h, black), box(t, 0, 0, w - 2 * t, 1.5, h, "#1a1c1f")]
    parts += [box(t, 1.5, z, w - 2 * t, d - 1.5, t, black) for z in (0, 28.8, 57.6, 86.4, 115.2, h - t)]
    parts += [box(t + 0.4, d - 3, z + t + 0.4, w - 2 * t - 0.8, 2, 25, "#2c3036") for z in (0, 28.8)]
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


def printer_cabinet():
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


def vitrine():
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
