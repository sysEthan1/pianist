"""Pianist amblemi: kuyruklu piyanonun üstten silüeti (Pianist) ve dik piyano (Pianist Mini).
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

def keys(d, x0, x1, y):
    d.rectangle([x0, y, x1, y + 2], fill=WKEY)
    pat = [1, 1, 0, 1, 1, 1, 0]                    # siyah tuş deseni (2+3)
    for i, x in enumerate(range(x0 + 1, x1)):
        if pat[i % 7]:
            d.point((x, y), fill=BKEY); d.point((x, y + 1), fill=BKEY)

def grand():
    W, H = 22, 30
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # üstten silüet: solda düz kenar, sağda kıvrılan kenar, tepede kuyruk
    d.polygon([(2, 25), (2, 4), (3, 2), (5, 1), (7, 1), (9, 3), (10, 7), (11, 10),
               (13, 13), (16, 16), (18, 18), (19, 20), (19, 25)], fill=BODY)
    # pirinç döküm çizgisi, kıvrımı takip eder
    d.line([(4, 22), (4, 5), (6, 3), (8, 5), (9, 9), (11, 13), (14, 16), (16, 18), (17, 20), (17, 22)], fill=GOLD)
    keys(d, 1, 20, 26)
    d.rectangle([1, 29, 20, 29], fill=EDGE)
    return outline(im, EDGE)

def upright():
    W, H = 22, 30
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 18, 25], fill=BODY)
    d.rectangle([2, 2, 19, 3], fill=EDGE)
    d.rectangle([6, 6, 15, 12], outline=GOLD)          # üst panel çerçevesi
    keys(d, 1, 20, 15)
    d.rectangle([1, 18, 20, 18], fill=EDGE)
    d.rectangle([6, 20, 15, 24], outline=GOLD)         # alt panel
    d.rectangle([3, 26, 4, 28], fill=BODY); d.rectangle([17, 26, 18, 28], fill=BODY)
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
    """Linux konsolu için ASCII: $1 gövde, $2 pirinç, $3 beyaz tuş, $4 kenar/siyah tuş."""
    im = crop(im); w, h = im.size
    if h % 2:
        p = Image.new("RGBA", (w, h + 1), (0, 0, 0, 0)); p.paste(im); im = p; h += 1
    px = im.load()
    code = {BODY: "1", GOLD: "2", WKEY: "3", EDGE: "4", BKEY: "4"}
    ch = {"1": "#", "2": "%", "3": "=", "4": "#"}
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
