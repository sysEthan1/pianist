# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 sysEthan1 — https://github.com/sysEthan1/pianist
"""ISO'yu QEMU'da açar, masaüstünün ve 2. konsoldaki fastfetch'in ekran görüntüsünü alır.
Kullanım: python3 tests/screenshot.py pianist-amd64.iso <çıktı_klasörü>
"""
import os, socket, subprocess, sys, time
from PIL import Image

iso, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
kvm = os.access("/dev/kvm", os.W_OK)
wait = 1.0 if kvm else 3.0          # KVM yoksa her şey ~3 kat yavaş
MON = "/tmp/qemu-mon"

cmd = ["qemu-system-x86_64", "-m", "2048", "-smp", "2",
       "-cdrom", iso, "-boot", "d",
       "-vga", "none", "-device", "VGA,edid=on,xres=1280,yres=800",
       "-display", "none", "-monitor", f"unix:{MON},server,nowait"]
if kvm:
    cmd[1:1] = ["-enable-kvm", "-cpu", "host"]
print("KVM:", kvm, flush=True)
q = subprocess.Popen(cmd)

def mon(c):
    s = socket.socket(socket.AF_UNIX); s.connect(MON)
    s.sendall((c + "\n").encode()); time.sleep(0.5); s.close()

def shot(name):
    mon(f"screendump /tmp/{name}.ppm"); time.sleep(2)
    Image.open(f"/tmp/{name}.ppm").save(os.path.join(out, name + ".png"))
    print("görüntü:", name, flush=True)

time.sleep(5)
shot("0-acilis-menusu")
mon("sendkey ret")                     # açılış menüsünde varsayılan "Live" seçeneği
time.sleep(120 * wait)
shot("1-masaustu")
mon("sendkey ctrl-alt-t")              # terminal (fastfetch, renkli logo)
time.sleep(12 * wait)
shot("2-terminal")
mon("sendkey ctrl-alt-f2")             # 2. konsol: otomatik giriş + sade logo
time.sleep(20 * wait)
shot("3-konsol")
for k in "bellek":                     # RAM ölçümü (bu harfler TR klavyede de aynı)
    mon(f"sendkey {k}")
mon("sendkey ret")
time.sleep(5 * wait)
shot("4-bellek")
q.terminate()
