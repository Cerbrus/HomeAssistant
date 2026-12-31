from .parts import box, model, points

BLACK, DARK, GREY, SILVER, WHITE = "#1b1c1f", "#33363b", "#8a8e93", "#b9bdc1", "#eceae3"
GLASS, RED, YELLOW, BROWN, TAN = "#39434c", "#b3262b", "#dba813", "#5a3020", "#d8c690"
GREEN, ORANGE, BLUE = "#4d8a45", "#dd6a1f", "#2a5fa8"


def side(outline, near, far, color):
    return {
        "profile": [[x / 10, z / 10] for x, z in points(outline)],
        "y": [near, far],
        "color": color,
        "concave": True,
    }


def sign(outline, y, color):
    return {**side(outline, y - 0.1, y, color), "plain": True}


def wheel(x, r, near, far, color, corners=((1, 0.41), (0.41, 1), (-0.41, 1), (-1, 0.41)), low=0):
    ring = [*corners, *((-a, -b) for a, b in corners)]
    return {
        "profile": [[round(x + a * r * 1.04, 2), round(low + r + b * r * 1.04, 2)] for a, b in ring],
        "y": [near, far],
        "color": color,
    }


def hub(x, r, near, far, color, share=0.55):
    return wheel(x, r * share, near - 0.15, far + 0.15, color, ((1, 0), (0.5, 0.87), (-0.5, 0.87)), r * (1 - share))


def slab(outline, z, height, color, taper=1):
    return {
        "extrude": {"polygon": [[x / 10, y / 10] for x, y in points(outline)], "height": height},
        "position": [0, 0, z],
        "color": color,
        "taper": taper,
    }


def spire(x, y, z, size, height, color):
    return box(x, y, z, size, size, height, color, taper=0.05)


def car(size, body, color, cabin, roof, wheels, rim=None, more=()):
    length, width, height = size
    parts = [side(body, 0.3, width - 0.3, color), side(cabin, 0.8, width - 0.8, GLASS), *roof]
    for x, r in wheels:
        parts += [wheel(x, r, 0, width, BLACK)] + ([hub(x, r, 0, width, rim)] if rim else [])
    return model(length, width, height, [*parts, *more])


def ford():
    width, brass = 13, "#c08d2c"
    guard = "3,80 47,79 66,68 76,56 158,56 196,79 239,80 238,73 205,73 170,40 74,40 70,52 58,66 44,73 3,72"
    canopy = "70,172 118,171 139,169 151,159 141,152 122,164 107,162 99,151 96,125 89,100 75,97"
    parts = [
        *(wheel(x, 3.2, near, near + 1.4, WHITE) for x in (3.2, 21.6) for near in (0, width - 1.4)),
        *(hub(x, 3.2, near, near + 1.4, BLACK, 0.76) for x in (3.2, 21.6) for near in (0, width - 1.4)),
        *(side(guard, near, near + 2.4, BLACK) for near in (-0.2, width - 2.2)),
        side("20,68 38,81 82,92 82,101 92,98 165,98 209,100 209,62 90,48 30,52", 2.2, 10.8, BLACK),
        side(canopy, 1.8, 11.2, "#26272b"),
        {**side("139,155 143,155 153,134 167,98 161,98 148,131", 2.2, 10.8, "#aebcc8"), "alpha": 0.45},
        *(box(11.9, y, 9.8, 0.4, 0.4, 6.6, BLACK) for y in (2.2, 10.4)),
        box(9.4, 3, 9.8, 1.4, 7, 2, DARK),
        box(12.6, 7.4, 9.8, 0.6, 2, 1.8, "#8a4a20"),
        box(15, 2.6, 9.8, 1.5, 7.8, 0.9, "#5a2618"),
        box(20.9, 3.4, 7.6, 1, 6.2, 2.8, brass),
        *(box(21.9, y, 7.9, 1, 1.4, 1.4, brass) for y in (2.8, 8.8)),
    ]
    return model(25, width, 17.2, parts)


