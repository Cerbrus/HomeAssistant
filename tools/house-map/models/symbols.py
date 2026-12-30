from .bathroom import TOILET_DEPTH, TOILET_WIDTH, toilet_shape

BUILT_IN = {"chair", "sofa", "winding"}
NAMES = {
    "ikea-besta": "BESTÅ TV bench",
    "ikea-detolf": "DETOLF",
    "ikea-helmer": "HELMER",
    "ikea-jonaxel": "JONAXEL with SAMLA boxes",
    "ikea-kallax-1x4": "KALLAX 42x147",
    "ikea-kallax-1x4-shelves": "KALLAX 42x147 with shelves",
    "ikea-lack-shelf": "LACK wall shelf",
    "ikea-lack-table": "LACK 55x55",
    "ikea-malm-bed": "MALM 160x200",
    "ikea-mikael-cabinet": "MIKAEL cabinet",
    "ikea-mikael-desk": "MIKAEL desk",
    "ikea-pax": "PAX 100x58x201",
    "ikea-pax-knobs": "PAX 100x58x201 with knobs",
    "ikea-skurup": "SKURUP",
    "ikea-styrspel": "STYRSPEL",
    "front-dryer": "dryer",
    "front-washer": "washing machine",
    "power-supply": "power supply",
    "track-light": "track light",
    "tv-foot": "TV foot",
    "wall-rack": "wall rack",
}
BODY = {"rect": [0, 0, 100, 100]}
DRUM = {"circle": [50, 50, 32]}


def upright(x):
    return {"line": [x, 0, x, 100]}


def office_desk():
    curve = [[160 * t / 2.4, 100 - 12.5 * 4 * t * (1 - t)] for t in (i / 14 for i in range(15))]
    front = [[round(x, 1), round(y, 1)] for x, y in curve[::-1]]
    return [{"polygon": [[0, 0], [100, 0], [100, 100], *front]}, upright(66.7)]


OUTLINES = {
    "ikea-malm-bed": [BODY, upright(2), {"rect": [4, 10, 19, 34]}, {"rect": [4, 56, 19, 34]}, upright(25)],
    "bookcase": [BODY, upright(36.4), upright(63.6)],
    "drip-candle": [{"circle": [50, 50, 50]}, {"circle": [40, 57, 30]}, {"circle": [35, 56, 6]}],
    "floor-heating": [{"polygon": [[0, 0], [67.5, 0], [67.5, 36], [100, 36], [100, 100], [0, 100]]}],
    "front-dryer": [BODY, DRUM],
    "front-washer": [BODY, DRUM],
    "laptop": [BODY, {"line": [0, 50, 100, 50]}],
    "office-desk": office_desk(),
    "track-light": [upright(50), *({"circle": [50, y, 4]} for y in (4, 27, 50, 73, 96))],
    "tv-foot": [{"polyline": [[0, 100], [15, 52], [35, 14], [50, 6], [65, 14], [85, 52], [100, 100]]}],
    "wall-rack": [BODY, upright(25), upright(61)],
}


def symbol(name, category, size, outline, parts):
    return {
        "name": name,
        "category": category,
        "size": {"w": size["width"], "h": size["depth"]},
        "parts": outline,
        "model3d": {"version": 1, "units": "cm", "size": size, "parts": parts},
    }


def toilet(size):
    shape = toilet_shape()
    outline = [[round(x / TOILET_WIDTH * 100, 2), round(y / TOILET_DEPTH * 100, 2)] for x, y in shape]
    bowl = {"extrude": {"polygon": shape, "height": 36}, "position": [0, 0, 7]}
    return symbol("toilet", "bath", size, [{"polygon": outline}, {"line": [0, 10, 100, 10], "role": "line"}], [bowl])


def symbols(models):
    made = {}
    for kind, model in models.items():
        size = model["size"]
        if kind in BUILT_IN:
            continue
        if kind == "wall-toilet":
            made[kind] = toilet(size)
            continue
        block = {"box": [size["width"], size["depth"], size["height"]]}
        made[kind] = symbol(NAMES.get(kind, kind), "other", size, OUTLINES.get(kind, [BODY]), [block])
    return made
