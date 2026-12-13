#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 sysEthan1 — https://github.com/sysEthan1/pianist
# Pianist Desktop'ı .deb paketi yapar. Kurulu sistemler bu paketi "pie" ile günceller.
# Kullanım: desktop/package-deb.sh <çıktı_klasörü>
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${1:-$HERE/..}"
VER="$(cat "$HERE/../VERSION")"
T="$(mktemp -d)"
R="$T/pkg"
L="$R/usr/lib/pianist-desktop"
mkdir -p "$L" "$R/usr/bin" "$R/usr/share/applications" "$R/DEBIAN"
cp -a "$HERE/pianist-desktop" "$HERE/pianist-session" "$HERE/backend.py" "$HERE/ui" "$HERE/data" "$L/"
printf '%s\n' "$VER" > "$L/VERSION"
chmod 755 "$L/pianist-desktop" "$L/pianist-session"
ln -s /usr/lib/pianist-desktop/pianist-desktop "$R/usr/bin/pianist-desktop"
ln -s /usr/lib/pianist-desktop/pianist-session "$R/usr/bin/pianist-session"
cp "$HERE"/applications/*.desktop "$R/usr/share/applications/"
find "$R" -name '__pycache__' -prune -exec rm -rf {} +
SIZE=$(du -sk "$R" | cut -f1)
cat > "$R/DEBIAN/control" <<CTL
Package: pianist-desktop
Version: $VER
Architecture: all
Maintainer: sysEthan1 <sysEthan1@users.noreply.github.com>
Installed-Size: $SIZE
Depends: python3, python3-gi, gir1.2-gtk-3.0, gir1.2-webkit2-4.1, gir1.2-wnck-3.0, x11-utils, feh, xterm
Recommends: tint2, network-manager, wireplumber, brightnessctl, maim, i3lock, libnotify-bin
Section: x11
Priority: optional
Homepage: https://github.com/sysEthan1/pianist
Description: Pianist masaüstü arayüzü
 Pianist'in görev çubuğu, başlat menüsü, hızlı ayarlar, bildirimler,
 Uygulama Mağazası, Ayarlar ve Pianist Asistan. WebKitGTK ile çizilir.
 Pianist — sysEthan1 tarafından geliştirildi.
CTL
mkdir -p "$OUT"
dpkg-deb --root-owner-group --build "$R" "$OUT/pianist-desktop_${VER}_all.deb" >/dev/null
rm -rf "$T"
echo "$OUT/pianist-desktop_${VER}_all.deb"
