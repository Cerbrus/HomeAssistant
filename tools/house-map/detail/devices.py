import numpy as np

from .bake import Mesh, Stamp, curve, near, rgb, save, sheet, smooth, unit, within
from .boots import cloud, put
from .fittings import model
from .household import pipe, turned
from .pieces import extruded, framed, loft

SCANNER = "scanner.webp"
BLACK, SMOOTH, ORANGE = "#1c1d1f", "#242527", "#f0591d"
TERA = Stamp("Tera", "bahnschrift.ttf", 6)


def joined(meshes):
    whole = Mesh()
    for piece in meshes:
        base = len(whole.points)
        whole.points += piece.points
        whole.quads += [[base + corner for corner in quad] for quad in piece.quads]
        whole.triangles += [[base + corner for corner in face] for face in piece.triangles]
    return whole


def track_light():
    white, long, top = "#eceae4", 120, 16
    middle = 11
    rail = {"box": [2.5, long, 2.4], "position": [middle - 1.25, 0, top - 2.4], "color": white}
    stems, shades, fins, hearts, lenses = [], [], [], [], []
    aims = ((-0.55, -0.62), (0.5, 0.62), (0.32, 0.2), (-0.42, 0.06), (0.12, 0.02))
    for y, (across, along) in zip((8, 34, 60, 86, 112), aims):
        foot, joint = np.array([middle, y, top - 2.4]), np.array([middle, y, top - 5.3])
        toward = unit([across, along, -1])
        stems.append(turned([(0.62, 0), (0.62, 0.35), (0.5, 0.4), (0.5, 2.9), (0.42, 3.1)], foot, (0, 0, -1), 14))
        stems.append(turned([(0.3, 0), (0.3, 0.9)], joint, toward, 10))
        back = joint + toward * 0.7
        shades.append(turned([(1.18, 0.12), (1.42, 0.12), (1.5, 0.2), (1.5, 4.7), (1.44, 4.8), (1.14, 4.8), (1.08, 4.45)], back, toward, 28, caps=False))
        hearts.append(turned([(1.3, 0.3), (1.3, 0.35)], back, toward, 20))
        fins.append(turned([(0.5, 0.1), (0.5, 0.4)], back, toward, 14))
        side = unit(np.cross(toward, (0, 1, 0.1)))
        other = np.cross(toward, side)
        for step in range(14):
            turn = 2 * np.pi * step / 14
            out = side * np.cos(turn) + other * np.sin(turn)
            wing = np.cross(toward, out) * 0.05
            blade = Mesh()
            rings = [[back + out * reach + wing * sign + toward * 0.12 for reach, sign in ((0.45, -1), (1.32, -1), (1.32, 1), (0.45, 1))]]
            blade.add([rings[0], [point + toward * 0.25 for point in rings[0]]], closed=True)
            blade.cap(0, 4, 0, np.mean(rings[0], 0), up=False)
            fins.append(blade)
        lenses.append(turned([(1.1, 4.3), (1.1, 4.46), (0.7, 4.56), (0.3, 4.58)], back, toward, 24))
    return model("Bäve ceiling track", 22, long, top, [
        rail,
        joined(stems).part(white, 40),
        joined(shades).part(white, 40, lining=True, glow=True),
        joined(hearts).part("#8c8b87", 40),
        joined(fins).part("#d9d7d1", 30),
        joined(lenses).part("#f3e6cd", 40, glow=True),
    ])


def oval(wide, tall, square=2.6, around=36):
    turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
    bend = lambda value: np.sign(value) * np.abs(value) ** (2 / square)
    return np.stack([wide * bend(np.cos(turns)), tall * bend(np.sin(turns))], 1)


MIDDLE = 6


def head():
    stations = [
        (3.35, 17.55, 0.5, 0.5, 2), (3.5, 17.5, 1.5, 1.25, 2), (4.1, 17.4, 2.5, 1.95, 2.2), (5.2, 17.3, 3.2, 2.4, 2.4), (7, 17.1, 3.65, 2.62, 2.6),
        (9, 16.95, 3.8, 2.72, 2.7), (11, 16.8, 3.8, 2.75, 2.8), (12.6, 16.7, 3.75, 2.72, 3), (13.9, 16.62, 3.7, 2.62, 3.2),
    ]
    rings = []
    for y, z, wide, tall, square in smooth(stations, 24):
        tilt = 0.16 * np.clip((y - 9) / 5, 0, 1)
        rings.append([(MIDDLE + a, y + tilt * b, z + b) for a, b in oval(wide, tall, square)])
    return loft(rings)


