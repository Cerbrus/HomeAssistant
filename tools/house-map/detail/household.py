import numpy as np
from PIL import Image

from models.decoration import FELT_HAT, FEATHER_HAT, LEATHER_HAT
from models.parts import WOODS, box
from models.storage import rack_contents, wall_rack

from .bake import Mesh, curve, rgb, sheet, smooth, unit
from .boots import cloud, noise
from .fittings import Page, model
from .pieces import framed, loft

NAME = "household.webp"
CHROME = {"light": "#eef1f3", "plain": "#b9bfc4", "dark": "#5a6066"}
WHITE, TAUPE, INK = "#f4f5f6", "#8a847c", "#101114"


def turned(profile, at=(0, 0, 0), axis=(0, 0, 1), around=20, reach=None, caps=True):
    axis = unit(axis)
    first = unit(np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (0, 1, 0)))
    second = np.cross(axis, first)
    turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
    grid = []
    for radius, along in profile:
        spokes = [first * np.cos(t) + second * np.sin(t) for t in turns]
        grid.append([np.array(at) + axis * along + spoke * (radius * (reach(spoke, radius) if reach else 1)) for spoke in spokes])
    mesh = Mesh()
    base = mesh.add(grid, closed=True)
    if caps:
        mesh.cap(base, around, len(grid) - 1, np.array(at) + axis * profile[-1][1])
        mesh.cap(base, around, 0, np.array(at) + axis * profile[0][1], up=False)
    return mesh


def pipe(path, sizes, around=16):
    path = np.array(path, float)
    sizes = np.array([0.01, *np.broadcast_to(sizes, len(path)), 0.01])
    path = np.vstack([path[0] - unit(path[1] - path[0]) * 0.01, path, path[-1] + unit(path[-1] - path[-2]) * 0.01])
    flat = np.linalg.svd(path - path.mean(0))[2][-1]
    along = unit(np.gradient(path, axis=0))
    side = unit(np.cross(along, flat))
    other = np.cross(along, side)
    turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
    mesh = Mesh()
    mesh.add([[p + (s * np.cos(t) + o * np.sin(t)) * r for t in turns] for p, s, o, r in zip(path, side, other, sizes)], closed=True)
    return mesh


def shiny(*tubes):
    shades = {name: Mesh() for name in CHROME}
    for mesh, around in tubes:
        points, normals = np.array(mesh.points), mesh.normals()
        rows = len(points) // around
        grid = normals[: rows * around].reshape(rows, around, 3)
        columns = (grid[1:-1] if rows > 2 else grid).mean(0)
        homes = {name: {} for name in CHROME}
        for corners, kind in [(face, "quads") for face in mesh.quads] + [(face, "triangles") for face in mesh.triangles]:
            column = corners[0] % around
            x, y, z = unit(columns[column] + columns[(column + 1) % around])
            glance = x * 0.75 + y * 0.66 - z * 0.25
            name = "light" if kind == "triangles" or glance > 0.86 or -0.62 < glance < -0.35 else "dark" if 0.12 < glance < 0.45 else "plain"
            home, shade = homes[name], shades[name]
            for corner in corners:
                if corner not in home:
                    home[corner] = len(shade.points)
                    shade.points.append(tuple(points[corner]))
            getattr(shade, kind).append([home[corner] for corner in corners])
    return [shade.part(CHROME[name], 60) for name, shade in shades.items() if shade.points]


def kitchen_tap():
    x, y, bend, top = 2.6, 11, 5.6, 21.5
    arc = [(x + bend - bend * np.cos(t), y, top + bend * np.sin(t)) for t in np.linspace(0, np.pi, 13)]
    neck = [(x, y, 9.5), (x, y, 16), *arc, (x + 2 * bend, y, 18)]
    body = turned([(2.6, 0), (2.6, 0.5), (2.15, 0.8), (2.1, 9.2), (1.8, 9.9), (1.15, 10.1)], (x, y, 0))
    barrel = turned([(1.5, 0), (1.5, 4.6), (1.3, 4.7), (1.3, 4.9), (1.5, 5), (1.5, 8), (1.3, 8.3)], (x, y, 5.5), (0, -1, 0))
    lever = pipe([(x, 3.6, 6.6), (x, 3.4, 10), (x - 0.1, 3.1, 14.2)], [0.42, 0.4, 0.5], 8)
    spout = turned([(1.25, 0), (1.25, 2.6)], (x + 2 * bend, y, 17.3))
    return model("kitchen tap", 15.2, 13.6, 28.3, shiny((body, 20), (pipe(neck, 1.1), 16), (barrel, 20), (lever, 8), (spout, 20)) + [turned([(0.8, 0), (0.8, 0.05)], (x + 2 * bend, y, 17.24), around=10).part("#26282b")])


