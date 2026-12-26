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


def hat(brim, crown, dent, colours, extras=lambda spot: []):
    scale = 16.3
    left, low = min(x for x, _ in brim), max(y for _, y in brim)
    spot = lambda points: [[round((x - left) / scale, 2), round((low - y) / scale, 2)] for x, y in points]
    centre = [sum(p[k] for p in crown) / len(crown) for k in (0, 1)]
    around = lambda shape, size: [[centre[k] + (p[k] - centre[k]) * size for k in (0, 1)] for p in shape]
    width = max(x for x, _ in brim) - left
    height = low - min(y for _, y in brim)
    layers = (
        (brim, 0, 1.5, colours[0], 1),
        (around(crown, 1.08), 1.5, 3.5, colours[1], 0.96),
        (crown, 1.5, 10, colours[2], 0.8),
        (around(dent, 0.74), 10, 10.1, colours[3], 1),
    )
    parts = [
        {"profile": spot(shape), "y": [near, far], "color": colour, "taper": taper, "concave": True}
        for shape, near, far, colour, taper in layers
    ]
    return model(round(width / scale, 1), 12, round(height / scale, 1), parts + extras(spot))


def feather_hat():
    brim = points(
        "200,367 270,368 340,400 400,460 440,540 445,620 425,700 385,770 330,820 260,847 190,830 120,785 75,710 "
        "52,610 55,520 85,440 140,390"
    )
    crown = points(
        "160,392 230,395 300,420 350,470 380,540 378,620 350,690 300,740 240,770 170,745 110,690 70,600 58,520 90,440"
    )
    dent = points("130,470 190,450 260,480 290,560 240,640 170,690 130,640 105,560")

    def feather(spot):
        plume = points("262,425 285,435 312,480 330,535 355,585 340,592 312,560 285,505 268,460")
        tip = points("355,585 378,622 366,628 340,592")
        return [
            {"profile": spot(shape), "y": [10.2, 10.5], "color": colour, "concave": True}
            for shape, colour in ((plume, "#8a5a37"), (tip, "#c9c4bb"))
        ]

    return hat(brim, crown, dent, ("#2c3524", "#7c7b48", "#323c29", "#283020"), feather)


def leather_hat():
    brim = points(
        "640,292 730,276 820,288 890,335 940,420 968,500 968,600 950,690 915,780 850,830 760,848 660,845 590,790 "
        "545,680 505,580 493,480 510,400 570,330"
    )
    crown = points(
        "735,385 800,395 850,440 880,510 878,590 850,660 800,725 768,740 720,715 660,660 610,590 600,510 625,440 680,395"
    )
    dent = points("740,435 800,470 820,540 800,610 765,705 720,650 670,580 665,500 700,445")
    cords = lambda spot: [box(x, 0.3, -21, 0.5, 0.5, 21.5, "#1c1d20") for x in (20.6, 21.6)]
    return hat(brim, crown, dent, ("#1a1b1e", "#a39c80", "#24262a", "#34363b"), cords)


def felt_hat():
    brim = points(
        "1140,272 1240,265 1320,285 1385,335 1420,410 1433,500 1425,610 1395,710 1340,780 1270,815 1180,822 "
        "1080,815 1040,770 1012,680 1015,600 1040,480 1070,370 1110,300"
    )
    crown = points(
        "1215,352 1290,375 1360,430 1393,500 1385,580 1350,650 1300,710 1240,742 1180,725 1120,660 1095,570 "
        "1110,470 1155,390"
    )
    dent = points("1290,430 1350,470 1340,550 1290,690 1240,600 1205,520 1230,450")
    cords = lambda spot: [box(x, 0.3, -20, 0.5, 0.5, 20.5, "#3a2418") for x in (10.2, 12)]
    return hat(brim, crown, dent, ("#5b5335", "#3f2617", "#675e3d", "#554d31"), cords)


def highland_cow():
    w, d, h = 150, 3, 50
    layers = (
        ("914,500 1500,500 1500,213 1307,282 1163,303 1037,340", "#2b2a2c"),
        ("215,285 493,326 535,46 442,7 231,10 99,171", "#6a6666"),
        ("964,225 1284,258 1492,201 1500,0 870,0 917,119", "#5e5a5a"),
        ("8,160 203,221 253,90 209,13 3,14", "#807b7c"),
        ("1102,148 1183,193 1297,190 1302,88 1274,10 1187,9", "#857f7f"),
        ("1329,21 1426,81 1484,82 1499,5 1347,0", "#8d8888"),
        ("68,492 166,494 280,424 368,378 543,434 576,397 375,328 311,349 205,443", "#8d8984"),
        ("909,448 991,429 1136,372 1262,449 1416,491 1281,417 1157,333 1099,332 999,383 918,396", "#8d8984"),
        (
            "467,370 566,458 737,499 889,473 1002,368 956,267 872,190 869,4 800,6 636,9 522,2 536,166 559,263",
            "#343234",
        ),
        (
            "570,436 653,482 753,500 857,475 906,421 894,302 886,203 855,87 786,87 713,104 617,71 577,148 560,300",
            "#b5b0a9",
        ),
        ("635,74 717,76 796,83 838,38 808,8 711,4 636,9", "#cbc6c1"),
        ("666,79 703,76 696,37 668,44", "#232224"),
        ("763,72 796,83 793,48 772,48", "#232224"),
        ("688,479 702,480 687,94 669,97", "#77736e"),
        ("772,490 785,488 768,95 749,98", "#77736e"),
        ("833,468 846,464 835,106 818,103", "#77736e"),
        ("613,451 627,454 623,96 606,105", "#77736e"),
    )
    parts = [box(0, 0, 0, w, 2, h, "#454345")]
    parts += [
        {
            "profile": [[x / 10, y / 10] for x, y in points(shape)],
            "y": [2, round(2.05 + 0.05 * i, 2)],
            "color": colour,
            "concave": True,
            "plain": True,
        }
        for i, (shape, colour) in enumerate(layers)
    ]
    return model(w, d, h, parts)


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


def wall_lantern():
    w, d, h, black = 16, 11, 33, "#17181b"
    parts = [
        box(0, 0, 0, w, 0.8, h, black),
        box(0, 0.8, 0, w, d - 0.8, 7, black),
        box(0, 0.8, h - 1.5, w, d - 0.8, 1.5, black),
        disc(w / 2, 3, 1.1, d, d + 0.6, "#8d9195"),
        {"cylinder": {"radius": 1.7, "height": 5.5}, "position": [w / 2 - 1.7, 3.6, 7], "color": black},
        {"cylinder": {"radius": 2.2, "height": 3}, "position": [w / 2 - 2.2, 3.1, 12.5], "taper": 1.4},
        {"cylinder": {"radius": 3.1, "height": 4.5}, "position": [w / 2 - 3.1, 2.2, 15.5], "taper": 0.7},
    ]
    parts += [box(x, d - 1.2, 7, 1.2, 1.2, h - 8.5, black) for x in (0, w - 1.2)]
    parts += [
        box(1.2, d - 0.7, 7, w - 2.4, 0.4, h - 8.5, alpha=0.25),
        box(0.3, 0.8, 7, 0.4, d - 2, h - 8.5, alpha=0.25),
        box(w - 0.7, 0.8, 7, 0.4, d - 2, h - 8.5, alpha=0.25),
    ]
    return model(w, d, h, parts)
