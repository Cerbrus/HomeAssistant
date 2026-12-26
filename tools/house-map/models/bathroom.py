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
    r, chrome = 1.5, "#c3c8cd"
    parts = [
        disc(r, r, r, 0, 3.4, chrome),
        disc(r, r, 1, 3.4, 5.7, chrome),
        disc(r, r, r, 5.7, 9.1, chrome),
    ]
    return model(3, 9.1, 3, parts)


def shower_niche():
    black = "#121315"
    parts = [
        box(0, 0, 0, 92, 0.6, 32, black),
        box(0, 0.6, 0, 92, 4, 1, "#24262a"),
        box(0, 0.6, 31, 92, 1, 1, "#24262a"),
        box(0, 0.6, 0, 1, 1, 32, "#24262a"),
        box(91, 0.6, 0, 1, 1, 32, "#24262a"),
    ]
    return model(92, 5, 32, parts)


def wall_tap():
    parts = [
        box(0, 3, 0, 16, 4, 4),
        box(2, 0, 1, 2, 3, 2),
        box(12, 0, 1, 2, 3, 2),
        box(7, 5, 4, 2, 2, 6),
        box(7, 5, 9, 2, 18, 2),
    ]
    return model(16, 24, 12, parts)


def tap():
    return model(4, 16, 20, [box(0, 0, 0, 4, 4, 20), box(0.5, 4, 14, 3, 12, 2.5)])


PIPE = points(
    "647,397 607,397 607,549 576,549 576,412 209,412 209,504 484,504 484,641 882,641 882,458 "
    "760,458 760,549 729,549 729,427 913,427 913,672 454,672 454,534 147,534 147,504 178,504 "
    "178,412 147,412 147,381 622,381 622,350 117,350 117,430 147,430 147,487 117,487 117,565 "
    "423,565 423,703 944,703 944,397 699,397 699,580 790,580 790,489 837,489 837,611 515,611 "
    "515,473 239,473 239,443 545,443 545,580 638,580 638,428 647,428"
)

PIPE_SCALE = [(95, 264.6), (411, 176), (647, 98.5), (677, 89.5), (962, 0)]


def floor_heating():
    w, d, r = 264.6, 128, 5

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
            "extrude": {"polygon": [[0, 0], [176, 0], [176, 46], [w, 46], [w, d], [0, d]], "height": 0.1},
            "position": [0, 0, 0],
            "concave": True,
            "hidden": True,
        },
    ]
    return model(w, d, 1.4, parts)
