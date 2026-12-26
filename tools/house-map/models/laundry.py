from .parts import BLACK, box, disc, model


def machine(strip, ring, r, z, knob):
    return [
        box(0, 0, 0, 61, 65, 85),
        box(1, 65, 72.5, 33, 0.8, 10.5, strip),
        box(34, 65, 72.5, 26, 0.8, 10.5, BLACK),
        disc(knob, 77.8, 4, 65.8, 68, "#8b8e92", 0.9),
        disc(30.5, z, r, 65, 68, ring, 0.96),
        disc(30.5, z, r - 4.5, 68, 68.6, BLACK),
        disc(30.5, z, r - 10, 68.6, 69.4, "#5d6872", 0.8),
        box(30.5 + r - 2.5, 65.5, z + 5, 5, 2.5, 11, ring),
    ]


def front_washer():
    return model(61, 65, 85, machine("#77716a", "#8a857e", 24, 40, 36) + [disc(51, 8, 3.5, 65, 65.6, "#dfe1e3")])


def front_dryer():
    vents = [box(6, 65, 4 + 2 * i, 49, 0.5, 0.8, "#b4b8bc") for i in range(4)]
    return model(61, 65, 85, machine("#eceeef", "#ffffff", 26, 43, 36) + vents)
