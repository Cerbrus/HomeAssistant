import math

from .parts import CHAIR_GRAY, box, frame, model, rounded, soft


def sofa():
    w, d, arm = 225, 96, 25
    seat = (w - 2 * arm) / 2
    parts = [
        soft(1, 4, 2, w - 2, d - 6, 28, [5, 5, 4]),
        soft(0, 0, 2, w, 24, 68, [9, 9, 9]),
        *[soft(x, 3, 2, arm, d - 4, 58, [9, 9, 9]) for x in (0, w - arm)],
    ]
    for x in (arm - 0.5, arm + seat - 0.5):
        parts += [
            soft(x, 21, 27, seat + 1, d - 22, 19, [8, 8, 8], bulge=2.5),
            soft(x, 19, 42, seat + 1, 24, 36, [11, 11, 11], bulge=2, lean=[0, -8]),
        ]
    return model(w, d, 80, parts)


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
    wood, canvas = "#b98a55", "#ded6c4"
    w, d, seat, arm = 56, 48, 43, 62
    parts = [box(x, 1, 0, 3.5, d - 2, 3.5, wood) for x in (2, w - 5.5)]
    parts += [box(x, 1, seat, 3.5, d - 6, 3, wood) for x in (2, w - 5.5)]
    for y in (7, 35):
        parts += [
            box(2, y, 3.5, 4, 2, seat - 3.5, wood, lean=[w - 8, 0]),
            box(w - 6, y + 2.2, 3.5, 4, 2, seat - 3.5, wood, lean=[8 - w, 0]),
        ]
    for x in (2.5, w - 5):
        parts += [box(x, 36, seat + 3, 2.5, 3, arm - seat - 3, wood), box(x, 3, seat + 3, 2.5, 3, 88 - seat - 3, wood)]
    parts += [box(x, 1, arm, 6, d - 4, 2.2, wood) for x in (0, w - 6)]
    parts += [
        box(3, 5, seat + 1, w - 6, d - 13, 2.4, canvas, texture="fabric"),
        box(1.8, 2.4, 69, w - 3.6, 4.2, 17, canvas, texture="fabric"),
    ]
    return model(w, d, 88, parts)


def styrspel():
    gray, black = CHAIR_GRAY, "#1b1c1e"
    mesh = {"color": "#8d8a87", "texture": "ribbed"}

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
    parts += [
        {"extrude": {"polygon": rounded(6, 9, 48, 47, 9), "height": 3}, "position": [0, 0, 44], "color": gray},
        {
            "extrude": {"polygon": rounded(6.8, 9.8, 46.4, 45.4, 8.4), "height": 0.8},
            "position": [0, 0, 47],
            "grain": 0,
            **mesh,
        },
    ]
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
        box(13.2, 8.5, 48, 33.6, 0.8, 24, lean=[0, -3], taper=1.3, alpha=0.84, **mesh),
        box(8.16, 5.5, 72, 43.68, 0.8, 35.4, lean=[0, -6], taper=0.82, alpha=0.84, **mesh),
    ]
    parts += [
        box(14, 6, 48, 32, 2.6, 2.4, gray),
        box(12, -3, 105, 36, 2.6, 2.4, gray),
        box(27, -4.5, 88, 6, 3.4, 13, gray),
    ]
    parts += [
        *frame(12, 109, 36, 17, 7.5, 2.8, -3.6, -0.8, gray),
        {
            "profile": rounded(13.5, 110.5, 33, 14, 6),
            "y": [-1.4, -0.9],
            "alpha": 0.84,
            **mesh,
        },
    ]
    return model(60, 60, 126, parts)


def armrest_tray():
    black = "#222123"
    return model(21.5, 37, 22.4, [box(0, 0, 0, 0.5, 37, 21.9, black), box(21, 0, 0, 0.5, 37, 21.9, black), box(0, 0, 21.9, 21.5, 37, 0.5, black)])


def cushions(*places):
    return model(225, 96, 90, [soft(x, y, 43, 40, 18, 44, [8, 8, 8], color) for x, y, color in places])
