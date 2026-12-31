import json
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from models.office import box_rack
from models.parts import BIRCH, box, can
from models.stairs import cellar as pit

from .bake import FONTS, IMAGES, Mesh, curve, smooth
from .teddy import teddy

FINE = 3


class Page:
    def __init__(self, name):
        self.name = name
        self.picture = Image.new("RGBA", (1024, 1024))

    def art(self, place, size, clear=False):
        return Art(self, place, size, clear)

    def save(self):
        self.picture.save(IMAGES / self.name, quality=90, method=6, exact=True)


class Art:
    def __init__(self, page, place, size, clear=False):
        self.page, self.place, self.size = page, place, size
        self.wide, self.tall = place[2] * FINE, place[3] * FINE
        self.scale = np.array([self.wide / size[0], self.tall / size[1]])
        self.picture = Image.new("RGBA" if clear else "RGB", (self.wide, self.tall))
        self.draw = ImageDraw.Draw(self.picture, "RGBA")

    def spot(self, points):
        return [tuple(point) for point in np.asarray(points, float) * self.scale]

    def fill(self, x, y, w, h, color, round=0):
        corners = self.spot([(x, y), (x + w, y + h)])
        self.draw.rounded_rectangle([*corners[0], *corners[1]], round * self.scale[0], color)

    def shape(self, points, color):
        self.draw.polygon(self.spot(points), color)

    def line(self, points, wide, color):
        self.draw.line(self.spot(points), color, max(1, round(wide * self.scale[0])), "curve")

    def oval(self, x, y, r, color, tall=None):
        a, b = self.spot([(x - r, y - (tall or r)), (x + r, y + (tall or r))])
        self.draw.ellipse([*a, *b], color)

    def text(self, x, y, words, tall, color, font="arialbd.ttf", anchor="mm"):
        face = ImageFont.truetype(str(FONTS / font), max(4, round(tall * self.scale[1])))
        self.draw.text(self.spot([(x, y)])[0], words, color, font=face, anchor=anchor)

    def done(self, picture=None):
        small = (picture or self.picture).resize(self.place[2:], Image.LANCZOS)
        self.page.picture.paste(small, tuple(self.place[:2]))

    def print(self, at, across, up, depth):
        area = [round(value / 1024, 5) for value in self.place]
        return {"image": self.page.name, "at": at, "across": across, "up": up, "depth": depth, "area": area}


def block(mesh, x, y, z, w, d, h):
    ring = lambda depth: [(x, depth, z), (x + w, depth, z), (x + w, depth, z + h), (x, depth, z + h)]
    base = mesh.add([ring(y), ring(y + d)], closed=True, flip=True)
    mesh.quads.append([base + 7, base + 6, base + 5, base + 4])


def model(name, wide, deep, high, parts):
    return {"name": name, "size": {"width": wide, "depth": deep, "height": high}, "parts": parts}


BLUR = lambda picture, amount: picture.filter(ImageFilter.GaussianBlur(amount))
GRAY = lambda value, clear=255: (int(value), int(value * 0.975), int(value * 0.95), clear)


