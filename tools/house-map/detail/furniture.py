import numpy as np
from PIL import Image, ImageDraw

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


CASE = "#1d1e21"


def supply_display(page):
    art = page.art((0, 0, 224, 112), (8, 4))
    art.fill(0, 0, 8, 4, "#3a3d42")
    art.fill(0.5, 0.4, 7, 3.2, "#07080b", 0.15)
    art.fill(0.7, 0.6, 4.6, 2.8, "#0d1018", 0.1)
    art.oval(6.45, 2.9, 0.48, "#d8ab2a")
    art.oval(6.45, 2.9, 0.28, "#2a2410")
    art.text(6.45, 2.9, "I", 0.4, "#d8ab2a")
    art.done()
    return art


def supply_meter(page):
    art = page.art((226, 0, 130, 70), (4.6, 2.5))
    art.fill(0, 0, 4.6, 2.5, "#0c0d0f")
    art.fill(0.4, 0.35, 3.8, 1.8, "#170608")
    for line, unit_name in ((0.8, "V"), (1.65, "A")):
        for digit in range(3):
            art.text(0.95 + 0.75 * digit, line, "8", 0.85, "#4a1116", "arialbd.ttf")
        art.text(3.7, line, unit_name, 0.5, "#dfe2e5")
    art.done()
    return art


def supply_switch(page):
    art = page.art((358, 0, 40, 60), (1.3, 1.95))
    art.fill(0, 0, 1.3, 1.95, "#0a0b0c")
    art.fill(0.2, 0.25, 0.9, 1.45, "#26282b", 0.08)
    art.oval(0.65, 0.6, 0.2, "#e3e5e8")
    art.oval(0.65, 0.6, 0.13, "#26282b")
    art.line([(0.65, 1.1), (0.65, 1.5)], 0.08, "#e3e5e8")
    art.done()
    return art


def supply_ports(page):
    art = page.art((400, 0, 100, 100), (3.44, 3.44))
    art.fill(0, 0, 3.44, 3.44, "#0f1012")
    art.oval(1.72, 1.72, 1.42, "#17181b")
    for y in (1.17, 1.87):
        art.fill(1.17, y, 1.1, 0.48, "#c9cdd1", 0.05)
        art.fill(1.27, y + 0.2, 0.9, 0.2, "#2a2c2f")
    for y in (0.67, 2.82):
        art.text(1.72, y, "5V 2.1A", 0.42, "#b9bdc2", "arial.ttf")
    art.done()
    return art


def supply_fuse(page):
    art = page.art((502, 0, 34, 34), (1.1, 1.1))
    art.fill(0, 0, 1.1, 1.1, "#0c0d0f")
    art.text(0.55, 0.55, "FUSE", 0.4, "#7d8187", "arial.ttf")
    art.done()
    return art


def supply_inlet(page):
    art = page.art((538, 0, 138, 68), (5.3, 2.6))
    art.fill(0, 0, 5.3, 2.6, "#0d0e10")
    art.shape([(1.2, 0.8), (1.8, 0.2), (3.5, 0.2), (4.1, 0.8), (4.1, 2.3), (1.2, 2.3)], "#020203")
    for x, y in ((2.65, 0.7), (2, 1.4), (3.3, 1.4)):
        art.fill(x - 0.08, y, 0.16, 0.6, "#aeb2b7")
    for x in (0.4, 4.9):
        art.oval(x, 1.3, 0.22, "#3a3d42")
    art.done()
    return art


def slots(art, starts, wide, inside):
    inside()
    window = Image.new("L", art.picture.size)
    draw = ImageDraw.Draw(window)
    for x in starts:
        spots = art.spot([(x, 0), (x + wide, art.size[1])])
        draw.rounded_rectangle([*spots[0], *spots[1]], wide / 2 * art.scale[0], 255)
    small = [picture.resize(art.place[2:], Image.LANCZOS) for picture in (art.picture.convert("RGB"), window)]
    small[0].putalpha(small[1])
    art.page.picture.paste(small[0], tuple(art.place[:2]))
    return art


