import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

IMAGES = Path(__file__).parent / "images"
FONTS = Path("C:/Windows/Fonts")


def unit(vector):
    vector = np.asarray(vector, float)
    return vector / np.maximum(np.linalg.norm(vector, axis=-1, keepdims=True), 1e-9)


def smooth(points, steps):
    points = np.asarray(points, float)
    padded = np.vstack([2 * points[0] - points[1], points, 2 * points[-1] - points[-2]])
    rows = []
    for at in np.linspace(0, len(points) - 1, steps):
        i = min(int(at), len(points) - 2)
        t = at - i
        a, b, c, d = padded[i : i + 4]
        rows.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array(rows)


def curve(points, rounds=3, closed=True):
    sharp = [len(point) > 2 for point in points]
    points = [np.array(point[:2], float) for point in points]
    for _ in range(rounds):
        after, marks = [], []
        for i, point in enumerate(points):
            before, following = points[i - 1], points[(i + 1) % len(points)]
            if sharp[i] or (not closed and i in (0, len(points) - 1)):
                after.append(point)
                marks.append(True)
            else:
                after += [point * 0.75 + before * 0.25, point * 0.75 + following * 0.25]
                marks += [False, False]
        points, sharp = after, marks
    return np.array(points)


MASKS = {}


def masked(shape, u, v, reach):
    key = (np.asarray(shape, float).tobytes(), reach)
    if key not in MASKS:
        shape = np.asarray(shape, float)
        low, high = shape.min(0) - reach, shape.max(0) + reach
        scale = 1600 / max(high - low)
        size = [int(value) + 2 for value in (high - low) * scale]
        picture = Image.new("L", size)
        corners = [tuple(point) for point in (shape - low) * scale]
        if reach:
            draw = ImageDraw.Draw(picture)
            draw.line(corners, 255, max(1, round(2 * reach * scale)), "curve")
        else:
            ImageDraw.Draw(picture).polygon(corners, 255)
        MASKS[key] = low, scale, np.asarray(picture) > 127
    low, scale, ink = MASKS[key]
    column, row = ((np.asarray(value) - start) * scale for value, start in zip((u, v), low))
    good = (column >= 0) & (row >= 0) & (column < ink.shape[1]) & (row < ink.shape[0])
    return good & ink[np.clip(row, 0, ink.shape[0] - 1).astype(int), np.clip(column, 0, ink.shape[1] - 1).astype(int)]


def within(shape, u, v):
    return masked(shape, u, v, 0)


def near(line, u, v, reach):
    return masked(line, u, v, reach)


def rgb(color):
    return np.array([int(color[i : i + 2], 16) for i in (1, 3, 5)], float)


class Stamp:
    def __init__(self, text, font="ariblk.ttf", spread=0, outline=None):
        face = ImageFont.truetype(str(FONTS / font), 200)
        left, top, right, bottom = face.getbbox(text, stroke_width=spread)
        picture = Image.new("L", (right - left, bottom - top))
        ImageDraw.Draw(picture).text((-left, -top), text, 255, font=face, stroke_width=spread)
        self.ink = np.asarray(picture) / 255

    def at(self, u, v):
        tall, wide = self.ink.shape
        column, row = np.floor(u * wide).astype(int), np.floor((1 - v) * tall).astype(int)
        good = (column >= 0) & (column < wide) & (row >= 0) & (row < tall)
        return np.where(good, self.ink[np.clip(row, 0, tall - 1), np.clip(column, 0, wide - 1)], 0) > 0.5


class Mesh:
    def __init__(self):
        self.points, self.quads, self.triangles = [], [], []

    def add(self, grid, closed=False, flip=False):
        grid = np.asarray(grid, float)
        rows, columns = grid.shape[:2]
        base = len(self.points)
        self.points += [tuple(point) for row in grid for point in row]
        for i in range(rows - 1):
            for j in range(columns if closed else columns - 1):
                k = (j + 1) % columns
                corners = [base + i * columns + j, base + i * columns + k, base + (i + 1) * columns + k, base + (i + 1) * columns + j]
                self.quads.append(corners[::-1] if flip else corners)
        return base

    def cap(self, base, columns, row, center, up=True):
        middle = len(self.points)
        self.points.append(tuple(center))
        for j in range(columns):
            a, b = base + row * columns + j, base + row * columns + (j + 1) % columns
            self.triangles.append([a, b, middle] if up else [b, a, middle])

    def faces(self):
        return np.array([face for a, b, c, d in self.quads for face in ((a, b, c), (a, c, d))] + self.triangles)

    def normals(self):
        points, faces = np.array(self.points), self.faces()
        a, b, c = (points[faces[:, i]] for i in range(3))
        flat = np.cross(b - a, c - a)
        total = np.zeros_like(points)
        for i in range(3):
            np.add.at(total, faces[:, i], flat)
        return unit(total)

    def part(self, color, crease=None, **more):
        number = lambda value: round(float(value), 2)
        shape = {"points": [number(value) for point in self.points for value in point]}
        if self.quads:
            shape["quads"] = [int(corner) for quad in self.quads for corner in quad]
        if self.triangles:
            shape["triangles"] = [int(corner) for face in self.triangles for corner in face]
        if crease:
            shape["crease"] = crease
        return {"mesh": shape, "color": color, **more}


