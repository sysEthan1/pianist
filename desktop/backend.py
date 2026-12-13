# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 sysEthan1 — https://github.com/sysEthan1/pianist
"""Pianist Desktop arka ucu.

Arayüzün (WebKit) çağırabileceği komutların tamamı burada, beyaz liste olarak durur.
Bu dosya GTK'ya bağlı değildir; böylece tek başına test edilebilir.
Komutlar kabuk (shell) kullanmaz: her dış program argüman listesiyle çalıştırılır.
"""
import configparser, glob, json, os, re, shlex, shutil, subprocess, threading, time
import urllib.request, urllib.error

HOME = os.path.expanduser("~")
CONF_DIR = os.environ.get("PIANIST_CONF", os.path.join(HOME, ".config", "pianist"))
CONF = os.path.join(CONF_DIR, "desktop.json")
AI_CONF = os.path.join(CONF_DIR, "ai.json")
DATA = os.environ.get("PIANIST_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
WALLPAPERS = os.environ.get("PIANIST_WALLPAPERS", "/usr/share/pianist/wallpapers")
TERMINAL = ["uxterm", "-T"]
try:
    VERSION = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "VERSION")).read().strip()
except OSError:
    VERSION = "geliştirme"

def is_live():
    """Canlı (USB/ISO) oturumda mıyız?"""
    return os.path.isdir("/run/live/medium")

def clean_markup(text):
    """Bildirim gövdesindeki basit HTML etiketlerini ve varlıklarını temizler."""
    text = re.sub(r"<[^>]{0,200}>", "", text or "")
    for a, b in (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&")):
        text = text.replace(a, b)
    return text

DEFAULTS = {
    "theme": "nocturne",
    "wallpaper": "/usr/share/pianist/wallpapers/nocturne.png",
    "pins": ["firefox-esr.desktop", "pcmanfm.desktop", "debian-uxterm.desktop"],
    "keyboard": "tr",
    "clock24": True,
}

# Temalar. radius: köşe yuvarlaklığı (px), font: sans | serif | mono, texture: none | paper | grain | staff
THEMES = {
    "nocturne": {"name": "Nocturne",    "note": "Gece yarısı, mum ışığında bir piyano",
                 "dark": True,  "bg": "#1b1a24", "panel": "#24222f", "card": "#2e2b3b", "text": "#ece9f2", "muted": "#a29db3",
                 "accent": "#c79a4b", "accent2": "#7d5aa6", "radius": 14, "font": "sans", "texture": "none"},
    "fildisi":  {"name": "Fildişi",     "note": "Tuşların rengi, sabah ışığı",
                 "dark": False, "bg": "#f3efe6", "panel": "#faf7f1", "card": "#fffdf9", "text": "#2a2530", "muted": "#736c7a",
                 "accent": "#7d5aa6", "accent2": "#c79a4b", "radius": 12, "font": "sans", "texture": "paper"},
    "abanoz":   {"name": "Abanoz",      "note": "Siyah tuşlar ve kırmızı keçe",
                 "dark": True,  "bg": "#121112", "panel": "#1a191a", "card": "#232123", "text": "#eeeae6", "muted": "#9a948f",
                 "accent": "#c8433a", "accent2": "#e9e3da", "radius": 6, "font": "sans", "texture": "grain"},
    "nota":     {"name": "Nota Kâğıdı", "note": "Mürekkep, porte ve kurşun kalem",
                 "dark": False, "bg": "#fbfaf6", "panel": "#ffffff", "card": "#ffffff", "text": "#1d2733", "muted": "#66717d",
                 "accent": "#2f5d8a", "accent2": "#b23a48", "radius": 3, "font": "serif", "texture": "staff"},
    "vinil":    {"name": "Vinil",       "note": "Eski plaklar, sıcak lamba",
                 "dark": True,  "bg": "#1e1712", "panel": "#271e17", "card": "#31261d", "text": "#f2e6d8", "muted": "#b09a85",
                 "accent": "#e08a3c", "accent2": "#8c4a2f", "radius": 18, "font": "sans", "texture": "grain"},
    "akustik":  {"name": "Akustik",     "note": "Ladin ağacı ve gitar teli",
                 "dark": False, "bg": "#efe4d2", "panel": "#f7efe2", "card": "#fcf7ee", "text": "#33281c", "muted": "#7d6c58",
                 "accent": "#5e7d3b", "accent2": "#b2733a", "radius": 10, "font": "serif", "texture": "paper"},
    "caz":      {"name": "Caz Kulübü",  "note": "Duman, pirinç ve mavi ışık",
                 "dark": True,  "bg": "#0f1624", "panel": "#151e2f", "card": "#1c283c", "text": "#e6ecf5", "muted": "#8fa0b8",
                 "accent": "#d9a441", "accent2": "#3d6fb0", "radius": 12, "font": "sans", "texture": "none"},
    "serenat":  {"name": "Serenat",     "note": "Akşamüstü, balkon altında bir şarkı",
                 "dark": False, "bg": "#f7e9e4", "panel": "#fcf3ef", "card": "#fffaf8", "text": "#3a2630", "muted": "#8a6a74",
                 "accent": "#c4566e", "accent2": "#e39a5c", "radius": 16, "font": "sans", "texture": "paper"},
    "pastoral": {"name": "Pastoral",    "note": "Beethoven'ın kırları",
                 "dark": True,  "bg": "#131b16", "panel": "#19241d", "card": "#213026", "text": "#e5eee7", "muted": "#9bb1a2",
                 "accent": "#86c27a", "accent2": "#d6b25e", "radius": 14, "font": "sans", "texture": "none"},
    "barkarol": {"name": "Barkarol",    "note": "Kayıkçı şarkısı, dalga sesi",
                 "dark": True,  "bg": "#0e1a22", "panel": "#13232e", "card": "#1a2e3c", "text": "#e1eef5", "muted": "#8eaabb",
                 "accent": "#5ec0d8", "accent2": "#e0a85e", "radius": 20, "font": "sans", "texture": "none"},
    "konsol":   {"name": "Konsol",      "note": "Yeşil ekran, yanıp sönen imleç",
                 "dark": True,  "bg": "#0a0d0a", "panel": "#0f140f", "card": "#141b14", "text": "#c8f5c8", "muted": "#6fa86f",
                 "accent": "#59e05c", "accent2": "#2f7a31", "radius": 2, "font": "mono", "texture": "none"},
    "kehribar": {"name": "Kehribar",    "note": "Bal rengi, eski bir salon",
                 "dark": False, "bg": "#f5ead6", "panel": "#fbf3e5", "card": "#fffaf1", "text": "#2f2416", "muted": "#7c6950",
                 "accent": "#b8612a", "accent2": "#5a7d4b", "radius": 12, "font": "sans", "texture": "paper"},
}
DEFAULT_THEME = "nocturne"

# --------------------------------------------------------------------- yardımcılar
def run(args, timeout=10, inp=None):
    """Argüman listesiyle çalıştırır, (kod, çıktı) döner. Kabuk kullanılmaz."""
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout, input=inp)
        return p.returncode, (p.stdout or "") + (p.stderr or "" if p.returncode else "")
    except FileNotFoundError:
        return 127, f"{args[0]} bulunamadı"
    except subprocess.TimeoutExpired:
        return 124, "zaman aşımı"