def cars():
    olive, sage, racing, bus = "#7f8b57", "#7d9a86", "#1f3b30", "#c02a2c"
    fiat, beetle, camper = "#e3cf5c", "#2b7dc0", "#b52a2c"
    return {
        "fiat-500": car(
            (24, 11, 11),
            "0,30 240,25 240,55 225,68 160,72 40,82 5,65",
            fiat,
            "30,78 165,70 135,104 60,106",
            [box(4.5, 0.6, 10, 9.5, 9.8, 0.9, fiat)],
            ((4.5, 2.4), (19, 2.4)),
        ),
        "beetle": car(
            (29, 12, 13),
            "0,35 290,30 285,60 250,82 195,88 60,88 15,70",
            beetle,
            "45,85 200,85 170,122 75,120",
            [box(7, 0.7, 11.6, 10.5, 10.6, 1.2, beetle)],
            ((5.5, 3), (23, 3)),
            more=[box(2, 8.5, 12.8, 20, 2.6, 0.5, "#d9b83c")],
        ),
        "camper": car(
            (30, 13, 19),
            "0,25 298,25 300,80 0,80",
            camper,
            "4,80 298,80 285,120 8,120",
            [
                box(0.4, 0.3, 11.8, 28.3, 12.4, 2.2, WHITE),
                box(4, 2, 14, 11, 9, 2, ORANGE),
                box(3, 1.5, 16, 13, 10, 1.6, WHITE),
            ],
            ((6, 3), (24, 3)),
            more=[sign_front(30.05, 3.5, 9.5, 3.5, 8, WHITE)],
        ),
        "mini-cooper": car(
            (25, 13, 11),
            "0,25 250,25 250,60 235,68 0,72",
            racing,
            "5,70 175,68 155,98 12,98",
            [
                box(1, 0.6, 9.7, 14.8, 11.8, 0.8, "#26335f"),
                box(1, 4.9, 10.5, 14.8, 3.2, 0.1, WHITE),
                box(6.8, 0.6, 10.5, 3.2, 11.8, 0.12, WHITE),
                box(1, 5.6, 10.5, 14.8, 1.8, 0.2, RED),
                box(7.5, 0.6, 10.5, 1.8, 11.8, 0.22, RED),
            ],
            ((4.5, 2.7), (20, 2.7)),
            rim=SILVER,
        ),
        "london-bus": car(
            (34, 12, 18),
            "0,25 285,25 340,30 340,72 290,76 285,85 0,85",
            bus,
            "8,85 282,85 282,152 8,152",
            [box(0.2, 0.3, 8.4, 28.6, 11.4, 2.6, bus), box(0.2, 0.3, 14.6, 28.6, 11.4, 3.2, bus)],
            ((7, 3), (28, 3)),
        ),
        "defender-technic": car(
            (40, 19, 21),
            "0,55 400,50 400,105 385,118 270,122 0,128",
            olive,
            "5,125 285,120 245,185 10,185",
            [box(0.6, 0.6, 18.2, 24.5, 17.8, 1.6, WHITE)],
            ((8, 4.6), (31.5, 4.6)),
            rim=GREY,
            more=[box(38.5, 1.5, 5, 2.2, 16, 5.5, BLACK)],
        ),
        "defender-classic": car(
            (33, 15, 20),
            "0,45 330,40 330,90 320,96 225,98 0,100",
            sage,
            "4,98 230,96 205,142 6,142",
            [
                box(0.4, 0.5, 13.8, 20.6, 14, 1.2, WHITE),
                box(1, 0.2, 15.6, 20, 14.6, 1, BLACK),
                box(3, 3, 16.6, 6, 5, 3, SILVER),
                box(9.5, 5, 16.6, 6, 6, 3.2, "#c5282b"),
            ],
            ((7, 3.8), (26.5, 3.8)),
            rim=sage,
            more=[box(2, 14.6, 10, 9, 0.6, 3.6, SILVER)],
        ),
        "corvette": car(
            (32, 13, 9),
            "0,25 320,25 318,55 215,62 100,60 0,70",
            "#b01a20",
            "185,60 215,60 190,85 178,85",
            [box(9.5, 1.8, 5.5, 9, 9.4, 0.8, BLACK)],
            ((6.5, 2.7), (25, 2.7)),
            rim=SILVER,
        ),
        "ford-t": ford(),
    }


def sign_front(x, y, z, width, height, color):
    return box(x - 0.1, y, 3, 0.1, width + 2.5, height - 0.4, color)


def motorbike(size, wheels, body, seat, color, fork, more=(), rim=GREY):
    length, width, height = size
    middle = width / 2
    parts = []
    for x, r in wheels:
        parts += [wheel(x, r, middle - 1.3, middle + 1.3, BLACK), hub(x, r, middle - 1.3, middle + 1.3, rim)]
    parts += [
        side(body, middle - 2.6, middle + 2.6, color),
        side(seat, middle - 1.6, middle + 1.6, BLACK),
        side(fork[0], middle - 1.9, middle + 1.9, fork[1]),
        box(*fork[2], 1.1, width, 1, BLACK),
    ]
    return model(length, width, height, [*parts, *more])


