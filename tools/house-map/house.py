import json
from pathlib import Path

from models import MODELS, SYMBOLS
from models.parts import OAK, OFF_WHITE as W, STAIR_WOOD, STEEL, VANITY, WOODS

COLUMNS = {"front": [{"side": "right", "from": a, "to": b} for a, b in ((10, 40), (630, 670))], "back": [{"side": "left", "from": a, "to": b} for a, b in ((10, 40), (640, 670))]}

X = lambda x: round(40 + (x - 30) * 600 / 597, 1)
Y = lambda y: round(345 + (y - 30) * 620 / 627, 1)

PLANKS, OSB, WALL = "#a98f70", "#c0a67f", "#dcdddb"

ROOM_NAME = 15

class Floor:
    def __init__(self, prefix):
        self.prefix, self.walls, self.openings, self.areas, self.furniture, self.items, self.lamps = prefix, [], [], [], [], [], []

    def name(self, kind):
        return f"{self.prefix}-{kind}{len(getattr(self, {'w': 'walls', 'o': 'openings', 'a': 'areas', 'f': 'furniture'}[kind]))}"

    def wall(self, x1, y1, x2, y2, thickness, **more):
        self.walls.append({"id": self.name("w"), "x1": x1, "y1": y1, "x2": x2, "y2": y2, "thickness": thickness, **more})

    def between(self, x0, y0, x1, y1, **more):
        a, b, c, d = X(x0), Y(y0), X(x1), Y(y1)
        if c - a > d - b:
            t = d - b
            self.wall(round(a + t / 2, 2), round((b + d) / 2, 2), round(c - t / 2, 2), round((b + d) / 2, 2), round(t, 2), **more)
        else:
            t = c - a
            self.wall(round((a + c) / 2, 2), round(b + t / 2, 2), round((a + c) / 2, 2), round(d - t / 2, 2), round(t, 2), **more)

    def shell(self):
        self.wall(25, 330, 25, 980, 30)
        self.wall(25, 330, 655, 330, 30, columns=COLUMNS["back"])
        self.wall(655, 330, 655, 980, 30)
        self.wall(25, 980, 655, 980, 30, columns=COLUMNS["front"])

    def door(self, x0, y0, x1, y1):
        flat = x1 - x0 > y1 - y0
        self.openings.append({"id": self.name("o"), "type": "door", "x": round((X(x0) + X(x1)) / 2, 1), "y": round((Y(y0) + Y(y1)) / 2, 1), "length": round(max(x1 - x0, y1 - y0), 1), "angle": 0 if flat else 90, "motion": "fixed", "inactiveColor": "#3a3f45"})

    def window(self, x0, x1, y, panes, sill, height, **more):
        a, b = X(x0), X(x1)
        for i in range(panes):
            self.openings.append({"id": self.name("o"), "type": "window", "x": round(a + (b - a) * (i + .5) / panes, 2), "y": y, "length": round((b - a) / panes, 2), "angle": 0, "motion": "fixed", "sill": sill, "openingHeight": height, **more})

    def area(self, name, points, color=PLANKS, texture="planks", **more):
        self.areas.append({"id": self.name("a"), "name": name, "points": [{"x": X(x), "y": Y(y)} for x, y in points], "color": color, "opacity": 1, "labelSize": ROOM_NAME, **({"texture": texture} if texture else {}), **more})

    def shelve(self, x0, y0, x1, y1, low, tall, color):
        self.put("block", x0, y0, x1, y1, low, tall, color, flat=True)
        shelf = {"x": [round(X(x0), 1), round(X(x1), 1)], "y": [round(Y(y0), 1), round(Y(y1), 1)], "low": low, "tall": tall, "color": color}
        next(wall for wall in self.walls if wall["x1"] == wall["x2"] == 655).setdefault("shelves", []).append(shelf)

    def put(self, kind, x0, y0, x1, y1, low, tall, color="#9e9e9e", **more):
        turned = more.get("angle", 0) % 180 == 90
        w, h = x1 - x0, y1 - y0
        self.raw(kind, X((x0 + x1) / 2), Y((y0 + y1) / 2), *((h, w) if turned else (w, h)), low, tall, color, **more)

    def raw(self, kind, x, y, w, h, low, tall, color="#9e9e9e", **more):
        self.furniture.append({"id": more.pop("id", self.name("f")), "type": kind, "x": x, "y": y, "w": round(w, 2), "h": round(h, 2), "height3d": tall, "color": color, "elevation": {"from": low}, **more})

    def lamp(self, id, x, y, z, power=1.5, reach=560, kelvin=2700, **more):
        self.lamps.append({"id": id, "at": [x, y, z], "kelvin": kelvin, "power": power, "reach": reach, **more})

    def lego(self, *sets, x=0, y=0, low=0):
        for name, dx, dy, lift, angle in sets:
            kind = f"lego-{name}"
            size = MODELS[kind]["size"]
            self.raw(kind, round(x + dx, 1), round(y + dy, 1), size["width"], size["depth"], low + lift, size["height"], id=f"{self.prefix}-{kind}", angle=angle, outside="always")

    def item(self, id, entity, kind, icon, name, x, y, low, size=28, states=None, mapped=True, **more):
        entry = {"id": id, "kind": kind, "icon": icon, "name": name, "size": size, "showState": False, "x": X(x) if mapped else x, "y": Y(y) if mapped else y, "elevation": {"from": low}, **more}
        if entity: entry["entity"] = entity
        if states: entry["stateColor"] = states
        self.items.append(entry)

PING = [{"state": "on", "color": "#66bb6a"}, {"state": "off", "color": "#ef5350"}, {"color": "#8c98a8"}]
PRESENT = [{"state": "unavailable", "color": "#8c98a8"}, {"state": "unknown", "color": "#8c98a8"}, {"state": "triggered", "color": "#ef5350"}, {"color": "#66bb6a"}]
INFO = {"tap_action": {"action": "more-info"}}
HEAT = {"entity": "climate.heating_zone", "activeColor": "#ff8a50", "tap_action": {"action": "more-info"}}
TOGGLE = {"tap_action": {"action": "toggle"}, "hold_action": {"action": "more-info"}, "activeColor": "#ffd54f"}

ALUMINIUM, ANTHRACITE, WHITE = "#c3c8cd", "#3a3f45", "#f1f1ef"

f = Floor("first")
f.shell()
SAGE, WALLPAPER, SOOT = "#98a191", "#928f82", "#121314"
f.walls[0]["finishes"] = [{"side": "left", "color": SOOT, "from": Y(354), "to": Y(388)}]
TILES, SHOWER = "#7c776c", (X(335.5), 965)
f.walls[3]["finishes"] = [{"side": "left", "color": TILES, "from": X(335.5), "to": X(425), "texture": "tiles", "seam": SHOWER[0]}]
f.walls[2]["finishes"] = [{"side": "right", "color": SOOT, "from": Y(299), "to": Y(344)}]
for rect in ((349, 30, 359, 299), (519.4, 519, 529.4, 575), (519.4, 565, 627, 575), (505, 299, 515, 344)):
    f.between(*rect)