def spawn(args):
    """Arka planda, kabuktan bağımsız başlatır."""
    try:
        subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except FileNotFoundError:
        return False

def in_terminal(title, args):
    return spawn(TERMINAL + [title, "-e"] + args)

def load_conf():
    c = dict(DEFAULTS)
    try:
        with open(CONF) as f:
            c.update(json.load(f))
    except (OSError, ValueError):
        pass
    if c.get("theme") not in THEMES:          # eski sürümden kalan ya da silinmiş tema
        c["theme"] = DEFAULT_THEME
    if c.get("wallpaper") and not os.path.isfile(c["wallpaper"]):
        c["wallpaper"] = os.path.join(WALLPAPERS, c["theme"] + ".png")
    return c

def save_conf(c):
    os.makedirs(CONF_DIR, exist_ok=True)
    tmp = CONF + ".tmp"
    with open(tmp, "w") as f:
        json.dump(c, f, ensure_ascii=False, indent=2)
    os.replace(tmp, CONF)

# --------------------------------------------------------------------- uygulamalar
APP_DIRS = [
    "/usr/share/applications",
    "/usr/local/share/applications",
    "/var/lib/flatpak/exports/share/applications",
    os.path.join(HOME, ".local/share/flatpak/exports/share/applications"),
    os.path.join(HOME, ".local/share/applications"),
]
ICON_THEMES = ["Papirus-Dark", "Papirus", "hicolor", "Adwaita"]
ICON_ROOTS = ["/usr/share/icons", os.path.join(HOME, ".local/share/icons"),
              "/var/lib/flatpak/exports/share/icons", os.path.join(HOME, ".local/share/flatpak/exports/share/icons")]
ICON_SIZES = ["48x48", "64x64", "scalable", "32x32", "128x128", "256x256", "24x24"]
_icon_cache = {}

