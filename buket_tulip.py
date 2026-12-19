"""Buket tulip pixel art. Jalankan dengan python buket_tulip.py setelah memasang pygame.
Spasi mengulang animasi, Esc menutup jendela.
"""

import os
import random
from math import ceil, cos, pi, radians, sin

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

W, H = 320, 360
SCALE, FPS = 2, 60
BLOOM_TIME = 2.0
PETAL_COUNT = 30
KNOT_Y = 249
BLACK = (0, 0, 0)


def palette(colors):
    return [pygame.Color("#" + code) for code in colors.split()]


PINK = palette("371020 5C1F33 8D2D50 B84A6E D15C82 E27A9B F4A7B9 FFC2CE FFDFE2 FFF5ED")
GREEN = palette("0B190F 1A2E17 2D4B28 4A6E38 739047 A2AC59 D2CA76")
KRAFT = palette("42252A 624039 8C6854 A67B65 B9937E D8B8A3 EBCDB1 F8E2C5 FFF0D9")
SATIN = palette("491829 72273F 973F57 B65D72 C87A88 E29AA7 F5B7BC FFD7D0 FFF0DC")
CREAM = palette("99615D D39491 E9B4AA F7D9BF FFF1D6")

# Posisi pangkal, lebar, tinggi, kemiringan, bentuk kelopak, koreksi terang.
# Urutan dari baris belakang ke depan menentukan tumpang tindih.
TULIPS = [
    (155, 73, 46, 54, -5, 0, -0.25),
    (118, 87, 45, 53, -17, 1, 0.10),
    (195, 84, 47, 54, 16, 2, 0.20),
    (91, 125, 44, 53, -27, 2, -0.25),
    (134, 112, 47, 55, -7, 2, 0.15),
    (177, 111, 46, 52, 9, 1, -0.55),
    (225, 118, 45, 53, 23, 0, -0.50),
    (120, 144, 47, 53, -20, 1, -0.30),
    (169, 145, 50, 57, -4, 0, 0.25),
    (209, 147, 45, 51, 22, 2, -0.30),
    (150, 175, 50, 58, -10, 0, 0.00),
    (187, 174, 48, 54, 17, 1, 0.30),
]

# Matriks Bayer 4x4 mencampur dua tingkat warna tanpa mengaburkan piksel.
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def layer(size=(W, H)):
    return pygame.Surface(size, pygame.SRCALPHA)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def path(*nodes):
    """Dua angka untuk titik biasa, empat untuk kurva Bezier kuadratik."""
    points = [nodes[0]]
    for node in nodes[1:]:
        if len(node) == 2:
            points.append(node)
            continue
        x, y = points[-1]
        cx, cy, ex, ey = node
        for i in range(1, 17):
            t = i / 16
            a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
            points.append((a*x + b*cx + c*ex, a*y + b*cy + c*ey))
    return points


def stroke(surface, color, *nodes, width=1):
    points = [(round(x), round(y)) for x, y in path(*nodes)]
    pygame.draw.lines(surface, color, False, points, width)


def paint(surface, colors, shade, *nodes):
    """Isi bentuk per baris. s melintasi lebar, v dari atas ke bawah,
    dan rim adalah jarak piksel dari tepi atas setiap kolom.
    """
    points = path(*nodes)
    top = min(y for x, y in points)
    height = max(y for x, y in points) - top
    rows = {}
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        if y2 < y1:
            x1, y1, x2, y2 = x2, y2, x1, y1
        for y in range(ceil(y1 - 0.5), ceil(y2 - 0.5)):
            x = x1 + (y + 0.5 - y1) * (x2 - x1) / (y2 - y1)
            rows.setdefault(y, []).append(x)
    first_y = {}
    for y, crossings in sorted(rows.items()):
        crossings.sort()
        v = (y + 0.5 - top) / height
        for left, right in zip(crossings[::2], crossings[1::2]):
            for x in range(ceil(left - 0.5), ceil(right - 0.5)):
                s = (x + 0.5 - left) / (right - left)
                rim = y - first_y.setdefault(x, y)
                value = shade(s, v, rim)
                index = int(value + (BAYER[y % 4][x % 4] + 0.5) / 16)
                surface.set_at((x, y), colors[max(0, min(index, len(colors) - 1))])