f.between(349, 289, 627, 299, finishes=[{"side": "right", "color": SOOT, "from": X(601), "to": X(627)}])
f.between(505, 344, 627, 354, finishes=[{"side": "left", "color": SOOT, "from": X(601), "to": X(627)}])
f.between(593, 299, 601, 344, finishes=[{"side": "left", "color": SOOT}])
f.between(391, 289, 401, 524, finishes=[{"side": "right", "color": WALLPAPER, "from": Y(299), "to": Y(388), "texture": "wallpaper"}])
f.between(30, 388, 401, 398, finishes=[{"side": "left", "color": SOOT, "from": X(30), "to": X(60)}, {"side": "left", "color": WALLPAPER, "texture": "wallpaper"}], frame="studs", bricks=X(68))
f.between(60, 354, 68, 388, finishes=[{"side": "left", "color": SAGE}, {"side": "right", "color": SOOT}])
f.between(30, 346, 68, 354, finishes=[{"side": "left", "color": SAGE}, {"side": "right", "color": SOOT}, {"side": "end", "color": SAGE}])
f.between(396, 519, 529.4, 529, finishes=[{"side": "right", "color": TILES, "from": X(396), "to": X(440), "texture": "tiles", "seam": SHOWER[0]}])
f.between(317.85, 519, 335.5, 657, finishes=[{"side": "left", "color": TILES, "texture": "tiles", "seam": SHOWER[1]}], frame="pipes", niche={"side": "left", "from": SHOWER[1] - 90, "to": SHOWER[1], "low": 118, "tall": 32, "depth": 9.9, "hole": 12, "proud": 0.2, "color": "#121315"})
f.between(425, 597, 434, 657, finishes=[{"side": "right", "color": TILES, "texture": "tiles", "seam": SHOWER[1]}, {"side": "start", "color": TILES, "texture": "tiles", "seam": Y(597)}])
f.between(317.85, 519, 401, 529, finishes=[{"side": "right", "color": TILES, "texture": "tiles", "seam": SHOWER[0]}])
for rect in ((430, 289, 505, 299), (515, 289, 593, 299), (391, 304, 401, 386), (391, 404, 401, 492), (441.9, 519, 516.5, 529)):
    f.door(*rect)
f.window(30, 258, 330, 3, .28, 150)
f.window(398, 627, 330, 3, .28, 150)
OFFICE_WINDOW = (46, 137, 228, 319)
for left, right in zip(OFFICE_WINDOW, OFFICE_WINDOW[1:]):
    f.openings.append({"id": f.name("o"), "type": "window", "x": round((left + right) / 2, 2), "y": 980, "length": round(right - left, 2), "angle": 0, "motion": "fixed", "sill": .28, "openingHeight": 150, "foil": 69})
f.window(465.8, 540.4, 980, 1, .56, 65, hammered=True, frame=11, sills=[{"width": 79, "depth": 14, "shift": -10, "low": 137, "tall": 3, "color": OAK, "texture": "wood"}])
f.area("Bedroom", [(30, 30), (354, 30), (354, 294), (396, 294), (396, 393), (30, 393)])
f.area("Den", [(354, 30), (627, 30), (627, 294), (354, 294)])
f.area("Office", [(30, 393), (396, 393), (396, 524), (326.7, 524), (326.7, 657), (30, 657)])
f.area("Landing", [(396, 294), (627, 294), (627, 354), (531, 354), (531, 519), (529, 519), (529, 524), (396, 524)])
f.area("Bathroom", [(429.5, 524), (524.4, 524), (524.4, 570), (627, 570), (627, 657), (429.5, 657)], "#7d7c79", "tiles", seam=SHOWER[0])
f.area("Shower", [(326.7, 524), (429.5, 524), (429.5, 657), (326.7, 657)], "#8a8272", "tiles", seam=SHOWER[0])

f.put("ikea-malm-bed", 30, 80, 239, 256, 0, 100, "#605d62")
f.put("ikea-detolf", 309, 34, 346, 77, 0, 163, "#e4e6e8")
f.put("bedside", 309, 81, 349, 121, 0, 55, W, angle=90)
f.put("director", 298, 127, 346, 183, 0, 88, angle=90)
for x in (68, 168): f.put("ikea-pax", x, 327, x + 100, 388, 0, 201, W, angle=180)
f.put("ikea-helmer", 30, 303, 58, 346, 0, 69, "#6f757c", angle=180)
for y, middle, kind in ((329, 177.5, "hat-feather"), (299, 180, "hat-leather"), (269, 181, "hat-felt")):
    size = MODELS[kind]["size"]
    f.put(kind, 30, y - size["width"] / 2, 42, y + size["width"] / 2, round(middle - size["height"] / 2, 1), size["height"], angle=270)
f.put("radiator-wide", 36, 34, 262, 44, 12, 45, WHITE, **HEAT)
f.put("block", 31, 22, 258, 50, 66, 3, W)
f.put("block", 268, 71, 270, 73, 0, 0.1, W)
f.furniture.pop()
f.put("ics-2000", 332.4, 94.65, 345, 107.35, 12, 3.46, "#1d1e20", id="ics-2000", angle=90)
f.put("round", 145, 189, 185, 229, 243, 7, "#2b2d31", entity="light.lamp", activeColor="#ffd54f", lamp="bedroom")
f.put("round", 148, 192, 182, 226, 242, 2, "#f1efe6", entity="light.lamp", activeColor="#ffe9a8", lamp="bedroom")

f.put("bookcase", 359, 58, 394, 278, 0, 202, W, angle=270)
f.put("ikea-pax-knobs", 565, 80, 627, 180, 0, 201, W, angle=90)
f.put("radiator-wide", 396, 34, 618, 44, 12, 45, WHITE, **HEAT)
f.put("block", 398, 22, 625, 50, 66, 3, W)
f.put("round", 470.5, 142, 510.5, 182, 243, 7, "#2b2d31", lamp="den")
f.put("round", 473.5, 145, 507.5, 179, 242, 2, "#f1efe6", lamp="den")
f.shelve(515, 299, 593, 344, 217, 3, W)
f.shelve(515, 302, 593, 344, 166, 3, W)
f.shelve(515, 320, 593, 322, 156, 2, "#8b8f94")
f.put("block", 30, 354, 60, 388, 0, .5, SOOT, id="chimney-bedroom")
f.put("block", 601, 299, 627, 344, 0, .5, SOOT, id="chimney-den")
f.put("block", 30, 354, 60, 388, .5, 273, SOOT, id="flue-bedroom", flue="inside")
f.put("block", 601, 299, 627, 344, .5, 273, SOOT, id="flue-den", flue="inside")

f.put("block", 412, 310, 480, 450, 0, 1, "#1d1e20")
for y, h in ((321, 14), (344, 11), (364, 12), (385, 11), (405, 11), (425, 14)): f.put("block", 412, y, 480, y + h, .2, 1.3, "#b7a468")
f.put("block", 522, 458.5, 531, 565, -23, 113, W)
f.put("block", 522, 449.5, 523, 458.5, -23, 113, W)
f.put("block", 523, 449.5, 531, 458.5, -23, 113, ANTHRACITE, id="stair-pole-top")
f.put("stair-trim", 520, 446.5, 533, 565, 90, 4, OAK)
f.put("block", 520, 446.5, 533, 449.5, 0, 90, OAK)
f.put("block", 529, 354, 531, 449.5, -30, 29.5, STAIR_WOOD)
f.put("block", 527, 354, 531.3, 446.5, -.5, 1, ALUMINIUM)
f.put("block", 531, 344, 627, 354, -23, 22.4, W)
f.put("block", 531, 557, 627, 565, -23, 17, W)
f.put("block", 531, 555, 627, 565, -6, 6, OAK)

