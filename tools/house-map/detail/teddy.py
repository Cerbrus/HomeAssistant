import numpy as np

from .bake import Mesh, View, curve, near, rgb, sheet, smooth, tube, unit
from .boots import cloud, noise

FUR, SOLE, DARK = "#cfa586", "#e3cfa6", "#3a2417"
NEON, GLOW = "#d3e51f", "#83868a"
HEAD = np.array([11, 8.4, 16.9])


def placed(points):
    return np.asarray(points, float) + HEAD


def reach(ray, center, radii):
    ray, center = ray / radii, np.array(center) / radii
    a, b, c = (ray**2).sum(-1), ray @ center, center @ center - 1
    inside = b**2 - a * c
    return np.where(inside > 0, (b + np.sqrt(np.maximum(inside, 0))) / a, 0.01)


def globe(shape, rows=22, around=36):
    mesh, grid = Mesh(), []
    for tilt in np.linspace(-np.pi / 2 + 0.03, np.pi / 2 - 0.03, rows):
        turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
        grid.append(shape(np.stack([np.cos(turns) * np.cos(tilt), np.sin(turns) * np.cos(tilt), np.full(around, np.sin(tilt))], -1)))
    base = mesh.add(grid, closed=True)
    mesh.cap(base, around, rows - 1, grid[-1].mean(0))
    mesh.cap(base, around, 0, grid[0].mean(0), up=False)
    return mesh


def limb(path, sizes, around=16, steps=16):
    spine = smooth(path, steps)
    share = np.linspace(-1, 1, steps)
    size = np.interp(share, np.linspace(-1, 1, len(sizes)), sizes) * np.maximum(1 - np.abs(share) ** 5, 1e-5) ** 0.5
    mesh = Mesh()
    along = unit(np.gradient(spine, axis=0))
    side = unit(np.cross(along, [0, 0.05, 1]))
    other = np.cross(side, along)
    turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
    mesh.add([[p + s * r * np.cos(t) + o * r * np.sin(t) for t in turns] for p, s, o, r in zip(spine, side, other, size)], closed=True)
    facing = mesh.normals() * (np.array(mesh.points) - np.repeat(spine, around, axis=0))
    if facing.sum() < 0:
        mesh.quads = [quad[::-1] for quad in mesh.quads]
    return mesh


def head(ray):
    skull, snout = reach(ray, (0, 0, 0), (5.7, 5, 4.9)), reach(ray, (0, 3.6, -1.5), (3.3, 3.3, 2.5))
    return placed(ray * ((skull**9 + snout**9) ** (1 / 9))[..., None])


SMILE = [
    curve([(-2.5, -0.5), (-2.2, -1.9), (-1.1, -2.9), (0, -2.75)], 3, False),
    curve([(2.5, -0.5), (2.2, -1.9), (1.1, -2.9), (0, -2.75)], 3, False),
    np.array([(0, -0.6), (0, -2.75)]),
]
SEAMS = [curve([(side * 1.3, 4.8), (side * 1.9, 3), (side * 1.75, 1.5)], 3, False) for side in (-1, 1)]


def plush(where, tone):
    tuft = cloud(where, 0.9, 3)[:, None] - 0.5
    return tone * (1.0 + 0.16 * tuft + 0.09 * (noise(where, 0.17, 5)[:, None] - 0.5))


def head_paint(where, normal):
    x, y, z = (where - HEAD).T
    snout = np.clip((1.02 - np.sqrt((x / 3.35) ** 2 + ((z + 1.5) / 2.6) ** 2)) / 0.12, 0, 1)[:, None]
    color = plush(where, rgb(FUR) * (1 - snout) + rgb(SOLE) * snout)
    for seam in SEAMS:
        color[near(seam, x, z, 0.07)] *= 0.78
    for line in SMILE:
        color[near(line, x, z, 0.085) & (y > 3)] = rgb(DARK)
    return color


def trunk(ray, puff=0.0):
    x, y, z = np.moveaxis(ray, -1, 0)
    wide = np.where(z > 0, 5.15 - 0.75 * z**2, 5.15)
    return np.stack([11 + x * (wide + puff), 7.4 + y * (np.where(z > 0, 4.7 - 0.7 * z**2, 4.7) + puff), 6.6 + z * 6.5 + 0.02], -1)


def wrap(low, high, puff, around=36, rows=12):
    grid = []
    for z in np.linspace(low, high, rows):
        tilt = np.arcsin(np.clip((z - 6.6) / 6.5, -1, 1))
        turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
        ring = trunk(np.stack([np.cos(turns) * np.cos(tilt), np.sin(turns) * np.cos(tilt), np.full(around, np.sin(tilt))], -1), puff)
        ring[:, 2] += 0.5 * np.cos(2 * turns) * (z < 9)
        grid.append(ring)
    mesh = Mesh()
    mesh.add(grid, closed=True)
    return mesh


