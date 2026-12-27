import math

from .parts import box, model

RISE = 245 / 12
PLATE, SHADED, TILE, GROUT = "#a3a6a9", "#4a4e53", "#f2f1ec", "#a9aaa8"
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
    parts = [box(0, 97.5, 0, 100, 1.5, 108, SHADED)]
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
        if not foot: continue
        x, y = rim[step + 1]
        long = math.hypot(x - pole[0], y - pole[1])
        behind = [x + 0.5 * (y - pole[1]) / long, y - 0.5 * (x - pole[0]) / long]
        parts += [
            {"extrude": {"polygon": polygon, "height": 1.5}, "position": [0, 0, foot - 1.5], "color": PLATE, "back": True},
            {"extrude": {"polygon": [pole, rim[step + 1], behind], "height": 18}, "position": [0, 0, foot - 1.5], "color": SHADED},
        ]
    return model(100, 198, 216, parts)


def cellar():
    w, d, floor, tiled = 99, 100, 72, 120
    wide, tall, joint = 33, 25, 0.6
    parts = [box(0, 0, 0, w, d, 0.6, "#7d7c79", texture="tiles", row=70)]
    walls = [
        (w, tiled, lambda u, z, long, high, out: box(u, out, z, long, 0.4, high)),
        (d, tiled, lambda u, z, long, high, out: box(w - 0.4 - out, u, z, 0.4, long, high)),
        (w, floor - 0.4, lambda u, z, long, high, out: box(u, d - 0.4 - out, z, long, 0.4, high)),
        (d, floor - 0.4, lambda u, z, long, high, out: box(out, u, z, 0.4, long, high)),
    ]
    for length, top, place in walls:
        parts.append({**place(0, 0.6, length, top - 0.6, 0), "color": GROUT, "plain": True})
        for column in range(math.ceil(length / wide)):
            for row in range(math.ceil(tiled / tall)):
                low, high = max(0.6, tiled - (row + 1) * tall), min(top, tiled - row * tall)
                if high - joint <= low: continue
                left, right = max(0.8, column * wide), min(length - 0.8, (column + 1) * wide - joint)
                parts.append({**place(left, low, right - left, high - joint - low, 0.4), "color": TILE})
    return model(w, d, tiled, [*parts, box(0.8, 12, 0.6, 22, 76, 36, "#6d7175")])
