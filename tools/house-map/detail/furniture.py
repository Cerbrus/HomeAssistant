import numpy as np
from PIL import Image

from models.parts import OAK, box, rounded

from .bake import Mesh, View, rgb, sheet, smooth, unit
from .boots import cloud
from .fittings import Page, model
from .household import pipe, turned
from .pieces import extruded, grain

NAME = "furniture.webp"
UP, FRONT = (0, 0, 1), (0, 1, 0)


def brick(x, y, z, w, d, h, r, edge=0.3, axis="z", steps=4):
    outline, place, start, size = {
        "z": (rounded(x, y, w, d, r, steps), lambda a, b, t: (a, b, t), z, h),
        "y": (rounded(x, z, w, h, r, steps), lambda a, b, t: (a, t, b), y, d),
        "x": (rounded(y, z, d, h, r, steps), lambda a, b, t: (t, a, b), x, w),
    }[axis]
    levels = [(start, edge), (start + edge, 0), (start + size - edge, 0), (start + size, edge)]
    return extruded(outline, place, levels, np.mean(outline, 0))


def supply_front(page):
    w, h = 19.5, 11.4
    art = page.art((0, 0, 560, 328), (w, h))
    art.fill(0, 0, w, h, "#1d1e21")
    for row in range(76):
        art.line([(0, row * 0.15), (w, row * 0.15)], 0.03, (0, 0, 0, 70) if row % 3 else (90, 92, 96, 45))
    art.fill(0.9, 0.7, 8, 4, "#3a3d42", 0.25)
    art.fill(1.4, 1.1, 7, 3.2, "#07080b", 0.15)
    art.fill(1.6, 1.3, 4.6, 2.8, "#0d1018", 0.1)
    art.oval(7.35, 3.6, 0.48, "#d8ab2a")
    art.oval(7.35, 3.6, 0.28, "#2a2410")
    art.text(7.35, 3.6, "I", 0.4, "#d8ab2a")
    for x, y in ((11.1, 3.35), (2.9, 10.15), (8.6, 10.15), (14.2, 10.15)):
        art.oval(x, y, 0.72, "#0b0c0e")
        art.text(x, y, "FUSE", 0.42, "#7d8187", "arial.ttf")
    art.oval(16.6, 2.9, 1.72, "#0b0c0e")
    art.oval(16.6, 2.9, 1.42, "#17181b")
    for y in (2.35, 3.05):
        art.fill(16.05, y, 1.1, 0.48, "#c9cdd1", 0.05)
        art.fill(16.15, y + 0.2, 0.9, 0.2, "#2a2c2f")
    for y in (1.85, 4):
        art.text(16.6, y, "5V 2.1A", 0.42, "#b9bdc2", "arial.ttf")
    for x in (1.1, 6.8, 12.5):
        art.fill(x, 5.1, 4.6, 2.5, "#0c0d0f", 0.15)
        art.fill(x + 0.4, 5.45, 3.8, 1.8, "#170608")
        for line, unit_name in ((5.9, "V"), (6.75, "A")):
            for digit in range(3):
                left = x + 0.75 + 0.75 * digit
                art.text(left + 0.25, line, "8", 0.85, "#4a1116", "arialbd.ttf")
            art.text(x + 3.7, line, unit_name, 0.5, "#dfe2e5")
    for x, y in ((13.45, 2.55), (5.35, 9.35), (11.05, 9.35), (16.75, 9.35)):
        art.fill(x - 0.65, y - 0.95, 1.3, 1.95, "#0a0b0c", 0.1)
        art.fill(x - 0.45, y - 0.7, 0.9, 1.45, "#26282b", 0.08)
        art.oval(x, y - 0.35, 0.2, "#e3e5e8")
        art.oval(x, y - 0.35, 0.13, "#26282b")
        art.line([(x, y + 0.15), (x, y + 0.55)], 0.08, "#e3e5e8")
    art.done()
    return art.print([0, 20, 1.2], [w, 0, 0], [0, 0, h], 8)


def vents(art, x, y, count, pitch, wide, tall, inside="#050506"):
    for i in range(count):
        art.fill(x + pitch * i, y, wide, tall, inside, wide / 2)


