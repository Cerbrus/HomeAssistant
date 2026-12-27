from math import cos, radians, sin

from .parts import box, disc, model

WHITE, GRAY, INK, GLOW = "#f3f4f5", "#d5d8db", "#15171a", "#3d8bfd"


def round_box(w, d, h, r, z=0, color=WHITE, **more):
    shape = [[r, 0], [w - r, 0], [w, r], [w, d - r], [w - r, d], [r, d], [0, d - r], [0, r]]
    return {"extrude": {"polygon": shape, "height": h}, "position": [0, 0, z], "color": color, **more}


def rounded_square(w, d, r):
    corners = ((w - r, d - r, 0), (r, d - r, 90), (r, r, 180), (w - r, r, 270))
    return [
        [round(x + r * cos(radians(start + 18 * i)), 2), round(y + r * sin(radians(start + 18 * i)), 2)]
        for x, y, start in corners
        for i in range(6)
    ]


def round_part(x, y, z, r, h, color, taper=1):
    return {
        "cylinder": {"radius": r, "height": h},
        "position": [x - r, y - r, z],
        "color": color,
        "taper": taper,
    }


def access_point():
    return model(
        17,
        17,
        3.4,
        [
            round_part(8.5, 8.5, 0, 8.5, 1.6, WHITE),
            round_part(8.5, 8.5, 1.6, 8.5, 1.6, WHITE, 0.72),
            round_part(8.5, 8.5, 3.2, 3.6, 0.1, GLOW),
            round_part(8.5, 8.5, 3.3, 2.9, 0.1, WHITE),
        ],
    )


def wall_access_point():
    return model(
        17,
        3.4,
        17,
        [
            disc(8.5, 8.5, 8.5, 0, 1.6, WHITE),
            disc(8.5, 8.5, 8.5, 1.6, 3.2, WHITE, 0.72),
            disc(8.5, 8.5, 3.6, 3.2, 3.3, GLOW),
            disc(8.5, 8.5, 2.9, 3.3, 3.4, WHITE),
        ],
    )


def chromecast():
    w, d, h = 16, 1.6, 6
    ends = [(w - 3, -90), (3, 90)]
    ring = [
        [round(x + 3 * cos(radians(start + 18 * i)), 2), round(3 + 3 * sin(radians(start + 18 * i)), 2)]
        for x, start in ends
        for i in range(11)
    ]
    return model(w, d, h, [{"profile": ring, "y": [0, d], "color": "#f7f8f8"}])


def modem_gateway():
    vents = [box(1.5, d, z, 13, 0.1, 0.4, "#a9adb2") for d in (-0.1, 16) for z in (1, 2, 5.2, 6.2)]
    return model(
        16,
        16,
        7.6,
        [
            round_box(16, 16, 3.8, 2),
            box(0.8, 0.8, 4.2, 14.4, 14.4, 3.1, "#e9ebec"),
            box(5, 5, 7.3, 6, 6, 0.1, GLOW),
            box(5.4, 5.4, 7.4, 5.2, 5.2, 0.1, WHITE),
            box(7.2, 6.8, 7.5, 1.6, 2.4, 0.1, INK),
            *vents,
        ],
    )


def ics_2000():
    w, d, black = 12.7, 12.6, "#1d1e20"
    rounded = lambda inset, z, h, color: {
        "extrude": {"polygon": rounded_square(w - 2 * inset, d - 2 * inset, 2.4), "height": h},
        "position": [inset, inset, z],
        "color": color,
    }
    ring = lambda size, z, color: {
        "extrude": {"polygon": rounded_square(size, size, 1.1), "height": 0.08},
        "position": [(w - size) / 2, (d - size) / 2, z],
        "color": color,
    }
    parts = [rounded(0, 0, 3, black), rounded(0.2, 3, 0.2, "#3a3c40"), rounded(0.4, 3.2, 0.1, black)]
    parts += [ring(4.2, 3.3, "#7be08a"), ring(3.5, 3.38, black)]
    parts += [
        box(x, -0.05, 0.7, wide, 0.1, 1.4, color)
        for x, wide, color in (
            (3.4, 1.6, "#c9a64a"),
            (5.4, 1.4, "#0c0d0e"),
            (7.2, 0.6, "#c3c8cd"),
            (8.1, 0.6, "#c3c8cd"),
        )
    ]
    return model(w, d, 3.46, parts)