def basin_tap():
    body = turned([(2.9, 0), (2.9, 0.5), (2.45, 0.7), (2.4, 13)], (3, 3, 0))
    seam = turned([(2.3, 12.9), (2.3, 13.4)], (3, 3, 0), caps=False)
    cap = turned([(2.5, 13.3), (2.55, 13.5), (2.55, 16.97)], (3, 3, 0))
    lid = turned([(2.5, 16.96), (2.5, 17)], (3, 3, 0))
    spout = pipe([(3, 4, 4.8), (3, 10, 4.8), (3, 16, 4.8)], [1.75, 1.7, 1.7])
    spout.points = [(x, y, z + (y - 4) * 0.32) for x, y, z in spout.points]
    end = turned([(1.5, 0), (1.5, 0.06)], (3, 16.01, 8.64), (0, 1, 0), 16)
    lever = pipe([(4.6, 4.4, 15), (8, 8, 15.6), (11, 11.2, 16)], [0.62, 0.5, 0.42], 8)
    outlet = turned([(1.2, 0), (1.2, 1)], (3, 14.6, 7.1), (0, 0.32, -1), 16)
    return model("basin tap", 6, 17, 17, shiny((body, 20), (cap, 20), (spout, 16), (lever, 8), (outlet, 16)) + [seam.part("#3b3f43"), lid.part("#868b90"), end.part("#26282b")])


def control_panel(page, place, washer):
    art = page.art(place, (61, 13))
    art.fill(0, 0, 61, 13, WHITE)
    art.fill(16, 0.1, 17, 0.9, "#c3c7ca", 0.3)
    if washer:
        art.shape([(0.6, 2), (35, 2), (35, 11.6), (22, 11.6), (10, 12.2), (0.6, 12.6)], TAUPE)
        art.shape([(0.6, 2), (35, 2), (35, 4.5), (0.6, 5.5)], "#9a948c")
    art.text(17, 5, "AEG", 2.4, "#17181a" if washer else "#2b2d30", "arialbd.ttf")
    art.text(17, 9.2, "8000 SERIES  |  " + ("LAVAMAT" if washer else "LAVATHERM"), 0.85, "#3a3834" if washer else "#777b80")
    art.fill(34, 2, 26.4, 8.2, INK, 0.4)
    art.oval(36.5, 6.1, 4.6, INK)
    for i, words in enumerate(("Eco 40-60", "Katoen", "Synthetica", "Fijne was", "Wol/Zijde", "Steam", "Outdoor") if washer else ("Eco", "Katoen", "Synthetica", "Mix", "Wol/Zijde", "Dons", "Outdoor")):
        art.text(42.4, 3 + i, words, 0.8, "#c9ccd0", "arial.ttf", "lm")
    art.fill(48.5, 3, 7, 3.6, "#1d1f24", 0.2)
    for x in (48.8, 51.2, 53.6, 56.6):
        for y in (7.6, 8.8):
            art.fill(x, y, 1.7, 0.35, "#8d9196")
    for y in (3.2, 4.6, 6):
        art.fill(56.6, y, 2.6, 0.35, "#8d9196")
    for x, tone in ((44, "#dcdfe2"), (49, "#dcdfe2"), (52.2, "#dcdfe2"), (56.2, "#a8a39c")):
        art.fill(x, 10.6, 2.5, 0.9, tone, 0.15)
        art.fill(x + 0.3, 11.8, 1.9, 0.25, "#6d7176")
    art.line([(0, 12.85), (61, 12.85)], 0.2, "#b7bbbf")
    art.done()
    return art.print([0, 66, 72], [61, 0, 0], [0, 0, 13], 2)