class View:
    def __init__(self, at, across, up, box=(0, 0, 1024, 1024)):
        self.at, self.across, self.up, self.box = (np.asarray(value, float) for value in (at, across, up, box))
        self.toward = unit(np.cross(self.up, self.across))

    def seen(self, mesh, fine=2):
        wide, tall = (int(value * fine) for value in self.box[2:])
        points, normals = np.array(mesh.points), mesh.normals()
        offset = points - self.at
        u = offset @ self.across / (self.across @ self.across) * wide
        v = (1 - offset @ self.up / (self.up @ self.up)) * tall
        depth = offset @ self.toward
        nearest = np.full((tall, wide), -1e9)
        where, facing = np.zeros((tall, wide, 3)), np.zeros((tall, wide, 3))
        for face in mesh.faces():
            fu, fv = u[face], v[face]
            area = (fu[1] - fu[0]) * (fv[2] - fv[0]) - (fu[2] - fu[0]) * (fv[1] - fv[0])
            if abs(area) < 1e-9 or (normals[face] @ self.toward).max() < 0:
                continue
            left, right = max(0, math.floor(fu.min())), min(wide, math.ceil(fu.max()) + 1)
            top, bottom = max(0, math.floor(fv.min())), min(tall, math.ceil(fv.max()) + 1)
            if left >= right or top >= bottom:
                continue
            pu, pv = np.meshgrid(np.arange(left, right) + 0.5, np.arange(top, bottom) + 0.5)
            b = ((pu - fu[0]) * (fv[2] - fv[0]) - (fu[2] - fu[0]) * (pv - fv[0])) / area
            c = ((fu[1] - fu[0]) * (pv - fv[0]) - (pu - fu[0]) * (fv[1] - fv[0])) / area
            weight = np.stack([1 - b - c, b, c], -1)
            far = weight @ depth[face]
            hit = (weight > -1e-3).all(-1) & (far > nearest[top:bottom, left:right])
            nearest[top:bottom, left:right][hit] = far[hit]
            where[top:bottom, left:right][hit] = (weight @ points[face])[hit]
            facing[top:bottom, left:right][hit] = (weight @ normals[face])[hit]
        return where, unit(facing), nearest > -1e8

    def draw(self, sheet, mesh, paint, fine=2, least=0.05, bleed=True):
        where, normal, seen = self.seen(mesh, fine)
        color = np.zeros(where.shape)
        color[seen] = paint(where[seen], normal[seen])
        good = seen & (normal @ self.toward > least)
        weight = good.astype(float)
        tall, wide = (size // fine for size in seen.shape)
        pool = lambda value: value.reshape(tall, fine, wide, fine, -1).mean((1, 3))
        alpha = pool(weight)[..., 0]
        mixed = pool(color * weight[..., None]) / np.maximum(alpha, 1e-6)[..., None]
        solid, mixed = self.spread(alpha > 0, mixed)
        alpha = solid if bleed else alpha
        x, y = (int(value) for value in self.box[:2])
        sheet[y : y + tall, x : x + wide, :3] = np.clip(mixed, 0, 255)
        sheet[y : y + tall, x : x + wide, 3] = alpha * 255

    def spread(self, alpha, color, rounds=4):
        solid = alpha.copy()
        for _ in range(rounds):
            for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
                other, paint = np.roll(solid, step, axis), np.roll(color, step, axis)
                other[(slice(None),) * axis + (0 if step > 0 else -1,)] = False
                fresh = other & ~solid
                color[fresh] = paint[fresh]
                solid |= fresh
        return solid, color

    def print(self, image, sheet, depth):
        number = lambda values: [round(float(value), 3) for value in values]
        tall, wide = sheet.shape[:2]
        entry = {"image": image, "at": number(self.at), "across": number(self.across), "up": number(self.up), "depth": depth}
        area = [self.box[0] / wide, self.box[1] / tall, self.box[2] / wide, self.box[3] / tall]
        return entry if area == [0, 0, 1, 1] else {**entry, "area": [round(float(value), 5) for value in area]}


def sheet(wide=1024, tall=1024):
    return np.zeros((tall, wide, 4))


def save(name, pixels):
    IMAGES.mkdir(exist_ok=True)
    Image.fromarray(pixels.round().astype(np.uint8), "RGBA").save(IMAGES / name, quality=90, method=6, exact=True)


def tube(mesh, path, size, around=12, start=0):
    path = np.asarray(path, float)
    size = np.broadcast_to(np.asarray(size, float).reshape(-1, 1) if np.ndim(size) == 1 else size, (len(path), 2))
    along = unit(np.gradient(path, axis=0))
    side = unit(np.cross(along, [0, 1, 0.01]))
    other = np.cross(side, along)
    turns = [start + 2 * math.pi * j / around for j in range(around)]
    grid = [[p + s * math.cos(t) * w + o * math.sin(t) * d for t in turns] for p, s, o, (w, d) in zip(path, side, other, size)]
    return mesh.add(grid, closed=True)