f.put("ikea-mikael-desk", 30, 398, 170, 473, 0, 148)
f.put("ikea-helmer", 135, 418, 163, 461, 0, 69, "#2a2c30")
f.put("ikea-jonaxel", 172, 398, 252, 436, 0, 160)
f.put("ikea-kallax-1x4-shelves", 254, 398, 296, 437, 0, 147)
f.put("power-supply", 258.6, 417.5, 278.1, 435.3, 74.3, 14, "#1c1d20")
f.put("ikea-lack-shelf", 30, 398, 254, 424, 192, 5, W)
f.put("ikea-lack-shelf", 30, 424, 56, 625, 192, 5, W, angle=90)
f.put("sword", 311.85, 536, 317.85, 566, 72, 134.2, angle=90)
f.put("plastic-bin", 288.8, 521.5, 313.8, 546.5, 0, 28, "#dfe1de")
f.put("mesh-bin", 288.8, 549.5, 313.8, 574.5, 0, 30, "#66686a")
f.put("pc-tower", 281.8, 592, 302.8, 637, 0, 46, "#17181b", angle=180)
f.put("ikea-styrspel", 198.9, 520.5, 269.9, 589.5, 0, 123, angle=8)
f.put("ikea-mikael-cabinet", 31.4, 588, 74.4, 638, 0, 70, angle=180)
f.put("printer", 32.9, 591, 72.9, 635, 70, 13.9, angle=180, entity="sensor.canon_ts5100_series")
f.put("office-desk", 77.6, 577, 316.4, 657, 0, 74, angle=180)
f.put("monitor", 205.4, 633.5, 258.4, 655.5, 74, 45, angle=180)
f.raw("monitor", X(179.9), Y(637.4), 53, 22, 74, 45, angle=196)
f.raw("laptop", X(274.4), Y(631.5), 31.2, 22, 74, 42.5, angle=158)
f.raw("ikea-skurup", X(284.4), Y(632), 60, 40, 74, 71.1, angle=180)
f.put("block", 174.4, 587.5, 264.4, 627.5, 74, .4, "#1b1d20", id="desk-mat")
f.put("keyboard", 214.4, 598, 245.4, 619, 74.4, .85, angle=180)
f.put("block", 195.9, 600, 203.4, 612, 74.4, 3.6, "#2c2f34", id="mouse")
f.put("block", 225.9, 642, 240.4, 649, 75.2, 2.6, "#202226", id="thinkpad-dock")
f.put("block", 233.4, 635, 239.9, 638.4, 75.2, 1.5, "#1b1c1f", id="pi-hole-2-box")
f.put("block", 234, 635.4, 238.2, 638, 76.7, .15, "#f4f6f7", id="pi-hole-2-screen")
f.put("block", 222.4, 637, 224.4, 646, 75.2, 1.4, "#b3282d")
f.put("sewing-machine", 91, 609, 143, 629, 74, 31, angle=180)
f.put("radiator-wide", 36, 643, 294, 653, 12, 45, WHITE, angle=180, **HEAT)
f.put("block", 30, 637, 317, 665, 66, 3, W)
f.put("round", 160, 485, 200, 525, 243, 7, "#2b2d31", entity="switch.lights_office", activeColor="#ffd54f", lamp="office")
f.put("round", 163, 488, 197, 522, 242, 2, "#f1efe6", entity="switch.lights_office", activeColor="#ffe9a8", lamp="office")

TRIM, TRIM_DEPTH = "#454c54", 1.2
for id, left, right, low, tall in (("post", 452, 459.2, 0, 250), ("beam", 459.2, 532, 204.8, 9.2), ("side", 523.6, 532, 0, 204.8)):
    f.raw("block", (left + right) / 2, 838.4 + TRIM_DEPTH / 2, right - left, TRIM_DEPTH, low, tall, TRIM, id="bathroom-trim-" + id, outside="always")

SHOWER_DOOR = {"at": [round(X(429.5), 1), round(Y(529), 1)], "turn": 90, "handle": [round(X(429.5), 1), round(Y(590.5), 1), 106]}
f.put("glassbox", 429, 529, 430, 597, 2.5, 200.5, "#9fb4c0", door="shower-door", swing=SHOWER_DOOR)
f.put("block", 425, 529, 434, 597, 0, 2.5, "#211f1d", texture="stone", id="shower-ridge")
f.put("glass-knob", 424.95, 589, 434.05, 592, 104, 3, "#c3c8cd", angle=90, door="shower-door")
f.put("rain-shower", 361.3, 615, 399.3, 657, 0, 212, angle=180)
f.put("block", 325.7, 566, 335.7, 657, 118, 32, "#121315", flat=True)
f.put("shower-drain", 350.3, 638, 410.3, 645, 0, .3)
f.put("basin-cabinet", 434, 598, 474, 656, 32, 50, VANITY, texture="wood", angle=270)
f.put("basin", 434, 597, 476, 657, 72, 14, "#f4f5f6", angle=270)
f.put("block", 448, 604, 472, 650, 86, .5, "#d3d7db", flat=True)
f.put("basin-tap", 436, 624, 453, 630, 86, 17, "#b9bec4", angle=270)
f.put("wall-basket", 434, 599, 454, 655, 128, 90, angle=270)
f.put("block", 608, 575, 627, 657, 0, 115, "#1f2422", texture="herringbone")
f.put("block", 607.1, 575, 627, 657, 115, 4, OAK)
f.put("block", 607, 607, 608, 627, 92, 14, "#c3c8ce")
f.put("wall-toilet", 555, 599, 608, 635, 0, 43, "#f4f5f6", angle=90)
f.put("block", 463.8, 655.1, 542.4, 669.1, 137, 3, OAK, flat=True)
f.put("floor-heating", 335.5, 529, 608, 657, .1, 1.4, "#d9d6cc", **HEAT)
f.put("round", 411, 599, 425, 613, 246, 3, W, entity="switch.bathroom_fan", activeColor="#4fc3f7")
f.put("round", 606, 578, 620, 592, 246, 3, W, entity="switch.bathroom_fan", activeColor="#4fc3f7")

f.item("light-bedroom", "light.lamp", "light", "mdi:lightbulb", "Bedroom light", 165, 209, 236, **TOGGLE)
f.item("light-office", "switch.lights_office", "light", "mdi:lightbulb", "Office light", 180, 505, 236, **TOGGLE)
f.item("ics-2000-marker", None, "generic", "mdi:remote", "KaKu ICS-2000", 338.7, 101, 17, 20)
f.item("printer", "sensor.canon_ts5100_series", "sensor", "mdi:printer", "Printer", 53.9, 612, 92, states=PRESENT, **INFO)
f.item("pi-hole-2", "binary_sensor.pi_hole_2_online", "binary_sensor", "mdi:pi-hole", "Pi-hole 2", 236.6, 636.7, 79, 20, PING, tap_action={"action": "navigate", "navigation_path": "/cerbrus-home/pis"})
FAN = {"tap_action": {"action": "call-service", "service": "script.turn_on", "service_data": {"entity_id": "script.toggle_bathroom_fan"}}, "hold_action": {"action": "more-info"}, "activeColor": "#4fc3f7"}
f.item("fan-shower", "switch.bathroom_fan", "fan", "mdi:fan", "Bathroom fan, shower", 418, 606, 240, 24, **FAN)
f.item("fan-toilet", "switch.bathroom_fan", "fan", "mdi:fan", "Bathroom fan, toilet", 613, 585, 240, 24, **FAN)