def window(page, place, radius, washer):
    art = page.art(place, (200, 200))
    art.fill(0, 0, 200, 200, "#0b0c0e")
    for step in range(20):
        art.oval(100, 100, 98 - 2.2 * step, f"#{12 + step:02x}{13 + step:02x}{16 + step:02x}")
    for row in range(-8, 9):
        for column in range(-8, 9):
            x, y = 100 + 8 * column + 4 * (row % 2), (92 if washer else 74) + 7 * row
            if np.hypot(x - 100, (y - (92 if washer else 74)) * 1.2) < 52:
                art.oval(x, y, 1.9, "#050506" if washer else "#070708")
                art.line([(x - 1.6, y + 1.8), (x + 1.6, y + 1.8)], 0.7, "#4a4f56")
    if washer:
        for turn in (90, 210, 330):
            a = np.radians(turn)
            art.line([(100 + 52 * np.cos(a), 92 + 46 * np.sin(a)), (100 + 76 * np.cos(a), 95 + 68 * np.sin(a))], 11, "#3c4148")
    else:
        art.shape([(38, 142), (162, 142), (152, 160), (48, 160)], "#59606a")
        art.line([(38, 142), (162, 142)], 2, "#9aa2ab")
    art.line([(30 + 9 * i, 66 - 40 * np.sin(np.pi * (i + 1.5) / 9) ** 0.7) for i in range(5)], 5, (190, 200, 210, 70))
    art.line([(150, 132), (138, 150), (122, 163)], 4, (190, 200, 210, 60))
    art.done()
    return art.print([30.5 - radius, 75, -radius], [2 * radius, 0, 0], [0, 0, 2 * radius], 14)


def door(z, r, color, glass):
    def handle(spoke, radius):
        turn = np.degrees(np.arctan2(spoke[2], spoke[0]))
        swell = np.interp(turn, [21, 25, 34, 66], [0, 1, 1, 0], 0, 0)
        return 1 + 0.13 * swell * (radius > r - 2)

    at, front = (30.5, 65, z), (0, 1, 0)
    ring = turned([(r, 0), (r, 1.6), (r - 0.5, 2.6), (r - 1.6, 3.1), (r - 4.6, 3.3), (r - 5.2, 2.9)], at, front, 60, handle, caps=False)
    rim = turned([(r - 5.1, 3), (r - 5.6, 3.2), (r - 8, 2.4)], at, front, 40, caps=False)
    pane = turned([(r - 7.5, 2.2), (r - 9.4, 3.4), (r - 12, 4.1), (3, 4.5)], at, front, 40)
    pane.triangles = pane.triangles[:40]
    glass["at"][2] += z
    return [ring.part(color, 40, lining=True), rim.part("#0d0e10", 50), pane.part("#15171a", 60, prints=[glass])]


def washer(page):
    art = page.art((706, 112, 110, 110), (13, 13))
    art.fill(0, 0, 13, 13, WHITE)
    art.oval(6.5, 6.5, 5.2, "#b4b8bc", 4.6)
    art.oval(6.5, 6.5, 5, "#eceef0", 4.4)
    art.oval(3.6, 5.5, 0.75, "#ffffff")
    art.line([(3, 5.9), (3.6, 6.3), (4.2, 5.9)], 0.2, "#c5c9cc")
    art.done()
    body = {**box(0, 0, 0, 61, 65, 85, WHITE), "prints": [control_panel(page, (0, 0, 512, 110), True), art.print([44.5, 66, 1.5], [13, 0, 0], [0, 0, 13], 2)]}
    knob = turned([(3.2, 0), (3.2, 1.9), (2.9, 2.2)], (36.5, 65, 78.9), (0, 1, 0), 24)
    parts = [body, knob.part("#a09a92", 40), *door(40, 24, TAUPE, window(page, (0, 112, 140, 140), 16, True))]
    return model("washing machine", 61, 65, 85, parts)