def motorbikes():
    return {
        "bmw": motorbike(
            (42, 14, 26),
            ((6, 5.6), (35.5, 5.6)),
            "110,70 270,60 300,130 345,170 330,205 280,235 200,205 60,250 40,240 120,170",
            "60,215 200,195 150,130 95,90 60,60 70,40 130,60 280,50 250,150 180,185",
            "#e6e7ea",
            ("342,55 362,55 318,215 298,215", DARK, (28.5, 0, 21.5)),
            [
                box(23, 4.2, 9, 5, 5.6, 5, "#2456a6"),
                box(28.5, 4.2, 14.5, 4, 5.6, 2.4, "#c32a2f"),
                {**side("290,235 345,195 318,255 300,262", 5.5, 8.5, "#aebcc8")},
            ],
        ),
        "ducati": motorbike(
            (31, 9, 17),
            ((4.6, 4), (26, 4)),
            "80,50 200,40 225,95 260,115 245,140 205,155 150,130 40,165 30,155 90,115",
            "45,145 150,125 110,85 40,45 50,30 100,40 205,35 185,95",
            "#c3242a",
            ("250,40 265,40 232,140 218,140", "#c08a2c", (21, 0, 14.4)),
        ),
        "fat-boy": motorbike(
            (33, 14, 19),
            ((6, 4.6), (28, 4.6)),
            "20,95 90,105 140,130 215,130 225,100 130,85 90,70",
            "80,110 150,122 130,90 90,45 210,35 200,95 150,100",
            "#5d1b20",
            ("275,40 295,40 235,165 218,165", SILVER, (20.5, 0, 17)),
            [box(21.5, 5.2, 13, 3.4, 3.6, 3.4, SILVER), box(6, 9.6, 4, 14, 1.4, 1.6, SILVER)],
        ),
    }