def cow(page):
    art = page.art((0, 0, 1024, 341), (1500, 500))
    dice = np.random.default_rng(5)
    unit = float(art.scale[0])
    art.fill(0, 0, 1500, 500, GRAY(112))
    for x, y, w, h, value in [
        (100, 40, 130, 40, 60), (60, 130, 90, 40, 50), (330, 40, 120, 40, 62), (480, 30, 120, 30, 130), (200, 180, 160, 30, 128),
        (330, 215, 70, 25, 70), (300, 270, 210, 28, 175), (70, 230, 120, 40, 85), (360, 315, 110, 26, 66), (430, 340, 40, 30, 62),
        (200, 365, 90, 30, 78), (330, 410, 170, 40, 138), (440, 460, 120, 40, 150), (120, 330, 90, 30, 120), (250, 100, 60, 40, 140),
        (900, 20, 120, 30, 105), (1000, 240, 90, 40, 140), (1020, 310, 90, 40, 62), (1100, 270, 120, 25, 150), (960, 420, 110, 60, 135),
        (1050, 380, 90, 30, 100), (1200, 330, 140, 60, 118), (1330, 300, 120, 40, 125), (1400, 400, 120, 50, 100), (1080, 180, 80, 40, 96),
    ]:
        art.oval(x, y, w, GRAY(value, 215), h)
    art.shape([(1010, 0), (1500, 0), (1500, 300), (1400, 262), (1290, 245), (1200, 215), (1120, 170), (1060, 90)], GRAY(38, 235))
    art.picture.paste(BLUR(art.picture, 16 * unit))
    art.draw = ImageDraw.Draw(art.picture, "RGBA")

    def strands(count, start, bend, end, wide, tones, clear=215):
        for _ in range(count):
            t, stray = dice.random(), dice.normal(0, 1, 6)
            at = lambda path, i: np.array([np.interp(t, np.linspace(0, 1, len(path)), [p[k] for p in path]) for k in range(2)]) + stray[i : i + 2] * 6
            path = smooth([at(start, 0), at(bend, 2), at(end, 4)], 12)
            art.line(path, dice.uniform(*wide), GRAY(dice.uniform(*tones), clear))

    def grass(count, low, high, tall, tones):
        for _ in range(count):
            x, height = dice.uniform(low, high), dice.uniform(*tall)
            lean = dice.normal(0, 18)
            art.line(smooth([(x, 505), (x + lean * 0.3, 505 - height * 0.5), (x + lean, 505 - height)], 8), dice.uniform(0.8, 2), GRAY(dice.uniform(*tones), 190))
            if dice.random() < 0.5:
                for step in range(5):
                    art.oval(x + lean * (1 - step * 0.09) + dice.normal(0, 3), 505 - height * (1 - step * 0.07), dice.uniform(1, 2.6), GRAY(dice.uniform(*tones) + 12, 200))

    grass(260, -10, 240, (40, 225), (55, 150))
    grass(60, 330, 460, (15, 60), (70, 160))
    grass(150, 1090, 1300, (30, 200), (75, 160))
    grass(170, 1180, 1500, (15, 110), (70, 190))

    def horn(path, sizes):
        spine = smooth(path, 60)
        reach = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(sizes)), sizes)
        along = np.gradient(spine, axis=0)
        aside = np.stack([-along[:, 1], along[:, 0]], 1) / np.linalg.norm(along, axis=1, keepdims=True)
        aside *= np.sign(aside[:, 1:]) + (aside[:, 1:] == 0)
        layer = Image.new("RGBA", art.picture.size)
        pen = ImageDraw.Draw(layer)
        for share in np.linspace(1, -1, 26):
            tone = 34 + 74 * max(0, 1 - ((share + 0.42) / 0.75) ** 2)
            for i in range(59):
                pen.line(art.spot([spine[i] + aside[i] * reach[i] * share, spine[i + 1] + aside[i + 1] * reach[i + 1] * share]), GRAY(tone * (0.97 + 0.05 * math.sin(i * 1.9))), max(2, int(reach[i] * 0.16 * unit)))
        art.picture.paste(layer, (0, 0), layer)
        art.draw = ImageDraw.Draw(art.picture, "RGBA")

    horn([(640, 84), (575, 98), (500, 112), (430, 137), (375, 152), (325, 132), (275, 88), (225, 45), (170, 20), (75, 9)], [24, 24, 24, 25, 26, 25, 21, 16, 10, 2])
    horn([(850, 58), (905, 70), (960, 85), (1030, 118), (1090, 148), (1140, 153), (1190, 125), (1250, 78), (1330, 38), (1440, 8)], [27, 27, 26, 28, 28, 26, 21, 15, 9, 2])

    art.shape(curve([(470, 140), (560, 90), (590, 200), (575, 270), (535, 240), (490, 205)]), GRAY(28))
    art.shape(curve([(890, 100), (985, 130), (1030, 150), (985, 215), (940, 260), (915, 330), (880, 330)]), GRAY(26))
    strands(60, [(475, 135), (565, 110)], [(490, 175), (565, 180)], [(515, 215), (570, 255)], (0.8, 2.2), (38, 100))
    strands(70, [(900, 110), (1015, 140)], [(910, 170), (985, 175)], [(905, 250), (960, 220)], (0.8, 2.2), (35, 105))
    art.shape(curve([(600, 60), (720, 14), (860, 30), (905, 100), (890, 250), (880, 340), (880, 505), (515, 505), (530, 330), (560, 230), (560, 130)]), GRAY(44))
    art.shape(curve([(640, 330), (760, 300), (850, 330), (835, 430), (820, 505), (632, 505), (628, 420)]), GRAY(70))
    strands(260, [(560, 240), (640, 300)], [(545, 350), (620, 400)], [(525, 500), (625, 490)], (0.8, 2), (26, 84))
    strands(200, [(880, 260), (850, 300)], [(880, 380), (850, 400)], [(870, 500), (830, 480)], (0.8, 2), (40, 110))
    strands(240, [(740, 200), (860, 250)], [(740, 320), (850, 350)], [(700, 415), (835, 440)], (0.9, 2.4), (90, 180))

    art.shape(curve([(640, 505), (636, 470), (650, 428), (690, 420), (730, 432), (780, 418), (806, 425), (824, 465), (815, 505)]), GRAY(150))
    art.shape(curve([(682, 424), (735, 434), (785, 420), (770, 455), (757, 490), (705, 490), (694, 460)]), GRAY(196))
    art.shape(curve([(662, 428), (690, 424), (704, 462), (688, 464), (672, 448)]), GRAY(26))
    art.shape(curve([(782, 422), (806, 428), (796, 452), (780, 466), (766, 460)]), GRAY(26))
    for _ in range(420):
        x, y = dice.uniform(645, 815), dice.uniform(465, 502)
        art.oval(x, y, dice.uniform(0.8, 1.8), GRAY(dice.uniform(110, 225), 110))
    strands(50, [(690, 402), (780, 400)], [(695, 414), (785, 410)], [(690, 426), (785, 420)], (1, 2.4), (24, 60))

    crown = [(640, 40), (700, 18), (760, 12), (830, 30), (880, 62)]
    pick = lambda path, share: np.array([np.interp(share, np.linspace(0, 1, len(path)), [p[k] for p in path]) for k in range(2)])

    def lock(root, far, sag, wide, tone, fine=9):
        root, far = np.array(root, float), np.array(far, float)
        spine = smooth([root, root * 0.62 + far * 0.38 + (sag, -12), root * 0.25 + far * 0.75 + (sag * 0.7, -4), far], 24)
        sway = np.sin(np.linspace(0, dice.uniform(3, 7), 24) + dice.uniform(0, 6)) * dice.uniform(1, 3.5)
        spine[:, 0] += sway
        taper = np.sin(np.linspace(0.5, 3.05, 24)) ** 0.7
        art.line(spine[:21] + (3, 3), wide * 0.55, GRAY(tone * 0.36))
        for share in dice.permutation(np.linspace(-1, 1, fine)):
            shade = tone * (0.62 + 0.42 * (1 - abs(share + 0.25))) + dice.normal(0, 9)
            path = spine + np.stack([share * wide / 2 * taper, share * 1.5 * taper], 1)
            art.line(path[: 24 - dice.integers(0, 5)], dice.uniform(1, 2), GRAY(np.clip(shade, 30, 236)))

    falls = [(552, 262), (575, 285), (600, 345), (640, 418), (700, 372), (765, 318), (830, 280), (892, 232)]
    for i in range(230):
        share = dice.random()
        lock(pick(crown, share) + dice.normal(0, 6, 2), pick(falls, share) + dice.normal(0, 24, 2), (share - 0.45) * 60, dice.uniform(6, 13), dice.uniform(80, 170))
    for i in range(110):
        share = dice.random()
        lock(pick(crown[1:], share) + dice.normal(0, 8, 2), pick([(585, 250), (612, 330), (650, 410), (735, 330), (838, 215), (893, 190)], share) + dice.normal(0, 14, 2), (share - 0.2) * 55, dice.uniform(4, 10), dice.uniform(130, 215))
    for i in range(70):
        share = dice.random()
        lock(pick(crown, share) + dice.normal(0, 5, 2), pick([(560, 170), (640, 190), (715, 220), (800, 180), (895, 160)], share) + dice.normal(0, 12, 2), (share - 0.5) * 40, dice.uniform(3, 7), dice.uniform(140, 225))
    small = BLUR(art.picture, 0.5 * FINE)
    grit = np.asarray(small, float) + dice.normal(0, 3, (art.tall, art.wide, 1))
    art.done(Image.fromarray(np.clip((grit - 100) * 1.1 + 104, 0, 255).astype(np.uint8)))
    canvas = Mesh()
    block(canvas, 0, 0, 0, 150, 3, 50)
    part = canvas.part("#3c3b3c", 30, prints=[art.print([0, 3.5, 0], [150, 0, 0], [0, 0, 50], 1)])
    return model("Highland cow painting", 150, 3, 50, [part])