def dryer(page):
    art = page.art((284, 112, 420, 132), (53, 16.6))
    art.fill(0, 0, 53, 16.6, WHITE)
    art.line([(0.5, 16), (0.5, 1), (10, 1), (13, 2.2), (40, 2.2), (43, 1), (52.5, 1), (52.5, 16), (0.5, 16)], 0.16, "#aeb2b6")
    for i in range(56):
        art.fill(1.6 + i * 0.89, 11, 0.5, 4, "#5d6166", 0.2)
    art.done()
    body = {**box(0, 0, 0, 61, 65, 85, WHITE), "prints": [control_panel(page, (512, 0, 512, 110), False), art.print([4, 66, 1.5], [53, 0, 0], [0, 0, 16.6], 2)]}
    knob = turned([(3.2, 0), (3.2, 1.9), (2.9, 2.2)], (36.5, 65, 78.9), (0, 1, 0), 24)
    parts = [body, knob.part("#dfe1e3", 40), *door(43, 26, "#fbfbfb", window(page, (142, 112, 140, 140), 18, False))]
    return model("dryer", 61, 65, 85, parts)


def glass(at, profile, color, around=16, **more):
    return turned(profile, at, around=around).part(color, 50, **more)


def wrapped(art, at, low, high, reach):
    start = np.radians(90 + reach / 2)
    return {"image": NAME, "at": [*at[:2], at[2] + low], "axis": [0, 0, high - low], "from": [round(float(np.cos(start)), 4), round(float(np.sin(start)), 4), 0], "turn": reach, "area": [round(v / 1024, 5) for v in art.place]}


def stone_bottle(page, at):
    art = page.art((302, 256, 120, 160), (90, 120))
    art.fill(0, 0, 90, 120, "#a4522f")
    art.fill(6, 16, 78, 104, "#efdca6", 3)
    art.oval(45, 40, 39, "#efdca6", 36)
    for i, letter in enumerate("SCHROBBELER"):
        t = np.radians(-160 + 14 * i)
        art.text(45 + 32 * np.cos(t), 42 + 28 * np.sin(t), letter, 9, "#3a2a1c")
    art.oval(45, 48, 18, "#5e8494", 17)
    art.oval(43, 52, 11, "#f3efe6", 10)
    art.shape([(33, 44), (43, 32), (58, 36), (62, 48), (52, 44)], "#d9722e")
    for i, wide in enumerate((40, 52, 34, 50, 44)):
        art.fill(45 - wide / 2, 76 + 7 * i, wide, 2, "#7a6144")
    art.done()
    body = [(3.9, 0), (4.05, 0.4), (4.05, 17.5), (3.7, 19.8), (2.6, 21.8), (1.7, 23), (1.5, 25.6), (1.75, 25.8), (1.7, 26.3)]
    return [glass(at, body, "#a4522f", 20, prints=[wrapped(art, at, 3.5, 17.5, 150)]), glass(at, [(1.6, 26.2), (1.6, 27.8), (1.45, 28)], "#d8b45c", 12)]


def gold_bottle(page, at):
    art = page.art((424, 256, 110, 110), (80, 80))
    art.fill(0, 0, 80, 80, "#c5a24a")
    art.fill(4, 4, 72, 72, "#26180f", 3)
    art.fill(7, 7, 66, 66, "#dcb85c", 2)
    art.text(40, 23, "GOLD", 21, "#24160d", "ariblk.ttf")
    art.text(40, 44, "STRIKE", 18, "#24160d", "ariblk.ttf")
    art.oval(40, 63, 24, "#24160d", 7)
    art.oval(40, 63, 4, "#c2382c")
    art.done()
    body = [(3.2, 0), (3.35, 0.3), (3.35, 12), (3, 14), (1.7, 15.7), (1.25, 16.8), (1.2, 19)]
    return [glass(at, body, "#8f8152", prints=[wrapped(art, at, 2.2, 11.2, 150)]), glass(at, [(1.35, 18.9), (1.35, 21.8), (1.2, 22)], "#d4a93f", 12)]


def green_bottle(page, at):
    art = page.art((536, 256, 110, 100), (80, 73))
    art.fill(0, 0, 80, 73, "#0e3b2a")
    art.oval(40, 20, 13, "#c9a14a")
    art.oval(40, 20, 10.5, "#1c6a4a")
    art.fill(4, 38, 72, 20, "#e8e2cf", 2)
    art.text(40, 48, "LEVERINGS", 13, "#123c2b", "ariblk.ttf")
    art.fill(16, 63, 48, 3, "#c9a14a")
    art.done()
    body = [(3, 0), (3.2, 0.4), (3.2, 15.5), (2.7, 17.4), (1.4, 18.8), (1.15, 20), (1.15, 23.5)]
    return [glass(at, body, "#1b2a22", prints=[wrapped(art, at, 5, 15, 150)]), glass(at, [(1.3, 23.4), (1.3, 26.8), (1.15, 27)], "#d4a93f", 12)]


