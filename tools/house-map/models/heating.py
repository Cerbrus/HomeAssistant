from .parts import box, model


def radiator(width):
    d, h, pitch = 10, 40, 4
    ribs = int((width - 3) / pitch)
    parts = [
        box(0, 1.5, 0, width, 7.3, h),
        box(1.5, 3, h, width - 3, 4.2, 0.2, "#a9adb0"),
        {"repeat": ribs, "step": [pitch, 0, 0], "part": box(2, 8.8, 2, 2.6, 1.2, h - 4)},
    ]
    return model(width, d, h, parts)


def kitchen_radiator():
    w, d, h, black = 38, 14, 180, "#141518"
    parts = [{"repeat": 8, "step": [4.9, 0, 0], "part": box(0, 3, 0, 3.7, 5, h)}]
    parts += [box(0, 1, z, w, 2, 4) for z in (6, h - 10)]
    parts += [box(x, 0, z, 2, 1, 4, black) for x in (4, w - 6) for z in (6, h - 10)]
    for z in (90, 134):
        parts += [
            box(0, 12.5, z, w, 1.5, 3, black),
            box(0, 8, z, 1.5, 4.5, 3, black),
            box(w - 1.5, 8, z, 1.5, 4.5, 3, black),
        ]
    return model(w, d, h, parts)