CATEGORIES = [  # (anahtar, Türkçe ad, freedesktop kategorileri)
    ("internet", "İnternet", {"Network", "WebBrowser", "Email", "Chat"}),
    ("ofis", "Ofis", {"Office", "WordProcessor", "Spreadsheet", "Presentation"}),
    ("grafik", "Grafik", {"Graphics", "Photography"}),
    ("medya", "Ses ve Video", {"AudioVideo", "Audio", "Video", "Music"}),
    ("gelistirme", "Geliştirme", {"Development", "IDE"}),
    ("oyun", "Oyunlar", {"Game"}),
    ("egitim", "Eğitim", {"Education", "Science"}),
    ("sistem", "Sistem", {"System", "Settings", "Utility", "TerminalEmulator", "FileManager"}),
]

def icon_path(name):
    if not name:
        return ""
    if name.startswith("/"):
        return name if os.path.exists(name) else ""
    if name in _icon_cache:
        return _icon_cache[name]
    found = ""
    for root in ICON_ROOTS:
        for theme in ICON_THEMES:
            for size in ICON_SIZES:
                for sub in ("apps", "categories", "devices", "places", "actions", "status", "mimetypes"):
                    for ext in ("svg", "png"):
                        p = f"{root}/{theme}/{size}/{sub}/{name}.{ext}"
                        if os.path.exists(p):
                            found = p; break
                    if found: break
                if found: break
            if found: break
        if found: break
    if not found:
        for ext in ("svg", "png", "xpm"):
            p = f"/usr/share/pixmaps/{name}.{ext}"
            if os.path.exists(p):
                found = p; break
    _icon_cache[name] = found
    return found

# Menüde gösterilmeyen iç araçlar ve daha anlaşılır adlar
HIDDEN = {"jgmenu.desktop", "tint2.desktop", "tint2conf.desktop", "pcmanfm-desktop-pref.desktop", "htop.desktop",
          "debian-xterm.desktop", "vim.desktop", "obconf.desktop", "openbox.desktop", "org.freedesktop.IBus.Setup.desktop",
          "display-im6.q16.desktop", "lxterminal.desktop", "nm-connection-editor.desktop", "feh.desktop",
          "install-debian.desktop", "calamares.desktop", "mpv-gpu.desktop", "xdg-desktop-portal.desktop"}
RENAME = {"pcmanfm.desktop": "Dosya Yöneticisi", "debian-uxterm.desktop": "Terminal",
          "firefox-esr.desktop": "Firefox", "org.pulseaudio.pavucontrol.desktop": "Ses Ayarları",
          "pavucontrol.desktop": "Ses Ayarları", "org.xfce.mousepad.desktop": "Metin Düzenleyici",
          "org.xfce.ristretto.desktop": "Resim Görüntüleyici", "xarchiver.desktop": "Arşiv Yöneticisi",
          "mpv.desktop": "Video Oynatıcı", "pianist-memory.desktop": "Görev Yöneticisi"}

def _parse_desktop(path):
    if os.path.basename(path) in HIDDEN:
        return None
    cp = configparser.RawConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    try:
        cp.read(path, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError, OSError):
        return None
    if not cp.has_section("Desktop Entry"):
        return None
    e = cp["Desktop Entry"]
    if e.get("Type") != "Application" or e.get("NoDisplay") == "true" or e.get("Hidden") == "true":
        return None
    only = e.get("OnlyShowIn", "")
    if only and "Pianist" not in only and "Openbox" not in only:
        return None
    if not e.get("Exec"):
        return None
    tryexec = e.get("TryExec")
    if tryexec and not (os.path.isabs(tryexec) and os.access(tryexec, os.X_OK)) and not shutil.which(tryexec):
        return None
    tr = lambda k: e.get(f"{k}[tr]") or e.get(k, "")
    cats = [c for c in e.get("Categories", "").split(";") if c]
    group = "diger"
    for key, _, fds in CATEGORIES:
        if fds & set(cats):
            group = key; break
    return {
        "id": os.path.basename(path),
        "name": RENAME.get(os.path.basename(path)) or tr("Name"),
        "comment": tr("Comment") or tr("GenericName"),
        "icon": icon_path(e.get("Icon", "")),
        "category": group,
        "keywords": (tr("Keywords") + " " + e.get("GenericName", "")).lower(),
        "terminal": e.get("Terminal") == "true",
        "wmclass": (e.get("StartupWMClass") or "").lower(),
        "exec": e.get("Exec"),
    }

