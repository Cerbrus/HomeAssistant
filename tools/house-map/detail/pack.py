import numpy as np
from PIL import Image, ImageDraw

from .bake import IMAGES

SIZE, CELL, EDGE, FOLDER = 1024, 4, 3, "textures"
LARGEST = SIZE - 2 * EDGE
CELLS = SIZE // CELL


def grown(mask, rounds):
    for _ in range(rounds):
        wider = mask.copy()
        wider[1:] |= mask[:-1]
        wider[:-1] |= mask[1:]
        wide = wider.copy()
        wide[:, 1:] |= wider[:, :-1]
        wide[:, :-1] |= wider[:, 1:]
        mask = wide
    return mask


def faces(part):
    if "mesh" in part:
        points = np.array(part["mesh"]["points"], float).reshape(-1, 3) + part.get("position", (0, 0, 0))
        for kind, count in (("triangles", 3), ("quads", 4)):
            yield from points[np.array(part["mesh"].get(kind, []), int).reshape(-1, count)]
    elif "box" in part:
        corners = np.array([(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]) * part["box"] + part["position"]
        yield from corners[[(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]]


class Frame:
    def __init__(self, entry):
        at, across, up = (np.array(entry[key], float) for key in ("at", "across", "up"))
        self.mirrored = entry.get("mirror", False)
        self.origin, self.right, self.up = (at + across, -across, up) if self.mirrored else (at, across, up)

    def spots(self, points):
        away = points - self.origin
        return np.stack([away @ self.right / (self.right @ self.right), 1 - away @ self.up / (self.up @ self.up)], -1)

    def crop(self, left, top, right, bottom):
        self.origin = self.origin + self.right * left + self.up * (1 - bottom)
        self.right, self.up = self.right * (right - left), self.up * (bottom - top)

    def turn(self, quarters):
        for _ in range(quarters):
            self.origin, self.right, self.up = self.origin + self.up, -self.up, self.right

    def entry(self):
        at, across = (self.origin + self.right, -self.right) if self.mirrored else (self.origin, self.right)
        return {key: [round(float(value), 3) for value in values] for key, values in (("at", at), ("across", across), ("up", self.up))}


class Drawing:
    def __init__(self, name, area):
        self.name, self.area, self.uses, self.fixed = name, area, [], False

    def meets(self, area):
        a, b = self.area, area
        return min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1

    def join(self, area):
        a, b = self.area, area
        self.area = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))

    def cut(self, picture):
        left, top = int(self.area[0]), int(self.area[1])
        right, bottom = int(np.ceil(self.area[2])), int(np.ceil(self.area[3]))
        pixels = np.array(picture)[top:bottom, left:right]
        shadow = Image.new("L", (right - left, bottom - top))
        draw = ImageDraw.Draw(shadow)
        for part, entry, area in self.uses:
            outline = list(faces(part)) if "across" in entry else []
            if not outline:
                draw.rectangle([area[0] - left, area[1] - top, area[2] - left, area[3] - top], 255)
            frame = Frame(entry) if outline else None
            for face in outline:
                spots = frame.spots(face) * (area[2] - area[0], area[3] - area[1]) + (area[0] - left, area[1] - top)
                draw.polygon([tuple(spot) for spot in spots], 255)
        shadow = np.array(shadow) > 0
        pixels[~grown(shadow, 6)] = 0
        inked = pixels[..., 3] > 0
        rows, columns = np.where(inked.any(1))[0], np.where(inked.any(0) | self.fixed)[0]
        box = columns[0], rows[0], columns[-1] + 1, rows[-1] + 1
        self.box = tuple(int(a + b) for a, b in zip(box, (left, top, left, top)))
        self.pixels = pixels[box[1] : box[3], box[0] : box[2]]
        self.taken = (inked | shadow)[box[1] : box[3], box[0] : box[2]]
        self.scale = min(1, LARGEST / max(self.taken.shape))
        if self.scale < 1:
            size = [round(value * self.scale) for value in self.taken.shape[::-1]]
            self.pixels = np.array(Image.fromarray(self.pixels, "RGBA").resize(size, Image.LANCZOS))
            self.taken = np.array(Image.fromarray(self.taken).resize(size))

    def mask(self, quarters):
        taken = np.pad(np.rot90(self.taken, quarters), EDGE)
        tall, wide = (-(-size // CELL) for size in taken.shape)
        full = np.zeros((tall * CELL, wide * CELL), bool)
        full[: taken.shape[0], : taken.shape[1]] = taken
        cells = full.reshape(tall, CELL, wide, CELL).any((1, 3))
        return grown(np.pad(cells, 1), 1)


class Sheet:
    def __init__(self):
        self.taken = np.zeros((CELLS + 2, CELLS + 2), bool)
        self.pixels = np.zeros((SIZE, SIZE, 4), np.uint8)
        self.waves = None

    def spot(self, mask):
        tall, wide = mask.shape
        if tall > CELLS + 2 or wide > CELLS + 2:
            return None
        shape = (2 * CELLS + 8,) * 2
        if self.waves is None:
            self.waves = np.fft.rfft2(self.taken, shape)
        hits = np.fft.irfft2(self.waves * np.conj(np.fft.rfft2(mask, shape)), shape)
        free = np.argwhere(hits[: CELLS + 3 - tall, : CELLS + 3 - wide] < 0.5)
        if not len(free):
            return None
        reach = np.maximum(free[:, 0] + tall, free[:, 1] + wide) * 1000 + free.sum(1)
        best = reach.argmin()
        return reach[best], tuple(int(value) for value in free[best])

    def put(self, drawing, quarters, mask, spot):
        row, column = spot
        self.taken[row : row + mask.shape[0], column : column + mask.shape[1]] |= mask
        self.waves = None
        pixels = np.pad(np.rot90(drawing.pixels, quarters), ((EDGE, EDGE), (EDGE, EDGE), (0, 0)), "edge")
        top, left = row * CELL, column * CELL
        window = self.pixels[top : top + pixels.shape[0], left : left + pixels.shape[1]]
        pixels = pixels[: window.shape[0], : window.shape[1]]
        inked = pixels[..., 3] > 0
        window[inked] = pixels[inked]
        return left + EDGE, top + EDGE


class Packed:
    def __init__(self, models):
        self.pictures = {path.name: Image.open(path).convert("RGBA") for path in sorted(IMAGES.glob("*.webp"))}
        self.drawings, self.homes = [], {}
        for name in sorted(models):
            for part in models[name]["parts"]:
                for entry in part.get("prints", []):
                    self.gather(part, entry)
        for drawing in self.drawings:
            drawing.cut(self.pictures[drawing.name])
        self.sheets = []
        for drawing in sorted(self.drawings, key=lambda drawing: -drawing.taken.sum()):
            self.place(drawing)

    def area(self, entry):
        wide, tall = self.pictures[entry["image"]].size
        left, top, across, down = entry.get("area", (0, 0, 1, 1))
        return left * wide, top * tall, (left + across) * wide, (top + down) * tall

    def key(self, entry):
        return entry["image"], tuple(entry.get("area", ()))

    def gather(self, part, entry):
        area = self.area(entry)
        same = [drawing for drawing in self.drawings if drawing.name == entry["image"] and drawing.meets(area)]
        home = same[0] if same else Drawing(entry["image"], area)
        if not same:
            self.drawings.append(home)
        home.join(area)
        for other in same[1:]:
            home.join(other.area)
            home.uses += other.uses
            home.fixed |= other.fixed
            self.drawings.remove(other)
        home.uses.append((part, entry, area))
        home.fixed |= "axis" in entry
        for _, used, _ in home.uses:
            self.homes[self.key(used)] = home

    def place(self, drawing):
        masks = {quarters: drawing.mask(quarters) for quarters in ((0,) if drawing.fixed else (0, 1, 2, 3))}
        for sheet in [*self.sheets, None]:
            if sheet is None:
                self.sheets.append(sheet := Sheet())
            found = [(*spot, quarters) for quarters, mask in masks.items() if (spot := sheet.spot(mask))]
            if found:
                _, spot, drawing.quarters = min(found)
                drawing.spot = sheet.put(drawing, drawing.quarters, masks[drawing.quarters], spot)
                drawing.sheet = f"{FOLDER}/sheet-{self.sheets.index(sheet) + 1}.webp"
                return
        raise ValueError(f"a drawing of {drawing.name} is larger than a sheet")

    def save(self, source):
        (source / FOLDER).mkdir(parents=True)
        for number, sheet in enumerate(self.sheets, 1):
            Image.fromarray(sheet.pixels, "RGBA").save(source / FOLDER / f"sheet-{number}.webp", quality=93, method=6, exact=True)

    def moved(self, entry):
        drawing = self.homes[self.key(entry)]
        area = self.area(entry)
        left, top, right, bottom = (pick(a, b) for pick, a, b in zip((max, max, min, min), area, drawing.box))
        moved = {**entry, "image": drawing.sheet}
        wide, tall = drawing.box[2] - drawing.box[0], drawing.box[3] - drawing.box[1]
        inner = [left - drawing.box[0], top - drawing.box[1], right - drawing.box[0], bottom - drawing.box[1]]
        if "across" in entry:
            frame = Frame(entry)
            x, y = ((a - area[i]) / (area[i + 2] - area[i]) for i, a in enumerate((left, top)))
            u, v = ((a - area[i]) / (area[i + 2] - area[i]) for i, a in enumerate((right, bottom)))
            frame.crop(x, y, u, v)
            frame.turn(drawing.quarters)
            for _ in range(drawing.quarters):
                inner = [inner[1], wide - inner[2], inner[3], wide - inner[0]]
                wide, tall = tall, wide
            moved |= frame.entry()
        else:
            axis = np.array(entry["axis"], float)
            low, high = ((area[3] - row) / (area[3] - area[1]) for row in (bottom, top))
            moved["at"] = [round(float(value), 3) for value in np.array(entry["at"]) + axis * low]
            moved["axis"] = [round(float(value), 3) for value in axis * (high - low)]
        inner = [value * drawing.scale for value in inner]
        spot = [drawing.spot[0] + inner[0], drawing.spot[1] + inner[1], inner[2] - inner[0], inner[3] - inner[1]]
        return {**moved, "area": [round(value / SIZE, 5) for value in spot]}

    def part(self, part):
        return {**part, "prints": [self.moved(entry) for entry in part["prints"]]} if "prints" in part else part
