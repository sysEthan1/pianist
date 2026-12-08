# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 sysEthan1 — https://github.com/sysEthan1/pianist
"""Pianist amblemi: kuyruklu piyanoda çalan bir piyanist (Pianist), dik piyanoda (Pianist Mini).
Sade, düz renkli piksel çizim. Çıktılar:
  <ad>.png / <ad>-icon.png    büyütülmüş görseller
  <ad>.ansi                   fastfetch (terminal, 24-bit renk, yarım blok)
  <ad>-tty.txt                fastfetch (Linux konsolu, ASCII + $1..$4 renkleri)
  splash.png, <ad>-wallpaper.png
Kullanım: python3 draw_logo.py <çıktı_klasörü>
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)

BODY = (92, 52, 120)    # mürdüm
EDGE = (40, 22, 54)     # kenar
GOLD = (214, 170, 84)   # pirinç çizgi
WKEY = (240, 236, 228)  # beyaz tuş
BKEY = (24, 16, 30)     # siyah tuş
BG   = (30, 31, 38)

def outline(im, col):
    s = im.copy(); p = s.load(); o = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            if p[x, y][3]: continue
            if any(0 <= x+dx < w and 0 <= y+dy < h and p[x+dx, y+dy][3]
                   for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))):
                o[x, y] = col + (255,)
    return im

SKIN = (244, 196, 160)
HAIR = (46, 34, 64)
COAT = (226, 116, 76)
PANT = (52, 58, 88)
WOOD = (120, 72, 56)
CUSH = (202, 62, 112)
LID  = (70, 40, 92)

def keys(d, x0, x1, y, h=2):
    d.rectangle([x0, y, x1, y + h - 1], fill=WKEY)
    pat = [1, 1, 0, 1, 1, 1, 0]
    for i, x in enumerate(range(x0, x1 + 1)):
        if pat[i % 7]: d.point((x, y), fill=BKEY)

def player(d, kx):
    """Tabureye oturmuş, kx'teki tuşlara uzanan piyanist (yandan)."""
    d.rectangle([1, 18, 8, 19], fill=CUSH)            # tabure
    d.rectangle([2, 20, 2, 25], fill=WOOD); d.rectangle([7, 20, 7, 25], fill=WOOD)
    d.rectangle([3, 16, kx, 17], fill=PANT)            # uyluk
    d.rectangle([kx - 1, 18, kx, 24], fill=PANT)       # baldır
    d.rectangle([kx - 1, 25, kx + 2, 25], fill=EDGE)   # ayakkabı
    d.rectangle([2, 10, 7, 17], fill=COAT)             # gövde
    d.rectangle([6, 11, kx - 1, 12], fill=COAT)        # kol
    d.rectangle([kx, 12, kx + 1, 12], fill=SKIN)       # el
    d.rectangle([3, 4, 7, 9], fill=SKIN)               # baş
    d.rectangle([2, 3, 7, 5], fill=HAIR)               # saç
    d.rectangle([2, 6, 3, 8], fill=HAIR)
    d.point((6, 6), fill=EDGE)                         # göz

def grand():
    W, H = 32, 27
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(12, 11), (28, 1), (30, 1), (30, 11)], fill=LID)      # açık kapak
    d.line([(25, 11), (27, 5)], fill=GOLD)                            # kapak çubuğu
    d.rectangle([12, 12, 30, 17], fill=BODY)                          # gövde
    d.rectangle([12, 12, 30, 12], fill=GOLD)
    d.rectangle([13, 18, 14, 25], fill=BODY); d.rectangle([28, 18, 29, 25], fill=BODY)  # ayaklar
    d.rectangle([20, 18, 21, 23], fill=BODY); d.rectangle([19, 24, 22, 24], fill=GOLD)  # pedal
    player(d, 10)
    keys(d, 9, 12, 13)
    return outline(im, EDGE)

def upright():
    W, H = 32, 27
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([14, 2, 28, 25], fill=BODY)                           # gövde
    d.rectangle([13, 1, 29, 2], fill=EDGE)
    d.rectangle([17, 4, 25, 9], outline=GOLD)                         # üst panel
    d.rectangle([9, 15, 28, 16], fill=BODY)
    d.rectangle([17, 18, 25, 23], outline=GOLD)                       # alt panel
    player(d, 10)
    keys(d, 9, 28, 13)
    return outline(im, EDGE)

def crop(im): return im.crop(im.getbbox())

