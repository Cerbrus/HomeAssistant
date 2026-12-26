import math

BLACK, STEEL, OAK, WHITE = "#17181b", "#1f2023", "#c4986a", "#f4f5f6"

def box(x, y, z, w, d, h, color=None, **more):
    return {"box": [w, d, h], "position": [x, y, z], **({"color": color} if color else {}), **more}

def disc(x, z, r, y0, y1, color, taper=1):
    return {"disc": r, "position": [x, 0, z], "y": [y0, y1], "color": color, "taper": taper}

def leg(x, y):
    foot = 1.1
    inner = lambda v: 9 if v < 21 else -9
    return {"cylinder": {"radius": foot, "height": 43}, "position": [x - foot, y - foot, 0], "taper": 1.5, "lean": [inner(x), inner(y)], "color": "#1d1e21"}

def shell(points, scale):
    return [[21 + (x - 21) * scale, 23 + (y - 23) * scale] for x, y in points]

SEAT = [[5, 4], [37, 4], [42, 12], [42, 36], [37, 42], [5, 42], [0, 36], [0, 12]]
CHAIR = {
    "size": {"width": 42, "depth": 42, "height": 82},
    "parts": [
        *[leg(x, y) for x in (3, 39) for y in (3, 39)],
        {"extrude": {"polygon": shell(SEAT, 0.86), "height": 5}, "position": [0, 0, 42], "taper": 1 / 0.86},
        {"box": [34, 4.2, 18], "position": [4, 5, 45], "taper": 1.2, "lean": [0, -2.5]},
        {"box": [40.8, 5, 19], "position": [0.6, 2.1, 63], "taper": 0.9, "lean": [0, -2]},
    ],
}

WIDE, DEEP = 36, 53

def shape(scale=1, back=0):
    r = WIDE / 2 * scale
    depth = DEEP * scale
    arc = [(r * math.cos(a), depth - r + r * math.sin(a)) for a in (i * math.pi / 14 for i in range(15))]
    return [[round(WIDE / 2 + x, 3), round(y, 3)] for x, y in [(r, back), *arc, (-r, back)]]

def stage(low, high, z0, z1):
    base = shape(low)
    grow = high / low
    middle = [sum(p[k] for p in base) / len(base) for k in (0, 1)]
    lean = [(middle[0] - WIDE / 2) * (grow - 1), middle[1] * (grow - 1)]
    return {"extrude": {"polygon": base, "height": z1 - z0}, "position": [0, 0, z0], "taper": grow, "lean": lean}

TOILET = {
    "size": {"width": WIDE, "depth": DEEP, "height": 43},
    "parts": [
        stage(0.6, 0.84, 7, 18),
        stage(0.84, 1, 18, 38),
        {"extrude": {"polygon": shape(), "height": 2}, "position": [0, 0, 38]},
        {"extrude": {"polygon": shape(0.98, 5), "height": 3}, "position": [0, 0, 40]},
    ],
}

WALL_TOILET = {
    "name": "toilet", "category": "bath", "size": {"w": WIDE, "h": DEEP},
    "parts": [
        {"polygon": [[round(x / WIDE * 100, 2), round(y / DEEP * 100, 2)] for x, y in shape()]},
        {"line": [0, 10, 100, 10], "role": "line"},
    ],
    "model3d": {"version": 1, "units": "cm", "size": {"width": WIDE, "depth": DEEP, "height": 43},
                "parts": [{"extrude": {"polygon": shape(), "height": 36}, "position": [0, 0, 7]}]},
}

def machine(strip, ring, r, z, knob):
    return [
        box(0, 0, 0, 61, 65, 85),
        box(1, 65, 72.5, 33, 0.8, 10.5, strip),
        box(34, 65, 72.5, 26, 0.8, 10.5, BLACK),
        disc(knob, 77.8, 4, 65.8, 68, "#8b8e92", 0.9),
        disc(30.5, z, r, 65, 68, ring, 0.96),
        disc(30.5, z, r - 4.5, 68, 68.6, BLACK),
        disc(30.5, z, r - 10, 68.6, 69.4, "#5d6872", 0.8),
        box(30.5 + r - 2.5, 65.5, z + 5, 5, 2.5, 11, ring),
    ]

WASHER = {"size": {"width": 61, "depth": 65, "height": 85},
          "parts": machine("#77716a", "#8a857e", 24, 40, 36) + [disc(51, 8, 3.5, 65, 65.6, "#dfe1e3")]}
DRYER = {"size": {"width": 61, "depth": 65, "height": 85},
         "parts": machine("#eceeef", "#ffffff", 26, 43, 36) + [box(6, 65, 4 + 2 * i, 49, 0.5, 0.8, "#b4b8bc") for i in range(4)]}