def supply_side(page, place, left):
    w, h = 15.6, 11.4
    art = page.art(place, (w, h))
    art.fill(0, 0, w, h, "#1d1e21")
    for row in range(76):
        art.line([(0, row * 0.15), (w, row * 0.15)], 0.03, (0, 0, 0, 70) if row % 3 else (90, 92, 96, 45))
    screws = [(2.4, 0.8), (13.2, 0.8)]
    if left:
        art.oval(4.6, 2.4, 1.05, "#0b0c0e")
        art.oval(4.6, 2.4, 0.75, "#4b4e53")
        art.oval(4.45, 2.2, 0.5, "#5d6166")
        vents(art, 1.2, 7.8, 7, 0.76, 0.42, 2.9)
    else:
        vents(art, 0.8, 5.1, 7, 0.82, 0.48, 5)
        vents(art, 8.3, 5.1, 7, 0.82, 0.48, 5)
        for i in range(3, 7):
            for k in range(11):
                art.oval(1.04 + 0.82 * i, 5.55 + 0.42 * k, 0.15, "#6d7176")
        for i in range(7):
            art.line([(8.54 + 0.82 * i, 6.2 + 0.5 * (i % 3)), (8.54 + 0.82 * i, 8.4 + 0.3 * (i % 4))], 0.3, "#3d4147")
        screws += [(3.9, 4.4), (1.8, 10.6), (5.7, 10.6), (7.9, 5.3), (14.2, 5.3), (7.9, 10), (14.2, 10)]
    for x, y in screws:
        art.oval(x, y, 0.32, "#0a0b0c")
        art.oval(x, y, 0.16, "#3a3d42")
    art.done()
    at, across = ([-1, 0.2, 1.2], [0, w, 0]) if left else ([20.5, 0.2 + w, 1.2], [0, -w, 0])
    return art.print(at, across, [0, 0, h], 3)


def supply_back(page):
    w, h = 19.5, 11.4
    art = page.art((562, 0, 462, 270), (w, h))
    art.fill(0, 0, w, h, "#1d1e21")
    for row in range(76):
        art.line([(0, row * 0.15), (w, row * 0.15)], 0.03, (0, 0, 0, 70) if row % 3 else (90, 92, 96, 45))
    art.fill(2.7, 4, 7.4, 6.8, "#08090a")
    for r, tone in ((3.2, "#9a9ea3"), (2.95, "#08090a"), (2.3, "#9a9ea3"), (2.05, "#08090a"), (1.35, "#c9ccd0"), (1.1, "#e2e4e6")):
        art.oval(7, 7.5, r, tone)
    for i in range(10):
        art.fill(2.3 + 0.82 * i, 3.9, 0.4, 7, "#1d1e21")
    art.fill(10.9, 1, 1.6, 2.4, "#0a0b0c", 0.1)
    art.fill(11.15, 1.3, 1.1, 1.8, "#303338", 0.08)
    art.oval(11.7, 1.75, 0.22, "#e3e5e8")
    art.oval(11.7, 1.75, 0.14, "#303338")
    art.line([(11.7, 2.35), (11.7, 2.8)], 0.09, "#e3e5e8")
    art.shape([(12.8, 2.3), (13.8, 1), (17.1, 1), (18.1, 2.3), (17.1, 3.6), (13.8, 3.6)], "#0d0e10")
    art.shape([(14, 1.8), (14.6, 1.2), (16.3, 1.2), (16.9, 1.8), (16.9, 3.3), (14, 3.3)], "#020203")
    for x, y in ((15.45, 1.7), (14.8, 2.4), (16.1, 2.4)):
        art.fill(x - 0.08, y, 0.16, 0.6, "#aeb2b7")
    for x in (13.2, 17.7):
        art.oval(x, 2.3, 0.22, "#3a3d42")
    art.done()
    return art.print([w, -1, 1.2], [-w, 0, 0], [0, 0, h], 3)