def trucks():
    amber, rail = "#e0ab16", "#6a2c22"
    tyres = lambda width, first, rim, *others: [
        part for x, r in (first, *others) for part in (wheel(x, r, 0, width, BLACK), hub(x, r, 0, width, rim, 0.64))
    ]
    excavator = [
        *(
            side("217,48 233,68 281,84 448,81 490,72 509,48 502,25 467,3 250,1 227,21", y, y + 5.5, "#2c2e31")
            for y in (0, 14.5)
        ),
        side("242,72 457,72 459,29 242,19", -0.2, 20.2, "#4a4d52"),
        side("312,107 413,107 413,83 312,83", 5, 15, BLACK),
        side("289,203 541,203 543,116 574,114 572,99 287,99", 1, 19, WHITE),
        side("287,233 461,233 465,203 287,203", 1.5, 18.5, GREY),
        side("300,260 380,260 384,233 310,233", 10, 18, WHITE),
        side("523,277 554,279 570,180 572,126 548,110 543,180", 1.5, 18.5, DARK),
        side("287,231 298,231 316,109 289,109", 0.8, 19.2, DARK),
        sign("452,188 537,188 541,120 452,120", 19.1, GREY),
        sign("341,147 422,147 422,137 341,137", 19.1, BLACK),
        side("227,306 266,295 298,266 310,211 277,211 238,250 217,269", 7, 13, WHITE),
        side("205,297 219,320 238,328 250,308 229,314 217,293", 9, 11, BLACK),
        side("112,196 130,250 141,269 186,281 215,297 234,269 211,231 155,153 126,176", 5, 15, WHITE),
        side("203,227 219,231 172,165 159,165", 8, 12, SILVER),
        side("254,227 266,227 293,149 287,149", 6, 14, SILVER),
        side("56,188 76,192 143,149 136,130 114,126 68,172", 4, 16, "#a4a8ac"),
        side("138,157 153,161 176,134 172,110 141,122", 6, 14, DARK),
        side("2,126 85,147 112,110 157,91 122,87 56,91 21,109", 3, 17, "#7d8186"),
    ]
    crane = [
        *tyres(17, (31.5, 4.72), RED, (54.0, 4.72)),
        side("197,101 610,106 661,60 647,39 195,39", 2, 15, BLACK),
        side("211,45 241,45 241,34 211,34", -0.3, 17.3, RED),
        side("615,48 647,48 647,37 615,37", -0.3, 17.3, RED),
        side("342,122 372,179 440,193 450,165 514,151 505,128 445,119", 3.5, 13.5, RED),
        side("454,188 477,206 615,206 622,188 601,165 463,170", 2.5, 14.5, RED),
        side("495,170 622,188 647,183 661,161 663,126 518,126", 2, 15, BLACK),
        sign("514,136 663,136 663,129 514,129", 15.1, YELLOW),
        side("428,224 443,224 443,192 428,192", 10, 11.5, ORANGE),
        side("55,255 78,255 390,204 427,170 358,165 53,229", 6, 11, RED),
        side("2,234 14,266 30,266 50,248 53,234 28,234 18,220", 6.5, 10.5, RED),
        side("197,195 213,195 216,101 197,101", 7, 10, RED),
        side("10,225 14,225 14,197 10,197", 8.3, 8.7, BLACK),
        side("-7,200 30,200 28,183 11,161 -5,183", 7.5, 9.5, BLACK),
    ]
    bulldozer = [
        *(
            side("30,44 37,72 104,137 137,139 340,86 350,67 354,35 322,12 271,0 81,1 44,16", y, y + 6, amber)
            for y in (0, 16)
        ),
        side("60,53 106,113 150,113 294,76 322,49 308,28 76,19", -0.2, 22.2, BLACK),
        side("174,66 350,67 352,95 407,104 412,37 174,42", -0.6, 22.6, amber),
        side("74,148 100,178 294,174 336,123 345,67 81,67", 5, 17, amber),
        side("97,225 215,229 234,206 229,160 100,160", 6, 16, BLACK),
        side("127,238 174,238 176,222 127,222", 7, 15, amber),
        sign("227,153 289,153 289,113 248,113", 17.1, DARK),
        side("58,178 80,178 80,148 58,148", 12, 16, RED),
        side("322,241 333,244 375,160 359,160", 8, 9.5, BLACK),
        *(side("201,83 208,97 414,157 419,144", y, y + 1.5, DARK) for y in (2, 18.5)),
        side("2,100 35,150 76,146 44,100 35,72 12,81", 7, 15, amber),
        side("7,79 30,72 23,46", 10, 12, BLACK),
        side("410,169 451,206 475,206 456,104 479,35 414,35", -2, 24, BLACK),
        side("475,201 483,197 468,104 491,35 479,35 456,104", -2, 24, amber),
    ]
    volvo_hauler = [
        *tyres(15.6, (14.2, 3.66), amber, (29.6, 3.66), (38.3, 3.66)),
        side("4,74 92,91 179,89 185,58 95,58 84,21 18,12 0,29", 0.6, 15, amber),
        side("7,77 95,95 95,89 7,73", 3, 12.6, BLACK),
        side("95,135 165,144 178,127 178,89 101,89", 3, 12.6, GLASS),
        sign("103,138 110,138 110,89 103,89", 12.7, ORANGE),
        sign("143,141 149,141 149,89 143,89", 12.7, ORANGE),
        side("93,138 167,147 167,142 93,134", 2.8, 12.8, amber),
        side("183,65 352,76 418,54 352,21 183,25", 3.5, 12.1, DARK),
        side("190,156 214,152 449,160 459,146 456,111 436,102 355,73 220,67 203,127", 0.4, 15.2, amber),
        side("220,152 278,165 352,164 418,159", 3, 12.6, GREY),
        sign("212,146 280,149 267,127 212,125", 15.3, BLACK),
        sign("218,140 266,142 266,134 218,132", 15.4, WHITE),
        side("238,54 249,41 313,105 304,113", 15.2, 16, SILVER),
    ]
    crocodile = [
        box(0, 0, 0, 48.3, 9, 1, BLACK),
        box(0.3, 1, 1, 47.4, 7, 1, GREY),
        side("90,53 408,53 408,21 90,21", 1.8, 7.2, BLACK),
        *(
            sign(shape, 7.4, "#4a3330")
            for shape in (
                "128,35 121,23 106,23 99,35 106,48 121,48",
                "189,35 181,23 167,23 159,35 167,48 181,48",
                "230,35 223,23 208,23 201,35 208,48 223,48",
                "304,35 297,23 282,23 275,35 282,48 297,48",
                "344,35 337,23 322,23 315,35 322,48 337,48",
                "406,35 399,23 384,23 377,35 384,48 399,48",
            )
        ),
        side("47,34 57,48 90,48 90,28 47,28", 2.5, 6.5, DARK),
        side("55,55 445,55 445,48 55,48", 0.8, 8.2, DARK),
        side("69,55 70,71 104,81 181,81 181,55", 1.6, 7.4, rail),
        side("323,55 323,81 398,81 428,75 431,55", 1.6, 7.4, rail),
        side("103,88 181,88 181,81 103,81", 2.6, 6.4, SILVER),
        side("181,91 323,91 323,53 181,53", 1, 8, rail),
        *(
            sign(shape, 8.1, GLASS)
            for shape in ("201,87 216,87 216,75 201,75", "244,86 261,86 261,75 244,75", "287,87 295,87 295,75 287,75")
        ),
        side("174,97 328,97 328,91 174,91", 0.8, 8.2, SILVER),
        side("222,104 279,104 279,97 222,97", 3, 6, RED),
        *(
            side(shape, 3.4, 5.6, GREY)
            for shape in (
                "154,124 189,144 224,122 222,119 189,139 156,121",
                "154,125 157,126 189,110 221,123 224,121 189,105",
                "276,122 309,144 346,128 344,125 309,139 278,119",
                "276,123 279,124 309,110 343,129 346,127 309,105",
            )
        ),
    ]
    tow_truck = [
        *tyres(12.4, (6.7, 2.68), GREY, (12.2, 2.68), (17.9, 2.68), (46.4, 2.68)),
        side("10,88 23,91 287,96 287,67 31,68 29,20 11,17", 0.4, 12, ORANGE),
        side("23,100 287,101 287,95 23,92", 0.3, 12.1, WHITE),
        side("34,68 479,74 479,36 34,35", 2.5, 9.9, BLACK),
        side("215,92 289,94 291,18 268,7 224,8 215,17", -0.1, 12.5, ORANGE),
        sign("259,78 287,79 287,37 259,36", 12.6, GREY),
        side("295,54 414,55 414,24 295,21", 0.2, 12.2, SILVER),
        side("287,152 330,151 331,59 287,60", 0.6, 11.8, WHITE),
        sign("289,129 330,122 330,89 289,98", 11.9, ORANGE),
        sign("299,144 324,145 326,132 303,130", 11.9, BLUE),
        side("333,179 342,179 343,60 333,61", 11.8, 12.6, SILVER),
        side("345,143 395,141 402,107 345,104", 1.2, 11.2, GLASS),
        side("345,147 393,146 395,141 345,142", 1, 11.4, WHITE),
        side("345,102 492,108 500,76 517,62 513,49 431,51 427,70 345,69", 0.8, 11.6, ORANGE),
        side("345,107 487,110 489,104 345,101", 0.7, 11.7, BLUE),
        side("48,177 238,182 241,153 48,159", 4.5, 8, BLUE),
        side("134,140 184,124 182,112 134,132", 5, 7.5, YELLOW),
        side("2,193 27,192 48,177 48,161 15,162", 4.8, 7.7, GREY),
        side("33,135 57,134 142,107 149,98 38,100", 3.5, 9, BLUE),
        side("188,106 238,159 243,157 226,103", 4.8, 7.7, WHITE),
        side("257,135 285,135 285,98 257,99", 3.2, 9.2, WHITE),
    ]
    return {
        "tow-truck": model(51.7, 12.4, 19.4, tow_truck),
        "volvo-hauler": model(45.9, 15.6, 16.5, volvo_hauler),
        "bulldozer": model(49, 22, 24.4, bulldozer),
        "crocodile": model(48.3, 9, 14.4, crocodile),
        "crane": model(66.3, 17, 26.6, crane),
        "excavator": model(57.6, 20, 32.8, excavator),
    }


