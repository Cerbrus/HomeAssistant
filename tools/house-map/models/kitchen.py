from .parts import box, disc, model

GRANITE = "#1b1c1f"


def kitchen_units():
    w, d, seam = 310, 72, 0.4
    parts = [
        box(0, 0, 0, w, 62, 12, "#5a5754"),
        box(0, 0, 12, w, 66, 76, "#1f2022"),
        box(0, 0, 88, w, d, 4, GRANITE),
        box(0, 0, 92, w, 2, 14, GRANITE),
        box(0, 2, 92, 2, 68, 14, GRANITE),
        box(w - 2, 2, 92, 2, 68, 14, GRANITE),
    ]
    fronts = [(0, 124, 13, 35.5), (0, 124, 51.5, 35), (124, 62, 13, 70), (186, 62, 13, 73.5), (248, 62, 13, 73.5)]
    parts += [box(x + seam, 66, z, wide - 2 * seam, 2, tall) for x, wide, z, tall in fronts]
    return model(w, d, 106, parts)


def soffit():
    w, d, h = 310, 35, 42
    spots = [
        {"cylinder": {"radius": 4, "height": 0.4}, "position": [x, 14, 0], "color": "#f7f2e2"} for x in (152, 208, 266)
    ]
    return model(w, d, h, [box(0, 0, 0.4, w, d, h - 0.4, alpha=0.4), *spots])


def utility_units():
    w, d, h, inner = 128, 62, 89, "#a9adb0"
    parts = [box(0, 0, 0, w, 56, 10, inner), box(0, 0, 10, w, 60, h - 10, inner)]
    parts += [box(0.4, 60, 11, 63.2, 2, 36), box(0.4, 60, 50.5, 63.2, 2, 35.5), box(64.4, 60, 11, 63.2, 2, 75)]
    return model(w, d, h, parts)


def tall_cabinet():
    w, d, h, inner = 62, 68, 225, "#a9adb0"
    parts = [box(0, 0, 0, w, 62, 8, inner), box(0, 0, 8, w, 66, h - 8, inner)]
    parts += [box(0.4, 66, 9, w - 0.8, 2, 88), box(0.4, 66, 100.5, w - 0.8, 2, h - 100.5)]
    return model(w, d, h, parts)


def utility_sink():
    w, d, h, t, rim = 48, 40, 25, 3, "#8b8f94"
    parts = [
        box(0, 0, 0, w, d, t),
        box(0, 0, t, w, t, h),
        box(0, d - t, t, w, t, h - t - 1),
        box(0, t, t, t, d - 2 * t, h - t - 1),
        box(w - t, t, t, t, d - 2 * t, h - t - 1),
        box(0, d - t, h - 1, w, t, 1, rim),
        box(0, t, h - 1, t, d - 2 * t, 1, rim),
        box(w - t, t, h - 1, t, d - 2 * t, 1, rim),
    ]
    return model(w, d, h, parts)


def sliding_rail():
    w, d, h, door = 217, 7, 22, 117
    parts = [box(0, 2, 5, w, 1, 5)]
    for x in (14, door - 20):
        parts += [box(x, 5.4, 0, 6, 0.8, 16), disc(x + 3, 15, 4.5, 2, 5, "#101113")]
    return model(w, d, h, parts)