def rack():
    w, d, h, t = 145, 25, 37, 3
    posts = [0, 34, 87, w - t]
    parts = [box(x, y, 0, t, t, h, STEEL) for x in posts for y in (0, d - t)]
    parts += [box(t, y, z, w - 2 * t, t, t, STEEL) for y in (0, d - t) for z in (0, h - t)]
    parts += [box(x, t, z, t, d - 2 * t, t, STEEL) for x in posts for z in (0, h - t)]
    parts += [box(t, t, z, w - 2 * t, d - 2 * t, 1.5, OAK) for z in (1, h - 2.5)]
    parts += [box(37, 1, 3, 50, d - 1.5, h - 6, OAK), box(38.5, d - 0.5, 4.5, 47, 1, h - 9, OAK)]
    return {"size": {"width": w, "depth": d, "height": h}, "parts": parts}

def crescent():
    def arc(a, b, bulge, steps=12):
        return [[a[0] + (b[0] - a[0]) * t, a[1] - bulge * 4 * t * (1 - t)] for t in (i / steps for i in range(steps + 1))]
    outer = arc([0, 17], [60, 17], 16)
    inner = arc([5, 17], [55, 17], 12.5)
    return {"size": {"width": 60, "depth": 17, "height": 17},
            "parts": [{"extrude": {"polygon": outer + inner[::-1], "height": 1.2}, "position": [0, 0, 0], "concave": True},
                      box(24, 1, 1.2, 12, 2.5, 15.8)]}

def track():
    white = "#e8e7e3"
    parts = [box(9, 0, 13, 4, 68, 2, white)]
    for y, lean in ((3, (-3, 1)), (18.5, (2, 2)), (34, (-2, -3)), (49.5, (3, -1)), (65, (-2, -2))):
        parts += [{"cylinder": {"radius": 0.7, "height": 4}, "position": [10.3, y - 0.7, 9.5], "color": white},
                  {"cylinder": {"radius": 2.8, "height": 9}, "position": [8.2 - lean[0], y - 2.8 - lean[1], 1], "lean": list(lean), "color": white}]
    return {"size": {"width": 22, "depth": 68, "height": 16}, "parts": parts}

MODELS = {
    "sofa": {"size": {"width": 170, "depth": 72, "height": 80}, "parts": [{"box": [163.2, 69.12, 22], "position": [3.4, 1.44, 8]}, {"box": [170.0, 12.24, 50], "position": [0.0, 0.0, 30]}, {"box": [20.4, 59.76, 32], "position": [0.0, 12.24, 30]}, {"box": [20.4, 59.76, 32], "position": [149.6, 12.24, 30]}, {"box": [61.2, 56.88, 14], "position": [22.1, 12.96, 30]}, {"box": [61.2, 56.88, 14], "position": [86.7, 12.96, 30]}]},
    "hat-brown": {"size": {"width": 30, "depth": 12, "height": 30}, "parts": [{"disc": 15, "position": [15, 0, 15], "y": [0, 1.5], "color": "#4a3527", "taper": 1}, {"disc": 8.5, "position": [15, 0, 15], "y": [1.5, 11], "color": "#4a3527", "taper": 0.8}]},
    "hat-black": {"size": {"width": 30, "depth": 12, "height": 30}, "parts": [{"disc": 15, "position": [15, 0, 15], "y": [0, 1.5], "color": "#1c1d20", "taper": 1}, {"disc": 8.5, "position": [15, 0, 15], "y": [1.5, 11], "color": "#1c1d20", "taper": 0.8}]},
    "hat-tan": {"size": {"width": 30, "depth": 12, "height": 30}, "parts": [{"disc": 15, "position": [15, 0, 15], "y": [0, 1.5], "color": "#7a6242", "taper": 1}, {"disc": 8.5, "position": [15, 0, 15], "y": [1.5, 11], "color": "#7a6242", "taper": 0.8}]},
    "track-light": track(), "chair": CHAIR, "wall-toilet": TOILET, "front-washer": WASHER, "front-dryer": DRYER, "wall-rack": rack(), "tv-foot": crescent()}

def symbol(name, model, parts):
    size = model["size"]
    return {"name": name, "category": "other", "size": {"w": size["width"], "h": size["depth"]}, "parts": parts,
            "model3d": {"version": 1, "units": "cm", "size": size, "parts": [{"box": [size["width"], size["depth"], size["height"]]}]}}

BODY = {"rect": [0, 0, 100, 100]}
SYMBOLS = {
    "track-light": symbol("track light", MODELS["track-light"], [{"line": [50, 0, 50, 100]}] + [{"circle": [50, y, 4]} for y in (4, 27, 50, 73, 96)]),
    "front-washer": symbol("washing machine", WASHER, [BODY, {"circle": [50, 50, 32]}]),
    "front-dryer": symbol("dryer", DRYER, [BODY, {"circle": [50, 50, 32]}]),
    "wall-rack": symbol("wall rack", MODELS["wall-rack"], [BODY, {"line": [25, 0, 25, 100]}, {"line": [61, 0, 61, 100]}]),
    "tv-foot": symbol("TV foot", MODELS["tv-foot"], [{"polyline": [[0, 100], [15, 52], [35, 14], [50, 6], [65, 14], [85, 52], [100, 100]]}]),
}