def power_supply(page):
    w, high, face = 19.5, 14, 15.8
    front = supply_front(page)
    prints = [front, supply_back(page), supply_side(page, (0, 330, 330, 240), True), supply_side(page, (332, 330, 330, 240), False)]
    parts = [brick(0, 0, z, w, 16, tall, 1.2, 0.35).part(OAK, 40, texture="wood") for z, tall in ((0, 1.2), (12.6, 1.4))]
    parts.append(brick(0.3, 0.2, 1.1, w - 0.6, face - 0.2, 11.6, 0.9, 0.05).part("#1d1e21", 40, prints=prints))
    raised = [(0.9, 7.9, 8, 4, 0.35), *((x, 5, 4.6, 2.5, 0.3) for x in (1.1, 6.8, 12.5)), *((x - 0.65, z, 1.3, 1.95, 0.45) for x, z in ((13.45, 9.05), (5.35, 2.25), (11.05, 2.25), (16.75, 2.25)))]
    parts += [brick(x, face - 0.1, z, a, proud + 0.1, b, 0.15, 0.12, "y", 1).part("#15161a", 30, prints=[front]) for x, z, a, b, proud in raised]
    parts += [turned([(0.8, 0), (0.8, 1.1), (0.7, 1.2)], (7.35, face + 0.2, 10.75), FRONT, 18).part("#c9ccd0", 40)]
    parts += [turned([(1.72, 0), (1.72, 0.3), (1.5, 0.4)], (16.6, face, 9.7), FRONT, 24).part("#0f1012", 40, prints=[front])]
    for x, z in ((10.2, 10.9), (2, 3.9), (7.7, 3.9), (13.3, 3.9)):
        for left, tone in ((x, "#e8402c"), (x + 1.75, "#24262a")):
            parts.append(turned([(0.45, 0), (0.45, 0.5), (0.62, 0.55), (0.62, 1.9), (0.55, 2)], (left, face, z), FRONT, 12).part(tone, 40))
            parts.append(turned([(0.3, 0), (0.3, 0.02)], (left, face + 2, z), FRONT, 8).part("#1c0806"))
        parts.append(turned([(0.55, 0), (0.55, 0.55), (0.45, 0.65)], (x + 0.9, face, z - 1.45), FRONT, 12).part("#0c0d0f", 40, prints=[front]))
    return model("power supply", w, 17.8, high, parts)


def cup(art, x, y, size, color, wide=0.09):
    art.line([(x - 0.5 * size, y - 0.45 * size), (x - 0.42 * size, y + 0.1 * size), (x - 0.2 * size, y + 0.42 * size), (x + 0.2 * size, y + 0.42 * size), (x + 0.42 * size, y + 0.1 * size), (x + 0.5 * size, y - 0.45 * size)], wide, color)
    art.line([(x + 0.48 * size, y - 0.3 * size), (x + 0.8 * size, y - 0.25 * size), (x + 0.75 * size, y + 0.1 * size), (x + 0.4 * size, y + 0.15 * size)], wide, color)


def senseo_buttons(page, middle, back):
    wide, tall, low = 3.5, 6.2, 14.1
    art = page.art((936, 450, 86, 152), (wide, tall))
    art.fill(0, 0, wide, tall, "#b9bcbf")
    for top, corners in ((0, (False, True, False, False)), (3.15, (False, False, True, False))):
        spots = art.spot([(-0.5, top + 0.22), (wide - 0.28, top + 2.83)])
        art.draw.rounded_rectangle([*spots[0], *spots[1]], 0.8 * art.scale[0], "#c9ccce", "#2a3048", round(0.11 * art.scale[0]), corners=corners)
    art.fill(0, 3, wide, 0.14, "#3c3f44")
    cup(art, 1.5, 1.5, 0.95, "#3a3f4a")
    cup(art, 1.05, 4.5, 0.8, "#3a3f4a")
    cup(art, 2.05, 4.9, 0.8, "#3a3f4a")
    art.done()
    left, face = middle + 5.8, back + 5.95
    label = art.print([left, face + 1, low], [wide, 0, 0], [0, 0, tall], 1.5)
    curl = np.radians(np.linspace(0, 90, 6))
    parts = []
    for base, upper in ((low, False), (low + 3.15, True)):
        ledge = [(left + wide - 0.9 + 0.9 * np.cos(t), base + (2.15 + 0.9 * np.sin(t) if upper else 0.9 - 0.9 * np.sin(t))) for t in curl]
        outline = [(left, base), (left + wide, base), *ledge, (left, base + 3.05)] if upper else [(left, base), *ledge[::-1], (left + wide, base + 3.05), (left, base + 3.05)]
        button = extruded(outline, lambda a, b, t: (a, t, b), [(face - 0.65, 0), (face - 0.15, 0), (face, 0.15)], (left + wide / 2, base + 1.5))
        parts.append(button.part("#b9bcbf", 40, prints=[label]))
    return parts


