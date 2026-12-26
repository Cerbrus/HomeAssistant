from .parts import box, model, soft

FRAME, SHEET, MATTRESS = "#1d1f23", "#605d62", "#8b888c"


def bed():
    w, d = 213, 176
    parts = [
        box(0, 0, 0, 4, d, 93, FRAME),
        box(4, 0, 4, w - 4, d, 26, FRAME),
        soft(5, 8, 26, 200, 160, 22, [6, 6, 6], MATTRESS),
        soft(58, 1, 29, 152, 174, 25, [13, 13, 11], SHEET, folds=2.4),
        soft(50, 3, 44, 34, 170, 14, [13, 11, 7], SHEET, folds=1.4),
    ]
    parts += [soft(8, y, 45, 40, 60, 14, [17, 17, 7], SHEET, bulge=2.5) for y in (17, 99)]
    return model(w, d, 93, parts)
