import math

from .parts import model

PLATE, COLUMN, SHOULDER = 17, 8.8, 31
SOOT, ASH, LEAD, PLUM, CREAM, CHALK = "#2c2c33", "#9698a5", "#6f7180", "#735c78", "#d9c98f", "#d8d8dc"
DRIPS = [
    (ASH, 14), (CREAM, 2), (LEAD, 9), (ASH, 20), (ASH, 6), (LEAD, 3), (CREAM, 12), (ASH, 17), (SOOT, 2),
    (ASH, 11), (LEAD, 5), (ASH, 22), (LEAD, 8), (PLUM, 17), (SOOT, 2), (PLUM, 8), (ASH, 19), (LEAD, 14),
    (PLUM, 21), (SOOT, 4), (PLUM, 10), (LEAD, 2), (PLUM, 16), (ASH, 23), (LEAD, 6), (CHALK, 12), (LEAD, 4),
    (ASH, 16), (LEAD, 9), (ASH, 21), (CREAM, 8), (CHALK, 15), (LEAD, 3), (ASH, 18), (LEAD, 2), (CREAM, 10),
]  # fmt: skip
POOL = [13.9, 12.8, 14.0, 13.3, 12.1, 13.7, 13.0, 14.2, 13.1, 11.9, 13.4, 14.0, 12.4, 13.6, 12.7, 13.8, 12.2, 13.2]


def ring(x, y, radii):
    turns = [2 * math.pi * i / len(radii) for i in range(len(radii))]
    return [[round(x + r * math.cos(a), 2), round(y + r * math.sin(a), 2)] for r, a in zip(radii, turns)]


def wax(x, y, radii, low, high, color, taper=1, lean=(0, 0), **more):
    shape = {"polygon": ring(x, y, radii), "height": round(high - low, 2)}
    return {"extrude": shape, "position": [0, 0, low], "color": color, "taper": taper, "lean": list(lean), **more}


def speckles():
    spots = [(15.2 + i % 3 * 0.4, i * 2.4) for i in range(24)]
    return [
        wax(PLATE + r * math.cos(a), PLATE + r * math.sin(a), [0.22] * 4, 1.6, 1.65, "#c9cacd", plain=True)
        for r, a in spots
    ]


def drip_candle():
    x, y = 13.5, 19.5
    parts = [
        wax(PLATE, PLATE, [15.2] * 28, 0, 1.5, "#66686f", PLATE / 15.2),
        wax(PLATE, PLATE, [16.3] * 28, 1.5, 1.6, "#484a50"),
        *speckles(),
        wax(PLATE, PLATE, POOL, 1.6, 2, LEAD, concave=True),
        wax(22.5, 20.5, [5, 4, 5.4, 4.4, 5.2, 3.8, 4.8], 2, 2.4, CHALK, concave=True),
        wax(19.5, 9.5, [4.2, 3.2, 4.4, 3.4, 4, 3], 2, 2.4, ASH, concave=True),
        wax(17, 27.5, [4, 3, 3.8, 2.8, 4.2, 3.2], 2, 2.4, CREAM, concave=True),
        wax(x, y, [11.5] * 18, 1.7, 4, SOOT, 0.8),
        wax(x, y, [COLUMN] * 24, 1.7, SHOULDER, SOOT),
    ]
    for i, (color, low) in enumerate(DRIPS):
        turn = 2 * math.pi * i / len(DRIPS)
        out = COLUMN + 0.4
        at = x + out * math.cos(turn), y + out * math.sin(turn)
        parts.append(wax(*at, [0.7, 0.95, 0.8] * 2, low, SHOULDER - 1.2, color, 1.7))
    parts += [
        wax(x, y, [10.6, 9.9, 10.9, 10.1] * 9, SHOULDER - 1.8, SHOULDER, ASH),
        wax(x, y, [10.6, 9.9, 10.9, 10.1] * 9, SHOULDER, SHOULDER + 2.4, ASH, 0.8),
        wax(x, y, [8.5, 7.9, 8.7, 8.1] * 9, SHOULDER + 2.4, SHOULDER + 4, "#a3a4b0", 0.55),
        wax(x + 3.4, y - 1, [3.8, 2.6, 4.4, 3] * 2, SHOULDER + 1.5, SHOULDER + 4.2, PLUM, 0.6, (-1.2, 0.2)),
        wax(x - 5, y - 5.5, [4.6, 4, 4.8, 4.2] * 3, SHOULDER - 1, SHOULDER + 3.6, PLUM, 0.6, (1.5, 1.5)),
        wax(x + 4.5, y + 5, [4, 3.4, 4.2, 3.6] * 3, SHOULDER - 0.5, SHOULDER + 3, CHALK, 0.6, (-1.3, -1.3)),
        wax(x - 3.6, y - 2.6, [3.6, 3, 3.8, 3.2] * 2, SHOULDER + 1, SHOULDER + 6.5, PLUM, 0.5, (0.9, 0.9)),
        wax(x - 1.6, y - 0.4, [3.6, 3] * 5, SHOULDER + 1.5, SHOULDER + 6, "#7d6783", 0.62, (0, 0.2)),
        wax(x - 1.6, y - 0.2, [2.1, 1.8] * 4, SHOULDER + 5, SHOULDER + 12.5, "#8a7590", 0.12, (0.2, 0.9)),
    ]
    return model(2 * PLATE, 2 * PLATE, SHOULDER + 12.5, parts)