UNIT = 2.1
PANEL, PLATES = 27.4, ((37.6, 12.2), (22.6, 4.2), (17.6, 4.8), (0.2, 10.6))
START, TOP, LOW, TALL = 1.1, 27, 11, 6.4
COVER, FITTED = 12.8, 19.2
BREAKERS, LARGE, BELL = 0, 4, 9


def fuse_sheet(page):
    art = page.art((0, 345, 316, 217), (PANEL, FITTED))
    art.fill(0, 0, PANEL, FITTED, "#1b1e21")
    art.fill(0.3, 0.2, 26.8, 0.12, "#33373b")
    for x in (1.2, 21):
        art.fill(x, 6, 5.2, 3, "#e9eae6", 0.2)
        for i in range(4):
            for j in range(3):
                art.oval(x + 0.9 + i * 0.75, 6.8 + j * 0.7, 0.12, "#c4c7c4")
        art.fill(x + 4.2, 6.6, 0.35, 1.8, "#55595c", 0.15)

    def breaker(slot, units=1):
        x, y, w = START + slot * UNIT, COVER, units * UNIT
        art.fill(x, y, w, TALL, "#dfe1df")
        art.fill(x + 0.15, y + 0.2, w - 0.3, 0.75, "#25292c")
        art.text(x + w / 2, y + 0.58, "EMAT", 0.55, "#eef0f0")
        art.fill(x + 0.25, y + 1.2, w - 0.5, 0.9, "#8c9296")
        art.fill(x + 0.2, y + 2.05, w - 0.4, 1.9, "#aeb3b5")
        for i in range(4):
            art.fill(x + 0.3, y + 4.5 + i * 0.42, (w - 0.6) * (0.95, 0.7, 0.85, 0.5)[i], 0.16, "#6d7377")

    for slot in range(4):
        breaker(BREAKERS + slot)
    breaker(LARGE, 2)
    breaker(LARGE + 2, 3)
    bell = START + BELL * UNIT
    art.fill(bell, COVER, 2 * UNIT, TALL, "#f3f4f2")
    for i, share in enumerate((0.8, 0.6, 0.7)):
        art.fill(bell + 0.4, COVER + 1 + i * 0.6, share * 3.6, 0.2, "#7e858a")
    art.line([(bell + 0.6, COVER + 4.5), (bell + 1.4, COVER + 3.8), (bell + 2.2, COVER + 4.5), (bell + 3.4, COVER + 3.8)], 0.12, "#7e858a")
    art.done()

    note = page.art((320, 345, 111, 132), (9.6, 11.4))
    note.fill(0, 0, 9.6, 11.4, "#f1efe9")
    note.fill(0, 0, 9.6, 1.5, "#c8322f")
    note.text(4.8, 0.75, "230 VOLT ROOK/HITTEMELDER", 0.58, "#ffffff")
    note.text(0.6, 2.1, "VERWIJDEREN MELDER", 0.6, "#c8322f", anchor="lm")
    for i, share in enumerate((4.6, 4.2, 4.7, 3.9, 4.4)):
        note.fill(0.6, 2.9 + i * 0.62, share, 0.2, "#cf6a66")
    for r in (1.7, 1.3):
        note.oval(7.4, 4.4, r, "#c8322f", r * 0.5)
        note.oval(7.4, 4.4, r - 0.14, "#f1efe9", r * 0.5 - 0.14)
    for i in range(5):
        note.fill(0.5, 7.1 + i * 0.8, 8.6, 0.09, "#c8322f")
    for x in (0.5, 3.3, 6.2, 9.02):
        note.fill(x, 7.1, 0.09, 3.2, "#c8322f")
    note.done()
    return art, note


