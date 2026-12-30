from .parts import BEECH, BIRCH, CHAIR_GRAY, OAK, box, disc, model, panel, ring, rounded


def office_desk():
    w, d, seam = 240, 80, 160
    front = [[seam * t, d - 10 * 4 * t * (1 - t)] for t in (i / 14 for i in range(15))]
    metal = "#8f959b"
    parts = [
        {
            "extrude": {"polygon": [[0, 0], [seam, 0]] + front[::-1], "height": 3},
            "position": [0, 0, 71],
            "color": BEECH,
            "concave": True,
        },
        box(seam + 0.3, 0, 71, w - seam - 0.3, d, 3, BEECH, grain=0),
    ]
    for x in (5, w - 10):
        parts += [box(x, 34, 5.5, 5, 8, 65.5, metal), box(x, 6, 2, 5, d - 18, 3.5, metal)]
    parts += [box(10, 36, 62, w - 20, 4, 5, metal)]
    return model(w, d, 74, parts)


def mikael_desk():
    w, d = 140, 75
    parts = [
        box(0, 0, 70, w, d, 4, BIRCH),
        box(0, 0, 0, 4, d, 70, BIRCH),
        box(w - 4, 0, 0, 4, d, 70, BIRCH),
        box(4, 2, 40, w - 8, 2, 30, BIRCH),
    ]
    parts += [box(18, 20, 74, 94, 53, 0.4, "#2e7d68")]
    parts += (
        drawer_cabinet(33, 74, True)
        + drawer_cabinet(86, 74, True)
        + drawer_cabinet(33, 111, False)
        + box_rack(0.5, 74)
        + box_rack(0.5, 103)
    )
    return model(w, d, 148, parts)


def grid(columns, rows, step, part):
    return {"repeat": rows, "step": [0, 0, step[1]], "part": {"repeat": columns, "step": [step[0], 0, 0], "part": part}}


def drawer_cabinet(x, z, mixed):
    w, h, d, cell = 52, 37, 15.4, (6.35, 4.475)
    parts = [box(x, 1, z, w, d, h, "#2b3f86")]

    def drawers(columns, rows, wide, tall, low):
        left, bottom, step = x + 0.6, z + 0.6 + low * cell[1], (wide * cell[0], tall * cell[1])
        broad, high = step[0] - 0.5, step[1] - 0.5
        pull = min(2, broad * 0.45) if wide < 4 else 4
        return [
            grid(columns, rows, step, part)
            for part in (
                box(left + 0.25, d + 1, bottom + 0.25, broad, 0.5, high, "#9aa5b4"),
                panel(left + step[0] / 2 - pull / 2, bottom + 0.4, pull, 0.9, d + 1.6, "#1d2025"),
                panel(left + step[0] / 2 - pull * 0.6, bottom + high * 0.62, pull * 1.2, 0.9, d + 1.6, "#eef0f2"),
            )
        ]

    if not mixed:
        return parts + drawers(8, 8, 1, 1, 0)
    return parts + drawers(8, 4, 1, 1, 4) + drawers(4, 1, 2, 2, 2) + drawers(2, 1, 4, 2, 0)


def box_rack(x, z):
    w, d, h, black, clear = 32, 25, 29, "#1c1d20", "#e4e9ec"
    parts = [
        box(x, 2, z, w, d, 1.2, black),
        box(x, 2, z + h - 1.4, w, d, 1.4, black),
        box(x + 1, 2, z + 1.2, w - 2, 0.8, h - 2.6, black),
    ]
    parts += [box(a, b, z + 1.2, 1.4, 4, h - 2.6, black) for a in (x, x + w - 1.4) for b in (2, 2 + d - 4)]
    level = lambda part: {"repeat": 4, "step": [0, 0, 6.6], "part": part}
    parts += [level(box(a, 6, z + 1.2, 1.4, d - 8, 1.2, black)) for a in (x, x + w - 1.4)]
    parts += [
        level(part)
        for part in (
            box(x + 2.2, 4, z + 1.9, w - 4.4, d - 3, 3.4, "#b9582f"),
            box(x + 1.8, 3.6, z + 1.6, w - 3.6, d - 2, 5, clear, alpha=0.3),
            box(x + 1.8, 3.6, z + 6.6, w - 3.6, d - 2, 0.5, clear, alpha=0.45),
            box(x + 7, d + 1.8, z + 3, 1.4, 2.2, 1.2, clear),
            box(x + w - 8.4, d + 1.8, z + 3, 1.4, 2.2, 1.2, clear),
            box(x + 7, d + 4, z + 3, w - 14, 1, 1.2, clear),
            box(x + 3, d + 1.8, z + 4.4, 2, 0.6, 2, clear),
            box(x + w - 5, d + 1.8, z + 4.4, 2, 0.6, 2, clear),
        )
    ]
    return parts