def make_tulip(style, light):
    """Bangun mahkota dari lapisan belakang, cekungan, dan kelopak depan."""
    flower = layer((52, 60))

    def petal(level, peak, *nodes):
        def shade(s, v, rim):
            # Lekukan memanjang mengikuti arah tumbuh tiap kelopak.
            curve = s - peak - 0.12 * sin(pi * v)
            shine = max(0, 1 - abs(curve) * 3.8)
            grain = 0.18 * sin(31 * s + 5 * v) + 0.12 * sin(53 * s - 4 * v)
            edge = max(0, 1 - rim / 4) * (1.9 if v < 0.5 else 0.6)
            return (level + light + shine + grain + edge
                    - 4.4 * curve**2 - 1.65 * v - 2.4 * v**6)
        paint(flower, PINK, shade, *nodes)

    tip = (13, 22, 17)[style]
    petal(5.6, 0.32, (3, 30), (1, 16, 8, 7), (tip, 1), (tip + 5, 5),
          (29, 8), (37, 2), (49, 10, 50, 28), (47, 52), (22, 59), (8, 46))
    petal(4.6, 0.25, (12, 19), (16, 4, 27, 4), (31, 6), (36, 5),
          (43, 13, 43, 27), (26, 43), (12, 36))
    paint(flower, PINK, lambda s, v, r: 1.9 - 1.5*sin(pi*s) + v,
          (8, 22), (14, 10, 25, 12), (36, 9, 46, 20), (34, 40), (15, 38))
    stroke(flower, PINK[7], (19, 12), (25, 10), (32, 11))
    stroke(flower, PINK[4], (23, 15), (26, 19), (27, 25))

    # Dua sisi yang melengkung membentuk siluet cawan.
    h = (8, 12, 6)[style]
    petal(5.9, 0.28, (26, 58), (5, 56, 2, 35), (-1, 21, 6, h),
          (11, h + 4), (16, h + 3), (26, 21, 30, 37), (36, 51, 26, 58))
    petal(5.7, 0.53, (23, 58), (25, 32, 32, 19), (37, 11, 44, 9),
          (46, 6 + style * 3), (54, 20, 49, 37), (45, 55, 30, 59), (23, 58))
    if style == 1:
        petal(5.4, 0.23, (5, 29), (8, 13, 17, 12), (27, 9), (36, 3),
              (40, 15, 33, 32), (26, 45, 27, 58), (8, 52, 5, 29))
        petal(5.0, 0.70, (19, 54), (17, 32, 34, 23), (42, 18), (47, 11),
              (51, 39, 40, 52), (31, 63, 19, 54))
    elif style == 2:
        petal(5.8, 0.43, (11, 37), (13, 21, 24, 15), (30, 9), (35, 5),
              (34, 18, 43, 31), (46, 51, 28, 59), (15, 56, 11, 37))
        petal(4.6, 0.26, (4, 30), (10, 19), (11, 14), (24, 25, 26, 38),
              (26, 52, 34, 56), (9, 62, 4, 30))
    else:
        petal(5.0, 0.26, (10, 32), (13, 20), (12, 13), (19, 16), (24, 15),
              (41, 26, 42, 40), (42, 54, 27, 59), (11, 56, 10, 32))
    stroke(flower, PINK[8], (5, h+5), (6, h+1), (9, h+3))
    stroke(flower, PINK[7], (3, 22), (3, 27))
    return flower


