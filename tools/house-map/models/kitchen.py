from .parts import box, disc, model

GRANITE, STEEL = "#2b2825", "#a9acb0"
STROKES = {
    "a": (0, 1.8, 1, 0.2),
    "b": (0.8, 1, 0.2, 1),
    "c": (0.8, 0, 0.2, 1),
    "d": (0, 0, 1, 0.2),
    "e": (0, 0, 0.2, 1),
    "f": (0, 1, 0.2, 1),
    "g": (0, 0.9, 1, 0.2),
}


def kitchen_units():
    w, d, seam = 310, 72, 0.4
    parts = [
        box(0, 0, 0, w, 62, 12, "#5a5754"),
        box(0, 0, 12, w, 66, 76, "#1f2022"),
        box(0, 0, 88, w, d, 4, GRANITE, texture="quartz"),
        box(0, 0, 92, w, 2, 14, GRANITE, texture="quartz"),
        box(0, 2, 92, 2, 68, 14, GRANITE, texture="quartz"),
        box(w - 2, 2, 92, 2, 68, 14, GRANITE, texture="quartz"),
    ]
    fronts = [(0, 124, 13, 35.5), (0, 124, 51.5, 35), (124, 62, 13, 73.5), (186, 62, 13, 73.5), (248, 62, 13, 73.5)]
    parts += [box(x + seam, 66, z, wide - 2 * seam, 2, tall, texture="concrete") for x, wide, z, tall in fronts]
    return model(w, d, 106, parts)


def black_cabinet(w, fronts):
    d, h, inside = 58, 237, "#17191c"
    parts = [box(0, 0, 0, w, d - 6, 10, inside), box(0, 0, 10, w, d - 2.4, h - 10, inside)]
    parts += [box(0.3, d - 2.4, low, w - 0.6, 2.4, high - low, texture="ash") for low, high in fronts]
    return model(w, d, h, parts)


def oven_cabinet():
    return black_cabinet(60, [(10.5, 133.8), (180.3, 236.5)])


def fridge_cabinet():
    return black_cabinet(39, [(10.5, 236.5)])


def combi_oven():
    w, d, h, strip, glass = 59.5, 6.5, 45.5, 35.2, "#0b0d10"
    parts = [
        box(0, 0, 0, w, 2, h, "#050607"),
        box(0, 2, 0, w, 0.6, strip - 0.8, glass),
        box(0, 2, strip + 0.8, w, 0.6, h - strip - 0.8, glass),
        box(5, 2.6, strip - 5.6, 1.5, 2.6, 2.4, STEEL),
        box(w - 6.5, 2.6, strip - 5.6, 1.5, 2.6, 2.4, STEEL),
        box(4, 5.2, strip - 6.2, w - 8, 1.3, 3.6, STEEL),
        disc(w / 2, strip + 5.6, 2.6, 2.6, 5, STEEL, 0.94),
        disc(w / 2, strip + 5.6, 2.1, 5, 5.1, "#101214"),
    ]
    dots = [((38.35, z, 0.2, 0.2), 28) for z in (0.5, 1.3)]
    segments = [
        ((x + a, z, wide, tall), 7 * place + index)
        for place, x in enumerate((35, 36.7, 39, 40.7))
        for index, (a, z, wide, tall) in enumerate(STROKES.values())
    ]
    for (x, z, wide, tall), row in dots + segments:
        low, high = strip + 4.6 + z, strip + 4.6 + z + tall
        corners = [[x, low], [x + wide, low], [x + wide, high], [x, high]]
        digit = {"color": glass, "texture": "digit", "row": row, "plain": True}
        parts.append({"profile": corners, "y": [2.6, 2.7], **digit})
    return model(w, d, h, parts)


def door_mat():
    w, d, edge = 98, 77, 3
    return model(w, d, 1, [box(0, 0, 0, w, edge, 0.5, "#2a2b2d"), box(0, edge, 0, w, d - edge, 1, texture="doormat")])


GROOVE = "#a9adb0"


def utility_units():
    w, d, h = 128, 62, 89
    parts = [
        box(0, 0, 0, w, 56, 10),
        box(0, 0, 10, w, 59.6, h - 10),
        box(0.4, 59.6, 10.4, w - 0.8, 0.4, h - 11, GROOVE),
    ]
    parts += [box(0.4, 60, 11, 63.2, 2, 36), box(0.4, 60, 50.5, 63.2, 2, 35.5), box(64.4, 60, 11, 63.2, 2, 75)]
    return model(w, d, h, parts)


def utility_drawers():
    w, d, h = 60, 38, 89
    parts = [
        box(0, 0, 0, w, 32, 10),
        box(0, 0, 10, w, 35.6, h - 10),
        box(0.4, 35.6, 10.4, w - 0.8, 0.4, h - 11, GROOVE),
    ]
    parts += [box(0.4, 36, 11, w - 0.8, 2, 36), box(0.4, 36, 50.5, w - 0.8, 2, 35.5)]
    return model(w, d, h, parts)


def tall_cabinet():
    w, d, h = 62, 68, 225
    parts = [box(0, 0, 0, w, 62, 8), box(0, 0, 8, w, 65.6, h - 8), box(0.4, 65.6, 8.4, w - 0.8, 0.4, h - 9, GROOVE)]
    parts += [box(0.4, 66, 9, w - 0.8, 2, 88), box(0.4, 66, 100.5, w - 0.8, 2, h - 100.5)]
    return model(w, d, h, parts)


def boiler_cabinet_doors():
    w, d, h = 62.2, 0.8, 216
    parts = [box(0, 0, 88, w, 0.3, 3.5, GROOVE), box(0, 0, 0, w, d, 88), box(0, 0, 91.5, w, d, h - 91.5)]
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
    w, d, h = 183, 7, 22
    parts = [box(0, 2, 5, w, 1, 5)]
    for x in (14, 70):
        parts += [{**part, "moves": True} for part in (box(x, 5.4, 0, 6, 0.8, 16), disc(x + 3, 15, 4.5, 2, 5, "#101113"))]
    return model(w, d, h, parts)