def helmet(shell, dome, visor, face=BLACK, more=(), stand=True):
    ring = "20,0 100,0 120,30 120,80 100,120 20,120 0,80 0,30"
    return model(
        12,
        12,
        19,
        [
            *([box(3, 3, 0, 6, 7, 1, BLACK), box(4.5, 4.5, 1, 3, 3, 4, BLACK)] if stand else []),
            slab(ring, 4.8, 7.4, shell),
            slab(ring, 12.2, 5.2, dome, 0.5),
            sign(visor, 12.1, face),
            *more,
        ],
    )


def helmets():
    slit = "22,118 22,95 53,88 53,52 67,52 67,88 98,95 98,118"
    eyes = "22,112 22,92 50,82 60,90 70,82 98,92 98,112 60,104"
    clone = "22,115 22,95 48,88 40,60 60,75 80,60 72,88 98,95 98,115"
    antenna = lambda color: [box(12.1, 5, 9, 0.8, 1.6, 10, color), box(11, 4.6, 19, 3, 2.6, 1.2, DARK)]
    storm, green, plate = "#efefec", "#56775c", "#9a9fa4"
    return {
        "stormtrooper": helmet(storm, storm, eyes, more=[sign("38,72 82,72 72,56 48,56", 12.1, GREY)]),
        "red-five": helmet(
            storm,
            storm,
            "22,118 98,118 98,60 22,60",
            DARK,
            [
                sign("22,118 98,118 98,98 22,98", 12.2, ORANGE),
                box(4.6, 2.6, 17, 2.8, 6.8, 1, RED),
                box(4.6, 9.8, 12.1, 2.8, 2.5, 5.9, RED, lean=[0, -2.9]),
                box(4.6, -0.3, 12.1, 2.8, 2.5, 5.9, RED, lean=[0, 2.9]),
                box(4.6, -0.3, 5.4, 2.8, 0.5, 6.7, RED),
            ],
        ),
        "scout-trooper": helmet(
            storm, storm, "22,116 98,116 98,88 22,88", more=[box(4.2, 12, 5, 3.6, 1.8, 3.6, WHITE)]
        ),
        "captain-rex": helmet(
            storm,
            storm,
            clone,
            more=[
                *antenna(GREY),
                sign("22,121 98,121 98,115 22,115", 12.2, BLUE),
                sign("35,95 48,88 40,60 30,62", 12.2, BLUE),
            ],
        ),
        "darth-vader": helmet(
            BLACK,
            "#26272b",
            eyes,
            "#4c4e54",
            [box(-1, -0.5, 5.6, 14, 9, 6.6, "#202125", taper=0.86), sign("45,75 75,75 82,55 38,55", 12.2, GREY)],
        ),
        "tie-pilot": helmet(
            BLACK,
            "#2b2c30",
            eyes,
            "#50535a",
            [
                sign("22,128 42,128 42,146 32,150 22,146", 11.9, WHITE),
                sign("78,128 98,128 98,146 88,150 78,146", 11.9, WHITE),
                box(4, 12, 5, 4, 1.4, 3, DARK),
            ],
        ),
        "dark-trooper": helmet(
            "#222327", "#222327", "26,104 48,94 48,100 26,110", RED, [sign("94,104 72,94 72,100 94,110", 12.1, RED)]
        ),
        "boba-fett": helmet(
            green,
            green,
            slit,
            more=[
                *antenna(DARK),
                sign("20,122 100,122 100,117 20,117", 12.2, "#8d2a26"),
                box(-0.2, 7, 5, 12.4, 2.6, 5, "#8d2a26"),
            ],
        ),
        "sith-trooper": helmet(
            "#c4181d", "#c4181d", eyes, "#3d0c0e", [box(-1, 1, 0, 14, 9, 5, "#a81418", taper=0.8)], stand=False
        ),
        "mandalorian": helmet(plate, plate, slit),
        "jango-fett": helmet("#2d4f8e", plate, slit, more=antenna(DARK)),
        "commander-cody": helmet(
            storm,
            storm,
            clone,
            more=[
                box(5.5, 2, 16.2, 1, 8, 3, ORANGE),
                box(-0.4, 4.5, 9, 0.8, 2.4, 10, ORANGE),
                sign("22,121 98,121 98,115 22,115", 12.2, ORANGE),
            ],
        ),
    }