def senseo(page):
    middle, back, high = 9.5, 9.5, 31
    around = 40
    turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
    heights = [0, 1, 6, 11, 16, 20.4, 20.6, 24, 28.6]
    sizes = [8.6, 8.5, 8.0, 7.8, 8.1, 8.7, 8.7, 9.1, 9.4]
    fronts = [5.4, 5.4, 5.4, 5.4, 5.4, 5.4, 20, 20, 20]
    rows = [[(middle + r * np.cos(t), back + min(r * np.sin(t), reach), z) for t in turns] for z, r, reach in zip(heights, sizes, fronts)]
    body = Mesh()
    base = body.add(rows, closed=True)
    body.cap(base, around, len(rows) - 1, (middle, back, 28.6))
    art = page.art((664, 332, 150, 235), (13, 20.4))
    art.fill(0, 0, 13, 20.4, "#141517")
    art.shape([(1.6, 8.6), (11.4, 8.6), (11.1, 15.4), (1.9, 15.4)], "#83878c")
    art.shape([(3, 8.6), (5.2, 8.6), (4.2, 15.4), (2.4, 15.4)], "#b9bdc1")
    art.shape([(8.2, 8.6), (9, 8.6), (9.8, 15.4), (8.7, 15.4)], "#5c6065")
    for i, y in enumerate((2.3, 3.4, 4.5)):
        cup(art, 10.55, y, 0.62 - 0.05 * i, "#c3c7cb", 0.1)
    art.done()
    panel = art.print([middle - 6.5, 18, 0], [13, 0, 0], [0, 0, 20.4], 4)
    lid = turned([(9.1, 0), (9.4, 0.25), (9.4, 1.1), (9.1, 1.5), (6, 1.85), (3, 1.95)], (middle, back, 28.8), UP, 40)
    strip = Mesh()
    path = [(1.6, 30.72), (6, 30.95), (12, 30.85), (17.6, 30.5), (18.7, 30.2), (19.3, 29.2), (19.4, 27.2), (18.9, 26.6)]
    base = strip.add([[(middle - s, y, z), (middle - s * 0.9, y + 0.12, z + 0.05), (middle + s * 0.9, y + 0.12, z + 0.05), (middle + s, y, z)] for (y, z), s in zip(path, (2.6, 2.9, 3.2, 3.4, 3.4, 3.3, 3, 2.6))], flip=True)
    grip = turned([(4.4, 0), (4.4, 1.6), (3.9, 2.2)], (middle, 15.4, 23.8), UP, 24, lambda spoke, _: 1 if spoke[1] > 0 else 0.6)
    housing = brick(middle - 3.4, 13.5, 14.2, 6.8, 6.6, 7.6, 1.1, 0.4)
    label = page.art((816, 332, 104, 116), (6.8, 7.6))
    label.fill(0, 0, 6.8, 7.6, "#191a1c")
    label.text(3.4, 4.6, "Senseo", 1.7, "#d9a657", "georgiai.ttf")
    label.done()
    word = label.print([middle - 3.4, 21, 14.2], [6.8, 0, 0], [0, 0, 7.6], 2)
    arch = Mesh()
    turns = np.linspace(np.pi, 0, 11)
    inner = [(-2.05, 9.2), *((1.95 * np.cos(t), 10 + 2 * np.sin(t)) for t in turns), (2.05, 9.2)]
    outer = [(-3.7, 9.2), (-3.55, 10.2), (-3.4, 11.4), (-3.25, 12.6), (-3.1, 14.3), *((x, 14.3) for x in (-1, 0, 1)), (3.1, 14.3), (3.25, 12.6), (3.4, 11.4), (3.55, 10.2), (3.7, 9.2)]
    arch.add([[(middle + a[0], 19.6, a[1]), (middle + a[0], 14.6, a[1]), (middle + b[0], 14.6, b[1]), (middle + b[0], 19.6, b[1])] for a, b in zip(outer, inner)], closed=True)
    tray = turned([(8, 0), (8.4, 0.3), (8.4, 4.4), (8.2, 4.9), (7.8, 5)], (middle, 22.4, 0), UP, 40)
    plate_art = page.art((816, 450, 118, 118), (15.6, 15.6))
    plate_art.fill(0, 0, 15.6, 15.6, "#7d8287")
    plate_art.shape([(0, 3), (15.6, 8), (15.6, 11), (0, 6)], "#a9adb2")
    plate_art.shape([(0, 9), (15.6, 14), (15.6, 15.6), (0, 11)], "#63686d")
    for ring, count in ((2.4, 8), (3.9, 13), (5.4, 18), (6.8, 23)):
        for i in range(count):
            a = 2 * np.pi * i / count + ring
            plate_art.oval(7.8 + ring * np.cos(a), 7.8 + ring * np.sin(a), 0.2, "#17181a")
    for x in (6.3, 9.3):
        plate_art.oval(x, 7.8, 0.75, "#0a0b0c")
    plate_art.done()
    plate = turned([(7.7, 0), (7.7, 0.25), (7.5, 0.35)], (middle, 22.4, 4.95), UP, 40)
    holes = plate_art.print([middle - 7.8, 30.2, 6], [15.6, 0, 0], [0, -15.6, 0], 3)
    brand = page.art((664, 570, 110, 34), (7, 2.2))
    brand.fill(0, 0, 7, 2.2, "#141517")
    brand.text(3.5, 1.1, "PHILIPS", 1.35, "#cda66a")
    brand.done()
    maker = brand.print([middle - 3.5, 32, 1.4], [7, 0, 0], [0, 0, 2.2], 5)
    parts = [body.part("#141517", 40, prints=[panel]), lid.part("#1b1c1f", 40), strip.part("#0c0d0f", 30, lining=True), grip.part("#101113", 40)]
    parts += [housing.part("#191a1c", 40, prints=[word]), arch.part("#a9adb2", 40, lining=True)]
    parts += [turned([(0.55, 0), (0.55, 1.2)], (middle + s * 2.6, 17.4, 8.6), UP, 10).part("#5c6065", 40) for s in (-1, 1)]
    parts += [tray.part("#141517", 40, prints=[maker]), plate.part("#7d8287", 40, prints=[holes])]
    parts += senseo_buttons(page, middle, back)
    parts += [turned([(0.62, 0), (0.62, 0.35), (0.5, 0.5)], (middle + 5.15, back + 5.4, 17), FRONT, 16).part("#2b2d30", 40)]
    parts += [turned([(0.26, 0), (0.26, 0.3), (0.12, 0.42)], (middle + 5.35, back + 5.85, 17.2), FRONT, 10).part("#6d7176", 60)]
    return model("Philips Senseo", 19, 31, high, parts)