def monitor():
    foot, black, w = "#c2c6ca", "#15171a", 53
    parts = [
        box(16, 1, 0, 21, 20, 1.2, foot),
        box(24, 3, 1.2, 5, 2.5, 34, foot),
        box(21.5, 5.5, 24, 10, 3.5, 10, "#26292d"),
    ]
    parts += [
        box(0.3, 9, 13, w - 0.6, 2.5, 32, "#1b1d20"),
        box(0, 11.5, 13, w, 0.6, 32, black),
        box(0.8, 12.1, 15, w - 1.6, 0.3, 29.4, "#27395c"),
        box(0, 12.1, 13, w, 0.2, 1.7, "#a4a9ae"),
    ]
    return model(w, 22, 45, parts)


def laptop():
    black, w, slope = "#17181b", 31.2, 0.3

    def slab(x, z, wide, tall, near, thick, color):
        return box(
            x, round(17 - slope * z + near, 2), z, wide, thick, tall, color, lean=[0, round(-slope * tall, 2)], taper=1
        )

    parts = [
        slab(0, 0.3, w, 20.6, -1.2, 1.2, black),
        slab(0.4, 20.9, w - 0.8, 1.2, -1.6, 1.2, "#0e0f11"),
        slab(0, 22.1, w, 20.4, -0.8, 0.8, black),
    ]
    for z in (1.4, 22.8):
        parts += [
            slab(0.6, z, w - 1.2, 18.8, 0, 0.12, "#2a3550"),
            slab(0.6, z, w - 1.2, 1, 0.12, 0.1, "#1d2638"),
            slab(0.6, z + 1, 4.4, 17.8, 0.12, 0.1, "#1a2233"),
            slab(6, z + 2.4, 22.5, 14, 0.12, 0.1, "#8d9bb4"),
        ]
    parts += [box(9, 2, 0, 13, 0.8, 17, "#2b2d31", lean=[0, 8.6], taper=1)]
    return model(w, 22, 42.5, parts)


def pc_tower():
    clips = [box(x, 44.9, 27 + 4 * i, 1.6, 0.4, 3, "#4aa3c7") for x in (0.8, 18.6) for i in range(4)]
    return model(21, 45.3, 46, [box(0, 0, 0, 21, 44.9, 46), *clips])


def mesh_bin():
    edge, mesh = CHAIR_GRAY, {"color": "#66686a", "alpha": 0.5, "lining": True}
    return model(
        25,
        25,
        30,
        [
            {"cylinder": {"radius": 10, "height": 0.6}, "position": [2.5, 2.5, 0], "color": edge},
            {
                "cylinder": {"radius": 10, "height": 6},
                "position": [2.5, 2.5, 0],
                "color": edge,
                "taper": 1.04,
                "lining": True,
            },
            {"cylinder": {"radius": 10.4, "height": 22.4}, "position": [2.1, 2.1, 6], "taper": 1.12, **mesh},
            *ring(12.5, 12.5, 11, 28.2, 1.8, edge),
        ],
    )


def plastic_bin():
    milky = "#dfe1de"
    return model(
        25,
        25,
        28,
        [
            {"cylinder": {"radius": 8.1, "height": 0.8}, "position": [4.4, 4.4, 0], "color": milky},
            {
                "cylinder": {"radius": 8.2, "height": 27.4},
                "position": [4.3, 4.3, 0],
                "color": milky,
                "taper": 1.44,
                "texture": "frosted",
                "lining": True,
            },
            *ring(12.5, 12.5, 11.5, 27, 1, "#eceeeb"),
        ],
    )


