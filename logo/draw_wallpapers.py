# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 sysEthan1 — https://github.com/sysEthan1/pianist
"""Pianist duvar kâğıtları: her tema için 240x135 piksellik bir sahne çizer, 8 kat büyütür (1920x1080).
Logo ile aynı piksel dili; geçişler düzenli titreme (dithering) ile yapılır.
Kullanım: python3 logo/draw_wallpapers.py <çıktı_klasörü>
Görseller: tüm hakları saklıdır (bkz. logo/LICENSE).
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "desktop"))
from backend import THEMES  # noqa: E402

W, H, S = 240, 135, 8
OUT = sys.argv[1] if len(sys.argv) > 1 else "wallpapers"
os.makedirs(OUT, exist_ok=True)

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
mix = lambda a, b, t: tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def logo(scale=1):
    im = Image.open(os.path.join(HERE, "pianist.png")).convert("RGBA")
    im = im.crop(im.getbbox())
    im = im.resize((im.width // 8, im.height // 8), Image.NEAREST)
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im

def tint(im, col, dark):
    """Logoyu tek renkli siluete çevirir (gölge/uzak görüntü için)."""
    a = np.array(im); m = a[..., 3] > 0
    a[m, :3] = col if not dark else mix(col, (0, 0, 0), .4)
    return Image.fromarray(a)

def vgrad(img, y0, y1, c0, c1, x0=0, x1=W):
    """Dikey geçiş, titremeyle (dithering) iki renk arasında."""
    px = img.load()
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        for x in range(x0, x1):
            px[x, y] = c1 if t > BAYER[y % 4][x % 4] else c0

def bands(img, y0, y1, cols):
    n = len(cols) - 1
    step = (y1 - y0) / n
    for i in range(n):
        vgrad(img, int(y0 + i * step), int(y0 + (i + 1) * step), cols[i], cols[i + 1])

def noise(img, amount, seed, col):
    rnd = random.Random(seed); px = img.load()
    for _ in range(int(W * H * amount)):
        x, y = rnd.randrange(W), rnd.randrange(H)
        px[x, y] = col

def keyboard(d, y, h, white, black, line, x0=0, x1=W, kw=8):
    d.rectangle([x0, y, x1, y + h], fill=white)
    pat = [1, 1, 0, 1, 1, 1, 0]
    for i, x in enumerate(range(x0, x1, kw)):
        d.line([(x, y), (x, y + h)], fill=line)
        if pat[i % 7]:
            d.rectangle([x + kw - 3, y, x + kw + 2, y + int(h * .6)], fill=black)

def put(img, sprite, x, y):
    img.paste(sprite, (int(x), int(y)), sprite)

def stars(d, n, seed, cols, ymax):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.randrange(W), rnd.randrange(ymax)
        d.point((x, y), fill=rnd.choice(cols))
        if rnd.random() < .08:      # parlak yıldız: artı şekli
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                d.point((x + dx, y + dy), fill=cols[0])

def disc(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)

# ------------------------------------------------------------------ sahneler
def nocturne(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    bands(img, 0, 105, [mix(C["bg"], (0, 0, 0), .3), C["bg"], mix(C["bg"], C["accent2"], .35)])
    stars(d, 90, 1, [(250, 240, 210), (170, 160, 200), (120, 110, 150)], 80)
    disc(d, 190, 30, 11, (240, 226, 190)); disc(d, 195, 26, 10, mix(C["bg"], (0, 0, 0), .2))   # hilal
    d.rectangle([0, 105, W, H], fill=C["panel"])
    d.polygon([(0, 108), (60, 100), (120, 106), (180, 98), (240, 104), (240, 135), (0, 135)], fill=mix(C["panel"], (0, 0, 0), .25))
    put(img, logo(), 30, 104 - logo().height + 6)
    # pencerelerde sıcak ışık
    for x in (150, 162, 174):
        d.rectangle([x, 92, x + 6, 99], fill=C["accent"])
    return img

def fildisi(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    noise(img, .05, 2, mix(C["bg"], C["muted"], .15))
    keyboard(d, 98, 37, (252, 250, 245), (38, 32, 40), mix(C["bg"], C["muted"], .45))
    d.rectangle([0, 94, W, 97], fill=C["accent"])
    put(img, logo(), 104, 94 - logo().height)
    return img

def abanoz(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    noise(img, .06, 3, mix(C["bg"], (255, 255, 255), .06))
    keyboard(d, 92, 43, (34, 32, 34), (10, 9, 10), (22, 21, 22))
    d.rectangle([0, 88, W, 90], fill=C["accent"])              # kırmızı keçe
    put(img, tint(logo(), C["text"], False), 18, 88 - logo().height)
    return img

CLEF = ["..##..", ".#..#.", ".#..#.", "..#.#.", "...#..", "..##..", ".#.#..", "#..#.#", "#..#.#", ".#.#.#",
        "..###.", "...#..", "...#..", ".#.#..", "..#..."]

def nota(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    noise(img, .03, 4, mix(C["bg"], C["muted"], .12))
    ink, line = hexc(t["text"]), mix(C["bg"], C["accent"], .45)
    melody = [[4, 3, 2, 3, 4, 4, 4, 0, 3, 3, 3, 0, 4, 6, 6], [4, 3, 2, 3, 4, 4, 4, 4, 3, 3, 4, 3, 2, 0, 0],
              [7, 6, 5, 6, 7, 7, 7, 0, 6, 6, 6, 0, 7, 9, 9]]
    for row, y0 in enumerate((22, 56, 90)):
        for i in range(5):
            d.line([(14, y0 + i * 4), (226, y0 + i * 4)], fill=line)
        for r, s in enumerate(CLEF):                           # sol anahtarı
            for c, ch in enumerate(s):
                if ch == "#": d.point((17 + c, y0 - 4 + r), fill=ink)
        for i, n in enumerate(melody[row]):
            if n == 0: continue                                # sus
            x, y = 36 + i * 12 + (row * 3) % 5, y0 + 16 - n * 2
            d.ellipse([x, y - 1, x + 3, y + 2], fill=ink)
            d.line([(x + 3, y), (x + 3, y - 9)], fill=ink)
        d.line([(226, y0), (226, y0 + 16)], fill=ink)
    d.rectangle([186, 118, 230, 119], fill=hexc(t["accent2"]))   # kurşun kalem çizgisi
    put(img, logo(), 196, 118 - logo().height)
    return img

def vinil(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    noise(img, .05, 5, mix(C["bg"], (0, 0, 0), .3))
    cx, cy = 168, 66
    disc(d, cx, cy, 54, (18, 14, 12))
    for r in range(50, 18, -3):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(34, 28, 24))
    disc(d, cx, cy, 16, C["accent"]); disc(d, cx, cy, 2, C["bg"])
    d.arc([cx - 44, cy - 44, cx + 44, cy + 44], 200, 240, fill=(80, 66, 56))   # parıltı
    d.line([(224, 12), (214, 70), (196, 88)], fill=(200, 190, 180), width=2)    # pikap kolu
    disc(d, 224, 12, 4, (120, 110, 100))
    put(img, logo(), 26, 100 - logo().height)
    d.rectangle([14, 100, 100, 102], fill=C["accent2"])
    return img

def akustik(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    rnd = random.Random(6)
    for i, y in enumerate(range(0, H, 15)):                    # tahta kalaslar
        base = mix(C["bg"], C["accent2"], .18 + .06 * (i % 3))
        d.rectangle([0, y, W, y + 14], fill=base)
        d.line([(0, y + 14), (W, y + 14)], fill=mix(base, (0, 0, 0), .25))
        for _ in range(26):
            x, yy, ln = rnd.randrange(W), y + rnd.randrange(2, 13), rnd.randrange(8, 40)
            d.line([(x, yy), (x + ln, yy)], fill=mix(base, (0, 0, 0), .12))
    disc(d, 176, 60, 26, mix(C["accent2"], (0, 0, 0), .55)); disc(d, 176, 60, 22, (30, 22, 16))   # ses deliği
    for i in range(6):
        d.line([(150 + i * 0, 60 - 15 + i * 6), (240, 60 - 15 + i * 6)], fill=(220, 214, 200))       # teller
    put(img, logo(), 40, 92 - logo().height)
    return img

def caz(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    bands(img, 0, H, [mix(C["bg"], (0, 0, 0), .4), C["bg"], mix(C["bg"], C["accent2"], .3)])
    px = img.load()
    for y in range(8, 112):                                      # sahne ışığı konisi
        half = 6 + (y - 8) * .55
        for x in range(int(120 - half), int(120 + half)):
            if 0 <= x < W and ((x + y) % 2 == 0):
                px[x, y] = mix(px[x, y], (240, 220, 160), .22)
    for x in range(20, 230, 22):
        disc(d, x, 6, 2, C["accent"])
    d.rectangle([0, 112, W, H], fill=mix(C["panel"], C["accent"], .12))
    d.line([(0, 112), (W, 112)], fill=C["accent"])
    put(img, logo(), 120 - logo().width // 2, 112 - logo().height)
    return img

def serenat(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    bands(img, 0, 100, [mix(C["accent"], (60, 30, 70), .5), C["accent"], C["accent2"], (250, 214, 160)])
    disc(d, 70, 100, 22, (255, 236, 190))
    rnd = random.Random(8)
    x = 0
    while x < W:                                                 # çatılar
        w, h = rnd.randrange(14, 30), rnd.randrange(8, 26)
        col = mix(C["text"], C["accent"], .25)
        d.rectangle([x, 100 - h, x + w, H], fill=col)
        if rnd.random() < .5:
            d.polygon([(x, 100 - h), (x + w // 2, 100 - h - 6), (x + w, 100 - h)], fill=col)
        for wy in range(100 - h + 4, 128, 7):
            if rnd.random() < .35:
                d.rectangle([x + 3, wy, x + 5, wy + 2], fill=(255, 214, 140))
        x += w + rnd.randrange(0, 3)
    put(img, logo(), 176, 100 - logo().height + 2)
    return img

def pastoral(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    bands(img, 0, 80, [mix(C["bg"], (0, 0, 0), .2), C["bg"], mix(C["bg"], C["accent2"], .25)])
    disc(d, 60, 40, 9, C["accent2"])
    for k, (base, amp, ph) in enumerate(((78, 6, 0), (92, 8, 2), (108, 6, 4))):
        col = mix(C["panel"], C["accent"], .18 + .14 * k)
        pts = [(x, base + amp * math.sin(x / 24 + ph)) for x in range(0, W + 1, 4)]
        d.polygon(pts + [(W, H), (0, H)], fill=col)
    rnd = random.Random(9)
    for _ in range(7):                                         # ağaçlar
        x = rnd.randrange(10, 230); y = 92 + rnd.randrange(0, 10)
        d.rectangle([x, y, x + 1, y + 5], fill=(70, 50, 36))
        disc(d, x, y - 2, 4, mix(C["accent"], (0, 0, 0), .35))
    put(img, logo(), 150, 104 - logo().height)
    return img

def barkarol(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    bands(img, 0, 70, [mix(C["bg"], (0, 0, 0), .3), C["bg"], mix(C["bg"], C["accent"], .25)])
    stars(d, 40, 10, [(230, 240, 250), (140, 170, 190)], 50)
    disc(d, 182, 26, 8, (236, 232, 214))
    bands(img, 70, H, [mix(C["bg"], C["accent"], .3), C["panel"], mix(C["panel"], (0, 0, 0), .4)])
    for y in range(74, H, 6):                                 # dalgalar
        for x in range((y * 7) % 12, W, 12):
            d.line([(x, y), (x + 4, y)], fill=mix(C["accent"], C["panel"], .4))
    for y in range(72, 120, 3):                               # ay yansıması
        d.line([(178 + (y % 5), y), (186 - (y % 4), y)], fill=(220, 220, 200))
    d.polygon([(40, 86), (96, 86), (88, 94), (48, 94)], fill=C["accent2"])   # kayık
    d.line([(64, 86), (64, 58)], fill=(230, 220, 200))
    d.polygon([(65, 60), (65, 84), (84, 84)], fill=(236, 230, 216))
    return img

def konsol(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    for y in range(0, H, 2):
        d.line([(0, y), (W, y)], fill=mix(C["bg"], C["accent"], .05))
    green = tint(logo(), C["accent"], False)
    put(img, green, 24, 30)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 9)
    d.fontmode = "1"                                           # kenar yumuşatma yok: piksel yazı
    lines = ["pianist@pianist:~$ pie", ":: Sistem güncel", "pianist@pianist:~$ "]
    for i, s in enumerate(lines):
        d.text((24, 66 + i * 12), s, font=f, fill=C["accent"] if i != 1 else C["muted"])
    w = d.textlength(lines[-1], font=f)
    d.rectangle([24 + w + 1, 66 + 24, 24 + w + 6, 66 + 34], fill=C["accent"])   # imleç
    return img

def kehribar(t, C):
    img = Image.new("RGB", (W, H), C["bg"]); d = ImageDraw.Draw(img)
    bands(img, 0, 100, [mix(C["bg"], C["accent"], .12), C["bg"], mix(C["bg"], C["accent"], .25)])
    for x in range(0, W, 10):                                 # parke
        for y in range(100, H, 5):
            col = mix(C["accent2"] if False else C["accent"], (60, 40, 20), .35 + .1 * (((x // 10) + (y // 5)) % 2))
            d.rectangle([x, y, x + 9, y + 4], fill=col)
    d.line([(150, 0), (150, 22)], fill=(80, 60, 40))           # sarkan lamba
    d.polygon([(140, 22), (160, 22), (156, 30), (144, 30)], fill=C["accent"])
    px = img.load()
    for y in range(30, 100):
        half = (y - 30) * .45
        for x in range(int(150 - half), int(150 + half)):
            if (x + y) % 2 == 0:
                px[x, y] = mix(px[x, y], (255, 230, 170), .18)
    put(img, logo(), 150 - logo().width // 2, 100 - logo().height)
    return img

SCENES = {"nocturne": nocturne, "fildisi": fildisi, "abanoz": abanoz, "nota": nota, "vinil": vinil,
          "akustik": akustik, "caz": caz, "serenat": serenat, "pastoral": pastoral, "barkarol": barkarol,
          "konsol": konsol, "kehribar": kehribar}

if __name__ == "__main__":
    for key, t in THEMES.items():
        C = {k: hexc(v) for k, v in t.items() if isinstance(v, str) and v.startswith("#")}
        img = SCENES[key](t, C)
        img.resize((W * S, H * S), Image.NEAREST).save(os.path.join(OUT, key + ".png"))
        img.save(os.path.join(OUT, key + "-thumb.png"))      # ayarlardaki küçük önizleme için 240x135
        print(key)