PITCH = {"eave": 10, "ridge": 235, "from": 315, "to": 995}
SOLAR, POWER = "sensor.solis_inverter_1002020226290079_solis_ac_output_total_power", "sensor.dsmr_reading_electricity_currently_delivered"
a = Floor("attic")
a.shell()
blocks = lambda *sides: [{"side": side, "color": "#d3d0c7", "texture": "brick", "course": 8.2} for side in sides]
for wall in a.walls:
    if wall["x1"] == wall["x2"]: wall["finishes"] = blocks("left" if wall["x1"] == 25 else "right")
for rect in ((349, 30, 359, 299), (349, 289, 401, 299), (391, 289, 401, 657)): a.between(*rect, finishes=blocks("left", "right", "start", "end"))
a.openings.append({"id": "attic-passage", "type": "passage", "x": X(396), "y": round((Y(334) + Y(417)) / 2, 1), "length": 82, "angle": 90, "openingHeight": 130, "arch": {"color": "#d3d0c7", "mortar": "#9d988d"}})
a.area("Storage", [(29, 29), (354, 29), (354, 294), (396, 294), (396, 658), (29, 658)], OSB, texture="bitumen")
a.area("Storage", [(354, 29), (628, 29), (628, 658), (396, 658), (396, 294), (354, 294)], OSB, texture="bitumen")
HATCH = (479, 665)
a.raw("block", *HATCH, 65, 93, 0, 1, W)
a.raw("block", *HATCH, 58, 87, .5, 1.5, OAK)
a.raw("loft-ladder", *HATCH, 58, 87, 1.5, 20, OAK)
a.put("access-point", 463.5, 599.5, 480.5, 616.5, 0, 3.4, "#f3f4f5")
a.put("desk-switch", 438, 617, 454, 627, 0, 2.6, "#1c1e21", angle=180)
a.put("inverter", 401, 437, 419.5, 470, 62, 57, "#f3f4f5", angle=270, entity=SOLAR)
for x in (210, 511): a.put("light-tube", x - 30, 341.5, x + 30, 345.5, 226, 4, "#fbfdff", lamp=f"attic-{x}", hanging=True)
a.item("access-point-attic", "binary_sensor.access_point_attic", "binary_sensor", "mdi:access-point", "Access point attic", 472, 608, 36, 20, states=PING, **INFO)
a.item("switch-attic", "binary_sensor.switch_attic", "binary_sensor", "mdi:switch", "Switch attic", 446, 622, 4, 20, states=PING, **INFO)

a.item("inverter", SOLAR, "sensor", "mdi:solar-power", "Solar inverter", 412, 453.5, 128, 20, showState=True, color="#ffb300", **INFO)

f.lego(("pirate-bay", 0, 0, 163, 45), x=X(327.5), y=Y(55.5))
f.lego(("stormtrooper", -9, -11, 0, 315), ("red-five", -9, 6, 0, 310), ("scout-trooper", 7, -9, 0, 50), ("captain-rex", 8, 9, 0, 55), x=X(327.5), y=Y(55.5), low=119.8)
f.lego(("darth-vader", -9, -11, 0, 10), ("tie-pilot", 6, -12, 0, 0), ("dark-trooper", 0, 3, 0, 5), ("boba-fett", 10, 9, 0, 350), ("sith-trooper", -9, 13, 0, 15), x=X(327.5), y=Y(55.5), low=81.8)
f.lego(("blacksmith", 2, -3, 43.8, 0), ("minifigures", 0, -12, 5, 90), ("corvette", 0, 7, 5, 172), x=X(327.5), y=Y(55.5))
f.lego(("tree-house", 0, 612, 0, 270), ("crafting-table", -3, 586, 0, 270), ("yoda", -2, 561, 0, 270), ("tank", -5.4, 524, 0, 90), ("brickheadz", 7.4, 524, 0, 270), ("sauron", 7, 494, 0, 270), ("tow-truck", -0.7, 464.7, 0, 283), ("volvo-hauler", 10, 412.7, 0, 326), ("mini-hauler", 7, 428, 0, 322), x=X(43), low=197, y=Y(0))
f.lego(("bulldozer", 96.7, 0, 0, 0), ("crocodile", 140, 0, 0, 0), ("crane", 178.5, 0, 0, 0), ("excavator", 239.5, 0, 0, 0), x=X(0), y=Y(411), low=197)
f.lego(("mandalorian", 75, 0, 148, 0), ("jango-fett", 89, 0, 148, 0), ("commander-cody", 103, 0, 148, 0), ("ford-t", 129.2, 0, 111, 8), ("hogwarts", 274, 10, 147, 0), x=X(0), y=Y(407.5))