def cut(art, x, y, wide, tall, to, flipped=False):
    left, top, w, h = art.place
    area = [left + x / art.size[0] * w, top + y / art.size[1] * h, wide / art.size[0] * w, tall / art.size[1] * h]
    number = lambda *values: [round(value, 3) for value in values]
    spot, across, up = number(to[0], 14.6, to[1]), number(wide, 0, 0), [0, 0, tall]
    if flipped:
        spot, across, up = number(to[0] + wide, 14.6, to[1] + tall), number(-wide, 0, 0), [0, 0, -tall]
    entry = {**art.print(spot, across, up, 3), "area": [round(value / 1024, 5) for value in area]}
    return {**entry, "mirror": True} if flipped else entry


def fuse_box(page):
    high = 50
    sheet, note = fuse_sheet(page)
    case, latches, rail, blanks, bell, black, red, sticker = (Mesh() for _ in range(8))
    ends = []
    for side in (0, 28):
        block(case, side, 0, 0, PANEL, 11.4, high)
        for z, tall in PLATES:
            block(case, side + 0.3, 11.4, z, 26.8, 0.6, tall)
        for x in (1.2, 21):
            for z in (2.2, 41):
                block(latches, side + x, 12, z, 5.2, 0.35, 3)
        for z in (TOP, LOW):
            block(rail, side + START, 11.4, z, 12 * UNIT, 0.8, TALL)
        ends += [cut(sheet, 0, 0, PANEL, 12, (side, high - 12)), cut(sheet, 0, 3.8, PANEL, 8, (side, 0), True)]

    fields = [
        (0, range(8, 12), range(1, 10), [(0, 4, TOP, BREAKERS), (4, 4, TOP, BREAKERS), (0, 1, LOW, BREAKERS)]),
        (28, range(8), range(7), [(8, 4, TOP, BREAKERS), (7, 5, LOW, LARGE)]),
    ]
    row = lambda x, z, first, units: cut(sheet, START + first * UNIT, COVER, units * UNIT, TALL, (x, z))
    lifted = []
    for side, upper, lower, fitted in fields:
        for z, slots in ((TOP, upper), (LOW, lower)):
            for slot in slots:
                block(blanks, side + START + slot * UNIT + 0.05, 12.2, z, UNIT - 0.1, 0.2, TALL)
        mesh, prints = Mesh(), []
        for slot, units, z, first in fitted:
            at = side + START + slot * UNIT
            prints.append(row(at, z, first, units))
            sizes = ((0, 2, 1, black), (2, 3, 3, red)) if first == LARGE else [(i, 1, 1, black) for i in range(units)]
            for step, wide, held, grip in sizes:
                x = at + step * UNIT
                block(grip, x + 0.35, 12.9, z + 2.7, held * UNIT - 0.7, 1.2, 1.2)
                block(mesh, x + 0.08, 12.2, z, wide * UNIT - 0.16, 0.7, TALL)
        lifted.append(mesh.part("#dfe1df", 30, prints=prints))
    ring = START + 10 * UNIT
    block(bell, ring + 0.05, 12.2, LOW, 2 * UNIT - 0.1, 0.2, TALL)
    block(sticker, 10, 12, 38, 9.6, 0.05, 11.4)
    parts = [
        {"box": [55, 10, 49.4], "position": [0.2, 0.2, 0.3], "color": "#060708"},
        case.part("#1b1e21", 30, prints=ends),
        latches.part("#dfe1df", 30, prints=ends),
        rail.part("#a4a8a8", 30),
        blanks.part("#e8e9e6", 30),
        *lifted,
        bell.part("#f3f4f2", 30, prints=[row(ring, LOW, BELL, 2)]),
        sticker.part("#f1efe9", 30, prints=[cut(note, 0, 0, 9.6, 11.4, (10, 38))]),
        black.part("#17191c", 30),
        red.part("#cf2f2a", 30),
    ]
    return model("Fuse box", 55.4, 14.3, high, parts)


