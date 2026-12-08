#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 sysEthan1 — https://github.com/sysEthan1/pianist
# Pianist kernel'ini derler: Linux tabanlı, "-pianist" adlı, hafifletilmiş, Android (binder) destekli.
# Kullanım:  ./build-pianist-kernel.sh            -> her donanımda çalışan genel kernel
#            LOCALMOD=1 ./build-pianist-kernel.sh -> sadece BU makinenin donanımı (çok daha küçük)
# Çıktı:     kernel/out/linux-image-*-pianist*.deb  (build.sh bunu otomatik kullanır)
set -euo pipefail

VER="${KVER:-6.12.10}"
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/src"
mkdir -p "$SRC" "$HERE/out"

sudo apt-get install -y build-essential bc bison flex libssl-dev libelf-dev \
    libncurses-dev dwarves rsync cpio xz-utils wget debhelper

cd "$SRC"
[ -d "linux-$VER" ] || {
    wget -c "https://cdn.kernel.org/pub/linux/kernel/v${VER%%.*}.x/linux-$VER.tar.xz"
    tar xf "linux-$VER.tar.xz"
}
cd "linux-$VER"

# Debian'ın denenmiş ayarlarından başla
cp "/boot/config-$(uname -r)" .config
[ "${LOCALMOD:-0}" = "1" ] && yes "" | make localmodconfig

S=scripts/config
$S --set-str LOCALVERSION "-pianist"
$S --disable LOCALVERSION_AUTO
# Hata ayıklama sembolleri kapalı -> çok daha küçük kernel
$S --disable DEBUG_INFO --disable DEBUG_INFO_DWARF5 --disable DEBUG_INFO_DWARF4 \
   --disable DEBUG_INFO_DWARF_TOOLCHAIN_DEFAULT --enable DEBUG_INFO_NONE
$S --disable SYSTEM_TRUSTED_KEYS --set-str SYSTEM_TRUSTED_KEYS "" \
   --disable SYSTEM_REVOCATION_KEYS --set-str SYSTEM_REVOCATION_KEYS ""
# Masaüstü için hızlı tepki
$S --enable PREEMPT --disable PREEMPT_VOLUNTARY --enable HZ_1000 --disable HZ_250
# Android uygulamaları (Waydroid) için
$S --enable ANDROID_BINDER_IPC --enable ANDROID_BINDERFS --set-str ANDROID_BINDER_DEVICES ""
# Düşük bellek
$S --enable ZRAM --enable ZSTD_COMPRESS --enable CRYPTO_ZSTD

make olddefconfig
make -j"$(nproc)" bindeb-pkg

mv ../linux-image-*pianist*.deb "$HERE/out/"
rm -f ../linux-*.deb ../linux-*.buildinfo ../linux-*.changes
echo ">> Pianist kernel hazır: $(ls "$HERE"/out/*.deb)"