def sewing_front(page):
    art = page.art((0, 572, 660, 394), (52, 31))
    art.fill(0, 0, 52, 31, "#ebe7da")
    art.fill(12, 2.6, 38.6, 4.4, "#14191b", 0.3)
    art.fill(12.6, 3, 37.4, 1.2, "#232b2d")
    for x, wide in ((14, 1.4), (30, 9), (43, 3.5)):
        art.fill(x, 3.4, wide, 2.8, "#2b3a34")
    for y in (3.8, 4.4, 5, 5.6):
        art.line([(30.4, y), (38.6, y)], 0.12, "#41584c")
    art.fill(12, 7, 38.6, 2.3, "#2a2c48")
    art.text(18.2, 8.05, "Husqvarna", 1.25, "#f2f0e8")
    art.oval(14, 8.05, 0.45, "#f2f0e8")
    art.oval(14, 8.05, 0.25, "#2a2c48")
    art.text(39.2, 8.05, "500", 1.05, "#f2f0e8")
    art.text(44.3, 8.05, "COMPUTER", 1.05, "#f2f0e8", "ariali.ttf")
    art.line([(22.5, 8.05), (37.4, 8.05)], 0.12, "#c9c7d2")
    art.line([(12, 9.3), (50.6, 9.3)], 0.16, "#7c3b52")
    art.fill(38, 10, 11.6, 11.2, "#322f5e", 0.3)
    art.fill(40.6, 10.8, 6.4, 2.2, "#6f7a68", 0.1)
    art.fill(40.9, 11.1, 5.8, 1.6, "#87937d")
    art.line([(38.9, 12.8), (39.3, 12.2), (39.8, 12.8), (39.8, 13.6)], 0.25, "#e8b93c")
    for i in range(7):
        art.fill(40.3 + 1.2 * i, 13.5, 0.95, 0.75, "#55528a", 0.15)
    for y in (11.2, 12.3):
        art.fill(47.8, y, 1.2, 0.7, "#55528a", 0.15)
    signs = "123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ+-=/"
    for row in range(4):
        for column in range(9):
            x, y = 38.55 + 1.2 * column, 15 + 1.35 * row
            art.fill(x, y, 0.95, 1.05, "#7d7bab", 0.12)
            art.text(x + 0.47, y + 0.52, signs[row * 9 + column], 0.75, "#f3f2fa", "arial.ttf")
    art.text(43.8, 20.75, "QUILTING          ORNAMENTS", 0.5, "#d9a9b8", "arial.ttf")
    art.fill(12.5, 28.6, 36.5, 0.9, "#6b3345", 0.1)
    for i in range(73):
        art.line([(12.8 + 0.5 * i, 28.6), (12.8 + 0.5 * i, 29 if i % 2 else 29.2)], 0.08, "#efe4e6")
    art.done()
    return art.print([0, 21, 0], [52, 0, 0], [0, 0, 31], 22)