def brickheadz():
    figures = (
        ("#4f7355", "#8d9a8a", "#7c2b28"),
        (plate := "#8f959b", "#6b5a48", BLACK),
        ("#7fa268", "#d9d2c0", BLACK),
        ("#a65a2c", "#7a5136", "#e4bd92"),
        ("#222327", BLACK, "#a51d20"),
        ("#26272b", BLACK, "#5a5d63"),
        (BLACK, "#1f2024", plate),
        ("#b4b9be", "#9da2a8", BLACK),
        ("#b91c20", "#a5181c", BLACK),
        (WHITE, WHITE, BLACK),
    )
    parts = [box(0, 0, z, 46, 11, 1, BLACK) for z in (0, 14)]
    for i, (head, body, face) in enumerate(figures):
        x, z = 1.4 + 9 * (i % 5), 1 if i > 4 else 15
        parts += [
            box(x + 1.4, 3.6, z, 4.4, 3.6, 3.6, body),
            box(x + 0.6, 2.8, z + 3.6, 6, 5.2, 5, head),
            sign(
                f"{10 * x + 12:.0f},{10 * z + 72:.0f} {10 * x + 60:.0f},{10 * z + 72:.0f} {10 * x + 60:.0f},{10 * z + 54:.0f} {10 * x + 12:.0f},{10 * z + 54:.0f}",
                8.1,
                face,
            ),
        ]
    parts += [box(0.4, 0.4, z, 45.2, 10.2, 12.6, "#dfe8ec", alpha=0.16) for z in (1, 15)]
    return model(46, 11, 28, parts)


def buildings():
    rock, tower, slate = "#7d8078", "#d9c48c", "#4b5560"
    towers = ((5, 6, 4, 12), (12, 4, 3.4, 9), (18.5, 7, 4.4, 14), (25, 4, 3, 10), (29, 8, 3.2, 8), (9, 12, 2.6, 6))
    hogwarts = [
        box(0, 0, 0, 35, 24, 1, "#1f3a55"),
        box(2, 1, 1, 31, 17, 5.5, rock, taper=0.84),
        box(6, 5, 6.5, 23, 7, 5, tower),
        side("60,115 290,115 275,140 75,140", 6, 11, slate),
    ]
    for x, y, size, tall in towers:
        parts = [box(x, y, 5, size, size, tall - 3, tower), spire(x - 0.3, y - 0.3, tall + 2, size + 0.6, 5, slate)]
        hogwarts += parts
    smithy = [
        slab("0,40 60,0 230,0 270,50 260,190 40,210", 0, 1, "#7a8b4c"),
        box(10, 3, 1, 14, 13, 7, GREY),
        box(9, 2, 8, 15, 15, 5, WHITE),
        side("80,125 250,125 166,255 164,255", 1.4, 17.6, "#2f5b86"),
        side("92,130 238,130 166,240 164,240", 17.6, 17.8, WHITE),
        box(21, 5, 1, 4, 4, 24, "#6d7177"),
        box(4, 12, 1, 1.2, 1.2, 6, BROWN),
        box(1.4, 9.4, 6.4, 6.4, 6.4, 5, GREEN, taper=0.6),
    ]
    tree = [
        slab("40,20 230,10 260,120 220,230 60,240 0,130", 0, 1, GREEN),
        box(10.5, 9, 1, 6, 6, 18, BROWN, taper=0.7),
        *(
            part
            for x, y, z in ((1.5, 8, 13), (17.5, 10, 14), (9, 2, 17))
            for part in (
                box(x, y, z, 7.5, 7, 5.5, "#8a5a34"),
                box(x - 0.6, y - 0.6, z + 5.5, 8.7, 8.2, 2.6, "#27456b", taper=0.5),
            )
        ),
        box(2, 3, 25, 23, 18, 4, GREEN, taper=0.8),
        box(6, 5, 30.5, 15, 13, 4, "#3c7a3a", taper=0.6),
    ]
    minecraft = [
        box(0, 0, 0, 24, 9, 1.4, BROWN),
        box(0, 0, 1.4, 1.4, 9, 14.6, BROWN),
        box(22.6, 0, 1.4, 1.4, 9, 14.6, BROWN),
        box(1.4, 0, 14.6, 21.2, 9, 1.4, BROWN),
        box(1.4, 0, 1.4, 21.2, 0.6, 13.2, "#6fa8d8"),
        box(2, 0.6, 1.4, 20, 7, 2.6, GREEN),
        box(8, 0.6, 4, 8, 4, 2.6, GREY),
        box(3.4, 2, 4, 3.6, 3.4, 4.4, "#d98cb0"),
        box(17, 1.6, 4, 3.4, 3.4, 3.6, "#3c7a3a"),
    ]
    return {
        "hogwarts": model(35, 24, 21, hogwarts),
        "blacksmith": model(27, 21, 26, smithy),
        "tree-house": model(27, 24, 35, tree),
        "crafting-table": model(24, 9, 16, minecraft),
    }