def keyboard():
    dark, key = "#33373c", "#1f2226"
    parts = [box(0, 0, 0, 31, 21, 0.6, dark), box(1, 1, 0.6, 29, 0.9, 0.2, key)]
    parts += [box(1 + 2.42 * i, 2.4 + 2.05 * j, 0.6, 2.1, 1.75, 0.25, key) for i in range(12) for j in range(4)]
    parts += [
        box(1, 10.6, 0.6, 6.7, 1.75, 0.25, key),
        box(8.3, 10.6, 0.6, 12, 1.75, 0.25, key),
        box(20.6, 10.6, 0.6, 9.2, 1.75, 0.25, key),
        box(9, 13.2, 0.6, 13, 7, 0.1, "#2a2d32"),
    ]
    return model(31, 21, 0.85, parts)


def skurup():
    black = "#1a1b1e"
    tube = lambda x, y, z, r, h, taper=1, lean=(0, 0), color=black: {
        "cylinder": {"radius": r, "height": h},
        "position": [x - r, y - r, z],
        "color": color,
        "taper": taper,
        "lean": list(lean),
    }
    parts = [
        tube(8, 14, 0, 3.6, 3.4),
        tube(8, 14, 3.4, 1.1, 2),
        box(5.6, 12.9, 5, 4.8, 2.2, 2.2, black),
        tube(8, 14, 6.5, 0.9, 33, lean=(-2, -2)),
        tube(6, 12, 37, 1.2, 3.2),
        box(3.6, 10.8, 39.4, 4.8, 2.4, 2.4, black),
    ]
    parts += [
        box(4.6, 11, 41, 2.6, 2, 23, black, lean=[29, 8], taper=1),
        box(33, 18.4, 63, 4.4, 3.4, 3, black),
        box(35.6, 19.4, 64, 2.2, 2.2, 2, black, lean=[4, 2.4], taper=1),
    ]
    parts += [
        tube(47, 27.5, 52, 8.6, 12, 0.95, (-2, -2.5)),
        tube(45, 25, 64, 8.17, 4.5, 0.84, (-0.6, -0.8)),
        tube(44.4, 24.2, 68.5, 6.86, 2.6, 0.55, (-0.3, -0.4)),
        tube(47, 27.5, 51.8, 7.9, 0.3, color="#f1ede0"),
    ]
    return model(60, 40, 71.1, parts)


def printer():
    body, lid, cover, glass = "#26282c", "#1b1d20", "#303339", "#5d6b78"
    parts = [
        box(0, 0, 0, 40, 30, 11.5, body),
        box(0.6, 0.6, 11.5, 38.8, 28.8, 1.4, lid, taper=0.97),
        box(2, 1.5, 12.9, 36, 25.5, 0.7, "#202226", taper=0.96),
        box(8, 1, 13, 24, 3, 0.9, "#2c2f34"),
    ]
    parts += [
        box(1.5, 30, 3.4, 37, 3.4, 7.6, cover, lean=[0, -2.6], taper=1),
        box(2, 30, 0.4, 36, 0.6, 2.6, "#0f1012"),
        box(8, 30, 0.8, 24, 11, 0.8, "#17181b"),
        box(13, 41, 0.8, 14, 3, 1.6, "#17181b"),
    ]
    front = lambda x, z, wide, tall, color: box(
        x,
        round(33.42 - 0.342 * (z - 3.4), 2),
        z,
        wide,
        0.2,
        tall,
        color,
        lean=[0, round(-0.342 * tall, 2)],
        taper=1,
        plain=False,
    )
    parts += (
        [front(15.5, 5.2, 7, 4.2, glass), front(3.6, 6.6, 6.4, 1.2, "#d9dcdf")]
        + [front(24.5 + 2.1 * i, 5.4 + 1.6 * j, 1.1, 0.8, "#a7adb4") for i in range(3) for j in range(2)]
        + [front(33, 6.6, 1.2, 1.2, "#d08a4a"), front(12, 6.6, 0.9, 0.9, "#7bbf6a")]
    )
    return model(40, 44, 13.9, parts)