def list_apps():
    apps = {}
    for d in APP_DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.desktop"))):
            a = _parse_desktop(p)
            if a:
                apps[a["id"]] = a          # sonraki dizin (kullanıcı) öncekini ezer
    out = sorted(apps.values(), key=lambda a: a["name"].lower())
    return [{k: v for k, v in a.items() if k != "exec"} for a in out]

def _find_app(app_id):
    if not re.fullmatch(r"[\w.\-+@]+\.desktop", app_id or ""):
        return None
    for d in reversed(APP_DIRS):
        p = os.path.join(d, app_id)
        if os.path.exists(p):
            return _parse_desktop(p)
    return None

def exec_args(exec_line):
    """Exec satırını argüman listesine çevirir, %f %u gibi alan kodlarını atar."""
    try:
        parts = shlex.split(exec_line)
    except ValueError:
        return []
    out = []
    for p in parts:
        if re.fullmatch(r"%[fFuUdDnNickvm]", p):
            continue
        out.append(p.replace("%%", "%"))
    return out

def launch(app_id):
    a = _find_app(app_id)
    if not a:
        return {"ok": False, "error": "uygulama bulunamadı"}
    args = exec_args(a["exec"])
    if not args:
        return {"ok": False, "error": "geçersiz Exec"}
    if a["terminal"]:
        args = TERMINAL + [a["name"], "-e"] + args
    return {"ok": spawn(args)}

# --------------------------------------------------------------------- sistem
def stats(_prev={}):
    mem = {}
    try:
        for line in open("/proc/meminfo"):
            k, v = line.split(":", 1)
            mem[k] = int(v.split()[0])
    except OSError:
        pass
    total = mem.get("MemTotal", 0); avail = mem.get("MemAvailable", 0)
    cpu = 0.0
    try:
        f = [int(x) for x in open("/proc/stat").readline().split()[1:]]
        idle, tot = f[3] + f[4], sum(f)
        if "t" in _prev and tot > _prev["t"]:
            cpu = 100.0 * (1 - (idle - _prev["i"]) / (tot - _prev["t"]))
        _prev.update(t=tot, i=idle)
    except OSError:
        pass
    bat = None
    for b in glob.glob("/sys/class/power_supply/BAT*"):
        try:
            bat = {"level": int(open(b + "/capacity").read()),
                   "charging": open(b + "/status").read().strip() in ("Charging", "Full")}
            break
        except (OSError, ValueError):
            pass
    return {"mem_total_mb": total // 1024, "mem_used_mb": (total - avail) // 1024,
            "cpu": round(cpu, 1), "battery": bat}

def power(action):
    cmds = {"poweroff": ["sudo", "-n", "/usr/sbin/poweroff"],
            "reboot": ["sudo", "-n", "/usr/sbin/reboot"],
            "logout": ["openbox", "--exit"],
            "lock": ["pianist-lock"]}
    if action not in cmds:
        return {"ok": False, "error": "bilinmeyen eylem"}
    return {"ok": spawn(cmds[action])}

# parlaklık (brightnessctl)
def brightness_get():
    code, out = run(["brightnessctl", "-m", "-c", "backlight"], timeout=3)
    parts = out.strip().split(",")
    if code or len(parts) < 5:
        return {"available": False, "value": 0}
    try:
        return {"available": True, "value": int(parts[3].rstrip("%"))}
    except ValueError:
        return {"available": False, "value": 0}

def brightness_set(value):
    v = max(5, min(100, int(value)))     # %5'in altına inmesin: ekran kararmasın
    run(["brightnessctl", "-q", "-c", "backlight", "set", f"{v}%"], timeout=3)
    return brightness_get()

def wifi_radio(on=None):
    if on is not None:
        run(["nmcli", "radio", "wifi", "on" if on else "off"], timeout=8)
    code, out = run(["nmcli", "radio", "wifi"], timeout=4)
    return {"available": code == 0, "on": out.strip() == "enabled"}

def screenshot(area=False):
    return {"ok": spawn(["pianist-screenshot"] + (["--area"] if area else []))}

# ses (PipeWire / wpctl)
def audio_get():
    code, out = run(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"], timeout=3)
    m = re.search(r"Volume:\s*([\d.]+)", out)
    if code or not m:
        return {"available": False, "volume": 0, "muted": False}
    return {"available": True, "volume": round(float(m.group(1)) * 100), "muted": "MUTED" in out}

def audio_set(volume=None, muted=None):
    if volume is not None:
        v = max(0, min(150, int(volume)))
        run(["wpctl", "set-volume", "-l", "1.5", "@DEFAULT_AUDIO_SINK@", f"{v}%"], timeout=3)
    if muted is not None:
        run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "1" if muted else "0"], timeout=3)
    return audio_get()