def pads_jar(page, at):
    art = page.art((648, 256, 160, 90), (100, 56))
    art.fill(0, 0, 100, 56, "#17181a")
    art.text(50, 19, "KOFFIE", 22, "#e4e4e0", "comic.ttf")
    art.text(50, 41, "PADS", 18, "#e4e4e0", "comic.ttf")
    art.done()
    return [
        glass(at, [(4.8, 0), (5, 0.4), (5, 11.4), (4.8, 11.7)], "#17181a", 20, prints=[wrapped(art, at, 2.6, 8.8, 130)]),
        glass(at, [(5.05, 11.6), (5.15, 11.9), (5.15, 12.7), (4.8, 13)], "#0e0f10", 20),
    ]


def cups(at):
    profile = [(2.3, 0), (2.6, 0.3), (3.5, 5), (3.6, 6.6), (3.35, 6.6), (3.2, 5)]
    upper = [(3.6, 6.7), (3.5, 8), (2.7, 12.4), (2.2, 12.8)]
    return [glass(at, profile, "#ececea", 18), glass(at, upper, "#f3f3f0", 18)]


def oval_ring(x, y, z, wide, deep, count=20):
    turns = np.linspace(0, 2 * np.pi, count, endpoint=False)
    bow = lambda value: np.sign(value) * np.abs(value) ** 0.55
    return np.stack([x + wide * bow(np.cos(turns)), y + deep * bow(np.sin(turns)), np.full(count, z)], 1)


def canister(page, x, floor, high, place, color, spots, straws=False):
    art = page.art(place, (8, high))
    dice = np.random.default_rng(int(x * 10))
    art.fill(0, 0, 8, high, color)
    if straws:
        for _ in range(110):
            a = dice.uniform(0, 8)
            art.line([(a, 0), (a + dice.normal(0, 0.9), high)], 0.12, str(dice.choice(spots)))
    else:
        for _ in range(int(high * 70)):
            art.oval(dice.uniform(0, 8), dice.uniform(0, high), dice.uniform(0.08, 0.22), str(dice.choice(spots)))
    art.done()
    rings = lambda levels: [oval_ring(x, 13, floor + z, 4 - inset, 9 - inset) for z, inset in levels]
    food = loft(rings([(0.3, 0.6), (0.8, 0.3), (high, 0.3)]))
    clear = loft(rings([(high, 0.1), (25.4, 0)]), top=False, bottom=False)
    lid = loft(rings([(25.3, -0.15), (27.2, -0.15), (27.8, 0.3)]))
    face = art.print([x - 4, 24, floor], [8, 0, 0], [0, 0, high], 12)
    return [food.part(color, 40, prints=[face]), clear.part("#dfe6ea", 40, alpha=0.28), lid.part("#efece2", 40)]


def rack(page):
    floor = 2.5
    frame = [{**part, **({"texture": WOODS[part["color"]]} if part["color"] in WOODS else {})} for part in wall_rack()["parts"][: -len(rack_contents(floor))]]
    parts = canister(page, 8.5, floor, 7.5, (810, 256, 60, 60), "#8a6a48", ["#b08a5c", "#5f432a", "#d0b083", "#3f2b1c"])
    parts += canister(page, 17.5, floor, 16.5, (872, 256, 60, 124), "#e3d9c0", ["#f4eedd", "#cdbf9d", "#ece2ca"])
    parts += canister(page, 26.3, floor, 21.5, (934, 256, 60, 160), "#dca63f", ["#f0c05c", "#b9812a", "#e2ab46"], True)
    parts += [box(30.8, 4, floor, 2.8, 18, 28, "#141517"), box(30.9, 22, floor + 15, 2.6, 0.2, 12, "#f1f1ee")]
    parts += green_bottle(page, (94.5, 12, floor)) + stone_bottle(page, (102.8, 14, floor)) + gold_bottle(page, (110.9, 14, floor))
    parts += pads_jar(page, (119.4, 9, floor)) + cups((128, 14, floor))
    parts += [glass((137, 13, floor), [(3.8, 0), (3.9, 0.3), (3.9, 16)], "#a9adb1", 20), glass((137, 13, floor), [(4, 15.9), (4.05, 17), (3.8, 17.5)], "#17181a", 20)]
    return model("wall rack", 145, 25, 37, frame + parts)