def shroud():
    rings = []
    for y, wide, tall, grow in ((10.4, 3.8, 2.75, 0.02), (10.5, 3.8, 2.75, 0.2), (12.2, 3.78, 2.72, 0.24), (14.2, 3.68, 2.6, 0.22), (15, 3.5, 2.45, 0.16), (15.1, 3.4, 2.36, 0.05), (15, 2.75, 1.6, 0), (14, 2.6, 1.45, 0)):
        ring = []
        for a, b in oval(wide + grow, tall + grow, 3.1):
            low = b / tall
            sweep = np.clip((13 - y) / 2.6, 0, 1)
            back = sweep * (1.7 - 3.6 * np.clip(-low + 0.1, 0, 1) ** 0.8)
            ring.append((MIDDLE + a, y + back + 0.2 * b * np.clip((y - 9) / 5, 0, 1), 16.75 - 0.04 * (y - 9) + b))
        rings.append(ring)
    return loft(rings, bottom=False)


def head_paint(where, normal):
    a, y, z = where[:, 0] - MIDDLE, where[:, 1], where[:, 2]
    color = np.tile(rgb(SMOOTH), (len(where), 1)) * (0.95 + 0.1 * cloud(where, 0.35, 4))[:, None]
    color *= (0.86 + 0.32 * np.clip(normal[:, 2], 0, 1) ** 2)[:, None]
    upper = normal[:, 2] > 0.25
    badge = (a / 1.5) ** 2 + ((y - 9.6) / 0.72) ** 2
    put(color, upper & (badge < 1.1), "#3a3b3e")
    put(color, upper & (badge < 1), "#101112")
    put(color, upper & TERA.at((1.05 + a) / 2.1, (10.02 - y) / 0.84), "#e9502c")
    groove = [(-0.1, 8.2), (0.1, 8.2), (0.24, 6.1), (-0.24, 6.1), (-0.1, 8.2)]
    put(color, upper & near(groove, a, y, 0.05), "#0d0e0f")
    for i, wide in enumerate((0.16, 0.28, 0.4)):
        put(color, upper & (np.abs(a) < wide) & (np.abs(y - 5.45 + 0.27 * i) < 0.07), "#050506")
    strip = curve([(6.2, 17.9, 1), (8.2, 18.05), (12.4, 17.9, 1), (12, 16.9), (10.6, 16.45), (8.4, 16.95)])
    side = np.abs(normal[:, 0]) > 0.3
    put(color, side & near(np.vstack([strip, strip[:1]]), y, z, 0.12), "#0c0d0e")
    put(color, side & within(strip, y, z), ORANGE)
    return color


def leg(tip, wide, tilt=0.0):
    root = np.array([MIDDLE, 8.4])
    tip = np.array(tip, float)
    along = unit(tip - root)
    across = np.array([-along[1], along[0]])
    reach = np.linalg.norm(tip - root)
    rings = []
    for share, half, high, thick in ((0, 1.7, 3.5, 1.4), (0.25, 1.9, 3.1, 0.9), (0.5, wide * 0.92, 2.25, 0.55), (0.75, wide, 1.15, 0.42), (0.94, wide * 0.97, 0.42, 0.42), (1, wide * 0.8, 0.3, 0.3)):
        spot = root + along * reach * share
        ring = []
        for side, up in ((-1, 0), (-0.94, 0.8), (-0.45, 1), (0, 1.12), (0.45, 1), (0.94, 0.8), (1, 0), (0, 0)):
            px, py = spot + across * side * half + along * tilt * side * share
            ring.append((px, py, max(0.0, high - thick + thick * up)))
        rings.append(ring)
    return loft(rings)


def stand():
    path = smooth([(7.9, 2.2, 1.95, 2.35), (7.6, 4.2, 1.72, 2.1), (7.5, 6.6, 1.5, 1.85), (7.9, 9, 1.32, 1.6), (8.8, 11.2, 1.2, 1.35), (10, 13, 1.12, 1.1)], 16)
    spine = path[:, :2]
    rings = []
    for (y, z, wide, deep), (dy, dz) in zip(path, unit(np.gradient(spine, axis=0))):
        rings.append([(MIDDLE + a, y + b * dz, z - b * dy) for a, b in oval(wide, deep, 2.5, 22)])
    return loft(rings)