def supply_fan(page):
    wide, tall = 7.38, 6.8
    art = page.art((0, 114, 177, 164), (wide, tall))

    def fan():
        art.fill(0, 0, wide, tall, "#08090a")
        for r, tone in ((3.2, "#9a9ea3"), (2.95, "#08090a"), (2.3, "#9a9ea3"), (2.05, "#08090a"), (1.35, "#c9ccd0"), (1.1, "#e2e4e6")):
            art.oval(wide / 2, tall / 2, r, tone)

    return slots(art, [0.87 * i for i in range(9)], 0.42, fan)


def supply_vents(page, place, details):
    wide, tall = (13.4, 5) if details else (4.98, 2.9)
    art = page.art(place, (wide, tall))

    def inside():
        art.fill(0, 0, wide, tall, "#050506")
        for i in range(3, 7):
            for k in range(11):
                art.oval(0.24 + 0.82 * i, 0.45 + 0.42 * k, 0.15, "#6d7176")
        for i in range(7):
            art.line([(7.74 + 0.82 * i, 1.1 + 0.5 * (i % 3)), (7.74 + 0.82 * i, 3.3 + 0.3 * (i % 4))], 0.3, "#3d4147")

    if details:
        return slots(art, [0.82 * i for i in range(7)] + [7.5 + 0.82 * i for i in range(7)], 0.48, inside)
    return slots(art, [0.76 * i for i in range(7)], 0.42, lambda: art.fill(0, 0, wide, tall, "#050506"))


def supply_lines(page):
    art = page.art((0, 280, 16, 152), (16, 152))
    art.fill(0, 0, 16, 152, CASE)
    for row in range(38):
        art.fill(0, 4 * row, 16, 1, "#26272b")
    art.done()
    return {"at": [9.75, 8, 1.2], "axis": [0, 0, 11.4], "from": [1, 0, 0], "turn": 360, "image": NAME, "area": [round(value / 1024, 5) for value in (4, 280, 8, 152)]}


