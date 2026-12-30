import math
from itertools import pairwise

from .parts import box, disc, model, points

TOILET_WIDTH, TOILET_DEPTH = 36, 53


def toilet_shape(scale=1, back=0):
    r = TOILET_WIDTH / 2 * scale
    depth = TOILET_DEPTH * scale
    arc = [(r * math.cos(a), depth - r + r * math.sin(a)) for a in (i * math.pi / 14 for i in range(15))]
    return [[round(TOILET_WIDTH / 2 + x, 3), round(y, 3)] for x, y in [(r, back), *arc, (-r, back)]]


def toilet_stage(low, high, z0, z1):
    base = toilet_shape(low)
    grow = high / low
    middle = [sum(p[k] for p in base) / len(base) for k in (0, 1)]
    lean = [(middle[0] - TOILET_WIDTH / 2) * (grow - 1), middle[1] * (grow - 1)]
    return {"extrude": {"polygon": base, "height": z1 - z0}, "position": [0, 0, z0], "taper": grow, "lean": lean}


def wall_toilet():
    parts = [
        toilet_stage(0.6, 0.84, 7, 18),
        toilet_stage(0.84, 1, 18, 38),
        {"extrude": {"polygon": toilet_shape(), "height": 2}, "position": [0, 0, 38]},
        {"extrude": {"polygon": toilet_shape(0.98, 5), "height": 3}, "position": [0, 0, 40]},
    ]
    return model(TOILET_WIDTH, TOILET_DEPTH, 43, parts)


def rain_shower():
    chrome = "#c3c8cd"
    parts = [
        box(5, 14, 208, 28, 28, 1.5, chrome),
        box(17.5, 0, 210, 2.5, 30, 2, chrome),
        box(17.5, 4, 108, 2.5, 2.5, 103, chrome),
        box(17, 0, 176, 3.5, 5, 3, chrome),
    ]
    parts += [
        box(4, 3, 104, 30, 5, 5, chrome),
        box(9, 0, 105, 3, 4, 3, chrome),
        box(26, 0, 105, 3, 4, 3, chrome),
        box(22, 6, 160, 3, 3, 22, chrome),
        {"cylinder": {"radius": 5.5, "height": 3}, "position": [18, 6, 181], "color": chrome},
    ]
    return model(38, 42, 212, parts)


def glass_knob():
    return model(3, 9.1, 3, [disc(1.5, 1.5, 1.5, 0, 9.1, "#c3c8cd")])


def shower_drain():
    rim = "#b9bec4"
    parts = [
        box(0, 0, 0, 60, 0.4, 0.3, rim),
        box(0, 6.6, 0, 60, 0.4, 0.3, rim),
        box(0, 0.4, 0, 0.4, 6.2, 0.3, rim),
        box(59.6, 0.4, 0, 0.4, 6.2, 0.3, rim),
    ]
    return model(60, 7, 0.3, parts)


def wall_tap():
    parts = [
        box(0, 3, 0, 16, 4, 4),
        box(2, 0, 1, 2, 3, 2),
        box(12, 0, 1, 2, 3, 2),
        box(7, 5, 4, 2, 2, 6),
        box(7, 5, 9, 2, 18, 2),
    ]
    return model(16, 24, 12, parts)


def basin_cabinet():
    w, d, h, side, gap, front = 58, 40, 50, 1.6, 0.6, 2
    deep = d - front - gap
    parts = [box(x, 0, 0, side, deep, h) for x in (0, w - side)]
    parts += [box(side, 0, 0, w - 2 * side, deep, h - 10.5), box(0.4, deep, 0.4, w - 0.8, gap, h - 0.8, "#1c1a18")]
    for low, tall in ((0, 24.4), (25, 24)):
        parts += [box(0, deep + gap, low, w, front, tall - 3), box(0, deep + gap, low + tall - 3, w, 0.9, 3)]
    return model(w, d, h, parts)