def others():
    teal, skin = "#35aebd", "#5f8a58"
    ship = [
        slab("0,90 120,0 380,0 500,90 500,170 380,260 120,260 0,170", 0, 0.8, teal),
        box(8, 5, 0.8, 34, 16, 2, TAN, taper=0.85),
        side("0,130 20,60 80,25 300,25 300,110 110,105 60,125", 8, 18, BROWN),
        side("10,135 60,125 60,135 -30,190 -35,182", 12.4, 13.6, YELLOW),
        box(17, 8, 10.5, 12, 10, 6, BLACK),
        box(16.5, 7.5, 16.5, 13, 11, 1.4, YELLOW),
        box(32, 6, 2.8, 11, 13, 7, BROWN),
        side("120,100 132,100 158,560 152,560", 12.5, 13.5, BLACK),
        side("300,100 312,100 316,520 310,520", 12.5, 13.5, BLACK),
        *(box(x, 12, z, 18, 2.2, 2.2, part) for x, z, part in ((22, 42, WHITE), (21, 31, WHITE))),
        *(box(x + i, 11.8, z - 0.1, 2.4, 2.6, 2.4, RED) for x, z in ((23.5, 42), (22.5, 31)) for i in (0, 6, 12)),
        sign("158,555 210,560 208,525 156,520", 13.2, BLACK),
        *(box(x, y, z, 9, 9, 1.4, GREEN, taper=0.3) for x, y, z in ((7, 14, 13), (22, 14, 18), (35, 3, 14))),
        *(box(x, y, 2.8, 1, 1, z, "#8a5a34") for x, y, z in ((11, 18, 10.2), (39, 7, 11.2))),
    ]
    yoda = [
        box(3, 1, 0, 18, 13, 24, "#cdb88a", taper=0.72),
        box(8.6, 12.4, 1, 6.8, 1.2, 19, BROWN),
        box(6.4, 2.6, 24, 11.2, 10, 8.6, skin, taper=0.86),
        side("0,300 65,270 65,295", 6, 8.4, skin),
        side("240,300 175,270 175,295", 6, 8.4, skin),
        sign("85,292 105,292 105,280 85,280", 12.7, WHITE),
        sign("135,292 155,292 155,280 135,280", 12.7, WHITE),
        box(4, 13, 13, 4, 4, 3, skin),
        box(5.2, 14.2, 11, 1.6, 1.6, 7, GREY),
        box(5.3, 14.3, 18, 1.4, 1.4, 28, "#62d62f"),
        box(8, 14.6, 0, 9, 1, 5, BLACK),
    ]
    sauron = [
        box(3, 2, 0, 8, 7, 1.6, BLACK),
        box(5.5, 4, 1.6, 3, 3, 3, BLACK),
        side("30,60 70,35 110,60 115,150 95,200 45,200 25,150", 2, 9, "#45484d"),
        sign("40,150 64,135 64,125 42,130", 9.1, BLACK),
        sign("100,150 76,135 76,125 98,130", 9.1, BLACK),
        side("25,130 40,130 28,390 18,400", 5, 6.4, "#45484d"),
        side("115,130 100,130 112,390 122,400", 5, 6.4, "#45484d"),
        side("48,195 60,195 54,265", 4.6, 6.6, "#45484d"),
        side("92,195 80,195 86,265", 4.6, 6.6, "#45484d"),
        side("62,195 78,195 70,300", 4.6, 6.6, "#45484d"),
    ]
    horse = [
        slab("0,20 60,0 130,20 140,90 60,110 0,80", 0, 0.8, GREEN),
        side(
            "35,8 50,8 60,90 75,120 90,220 85,260 105,275 130,262 134,275 108,305 82,300 55,250 38,170 25,90",
            3.4,
            7.8,
            "#a35a34",
        ),
        side("85,215 130,240 125,252 80,235", 2.8, 4.4, WHITE),
        side("85,195 135,190 135,202 82,212", 6.8, 8.4, WHITE),
        side("62,255 85,300 105,305 78,308 48,262 32,190", 5, 6.2, TAN),
        side("28,95 5,60 0,12 14,20 38,80", 5, 6.2, TAN),
    ]
    train = [
        box(0, 0, 0, 13, 6, 0.8, BLACK),
        box(1, 1.4, 0.8, 11, 3.2, 1.8, RED),
        box(1, 1, 2.6, 4, 4, 5, BLACK),
        box(0.6, 0.6, 7.6, 4.8, 4.8, 0.7, DARK),
        box(5, 1.6, 2.6, 6.6, 2.8, 2.8, BLACK),
        box(9, 2.3, 5.4, 1.4, 1.4, 2, RED),
    ]
    steps = ((0, 9), (4.4, 6), (8.8, 3))
    stand = [box(x, 0, 0, 4.4 if x < 8 else 4, 32, z, "#2a2422") for x, z in steps]
    for (x, z), colours in zip(steps, ((DARK, WHITE), (WHITE, WHITE), (WHITE, ORANGE))):
        stand += [
            {"repeat": 4, "step": [0, 7.6, 0], "part": box(x + 1.2, 1.6 + 3.8 * i, z, 1.4, 1.8, 4, color, taper=0.7)}
            for i, color in enumerate(colours)
        ]
    return {
        "pirate-bay": model(50, 26, 56, ship),
        "yoda": model(24, 16, 46, yoda),
        "sauron": model(14, 10, 40, sauron),
        "horse": model(14, 11, 31, horse),
        "train": model(13, 6, 8.3, train),
        "minifigures": model(12.8, 32, 13, stand),
        "brickheadz": brickheadz(),
    }