def sewing_machine(page):
    cream = "#ebe7da"
    front = sewing_front(page)
    top = page.art((664, 606, 250, 104), (38.6, 16))
    top.fill(0, 0, 38.6, 16, cream)
    for x, reach in ((3.4, 7), (10, 9), (31, 9)):
        top.line([(x, 16), (x, 16 - reach)], 0.14, "#b5b0a0")
        top.line([(x + 1.6, 16), (x + 1.6, 16 - reach)], 0.14, "#b5b0a0")
        top.line([(x, 16 - reach), (x + 1.6, 16 - reach)], 0.14, "#b5b0a0")
    top.fill(5.2, 11, 0.6, 4, "#33363a", 0.2)
    top.line([(0, 6.4), (38.6, 6.4)], 0.12, "#c9c4b4")
    top.done()
    cover = top.print([12, 17, 32], [38.6, 0, 0], [0, -16, 0], 3)
    bed = page.art((664, 712, 250, 128), (37, 19))
    bed.fill(0, 0, 37, 19, cream)
    bed.fill(12.4, 5, 4.8, 8, "#b4b9bd", 0.3)
    bed.fill(13, 9, 3.6, 3.6, "#8c9296", 0.2)
    bed.oval(14.8, 10.8, 1.15, "#4fa06a")
    bed.oval(14.8, 10.8, 0.45, "#20352a")
    for x in (13.9, 14.6, 15.3):
        bed.fill(x, 6, 0.35, 2.2, "#5d6368")
    bed.line([(11.8, 0), (11.8, 13.4), (36.5, 13.4)], 0.12, "#bdb8a8")
    for i in range(30):
        bed.line([(17.6 + 0.6 * i, 13.4), (17.6 + 0.6 * i, 13.9 if i % 5 else 14.5)], 0.08, "#a39e8f")
    bed.done()
    table = bed.print([0, 20, 9.5], [37, 0, 0], [0, -19, 0], 2.5)
    parts = [
        brick(12, 1.5, 0, 38, 16, 6.4, 1, 0.3).part(cream, 40, prints=[front]),
        brick(0, 1, 6.2, 37, 19, 2.4, 1.6, 0.35).part(cream, 40, prints=[table]),
        brick(36.6, 1, 6, 13.6, 16.6, 16, 0.8, 0.15).part(cream, 40, prints=[front]),
        brick(12, 1, 21.4, 38.6, 16.8, 9.2, 1.3, 0.35, "x").part(cream, 40, prints=[front, cover]),
    ]
    head = extruded(rounded(12.2, 3, 8.6, 13.6, 1.2), lambda a, b, t: (a, b, t), [(15.6, 1.6), (17.4, 0.6), (21.6, 0)], (16.5, 9.8))
    parts += [head.part(cream, 40)]
    parts += [pipe([(14.8, 9, 16), (14.8, 9, 11.8)], 0.42, 8).part("#b4b9bd", 60), pipe([(14.8, 9, 12), (14.8, 9, 9)], 0.12, 5).part("#d5d9dc", 60)]
    parts += [brick(14.1, 7.4, 8.8, 1.4, 3.6, 0.35, 0.3, 0.1).part("#b4b9bd", 40), brick(17.6, 8.4, 14.4, 0.5, 0.9, 4.4, 0.2, 0.1).part("#33363a", 40)]
    parts += [turned([(3.1, 0), (3.1, 1), (2.7, 1.4)], (50.4, 9, 26), (1, 0, 0), 24).part(cream, 40)]
    parts += [turned([(0.6, 0), (0.6, 6.2)], (x, y, 0), UP, 10).part("#d9d4c4", 40) for x, y in ((2.5, 4), (2.5, 17))]
    parts += [pipe([(17.6, 15.2, 30), (17.6, 15.2, 31)], 0.3, 6).part("#5d6368", 60)]
    return model("Husqvarna 500 Computer", 52, 20, 31, parts)