def power_supply(page):
    w, high, face = 19.5, 14, 15.8
    ahead = lambda art, x, z, a, b: art.print([round(x, 3), face + 2, round(z, 3)], [a, 0, 0], [0, 0, b], 3)
    behind = lambda art, x, z, a, b: art.print([round(x + a, 3), -1, round(z, 3)], [-a, 0, 0], [0, 0, b], 2)
    display, meter, switch, ports, fuse, inlet = (draw(page) for draw in (supply_display, supply_meter, supply_switch, supply_ports, supply_fuse, supply_inlet))
    fan = behind(supply_fan(page), 9.42, 1.8, 7.38, 6.8)
    small, large = supply_vents(page, (180, 114, 120, 70), False), supply_vents(page, (302, 114, 322, 120), True)
    prints = [supply_lines(page), fan, small.print([-1, 1.4, 1.9], [0, 4.98, 0], [0, 0, 2.9], 2), large.print([20.5, 15, 2.5], [0, -13.4, 0], [0, 0, 5], 2)]
    parts = [brick(0, 0, z, w, 16, tall, 1.2, 0.35).part(OAK, 40, texture="wood") for z, tall in ((0, 1.2), (12.6, 1.4))]
    parts.append(brick(0.3, 0.2, 1.1, w - 0.6, face - 0.2, 11.6, 0.9, 0.05).part(CASE, 40, prints=prints))
    raised = [(display, 0.9, 7.9, 8, 4, 0.35), *((meter, x, 5, 4.6, 2.5, 0.3) for x in (1.1, 6.8, 12.5)), *((switch, x - 0.65, z, 1.3, 1.95, 0.45) for x, z in ((13.45, 9.05), (5.35, 2.25), (11.05, 2.25), (16.75, 2.25)))]
    parts += [brick(x, face - 0.1, z, a, proud + 0.1, b, 0.15, 0.12, "y", 1).part("#15161a", 30, prints=[ahead(art, x, z, a, b)]) for art, x, z, a, b, proud in raised]
    parts += [brick(7, -0.2, 9.2, 1.6, 0.5, 2.4, 0.15, 0.1, "y", 1).part("#15161a", 30, prints=[behind(switch, 7, 9.2, 1.6, 2.4)])]
    rim = [(1.4, 10.3), (2.4, 9), (5.7, 9), (6.7, 10.3), (5.7, 11.6), (2.4, 11.6)]
    parts += [extruded(rim, lambda a, b, t: (a, t, b), [(-0.15, 0.1), (-0.05, 0), (0.3, 0)], (4.05, 10.3)).part("#0d0e10", 30, prints=[behind(inlet, 1.4, 9, 5.3, 2.6)])]
    parts += [turned([(0.8, 0), (0.8, 1.1), (0.7, 1.2)], (7.35, face + 0.2, 10.75), FRONT, 18).part("#c9ccd0", 40)]
    parts += [turned([(1.72, 0), (1.72, 0.3), (1.5, 0.4)], (16.6, face, 9.7), FRONT, 24).part("#0f1012", 40, prints=[ahead(ports, 14.88, 7.98, 3.44, 3.44)])]
    for x, z in ((10.2, 10.9), (2, 3.9), (7.7, 3.9), (13.3, 3.9)):
        for left, tone in ((x, "#e8402c"), (x + 1.75, "#24262a")):
            parts.append(turned([(0.45, 0), (0.45, 0.5), (0.62, 0.55), (0.62, 1.9), (0.55, 2)], (left, face, z), FRONT, 12).part(tone, 40))
            parts.append(turned([(0.3, 0), (0.3, 0.02)], (left, face + 2, z), FRONT, 8).part("#1c0806"))
        parts.append(turned([(0.55, 0), (0.55, 0.55), (0.45, 0.65)], (x + 0.9, face, z - 1.45), FRONT, 12).part("#0c0d0f", 40, prints=[ahead(fuse, x + 0.35, z - 2, 1.1, 1.1)]))
    screw = [(0.32, 0), (0.32, 0.04), (0.18, 0.05)]
    for y, z in ((2.6, 11.8), (13.4, 11.8)):
        parts.append(turned(screw, (0.3, y, z), (-1, 0, 0), 10).part("#08090a", 40))
    for y, z in ((13.4, 11.8), (2.6, 11.8), (11.9, 8.2), (14, 2), (10.1, 2), (7.9, 7.3), (1.6, 7.3), (7.9, 2.6), (1.6, 2.6)):
        parts.append(turned(screw, (w - 0.3, y, z), (1, 0, 0), 10).part("#08090a", 40))
    parts += [turned([(1.05, 0), (1.05, 0.25), (0.85, 0.3)], (0.3, 4.8, 10.2), (-1, 0, 0), 20).part("#0b0c0e", 40), turned([(0.75, 0.2), (0.75, 0.6), (0.6, 0.65)], (0.3, 4.8, 10.2), (-1, 0, 0), 20).part("#4b4e53", 40)]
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


def sewing_panel(page):
    art = page.art((0, 572, 490, 85), (38.6, 6.7))
    art.fill(0, 0, 38.6, 4.4, "#14191b")
    art.fill(0.6, 0.4, 37.4, 1.2, "#232b2d")
    for x, wide in ((2, 1.4), (18, 9), (31, 3.5)):
        art.fill(x, 0.8, wide, 2.8, "#2b3a34")
    for y in (1.2, 1.8, 2.4, 3):
        art.line([(18.4, y), (26.6, y)], 0.12, "#41584c")
    art.fill(0, 4.4, 38.6, 2.3, "#2a2c48")
    art.text(6.2, 5.45, "Husqvarna", 1.25, "#f2f0e8")
    art.oval(2, 5.45, 0.45, "#f2f0e8")
    art.oval(2, 5.45, 0.25, "#2a2c48")
    art.text(27.2, 5.45, "500", 1.05, "#f2f0e8")
    art.text(32.3, 5.45, "COMPUTER", 1.05, "#f2f0e8", "ariali.ttf")
    art.line([(10.5, 5.45), (25.4, 5.45)], 0.12, "#c9c7d2")
    art.done()
    return art.print([12, 21, 21.7], [38.6, 0, 0], [0, 0, 6.7], 6)