def miniature(size, color, roof, window=GLASS):
    length, width, height = size
    low, belt = 0.6, height * 0.5
    return model(
        length,
        width,
        height,
        [
            box(0, 0.1, low, length, width - 0.2, belt - low, color),
            box(0.4, 0.3, belt, length * 0.8, width - 0.6, height - belt - 0.6, window),
            box(0.2, 0.2, height - 0.6, length * 0.82, width - 0.4, 0.6, roof),
            *(box(x, 0, 0, 1.4, width, 1.4, BLACK) for x in (0.9, length - 2.3)),
        ],
    )


def miniatures():
    caravan = [
        box(0, 0, 1.4, 15, 8, 3.6, "#1f3b30"),
        box(0, 0, 5, 15, 8, 6, WHITE),
        box(3, -0.1, 6, 6, 8.2, 3, GLASS),
        box(-0.4, -0.4, 11, 15.8, 8.8, 1, WHITE),
        box(2, 0.6, 12.4, 10, 6.8, 0.8, "#4b4036"),
        wheel(7.5, 1.6, 0.2, 7.8, BLACK),
    ]
    hauler = [
        box(0, 0.4, 1.8, 5.6, 3.6, 2.4, YELLOW),
        box(6.2, 0.4, 0.8, 5, 3.6, 1.8, YELLOW),
        box(6.6, 0.8, 2.6, 2.4, 2.8, 1.6, GLASS),
        *(box(x, 0, 0, 1.6, 4.4, 1.6, BLACK) for x in (0.8, 3.2, 7.4)),
    ]
    motorbike = [
        box(0, 1, 0, 1.8, 0.8, 1.8, BLACK),
        box(4.2, 1, 0, 1.8, 0.8, 1.8, BLACK),
        box(1, 0.8, 1.2, 3.8, 1.2, 1.4, "#5d1b20"),
        box(4, 0, 3, 0.5, 2.8, 0.5, SILVER),
    ]
    tank = [
        side("25,0 325,0 350,30 10,30", 0.6, 14.4, BLACK),
        side("10,22 345,22 365,50 335,90 10,90 0,55", 0, 15, "#575b5c"),
        side("30,90 215,90 232,112 205,140 45,140 25,115", 2.2, 12.8, "#606465"),
        box(22, 7.6, 11, 19, 1.2, 1.2, "#4b4f50"),
        box(22, 5.4, 11.2, 8, 0.8, 0.8, "#4b4f50"),
        box(26, 3, 9, 4, 4, 0.7, "#4b4f50"),
    ]
    return {
        "mini-defender": miniature((9, 4.6, 5), "#1f4a34", TAN),
        "mini-fiat": miniature((6.4, 3.4, 3.8), "#e3cf5c", "#e3cf5c"),
        "mini-camper": miniature((7.4, 3.6, 4.4), "#b52a2c", WHITE),
        "mini-mini": miniature((6.8, 3.6, 3.8), "#1f3b30", WHITE),
        "mini-bus": miniature((9, 3.4, 5.8), "#c02a2c", "#c02a2c", "#a32225"),
        "mini-motorbike": model(6, 2.8, 3.6, motorbike),
        "mini-hauler": model(11.2, 4.4, 4.4, hauler),
        "caravan": model(15, 8, 13.2, caravan),
        "tank": model(41, 15, 14, tank),
    }


def lego():
    made = {**cars(), **motorbikes(), **trucks(), **helmets(), **buildings(), **others(), **miniatures()}
    return {f"lego-{name}": built for name, built in made.items()}