# ağ (NetworkManager / nmcli)
def _nm_split(line):
    return [p.replace("\\:", ":") for p in re.split(r"(?<!\\):", line)]

def net_status():
    code, out = run(["nmcli", "-t", "-f", "TYPE,STATE,CONNECTION", "device"], timeout=4)
    res = {"online": False, "type": "", "name": ""}
    for line in out.splitlines():
        t, st, con = (_nm_split(line) + ["", "", ""])[:3]
        if st == "connected" and t in ("wifi", "ethernet"):
            res = {"online": True, "type": t, "name": con}
            if t == "ethernet":
                break
    return res

def wifi_list():
    code, out = run(["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "device", "wifi", "list", "--rescan", "auto"], timeout=15)
    seen, nets = set(), []
    for line in out.splitlines():
        use, ssid, sig, sec = (_nm_split(line) + ["", "", "", ""])[:4]
        if not ssid or ssid in seen:
            continue
        seen.add(ssid)
        nets.append({"ssid": ssid, "signal": int(sig or 0), "secure": bool(sec and sec != "--"), "active": use == "*"})
    nets.sort(key=lambda n: (-n["active"], -n["signal"]))
    return {"ok": code == 0, "networks": nets, "error": "" if code == 0 else out.strip()[:200]}

def wifi_connect(ssid, password=""):
    if not ssid or len(ssid) > 64:
        return {"ok": False, "error": "geçersiz ağ adı"}
    args = ["nmcli", "device", "wifi", "connect", ssid]
    if password:
        args += ["password", password]
    code, out = run(args, timeout=40)
    return {"ok": code == 0, "message": out.strip()[:300]}

# ekran (xrandr)
def display_list():
    code, out = run(["xrandr", "--query"], timeout=5)
    outs, cur = [], None
    for line in out.splitlines():
        m = re.match(r"^(\S+) connected", line)
        if m:
            cur = {"name": m.group(1), "modes": [], "current": ""}
            outs.append(cur); continue
        if re.match(r"^\S", line):
            cur = None; continue
        m = re.match(r"^\s+(\d+x\d+)\s+(.*)$", line)
        if cur is not None and m:
            cur["modes"].append(m.group(1))
            if "*" in m.group(2):
                cur["current"] = m.group(1)
    return {"outputs": outs}

def display_set(output, mode):
    if not re.fullmatch(r"[\w\-.]+", output or "") or not re.fullmatch(r"\d+x\d+", mode or ""):
        return {"ok": False, "error": "geçersiz değer"}
    code, out = run(["xrandr", "--output", output, "--mode", mode], timeout=10)
    return {"ok": code == 0, "error": out.strip()[:200]}

# klavye
KEYBOARDS = {"tr": "Türkçe Q", "tr-f": "Türkçe F", "us": "İngilizce (ABD)", "gb": "İngilizce (Birleşik Krallık)",
             "de": "Almanca", "fr": "Fransızca"}

def keyboard_set(layout):
    if layout not in KEYBOARDS:
        return {"ok": False, "error": "bilinmeyen düzen"}
    args = ["setxkbmap", "tr", "-variant", "f"] if layout == "tr-f" else ["setxkbmap", layout]
    code, out = run(args, timeout=5)
    if code == 0:
        c = load_conf(); c["keyboard"] = layout; save_conf(c)
    return {"ok": code == 0}

# tema ve duvar kâğıdı
def wallpapers():
    items = []
    for p in sorted(glob.glob(os.path.join(WALLPAPERS, "*.png")) + glob.glob(os.path.join(WALLPAPERS, "*.jpg"))):
        if p.endswith("-thumb.png"):
            continue
        key = os.path.splitext(os.path.basename(p))[0]
        thumb = os.path.join(WALLPAPERS, key + "-thumb.png")
        items.append({"path": p, "thumb": thumb if os.path.exists(thumb) else p,
                      "name": THEMES[key]["name"] if key in THEMES else key.replace("-", " ").title()})
    return items

def apply_wallpaper(path):
    if path and os.path.isfile(path):
        spawn(["feh", "--no-fehbg", "--bg-fill", path])

def theme_set(theme=None, wallpaper=None):
    c = load_conf()
    if theme is not None:
        if theme not in THEMES:
            return {"ok": False, "error": "bilinmeyen tema"}
        c["theme"] = theme
        own = os.path.join(WALLPAPERS, f"{theme}.png")
        if wallpaper is None and os.path.exists(own):
            wallpaper = own
    if wallpaper is not None:
        if wallpaper and not os.path.isfile(wallpaper):
            return {"ok": False, "error": "dosya yok"}
        c["wallpaper"] = wallpaper
        apply_wallpaper(wallpaper)
    save_conf(c)
    return {"ok": True, "theme": c["theme"], "wallpaper": c["wallpaper"]}

# --------------------------------------------------------------------- mağaza (pie)
def store_featured():
    try:
        with open(os.path.join(DATA, "featured.json"), encoding="utf-8") as f:
            items = json.load(f)
    except (OSError, ValueError):
        return []
    for it in items:
        it["installed"] = _installed(it["source"], it["pkg"])
        it["icon"] = icon_path(it.get("icon", ""))
    return items

# Mağazadaki "sistem eylemleri": Pianist'in kendi kurulum betikleri
STORE_ACTIONS = {
    "wine":    {"setup": "pianist-windows-setup", "check": "wine"},
    "android": {"setup": "pianist-android-setup", "check": "waydroid"},
    "java":    {"setup": "pianist-java-setup",    "check": "java"},
    "ollama":  {"setup": "pianist-ollama-setup",  "check": "ollama"},
}

def _installed(src, name):
    if src == "action":
        a = STORE_ACTIONS.get(name)
        return bool(a and shutil.which(a["check"]))
    if src == "apt":
        code, out = run(["dpkg-query", "-W", "-f=${Status}", name], timeout=5)
        return "install ok installed" in out
    if src == "flatpak":
        return run(["flatpak", "info", name], timeout=5)[0] == 0
    if src == "pur":
        try:
            return any(l.split("\t", 1)[0] == name for l in open("/var/lib/pie/installed"))
        except OSError:
            return False
    return False

def store_search(q):
    q = (q or "").strip()
    if not q or len(q) > 60:
        return []
    code, out = run(["pie", "--porcelain", "-Ss", q], timeout=60)
    res = []
    for line in out.splitlines():
        f = line.split("\t")
        if len(f) >= 5:
            res.append({"source": f[0], "pkg": f[1], "version": f[2], "summary": f[3], "installed": f[4] == "1",
                        "name": f[1]})
    return res

_PKG = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+\-_]*")

def store_action(action, source, pkg):
    if source == "action":
        a = STORE_ACTIONS.get(pkg)
        if not a or action != "install":
            return {"ok": False, "error": "bilinmeyen eylem"}
        return {"ok": in_terminal(f"Kuruluyor: {pkg}", ["sudo", a["setup"]])}
    if source not in ("apt", "flatpak", "pur") or not _PKG.fullmatch(pkg or ""):
        return {"ok": False, "error": "geçersiz paket"}
    if action == "install":
        return {"ok": in_terminal(f"Kuruluyor: {pkg}", ["pie", "-S", f"{source}/{pkg}"])}
    if action == "remove":
        return {"ok": in_terminal(f"Kaldırılıyor: {pkg}", ["pie", "-R", f"{source}/{pkg}"])}
    return {"ok": False, "error": "bilinmeyen eylem"}

def store_update():
    return {"ok": in_terminal("Sistem güncelleniyor", ["pie"])}

# --------------------------------------------------------------------- yapay zekâ
PROVIDERS = {
    "ollama":     {"name": "Ollama (yerel)", "base": "http://127.0.0.1:11434", "model": "llama3.2:1b", "key": False},
    "openai":     {"name": "OpenAI", "base": "https://api.openai.com/v1", "model": "gpt-4o-mini", "key": True},
    "gemini":     {"name": "Google Gemini", "base": "https://generativelanguage.googleapis.com/v1beta/openai", "model": "gemini-2.0-flash", "key": True},
    "groq":       {"name": "Groq", "base": "https://api.groq.com/openai/v1", "model": "llama-3.3-70b-versatile", "key": True},
    "openrouter": {"name": "OpenRouter", "base": "https://openrouter.ai/api/v1", "model": "openrouter/auto", "key": True},
}

# Asistanın önerebileceği eylemler. Hiçbiri kullanıcı "Çalıştır"a basmadan yürümez.
AI_ACTIONS = {
    "bellek":     {"label": "RAM kullanımını göster",       "cmd": ["bellek", "10"],                   "terminal": False},
    "disk":       {"label": "Disk doluluğunu göster",       "cmd": ["df", "-h", "-x", "tmpfs", "-x", "devtmpfs"], "terminal": False},
    "sistem":     {"label": "Sistem bilgisini göster",      "cmd": ["fastfetch", "--pipe", "--logo", "none"], "terminal": False},
    "ag":         {"label": "Ağ durumunu göster",           "cmd": ["nmcli", "general", "status"],     "terminal": False},
    "guncelle":   {"label": "Sistemi güncelle",             "cmd": ["pie"],                            "terminal": True},
    "temizle":    {"label": "Önbelleği temizle",            "cmd": ["pie", "-Sc"],                     "terminal": True},
    "magaza":     {"label": "Uygulama mağazasını aç",       "cmd": None,                               "terminal": False},
    "ayarlar":    {"label": "Ayarları aç",                  "cmd": None,                               "terminal": False},
}

SYSTEM_PROMPT = """Sen Pianist işletim sisteminin yardımcısısın. Pianist, Debian 13 tabanlı hafif bir Linux masaüstüdür.
Türkçe, kısa ve samimi cevap ver; kullanıcıya "sen" diye hitap et. Kullanıcı Linux'a yeni olabilir: terimleri
açıkla ama ders verir gibi konuşma. Bilmediğin bir şeyi uydurma, emin değilsen söyle.
Paket kurmak için 'pie' kullanılır (yay benzeri): 'pie -S paket' kurar, 'pie -Ss kelime' arar, 'pie' her şeyi günceller.
Bir işlem yapmayı önermek istersen cevabının sonuna ayrı satırda [[eylem:AD]] yaz. Kullanabileceğin eylemler:
{actions}
Bu listenin dışında komut uydurma. Eylemi kullanıcı onaylamadan hiçbir şey çalışmaz."""

def ai_conf_get(public=True):
    c = {"provider": "ollama", "keys": {}, "models": {}}
    try:
        with open(AI_CONF) as f:
            c.update(json.load(f))
    except (OSError, ValueError):
        pass
    if public:   # anahtarlar arayüze geri gönderilmez, sadece var/yok bilgisi
        return {"provider": c["provider"],
                "providers": {k: {"name": v["name"], "needs_key": v["key"], "has_key": bool(c["keys"].get(k)),
                                  "model": c["models"].get(k) or v["model"]} for k, v in PROVIDERS.items()},
                "actions": {k: v["label"] for k, v in AI_ACTIONS.items()}}
    return c

def ai_conf_set(provider=None, key=None, model=None):
    c = ai_conf_get(public=False)
    if provider is not None:
        if provider not in PROVIDERS:
            return {"ok": False, "error": "bilinmeyen sağlayıcı"}
        c["provider"] = provider
    p = c["provider"]
    if key is not None:
        c["keys"][p] = key.strip()
    if model is not None and re.fullmatch(r"[\w.\-:/@]{1,80}", model.strip()):
        c["models"][p] = model.strip()
    os.makedirs(CONF_DIR, exist_ok=True)
    fd = os.open(AI_CONF + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(c, f)
    os.replace(AI_CONF + ".tmp", AI_CONF)
    os.chmod(AI_CONF, 0o600)
    return {"ok": True, **ai_conf_get()}

def _http_json(url, body, headers, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def ai_chat(messages):
    c = ai_conf_get(public=False)
    p = c["provider"]; info = PROVIDERS[p]
    model = c["models"].get(p) or info["model"]
    clean = [{"role": m["role"], "content": str(m["content"])[:8000]}
             for m in messages[-20:] if m.get("role") in ("user", "assistant")]
    actions = "\n".join(f"- {k}: {v['label']}" for k, v in AI_ACTIONS.items())
    msgs = [{"role": "system", "content": SYSTEM_PROMPT.format(actions=actions)}] + clean
    try:
        if p == "ollama":
            r = _http_json(info["base"] + "/api/chat", {"model": model, "messages": msgs, "stream": False}, {})
            text = r.get("message", {}).get("content", "")
        else:
            key = c["keys"].get(p)
            if not key:
                return {"ok": False, "error": f"{info['name']} için API anahtarı girilmemiş (Ayarlar düğmesi)."}
            r = _http_json(info["base"] + "/chat/completions", {"model": model, "messages": msgs},
                           {"Authorization": f"Bearer {key}"})
            text = r["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="ignore")[:300]
        return {"ok": False, "error": f"{info['name']} hata verdi ({e.code}): {detail}"}
    except (urllib.error.URLError, OSError) as e:
        hint = " Ollama kurulu ve çalışıyor mu? (pie -S ollama ya da ollama.com)" if p == "ollama" else ""
        return {"ok": False, "error": f"{info['name']} hizmetine ulaşılamadı: {getattr(e, 'reason', e)}.{hint}"}
    except (KeyError, IndexError, ValueError):
        return {"ok": False, "error": "Beklenmeyen bir cevap geldi."}
    acts = [a for a in re.findall(r"\[\[eylem:(\w+)\]\]", text) if a in AI_ACTIONS]
    text = re.sub(r"\s*\[\[eylem:\w+\]\]", "", text).strip()
    return {"ok": True, "text": text, "actions": [{"id": a, "label": AI_ACTIONS[a]["label"]} for a in dict.fromkeys(acts)]}

def ai_run(action):
    a = AI_ACTIONS.get(action)
    if not a:
        return {"ok": False, "error": "izin verilmeyen eylem"}
    if a["cmd"] is None:
        return {"ok": True, "open": action}
    if a["terminal"]:
        return {"ok": in_terminal(a["label"], a["cmd"]), "output": "Terminal penceresinde çalışıyor."}
    code, out = run(a["cmd"], timeout=20)
    return {"ok": code == 0, "output": re.sub(r"\x1b\[[0-9;]*m", "", out)[:4000]}

# --------------------------------------------------------------------- komut tablosu
def _user():
    import pwd
    try:
        pw = pwd.getpwuid(os.getuid())
        name = (pw.pw_gecos.split(",")[0] or pw.pw_name).strip()
        if "live user" in name.lower():     # canlı oturumdaki hazır kullanıcı
            name = pw.pw_name
        return name[:1].upper() + name[1:]
    except KeyError:
        return os.environ.get("USER", "Pianist")

def _conf_public():
    c = load_conf()
    return {**c, "themes": THEMES, "keyboards": KEYBOARDS, "user": _user(), "version": VERSION, "live": is_live()}

def _pins_set(pins):
    c = load_conf()
    c["pins"] = [p for p in pins if isinstance(p, str) and p.endswith(".desktop")][:16]
    save_conf(c)
    return {"ok": True, "pins": c["pins"]}

# Arayüzün çağırabileceği komutların TAMAMI. Burada olmayan hiçbir şey çalışmaz.
# (fonksiyon, yavaş mı? -> yavaşsa ayrı iş parçacığında çalışır)
COMMANDS = {
    "conf.get":        (lambda: _conf_public(), False),
    "pins.set":        (lambda pins: _pins_set(pins), False),
    "apps.list":       (lambda: list_apps(), False),
    "apps.launch":     (lambda id: launch(id), False),
    "sys.stats":       (lambda: stats(), False),
    "sys.power":       (lambda action: power(action), False),
    "audio.get":       (lambda: audio_get(), False),
    "brightness.get":  (lambda: brightness_get(), False),
    "brightness.set":  (lambda value: brightness_set(value), False),
    "wifi.radio":      (lambda on=None: wifi_radio(on), True),
    "sys.screenshot":  (lambda area=False: screenshot(bool(area)), False),
    "sys.install":     (lambda: {"ok": spawn(["pianist-install"])}, False),
    "audio.set":       (lambda volume=None, muted=None: audio_set(volume, muted), False),
    "net.status":      (lambda: net_status(), False),
    "wifi.list":       (lambda: wifi_list(), True),
    "wifi.connect":    (lambda ssid, password="": wifi_connect(ssid, password), True),
    "display.list":    (lambda: display_list(), False),
    "display.set":     (lambda output, mode: display_set(output, mode), False),
    "keyboard.set":    (lambda layout: keyboard_set(layout), False),
    "theme.set":       (lambda theme=None, wallpaper=None: theme_set(theme, wallpaper), False),
    "wallpapers.list": (lambda: wallpapers(), False),
    "store.featured":  (lambda: store_featured(), True),
    "store.search":    (lambda q: store_search(q), True),
    "store.action":    (lambda action, source, pkg: store_action(action, source, pkg), False),
    "store.update":    (lambda: store_update(), False),
    "ai.conf":         (lambda: ai_conf_get(), False),
    "ai.conf.set":     (lambda provider=None, key=None, model=None: ai_conf_set(provider, key, model), False),
    "ai.chat":         (lambda messages: ai_chat(messages), True),
    "ai.run":          (lambda action: ai_run(action), True),
}

def call(cmd, args):
    """Arayüzden gelen tek bir çağrıyı işler. Hata olursa {"error": ...} döner."""
    if cmd not in COMMANDS:
        return {"error": f"izin verilmeyen komut: {cmd}"}
    fn, _ = COMMANDS[cmd]
    if not isinstance(args, dict):
        args = {}
    try:
        return fn(**args)
    except TypeError as e:
        return {"error": f"hatalı argüman: {e}"}
    except Exception as e:  # arayüz asla çökmesin
        return {"error": f"{type(e).__name__}: {e}"}

def is_slow(cmd):
    return COMMANDS.get(cmd, (None, False))[1]
