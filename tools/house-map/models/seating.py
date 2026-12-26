import math

from .parts import box, model


def sofa():
    parts = [
        {"box": [163.2, 69.12, 22], "position": [3.4, 1.44, 8]},
        {"box": [170, 12.24, 50], "position": [0, 0, 30]},
        {"box": [20.4, 59.76, 32], "position": [0, 12.24, 30]},
        {"box": [20.4, 59.76, 32], "position": [149.6, 12.24, 30]},
        {"box": [61.2, 56.88, 14], "position": [22.1, 12.96, 30]},
        {"box": [61.2, 56.88, 14], "position": [86.7, 12.96, 30]},
    ]
    return model(170, 72, 80, parts)


def chair_leg(x, y):
    foot = 1.1
    inner = lambda v: 9 if v < 21 else -9
    return {
        "cylinder": {"radius": foot, "height": 43},
        "position": [x - foot, y - foot, 0],
        "taper": 1.5,
        "lean": [inner(x), inner(y)],
        "color": "#1d1e21",
    }


def chair_shell(points, scale):
    return [[21 + (x - 21) * scale, 23 + (y - 23) * scale] for x, y in points]


CHAIR_SEAT = [[5, 4], [37, 4], [42, 12], [42, 36], [37, 42], [5, 42], [0, 36], [0, 12]]


def chair():
    parts = [
        *[chair_leg(x, y) for x in (3, 39) for y in (3, 39)],
        {"extrude": {"polygon": chair_shell(CHAIR_SEAT, 0.86), "height": 5}, "position": [0, 0, 42], "taper": 1 / 0.86},
        {"box": [34, 4.2, 18], "position": [4, 5, 45], "taper": 1.2, "lean": [0, -2.5]},
        {"box": [40.8, 5, 19], "position": [0.6, 2.1, 63], "taper": 0.9, "lean": [0, -2]},
    ]
    return model(42, 42, 82, parts)


def director():
    wood, canvas = "#b98a55", "#d8d0c0"
    parts = [box(x, y, 0, 3, 3, 62, wood) for x in (0, 53) for y in (4, 42)]
    parts += [box(x, 0, 62, 5, 48, 2.5, wood) for x in (-1, 52)]
    parts += [box(x, 0, 2, 3, 48, 3, wood) for x in (0, 53)]
    parts += [
        box(3, 4, 44, 50, 40, 2, canvas),
        box(0, 2, 62, 3, 3, 28, wood),
        box(53, 2, 62, 3, 3, 28, wood),
        box(2, 2, 72, 52, 2, 17, canvas),
    ]
    return model(56, 48, 90, parts)


def office_chair():
    gray, black = "#5a5b5c", "#1b1c1e"

    def strut(a, b, z, wide, tall):
        size = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / size * wide / 2, (b[0] - a[0]) / size * wide / 2
        corners = (a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)
        return {
            "extrude": {"polygon": [[round(x, 2), round(y, 2)] for x, y in corners], "height": tall},
            "position": [0, 0, z],
            "color": gray,
            "taper": 1,
        }

    feet, hub, inner = [(8, 8), (52, 8), (52, 52), (8, 52)], (30, 30), [(30, 18), (42, 30), (30, 42), (18, 30)]
    parts = [strut(foot, inner[i + k], 8, 2.6, 2.4) for i, foot in enumerate(feet) for k in (0, -1)]
    parts += [strut(node, hub, 8, 3.4, 3.4) for node in inner]
    for x, y in feet:
        parts += [
            {"disc": 3.6, "position": [x, 0, 3.6], "y": [y - 1.6, y + 1.6], "color": black},
            {"disc": 1.5, "position": [x, 0, 3.6], "y": [y - 1.8, y + 1.8], "color": "#2b2c2f"},
            box(x - 1.1, y - 1.1, 6.6, 2.2, 2.2, 1.8, black),
        ]
    parts += [
        {"cylinder": {"radius": 3, "height": 28}, "position": [27, 27, 11], "color": gray},
        {"cylinder": {"radius": 1.8, "height": 6}, "position": [28.2, 28.2, 36], "color": gray},
        box(19, 16, 40, 22, 26, 4, gray),
    ]
    parts += [box(6, 9, 44, 48, 47, 3, gray), box(8.5, 11.5, 47, 43, 42, 0.6, gray)]
    for side in (1, -1):
        at = lambda x, wide: x if side > 0 else 60 - x - wide
        parts += [
            box(at(2.5, 17), 29, 41, 17, 5, 3, gray),
            box(at(1.5, 4), 28, 41, 4, 7, 25, gray),
            box(at(0, 8), 20, 66, 8, 24, 3, gray),
        ]
        parts += [
            box(at(13, 2.6), 6, 48, 2.6, 2.6, 24, gray, lean=[-5 * side, -3], taper=1),
            box(at(8, 2.6), 3, 72, 2.6, 2.6, 35, gray, lean=[4 * side, -6], taper=1),
            box(at(26, 1.4), 1, 52, 1.4, 1.4, 48, gray, lean=[-11 * side, -5], taper=1),
        ]
        parts += [box(at(26, 1.2), -4, 100, 1.2, 1.2, 18, gray, lean=[0, -1.5], taper=1)]
    parts += [
        box(15, 6.8, 49, 30, 0.8, 23, gray, lean=[0, -3], taper=1.3, alpha=0.84),
        box(10.5, 3.8, 72, 39, 0.8, 34, gray, lean=[0, -6], taper=0.82, alpha=0.84),
    ]
    parts += [
        box(14, 6, 48, 32, 2.6, 2.4, gray),
        box(12, -3, 105, 36, 2.6, 2.4, gray),
        box(27, -4.5, 88, 6, 3.4, 13, gray),
    ]
    parts += [
        box(15, -4, 110, 30, 2, 1.8, gray),
        box(17, -1.5, 124, 26, 2, 1.8, gray),
        box(15, -4, 111, 1.8, 2, 14, gray, lean=[2, 2.5], taper=1),
        box(43.2, -4, 111, 1.8, 2, 14, gray, lean=[-2, 2.5], taper=1),
        box(16.5, -3.4, 111.5, 27, 0.8, 13, gray, lean=[0, 2.4], taper=0.9, alpha=0.84),
    ]
    return model(60, 60, 126, parts)
