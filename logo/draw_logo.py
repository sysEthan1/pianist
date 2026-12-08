"""Pianist logoları — detaylı sürüm (64x56 piksel, gölgeli, dış hatlı).
Kullanım: python3 draw_logo2.py <çıktı_klasörü>
"""
import sys, os
from PIL import Image, ImageDraw

W, H = 64, 56
OUT = sys.argv[1] if len(sys.argv) > 1 else "out2"
os.makedirs(OUT, exist_ok=True)

C = {
    "ol":     (22, 12, 30),     # dış hat
    "lid":    (34, 20, 50),     # kapak alt yüzü
    "lid2":   (50, 30, 70),
    "lidhi":  (120, 76, 134),   # kapak kenar parlaması
    "case":   (58, 32, 78),     # gövde yan yüzü
    "case2":  (82, 46, 104),
    "case3":  (110, 64, 132),   # parlama
    "inner":  (28, 16, 38),
    "gold":   (214, 170, 84),
    "gold2":  (160, 118, 52),
    "white":  (242, 238, 230),
    "white2": (200, 196, 210),
    "ink":    (120, 108, 170),
    "keyb":   (16, 10, 20),
    "skin":   (246, 200, 166),
    "skin2":  (214, 156, 124),
    "hair":   (46, 34, 64),
    "hair2":  (78, 60, 104),
    "hair3":  (112, 92, 140),
    "coat":   (226, 116, 76),
    "coat2":  (184, 82, 56),
    "coat3":  (248, 150, 104),
    "collar": (246, 240, 232),
    "pants":  (46, 50, 76),
    "pants2": (68, 74, 106),
    "shoe":   (24, 18, 30),
    "wood":   (98, 56, 46),
    "wood2":  (132, 80, 62),
    "cush":   (202, 62, 112),
    "cush2":  (238, 104, 150),
}

def new():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def R(d, x0, y0, x1, y1, c): d.rectangle([x0, y0, x1, y1], fill=C[c])
def P(d, pts, c): d.polygon(pts, fill=C[c])
def L(d, pts, c): d.line(pts, fill=C[c], width=1)
def px(d, x, y, c): d.point((x, y), fill=C[c])

def outline(im):
    """Saydam olup dolu bir komşusu olan her piksele koyu dış hat çizer."""
    src = im.copy(); s = src.load(); o = im.load()
    for y in range(H):
        for x in range(W):
            if s[x, y][3]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and s[nx, ny][3]:
                    o[x, y] = C["ol"] + (255,); break
    return im

# ---------------------------------------------------------------- piyanist
def bench(d):
    R(d, 4, 39, 18, 41, "cush")
    R(d, 5, 39, 17, 39, "cush2")
    for x in (7, 11, 15): px(d, x, 40, "cush2")      # kapitone düğmeler
    R(d, 4, 42, 18, 43, "wood")
    R(d, 4, 42, 18, 42, "wood2")
    for x in (5, 16):
        R(d, x, 44, x + 1, 53, "wood"); R(d, x, 44, x, 53, "wood2")
    R(d, 6, 49, 16, 49, "wood")

