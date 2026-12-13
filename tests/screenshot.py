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
       "-drive", "file=/tmp/disk.qcow2,if=virtio,format=qcow2",   # kurulum sihirbazı için boş disk
       "-vga", "none", "-device", "VGA,edid=on,xres=1280,yres=800",
       "-display", "none", "-monitor", f"unix:{MON},server,nowait"]
if kvm:
    cmd[1:1] = ["-enable-kvm", "-cpu", "host"]
print("KVM:", kvm, flush=True)
subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "/tmp/disk.qcow2", "20G"], check=True)
q = subprocess.Popen(cmd)

def mon(c):
    s = socket.socket(socket.AF_UNIX); s.connect(MON)
    s.sendall((c + "\n").encode()); time.sleep(0.5); s.close()

def shot(name):
    mon(f"screendump /tmp/{name}.ppm"); time.sleep(2)
    Image.open(f"/tmp/{name}.ppm").save(os.path.join(out, name + ".png"))
    print("görüntü:", name, flush=True)

# Türkçe Q klavyede bazı tuşlar ABD düzeninden farklı yerde
TR = {"i": "apostrophe", ".": "slash", "/": "shift-7", "-": "equal", " ": "spc"}
def yaz(text):
    for ch in text:
        k = TR.get(ch) or (("shift-" + ch.lower()) if ch.isupper() else ch)
        mon("sendkey " + k); time.sleep(0.08)

def ara_ac(kelime, ad):                  # Windows tuşu -> menüde ara -> Enter
    mon("sendkey meta_l"); time.sleep(3 * wait)
    yaz(kelime); time.sleep(1 * wait)
    mon("sendkey ret"); time.sleep(8 * wait)
    shot(ad)

time.sleep(5)
shot("0-acilis-menusu")
mon("sendkey ret")                       # varsayılan "Live" seçeneği
time.sleep(120 * wait)
shot("1-masaustu")
mon("sendkey meta_l")                    # başlat menüsü
time.sleep(4 * wait)
shot("2-menu")
mon("sendkey esc"); time.sleep(1)
ara_ac("magaza", "3-magaza")
ara_ac("ayar", "4-ayarlar")
ara_ac("asistan", "5-asistan")
mon("sendkey meta_l-a")                  # hızlı ayarlar (Super+A)
time.sleep(4 * wait)
shot("6-hizli-ayarlar")
mon("sendkey esc"); time.sleep(1)
mon("sendkey ctrl-alt-t")                # terminal
time.sleep(10 * wait)
shot("7-terminal")
yaz("notify-send Pianist Merhaba"); mon("sendkey ret")   # masaüstündeki terminalden bildirim
time.sleep(3 * wait)
shot("7b-bildirim-terminalden")
mon("sendkey ctrl-alt-f2")               # 2. konsol: her şey açıkken RAM
time.sleep(20 * wait)
yaz("bellek"); mon("sendkey ret"); time.sleep(5 * wait)
shot("8-bellek")
yaz("notify-send -u critical Pianist Konsoldan"); mon("sendkey ret"); time.sleep(2)
shot("8b-konsol-bildirim")
mon("sendkey ctrl-alt-f1"); time.sleep(4 * wait)
shot("9-bildirim")
ara_ac("kur", "10-kurulum-ara")          # menüde "kur" -> Pianist'i Kur
time.sleep(20 * wait)
shot("11-kurulum-sihirbazi")
mon("sendkey ctrl-alt-f2"); time.sleep(3 * wait)
yaz("clear"); mon("sendkey ret")
yaz("tail -n 30 .cache/pianist-desktop.log"); mon("sendkey ret"); time.sleep(2)
shot("12-masaustu-gunlugu")
q.terminate()