def leaf(surface, root, tip, bend, width, light):
    x, y = root
    tx, ty = tip
    mid = (x + tx) / 2 + bend
    my = (y + ty) / 2

    def shade(s, v, rim):
        return light + 1.2 * (s < 0.46) + 1.2 * (s < 0.12) - 1.6 * v + 0.4*sin(15*s)
    paint(surface, GREEN, shade, root, (mid-width, my, tx, ty), (mid+width, my, x, y))
    stroke(surface, GREEN[4], tip, (mid, my, x, y))


def gypsophila(surface, x, y, direction, seed):
    """Ranting baby's breath dengan bunga kecil krem dan kuncup merah muda."""
    rng = random.Random(seed)
    root = (x - 8*direction, y + 24)
    stroke(surface, GREEN[2], root, ((root[0]*3+160)//4, y+52))
    for i in range(7):
        dx = rng.randint(-9, 9)
        bx, by = x + dx, y + rng.randint(-6, 8) + abs(dx)//3
        stroke(surface, GREEN[3], root, (x - direction * 4, y + 10), (bx, by))
        if i % 3 == 1:
            pygame.draw.rect(surface, CREAM[2], (bx, by, 2, 2))
            surface.set_at((bx, by), CREAM[4])
        else:
            for a, b, c in [(-2, 0, 2), (0, -2, 3), (1, 0, 4), (0, 1, 1)]:
                pygame.draw.rect(surface, CREAM[c], (bx+a, by+b, 2, 2))
            surface.set_at((bx, by), CREAM[0])


def paper(surface, level, fold, *nodes):
    """Serat kertas dan bayangan lipatan mengikuti lebar bidang."""
    def shade(s, v, rim):
        grain = 0.17*sin(84*s) + 0.12*sin(161*s + 2*v)
        return level + grain + fold * (s - 0.5) + 0.45*cos(9*s) - 1.45*v + 0.9*(rim < 1)
    paint(surface, KRAFT, shade, *nodes)


def make_back():
    back = layer()
    paper(back, 4.8, -2, (44, 61), (122, 71), (198, 46), (259, 60),
          (276, 106), (189, 240), (143, 239), (60, 122))
    paper(back, 4.2, -3, (44, 61), (79, 75), (121, 95), (154, 227),
          (65, 130), (50, 96))
    paper(back, 5.6, 3, (196, 87), (259, 60), (268, 75, 274, 112),
          (204, 189), (172, 223))
    pygame.draw.polygon(back, GREEN[0], [(63, 113), (103, 99), (159, 119), (205, 96),
                                        (253, 124), (170, 221), (94, 151)])
    for x, y, *_ in TULIPS:
        stroke(back, GREEN[1], (x, y-6), (x, y+20, 162, 236), width=6)
        stroke(back, GREEN[3], (x-1, y-6), (x-1, y+20, 161, 236), width=3)
        stroke(back, GREEN[4], (x-2, y-6), (x-2, y+20, 160, 236))

    for tx, ty, bend, width, light in [
        (55, 54, -24, 20, 2.4), (125, 24, -6, 21, 2.1), (187, 18, 19, 18, 2.0),
        (92, 64, -10, 30, 1.9), (150, 71, 24, 27, 1.7), (221, 63, 10, 29, 2.1),
        (254, 46, 19, 25, 2.4), (269, 97, 0, 18, 2.0), (53, 112, 7, 22, 2.7),
        (98, 99, -12, 24, 1.7), (210, 91, 10, 24, 2.3), (223, 144, -8, 19, 2.6),
        (106, 136, -1, 16, 2.4), (138, 132, -10, 18, 2.0), (188, 136, -18, 14, 2.4),
    ]:
        leaf(back, (164, 236), (tx, ty), bend, width, light)
    for i, (x, y, d) in enumerate([(81, 59, -1), (124, 36, 1), (180, 35, 1),
                                    (235, 58, 1), (61, 121, -1), (252, 122, 1)]):
        gypsophila(back, x, y, d, i)
    return back


def make_wrap():
    wrap = layer()
    # Lembar kanan menimpa lipatan kiri di dekat ikatan pita.
    paper(wrap, 4.7, 3.2, (40, 90), (67, 122, 103, 152), (144, 199, 203, 213),
          (176, 255), (143, 255), (81, 167), (53, 131))
    paper(wrap, 5.3, -2.8, (42, 96), (73, 142), (118, 184), (150, 247), (84, 168))
    paper(wrap, 4.6, 3.4, (73, 139), (124, 186), (186, 215), (157, 251), (151, 245))
    paper(wrap, 5.1, -2, (97, 168), (142, 201), (164, 245), (154, 245))
    paper(wrap, 2.8, -2.4, (40, 90), (119, 167), (151, 203, 190, 209),
          (176, 220), (134, 201), (72, 140))
    stroke(wrap, KRAFT[6], (42, 95), (98, 155), (132, 191, 176, 208), width=3)
    stroke(wrap, KRAFT[7], (41, 91), (100, 152), (140, 197, 183, 209))
    stroke(wrap, KRAFT[5], (59, 124), (106, 168), (143, 206, 173, 215))

    paper(wrap, 5.4, -2.7, (145, 218), (186, 198, 224, 155), (278, 87),
          (269, 128), (221, 186), (181, 252), (150, 253))
    paper(wrap, 4.6, 2.9, (164, 249), (195, 194), (245, 145), (181, 251))
    paper(wrap, 5.6, 2.7, (149, 242), (152, 218), (191, 198), (164, 248))
    paper(wrap, 5.2, -3.0, (178, 245), (217, 182), (263, 134), (211, 207))
    paper(wrap, 3.7, 2.0, (149, 239), (141, 223), (165, 206),
          (194, 188, 228, 145), (278, 87), (258, 128), (204, 193, 149, 239))
    stroke(wrap, KRAFT[6], (149, 239), (141, 223), (193, 190, 232, 141), (278, 87), width=3)
    stroke(wrap, KRAFT[7], (141, 223), (193, 188, 231, 141), (277, 87))
    stroke(wrap, KRAFT[6], (146, 231), (189, 201, 229, 154), (260, 116))
    return wrap


def make_skirt():
    skirt = layer()
    # Lipatan yang melebar kembali di bawah simpul.
    paper(skirt, 4, 2, (142, 246), (178, 246), (204, 304), (180, 310),
          (151, 311), (115, 303))
    for level, fold, left, right, y in [
        (5, -4, 116, 135, 303), (3.5, 3, 135, 152, 310), (5.7, -3.7, 152, 177, 312),
        (3, 3, 177, 191, 307), (5.1, -3, 191, 204, 304),
    ]:
        a = 160 + (left-160)*0.37
        b = 160 + (right-160)*0.37
        paper(skirt, level, fold, (a, 249), (b, 249), (right, y-2),
              ((left+right)/2, y+2), (left, y))
    return skirt


def ribbon(surface, level, peak, *nodes):
    def shade(s, v, rim):
        gleam = max(0, 1 - 4*abs(s - peak - 0.11*sin(5*v)))
        return level + 2*gleam - 2.2*(s - peak)**2 + 0.65*cos(8*v) + 1.0*(rim == 0)
    paint(surface, SATIN, shade, *nodes)


def make_bow():
    bow = layer()
    # Ujung pita bercabang dan berombak.
    ribbon(bow, 3.3, 0.32, (147, 248), (162, 252), (136, 278, 134, 298),
           (131, 320, 111, 337), (110, 328), (100, 328), (117, 311, 121, 291),
           (129, 256, 147, 248))
    ribbon(bow, 3.9, 0.33, (158, 250), (176, 246), (186, 255, 191, 281),
           (196, 308, 221, 324), (211, 325), (207, 334), (185, 312, 178, 288),
           (171, 263, 158, 250))
    stroke(bow, SATIN[6], (176, 259), (186, 281, 188, 293))
    stroke(bow, SATIN[5], (107, 324), (120, 311, 124, 293))

    loop = layer((66, 44))
    ribbon(loop, 2.1, 0.42, (63, 23), (31, -5, 12, 7), (1, 12, 2, 29),
           (3, 43, 30, 38), (50, 34, 63, 25))
    # Bagian dalam loop dibuat transparan, memperlihatkan latar di belakang pita.
    pygame.draw.ellipse(loop, (0, 0, 0, 0), (13, 17, 36, 14))
    ribbon(loop, 3.3, 0.26, (2, 29), (3, 12, 12, 7), (27, -3, 45, 10),
           (64, 24), (58, 27), (34, 16, 22, 19), (10, 20, 8, 33))
    ribbon(loop, 3.7, 0.5, (2, 26), (10, 34, 30, 29), (61, 22),
           (60, 30), (37, 40, 18, 40), (1, 39, 2, 26))
    stroke(loop, SATIN[6], (8, 13), (15, 4, 28, 6))
    stroke(loop, SATIN[2], (27, 14), (38, 13, 55, 22))
    stroke(loop, SATIN[7], (17, 31), (29, 30))
    bow.blit(loop, (97, 224))
    bow.blit(pygame.transform.rotate(pygame.transform.flip(loop, True, False), 7), (155, 215))
    ribbon(bow, 3.3, 0.36, (149, 244), (151, 237, 165, 238), (173, 239, 172, 249),
           (170, 261, 160, 260), (148, 259, 149, 244))
    stroke(bow, SATIN[7], (153, 242), (156, 240), (163, 240))
    return bow


class Bouquet:
    def __init__(self):
        self.back = make_back()
        self.wrap = layer()
        gypsophila(self.wrap, 167, 165, 1, 64)
        gypsophila(self.wrap, 103, 144, -1, 71)
        self.wrap.blit(make_wrap(), (0, 0))
        self.bow = make_bow()
        self.skirt = make_skirt()
        self.flowers = [make_tulip(style, light) for *_, style, light in TULIPS]
        self.sprigs = {}
        for index, positions in [
            (7, [(91, 83, -1), (151, 79, 1), (214, 76, 1)]),
            (10, [(177, 122, 1), (214, 151, 1)]),
        ]:
            sprig = layer()
            for seed, (x, y, direction) in enumerate(positions):
                gypsophila(sprig, x, y, direction, 12 * index + seed)
            self.sprigs[index] = sprig
        self.full = self.arrange(1.0)

    def arrange(self, progress):
        upper = self.back.copy()
        for i, (x, y, w, h, angle, _, _) in enumerate(TULIPS):
            if i in self.sprigs:
                upper.blit(self.sprigs[i], (0, 0))
            # Kuncup tumbuh dari pangkal, lalu melebar. Baris depan sedikit terlambat.
            start = 0.24 * i / (len(TULIPS) - 1)
            t = smooth((progress - start) / 0.76)
            if t <= 0:
                continue
            height = round(h * (1 - (1-t)**2))
            width = round(w * t * (0.65 + 0.35*t))
            if min(height, width) < 1:
                continue
            sprite = pygame.transform.scale(self.flowers[i], (width, height))
            tilt = angle * (0.65 + 0.35*t)
            sprite = pygame.transform.rotate(sprite, -tilt)
            cx = x + 0.5 * height * sin(radians(tilt))
            cy = y - 0.5 * height * cos(radians(tilt))
            upper.blit(sprite, sprite.get_rect(center=(round(cx), round(cy))))
        upper.blit(self.wrap, (0, 0))
        return upper

    def draw(self, canvas, elapsed):
        progress = min(1.0, elapsed / BLOOM_TIME)
        canvas.blit(self.skirt, (0, 0))
        if progress < 1:
            canvas.blit(self.arrange(progress), (0, 0))
        else:
            # Geser bidang per pita horizontal, tanpa memutus pangkal di simpul.
            wind = 4.2 * sin((elapsed - BLOOM_TIME) * 1.22)
            start, shift = 0, round(wind)
            for y in range(1, KNOT_Y + 1):
                offset = round(wind * (1 - y / KNOT_Y)**1.45)
                if offset != shift:
                    canvas.blit(self.full, (shift, start), (0, start, W, y - start))
                    start, shift = y, offset
            canvas.blit(self.full, (0, start), (0, start, W, H-start))
        canvas.blit(self.bow, (0, 0))
        return progress


class Petal:
    def __init__(self):
        self.reset(True)

    def reset(self, initial=False):
        self.x = random.uniform(22, W-22)
        if random.random() < 0.55:
            self.x = random.uniform(22, 82)
            if random.random() < 0.5:
                self.x = W - self.x
        self.y = random.uniform(0, H) if initial else random.uniform(-25, 0)
        self.speed = random.uniform(14, 30)
        self.amplitude = random.uniform(6, 18)
        self.phase = random.uniform(0, 2*pi)
        self.spin = random.uniform(1.1, 2.8)
        self.color = random.choice(PINK[3:8])
        self.size = random.choice([2, 2, 3, 3, 4])

    def update(self, dt):
        self.y += self.speed * dt
        self.phase += self.spin * dt
        if self.y >= H:
            self.reset()

    def draw(self, canvas):
        x = round(self.x + sin(self.phase) * self.amplitude)
        y = round(self.y)
        fade = smooth(self.y / 28) * smooth((H - self.y) / 58)
        if fade <= 0:
            return
        color = self.color.lerp(BLACK, 1 - 0.88 * fade)
        tilt = round(cos(1.7*self.phase))
        span = round(self.size * abs(sin(self.phase)))
        pygame.draw.line(canvas, color, (x, y), (x + span, y + tilt), self.size)
        if span > 1:
            pygame.draw.line(canvas, PINK[3].lerp(BLACK, 1 - fade),
                             (x+1, y+1), (x+span, y+tilt+1))
        canvas.set_at((x, y), PINK[7].lerp(BLACK, 1 - fade))


# Huruf 3x5 dengan lebar tetap, tanpa file font tambahan.
GLYPHS = {
    "0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711",
    "5": "74717", "6": "74757", "7": "71122", "8": "75757", "9": "75717",
    "A": "25755", "B": "65656", "E": "74647", "I": "72227", "L": "44447",
    "M": "57755", "O": "25552", "P": "75744", "S": "74717", "T": "72222",
    "U": "55557", "%": "51245", " ": "00000",
}


def stats(canvas, progress, count):
    lines = [f"TULIPS {len(TULIPS):3}", f"BLOOM  {int(progress*100):3}%", f"PETALS {count:3}"]
    for line, label in enumerate(lines):
        for col, char in enumerate(label):
            for row, bits in enumerate(GLYPHS[char]):
                for bit in range(3):
                    if int(bits) & (4 >> bit):
                        canvas.set_at((11 + col*4 + bit, 328 + line*8 + row), (208, 195, 196))


def main():
    pygame.display.init()
    try:
        screen = pygame.display.set_mode((W*SCALE, H*SCALE))
        pygame.display.set_caption("Buket Tulip  |  Spasi untuk mengulang  •  Esc untuk keluar")
        canvas = pygame.Surface((W, H))
        bouquet = Bouquet()
        particles = [Petal() for _ in range(PETAL_COUNT)]
        clock = pygame.time.Clock()
        elapsed = 0.0
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key == pygame.K_SPACE:
                        elapsed = 0.0

            canvas.fill(BLACK)
            for petal in particles:
                petal.draw(canvas)
            # Sisakan ruang kosong di bawah angka agar teks mudah dibaca.
            canvas.fill(BLACK, (8, 325, 50, 27))
            progress = bouquet.draw(canvas, elapsed)
            stats(canvas, progress, sum(0 < p.y < H for p in particles))
            # scale menggunakan nearest-neighbor agar tepi piksel tetap tegas.
            pygame.transform.scale(canvas, screen.get_size(), screen)
            pygame.display.flip()
            dt = clock.tick(FPS) / 1000.0
            elapsed += dt
            for petal in particles:
                petal.update(dt)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()