def basin():
    w, d, h, rim, back, front, side, chrome = 60, 42, 14, 4, 14, 4, 7, "#b4babf"
    wide, deep, low = w - 2 * side, d - back - front, h - rim
    parts = [
        box(0, 0, low, w, back, rim),
        box(0, d - front, low, w, front, rim),
        box(0, back, low, side, deep, rim),
        box(w - side, back, low, side, deep, rim),
        box(side - 1, back - 1, 0, wide + 2, 1, low),
        box(side - 1, d - front, 0, wide + 2, 1, low),
        box(side - 1, back, 0, 1, deep, low),
        box(w - side, back, 0, 1, deep, low),
        box(side, back, 0, wide, deep, 1),
        {"cylinder": {"radius": 2.4, "height": 0.6}, "position": [w / 2 - 2.4, 21, 1], "color": chrome},
        disc(w / 2, 9, 1.2, back, back + 0.2, chrome),
    ]
    return model(w, d, h, parts)


def basin_tap():
    pipe = lambda z, r, start, end, rise: {**disc(3, z, r, start, end, None), "lean": [0, rise]}
    round_part = lambda r, z, tall: {"cylinder": {"radius": r, "height": tall}, "position": [3 - r, 3 - r, z]}
    parts = [round_part(3, 0, 0.7), round_part(2.4, 0.7, 12.3), round_part(2.5, 13.3, 3.7)]
    parts += [pipe(6, 1.3, 4.5, 12, 2.6), pipe(8.6, 1.5, 12, 17, 1.7), pipe(14.6, 0.5, 5, 10, 1.4)]
    return model(6, 17, 17, [{key: value for key, value in part.items() if value is not None} for part in parts])


def basin_lamp():
    w, d, steel = 31, 13.5, "#17181b"
    parts = [
        box(w / 2 - 2, 0, 0, 4, d - 3.5, 1.5, steel),
        box(0, d - 3.5, 1.6, w, 3.5, 0.9, steel),
        box(0, d - 3.5, 0, w, 3.5, 1.6, "#f4f6ff", glow=True),
    ]
    return model(w, d, 2.5, parts)


def tap():
    return model(4, 16, 20, [box(0, 0, 0, 4, 4, 20), box(0.5, 4, 14, 3, 12, 2.5)])


PIPE = points(
    "647,397 607,397 607,549 576,549 576,412 209,412 209,504 484,504 484,641 882,641 882,458 "
    "760,458 760,549 729,549 729,427 913,427 913,672 454,672 454,534 147,534 147,504 178,504 "
    "178,412 147,412 147,381 622,381 622,350 117,350 117,430 147,430 147,487 117,487 117,565 "
    "423,565 423,703 944,703 944,397 699,397 699,580 790,580 790,489 837,489 837,611 515,611 "
    "515,473 239,473 239,443 545,443 545,580 638,580 638,428 647,428"
)

PIPE_SCALE = [(95, 272.5), (411, 183.9), (647, 98.5), (677, 89.5), (962, 0)]


def floor_heating():
    w, d, r = 272.5, 128, 5

    def across(x):
        for (a, p), (b, q) in pairwise(PIPE_SCALE):
            if x <= b:
                return p + (x - a) * (q - p) / (b - a)

    corners = [(across(x), d - (y - 338) * d / 383) for x, y in PIPE]
    path = [corners[0]]
    for a, b, c in zip(corners, corners[1:], corners[2:]):
        inn, out = math.dist(a, b), math.dist(b, c)
        s = min(r, inn / 2, out / 2)
        p = [b[k] + (a[k] - b[k]) * s / inn for k in (0, 1)]
        q = [b[k] + (c[k] - b[k]) * s / out for k in (0, 1)]
        path += [
            tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * b[k] + t * t * q[k] for k in (0, 1))
            for t in (0, 0.25, 0.5, 0.75, 1)
        ]
    path.append(corners[-1])
    path = [p for i, p in enumerate(path) if i == 0 or math.dist(p, path[i - 1]) > 0.05]
    normals, half = [], 1.3
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        size = math.dist(a, b)
        normals.append((-(b[1] - a[1]) / size * half, (b[0] - a[0]) / size * half))
    side = lambda s: [[round(p[0] + s * n[0], 2), round(p[1] + s * n[1], 2)] for p, n in zip(path, normals)]
    ring = side(1) + side(-1)[::-1]
    parts = [
        {"extrude": {"polygon": ring, "height": 1.4}, "position": [0, 0, 0], "concave": True},
        {
            "extrude": {"polygon": [[0, 0], [183.9, 0], [183.9, 46], [w, 46], [w, d], [0, d]], "height": 0.1},
            "position": [0, 0, 0],
            "concave": True,
            "hidden": True,
        },
    ]
    return model(w, d, 1.4, parts)