def cushion(wide, deep, thick, place, seed, puff=2.2, corner=7):
    outline = np.array(rounded(0, 0, wide, deep, corner, 4))
    middle = np.array([wide / 2, deep / 2])
    dice = np.random.default_rng(seed)
    waves = dice.uniform(0, 2 * np.pi, 6)

    def ring(shrink, height):
        points = middle + (outline - middle) * (1 - shrink)
        dips = 0.35 * np.sin(points[:, 0] / 7 + waves[0]) * np.sin(points[:, 1] / 9 + waves[1]) + 0.3 * np.sin(points[:, 0] / 13 + points[:, 1] / 11 + waves[2])
        return [place(a, b, height + dip * (0.4 + 2.2 * min(shrink, 0.45))) for (a, b), dip in zip(points, dips)]

    side = 0.015
    rings = [ring(0.5, -puff * 0.4), ring(side, 0), ring(-0.006, thick * 0.3), ring(-0.006, thick * 0.7), ring(side, thick), ring(0.1, thick + puff * 0.55), ring(0.28, thick + puff * 0.9), ring(0.55, thick + puff)]
    mesh = Mesh()
    up = np.cross(np.subtract(place(1, 0, 0), place(0, 0, 0)), np.subtract(place(0, 1, 0), place(0, 0, 0)))
    flip = up @ np.subtract(place(0, 0, 1), place(0, 0, 0)) < 0
    base = mesh.add(rings, closed=True, flip=flip)
    count = len(outline)
    mesh.cap(base, count, len(rings) - 1, np.mean(rings[-1], 0), up=not flip)
    seams = []
    for row in (1, 4):
        path = np.array(rings[row])
        away = unit(path - path.mean(0))
        up = unit(np.array(rings[4]).mean(0) - np.array(rings[1]).mean(0))
        cord = Mesh()
        cord.add([[p + (a * np.cos(t) + up * np.sin(t)) * 0.55 for p, a in zip(path, away)] for t in np.linspace(-0.6 * np.pi, 0.6 * np.pi, 4)], closed=True, flip=flip)
        seams.append(cord)
    return mesh, seams


def sofa():
    w, d, arm = 225, 96, 21
    seat = (w - 2 * arm) / 2
    fabric = {"texture": "fabric"}
    shade = "#75716b"
    parts = []
    for x in (arm - 0.5, arm + seat + 0.3):
        parts.append(brick(x, 6, 1, seat + 0.2, d - 9, 27, 2, 0.9).part("#7b7771", 40, **fabric))
    parts.append(brick(0.5, 0, 1, w - 1, 20, 66, 5, 2.5).part("#7d7973", 50, **fabric))
    for x in (0, w - arm):
        parts.append(brick(x, 1, 1, arm, d - 2, 57, 5.5, 2.6, "y").part("#817d77", 50, **fabric))
    lean = np.radians(12)
    for i, x in enumerate((arm + 0.4, arm + seat + 0.4)):
        size = seat - 0.8
        flat = lambda a, b, t, x=x: (x + a, 25 + b, 28.6 + t)
        upright = lambda a, b, t, x=x: (x + a, 22 + t * np.cos(lean) - b * np.sin(lean), 44 + b * np.cos(lean) + t * np.sin(lean))
        for place, deep, thick, puff, corner, seed in ((flat, d - 25.5, 13, 2.6, 7, 3 + i), (upright, 34, 15, 4.2, 6, 11 + i)):
            body, seams = cushion(size, deep, thick, place, seed, puff, corner)
            parts.append(body.part("#85817b", 60, **fabric))
            parts += [seam.part(shade, 60, **fabric) for seam in seams]
    return model("sofa", w, d, 80, parts)


