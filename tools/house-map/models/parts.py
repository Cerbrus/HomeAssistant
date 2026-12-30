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
