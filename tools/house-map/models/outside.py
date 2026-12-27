from .parts import box, disc, model, panel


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


def louver_vent():
    size, metal = 16, "#a4a9ad"
    parts = [box(0, 0, 0, size, 0.5, size, metal)]
    for i in range(8):
        z = 1.6 + i * 1.65
        parts += [panel(2.6, z, 10.8, 0.6, 0.65, "#4b4f53"), box(2.6, 0.5, z + 0.6, 10.8, 0.7, 0.7, "#bcc1c5")]
    parts += [disc(x, z, 0.4, 0.5, 0.7, "#6d7277") for x in (1.1, size - 1.1) for z in (1.1, size - 1.1)]
    return model(size, 1.2, size, parts)


def round_vent():
    parts = [disc(5.3, 5.3, 5.3, 0, 0.9, "#1d1e20")]
    parts += [panel(5.3 - half, 5.05 + z, 2 * half, 0.5, 1.1, "#3b3d40") for z, half in VENT_SLATS]
    parts += [disc(x, 5.3, 0.4, 0.9, 1.15, "#b9bdc0") for x in (0.9, 9.7)]
    return model(10.6, 1.15, 10.6, parts)


VENT_SLATS = [(z, round((3.9**2 - z**2) ** 0.5, 2)) for z in (-3, -2, -1, 0, 1, 2, 3)]


def outside_socket():
    case = "#2f343b"
    return model(
        10,
        6,
        21,
        [
            {"cylinder": {"radius": 1, "height": 12.4}, "position": [4, 0.6, 0], "color": "#8b9197"},
            box(3.2, 0, 3.4, 3.6, 3, 2, "#d6d8d8"),
            box(0, 0, 12.4, 10, 5, 8.5, case),
            box(0.7, 5, 13.2, 8.6, 1, 6.2, "#3a4048"),
            box(0.4, 0.4, 20.2, 9.2, 5.4, 0.8, "#23272d"),
        ],
    )


def outside_tap(metal, handle):
    return model(
        7,
        12.5,
        12,
        [
            disc(3.5, 6.5, 2.4, 0, 0.8, metal),
            box(2.6, 0.8, 5.6, 1.8, 9.6, 1.8, metal),
            {"cylinder": {"radius": 1, "height": 5.6}, "position": [2.5, 8.6, 0], "color": metal},
            {"cylinder": {"radius": 1.5, "height": 2.4}, "position": [2, 8.1, 0.8], "color": "#cfd2d3"},
            {"cylinder": {"radius": 0.8, "height": 3.2}, "position": [2.7, 5, 7.4], "color": metal},
            box(0, 5, 10.6, 7, 1.6, 1.2, handle),
        ],
    )


def panel_sill():
    shape = [[0, 2.4], [9.9, 0.9], [9.9, 0], [10.4, 0], [10.4, 1.4], [0, 3.2]]
    return model(10.4, 142, 3.2, [{"profile": shape, "y": [0, 142], "color": "#b4b9bd", "concave": True}])


def door_canopy():
    out, wide, h, wood = 66, 250, 82, "#1f3a2e"
    under = lambda x: round(72 - 0.35 * x, 2)
    brackets, rafters = (22.5, 111, 232.5), (22.5, 66.75, 111, 171.75, 232.5)
    side = lambda shape, y, color=wood: {"profile": shape, "y": [y, y + 6], "color": color}
    parts = [box(0, 22.5, 62, 3.5, 216, under(3.5) - 62, wood)]
    parts.append(
        {
            "profile": [[58, under(62) - 8], [62, under(62) - 8], [62, under(62)], [58, under(58)]],
            "y": [12, wide - 12],
            "color": wood,
        }
    )
    parts += [
        side([[3.5, under(3.5) - 7], [58, under(58) - 7], [58, under(58)], [3.5, under(3.5)]], y) for y in rafters
    ]
    for y in brackets:
        parts.append(box(0, y - 0.5, 0, 5, 7, 62, wood))
        parts.append(side([[5, 14], [5, 23], [45, under(45) - 7], [54, under(54) - 7]], y))
        parts += [box(5, y + 1.8, z, 0.5, 2.4, 2.4, "#b4b9bc") for z in (5, 50)]
    browns = ("#5f564c", "#6b6156", "#544c44", "#665b4d", "#5a5047")
    rows, columns = 4, 14
    step, tile = out / rows, wide / columns
    for row in range(rows):
        far, near = out - row * step, max(out - (row + 1) * step - 2, 0)
        shape = [[near, under(near)], [far, under(far)], [far, under(far) + 2.6], [near, under(near) + 0.8]]
        start = -tile / 2 if row % 2 else 0
        for i in range(columns + row % 2):
            ends = [max(start + i * tile, 0), min(start + (i + 1) * tile, wide)]
            parts.append(
                {
                    "profile": shape,
                    "y": [round(v, 2) for v in ends],
                    "color": browns[(37 * i + 91 * row + 13 * i * i * (row + 1)) % 11 % 5],
                }
            )
    return model(out, wide, h, parts)