ROWS = [
    (0.55, 0.85, [("Esc", 1), *((f"F{i}", 1) for i in range(1, 13)), ("Prt", 1), ("Del", 1)]),
    (1.55, 1.75, [("`", 1), *((c, 1) for c in "1234567890-="), ("Backspace", 2)]),
    (3.45, 1.75, [("Tab", 1.5), *((c, 1) for c in "QWERTYUIOP[]"), ("Enter", 1.5)]),
    (5.35, 1.75, [("Caps", 1.75), *((c, 1) for c in "ASDFGHJKL;'"), ("\\", 1), ("", 1.25)]),
    (7.25, 1.75, [("Shift", 2.25), *((c, 1) for c in "ZXCVBNM,./"), ("Shift", 2.75)]),
    (9.15, 1.75, [("Ctrl", 1.25), ("Fn", 1), ("", 1), ("Alt", 1), ("", 5), ("Alt", 1), ("Ctrl", 1), ("<", 1.25), ("^", 1.25), (">", 1.25)]),
]


def keyboard(page):
    art = page.art((645, 345, 379, 257), (31, 21))
    art.fill(0, 0, 31, 21, "#4c5055")
    art.fill(1.3, 0.35, 28.4, 10.75, "#2c2f33", 0.4)
    art.fill(0, 11.75, 31, 0.3, "#24272a")
    art.fill(9.1, 12.9, 12.8, 7.5, "#5a5f64", 0.3)
    art.fill(9.2, 13, 12.6, 7.3, "#50555a", 0.3)
    keys = Mesh()
    for y, tall, row in ROWS:
        x = 1.5
        for word, units in row:
            wide = units * 1.867
            art.fill(x + 0.07, y, wide - 0.14, tall, "#1b1d20", 0.2)
            art.fill(x + 0.16, y + 0.06, wide - 0.32, tall - 0.2, "#25282b", 0.18)
            if word:
                art.text(x + wide / 2, y + tall / 2, word, 0.45 if len(word) > 1 else 0.85, "#d7dadc", "arial.ttf")
            corners = [(x + 0.07, y), (x + wide - 0.07, y), (x + wide - 0.07, y + tall), (x + 0.07, y + tall)]
            base = keys.add([[(a, b, 0.55) for a, b in corners], [(a, b, 0.75) for a, b in corners]], closed=True)
            keys.quads.append([base + 4, base + 5, base + 6, base + 7])
            x += wide
    square = 1.5 + 2 * 1.867 + 1.867 * 1.25 - 0.93
    for a in (-0.27, 0.05):
        for b in (-0.27, 0.05):
            art.fill(square + a, 10.02 + b, 0.24, 0.24, "#d7dadc")
    art.done()
    seen = art.print([0, 21, 1.2], [31, 0, 0], [0, -21, 0], 1.5)
    slab = Mesh()
    outline = curve([(0, 0), (31, 0), (31, 21), (0, 21)], 0)
    edge = lambda inset, z: [(x + (inset if x < 1 else -inset), y + (inset if y < 1 else -inset), z) for x, y in outline]
    base = slab.add([edge(0.15, 0), edge(0, 0.15), edge(0, 0.45), edge(0.15, 0.6)], closed=True)
    slab.quads.append([base + 12, base + 13, base + 14, base + 15])
    return model("Zenbook keyboard", 31, 21, 0.85, [slab.part("#4c5055", 40, prints=[seen]), keys.part("#1b1d20", 30, prints=[seen])])


MAT, PALE = "#1b5248", "#d3e2da"
OVALS = [(10, 5), (12, 6), (15, 7), (17, 9), (20, 10), (25, 12), (30, 13), (33, 15), (35, 18), (38, 20), (40, 22), (42, 24), (45, 25), (48, 28), *((size, size - 20) for size in range(50, 55))]


