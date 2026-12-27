import math

from .parts import box, model

RISE = 245 / 12
ABOVE, BELOW, THICK = 6, 22, 3


def stringer(length, nosings):
    line = [(at, step * RISE) for at, step in nosings]
    top = [[at, round(z + ABOVE, 2)] for at, z in line]
    bottom = [[at, round(max(0, z - BELOW), 2)] for at, z in line]
    board = {"profile": top + bottom[::-1], "y": [0, THICK], "concave": True}
    return model(length, THICK, max(z for _, z in top), [board])


def stringer_street():
    return stringer(100, [(0, 1), (26.5, 2), (57.2, 3), (100, 4)])


def stringer_side():
    return stringer(198, [(0, 10), (41.3, 9), (72.2, 8), (99, 7), (125.8, 6), (156.7, 5), (198, 4)])


def stringer_garden():
    return stringer(100, [(0, 12.7), (26.5, 12), (57.2, 11), (100, 10)])


def parapet_trim():
    outline = [[0, 0], [13, 0], [13, 118.5], [2, 118.5], [2, 72.5], [0, 72.5]]
    return model(13, 118.5, 4, [{"extrude": {"polygon": outline, "height": 4}, "position": [0, 0, 0], "concave": True}])


def winding():
    pole = [0, 99]
    rim = [
        [0, 198],
        [26.5, 198],
        [57.2, 198],
        [99, 198],
        [100, 156.7],
        [100, 125.8],
        [100, 99],
        [100, 72.2],
        [100, 41.3],
        [99, 0],
        [57.2, 0],
        [26.5, 0],
        [0, 0],
    ]
    corners = {3: [[100, 198]], 8: [[100, 0]]}
    parts = [box(0, 97.5, 0, 100, 1.5, 108, "#4b4f55")]
    for step, front in enumerate(rim[:-1]):
        polygon = [pole, front, *corners.get(step, []), rim[step + 1]]
        foot = 18 * step - 4 if step > 5 else 0
        parts.append(
            {
                "extrude": {"polygon": polygon, "height": 18 * (step + 1) - foot},
                "position": [0, 0, foot],
                "grain": round(math.degrees(math.atan2(front[1] - pole[1], front[0] - pole[0])), 1),
            }
        )
        if foot: parts.append({"extrude": {"polygon": polygon, "height": 1.5}, "position": [0, 0, foot - 1.5], "color": "#4b4f55"})
    return model(100, 198, 216, parts)