white, green, zinc = "#f0f1f2", "#1f3a2e", "#8f959b"
OUT, LOOSE, BITUMEN = {"outside": True}, {"outside": "always"}, "#3d3f42"
g = Floor("outside-ground")
g.raw("block", 496.5, 159.5, 347, 311, 252, 22, "#414d56", **LOOSE)
g.raw("block", 497.5, 160.5, 345, 309, 275, 1.5, BITUMEN, texture="bitumen", **LOOSE)
g.raw("block", 670.2, 159.5, .4, 311, 252, 24.5, "#b9bab8", texture="cut", **LOOSE)
for x, y, w, d in ((496, 6, 348, 6), (325, 162.5, 6, 307)): g.raw("block", x, y, w, d, 273, 6, "#cfd3d6", **LOOSE)
g.raw("block", 182.5, 1001, 281, 12, 230, 26, white, **OUT)
g.raw("block", 167, 309, 250, 12, 230, 26, white, **OUT)
g.raw("block", 438.5, 6, 112, 12, 214, 22, white, **OUT)
chrome = "#c3c8cd"
for kind, x, y, w, d, low, angle in (
    ("wall-access-point", 41.7, 386.5, 17, 3.4, 38, 270), ("home-base", 56, 926, 11, 11, 0, 270), ("modem-gateway", 386.5, 944, 16, 16, 0, 0), ("thermostat", 361, 614.1, 10.1, 2.2, 151, 0),
    ("rack-switch", 420, 739.6, 4.4, 18, 155, 270), ("fuse-box", 418.2, 707, 55.4, 14.3, 108, 270), ("chromecast", 385.8, 737.6, 16, 1.6, 95, 270), ("smart-meter", 416.5, 697, 20, 11, 70, 270), ("gas-meter", 420.5, 700, 28, 18.4, 16, 270),
): g.raw(kind, x, y, w, d, low, MODELS[kind]["size"]["height"], id=kind, angle=angle)
for name, x in (("server-pi", 414.6), ("home-assistant-pi", 417.8), ("pi-hole-1", 421)): g.raw("raspberry-pi", x, 712, 10, 3.2, 158, 7, "#1c1e21", id=name, angle=270)
for kind, x, y, w, d, angle in (
    ("kitchen-tap", 620, 562.2, 15.2, 13.6, 180), ("coffee-machine", 623.1, 640.3, 19, 31, 120), ("knife-block", 627, 503, 14, 8, 180),
    ("utensils", 630.5, 493, 9, 9, 90), ("paper-roll", 627, 517, 14, 14, 90), ("spice-rack", 631, 614.5, 33, 12, 90), ("soap-pump", 629.5, 574, 7, 7, 90), ("cutting-boards", 616, 354.5, 19, 48, 90), ("hand-scanner", 628, 533, 9, 17, 270),
): g.raw(kind, x, y, w, d, 92, MODELS[kind]["size"]["height"], chrome, id=kind, angle=angle)
for name, x, y, wide, angle in (("window", 242.5, 893, 225, 180), ("wall", 95, 728, 230, 270)): g.raw(f"cushions-{name}", x, y, wide, 96, 0, 90, "#988c7d", id=f"cushions-{name}", angle=angle)
for name, x, y, angle in (("window", 140.5, 874, 180), ("wall", 99.5, 832.3, 270)): g.raw("armrest-tray", x, y, 21.5, 37, 37.8, 22.4, "#222123", id=f"armrest-tray-{name}", angle=angle)
g.raw("wall-tap", 361, 279, 16, 24, 98, 12, chrome, id="tap-utility-room", angle=270)
g.raw("tap", 539, 953, 4, 13, 86, 16, chrome, id="tap-toilet", angle=270)
g.raw("block", 571, 970, 47, 14, 144, 3, OAK, id="toilet-sill", flat=True)
g.raw("mailbox", 391, 1003, 35, 16, 76, 46, "#2f3541", id="mailbox", **OUT)
g.raw("doorbell", 408, 996.4, 5.3, 2.8, 136, 16, "#1b1d20", id="doorbell", entity="image.doorbell_last_event", **OUT, **INFO)
g.raw("door-canopy", 512, 1028, 66, 250, 172, 82, green, id="door-canopy", angle=90, **OUT)
for x, y in ((44.5, 997.5), (320.5, 997.5), (47.5, 312.5), (286.5, 312.5)): g.raw("block", x, y, 5, 5, 48, 182, white, **OUT)
for x in (386.5, 490.5): g.raw("block", x, 9.5, 5, 5, 0, 214, white, **OUT)
g.raw("block", 322.5, 178, 13, 152, 216, 22, white, **OUT)
g.raw("block", 324.5, 178, 1.5, 142, 194, 22, "#dfe2e4", **OUT)
for y in (104.5, 251.5): g.raw("block", 326.5, y, 5, 5, 64, 152, white, **OUT)
g.raw("wall-lantern", 542, 1000.5, 16, 11, 157, 33, "#dfe3e4", id="lantern-front", lamp="front-door", entity="switch.front_door_light", **TOGGLE, **OUT)
g.raw("wall-lantern", 343, 6.5, 16, 11, 166, 33, "#dfe3e4", id="lantern-back", lamp="back-door", angle=180, **OUT)

g.lego(("horse", -11, 6, 163, 100), ("defender-technic", 6, 0, 163, 75), x=319.5, y=379.5)
g.lego(("bmw", 0, 0, 0, 62), ("train", -10, 14, 0, 40), ("mini-defender", -3, 17, 0, 70), x=319.5, y=379.5, low=119.8)
g.lego(("beetle", -9, -4, 0, 95), ("fiat-500", -8, -6, 13, 115), ("camper", 8, -3, 0, 85), ("mini-fiat", -4, 16, 0, 80), ("mini-camper", 1, 15.5, 0, 90), x=319.5, y=379.5, low=81.8)
g.lego(("mini-cooper", -1, 8, 0, 165), ("caravan", 6, -11, 0, 0), ("mini-mini", -11, -7, 0, 150), x=319.5, y=379.5, low=43.8)
g.lego(("fat-boy", -10, -1, 0, 95), ("london-bus", 9, -2, 0, 88), ("ducati", 9, -2, 18, 80), ("mini-bus", -1, 12, 0, 80), ("mini-motorbike", -7, 17.5, 0, 100), x=319.5, y=379.5, low=5)
g.lego(("defender-classic", 375, 638, 147, 95))

for name, x, y, w, angle in (("street", 590, 861.7, 100, 0), ("side", 638.7, 764, 198, 90), ("garden", 590, 666.3, 100, 0)):
    kind = f"stringer-{name}"
    g.raw(kind, x, y, w, 3, 0, MODELS[kind]["size"]["height"], ANTHRACITE, id=kind, angle=angle)
g.raw("block", X(526.5), Y(454), 9, 9, 0, 252, ANTHRACITE, id="stair-pole")

u = Floor("outside-first")
u.raw("block", 182.5, 996, 273, 2.4, -19, 89, green, texture="cladding", id="office-panel", **OUT)
u.raw("block", 182.5, 1001, 281, 12, 217, 26, white, **OUT)
u.raw("block", X(144.5), 309, 242, 12, 217, 26, white, **OUT)
u.raw("block", X(511.5), 309, 242, 12, 217, 26, white, **OUT)
u.raw("block", 340, 1020, 664, 14, 262, 11, zinc, **LOOSE)
u.raw("block", 340, 290, 664, 14, 262, 11, zinc, **LOOSE)
BRICK = "#96604c"
for x, y in ((657, 1007), (318, 309)):
    g.raw("round", x, y, 8, 8, 0, 275, "#dfe2e4", **OUT)
    u.raw("round", x, y, 8, 8, 0, 262, "#dfe2e4", **OUT)
g.raw("round", 324.5, 296, 8, 8, 0, 248, "#dfe2e4", **OUT)

def masonry(floor, kind, x, y, low, angle, name=None):
    size = MODELS[kind]["size"]
    floor.raw(kind, x, y, size["width"], size["depth"], low, size["height"], BRICK, id=name or kind, angle=angle, **OUT)

masonry(g, "sill-living", 182.5, 993.5, 42, 90)
masonry(g, "sill-dining", 167, 316.5, 46, 270)
masonry(g, "sill-extension", 328.5, 178, 60, 180)
masonry(u, "sill-bathroom", 515.5, 992.5, 134, 90)
for x, name in ((155, "bedroom"), (525, "den")): masonry(u, "sill-bedroom", x, 317.5, 64, 270, f"sill-{name}")
masonry(g, "door-bricks", 461, 995.3, 210, 0)
SIDES = {"front": (0, 995, 1), "back": (180, 315, -1), "extension-back": (180, 12, -1), "extension-side": (90, 329, -1)}
def mounted(kind, side, along, middle, name=None):
    angle, wall, away = SIDES[side]
    size = MODELS[kind]["size"]
    out = wall + away * size["depth"] / 2
    x, y = (out, along) if side == "extension-side" else (along, out)
    masonry(g, kind, x, y, middle - size["height"] / 2, angle, f"{name or kind}-{side}")