def home_base():
    return model(11, 11, 16, [round_box(11, 11, 16, 2.2), box(5.1, 11, 4, 0.8, 0.1, 1.2, GLOW)])


def thermostat():
    return model(
        10.1,
        2.2,
        15.4,
        [
            box(0, 0, 0, 10.1, 1.5, 15.4, WHITE),
            box(0.3, 1.5, 0.3, 9.5, 0.7, 14.8, INK),
            disc(5.05, 8.2, 2.7, 2.2, 2.3, "#7fc4ff"),
            disc(5.05, 8.2, 2.35, 2.3, 2.4, "#10273d"),
        ],
    )


def raspberry_pi():
    return model(
        10,
        3.2,
        7,
        [
            box(0, 0, 0, 10, 3, 7, "#1c1e21"),
            box(0, 3, 0.4, 10, 0.2, 0.3, "#3a3e43"),
            disc(4.6, 3.6, 2, 3, 3.1, "#a8adb3"),
            disc(4.6, 3.6, 1.7, 3.1, 3.2, INK),
            box(9.2, 3, 5.6, 0.5, 0.2, 0.5, "#ff4b3e"),
        ],
    )


def rack_switch():
    d, h = 18, 44
    parts = [box(0, 0, 0, 4.4, d, h, "#22252a")]
    for i in range(14):
        z = 2 + i * 2 + (i // 7)
        parts += [box(x, d, z, 1.4, 0.1, 1.5, "#08090a") for x in (0.6, 2.4)]
    parts += [box(0.9 + 1.2 * (i % 2), d, 34 + i * 0.9, 0.5, 0.1, 0.5, "#58e06a") for i in range(8)]
    return model(4.4, d, h, parts)


def desk_switch():
    ports = [box(0.7 + 1.85 * i, 10, 0.6, 1.5, 0.1, 1.3, "#c8641f") for i in range(8)]
    return model(16, 10, 2.6, [box(0, 0, 0, 16, 10, 2.6, "#1c1e21"), *ports])


def fuse_box():
    d, h, half, unit = 12, 50, 27.4, 2.1
    parts = [box(x, 0, 0, half, d, h, "#1a1c1f") for x in (0, half + 0.6)]
    parts.append(box(half, 0, 0.4, 0.6, d - 1.2, h - 0.8, "#050607"))
    white, body = "#eceeef", "#c9ced1"
    left, right = 1.1, half + 1.7
    parts += [box(x, d, z, 12 * unit, 0.5, 6.4, white) for x in (left, right) for z in (11, 27)]
    parts += [
        box(x + i * unit - 0.08, d + 0.5, z, 0.16, 0.05, 6.4, "#9aa0a5")
        for x in (left, right)
        for z in (11, 27)
        for i in range(1, 12)
    ]

    def breaker(x, z, units=1, lever="#17191c", grip=None):
        wide, held = units * unit, (grip or units) * unit
        return [
            box(x + 0.15, d + 0.5, z, wide - 0.3, 0.7, 6.4, body),
            box(x + 0.45, d + 1.2, z + 2.6, held - 0.9, 1.1, 1.5, lever),
            box(x + 0.4, d + 1.2, z + 4.9, wide - 0.8, 0.1, 0.8, "#3d6fa8"),
        ]

    for i in range(8):
        parts += breaker(left + i * unit, 27)
    for i in range(8, 12):
        parts += breaker(right + i * unit, 27)
    parts += breaker(left, 11) + breaker(right + 7 * unit, 11, 2, grip=1) + breaker(right + 9 * unit, 11, 3, "#d2362f")
    bell = left + 10 * unit
    parts += [
        box(bell + 0.1, d + 0.5, 11, 2 * unit - 0.2, 0.9, 6.4, "#f7f8f8"),
        box(bell + 0.7, d + 1.4, 15.4, 2 * unit - 1.4, 0.1, 1, "#8b9196"),
        box(bell + 0.7, d + 1.4, 12.4, 2 * unit - 1.4, 0.1, 0.5, "#5d6368"),
    ]
    levers = [(x + side, z) for x in (0, half + 0.6) for side in (1, half - 6) for z in (2.2, 41)]
    for x, z in levers:
        parts += [box(x, d, z, 5, 0.6, 3, white), box(x + 0.5, d + 0.6, z + 1.3, 4, 0.1, 0.4, "#a4aaae")]
    return model(2 * half + 0.6, d + 2.3, h, parts)


def smart_meter():
    return model(
        20,
        11,
        38,
        [
            box(1, 0, 0, 18, 10, 13, "#101214"),
            box(0, 0, 14, 20, 9, 24, "#5d646d"),
            box(4, 9, 27, 12, 0.4, 5, "#aeb9a5"),
            disc(10, 22, 1.4, 9, 9.5, "#e9d24a"),
            box(2, 9, 34, 9, 0.3, 2.4, "#e8eaec"),
        ],
    )


def gas_meter():
    pipe, brass = "#8a7160", "#e8c62f"
    parts = [
        round_box(28, 17, 14, 4, 0, GRAY),
        round_box(28, 17, 6, 4, 14, "#e2e4e6", taper=0.8),
        box(14, 17, 5, 11, 1.2, 7, WHITE),
        box(17, 18.2, 7.4, 6, 0.1, 2.6, "#8f9a88"),
    ]
    for x in (5.5, 22.5):
        parts += [round_part(x, 8.5, 18, 2.6, 4, brass), round_part(x, 8.5, 22, 1.5, 14, pipe)]
    return model(28, 18.4, 36, parts)


def inverter():
    w, d, h = 33, 18, 57
    side = [[0, 0], [d - 4, 0], [d, 9], [d, h - 5], [d - 3, h], [0, h]]
    layers = [
        {
            "profile": [[2, 0], [w - 2, 0], [w, 4], [w, h - 4], [w - 2, h], [2, h], [0, h - 4], [0, 4]],
            "y": [0, side[1][0]],
        },
        {"profile": [[1, 5], [w - 1, 5], [w - 1, h - 3], [1, h - 3]], "y": [d - 4, d]},
    ]
    parts = [{**layer, "color": WHITE} for layer in layers]
    parts += [
        box(5, d, 10, 21, 0.4, 9, INK),
        box(18, d + 0.4, 10, 8, 0.1, 9, "#e4683a"),
        box(7, d + 0.4, 12, 8, 0.1, 5, "#39424c"),
        disc(9, 43, 1.3, d, d + 0.2, "#e4683a"),
    ]
    parts += [round_part(x, 8, -7, 1.6, 7, "#3a3e43") for x in (9, 15, 23)]
    return model(w, d + 0.5, h, parts)


def boiler_cabinet():
    w, d, h, wall, pipe = 63, 68, 225, "#e4e6e8", "#a9adb2"
    parts = [
        box(0, 0, 0, w, 62, 8, wall),
        box(0, 0, 8, 1.8, 66, h - 8, wall),
        box(w - 1.8, 0, 8, 1.8, 66, h - 8, wall),
        box(1.8, 0, 8, w - 3.6, 0.8, h - 8, wall),
        box(0, 0, h - 1.8, w, 66, 1.8, wall),
        box(1.8, 0.8, 90, w - 3.6, 62, 1.8, wall),
        round_part(32, 26, 10, 22, 66, "#dfe2e5"),
        round_part(32, 26, 76, 22, 6, "#eceef0", 0.8),
        box(28, 47.6, 55, 7, 0.8, 9, WHITE),
        disc(31.5, 60.5, 2.2, 48.4, 48.6, "#c9332c"),
        round_part(41, 22, 96, 14, 7, "#c2402b", 1.12),
        round_part(41, 22, 103, 15.7, 14, "#c2402b"),
        round_part(41, 22, 117, 15.7, 7, "#c2402b", 0.7),
        round_part(41, 22, 124, 1.6, 12, pipe),
        box(8, 0.8, 138, 42, 33, 68, "#eef0f1"),
        box(8, 33.8, 139, 42, 0.8, 11, "#c5cacf"),
        box(15, 34.6, 141.5, 28, 0.3, 6, INK),
        round_part(29, 18, 206, 6, 16, WHITE),
    ]
    parts += [round_part(x, 14, 92, 1.1, 46, colour) for x, colour in ((12, pipe), (17, "#d8b23c"), (22, "#b06a3c"))]
    parts += [box(0.4, 66, z, w - 0.8, 1.2, tall, "#cfe6f2", alpha=0.18) for z, tall in ((9, 88), (100.5, 124.5))]
    parts += [box(0.4, 66.1, z, w - 0.8, 1, 1.4, wall) for z in (9, 95.6, 100.5, 223.6)]
    parts += [box(x, 66.1, 10.4, 1.4, 1, 213, wall) for x in (0.4, w - 1.8)]
    return model(w, d, h, parts)


def ender_printer():
    w, d, h, frame, red = 44, 40, 74, "#17191c", "#d0342c"
    parts = [
        box(4, 14, 0, 4, 16, 6, frame),
        box(35, 14, 0, 4, 16, 6, frame),
        box(4, 18, 2, 35, 8, 5, frame),
        box(19, 1, 5, 4, 36, 3, frame),
        box(9.5, 7, 10, 24, 24, 0.9, "#26292d"),
        box(10, 7.5, 8.4, 23, 23, 1.6, "#3a3e43"),
        box(4, 16, 6, 4, 4, 38, frame),
        box(35, 16, 6, 4, 4, 38, frame),
        box(3, 16, 44, 37, 4, 2.4, frame),
        box(2, 20, 21, 39, 2, 3, "#22252a"),
        box(7, 20, 18, 7, 5, 8, "#22252a"),
        box(8, 25, 18.6, 5, 0.6, 4, red),
        box(4.4, 30, 1, 0.5, 0.2, 4, red),
        box(12, 16, 46.4, 3, 3, 15, frame),
        disc(13.5, 62, 11, 16.5, 17, "#1e2024"),
        disc(13.5, 62, 8, 17, 21.5, "#4a4e55"),
        disc(13.5, 62, 11, 21.5, 22, "#1e2024"),
        disc(13.5, 62, 2.6, 22, 22.6, GRAY),
        box(33, 29, 0, 10, 10, 6, "#202327"),
        box(34, 39, 1.4, 5, 0.2, 3.6, "#2d6fb5"),
        disc(41, 3, 1.1, 39, 40, "#50555c"),
        box(24, 31, 0, 8, 8, 3, red),
    ]
    return model(w, d, h, parts)


def light_tube():
    return model(60, 4, 4, [box(0, 0, 2.6, 60, 4, 1.4, "#d9dcdf"), box(1, 0.8, 0, 58, 2.4, 2.6, "#fbfdff", glow=True)])


def wall_disc():
    return model(28, 5, 28, [disc(14, 14, 14, 0, 4, "#f4f3ee"), disc(14, 14, 12, 4, 5, "#fbfaf6")])


def loft_ladder():
    w, d, h, pine = 64, 117, 20, "#d3ab74"
    parts = [box(0, 0, 0, w, d, 3, "#ece6d6")]
    for level, (low, high) in enumerate(((3, 112), (6, 104), (6, 98))):
        z = 3.4 + 5 * level
        parts += [box(x, low, z, 2.6, high - low, 4.4, pine) for x in (11, 50.4)]
        parts += [box(13.6, low + 8 + 25 * i, z + 0.8, 36.8, 7.5, 2, "#c79a5f") for i in range(4)]
    parts += [
        box(54.6, 24, 6, 1.6, 66, 1.6, "#c5302b"),
        box(54.6, 24, 3, 1.6, 1.6, 3, "#c5302b"),
        box(54.6, 88.4, 3, 1.6, 1.6, 3, "#c5302b"),
    ]
    parts += [box(x, 6, 3, 1, 84, 1, "#a9adb2") for x in (6, 58.4)]
    return model(w, d, h, parts)