class Hat:
    def __init__(self, shape, curl, crown=0.8):
        self.shape = shape
        self.brim, self.crown, self.dent = (self.spots(shape[name]) for name in ("brim", "crown", "dent"))
        self.middle = self.dent.mean(0)
        self.curl, self.share = curl, crown

    def spots(self, points):
        points, brim = np.array(points, float), np.array(self.shape["brim"], float)
        return np.stack([points[:, 0] - brim[:, 0].min(), brim[:, 1].max() - points[:, 1]], 1) / 16.3

    def reach(self, outline, turns):
        away = curve(outline, 2) - self.middle
        angle, far = np.arctan2(away[:, 1], away[:, 0]), np.hypot(*away.T)
        order = np.argsort(angle)
        return np.interp(turns, angle[order], far[order], period=2 * np.pi)

    def mesh(self, count=36):
        turns = np.linspace(0, 2 * np.pi, count, endpoint=False)
        brim, crown, dent = (self.reach(outline, turns) for outline in (self.brim, self.crown, self.dent))
        curl = self.curl * np.abs(np.cos(turns)) ** 1.5
        dent = np.minimum(dent * 0.9, crown * 0.74)
        layers = [
            (brim * 0.985, 0.1 + curl),
            (brim, 0.45 + curl),
            (brim * 0.975, 0.75 + curl),
            (crown * 0.4 + brim * 0.6, 0.9 + curl * 0.3),
            (crown * 1.05, 1.1),
            (crown * 1.0, 1.8),
            (crown * 0.9, 5.5),
            (crown * self.share, 8.6),
            (crown * 0.5 + dent * 0.5, 9.9),
            (dent, 9.3),
            (dent * 0.7, 7.9),
            (dent * 0.35, 7.3),
        ]
        rings = [np.stack([self.middle[0] + far * np.cos(turns), np.broadcast_to(depth, count), self.middle[1] + far * np.sin(turns)], 1) for far, depth in layers]
        mesh = Mesh()
        base = mesh.add(rings, closed=True, flip=True)
        mesh.cap(base, count, len(rings) - 1, (self.middle[0], 7.2, self.middle[1]), up=False)
        return mesh

    def wall(self, turn, height, out):
        turn = np.radians(turn)
        far = self.reach(self.crown, turn) * np.interp(height, [1.1, 1.8, 5.5], [1.05, 1.0, 0.9]) + out
        return self.middle[0] + far * np.cos(turn), height, self.middle[1] + far * np.sin(turn)

    def strap(self, color, width):
        turns = np.linspace(0, 360, 48, endpoint=False)
        rows = [[self.wall(turn, 1.2 + share * width(turn), out) for turn in turns] for share, out in ((0, 0.02), (0.02, 0.35), (0.98, 0.35), (1, 0.02))]
        mesh = Mesh()
        mesh.add(rows, closed=True, flip=True)
        return mesh.part(color, 50)

    def along(self, front, distances):
        turns = np.linspace(front - 180, front + 180, 721)
        path = np.array([self.wall(turn, 2.35, 0.35) for turn in turns])
        walked = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        return np.interp(distances, walked - walked[360], turns)

    def lace(self, spots):
        path = [self.wall(turn, height, *(out or [0.43])) for turn, height, *out in spots]
        return pipe(path, 0.17, 6).part("#d8cba6", 80)

    def polar(self, where):
        x, z = where[:, 0] - self.middle[0], where[:, 2] - self.middle[1]
        turn, far = np.arctan2(z, x), np.hypot(x, z)
        return np.degrees(turn) % 360, far / self.reach(self.crown, turn), far / self.reach(self.brim, turn)

    def pinch(self, where, color, deep, ridge):
        x, z = where[:, 0] - self.middle[0], where[:, 2] - self.middle[1]
        share = np.hypot(x, z) / (0.9 * self.reach(self.dent, np.arctan2(z, x)))
        color *= (1 - deep * np.exp(-((share / 0.8) ** 4)) + ridge * np.exp(-(((share - 1.08) / 0.12) ** 2)))[:, None]
        return color

    def built(self, drawn, name, place, color, paint, extras):
        mesh = self.mesh()
        view = framed(mesh, (0, 1, 0), (0, 0, 1), place)
        view.draw(drawn, mesh, paint, least=0.03)
        size = self.brim.max(0)
        parts = [mesh.part(color, 80, lining=True, prints=[view.print(NAME, drawn, 200)]), *({**extra, "prints": [view.print(NAME, drawn, 200)]} if extra.pop("painted", False) else extra for extra in extras)]
        return model(name, round(float(size[0]), 1), 12, round(float(size[1]), 1), parts)