def coat_rack(drawn):
    w, d, pipe_color = 101, 38, "#17181b"
    edge = smooth([(w, 30), (88, 30.5), (74, 32.5), (58, 36), (44, 38), (28, 37.5), (12, 36), (0, 36)], 26)
    edge[:, 1] += 0.4 * np.sin(edge[:, 0] / 5.3) + 0.2 * np.sin(edge[:, 0] / 2.9)
    edge[:, 1] = np.minimum(edge[:, 1], d)
    back = [(0, 0), (w, 0)]
    outline = np.array([*back, *edge])
    lip = np.where(outline[:, 1] > 20, 1.0, 0)
    dice = np.random.default_rng(4)
    rough = dice.uniform(-0.15, 0.15, len(outline))
    levels = [(188, 1.5), (189.2, 0.4), (190.6, 0.7), (192.2, 0.2), (193, 1)]
    rings = np.array([[(x, y - lip[i] * max(0, inset + rough[i] * (1 + k % 2)), z) for i, (x, y) in enumerate(outline)] for k, (z, inset) in enumerate(levels)])
    board = Mesh()
    base = board.add(rings, closed=True)
    board.cap(base, len(outline), len(levels) - 1, (50, 16, 193))
    board.cap(base, len(outline), 0, (50, 16, 188), up=False)
    views = [
        (View((0, d + 0.5, 195), (w, 0, 0), (0, -d - 0.5, 0), (664, 842, 360, 136)), 4),
        (View((0, 40, 187.9), (w, 0, 0), (0, 0, 5.2), (0, 968, 660, 56)), 14),
        (View((-1, 0, 187.9), (0, d, 0), (0, 0, 5.2), (664, 980, 180, 40)), 3),
    ]

    def paint(where, normal):
        color = grain(where[:, [2, 1, 0]] * (1, 1, 0.6), "#d6ad72", "#b07f45", 2, 3.4)
        rim = np.interp(where[:, 0], edge[::-1, 0], edge[::-1, 1])
        bark = np.clip((where[:, 1] - rim + 2.2) / 2.2, 0, 1) * (where[:, 1] > 20)
        color *= (1 - 0.28 * bark * cloud(where, 1.6, 7))[:, None]
        for x, y, r in ((22, 12, 1.5), (63, 21, 1.1), (84, 9, 1.3)):
            far = np.hypot(where[:, 0] - x, (where[:, 1] - y) * 1.8) / r
            color *= (1 - 0.55 * np.exp(-(far**2)) - 0.12 * np.exp(-((far - 1.8) ** 2) * 3))[:, None]
        ends = np.abs(normal[:, 0]) > 0.7
        rings_seen = 0.5 + 0.5 * np.sin(np.hypot(where[:, 1] - 16, (where[:, 2] - 178) * 1.3) * 3.2)
        color[ends] = (rgb("#cfa468") * (1 - 0.22 * rings_seen[:, None]))[ends]
        return color

    prints = []
    for view, depth in views:
        view.draw(drawn, board, paint, least=0.1)
        prints.append(view.print(NAME, drawn, depth))
    metal = []
    rod = lambda a, b, r=1.7: metal.append(pipe([a, tuple(np.mean([a, b], 0)), b], r, 14))
    collar = lambda at, axis, long, r=2.35: metal.append(turned([(r - 0.3, -long / 2), (r, -long / 2 + 0.3), (r, long / 2 - 0.3), (r - 0.3, long / 2)], at, axis, 16))
    flange = lambda at, axis: metal.append(turned([(4.4, 0), (4.4, 0.6), (4.1, 0.8), (2.5, 0.9), (2.4, 3.4), (2.2, 3.6)], at, axis, 20))
    rail = 173.5
    rod((8, 28, 0), (8, 28, 188))
    flange((8, 28, 0), UP)
    for x, y in ((8, 28), (8, 8), (94, 28)):
        flange((x, y, 188), (0, 0, -1))
    rod((8, 8, rail), (8, 8, 188))
    rod((94, 28, rail), (94, 28, 188))
    rod((8, 28, rail), (w, 28, rail))
    rod((8, 8, rail), (8, 28, rail))
    flange((w, 28, rail), (-1, 0, 0))
    for x, y, tall in ((8, 28, 7), (94, 28, 5), (8, 8, 4.6)):
        collar((x, y, rail + (0 if y == 28 and x == 8 else 1.2)), UP, tall)
    collar((11.2, 28, rail), (1, 0, 0), 3.4)
    collar((94, 28, rail), (1, 0, 0), 6.4)
    collar((8, 24.8, rail), FRONT, 3.4)
    collar((8, 9.2, rail), FRONT, 6.4)
    for at, axis in (((5.6, 28, rail), (-1, 0, 0)), ((8, 30.3, rail), FRONT), ((94, 30.3, rail), FRONT)):
        metal.append(turned([(0.8, 0), (0.8, 0.6), (0.5, 0.7)], at, axis, 8))
    joined = Mesh()
    for piece in metal:
        base = len(joined.points)
        joined.points += piece.points
        joined.quads += [[base + corner for corner in quad] for quad in piece.quads]
        joined.triangles += [[base + corner for corner in face] for face in piece.triangles]
    return model("coat rack", w, d, 193, [board.part("#c79f6b", 40, prints=prints), joined.part(pipe_color, 50)])


def build():
    page, drawn = Page(NAME), sheet()
    models = {"power-supply": power_supply(page), "coffee-machine": senseo(page), "sewing-machine": sewing_machine(page), "sofa": sofa(), "coat-rack": coat_rack(drawn)}
    painted = Image.fromarray(drawn.round().astype(np.uint8), "RGBA")
    page.picture.paste(painted, (0, 0), painted)
    page.save()
    return models