def sewing_keys(page):
    art = page.art((492, 572, 148, 142), (11.6, 11.2))
    art.fill(0, 0, 11.6, 11.2, "#322f5e")
    art.fill(2.6, 0.8, 6.4, 2.2, "#6f7a68", 0.1)
    art.fill(2.9, 1.1, 5.8, 1.6, "#87937d")
    art.line([(0.9, 2.8), (1.3, 2.2), (1.8, 2.8), (1.8, 3.6)], 0.25, "#e8b93c")
    for i in range(7):
        art.fill(2.3 + 1.2 * i, 3.5, 0.95, 0.75, "#55528a", 0.15)
    for y in (1.2, 2.3):
        art.fill(9.8, y, 1.2, 0.7, "#55528a", 0.15)
    signs = "123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ+-=/"
    for row in range(4):
        for column in range(9):
            x, y = 0.55 + 1.2 * column, 5 + 1.35 * row
            art.fill(x, y, 0.95, 1.05, "#7d7bab", 0.12)
            art.text(x + 0.47, y + 0.52, signs[row * 9 + column], 0.75, "#f3f2fa", "arial.ttf")
    art.text(5.8, 10.75, "QUILTING          ORNAMENTS", 0.5, "#d9a9b8", "arial.ttf")
    art.done()
    return art.print([38, 21, 9.8], [11.6, 0, 0], [0, 0, 11.2], 6)


def sewing_rule(page):
    art = page.art((0, 660, 464, 12), (36.5, 0.9))
    art.fill(0, 0, 36.5, 0.9, "#6b3345")
    for i in range(73):
        art.line([(0.3 + 0.5 * i, 0), (0.3 + 0.5 * i, 0.4 if i % 2 else 0.6)], 0.08, "#efe4e6")
    art.done()
    return art.print([12.5, 21, 1.5], [36.5, 0, 0], [0, 0, 0.9], 6)


def sewing_plate(page):
    art = page.art((0, 680, 40, 66), (4.8, 8))
    art.fill(0, 0, 4.8, 8, "#b4b9bd")
    art.fill(0.6, 4, 3.6, 3.6, "#8c9296", 0.2)
    art.oval(2.4, 5.8, 1.15, "#4fa06a")
    art.oval(2.4, 5.8, 0.45, "#20352a")
    for x in (1.5, 2.2, 2.9):
        art.fill(x, 1, 0.35, 2.2, "#5d6368")
    art.done()
    return art.print([12.4, 14, 9.5], [4.8, 0, 0], [0, -8, 0], 2.5)


def sewing_machine(page):
    cream, line = "#ebe7da", "#b5b0a0"
    groove = lambda x, y, z, wide, deep, color=line: box(round(x, 2), round(y, 2), z, round(wide, 2), round(deep, 2), 0.03, color)
    parts = [
        brick(12, 1.5, 0, 38, 16, 6.4, 1, 0.3).part(cream, 40, prints=[sewing_rule(page)]),
        brick(0, 1, 6.2, 37, 19, 2.4, 1.6, 0.35).part(cream, 40, prints=[sewing_plate(page)]),
        brick(36.6, 1, 6, 13.6, 16.6, 16, 0.8, 0.15).part(cream, 40, prints=[sewing_keys(page)]),
        brick(12, 1, 21.4, 38.6, 16.8, 9.2, 1.3, 0.35, "x").part(cream, 40, prints=[sewing_panel(page)]),
    ]
    for x, reach in ((15.4, 7), (22, 9), (43, 9)):
        far = 17 - reach
        parts += [groove(x, far, 30.6, 0.12, 16.4 - far), groove(x + 1.6, far, 30.6, 0.12, 16.4 - far), groove(x, far, 30.6, 1.72, 0.12)]
    parts += [groove(17.2, 12, 30.6, 0.6, 4, "#33363a"), groove(12.4, 10.6, 30.6, 37.8, 0.1, "#c9c4b4")]
    parts += [groove(11.8, 1.4, 8.6, 0.12, 13), groove(11.8, 14.4, 8.6, 24.7, 0.12)]
    parts += [groove(17.6 + 0.6 * i, 14.4, 8.6, 0.08, 0.5 if i % 5 else 1.1, "#a39e8f") for i in range(30)]
    head = extruded(rounded(12.2, 3, 8.6, 13.6, 1.2), lambda a, b, t: (a, b, t), [(15.6, 1.6), (17.4, 0.6), (21.6, 0)], (16.5, 9.8))
    parts += [head.part(cream, 40)]
    parts += [pipe([(14.8, 9, 16), (14.8, 9, 11.8)], 0.42, 8).part("#b4b9bd", 60), pipe([(14.8, 9, 12), (14.8, 9, 9)], 0.12, 5).part("#d5d9dc", 60)]
    parts += [brick(14.1, 7.4, 8.8, 1.4, 3.6, 0.35, 0.3, 0.1).part("#b4b9bd", 40), brick(17.6, 8.4, 14.4, 0.5, 0.9, 4.4, 0.2, 0.1).part("#33363a", 40)]
    parts += [turned([(3.1, 0), (3.1, 1), (2.7, 1.4)], (50.4, 9, 26), (1, 0, 0), 24).part(cream, 40)]
    parts += [turned([(0.6, 0), (0.6, 6.2)], (x, y, 0), UP, 10).part("#d9d4c4", 40) for x, y in ((2.5, 4), (2.5, 17))]
    parts += [pipe([(17.6, 15.2, 30), (17.6, 15.2, 31)], 0.3, 6).part("#5d6368", 60)]
    return model("Husqvarna 500 Computer", 52, 20, 31, parts)