def felt(where, normal, tone, seed):
    fuzz = 0.9 + 0.2 * cloud(where, 1.8, seed) + 0.14 * (noise(where, 0.12, seed + 2) - 0.5)
    return rgb(tone) * fuzz[:, None] * (0.72 + 0.36 * np.clip(normal[:, 1], 0, 1))[:, None]


def rope(color, turn, crown, low, high, light, dark, twist=3.2):
    band = (crown > low) & (crown < high)
    wave = np.sin(np.radians(turn) * 360 / twist / 1.6 + (crown - low) / (high - low) * 5)
    color[band] = np.where(wave[:, None] > 0, rgb(light), rgb(dark))[band]


def cord(path, color, size=0.28):
    return pipe(smooth(path, 9), size, 6).part(color, 80)


def bead(at, size, color):
    return turned([(0.3 * size, -size), (size, -0.5 * size), (size, 0.5 * size), (0.3 * size, size)], at, around=10).part(color, 60)


def feather_hat(drawn):
    hat = Hat(FEATHER_HAT, 0.5)

    def paint(where, normal):
        turn, crown, brim = hat.polar(where)
        color = felt(where, normal, "#413b2a", 21)
        color[brim > 0.965] *= 0.75
        rope(color, turn, crown, 1.0, 1.13, "#77704f", "#2b281d", 2.2)
        hat.pinch(where, color, 0.22, 0.2)
        spot = where[:, [0, 2]] - x
        along, aside = spot @ (z - x) / length**2, spot @ np.array([(z - x)[1], -(z - x)[0]]) / length
        aside = aside - 0.5 * np.sin(np.pi * along)
        hit = (np.abs(aside) < np.interp(along, np.linspace(0, 1, 9), wide) + 0.12) & (along > -0.02) & (along < 1.02)
        barbs = np.sin((along * 46 + np.abs(aside) * 3.2) * 1.7) + np.sin(along * 71 + aside * 9)
        shade = np.where((barbs > 0.35)[:, None], rgb("#4a2f1f"), rgb("#a5765a"))
        shade[along > 0.8] = rgb("#cfcac0")
        shade[np.abs(aside) < 0.07] = rgb("#e0d3c0")
        color[hit] = shade[hit]
        return color

    x, z = hat.spots([(262, 425), (375, 622)])
    length = np.linalg.norm(z - x)
    wide = [0.15, 0.6, 0.85, 1, 1, 0.9, 0.65, 0.7, 0.3]
    path = np.linspace(x, z, 9)
    path[:, 0] += 0.5 * np.sin(np.linspace(0, np.pi, 9))
    aside = unit(np.array([(z - x)[1], -(z - x)[0]]))
    height = np.interp(np.linspace(0, 1, 9), [0, 0.6, 1], [10.1, 9.6, 6.5])
    rows = [[(*(spot + aside * w * s)[:1], h + 0.35 * (1 - abs(s)), (spot + aside * w * s)[1]) for s in (-1, 0, 1)] for spot, w, h in zip(path, wide, height)]
    parts = []
    for i, (low, high, tone) in enumerate(((0, 6, "#8f5f3e"), (6, 8, "#cfcac0"))):
        piece = Mesh()
        piece.add(rows[low : high + 1])
        piece.add(rows[low : high + 1], flip=True)
        parts.append(piece.part(tone, 60, painted=True))
    return hat.built(drawn, "felt hat with a feather", (0, 418, 230, 290), "#413b2a", paint, parts)