class Mat:
    def __init__(self, art):
        self.art = art

    def at(self, x, y):
        return x + 1, 59 - y

    def line(self, *points, wide=0.075):
        self.art.line([self.at(*point) for point in points], wide, PALE)

    def text(self, x, y, words, tall=0.62):
        self.art.text(*self.at(x, y), words, tall, PALE)

    def oval(self, x, y, wide, deep):
        x, y = self.at(x, y)
        self.art.oval(x, y, wide / 2, PALE, deep / 2)
        self.art.oval(x, y, wide / 2 - 0.09, MAT, deep / 2 - 0.09)

    def spread(self, sizes, left, right):
        gap = (right - left - sum(sizes)) / (len(sizes) - 1)
        for size in sizes:
            yield left + size / 2
            left += size + gap

    def grid(self):
        for i in range(89):
            self.line((i, 0), (i, 58), wide=0.055)
            for y in (-0.5, 58.45):
                self.text(i, y, str(i), 0.5)
        for i in range(59):
            self.line((0, i), (88, i), wide=0.055)
            for x in (-0.5, 88.5):
                self.text(x, i, str(i), 0.5)

    def protractor(self):
        x, y = 15, 5
        for turn in (30, 45, 60, 75):
            slope = math.tan(math.radians(turn))
            if turn > 30:
                self.line((x - y / slope, 0), (x + 53 / slope, 58))
            if turn < 75:
                self.line((0, y + x * slope), (x + y / slope, 0))
        for reach, tick in ((14, 0.3), (5.6, 0.22)):
            self.line(*((x + reach * math.cos(math.radians(a)), y + reach * math.sin(math.radians(a))) for a in range(0, 181, 3)))
            for a in range(181):
                long = tick * (2 if a % 10 == 0 else 1.5 if a % 5 == 0 else 1)
                self.line(*((x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for r in (reach, reach - long)), wide=0.04)
        for a, b, words in ((8.4, 8.3, 30), (9.4, 9.5, 45), (11.4, 10.2, 60), (15.4, 11.6, 90), (17.4, 11.2, 75), (18.7, 10.4, 60), (20.4, 9.5, 45)):
            self.text(a, b, f"{words}°", 0.7)

    def arcs(self):
        for i, size in enumerate((90, *range(100, 301, 20))):
            reach, top = size / 2, 37 + i
            path = [(x, top - reach + math.sqrt(reach**2 - (x - 45) ** 2)) for x in np.linspace(max(0, 45 - math.sqrt(reach**2 - (reach - top + 35) ** 2)), min(88, 45 + math.sqrt(reach**2 - (reach - top + 35) ** 2)), 60)]
            self.line(*path)
            self.text(44.4, top + 0.15, str(size), 0.7)

    def hexagons(self):
        x, y = 35.25, 22.2
        for size in range(150, 0, -20):
            corners = [(x + size / 20 * math.sin(math.radians(60 * i)), y + size / 20 * math.cos(math.radians(60 * i))) for i in range(7)]
            self.art.shape([self.at(*corner) for corner in corners], MAT)
            self.line(*corners, corners[1])
        for size in range(10, 151, 20):
            self.text(x, y - max(0, size / 20 - 0.5), str(size), 0.7)

    def shapes(self):
        for first, last, top in ((10, 25, 30), (35, 26, 27), (43, 36, 23), (50, 44, 18)):
            step = 1 if last > first else -1
            sizes = [size / 10 for size in range(first, last + step, step)]
            for x, size in zip(self.spread(sizes, 47.1, 86.95), sizes):
                self.oval(x, top - size / 2, size, size)
                self.text(x, top - size / 2, str(round(size * 10)), 0.7)
        for first, last, low in ((10, 21, 9), (30, 22, 4)):
            step = 1 if last > first else -1
            sizes = [size / 10 for size in range(first, last + step, step)]
            for x, size in zip(self.spread(sizes, 47.15, 86.9), sizes):
                corners = [(x - size / 2, low), (x, low + size * 0.866), (x + size / 2, low)]
                self.art.shape([self.at(*corner) for corner in corners], MAT)
                self.line(*corners, corners[0], corners[1])
                self.text(x, low + size * 0.3, str(round(size * 10)), 0.6)
        for x, (wide, deep) in zip(self.spread([wide / 10 for wide, _ in OVALS], 5.45, 87.9), OVALS):
            self.oval(x, 57 - deep / 20, wide / 10, deep / 10)
            self.text(x, 57 - deep / 20, f"{wide}*{deep}mm", min(0.55, wide / 50))
        large = [(size, size - 20) for size in range(65, 54, -1)]
        for x, (wide, deep) in zip(self.spread([wide / 10 for wide, _ in large], 4.75, 87.85), large):
            self.oval(x, 49.8 + deep / 20, wide / 10, deep / 10)
            self.text(x, 49.8 + deep / 20, f"{wide}*{deep}mm", 0.55)
        self.art.fill(1.06, 1.06, 4.9, 2.88, MAT)
        self.text(2.5, 56.9, "Cutting Mat", 0.75)
        self.text(2.5, 55.9, "Size: 90x60cm", 0.6)


def mat(page):
    art = page.art((0, 0, 1016, 678), (90, 60))
    art.fill(0, 0, 90, 60, MAT)
    drawn = Mat(art)
    for draw in (drawn.grid, drawn.protractor, drawn.arcs, drawn.hexagons, drawn.shapes):
        draw()
    art.done()
    sheet = {"box": [90, 60, 0.3], "position": [32.6, 15, 74], "color": MAT}
    return {**sheet, "prints": [art.print([32.6, 75, 74.8], [90, 0, 0], [0, -60, 0], 1)]}


def cabinet(page, x, z, place, mixed, seed):
    wide, high, front = 52, 37, 15.4
    dice = np.random.default_rng(seed)
    art = page.art(place, (wide, high))
    art.fill(0, 0, wide, high, "#24357c")
    art.fill(0.15, 0.15, wide - 0.3, high - 0.3, "#2a3e90", 0.5)
    fronts, rim = Mesh(), Mesh()
    cell = (6.35, 4.475)

    def label(x, y, w, h):
        art.fill(x, y, w, h, "#eff0ed")
        art.shape([(x + 0.25, y + h * 0.55), (x + 0.7, y + 0.2), (x + 1.25, y + h * 0.45), (x + 0.8, y + h * 0.85)], dice.choice(["#3a3d41", "#7b7f83", "#17181a", "#9a6a3a"]))
        art.fill(x + 1.5, y + h * 0.35, max(0.3, w - 1.9), 0.16, "#54585c")
        art.fill(x + 1.5, y + h * 0.62, max(0.2, w - 2.4), 0.16, "#54585c")

    def drawer(left, low, w, h):
        a, b = 0.6 + left + 0.22, high - 0.6 - low - h + 0.2
        w, h = w - 0.44, h - 0.4
        art.fill(a, b, w, h, "#aeb7be", 0.25)
        art.fill(a + 0.22, b + 0.22, w - 0.44, h - 0.44, "#6d767e", 0.2)
        for _ in range(int(w * 2.2)):
            u, v = dice.uniform(a + 0.5, a + w - 1.6), dice.uniform(b + h * 0.35, b + h - 0.9)
            tone = dice.choice(["#59626a", "#7f8890", "#8a6f52", "#4b535b", "#93999d"])
            art.fill(u, v, dice.uniform(0.3, 1.2), dice.uniform(0.15, 0.5), tone)
        grip = 3 if w < 8 else w * 0.62
        top = b + h * 0.52
        arch = curve([(a + w / 2 - grip / 2, b + h, 1), (a + w / 2 - grip / 2 + 0.25, top), (a + w / 2 + grip / 2 - 0.25, top), (a + w / 2 + grip / 2, b + h, 1)])
        art.line([*arch, arch[0]], 0.28, "#c2cad0")
        art.shape(arch, "#1b1f24")
        many = 1 if w > 8 or dice.random() < 0.7 else 2
        size = 2.7 if many == 1 else 2.35
        for i in range(many):
            label(a + w / 2 - many * size / 2 + i * (size + 0.1), b + 0.45, size, 1.25)
        block(fronts, x + a, front - 0.9, z + high - b - h, w, 0.9, h)

    if mixed:
        for i in range(8):
            for j in range(4):
                drawer(i * cell[0], (4 + j) * cell[1], cell[0], cell[1])
        for i in range(4):
            drawer(i * 2 * cell[0], 2 * cell[1], 2 * cell[0], 2 * cell[1])
        for i in range(2):
            drawer(i * 4 * cell[0], 0, 4 * cell[0], 2 * cell[1])
    else:
        for i in range(8):
            for j in range(8):
                drawer(i * cell[0], j * cell[1], cell[0], cell[1])
    art.done()
    print_ = art.print([x, front + 0.5, z], [wide, 0, 0], [0, 0, high], 3)
    block(rim, x, 12, z, wide, 2.7, high)
    return [box(x + 0.5, 1, z + 0.4, wide - 1, 11, high - 0.8, "#1b1c20"), rim.part("#2a3e90", 30, prints=[print_]), fronts.part("#8b959e", 30, prints=[print_])]


def desk(page, cutting):
    w, d = 140, 75
    parts = [
        box(0, 0, 70, w, d, 3.6, BIRCH, texture="birch"),
        box(0, 0, 0, 4, d, 70, BIRCH, texture="birch"),
        box(w - 4, 0, 0, 4, d, 70, BIRCH, texture="birch"),
        box(4, 2, 40, w - 8, 2, 30, BIRCH, texture="birch"),
        box(0.2, 0.2, 73.6, w - 0.4, d - 0.4, 0.4, "#d4e6da", alpha=0.28),
        mat(cutting),
    ]
    parts += cabinet(page, 33, 74, (0, 580, 341, 243), True, 1)
    parts += cabinet(page, 86, 74, (341, 580, 341, 243), True, 2)
    parts += cabinet(page, 33, 111, (682, 580, 341, 243), False, 3)
    parts += box_rack(0.5, 74) + box_rack(0.5, 103)
    return model("IKEA MIKAEL desk", w, d, 148, parts)


GOODS = [
    ("burritos", 5, 11, 26, 127, "#6f9b35", "#e9e4d3", "#c2342c"), ("pasta", 17, 13, 19, 159.6, "#e06a24", "#f4ead2", "#2c4a34"),
    ("pancakes", 5, 15, 15, 159.6, "#6f9b35", "#e9e4d3", "#d9a441"), ("hagelslag", 49, 8, 17, 159.6, "#c2342c", "#f7efe6", "#5a3524"),
    ("flakes", 60, 11, 16, 159.6, "#b32a32", "#f3ead6", "#8a5a30"), ("mints", 80, 10, 20, 159.6, "#22407c", "#f2ede0", "#d8b45a"),
    ("tabs", 22, 8, 17, 124.6, "#28408c", "#dfe6f2", "#7da4d8"), ("rinse", 33, 6, 16, 124.6, "#2f58a8", "#e8eef5", "#f0d25a"),
    ("muesli", 78, 17, 21, 124.6, "#7a3b22", "#cfe07a", "#c98a45"),
]


def cellar(page):
    base = json.loads(json.dumps(pit()))["parts"]
    parts = list(base)
    wall = 98.2
    slots = iter([(4 + 102 * i, 828 + 98 * j, 98, 94) for j in range(2) for i in range(10)])
    for name, y, wide, tall, z, color, pale, accent in GOODS:
        z = 159.6 if z > 126 else z
        art = page.art(next(slots), (wide, tall))
        art.fill(0, 0, wide, tall, color)
        art.fill(wide * 0.08, tall * 0.08, wide * 0.84, tall * 0.26, pale, wide * 0.08)
        art.text(wide / 2, tall * 0.21, name.upper(), min(tall * 0.13, wide / len(name) * 1.35), color)
        art.oval(wide / 2, tall * 0.66, wide * 0.34, pale)
        art.oval(wide / 2, tall * 0.66, wide * 0.28, accent)
        art.oval(wide * 0.44, tall * 0.63, wide * 0.1, pale)
        art.done()
        x, deep = 72 if y != 5 or name != "burritos" else 84, 6 if tall > 14 else 9
        part = {"box": [deep, wide, tall], "position": [x, y, z], "color": color}
        parts.append({**part, "prints": [art.print([x - 0.5, y, z], [0, wide, 0], [0, 0, tall], 1)]})
    jar = lambda x, y, z, r, h, color, lid: [can(x, y, z, r, h, color), can(x, y, z + h, r * 0.96, 1.4, lid)]
    parts += jar(74, 34, 159.6, 4, 9, "#7c8a35", "#c9a34a") + jar(82, 34, 159.6, 4, 12, "#b0402f", "#c9a34a") + jar(74, 44, 159.6, 3.2, 14, "#2d6fb4", "#e8eef2")
    parts += jar(74, 72, 159.6, 5, 10, "#e47a2c", "#f1efe9") + jar(90, 72, 159.6, 4, 14, "#e9d9b0", "#c2342c")
    parts += jar(74, 10, 124.6, 4, 19, "#d4d65a", "#c2342c") + jar(83, 12, 124.6, 4, 19, "#d4d65a", "#c2342c") + jar(75, 44, 124.6, 5.5, 10, "#eef0ee", "#f7f7f4")
    parts += jar(76, 56, 124.6, 5.5, 10, "#f1f0ec", "#f1f0ec") + jar(76, 56, 135.8, 5.5, 10, "#f1f0ec", "#f1f0ec") + jar(76, 68, 124.6, 5.5, 10, "#f1f0ec", "#f1f0ec")
    parts += jar(76, 103, 124.6, 3.4, 9, "#b9c4c4", "#c2342c") + jar(77, 112, 124.6, 3.4, 9, "#c4cccc", "#b9bdbd") + jar(77, 122, 124.6, 3.6, 17, "#a8322c", "#f1f0ec")

    for row in range(3):
        for i in range(2):
            for j in range(3):
                x, y, z = 72 + 9 * i, 12 + 9 * j, 0.6 + 34 * row
                parts += [can(x, y, z, 4.3, 22, "#2a1713"), can(x, y, z + 9, 4.4, 8, "#b8242a"), can(x, y, z + 22, 4.2, 7, "#2a1713", 0.35), can(x, y, z + 29, 1.6, 2, "#c2242a")]
    crate = page.art(next(slots), (40, 28))
    crate.fill(0, 0, 40, 28, "#d99a26")
    for i in range(4):
        crate.fill(1.5, 2 + i * 1.6, 37, 0.7, "#b87d17", 0.3)
    crate.fill(12, 8.8, 16, 4.6, "#6b4a12", 1.5)
    crate.fill(5, 15, 30, 9, "#efe3c2", 0.8)
    crate.text(20, 19.5, "KORDAAT", 4.4, "#2c3a5c", "ariblk.ttf")
    crate.done()
    for row in range(2):
        z = 0.6 + 28.6 * row
        shell = [box(66, 46, z, 1.6, 40, 28, "#d99a26"), box(94.4, 46, z, 1.6, 40, 28, "#d99a26"), box(67.6, 46, z, 26.8, 1.6, 28, "#d99a26"), box(67.6, 84.4, z, 26.8, 1.6, 28, "#d99a26"), box(67.6, 47.6, z, 26.8, 36.8, 1.5, "#b87d17")]
        shell[0]["prints"] = [crate.print([65.5, 46, z], [0, 40, 0], [0, 0, 28], 1)]
        parts += shell
    for i in range(4):
        for j in range(6):
            x, y = 71.4 + 6.4 * i, 50.5 + 6.2 * j
            parts += [can(x, y, 31, 2.8, 17, "#4a2a16"), can(x, y, 48, 2.7, 6, "#4a2a16", 0.45), can(x, y, 54, 1.3, 1, "#c9a34a")]
    return model("Cellar", 99, 197, 185.6, parts)


def build():
    pictures, supplies, cutting = Page("fittings.webp"), Page("desk.webp"), Page("mat.webp")
    models = {"highland-cow": cow(pictures), "fuse-box": fuse_box(pictures), "keyboard": keyboard(pictures), "ikea-mikael-desk": desk(supplies, cutting), "cellar": cellar(supplies)}
    face, chest = (645, 610, 379, 302), (645, 915, 124, 107)
    drawn, models["teddy"] = teddy(pictures.name, face, chest)
    for x, y, wide, tall in (face, chest):
        patch = Image.fromarray(drawn[y : y + tall, x : x + wide].round().astype(np.uint8), "RGBA")
        pictures.picture.paste(patch, (x, y))
    pictures.save()
    supplies.save()
    cutting.save()
    return models