def pianist(d, kx):
    """kx: klavyenin sol ucu (ellerin dokunduğu yer)."""
    # bacaklar
    R(d, 10, 35, kx + 1, 38, "pants")
    R(d, 11, 35, kx + 1, 35, "pants2")
    R(d, kx - 2, 38, kx + 1, 50, "pants")
    R(d, kx - 2, 39, kx - 2, 50, "pants2")
    R(d, kx - 2, 51, kx + 4, 52, "shoe")
    px(d, kx + 3, 51, "hair3")
    # gövde (kazak)
    P(d, [(8, 22), (16, 21), (18, 26), (18, 37), (7, 37), (7, 26)], "coat")
    R(d, 7, 24, 9, 37, "coat2")                       # sırt gölgesi
    L(d, [(11, 27), (12, 33)], "coat2")               # kıvrım
    L(d, [(14, 25), (15, 29)], "coat3")
    R(d, 7, 36, 18, 37, "coat2")                      # bel lastiği
    # uyluk (tabureye oturmuş, öne uzanan)
    R(d, 9, 36, kx + 1, 38, "pants")
    R(d, 10, 36, kx + 1, 36, "pants2")
    # yaka
    R(d, 12, 20, 16, 21, "collar"); px(d, 13, 22, "collar")
    # kol
    P(d, [(14, 23), (17, 23), (20, 30), (17, 31)], "coat")
    L(d, [(14, 24), (17, 31)], "coat2")
    R(d, 18, 29, kx - 1, 31, "coat")
    R(d, 18, 31, kx - 1, 31, "coat2")
    R(d, kx - 2, 29, kx - 1, 31, "coat3")             # manşet
    # el
    R(d, kx, 29, kx + 2, 30, "skin")
    px(d, kx + 3, 30, "skin"); px(d, kx + 1, 31, "skin2"); px(d, kx + 3, 31, "skin2")
    # boyun + baş
    R(d, 13, 18, 15, 19, "skin2")
    P(d, [(10, 10), (17, 10), (19, 14), (19, 16), (18, 18), (13, 19), (10, 17)], "skin")
    px(d, 19, 14, "skin2"); px(d, 18, 17, "skin2")    # burun, çene
    R(d, 16, 13, 16, 14, "ol")                        # göz
    px(d, 17, 16, "skin2")                            # ağız
    R(d, 12, 14, 13, 15, "skin2")                     # kulak
    # saç
    P(d, [(8, 9), (11, 6), (16, 6), (19, 8), (19, 11), (16, 11), (14, 13), (12, 12), (11, 16), (9, 16), (8, 13)], "hair")
    L(d, [(11, 7), (16, 7)], "hair2")
    L(d, [(9, 10), (13, 8)], "hair2")
    px(d, 14, 7, "hair3"); px(d, 12, 8, "hair3")
    px(d, 19, 11, "hair"); px(d, 18, 12, "hair")       # perçem
    px(d, 7, 12, "hair"); px(d, 8, 15, "hair2")

