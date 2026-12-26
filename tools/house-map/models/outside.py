from .parts import box, disc, model


def wall_lantern():
    w, d, h, black = 16, 11, 33, "#17181b"
    parts = [
        box(0, 0, 0, w, 0.8, h, black),
        box(0, 0.8, 0, w, d - 0.8, 7, black),
        box(0, 0.8, h - 1.5, w, d - 0.8, 1.5, black),
        disc(w / 2, 3, 1.1, d, d + 0.6, "#8d9195"),
        {"cylinder": {"radius": 1.7, "height": 5.5}, "position": [w / 2 - 1.7, 3.6, 7], "color": black},
        {"cylinder": {"radius": 2.2, "height": 3}, "position": [w / 2 - 2.2, 3.1, 12.5], "taper": 1.4},
        {"cylinder": {"radius": 3.1, "height": 4.5}, "position": [w / 2 - 3.1, 2.2, 15.5], "taper": 0.7},
    ]
    parts += [box(x, d - 1.2, 7, 1.2, 1.2, h - 8.5, black) for x in (0, w - 1.2)]
    parts += [
        box(1.2, d - 0.7, 7, w - 2.4, 0.4, h - 8.5, alpha=0.25),
        box(0.3, 0.8, 7, 0.4, d - 2, h - 8.5, alpha=0.25),
        box(w - 0.7, 0.8, 7, 0.4, d - 2, h - 8.5, alpha=0.25),
    ]
    return model(w, d, h, parts)


def mailbox():
    w, d, h, side, front = 35, 16, 46, 42.5, "#3b4250"
    arch = [[round(w * i / 12, 2), round(side + (h - side) * (1 - (i / 6 - 1) ** 2), 2)] for i in range(13)]
    lid = [[x, z - 1] for x, z in arch]
    parts = [
        {
            "profile": [[0.4, 0], [w - 0.4, 0], [w - 0.4, side - 1], *reversed(lid[1:-1]), [0.4, side - 1]],
            "y": [0, d - 1],
        },
        {"profile": [*arch, *reversed(lid)], "y": [0, d], "color": "#23272f", "concave": True},
        box(2, d - 1, 1.5, w - 4, 0.6, 29, front),
        box(2, d - 1, 31.5, w - 4, 0.8, 6, front),
        disc(w / 2, 27.5, 1, d - 0.4, d, "#9aa0a6"),
    ]
    return model(w, d, h, parts)


def doorbell():
    w, d, h, glass = 5.3, 2.8, 16, "#08090b"
    return model(
        w,
        d,
        h,
        [
            box(0, 0, 0, w, d - 0.4, h),
            box(0.3, d - 0.4, 0.3, w - 0.6, 0.4, h - 0.6, glass),
            disc(w / 2, 11, 1.7, d, d + 0.15, "#6d737a"),
            disc(w / 2, 11, 1.35, d + 0.15, d + 0.25, "#15181c"),
            box(1.6, d, 2.2, w - 3.2, 0.1, 0.5, "#6d737a"),
        ],
    )


def door_canopy():
    out, wide, h, wood, tiles = 68, 232, 80, "#1b1d20", "#33373c"
    parts = []
    for y in (12.5, 101, 222.5):
        parts += [
            box(0, y - 3.5, 0, 6, 7, 60, wood),
            box(6, y - 3.5, 54, out - 12, 7, 6, wood),
            {"profile": [[6, 8], [6, 17], [46, 54], [55, 54]], "y": [y - 2.5, y + 2.5], "color": wood},
        ]
    parts += [
        {"profile": [[0, 60], [out - 2, 60], [out - 2, 63], [0, 73]], "y": [2, wide - 2], "color": wood},
        {"profile": [[0, 73], [out, 63], [out, 67], [0, 79]], "y": [0, wide], "color": tiles},
    ]
    return model(out, wide, h, parts)
