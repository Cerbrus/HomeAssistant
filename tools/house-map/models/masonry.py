from .parts import box, model, panel

BRICK, BRICK_JOINT = "#96604c", "#987a6b"
ORANGE_BRICK = "#b5573a"
SLOT, LEAD = "#241c1a", "#a3a9ae"
GLAZED = ("#4a302c", "#40292a", "#543630", "#472d2f")
SHADES = (1, 0.88, 1.07, 0.94, 1.03, 0.84, 0.98)


def shade(color, factor):
    return "#" + "".join(f"{min(255, round(int(color[i : i + 2], 16) * factor)):02x}" for i in (1, 3, 5))


def upright_bricks(count, wide, tall, gap, color, joint):
    brick = (wide - gap * (count + 1)) / count
    parts = [panel(0, 0, wide, tall, 0.3, joint)]
    parts += [
        panel(gap + i * (brick + gap), 0, brick, tall, 0.6, shade(color, SHADES[i % len(SHADES)])) for i in range(count)
    ]
    return model(wide, 0.6, tall, parts)


def air_bricks(color):
    return upright_bricks(4, 24, 18.5, 0.9, color, SLOT)


def brick_sill(out, wide):
    count = round(wide / 10.8)
    pitch = wide / count
    shape = lambda less: [[0, 6], [out * 0.55, less], [out - less, less], [out - less, 5.5 - less], [0, 9 - less]]
    parts = [{"profile": shape(0.4), "y": [0.2, wide - 0.2], "color": "#9c8f83"}]
    parts += [
        {
            "profile": shape(0),
            "y": [round(i * pitch + 0.5, 2), round((i + 1) * pitch - 0.5, 2)],
            "color": GLAZED[(i * 7 + i // 3) % len(GLAZED)],
        }
        for i in range(count)
    ]
    return model(out, wide, 9, parts)


def chimney_lead():
    long, wide, rise = 49, 37, 16.2
    slope = [[0, 0], [long / 2, rise], [long, 0], [long, 15], [long / 2, rise + 15], [0, 15]]
    parts = [{"profile": slope, "y": [0, 0.5], "color": LEAD, "concave": True}]
    parts += [box(x, 0, 0, 0.5, wide, 13, LEAD) for x in (0, long - 0.5)]
    return model(long, wide, rise + 15, parts)


def chimney_cement():
    cement = {"color": "#a19e97", "texture": "concrete"}
    return model(
        38.4,
        53,
        2.8,
        [
            box(0, 0, 0, 38.4, 53, 0.6, **cement),
            box(0, 0, 0.6, 38.4, 53, 1.3, taper=0.8, lean=[-3.84, 0], **cement),
            box(0, 5.3, 1.9, 30.72, 42.4, 0.9, taper=0.5, lean=[-7.68, 0], **cement),
        ],
    )


def chimney_cowl():
    dark, legs = "#2a2b2d", ((14, 0.5), (3.2, 20), (24.3, 20))
    return model(
        29,
        29,
        17,
        [
            {"cylinder": {"radius": 9, "height": 4}, "position": [5.5, 5.5, 0], "color": "#6b6f73"},
            {"cylinder": {"radius": 8, "height": 10}, "position": [6.5, 6.5, 4], "color": dark, "alpha": 0.6},
            *[box(x, y, 3, 1.5, 1.5, 12, "#c3c6c8") for x, y in legs],
            {"cylinder": {"radius": 14.5, "height": 2}, "position": [0, 0, 15], "color": dark, "taper": 0.8},
        ],
    )
