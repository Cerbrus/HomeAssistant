from .parts import box, model, soft

FRAME, SHEET, MATTRESS = "#1d1f23", "#605d62", "#8b888c"


def malm_bed():
    w, d, h = 209, 176, 100
    parts = [
        box(0, 0, 0, 4, d, h, FRAME),
        box(4, 0, 4, w - 4, d, 28, FRAME),
        box(w - 4, 0, 4, 4, d, 34, FRAME),
        soft(5, 8, 26, 199, 160, 22, [6, 6, 6], MATTRESS),
        soft(50, 1, 29, 154, 174, 25, [13, 13, 11], SHEET, folds=2.4),
    ]
    parts += [soft(8, y, 45, 40, 60, 14, [17, 17, 7], SHEET, bulge=2.5) for y in (17, 99)]
    return model(w, d, h, parts)
