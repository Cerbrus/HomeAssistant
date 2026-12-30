import math

BLACK, STEEL = "#17181b", "#1f2023"
CHAIR_GRAY = "#5a5b5c"
OAK, OAK_SHELF = "#c79f6b", "#c4986a"
BIRCH, OFF_WHITE = "#d9c79c", "#eceef0"
BEECH, STAIR_WOOD, VANITY = "#cf9a5c", "#a68c6a", "#b9803f"
WOODS = {
    BIRCH: "birch",
    **dict.fromkeys((OAK, OAK_SHELF, BEECH, STAIR_WOOD, VANITY, "#b98a55", "#c79a5f", "#d3ab74"), "wood"),
}


def box(x, y, z, w, d, h, color=None, **more):
    return {"box": [w, d, h], "position": [x, y, z], **({"color": color} if color else {}), **more}


def soft(x, y, z, w, d, h, rounding, color=None, **more):
    return {
        "soft": [w, d, h],
        "round": rounding,
        "position": [x, y, z],
        "texture": "fabric",
        **({"color": color} if color else {}),
        **more,
    }


def disc(x, z, r, y0, y1, color, taper=1):
    return {"disc": r, "position": [x, 0, z], "y": [y0, y1], "color": color, "taper": taper}


def can(x, y, z, r, h, color, taper=1, **more):
    shape = {"cylinder": {"radius": r, "height": h}, "position": [round(x - r, 2), round(y - r, 2), z], "color": color}
    return {**shape, **({"taper": taper} if taper != 1 else {}), **more}


def rounded(x, y, w, d, r, steps=4):
    centres = ((x + w - r, y + r, -90), (x + w - r, y + d - r, 0), (x + r, y + d - r, 90), (x + r, y + r, 180))
    angles = [(cx, cy, math.radians(turn + 90 * i / steps)) for cx, cy, turn in centres for i in range(steps + 1)]
    return [[round(cx + r * math.cos(a), 2), round(cy + r * math.sin(a), 2)] for cx, cy, a in angles]


def frame(x, z, w, h, r, thick, y0, y1, color):
    outer = rounded(x, z, w, h, r)
    inner = rounded(x + thick, z + thick, w - 2 * thick, h - 2 * thick, r - thick)
    half = len(outer) // 2
    halves = [range(half), range(half, len(outer))]
    shift = lambda ring, picks: [ring[i] for i in picks]
    parts = []
    for picks, after in zip(halves, reversed(halves)):
        band = [*picks, after[0]]
        parts.append(
            {
                "profile": [*shift(outer, band), *reversed(shift(inner, band))],
                "y": [y0, y1],
                "color": color,
                "concave": True,
            }
        )
    return parts


def ring(middle, outer, inner, z, height, color, steps=12):
    turn = lambda r, i: [
        round(middle + r * math.cos(math.pi * i / steps), 2),
        round(middle + r * math.sin(math.pi * i / steps), 2),
    ]
    return [
        {
            "extrude": {
                "polygon": [turn(outer, i) for i in range(first, first + steps + 1)]
                + [turn(inner, i) for i in range(first + steps, first - 1, -1)],
                "height": height,
            },
            "position": [0, 0, z],
            "color": color,
            "concave": True,
        }
        for first in (0, steps)
    ]


def panel(x, z, w, h, y, color):
    return {
        "profile": [
            [round(x, 2), round(z, 2)],
            [round(x + w, 2), round(z, 2)],
            [round(x + w, 2), round(z + h, 2)],
            [round(x, 2), round(z + h, 2)],
        ],
        "y": [y - 0.1, y],
        "color": color,
        "plain": True,
    }


def points(text):
    return [tuple(int(value) for value in point.split(",")) for point in text.split()]


def model(width, depth, height, parts):
    return {"size": {"width": width, "depth": depth, "height": height}, "parts": parts}


def outline(level, turn):
    _, x, y, side, front, back = level
    u, v = math.sin(math.radians(turn)), math.cos(math.radians(turn))
    curve = lambda value: math.copysign(abs(value) ** 0.88, value)
    return x + side * curve(u), y + (front if v > 0 else back) * curve(v)


def between(levels, z):
    for low, high in zip(levels, levels[1:]):
        if low[0] <= z <= high[0]:
            share = (z - low[0]) / (high[0] - low[0])
            return tuple(a + (b - a) * share for a, b in zip(low, high))
    return levels[0] if z < levels[0][0] else levels[-1]


def loft(levels, paint, step=2, sector=20):
    parts, turns = [], range(-180, 180, sector)
    low, high = levels[0][0], levels[-1][0]
    count = max(1, round((high - low) / step))
    heights = [low + (high - low) * i / count for i in range(count + 1)]
    for z0, z1 in zip(heights, heights[1:]):
        bottom, top = between(levels, z0), between(levels, z1)
        level = between(levels, (z0 + z1) / 2)
        colors = [paint(turn + sector / 2, (z0 + z1) / 2, *outline(level, turn + sector / 2)) for turn in turns]
        runs = []
        for turn, color in zip(turns, colors):
            if runs and runs[-1][2] == color and turn + sector - runs[-1][0] <= 140:
                runs[-1][1] = turn + sector
            else:
                runs.append([turn, turn + sector, color])
        whole = len(set(colors)) == 1
        for start, end, color in runs[:1] if whole else runs:
            arc = [outline(bottom, turn) for turn in (turns if whole else range(start, end + 1, sector))]
            shape = arc if whole else [bottom[1:3], *arc]
            middle = [sum(point[k] for point in shape) / len(shape) for k in (0, 1)]
            shrink = (top[3] + top[4] + top[5]) / (bottom[3] + bottom[4] + bottom[5])
            lean = [top[k + 1] - shrink * bottom[k + 1] - (1 - shrink) * middle[k] for k in (0, 1)]
            parts.append(
                {
                    "extrude": {"polygon": [[round(x, 2), round(y, 2)] for x, y in shape], "height": round(z1 - z0, 2)},
                    "position": [0, 0, round(z0, 2)],
                    "color": color,
                    "taper": round(shrink, 4),
                    "lean": [round(value, 3) for value in lean],
                }
            )
    return parts


GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "C": "01111 10000 10000 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "111 010 010 010 010 010 111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 11001 10101 10011 10011 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 01010 01010 00100",
}


def lettering(levels, word, x, z, size, color, upward=False, proud=0.15, grow=0, behind=False):
    parts, along = [], 0
    for letter in word:
        rows = GLYPHS[letter].split()
        for row, cells in enumerate(rows):
            column = 0
            while column < len(cells):
                if cells[column] == "0":
                    column += 1
                    continue
                end = column
                while end < len(cells) and cells[end] == "1":
                    end += 1
                a, b, up = (along + column) * size, (along + end) * size, (len(rows) - 1 - row) * size
                left, low, wide, tall = (x + 6 * size - up, z + a, size, b - a) if upward else (x + a, z + up, b - a, size)
                level = between(levels, low + tall / 2)
                offset = min(0.98, abs(left + wide / 2 - level[1]) / level[3])
                reach = (level[5] if behind else level[4]) * (1 - offset**2.2) ** 0.45
                near = level[2] - reach - proud if behind else level[2] + reach - 1.5
                left = 2 * level[1] - left - wide if behind else left
                parts.append(box(*(round(value, 2) for value in (left - grow, near, low - grow, wide + 2 * grow, 1.5 + proud, tall + 2 * grow)), color))
                column = end
        along += len(rows[0]) + 1
    return parts
