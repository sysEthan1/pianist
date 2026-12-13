# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 sysEthan1 — Arayüz önizlemesi: sahte arka uçla Chrome'da ekran görüntüsü alır.
# Kullanım: python3 desktop/tests/preview.py <çıktı_klasörü> [tema]
import os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(HERE, "..", "ui")
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/preview"
THEME = sys.argv[2] if len(sys.argv) > 2 else "nocturne"
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, ".."))
import backend  # noqa: E402
import json  # noqa: E402
WP = os.path.abspath(os.path.join(HERE, "..", "..", "config/includes.chroot/usr/share/pianist/wallpapers"))
walls = [{"path": f"{WP}/{k}.png", "thumb": f"{WP}/{k}-thumb.png", "name": t["name"]} for k, t in backend.THEMES.items()]
MOCK = (f"window.MOCK_THEMES={json.dumps(backend.THEMES)};window.MOCK_WALLS={json.dumps(walls)};"
        + open(os.path.join(HERE, "mock.js")).read())
FAILED = []

def shot(page_name, w, h, name, before=None):
    with sync_playwright() as p:
        chrome = next((c for c in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser") if os.path.exists(c)), None)
        b = p.chromium.launch(executable_path=chrome, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": w, "height": h})
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
        pg.add_init_script(f"window.MOCK_THEME={THEME!r};" + MOCK)
        pg.goto("file://" + os.path.abspath(os.path.join(UI, page_name)))
        pg.wait_for_timeout(500)
        if before:
            before(pg)
            pg.wait_for_timeout(400)
        path = os.path.join(OUT, name + ".png")
        pg.screenshot(path=path)
        b.close()
        real = [e for e in errors if "Failed to load resource" not in e]
        print(name, "HATA:" if real else "ok", real[:3])
        if real:
            FAILED.append(name)

if __name__ == "__main__":
    shot("panel.html", 1280, 48, "panel")
    shot("menu.html", 640, 560, "menu")
    shot("menu.html", 640, 560, "menu-ara", lambda pg: pg.fill("#q", "te"))
    shot("quick.html", 380, 600, "quick")
    shot("toasts.html", 380, 260, "toasts")
    shot("store.html", 1040, 700, "store")
    shot("settings.html", 960, 660, "settings")
    for sec in ("ag", "ses", "ekran", "klavye", "sistem"):
        shot("settings.html", 960, 660, "settings-" + sec, lambda pg, sec=sec: pg.click(f"[data-sec={sec}]"))
    shot("assistant.html", 720, 680, "assistant")
    for p in sys.argv[3:]:
        name, w, h = p.split(":")
        shot(name + ".html", int(w), int(h), name)
    if FAILED:
        print("Hatalı sayfalar:", ", ".join(FAILED)); sys.exit(1)