for along, name in ((102, "air-bricks-left"), (343, "air-bricks-right")): mounted("air-bricks", "front", along, 14.25, name)
for along, name in ((100, "air-bricks-right"), (272, "air-bricks-left")): mounted("air-bricks", "back", along, 14.25, name)
mounted("air-bricks-extension", "extension-back", 553.5, 29.25)
mounted("air-bricks-extension", "extension-side", 263, 29.25)
mounted("round-vent", "front", 153, 9)
mounted("round-vent", "back", 126, 15.4)
mounted("outside-socket", "front", 183, 10.5)
mounted("outside-socket", "front", 595, 10.5, "outside-socket-door")
mounted("outside-tap", "front", 358, 59)
mounted("outside-tap-brass", "extension-side", 263, 57)
mounted("louver-vent", "extension-side", 270, 197)
g.raw("block", 328.2, 178, 1.6, 142, 65, 39.5, green, texture="cladding", id="extension-panel", **OUT)
masonry(g, "panel-sill", 331.8, 178, 104, 180)
g.raw("block", 476.5, 995.6, 307, 1.2, 244, 6.5, BRICK, texture="brick", id="brick-ledge", **OUT)
g.raw("block", 476.5, 995.15, 307, .3, 243, 1, "#4d342b", id="brick-ledge-shadow", **OUT)

h = Floor("house")
for x, cap, half, pipe, lead, angle, party in ((28.2, 29.2, 9.8, 25, 28.5, 90, "left"), (651.8, 650.8, 670.2, 655, 651.5, 270, "right")):
    h.raw("chimney-cement", cap, 655, 38.4, 53, 864.5, 2.8, angle=angle - 90)
    h.raw("block", x, 655, 36.4, 48, 768, 83.5, BRICK, texture="brick", flue=party)
    h.raw("block", cap, 655, 38.4, 53, 851.5, 13, "#714a3c", texture="brick")
    h.raw("block", half, 655, .4, 48, 768, 83.5, "#b9bab8", texture="cut")
    h.raw("block", half, 655, .4, 53, 851.5, 13, "#b9bab8", texture="cut")
    h.raw("chimney-cowl", pipe, 655, 29, 29, 864.5, 17)
    h.raw("chimney-lead", lead, 655, 49, 37, 781, 31.2, angle=angle)
h.raw("chimney-bricks", 653, 679.3, 19.4, .6, 838.5, 12.5, BRICK)
h.raw("block", 340, 655, 660, 680, 0, 1, "#b8613f", flat=True, id="roof-plan")
h.raw("block", 499.5, 162, 341, 306, 0, 1, BITUMEN, flat=True, id="flat-roof-plan")
h.raw("block", 340, 655, 660, 6, 0, 1, "#9a4e33", flat=True, id="ridge-plan")
PANELS = {"rows": 2, "columns": 5, "x": 60, "width": 113, "height": 172, "gap": 2, "top": 24}
for row in range(2):
    for col in range(5): h.raw("block", 60 + 115 * col + 56.5, 655 + .834 * (24 + 174 * row + 86), 113, 143, 0, 1, "#1c2430", flat=True, id=f"panel-plan-{row}-{col}")

HERE = Path(__file__).resolve().parent
card = json.loads((HERE / 'ground-floor.json').read_text(encoding='utf-8'))
KEYS = ('walls', 'openings', 'areas', 'furniture', 'items', 'texts', 'lamps')
ground = {k: card.pop(k, []) for k in KEYS}
for piece in ground['furniture']:
    if piece.get('entity') == 'climate.heating_zone': piece['tap_action'] = {'action': 'more-info'}
LEVER = {"lever": "#1b1c1e"}
def swing(hinge, side, **more): return {"swing": {"hinge": hinge, "side": side, **more}}
SWINGS = {"o4": swing(1, -1), "o5": swing(-1, -1), "o6": {"slide": -84}, "o7": {**swing(-1, -1), **LEVER}, "o8": {**swing(1, 1, turn=60), **LEVER}, "o9": {**swing(-1, 1, depth=3.5), **LEVER, "closet": True}}
for opening in ground['openings']:
    opening.update(SWINGS.get(opening['id'], {}))
    if 'swing' in opening and 'panes' in opening: opening['panes']['stile'] = opening['panes'].get('stile', 12) - 5
DOOR = {"outside": green, "inside": "#eef0f1", "frame": "#f0f1f2"}
for opening in ground['openings']:
    half = opening['length'] / 2
    if opening['id'] == 'o3': opening.update(hammered=True, sills=[{"width": 13, "depth": 13, "shift": 10.5, "low": 143.5, "tall": 3.5, "color": "#5f3b31"}, {"width": 47, "depth": 14, "shift": -10, "low": 144, "tall": 3, "color": OAK, "texture": "wood"}])
    if opening['id'] == 'o4': opening.update(offset=-6, leaf={**DOOR, "out": -1, "panels": 5, "handle": -1, "glass": {"low": 84, "high": 192, "panes": [[17 - half, half - 17]]}})
    if opening['id'] == 'o5': opening.update(offset=6, leaf={**DOOR, "out": 1, "panels": 1, "handle": 1, "knob": True, "glass": {"low": 92, "high": 192, "panes": [[-34, -12], [12, 34]], "between": [-4.5, 4.5], "patterned": True}})
TEXTURES = {'f0': 'fabric', 'f12': 'fabric', 'f13': 'fabric', 'f82': 'herringbone'}
for piece in ground['furniture']:
    if piece['id'] in TEXTURES: piece['texture'] = TEXTURES[piece['id']]
    if piece['id'] in ('f75', 'f80'): piece['flat'] = True
    if piece['id'] == 'f86': piece.update(color=WALL, flat=True)
    if piece['type'] == 'winding': piece['color'] = STAIR_WOOD
for area in ground['areas']: area.update({'texture': 'tiles', 'color': '#7d7c79', 'seam': 520} if area['name'] == 'Toilet' else {'texture': 'planks', 'color': PLANKS}, labelSize=ROOM_NAME)
ground['walls'][4]['y1'] = 330
ground['walls'][6]['indoors'] = [0, -1]
ground['walls'].append({'id': 'w4-extension', 'x1': 655, 'y1': 27, 'x2': 655, 'y2': 300.4, 'thickness': 30})
for opening in ground['openings']:
    if opening['id'] == 'o10': opening['panes']['foot'] = 0
for id, (hinge, side) in {'o0': (1, -1), 'o1': (1, -1), 'o2': (-1, 1), 'o3': (-1, 1), 'o4': (1, -1)}.items():
    next(opening for opening in f.openings if opening['id'] == 'first-' + id).update(**swing(hinge, side), **LEVER)