def hand_scanner():
    page = sheet(1024, 512)
    body, front = head(), shroud()
    top = framed(body, (0, 0, 1), (0, -1, 0), (0, 0, 240, 330))
    left = framed(body, (-1, 0, 0), (0, 0, 1), (244, 0, 380, 190))
    right = framed(body, (1, 0, 0), (0, 0, 1), (244, 194, 380, 190))
    prints = []
    for view, least in ((top, 0.3), (left, 0.42), (right, 0.42)):
        view.draw(page, body, head_paint, least=least)
        prints.append(view.print(SCANNER, page, 40))
    save(SCANNER, page)
    lean = lambda share: (6.1 - 2.6 * share, 16.2 - 9.9 * share)
    rings = []
    for share, wide, deep in ((0, 1.75, 2.35), (0.12, 1.65, 2.1), (0.3, 1.6, 1.95), (0.6, 1.65, 1.85), (0.85, 1.72, 1.95), (0.97, 1.75, 2.15), (1, 1.7, 2.1)):
        y, z = lean(share)
        rings.append([(MIDDLE + a, y + b, z - 0.42 * b) for a, b in oval(wide, deep, 2.5, 28)])
    grip = loft(rings)
    cap = []
    for share, grow in ((0.955, 0.03), (0.96, 0.1), (1.0, 0.1), (1.045, -0.08), (1.06, -0.5)):
        y, z = lean(share)
        cap.append([(MIDDLE + a, y + b, z - 0.42 * b + 0.28 * (b < 0) * -b * (share < 0.99)) for a, b in oval(1.75 + grow, 2.12 + grow, 2.5, 28)])
    trigger = pipe(smooth([(MIDDLE, 8.2, 14.9), (MIDDLE, 8.75, 14.2), (MIDDLE, 8.7, 13.1), (MIDDLE, 8.1, 12.2)], 9), 0.62, 12)
    hinge = turned([(1.05, -1.5), (1.2, -1.35), (1.2, 1.35), (1.05, 1.5)], (MIDDLE, 10.3, 13), (1, 0, 0), 22)
    dots = []
    for sign in (1, -1):
        for step in range(8):
            turn = np.pi * step / 4
            dots.append(turned([(0.13, 0), (0.13, 0.03)], (MIDDLE + sign * 1.5, 10.3 + 0.62 * np.cos(turn), 13 + 0.62 * np.sin(turn)), (sign, 0, 0), 8))
    clip = extruded([(9.4, 13.4), (11.2, 13.3), (13.6, 14.2), (13.8, 14.8), (8.8, 14.8)], lambda y, z, x: (MIDDLE + x, y, z), [(-1.15, 0.15), (-1, 0), (1, 0), (1.15, 0.15)], (11.3, 14.2))
    legs = [leg((MIDDLE, 0.1), 2.6), leg((2, 16.2), 2.1, 0.9), leg((10, 16.2), 2.1, -0.9)]
    screws = [turned([(0.42, 0), (0.42, 0.1), (0.2, 0.12)], at, (0, 0, 1), 12) for at in ((MIDDLE, 1.5, 0.95), (2.35, 14.9, 0.95), (9.65, 14.9, 0.95))]
    window = {"box": [5.2, 0.1, 2.7], "position": [MIDDLE - 2.6, 14.2, 15.1], "color": "#060607"}
    glass = lambda z, tall, color: {"box": [5, 0.2, tall], "position": [MIDDLE - 2.5, 14.25, z], "color": color}
    return model("Tera hand scanner", 12, 17, 20, [
        body.part(SMOOTH, 50, prints=prints),
        front.part(BLACK, 40),
        window,
        glass(15.4, 0.45, "#b8301a"),
        glass(17.45, 0.16, "#a83a22"),
        grip.part(SMOOTH, 50),
        loft(cap).part(ORANGE, 40),
        trigger.part(ORANGE, 60),
        joined([hinge, clip]).part(BLACK, 35),
        joined(dots).part("#050506"),
        joined([stand(), *legs]).part(BLACK, 45),
        joined(screws).part("#0a0a0b", 30),
    ])


def build():
    return {"track-light": track_light(), "hand-scanner": hand_scanner()}
