import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .bake import FONTS, Mesh, Stamp, curve, near, rgb, smooth, unit, within
from .boots import cloud


class Outline(Stamp):
    def __init__(self, text, font, line, gap=0):
        face = ImageFont.truetype(str(FONTS / font), 200)
        left, top, right, bottom = face.getbbox(text, stroke_width=line)
        picture = Image.new("L", (right - left, bottom - top))
        draw = ImageDraw.Draw(picture)
        draw.text((-left, -top), text, 255, font=face, stroke_width=line)
        draw.text((-left, -top), text, 0, font=face, stroke_width=gap)
        self.ink = np.asarray(picture) / 255


def box(u, v, corner, along, tall):
    along = np.array(along, float)
    length = np.hypot(*along)
    du, dv = u - corner[0], v - corner[1]
    return (du * along[0] + dv * along[1]) / length**2, 1 - (dv * along[0] - du * along[1]) / length / tall


class Canvas:
    def __init__(self, where, normal, sight, base, layer=0):
        self.where, self.normal, self.layer = where, normal, layer
        self.u, self.v = sight.seen(where)
        self.color = np.tile(rgb(base), (len(where), 1))

    def put(self, hit, shade, strength=1.0):
        self.color[hit] = self.color[hit] * (1 - strength) + rgb(shade) * strength

    def fill(self, points, shade, strength=1.0):
        self.put(within(np.array(points, float) if len(points[0]) == 2 else curve(points), self.u, self.v), shade, strength)

    def patch(self, points, shade, strength=1.0):
        self.put(within(curve(points, 2), self.u, self.v), shade, strength)

    def line(self, points, reach, shade, strength=1.0, closed=False):
        self.put(near(curve(points, 2, closed), self.u, self.v, reach), shade, strength)

    def ribs(self, points, dark, light, pitch, angle=0.0):
        turn = np.radians(angle)
        wave = 0.5 + 0.5 * np.sin((self.v * np.cos(turn) + self.u * np.sin(turn)) * 2 * np.pi / pitch)
        hit = within(curve(points, 2), self.u, self.v)
        self.color[hit] = (rgb(dark) + (rgb(light) - rgb(dark)) * wave[:, None])[hit]

    def oval(self, middle, wide, tall, angle, shade, strength=1.0):
        turn = np.radians(angle)
        du, dv = self.u - middle[0], self.v - middle[1]
        hit = ((du * np.cos(turn) + dv * np.sin(turn)) / wide) ** 2 + ((dv * np.cos(turn) - du * np.sin(turn)) / tall) ** 2 < 1
        self.put(hit, shade, strength)
        return hit

    def text(self, stamp, corner, along, tall, shade):
        self.put(stamp.at(*box(self.u, self.v, corner, along, tall)), shade)

    def leather(self, folds=0.5, shine=0.22, seed=1):
        grain = cloud(self.where, 0.5, seed) * 0.5 + cloud(self.where, 1.4, seed + 3) * 0.5
        self.drape(folds, seed)
        self.color *= (0.9 + 0.2 * grain)[:, None]
        light = unit(np.array([0.35, 0.75, 0.5]))
        self.color += (np.array([215, 215, 220]) - self.color) * (np.clip(self.normal @ light, 0, 1) ** 7 * shine * (0.4 + 0.8 * grain))[:, None]

    def drape(self, folds=0.5, seed=1):
        x, y, z = self.where.T
        bend = cloud(self.where * (1, 1, 0.3), 9, seed + 7)
        long = np.sin(2 * np.pi * (x / 5 + z / 70 + 0.9 * bend))
        cross = np.sin(2 * np.pi * (z / 13 + x / 9 + 1.3 * bend)) ** 5
        self.color *= np.clip(1 + folds * (0.15 * long + 0.13 * cross), 0.6, 1.4)[:, None]


def hang(rows, sight, y, deep, steps=18, around=20, folds=0.35, seed=1, sleeve=False):
    table = smooth(rows, steps)
    start = table[0][0]
    turns = np.linspace(0, 2 * np.pi, around, endpoint=False)
    grid = []
    for v, left, right in table:
        a, z = sight.place(left, v)
        b, _ = sight.place(right, v)
        half = max(0.4, (b - a) / 2)
        front = deep(v) if callable(deep) else deep
        middle = y(v) if callable(y) else y
        if sleeve:
            above = max(0, 1 - (v - start) * abs(sight.place(0, 1)[1] - sight.place(0, 0)[1]) / 13)
            middle -= 10 * above**1.5
            front *= 1 - 0.45 * above**2
        ring = np.array([((a + b) / 2 + half * np.cos(t), middle + front * np.sin(t), z) for t in turns])
        ripple = (cloud(ring * (1, 1, 0.25), 3.1, seed) - 0.5) * folds * 2 * min(1, half / 2)
        ring[:, 0] += np.cos(turns) * ripple
        ring[:, 1] += np.sin(turns) * ripple
        grid.append(ring)
    grid = np.array(grid)[::-1]
    mesh = Mesh()
    base = mesh.add(grid, closed=True)
    mesh.cap(base, around, len(grid) - 1, grid[-1].mean(0) + (0, 0, 0.3))
    mesh.cap(base, around, 0, grid[0].mean(0) - (0, 0, 0.2), up=False)
    return mesh