LINEN, WELT = "#988c7d", "#7c705f"


def outline_of(wide, deep, corner):
    sharp = np.array(rounded(0, 0, wide, deep, corner, 5))
    points = []
    for i, (here, there) in enumerate(zip(sharp, np.roll(sharp, -1, 0))):
        points += [here] if i % 6 < 5 else [here + (there - here) * share for share in np.linspace(0, 1, 9)[:-1]]
    return np.array(points)


def cushion(wide, deep, thick, place, seed, puff, corner, slump=0.0):
    outline, middle = outline_of(wide, deep, corner), np.array([wide / 2, deep / 2])
    dice = np.random.default_rng(seed)
    corners = np.array([(0, 0), (wide, 0), (0, deep), (wide, deep)])
    creases = [(corners[i % 4], dice.uniform(0.25, 1.3), dice.uniform(12, 26), dice.uniform(0.35, 0.8)) for i in range(12)]
    waves = dice.uniform(0, 2 * np.pi, 4)

    def folds(points):
        total = 0.45 * np.sin(points[:, 0] / 8 + waves[0]) * np.sin(points[:, 1] / 10 + waves[1]) + 0.35 * np.sin(points[:, 0] / 17 + points[:, 1] / 9 + waves[2])
        for start, angle, long, deepness in creases:
            toward = np.sign(middle - start) * (np.cos(angle), np.sin(angle))
            along, aside = (points - start) @ toward, (points - start) @ (-toward[1], toward[0])
            total -= deepness * np.exp(-((aside / 1.3) ** 2)) * np.exp(-(((along - long * 0.7) / (long * 0.45)) ** 2))
        return total

    def ring(shrink, height, loose):
        points = middle + (outline - middle) * (1 - shrink)
        rise = height + folds(points) * loose
        share = points[:, 0] / wide * 2 - 1
        drop = slump * (1 - np.abs(share) ** 2.2) * np.clip(points[:, 1] / deep, 0, 1) ** 3
        return [place(a, b - down, up) for (a, b), up, down in zip(points, rise, drop)]

    dome = [(0.035, 0.3), (0.09, 0.52), (0.17, 0.7), (0.28, 0.84), (0.42, 0.93), (0.6, 0.98), (0.8, 1)]
    rings = [ring(0.5, -puff * 0.3, 0), ring(0.012, 0, 0), ring(-0.012, thick * 0.3, 0.25), ring(-0.012, thick * 0.7, 0.25), ring(0.012, thick, 0.2)]
    rings += [ring(shrink, thick + puff * share, min(1, 0.4 + 2 * shrink)) for shrink, share in dome]
    mesh = Mesh()
    up = np.cross(np.subtract(place(1, 0, 0), place(0, 0, 0)), np.subtract(place(0, 1, 0), place(0, 0, 0)))
    flip = up @ np.subtract(place(0, 0, 1), place(0, 0, 0)) < 0
    base = mesh.add(rings, closed=True, flip=flip)
    mesh.cap(base, len(outline), len(rings) - 1, np.mean(rings[-1], 0), up=not flip)
    seams = []
    top = unit(np.mean(rings[4], 0) - np.mean(rings[1], 0))
    for row in (1, 4):
        path = np.array(rings[row])
        away = unit(path - path.mean(0))
        cord = Mesh()
        cord.add([[p + (a * np.cos(t) + top * np.sin(t)) * 0.5 for p, a in zip(path, away)] for t in np.linspace(-0.6 * np.pi, 0.6 * np.pi, 4)], closed=True, flip=flip)
        seams.append(cord)
    return mesh, seams


