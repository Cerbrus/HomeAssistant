from itertools import pairwise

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
    out, wide, h, wood, slope = 66, 232, 82, "#1f3a2e", 0.5
    parts = [box(0, 6, 62, 5, wide - 14, 10, wood), box(56, 6, 36, 5, wide - 14, 8, wood)]
    for y in (9, 98, 219):
        parts += [
            box(0, y, 0, 6, 7, 62, wood),
            {"profile": [[6, 9], [6, 18], [50, 37], [58, 37]], "y": [y + 1, y + 6], "color": wood},
        ]
    for y in (6, 55, 98, 160, 219):
        parts.append({"profile": [[4, 64], [58, 37], [58, 44], [4, 71]], "y": [y, y + 6], "color": wood})
    browns = ("#5f564c", "#6b6156", "#544c44", "#665b4d")
    rows, step = 5, 13
    for row in range(rows):
        near, far, top = row * step, (row + 1) * step + 1, 77 - slope * step * row
        low = top - slope * (step + 1)
        shape = [[near, top - 2], [far, low - 1], [far, low + 1], [near, top - 0.4]]
        cuts = [0, *(29 * i + (14.5 if row % 2 else 0) for i in range(1 - row % 2, 8)), wide]
        parts += [
            {"profile": shape, "y": [a, b], "color": browns[(3 * row + i) % 4]}
            for i, (a, b) in enumerate(pairwise(cuts))
            if b > a
        ]
    parts.append(box(out - 3, 2, 41.5, 1.4, wide - 4, 1.6, "#d3cfc2"))
    return model(out, wide, h, parts)