def ansi(im):
    im = crop(im); w, h = im.size
    if h % 2:
        p = Image.new("RGBA", (w, h + 1), (0, 0, 0, 0)); p.paste(im); im = p; h += 1
    px = im.load(); rows = []
    for y in range(0, h, 2):
        s = ""
        for x in range(w):
            t, b = px[x, y], px[x, y + 1]
            if t[3] and b[3]: s += f"\x1b[38;2;{t[0]};{t[1]};{t[2]}m\x1b[48;2;{b[0]};{b[1]};{b[2]}m▀\x1b[0m"
            elif t[3]: s += f"\x1b[38;2;{t[0]};{t[1]};{t[2]}m▀\x1b[0m"
            elif b[3]: s += f"\x1b[38;2;{b[0]};{b[1]};{b[2]}m▄\x1b[0m"
            else: s += " "
        rows.append(s)
    return "\n".join(rows) + "\n", w, h // 2

def tty(im):
    """Linux konsolu için ASCII: $1 piyano, $2 pirinç, $3 beyaz/ten, $4 kenar, $5 kazak, $6 pantolon."""
    im = crop(im); w, h = im.size
    if h % 2:
        p = Image.new("RGBA", (w, h + 1), (0, 0, 0, 0)); p.paste(im); im = p; h += 1
    px = im.load()
    code = {BODY: "1", GOLD: "2", WKEY: "3", EDGE: "4", BKEY: "4", SKIN: "3", HAIR: "4", COAT: "5", PANT: "6", WOOD: "5", CUSH: "1", LID: "1"}
    ch = {"1": "#", "2": "%", "3": "=", "4": "#", "5": "#", "6": "#"}
    rows = []
    for y in range(0, h, 2):
        s, cur = "", None
        for x in range(w):
            t, b = px[x, y], px[x, y + 1]
            c = t if t[3] else b
            if not c[3]:
                s += " "; continue
            k = code.get(c[:3], "1")
            # yalnızca üst/alt yarı doluysa ince karakter
            g = ch[k] if (t[3] and b[3]) else ("'" if t[3] else ".")
            if k != cur: s += "$" + k; cur = k
            s += g
        rows.append(s)
    return "\n".join(rows) + "\n"

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_N = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def lockup(im, size, scale, title, sub, logo_xy, text_x):
    """Arka plan + amblem + yazı."""
    canvas = Image.new("RGB", size, BG)
    big = crop(im).resize((crop(im).width * scale, crop(im).height * scale), Image.NEAREST)
    canvas.paste(big, logo_xy, big)
    d = ImageDraw.Draw(canvas)
    fs = max(28, scale * 7)
    d.text((text_x, logo_xy[1] + big.height // 2 - fs), title, font=ImageFont.truetype(FONT_B, fs), fill=WKEY)
    d.text((text_x + 2, logo_xy[1] + big.height // 2 + fs // 5), sub, font=ImageFont.truetype(FONT_N, fs // 3), fill=GOLD)
    return canvas, big

for name, im, title in (("pianist", grand(), "Pianist"), ("pianist-mini", upright(), "Pianist Mini")):
    c = crop(im)
    c.resize((c.width * 8, c.height * 8), Image.NEAREST).save(f"{OUT}/{name}.png")
    c.resize((c.width * 4, c.height * 4), Image.NEAREST).save(f"{OUT}/{name}-icon.png")
    a, w, h = ansi(im)
    open(f"{OUT}/{name}.ansi", "w", encoding="utf-8").write(a)
    open(f"{OUT}/{name}-tty.txt", "w", encoding="utf-8").write(tty(im))
    print(name, "fastfetch:", w, "x", h)
    # duvar kağıdı: ortada amblem + yazı
    wp = Image.new("RGB", (1920, 1080), BG)
    big = c.resize((c.width * 8, c.height * 8), Image.NEAREST)
    d = ImageDraw.Draw(wp); f = ImageFont.truetype(FONT_B, 64)
    tw = d.textlength(title, font=f)
    total = big.width + 48 + tw
    x0 = int((1920 - total) // 2); y0 = (1080 - big.height) // 2
    wp.paste(big, (x0, y0), big)
    d.text((x0 + big.width + 48, y0 + big.height // 2 - 44), title, font=f, fill=WKEY)
    wp.save(f"{OUT}/{name}-wallpaper.png")

# açılış menüsü (640x480): amblem + yazı üst kısımda, menü altta
im = grand(); c = crop(im); big = c.resize((c.width * 5, c.height * 5), Image.NEAREST)
sp = Image.new("RGB", (640, 480), BG); sp.paste(big, (48, 32), big)
d = ImageDraw.Draw(sp)
d.text((48 + big.width + 32, 64), "Pianist", font=ImageFont.truetype(FONT_B, 48), fill=WKEY)
d.text((50 + big.width + 32, 124), "1.0  ·  Debian 13 tabanlı", font=ImageFont.truetype(FONT_N, 16), fill=GOLD)
sp.save(f"{OUT}/splash.png")