def vest_paint(where, normal):
    x, z = where[:, 0] - 11, where[:, 2]
    color = rgb(NEON) * (0.96 + 0.1 * cloud(where, 1.6, 9))[:, None]
    edge = 9.1 + np.abs(x) * 1.15
    color[np.abs(z - edge) < 0.12] *= 0.8
    open_neck = z > edge
    color[open_neck] = plush(where, rgb(FUR))[open_neck]
    return color


def pad(middle, across, up, wide, tall, bulge):
    middle, across, up = (np.array(value, float) for value in (middle, across, up))
    across, up = unit(across), unit(up)
    out = unit(np.cross(up, across))
    turns = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ring = lambda share, rise: [middle + across * wide * share * np.cos(t) + up * tall * share * np.sin(t) + out * rise for t in turns]
    mesh = Mesh()
    grid = [ring(0.9, -1.4), ring(1, 0), ring(0.85, bulge * 0.6), ring(0.5, bulge)]
    outward = np.cross(np.array(grid[1][1]) - grid[1][0], np.array(grid[2][0]) - grid[1][0]) @ out < 0
    base = mesh.add(grid, closed=True, flip=outward)
    mesh.cap(base, 24, 3, middle + out * bulge * 1.1, up=not outward)
    return mesh


def dot(at, radius):
    return globe(lambda ray: placed(np.array(at) + ray * np.array(radius)), 8, 12)


def teddy(image, face, chest):
    page = sheet()
    skull, vest = globe(head), wrap(3.4, 12.6, 0.18)
    views = []
    for mesh, paint, at, size, box in ((skull, head_paint, (4.4, 17, 11.4), (13.8, 11), face), (vest, vest_paint, (5, 14, 2.6), (12, 10.4), chest)):
        view = View(at, (size[0], 0, 0), (0, 0, size[1]), box)
        view.draw(page, mesh, paint, least=0.12)
        views.append(view.print(image, page, 8))
    fabric = {"texture": "fabric"}
    fur, soles = [], []
    fur += [globe(trunk, 18, 28)]
    for side in (-1, 1):
        mirror = lambda path: [(11 + side * x, y, z) for x, y, z in path]
        fur.append(limb(mirror([(0.8, 7, 10.6), (3.6, 7.4, 10.5), (6.4, 8.8, 9.7), (8.9, 10.5, 8.2)]), [2.5, 2.55, 2.45, 2.35, 2.2]))
        fur.append(limb(mirror([(1.2, 4.5, 3.6), (3.6, 8, 3.5), (5.9, 12.6, 3.3), (7, 15.8, 3.3)]), [3.4, 3.4, 3.2, 3.1, 3.1]))
        soles.append(pad((11 + side * 7.2, 16.45, 3.35), (0.95, -side * 0.25, 0), (0, 0.1, 1), 2.65, 2.9, 0.45))
    ears, cups = [], []
    for side in (-1, 1):
        middle = np.array([side * 4.5, 0, 3.4])
        slant = np.array([[0.88 * side, 0, 0.47], [0, 1, 0], [-0.47 * side, 0, 0.88]])
        shape = lambda ray: placed(middle + (ray * (1.9, 0.95, 2) + np.stack([0 * ray[..., 0], -0.75 * np.clip(ray[..., 1], 0, 1) ** 2, 0 * ray[..., 0]], -1)) @ slant)
        ears.append(globe(shape, 14, 20))
        cups.append(globe(lambda ray: placed(middle + (0, 0.42, 0) + (ray * (1.25, 0.25, 1.3)) @ slant), 8, 14))
    stripes = [wrap(4.9, 5.6, 0.27, rows=3), wrap(6.6, 7.3, 0.27, rows=3)]
    parts = [skull.part(FUR, 80, prints=[views[0]]), vest.part(NEON, 70, prints=[views[1]], lining=True)]
    parts += [mesh.part(FUR, 80, **fabric) for mesh in fur + ears]
    parts += [mesh.part(SOLE, 80, **fabric) for mesh in cups]
    parts += [mesh.part(SOLE, 70, **fabric) for mesh in soles]
    parts += [mesh.part(GLOW, 60, lining=True) for mesh in stripes]
    parts.append(dot((0, 6.75, 0.1), (1.2, 0.75, 0.95)).part(DARK, 80))
    for side in (-1, 1):
        parts += [dot((side * 1.95, 4.45, 1.3), (0.48, 0.42, 0.5)).part("#120c0e", 80), dot((side * 1.95 - 0.12, 4.83, 1.5), (0.11, 0.08, 0.11)).part("#ffffff", 80)]
    return page, {"name": "Teddy bear", "size": {"width": 22, "depth": 18, "height": 22}, "parts": parts}
