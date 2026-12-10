#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 sysEthan1 — https://github.com/sysEthan1/pianist
# Pianist ISO derleyici — Debian 13 (trixie) tabanlı, hafif masaüstü
# Kullanım:  sudo ./build.sh
# Gereken:   Debian/Ubuntu bir makine, internet, ~10 GB boş alan
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
    echo "Lütfen root olarak çalıştırın: sudo ./build.sh" >&2
    exit 1
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$HERE/work"

command -v lb >/dev/null || { apt-get update; apt-get install -y live-build; }

rm -rf "$WORK"
mkdir -p "$WORK"
cd "$WORK"

# Pianist kernel derlendiyse onu kullan, yoksa Debian kernel'ini kullan
LINUX_ARGS=(--linux-packages "linux-image" --linux-flavours "amd64")
if ls "$HERE"/kernel/out/linux-image-*pianist*.deb >/dev/null 2>&1; then
    echo ">> Pianist kernel bulundu, ISO'ya ekleniyor"
    LINUX_ARGS=(--linux-packages none)
fi

lb config \
    --distribution trixie \
    --architectures amd64 \
    --archive-areas "main contrib non-free non-free-firmware" \
    --apt-recommends false \
    --debian-installer live \
    --debian-installer-gui false \
    --memtest none \
    --firmware-chroot false \
    --firmware-binary false \
    --apt-indices false \
    --cache false \
    --iso-application "Pianist" \
    --iso-volume "Pianist" \
    --image-name "pianist" \
    --bootappend-live "boot=live components quiet hostname=pianist username=pianist locales=tr_TR.UTF-8 keyboard-layouts=tr timezone=Europe/Istanbul zswap.enabled=0" \
    "${LINUX_ARGS[@]}"

cp -a "$HERE"/config/. "$WORK"/config/

# Pianist Desktop -> /usr/lib/pianist-desktop (testler hariç)
D=config/includes.chroot/usr/lib/pianist-desktop
mkdir -p "$D" config/includes.chroot/usr/bin
cp -a "$HERE"/desktop/pianist-desktop "$HERE"/desktop/backend.py "$HERE"/desktop/ui "$HERE"/desktop/data "$D"/
chmod 755 "$D"/pianist-desktop
ln -sf /usr/lib/pianist-desktop/pianist-desktop config/includes.chroot/usr/bin/pianist-desktop

# Açılış menüsünde Debian logosu yerine Pianist logosu
for bl in isolinux grub-pc; do
    if [ -d "/usr/share/live/build/bootloaders/$bl" ]; then
        mkdir -p config/bootloaders
        cp -a "/usr/share/live/build/bootloaders/$bl" config/bootloaders/
        rm -f "config/bootloaders/$bl/splash.svg.in"
        cp "$HERE/branding/splash.png" "config/bootloaders/$bl/splash.png"
    fi
done

if [ "${LINUX_ARGS[1]}" = "none" ]; then
    mkdir -p config/packages.chroot
    cp "$HERE"/kernel/out/linux-image-*pianist*.deb config/packages.chroot/
fi

chmod +x config/hooks/live/*.hook.chroot config/includes.chroot/usr/local/bin/*

lb build 2>&1 | tee "$HERE/build.log"

ISO="$(ls "$WORK"/pianist*.iso | head -n1)"
mv "$ISO" "$HERE/pianist-amd64.iso"
echo
echo ">> Hazır: $HERE/pianist-amd64.iso"
