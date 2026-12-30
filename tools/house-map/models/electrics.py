from .parts import box, can, disc, model

PITCH, FRAME, INSERT, WALL_DEPTH = 7.1, 8.1, 5.5, 1.3
ANTHRACITE = {"frame": "#26282b", "insert": "#303236", "hole": "#0f1011", "pin": "#8d9196"}
WHITE = {"frame": "#eceeee", "insert": "#f7f8f7", "hole": "#c3c7c9", "pin": "#8d9196"}


def socket(x, z, look, y=1):
    parts = [disc(x, z, 2.1, y, y + 0.05, look["hole"])]
    parts += [disc(x + side, z, 0.3, y + 0.05, y + 0.1, "#050506") for side in (-0.95, 0.95)]
    parts += [box(x - 0.3, y, z + low, 0.6, 0.12, 0.4, look["pin"]) for low in (-2.1, 1.7)]
    return parts


def usb_socket(x, z, look):
    slots = [box(x - 2, 1, z + 2.15, 1.3, 0.08, 0.4, "#c9cdd0"), box(x + 0.8, 1, z + 2.2, 0.9, 0.08, 0.3, "#0c0d0e")]
    return [*socket(x, z, look), *slots]


def switch(x, z, look):
    return [box(x - 2.5, 1, z - 2.5, 5, 0.3, 5, look["insert"])]


def shutter(x, z, look):
    halves = [box(x + side, 1, z - 2.5, 2.4, 0.3, 5, look["insert"]) for side in (-2.5, 0.1)]
    arrows = [
        {"profile": [[x + side - 0.4, z - tip], [x + side + 0.4, z - tip], [x + side, z + tip]], "y": [1.3, 1.36], "color": "#e9ebec"}
        for side, tip in ((-1.3, 0.35), (1.3, -0.35))
    ]
    return halves + arrows


def dimmer(x, z, look):
    return [disc(x, z, 2.1, 1, 2.6, look["insert"], 0.96)]


def network(x, z, look):
    label = box(x - 2.3, 1, z + 1.2, 4.6, 0.12, 0.9, "#f2f4f4")
    return [label, *(box(x + side, 1, z - 1.7, 1.7, 0.1, 1.5, "#050506") for side in (-1.8, 0.1))]


UNITS = {"socket": socket, "usb": usb_socket, "switch": switch, "shutter": shutter, "dimmer": dimmer, "network": network}


def wall_frame(units, look=ANTHRACITE, upright=False):
    long = FRAME + PITCH * (len(units) - 1)
    w, h = (FRAME, long) if upright else (long, FRAME)
    parts = [box(0, 0, 0, w, 0.8, h, look["frame"])]
    for i, unit in enumerate(units):
        middle = FRAME / 2 + PITCH * i
        x, z = (FRAME / 2, long - middle) if upright else (middle, FRAME / 2)
        parts.append(box(x - INSERT / 2, 0.8, z - INSERT / 2, INSERT, 0.2, INSERT, look["insert"]))
        parts += UNITS[unit](x, z, look)
    return model(round(w, 2), WALL_DEPTH, round(h, 2), parts)


def socket_block(columns, rows, pitch=5.8, depth=4):
    w, h = columns * pitch + 0.6, rows * pitch + 0.6
    places = [(0.3 + pitch * (i + 0.5), 0.3 + pitch * (j + 0.5)) for i in range(columns) for j in range(rows)]
    parts = [box(0, 0, 0, w, depth, h, WHITE["frame"])]
    parts += [part for x, z in places for part in socket(x, z, WHITE, depth)]
    return model(round(w, 2), depth + 0.12, round(h, 2), parts)


def smoke_alarm():
    r, h = 5.8, 4.6
    parts = [can(r, r, 3.4, r, 1.2, "#e2e4e4"), can(r, r, 0.6, 5.4, 2.8, "#f4f5f4"), can(r, r, 0, 3.4, 0.6, "#fafafa")]
    return model(2 * r, 2 * r, h, parts)


FRAMES = {
    "-".join(units): wall_frame(units)
    for units in (
        ("switch",),
        ("shutter",),
        ("socket",),
        ("usb",),
        ("switch", "switch"),
        ("switch", "socket"),
        ("socket", "socket"),
        ("socket", "usb"),
        ("network", "socket"),
        ("network", "socket", "socket"),
        ("socket", "socket", "network"),
        ("socket", "dimmer", "switch"),
        ("socket", "switch", "switch"),
        ("switch", "switch", "socket"),
        ("socket", "dimmer", "dimmer", "switch"),
    )
}
