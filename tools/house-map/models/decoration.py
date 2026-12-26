import math
from itertools import pairwise

from .parts import box, disc, model, panel, points


def sword():
    steel, dark, pewter, gold = "#c6cbd0", "#1b1c1f", "#7f858b", "#d9b77a"
    spot = lambda x, y: [round((x - 421) / 26 + 15, 2), round(103 + (832 - y) / 26, 2)]
    both = lambda half: [spot(421 + x, y) for x, y in half] + [spot(421 - x, y) for x, y in half[::-1] if x]
    shape = lambda half, near, far, color, **more: {
        "profile": both(half),
        "y": [near, far],
        "color": color,
        "concave": True,
        **more,
    }
    plate = points(
        "0,465 79,452 134,428 179,415 207,430 239,480 276,530 276,560 239,600 219,650 213,720 "
        "211,810 224,850 251,895 249,960 234,1060 199,1190 139,1320 70,1412 0,1456"
    )
    parts = [shape(plate, 0, 1.5, dark), shape(plate, 1.5, 2, "#2a2423", taper=0.94)]
    vines = [
        [(470, 655), (500, 650), (530, 670), (545, 700), (570, 690)],
        [(480, 640), (505, 610), (530, 595), (550, 600), (545, 615)],
        [(475, 600), (495, 580), (520, 560), (525, 545)],
        [(515, 565), (545, 570)],
        [(475, 700), (500, 690), (512, 705)],
        [(505, 650), (560, 675), (580, 668)],
        points(
            "515,940 525,960 548,955 550,930 535,908 555,900 580,920 588,950 570,980 545,1000 530,1030 "
            "510,1080 492,1130 495,1160 540,1215"
        ),
        points("525,975 540,1010 552,1050 545,1100 520,1150 490,1175 475,1210 490,1250 517,1272"),
        [(570, 975), (598, 975), (605, 1000)],
    ]
    leaves = points(
        "485,515,7 508,518,8 546,635,8 564,640,7 585,660,7 575,712,8 553,575,7 537,885,13 565,1020,12 502,1225,15"
    )
    ornaments = []
    for vine in vines:
        for (ax, ay), (bx, by) in pairwise(vine):
            size = math.dist((ax, ay), (bx, by))
            dx, dy = (bx - ax) / size, (by - ay) / size
            ornaments.append(
                [
                    (ax - dx - dy * 4.5, ay - dy + dx * 4.5),
                    (bx + dx - dy * 4.5, by + dy + dx * 4.5),
                    (bx + dx + dy * 4.5, by + dy - dx * 4.5),
                    (ax - dx + dy * 4.5, ay - dy - dx * 4.5),
                ]
            )
    ornaments += [[(x, y - 1.6 * r), (x + 0.7 * r, y), (x, y + 1.6 * r), (x - 0.7 * r, y)] for x, y, r in leaves]
    parts += [
        {"profile": [spot(421 + side * (x - 421), y) for x, y in ring], "y": [2, 2.12], "color": gold, "plain": True}
        for ring in ornaments
        for side in (1, -1)
    ]
    parts += [
        {"profile": [[15, 102], [17.3, 102], [16.7, 12], [15, 0]], "y": [3, 3.6], "color": steel},
        {"profile": [[12.7, 102], [15, 102], [15, 0], [13.3, 12]], "y": [3, 3.6], "color": "#a2a9b0"},
    ]
    parts += [
        {"profile": [[14.5, 97], [15.5, 97], [15.3, 36], [15, 33], [14.7, 36]], "y": [3.6, 3.7], "color": "#7c838a"}
    ]
    parts += [box(x, 2, 101.5, 0.6, 3, 3, "#d5d9dd") for x in (11.7, 17.7)]
    parts += [
        shape(
            points(
                "0,812 99,818 229,822 269,812 307,785 324,800 336,832 324,862 307,878 274,850 229,843 "
                "99,848 49,858 19,885 0,902"
            ),
            2.6,
            4.6,
            pewter,
        )
    ]
    parts += [
        {
            "profile": [spot(421 + side * x, y) for x, y in ((298, 832), (318, 812), (324, 832), (318, 854))],
            "y": [4.6, 4.72],
            "color": dark,
        }
        for side in (1, -1)
    ]
    parts += [
        shape([(0, 525), (43, 525), (47, 650), (43, 812), (0, 812)], 2.2, 5, "#24272b"),
        shape([(0, 488), (40, 488), (44, 528), (0, 532)], 2.1, 5.1, steel),
    ]
    parts += [panel(13.3, 104.8 + 1.9 * i, 3.4, 0.35, 5.1, "#3a3f45") for i in range(5)]
    parts += [
        shape(
            points("0,22 58,50 88,95 97,130 70,145 42,190 30,260 30,350 38,490 0,490"),
            2.4,
            4.8,
            pewter,
        )
    ]
    parts += [
        shape([(0, 45), (45, 65), (66, 100), (45, 120), (20, 160), (0, 205)], 4.8, 4.95, dark),
        shape([(0, 66), (24, 74), (33, 92), (0, 134)], 4.95, 5.05, gold),
        panel(14.85, 116.2, 0.3, 10.8, 4.95, "#dfe2e5"),
    ]
    return model(30, 6, 134.2, parts)


def stair_trim():
    outline = [[0, 0], [13, 0], [13, 137], [2, 137], [2, 91], [0, 91]]
    return model(13, 137, 4, [{"extrude": {"polygon": outline, "height": 4}, "position": [0, 0, 0], "concave": True}])


def hat(colour):
    return model(30, 12, 30, [disc(15, 15, 15, 0, 1.5, colour), disc(15, 15, 8.5, 1.5, 11, colour, 0.8)])


def tv_foot():
    def arc(a, b, bulge, steps=12):
        return [
            [a[0] + (b[0] - a[0]) * t, a[1] - bulge * 4 * t * (1 - t)] for t in (i / steps for i in range(steps + 1))
        ]

    outer = arc([0, 17], [60, 17], 16)
    inner = arc([5, 17], [55, 17], 12.5)
    parts = [
        {"extrude": {"polygon": outer + inner[::-1], "height": 1.2}, "position": [0, 0, 0], "concave": True},
        box(24, 1, 1.2, 12, 2.5, 15.8),
    ]
    return model(60, 17, 17, parts)


def track_light():
    white = "#e8e7e3"
    parts = [box(9, 0, 13, 4, 68, 2, white)]
    for y, lean in ((3, (-3, 1)), (18.5, (2, 2)), (34, (-2, -3)), (49.5, (3, -1)), (65, (-2, -2))):
        parts += [
            {"cylinder": {"radius": 0.7, "height": 4}, "position": [10.3, y - 0.7, 9.5], "color": white},
            {
                "cylinder": {"radius": 2.8, "height": 9},
                "position": [8.2 - lean[0], y - 2.8 - lean[1], 1],
                "lean": list(lean),
                "color": white,
            },
        ]
    return model(22, 68, 16, parts)
