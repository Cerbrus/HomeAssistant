import numpy as np
from PIL import Image

from .bake import IMAGES

SIZE, FOLDER = 1024, "textures"
SHARED = {
    "riding-boots.webp": ("boots-and-bags.webp", (0, 0)),
    "helmet-bags.webp": ("boots-and-bags.webp", (0, 512)),
    "hiking-boots.webp": ("household.webp", (0, 752)),
    "helmet-visor.webp": ("helmet-left.webp", (0, 812)),
}


class Packed:
    def __init__(self):
        self.sheets, self.places = {}, {}
        for path in sorted(IMAGES.glob("*.webp"), key=lambda path: (path.name in SHARED, path.name)):
            drawing = Image.open(path).convert("RGBA")
            sheet, spot = SHARED.get(path.name, (path.name, (0, 0)))
            crop = drawing.getbbox() if path.name in SHARED else (0, 0, *drawing.size)
            crop = (0, crop[1], drawing.width, crop[3]) if drawing.width == SIZE else crop
            wide, tall = crop[2] - crop[0], crop[3] - crop[1]
            picture = self.sheets.setdefault(sheet, Image.new("RGBA", (SIZE, SIZE)))
            under = np.asarray(picture)[spot[1] : spot[1] + tall, spot[0] : spot[0] + wide, 3]
            if under.shape != (tall, wide) or (sheet != path.name and under.any()):
                raise ValueError(f"{path.name} does not fit on {sheet}")
            picture.paste(drawing.crop(crop), spot)
            self.places[path.name] = (sheet, spot, crop, drawing.size)

    def save(self, source):
        (source / FOLDER).mkdir(parents=True)
        for name, picture in self.sheets.items():
            picture.save(source / FOLDER / name, quality=93, method=6, exact=True)

    def moved(self, entry):
        sheet, spot, crop, size = self.places[entry["image"]]
        left, top, wide, tall = (value * size[i % 2] for i, value in enumerate(entry.get("area", (0, 0, 1, 1))))
        moved = {**entry, "image": f"{FOLDER}/{sheet}"}
        if "across" in entry:
            right, bottom = min(left + wide, crop[2]), min(top + tall, crop[3])
            x, y = max(left, crop[0]), max(top, crop[1])
            at, across, up = (np.array(entry[key], float) for key in ("at", "across", "up"))
            start = (left + wide - right) if entry.get("mirror") else (x - left)
            at = at + across * start / wide + up * (top + tall - bottom) / tall
            numbers = {"at": at, "across": across * (right - x) / wide, "up": up * (bottom - y) / tall}
            moved |= {key: [round(float(value), 3) for value in values] for key, values in numbers.items()}
            left, top, wide, tall = x, y, right - x, bottom - y
        area = (spot[0] + left - crop[0], spot[1] + top - crop[1], wide, tall)
        return {**moved, "area": [round(value / SIZE, 5) for value in area]}

    def part(self, part):
        return {**part, "prints": [self.moved(entry) for entry in part["prints"]]} if "prints" in part else part