ARM = {"wide": 21, "high": 59, "round": 7.5}


def soft_ends(start, end):
    return [(start, 2.4), (start + 0.4, 1.1), (start + 1.4, 0.3), (start + 2.8, 0), (end - 2.8, 0), (end - 1.4, 0.3), (end - 0.4, 1.1), (end, 2.4)]


def sofa():
    w, d, arm = 225, 96, ARM["wide"]
    seat = (w - 2 * arm) / 2
    fabric = {"texture": "fabric"}
    parts = []
    for x in (arm - 1, arm + seat + 0.25):
        parts.append(brick(x, 6, 0.6, seat + 0.75, d - 8.2, 28, 1.2, 0.7).part(LINEN, 40, **fabric))
    for x in (0.6, w / 2 + 0.2):
        shape = rounded(x, 0.6, w / 2 - 0.8, 71, 5.5, 7)
        parts.append(extruded(shape, lambda a, b, t: (a, t, b), soft_ends(0, 19), (x + w / 4, 36)).part(LINEN, 50, **fabric))
    for x in (0, w - arm):
        shape = [(x + arm, 0.6), *rounded(x, 0.6, arm, ARM["high"], ARM["round"], 9)[10:30], (x, 0.6)]
        parts.append(extruded(shape, lambda a, b, t: (a, t, b), soft_ends(0, d - 1.4), (x + arm / 2, 30)).part(LINEN, 50, **fabric))
    lean = np.radians(13)
    for i, x in enumerate((arm + 0.2, arm + seat + 0.3)):
        size = seat - 0.5
        flat = lambda a, b, t, x=x: (x + a, 24 + b, 28.6 + t - 1.1 * (b / 70) ** 4)
        upright = lambda a, b, t, x=x: (x + a, 20.5 + t * np.cos(lean) - b * np.sin(lean) * 0.75, 43 + b * np.cos(lean) + t * np.sin(lean))
        for place, deep, thick, puff, corner, seed, slump in ((flat, d - 23.6, 12, 4.2, 6, 3 + i, 0), (upright, 38, 14, 6, 6.5, 11 + i, 3.6)):
            body, seams = cushion(size, deep, thick, place, seed, puff, corner, slump)
            parts.append(body.part(LINEN, 60, **fabric))
            parts += [seam.part(WELT, 60) for seam in seams]
    return model("sofa", w, d, 80, parts)


YELLOW, GREEN, BROWN = "#d8a01c", "#405749", "#51443a"