def sewing_machine():
    cream, navy = "#ebe7da", "#262b45"
    parts = [
        box(0, 3, 6, 14, 15, 2.5, cream),
        box(1.5, 4, 0, 1.2, 1.2, 6, cream),
        box(1.5, 15.5, 0, 1.2, 1.2, 6, cream),
        box(12, 1, 0, 38, 17, 8.5, cream),
    ]
    parts += [
        box(37, 1, 8.5, 13, 16, 13, cream),
        box(12, 1, 21.5, 38.5, 16, 8.5, cream),
        box(12, 3, 16, 9, 12, 5.5, cream),
    ]
    parts += [
        box(12.3, 17, 23.6, 38, 0.4, 4.6, "#1c2023"),
        box(12.3, 17, 21.8, 38, 0.4, 1.6, navy),
        box(38, 17, 9.5, 11, 0.4, 11.4, navy),
        box(39.5, 17.4, 17.2, 6, 0.2, 2.6, "#93a08f"),
    ]
    parts += [box(38.8 + 1.65 * i, 17.4, 10.2 + 1.5 * j, 1.25, 0.2, 1.1, "#a9aec6") for i in range(6) for j in range(4)]
    parts += [
        box(16, 9, 8.6, 0.8, 0.8, 7.6, "#aab0b6"),
        box(13.5, 6, 8.5, 9, 9, 0.2, "#aab0b6"),
        box(12, 18, 0.8, 37, 0.2, 0.9, "#6b3345"),
        box(50.5, 5, 23, 1.6, 7, 5.5, cream),
        box(18, 6, 30, 1, 1, 1.5, "#aab0b6"),
    ]
    return model(52, 20, 31, parts)


def power_supply():
    w, d, h, face = 19.5, 17.8, 14, 15.8
    shell, frame, glass, red = "#1c1d20", "#33363a", "#06070a", "#e8402c"
    plate = lambda z, tall: {
        "extrude": {"polygon": rounded(0, 0, w, 16, 1.2), "height": tall},
        "position": [0, 0, z],
        "color": OAK,
        "texture": "wood",
    }
    parts = [plate(0, 0.8), plate(h - 1.2, 1.2)]
    parts += [{"extrude": {"polygon": rounded(0.3, 0.2, w - 0.6, face - 0.2, 1), "height": h - 2}, "position": [0, 0, 0.8], "color": shell}]
    parts += [box(1, face, 8.6, 8.2, 0.4, 3.8, frame), box(1.6, face + 0.4, 9.1, 7, 0.1, 2.8, glass)]
    parts += [disc(7.3, 10.9, 0.75, face + 0.4, face + 1.6, "#c9ccd0"), disc(7.6, 9.6, 0.4, face + 0.4, face + 0.6, "#d8ab2a")]
    parts += [disc(16.3, 10.3, 1.7, face, face + 0.4, "#0d0e10"), disc(16.3, 10.3, 1.25, face + 0.4, face + 0.5, frame)]
    parts += [box(15.6, face + 0.5, z, 1.4, 0.1, 0.45, "#d5d8db") for z in (9.75, 10.4)]
    sockets = ((9.9, 11.3), (1.9, 4.5), (7.7, 4.5), (13.4, 4.5))
    for x, z in sockets:
        parts += [disc(x, z, 0.6, face, face + 2, red), disc(x, z, 0.28, face + 2, face + 2.05, "#3a0f0a")]
        parts += [disc(x + 1.65, z, 0.6, face, face + 2, "#0c0d0f"), disc(x + 0.85, z - 1.5, 0.55, face, face + 1.1, "#0c0d0f")]
        parts += [box(x + 2.6, face, z - 2.4, 1.3, 0.4, 2, "#0c0d0f"), box(x + 2.85, face + 0.4, z - 2.1, 0.8, 0.25, 1.4, "#3d4146")]
    for x in (1.2, 7, 12.8):
        parts += [box(x, face, 5.8, 4.8, 0.4, 2.3, "#0d0e10"), box(x + 0.5, face + 0.4, 6.2, 3.3, 0.1, 1.5, "#3a1012")]
        parts += [box(x + 4, face + 0.4, z, 0.35, 0.1, 0.45, "#dfe2e5") for z in (6.3, 7.1)]
    return model(w, d, h, parts)