next(opening for opening in f.openings if opening['id'] == 'first-o1')['closet'] = True
for wall in (ground['walls'][2], ground['walls'][3], ground['walls'][-1]): wall['brick'] = '#b5573a'
ground['walls'].append({'id': 'toilet-cove', 'x1': 626.5, 'y1': 952.5, 'x2': 627.5, 'y2': 952.5, 'thickness': 25, 'lowersWith': ['w4', 'w5']})
ground['walls'][5]['columns'] = COLUMNS['front']
ground['walls'][1]['columns'] = COLUMNS['back'][:1]
ground['furniture'] = [{**p, 'type': 'ikea-detolf', 'w': 37, 'height3d': 163, 'elevation': {'from': 0}, 'color': '#e4e6e8'} if p['id'] == 'f43' else p for p in ground['furniture'] if p['id'] not in ('f42', 'f44')]
ground['areas'] = [e for e in ground['areas'] if e['name'] != 'Meter cupboard'] 
ground['areas'].append({"id": "meter-cupboard", "name": "Meter cupboard", "points": [{"x": x, "y": y} for x, y in ((408, 660), (453, 660), (453, 749), (408, 749))], "color": PLANKS, "texture": "planks", "opacity": 1, "labelSize": ROOM_NAME, "nameHeight": 243})
live = Floor("live")
live.item("smart-meter", POWER, "sensor", "mdi:meter-electric", "Smart meter", 428, 697, 92, 20, mapped=False, showState=True, color="#4fc3f7", **INFO)
live.item("boiler", "sensor.boiler_supply_temperature", "sensor", "mdi:water-boiler", "Boiler", 571, 283.5, 170, 24, mapped=False, showState=True, color="#ff8a50", **INFO)
live.item("chromecast", "media_player.chromecast", "media_player", "mdi:cast", "Chromecast", 386, 737.6, 98, 20, mapped=False, **INFO)
ground['items'] += live.items
METER, BOILER = {"facing": [1, 0]}, {"facing": [-1, 0]}
for piece in ground['furniture']:
    if piece['id'] == 'sliding-rail': piece['door'] = 'o6'
    if piece['id'] == 'f81': piece['reveal'] = {**METER, "opacity": .16}
for piece in g.furniture:
    if piece['id'].startswith('stringer-') or piece['id'] == 'stair-pole': piece['reveal'] = {**METER, "opacity": .16}
for part in ground['walls'] + ground['openings']:
    if part['id'] in ('w12', 'o9'): part['reveal'] = {**METER, "opacity": .16}
g.raw("block", 448, 705.5, 4, 54, 0, 203, "#3a3f45", id="meter-cupboard-door", reveal={**METER, "opacity": 0})
g.raw("boiler-cabinet-doors", 572.2, 283.5, 62.2, 0.8, 9, 216, "#e4e6e8", id="boiler-cabinet-door", angle=90, reveal={**BOILER, "opacity": 0}, door="boiler-cabinet-door", swing={"at": [572.2, 314.6], "turn": -75})
NAMED = {"showName": True}
STATED = {"showState": True}
POSITION = {"readings": [{"attribute": "current_position"}]}
LABELS = {
    "i0": {"name": "Access point", **NAMED}, "i1": NAMED, "i2": {"name": "Internet", **NAMED}, "i3": {"name": "Switch", **NAMED, "y": 712, "elevation": {"from": 137}}, "i4": {"name": "Home Assistant", **NAMED}, "i5": NAMED, "i6": NAMED,
    "i7": NAMED, "i8": NAMED, "i12": {"name": "Light", **NAMED}, "chromecast": NAMED,
    "light-bedroom": {"name": "Light", **NAMED}, "light-office": {"name": "Light", **NAMED}, "printer": NAMED,
    "fan-shower": {"name": "Fan", **NAMED}, "fan-toilet": {"name": "Fan", **NAMED},
    "i9": {"name": "TV", **NAMED, "x": 372, "y": 750, "elevation": {"from": 58}},
    "i10": {**NAMED, **STATED, "enableHideStateByEntity": True, "hideStateMatch": "unavailable"}, "i11": STATED,
    "i13": {"name": "Set to", **NAMED, "readings": [{"attribute": "temperature"}]},
    "shutter-back": POSITION, "shutter-front": POSITION,
    "ics-2000-marker": NAMED, "pi-hole-2": NAMED,
    "access-point-attic": {"name": "Access point", **NAMED}, "switch-attic": {"name": "Switch", **NAMED},
}
for item in ground['items'] + f.items + a.items:
    item.update(LABELS.get(item['id'], {}), labelPosition="right", labelSize=14, disableLabelColor=True)
FACING = {'shutter-back': [0, -1], 'shutter-front': [0, 1], 'i8': [0, 1], 'i12': [0, 1]}
house_items = [
    {**item, 'id': 'house-' + item['id'], 'facing': FACING[item['id']]}
    for item in ground['items'] if item['id'] in FACING
]
ON_THE_WALL = {"power": 2.6, "reach": 420, "kelvin": 2200, "outside": True}
g.lamp("dining", 125, 487.5, 208, 1.7, kelvin=2400)
g.lamp("sofa", 58, 595, 141, 1.5, 450, switch="standing-lamps")
g.lamp("television", 374, 867, 141, 1.5, 450, switch="standing-lamps")
g.lamp("kitchen", 494, 495, 235, row=[0, 52])
g.lamp("utility-room", 494, 143, 235, row=[0, 52])
g.lamp("counter", 622, 557, 204, 1, 400, switch="kitchen-spots")
def spots(floor, name, places, z=243, **more):
    for x, y in places: floor.raw("round", x, y, 9, 9, z + 3.5, 1.5, "#f1efe6", outside="always", lamp=name)
    (x0, y0), (x1, y1) = places[0], places[-1]
    floor.lamp(name, round((x0 + x1) / 2, 1), round((y0 + y1) / 2, 1), z, row=[round((x1 - x0) / 2, 1), round((y1 - y0) / 2, 1)], **more)
spots(g, "street-spots", [(102, 873), (206, 873), (310, 873)], power=.8, reach=460, switch="living-room-spots")
spots(g, "garden-spots", [(92, 412), (192, 412), (292, 412)], power=.8, reach=460, switch="living-room-spots")
spots(g, "kitchen-spots", [(385, 441), (385, 495), (385, 549)], power=.7, reach=460, switch="kitchen-spots")
for y in (527, 571, 626.6): g.raw("block", 631, y, 16, 6, 141, 1, "#f1efe6", outside="always", lamp="rack")
g.lamp("rack", 631, 576.8, 140, .6, 260, 4000, row=[0, 49.8])
spots(g, "hall", [(478, 705), (478, 810), (478, 915)], power=1.1, reach=460)
spots(g, "toilet", [(548, 920), (602, 920)], power=1, reach=400)
g.raw("wall-disc", 575, 667.5, 28, 5, 144, 28, "#f4f3ee", id="stairs-cupboard-lamp", outside="always", lamp="stairs-cupboard")
g.raw("cellar", 590.5, 763.5, 99, 197, -72, 120, "#f2f1ec", outside="always")
ground["pits"] = [[541, 665, 640, 862]]
for low, length in ((50, 134), (85, 96)): g.raw("block", 622, 667 + length / 2, 34, length, low, 2.5, "#f4f3ee", outside="always")
g.lamp("stairs-cupboard", 575, 681, 158, 1.5, 500, low=-77)
spots(f, "landing", [(485, 737), (591, 737)], power=1.1, reach=460)
spots(f, "bathroom", [(500, 905), (600, 915)], power=.8, reach=420, switch="bathroom")
spots(f, "shower", [(390, 890)], power=1, reach=400, switch="bathroom")
f.raw("basin-lamp", 469, Y(627), 31, 13.5, 218, 2.5, "#17181b", id="basin-lamp", angle=270, outside="always", lamp="basin")
f.lamp("basin", 481, Y(627), 214, .5, 320, 4000)
g.lamp("front-door", 542, 1021, 168, entity="switch.front_door_light", **ON_THE_WALL)
g.lamp("back-door", 343, -14, 185, **ON_THE_WALL)
f.lamp("bedroom", X(165), Y(209), 238, entity="light.lamp")
f.lamp("den", 502.8, 475.5, 238)
f.lamp("office", X(180), Y(505), 238, entity="switch.lights_office")
f.lamp("desk", 278.7, 932.8, 124, 1, 240)
for x in (210, 511): a.lamp(f"attic-{x}", X(x), Y(343.5), 222, kelvin=4000)
ground['lamps'] = g.lamps
for piece in ground['furniture']:
    lamp = {"dining-lamp": "dining", "f38": "sofa", "f41": "television", "light-kitchen": "kitchen", "light-utility-room": "utility-room"}.get(piece['id'])
    if lamp: piece['lamp'] = lamp
    if piece['id'] in ('f37', 'f40'): piece['shadow'] = False