def leather_hat(drawn):
    hat = Hat(LEATHER_HAT, 2.6, 0.78)

    def paint(where, normal):
        turn, crown, brim = hat.polar(where)
        sheen = np.clip(normal @ unit([-0.35, 0.75, 0.55]), 0, 1) ** 14
        color = rgb("#1b1c1f") * (0.8 + 0.5 * cloud(where, 1.3, 31))[:, None] + sheen[:, None] * 105
        color[(brim > 0.955) & (brim < 0.968)] = rgb("#4c4e53")
        return hat.pinch(where, color, 0.2, 1.1)

    laces = []
    for middle in range(0, 360, 45):
        for up in (1, -1):
            laces.append(hat.lace([(middle + 4.2 * (i - 2.5), 2.35 + up * (-1) ** i * (0.7 if 0 < i < 5 else 0.35)) for i in range(6)]))
    x = 21.3
    cords = [cord([(x, 0.8, 0.5), (x + 0.3, 0.8, -6), (x - 0.2, 0.8, -14), (x + 0.4, 0.8, -21)], "#1c1d20"), cord([(x + 0.7, 0.8, 0.5), (x + 0.6, 0.8, -6), (x + 1, 0.8, -14), (x + 1.4, 0.8, -20)], "#1c1d20")]
    return hat.built(drawn, "leather hat", (232, 418, 270, 330), "#1b1c1f", paint, [*cords, bead((x + 0.4, 0.8, -2), 0.75, "#101113"), hat.strap("#101113", lambda turn: 2.3), *laces])


def felt_hat(drawn):
    hat = Hat(FELT_HAT, 1.6)

    def paint(where, normal):
        turn, crown, brim = hat.polar(where)
        color = felt(where, normal, "#625733", 41)
        color[(brim > 0.95) & (brim < 0.963)] *= 0.72
        return hat.pinch(where, color, 0.2, 0.22)

    front, pitch, wrapped = 266, 2.3, 5.5
    laces = []
    for way in (1, -1):
        for hole in range(5):
            tip, middle, back = hat.along(front, [way * pitch * (hole + share) for share in (0.5, 0.87, 1.24)])
            for up in (1, -1):
                laces.append(hat.lace([(tip, 2.35, 0.2), (tip, 2.35 + 0.05 * up), (middle, 2.35 + 0.58 * up), (back, 2.35 + 1.1 * up, 0.38)]))
        [ring] = hat.along(front, [way * pitch * wrapped])
        laces.append(hat.lace([(ring, 1.13, 0.05), (ring, 1.13), (ring, 2.55), (ring, 2.55, 0.05)]))
    wide = hat.along(front, [pitch * side for side in (-wrapped - 0.6, -wrapped, -4.6, 4.6, wrapped, wrapped + 0.6)])
    x = 11
    cords = [cord([(x, 0.8, 0.5), (x + 0.4, 0.8, -2), (x - 1.2, 0.8, -8), (x - 1, 0.8, -17)], "#3a2418"), cord([(x + 0.4, 0.8, 0.5), (x + 0.6, 0.8, -2), (x + 0.9, 0.8, -10), (x + 1.3, 0.8, -20)], "#3a2418")]
    return hat.built(drawn, "felt hat", (504, 418, 250, 330), "#625733", paint, [*cords, bead((x + 0.5, 0.8, -1.4), 0.7, "#6b3d22"), hat.strap("#33211a", lambda turn: np.interp((turn - front + 180) % 360 + front - 180, wide, [0.8, 1.25, 2.3, 2.3, 1.25, 0.8])), *laces])


def build():
    page, drawn = Page(NAME), sheet()
    models = {"kitchen-tap": kitchen_tap(), "basin-tap": basin_tap(), "front-washer": washer(page), "front-dryer": dryer(page), "wall-rack": rack(page)}
    models |= {"hat-feather": feather_hat(drawn), "hat-leather": leather_hat(drawn), "hat-felt": felt_hat(drawn)}
    page.picture.paste(Image.fromarray(drawn[418:].round().astype(np.uint8), "RGBA"), (0, 418))
    page.save()
    return models