# ---------------------------------------------------------------- kuyruklu
def grand():
    im, d = new()
    # kapak (açık, arka kenardan menteşeli)
    P(d, [(27, 27), (36, 5), (42, 3), (59, 17), (63, 27)], "lid")
    P(d, [(36, 5), (42, 3), (59, 17), (55, 17), (40, 6)], "lid2")
    L(d, [(27, 27), (36, 5)], "lidhi"); L(d, [(36, 5), (42, 3)], "lidhi")
    L(d, [(28, 26), (36, 7)], "lid2")
    # kapak dikmesi
    L(d, [(50, 28), (47, 12)], "gold2"); L(d, [(51, 28), (48, 12)], "gold")
    # iç (pirinç döküm + teller)
    P(d, [(26, 27), (62, 27), (63, 29), (25, 29)], "inner")
    R(d, 30, 28, 61, 28, "gold")
    for x in range(32, 60, 4): px(d, x, 28, "gold2")
    # gövde yan yüzü (kuyruğa doğru kıvrılan)
    P(d, [(23, 30), (60, 30), (63, 31), (63, 35), (60, 38), (23, 38)], "case")
    R(d, 23, 30, 62, 30, "case3")
    R(d, 23, 31, 38, 37, "case2")
    L(d, [(24, 32), (37, 32)], "case3")
    L(d, [(61, 31), (61, 36)], "case2")
    # nota sehpası + kağıt
    P(d, [(24, 27), (27, 17), (36, 17), (33, 27)], "inner")
    P(d, [(26, 26), (28, 18), (35, 18), (32, 26)], "white")
    P(d, [(31, 26), (34, 18), (35, 18), (32, 26)], "white2")
    for y in (20, 22, 24):
        L(d, [(28 - (y - 20) // 4, y), (32 - (y - 20) // 4, y)], "ink")
    px(d, 30, 19, "ink"); px(d, 29, 21, "ink")
    # klavye
    R(d, 18, 29, 26, 30, "white")
    for x in (19, 20, 22, 23, 24): px(d, x, 29, "keyb")
    R(d, 18, 31, 26, 32, "case")                       # tuş altı
    R(d, 18, 31, 26, 31, "case3")
    R(d, 17, 28, 17, 32, "case2")                      # yanak
    # ayaklar
    def leg(x, y0, y1, dark=False):
        R(d, x, y0, x + 2, y1, "inner" if dark else "case")
        if not dark: R(d, x, y0, x, y1, "case3")
        R(d, x, y1 + 1, x + 2, y1 + 1, "gold")
    leg(41, 39, 45, dark=True)
    leg(23, 39, 50)
    leg(57, 39, 48)
    # pedal lir
    R(d, 33, 39, 35, 46, "case"); R(d, 33, 39, 33, 46, "case3")
    R(d, 31, 47, 37, 47, "case")
    for x in (31, 34, 37): px(d, x, 48, "gold")
    bench(d)
    pianist(d, 20)
    return outline(im)

# ---------------------------------------------------------------- dik piyano
def upright():
    im, d = new()
    # metronom
    P(d, [(42, 3), (44, 3), (46, 9), (40, 9)], "wood")
    L(d, [(43, 8), (45, 4)], "gold")
    # gövde
    R(d, 24, 10, 52, 51, "case")
    R(d, 23, 9, 53, 10, "case3")                       # üst kapak
    R(d, 46, 11, 52, 51, "case2")
    R(d, 24, 11, 24, 51, "case3")
    # üst panel oymalı çerçeve
    R(d, 27, 12, 45, 26, "inner")
    R(d, 28, 13, 44, 25, "case")
    # nota kağıdı
    R(d, 30, 15, 38, 24, "white")
    R(d, 37, 15, 38, 24, "white2")
    for y in (17, 19, 21, 23): L(d, [(31, y), (36, y)], "ink")
    px(d, 33, 16, "ink"); px(d, 35, 18, "ink")
    # klavye çıkıntısı
    R(d, 18, 27, 52, 27, "gold")
    R(d, 18, 28, 52, 30, "white")
    for x in range(19, 52, 7):
        for k in (0, 1, 3, 4, 5):
            if x + k < 52: px(d, x + k, 28, "keyb")
    R(d, 18, 31, 52, 33, "case")
    R(d, 18, 31, 52, 31, "case3")
    # konsol ayakları
    for x in (24, 49):
        R(d, x, 34, x + 2, 50, "case"); R(d, x, 34, x, 50, "case3")
    # alt panel
    R(d, 28, 36, 46, 47, "inner")
    R(d, 29, 37, 45, 46, "case")
    R(d, 30, 38, 44, 45, "case2")
    # pedallar
    for x in (32, 36, 40): R(d, x, 49, x + 1, 49, "gold")
    R(d, 23, 51, 53, 52, "inner")
    bench(d)
    pianist(d, 20)
    return outline(im)

def crop(im): return im.crop(im.getbbox())

def to_ansi(im, name):
    im = crop(im); w, h = im.size
    if h % 2:
        pad = Image.new("RGBA", (w, h + 1), (0, 0, 0, 0)); pad.paste(im, (0, 0)); im = pad; h += 1
    p = im.load(); lines = []
    for y in range(0, h, 2):
        s = ""
        for x in range(w):
            t, b = p[x, y], p[x, y + 1]
            if t[3] and b[3]:
                s += f"\x1b[38;2;{t[0]};{t[1]};{t[2]}m\x1b[48;2;{b[0]};{b[1]};{b[2]}m▀\x1b[0m"
            elif t[3]:
                s += f"\x1b[38;2;{t[0]};{t[1]};{t[2]}m▀\x1b[0m"
            elif b[3]:
                s += f"\x1b[38;2;{b[0]};{b[1]};{b[2]}m▄\x1b[0m"
            else:
                s += " "
        lines.append(s)
    open(os.path.join(OUT, name + ".ansi"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return w, h // 2

for name, im in (("pianist", grand()), ("pianist-mini", upright())):
    im.resize((W * 10, H * 10), Image.NEAREST).save(os.path.join(OUT, name + ".png"))
    c = crop(im); c.resize((c.width * 4, c.height * 4), Image.NEAREST).save(os.path.join(OUT, name + "-icon.png"))
    print(name, to_ansi(im, name))
