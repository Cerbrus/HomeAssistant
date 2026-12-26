from .parts import model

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