card['lighting'] = {"front": 110, "clouds": "weather.forecast_home"}

SWITCH, LOW, CEILING = 105, 19.8, 248
TOWARDS = {0: (0, 1), 90: (-1, 0), 180: (0, -1), 270: (1, 0)}
def fit(floor, kind, x, y, middle, angle):
    size = MODELS[kind]["size"]
    dx, dy = TOWARDS[angle]
    away = size["depth"] / 2
    floor.raw(kind, round(x + dx * away, 2), round(y + dy * away, 2), size["width"], size["depth"], round(middle - size["height"] / 2, 2), size["height"], "#26282b", angle=angle, outside="always")

def alarm(floor, x, y):
    size = MODELS["smoke-alarm"]["size"]
    floor.raw("smoke-alarm", x, y, size["width"], size["depth"], CEILING - size["height"], size["height"], "#f4f5f4", outside="always")

for place in (
    ("wall-network-socket-socket", 40, 381.2, LOW, 270),
    ("wall-shutter", 40, 364, SWITCH, 270),
    ("wall-network-socket-socket", 40, 930, LOW, 270),
    ("wall-socket-socket", 40, 785, LOW, 270),
    ("wall-socket-socket-network", 395, 941, LOW, 90),
    ("wall-socket-socket", 395, 668, LOW, 90),
    ("wall-shutter", 337, 965, SWITCH, 180),
    ("wall-socket-dimmer-dimmer-switch", 358.7, 586, SWITCH, 180),
    ("wall-socket-socket", 339, 354, LOW, 90),
    ("wall-socket-usb", 640, 479, 112.2, 90),
    ("wall-socket-socket", 640, 632, 112.2, 90),
    ("wall-switch-switch", 582, 345, 112.2, 0),
    ("wall-socket-dimmer-switch", 556, 655, SWITCH, 180),
    ("wall-switch-switch-socket", 411, 861.5, SWITCH, 270),
    ("wall-usb", 411, 762, 198.2, 270),
    ("wall-switch", 535, 864, 125, 180),
    ("wall-switch", 548, 875, SWITCH, 0),
    ("socket-block-six", 411, 717.7, 98.8, 270),
    ("socket-strip", 411, 691, 176.2, 270),
    ("wall-socket-switch-switch", 368.5, 43, SWITCH, 0),
    ("wall-socket", 640, 86, 204, 90),
    ("wall-white-double", 639.2, 293, 106, 90),
    ("wall-white-upright", 639.2, 265, 108, 90),
): fit(g, *place)
for x, y in ((498, 575), (480, 731), (480, 200)): alarm(g, x, y)
for place in (
    ("wall-switch", 412.9, 706, SWITCH, 270),
    ("wall-switch", 532, 665.4, SWITCH, 0),
    ("wall-switch", 531.9, 851, SWITCH, 90),
    ("wall-switch-socket", 446, 952.5, 97, 270),
    ("wall-switch-socket", 388, 699, SWITCH, 180),
    ("wall-switch-socket", 424, 601, SWITCH, 180),
    ("wall-switch", 389, 828.5, SWITCH, 180),
    ("wall-socket-socket", 40, 366, LOW, 270),
    ("wall-network-socket-socket", 40, 634, LOW, 270),
    ("wall-network-socket", 360.6, 366, LOW, 90),
    ("wall-network-socket-socket", 640, 375, LOW, 90),
    ("wall-socket-socket-network", 370.7, 375, LOW, 270),
    ("wall-network-socket-socket", 40, 943, LOW, 270),
    ("wall-socket-socket-network", 40, 721, LOW, 270),
): fit(f, *place)
alarm(f, 491, 790)
g.raw("hall-coats", 435, 796.5, 101, 48, 0, 222, "#2f353f", id="hall-coats", angle=270, outside="always")
g.raw("teddy", 440.5, 787, 18, 17, 193, 22, "#c9a27c", id="teddy", angle=270, outside="always")
g.raw("helmet", 431, 762.5, 26, 34, 193, 28.4, "#ededeb", id="helmet", angle=300, outside="always")
g.raw("riding-boots", 586, 62, 23, 29, 1, 46, "#1f1b19", id="riding-boots", angle=180, outside="always")
g.raw("mountain-boots", 611, 62, 23, 29, 1, 18, "#77716a", id="mountain-boots", angle=180, outside="always")
g.raw("riding-gear", 608, 86, 82, 64, 0, 228, "#202125", id="riding-gear", angle=90, outside="always")
fit(a, "socket-block-four", 435, 945, 16, 180)

layer = lambda floor: {k: getattr(floor, k, []) for k in KEYS}
first = layer(f); first['furniture'] = first['furniture'] + u.furniture
card['floors'] = [
    {"id": "ground-floor", "name": "Ground floor", "short": "Ground", "base": 0, "storey": 275, **ground, "furniture": ground['furniture'] + g.furniture},
    {"id": "first-floor", "name": "First floor", "short": "First", "base": 275, "storey": 275, **first},
    {"id": "attic", "name": "Attic", "short": "Attic", "base": 550, "storey": 235, "height": 235, "pitch": PITCH, **layer(a)},
    {"id": "house", "name": "Whole house", "short": "Roof", "whole": True, "height": 800, "roof": {"base": 550, "pitch": PITCH, "sides": [10, 670], "overhang": 28, "thickness": 14, "courses": 13, "panels": PANELS}, **layer(h), "items": house_items},
]
card['defaultFloor'] = 'ground-floor'
card['floorSwitcher'] = {"style": "buttons", "layout": "horizontal"}
card['symbols'].update(SYMBOLS)
for floor in card['floors']:
    for wall in floor.get('walls', []):
        if wall['x1'] == wall['x2'] and wall['x1'] in (25, 655): wall['shared'] = True
for floor in card['floors']:
    for piece in floor['furniture']:
        if piece['color'] in WOODS: piece['texture'] = WOODS[piece['color']]
build = HERE / 'build'
build.mkdir(exist_ok=True)
view = {"title": "House", "path": "house", "icon": "mdi:home", "type": "panel", "cards": [card]}
(build / 'config.json').write_text(json.dumps({"views": [view]}, ensure_ascii=False), encoding='utf-8', newline='\n')
(build / 'models.json').write_text(json.dumps(MODELS, separators=(',', ':')), encoding='utf-8', newline='\n')
print({x['id']: [len(x[k]) for k in KEYS] for x in card['floors']})