def pillow(at, yaw, lean, roll, color, seed, size=46, thick=9, rest=43.5):
    count = 19
    dice = np.random.default_rng(seed)
    yaw, lean, roll = np.radians([yaw, lean, roll])
    side = np.array([np.cos(yaw), -np.sin(yaw), 0])
    out = np.array([np.sin(yaw) * np.cos(lean), np.cos(yaw) * np.cos(lean), np.sin(lean)])
    tall = np.array([-np.sin(yaw) * np.sin(lean), -np.cos(yaw) * np.sin(lean), np.cos(lean)])
    side, tall = side * np.cos(roll) + tall * np.sin(roll), tall * np.cos(roll) - side * np.sin(roll)
    spread = np.sin(np.linspace(-1, 1, count) * np.pi / 2)
    u, v = np.meshgrid(spread, spread)
    bulge = ((1 - u**2) * (1 - v**2)) ** 0.42
    folds = np.zeros_like(u)
    for corner in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for _ in range(3):
            angle, long, deepness = dice.uniform(0.3, 1.25), dice.uniform(0.35, 0.8), dice.uniform(0.6, 1.5)
            toward = np.array([-corner[0] * np.cos(angle), -corner[1] * np.sin(angle)])
            along, aside = (u - corner[0]) * toward[0] + (v - corner[1]) * toward[1], (v - corner[1]) * toward[0] - (u - corner[0]) * toward[1]
            folds -= deepness * np.exp(-((aside / 0.09) ** 2)) * np.exp(-(((along - long * 0.8) / (long * 0.5)) ** 2))
    a, b = u * size / 2 * (1 - 0.07 * (1 - v**2)), v * size / 2 * (1 - 0.07 * (1 - u**2))
    b = b - 1.6 * (v > 0) * v * np.exp(-((u / 0.45) ** 2))
    sheets = [np.array(at)[None, None] + a[..., None] * side + b[..., None] * tall + (sign * thick * bulge + folds * np.minimum(1, bulge * 1.5))[..., None] * out for sign in (1, -1)]
    lift = rest - min(sheet[..., 2].min() for sheet in sheets)
    mesh = Mesh()
    for sheet, flip in zip(sheets, (True, False)):
        mesh.add([[(x, y, z + lift) for x, y, z in row] for row in sheet], flip=flip)
    parts = [mesh.part(color, 70, texture="fabric")]
    if color == BROWN:
        rim = np.concatenate([sheets[0][0, :-1], sheets[0][:-1, -1], sheets[0][-1, :0:-1], sheets[0][:0:-1, 0]]) + (0, 0, lift)
        parts.append(pipe([*rim, rim[0]], 0.45, 6).part("#39403d", 60))
    return parts


def cushions(name, *pillows, extra=()):
    parts = [part for seed, (x, y, yaw, lean, roll, color) in enumerate(pillows, 20) for part in pillow((x, y, 0), yaw, lean, roll, color, seed)]
    return model(name, 225, 96, 90, [*parts, *extra])


FLEECE = [(0, 8), (0.6, 15.5), (2.5, 19), (5, 19.6), (8, 19.3), (13, 17.8), (17, 17), (21, 18), (26, 20), (30, 19.8), (34, 17.4), (37, 15.6), (41, 15.7), (45, 16.8), (50, 17), (54, 15.6), (58, 13.4), (62, 11), (65, 9), (68, 5.6), (69.4, 1.5)]


def sheepskin():
    dice = np.random.default_rng(8)
    wide, high, bend = ARM["wide"], ARM["high"], ARM["round"] + 0.5
    turns = np.linspace(np.pi, np.pi / 2, 7)
    half = [(-0.8, 34), *[(bend - 0.8 + bend * np.cos(turn), high + 1.5 - bend + bend * np.sin(turn)) for turn in turns]]
    path = np.array([*half, *[(wide - x, z) for x, z in half[::-1]]])
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    middle = far[-1] / 2 - 2.5
    away, reach = np.array(FLEECE).T
    on = lambda aside: np.array([np.interp(middle + aside, far, path[:, axis]) for axis in (0, 1)])
    spot = lambda aside, back: (on(aside)[0], 94.8 - back, on(aside)[1])
    hide = Mesh()
    hide.add([[spot(share * width, back) for share in np.linspace(-1, 1, 25)] for back, width in FLEECE])
    shades = {"#4a3522": Mesh(), "#584029": Mesh(), "#654a30": Mesh(), "#735639": Mesh()}
    for back in np.arange(0.3, 69.4, 1.35):
        width = np.interp(back, away, reach)
        for aside in np.linspace(-width, width, max(2, round(width * 2 / 1.35))):
            here, behind = aside + dice.uniform(-0.8, 0.8), np.clip(back + dice.uniform(-0.8, 0.8), 0, 69.4)
            along = unit([*(on(here + 0.4) - on(here - 0.4)), 0])
            along = np.array([along[0], 0, along[1]])
            out = np.array([-along[2], 0, along[0]])
            rim = aside / width * (abs(aside) > width - 2.2)
            toward = 1.1 * (back < 3.5) - 0.9 * (back > 66)
            flow = 1.9 * np.sin(here / 7 + 1.3 * np.sin(behind / 9)) + 1.4 * np.sin(behind / 6 + here / 11) + dice.normal(0, 0.45)
            comb = out * 0.62 + along * (0.75 * np.sin(flow) + 0.9 * rim) + (0, 0.75 * np.cos(flow) + toward, dice.uniform(-0.4, -0.1))
            comb = unit(comb if comb @ out > 0.25 else comb + out * 0.6)
            aslant = unit(np.cross(comb, (0.3, 1, 0.2)))
            across = np.cross(comb, aslant)
            root = np.array(spot(here, behind))
            long, thick, spin = dice.uniform(3.6, 5.2), dice.uniform(0.95, 1.4), dice.uniform(0, 2)
            foot = [root + (aslant * np.cos(turn) + across * np.sin(turn)) * thick for turn in spin + np.arange(3) * 2 * np.pi / 3]
            light = 1.5 + 0.9 * np.sin(flow) + dice.normal(0, 0.6)
            tufts = list(shades.values())[int(np.clip(round(light), 0, 3))]
            base = len(tufts.points)
            tufts.points += [tuple(point) for point in (*foot, root + comb * long + (0, 0, -0.6))]
            tufts.triangles += [[base, base + 1, base + 3], [base + 1, base + 2, base + 3], [base + 2, base, base + 3]]
    return [hide.part("#3f2d1d", 60, lining=True), *[tufts.part(shade, 180) for shade, tufts in shades.items()]]


def wall_cushions():
    return cushions("Cushions of the wall sofa", (45, 50, 12, 16, 4, LINEN), (50, 68, 18, 22, -9, YELLOW), (157, 53, -8, 17, -4, GREEN), (191, 73, -60, 17, 5, LINEN))


def window_cushions():
    laid = [(37, 70, 58, 14, 5, YELLOW), (64, 49, 4, 17, -8, LINEN), (64, 68, 30, 24, 16, BROWN), (191, 63, -66, 14, -4, LINEN), (163, 58, -18, 20, 12, GREEN)]
    return cushions("Cushions and sheepskin of the window sofa", *laid, extra=sheepskin())


def armrest_tray():
    gap, long, drop = 0.25, 37, 22
    wide, radius = ARM["wide"] + 2 * gap, ARM["round"] + gap
    middle = wide / 2
    over = [(0, drop - radius - 16.4 + i * 1.8) for i in range(9)]
    turns = np.linspace(np.pi, np.pi / 2, 8)
    over += [(radius + radius * np.cos(t), drop - radius + radius * np.sin(t)) for t in turns]
    path = np.array(over + [(wide - x, z) for x, z in over[::-1]])
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    count = 34
    marks = np.linspace(0, far[-1], count + 1)
    slats = Mesh()
    for a, b in zip(marks, marks[1:]):
        ends = [np.array([np.interp(at, far, path[:, axis]) for axis in (0, 1)]) for at in (a + 0.12, b - 0.12)]
        out = unit([-(ends[1] - ends[0])[1], (ends[1] - ends[0])[0]])
        ring = [ends[0], ends[0] + out * 0.35 + (ends[1] - ends[0]) * 0.08, ends[1] + out * 0.35 - (ends[1] - ends[0]) * 0.08, ends[1]]
        base = slats.add([[(x, y, z) for x, z in ring] for y in (0, long)], closed=True)
        slats.cap(base, 4, 1, np.mean([(x, long, z) for x, z in ring], 0))
        slats.cap(base, 4, 0, np.mean([(x, 0, z) for x, z in ring], 0), up=False)
    cloth = Mesh()
    cloth.add([[(x, y, z) for y in (0.4, long - 0.4)] for x, z in path])
    return model("Rödeby armrest tray", wide, long, drop + 0.4, [slats.part("#222123", 30), cloth.part("#101011", 60, lining=True)])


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
    models = {"power-supply": power_supply(page), "coffee-machine": senseo(page), "sewing-machine": sewing_machine(page), "sofa": sofa(), "armrest-tray": armrest_tray(), "cushions-wall": wall_cushions(), "cushions-window": window_cushions(), "coat-rack": coat_rack(drawn)}
    painted = Image.fromarray(drawn.round().astype(np.uint8), "RGBA")
    page.picture.paste(painted, (0, 0), painted)
    page.save()
    return models
