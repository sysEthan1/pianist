# Pianist

Çok az kaynak tüketen, Linux tabanlı bir masaüstü işletim sistemi. Windows, Android ve Linux uygulamalarını açabilir.

| | |
|---|---|
| Kernel | Linux 6.12 tabanlı **Pianist kernel** (`-pianist`). İsteğe bağlı; derlenmezse Debian kernel'i kullanılır |
| Taban | Debian 13 "trixie" |
| Masaüstü | Openbox + tint2 + uxterm. Ekran yöneticisi ve masaüstü simgeleri yok, arka planda sadece panel çalışır |
| Boştaki RAM | ~150–250 MB (GNOME'da ~1 GB) |
| Bellek | zram (zstd): RAM'in yarısı sıkıştırılmış takas alanı |
| En az donanım | 64-bit işlemci, 1 GB RAM (2 GB önerilir), 8 GB disk |

## pie — paket yardımcısı

Arch'taki `yay` gibi çalışır, ama Debian için yazıldı. Üç kaynağı tek komutta birleştirir:

- **apt:** Debian deposu, ~60.000 paket
- **flatpak:** Flathub'daki masaüstü uygulamaları
- **pur:** Pianist Kullanıcı Deposu. Debian'da olmayan uygulamaların tarifleri burada durur, AUR'un karşılığıdır.

| Komut | Ne yapar |
|---|---|
| `pie` | Her şeyi günceller (apt + pur + flatpak) |
| `pie gimp` | Arar, numaralı listeden seçtiğin paketleri kurar |
| `pie -S firefox-esr vscodium` | Kurar. Önce apt'e, sonra pur'a, sonra Flathub'a bakar |
| `pie -S flatpak/org.gimp.GIMP` | Kaynağı kendin belirtebilirsin |
| `pie -Ss kelime` | Sadece arar |
| `pie -R paket` | Hangi kaynaktan kurulduysa oradan kaldırır |
| `pie -Q` / `pie -Qa` | Kurulu paketleri listeler |
| `pie -Sc` | Önbelleği ve gereksiz paketleri temizler |
| `pie -G paket` | pur tarifini gösterir |
| `--noconfirm` | Soru sormadan yapar |

pur'dan kurmadan önce tarif ekranda gösterilir ve onay istenir, yay'deki PKGBUILD kontrolü gibi. Yeni tarif yazmak için örnek dosya: `/usr/share/pie/pur/ornek.pie.txt`

## Logo ve fastfetch

Logo, kuyruklu piyanoda çalan bir piyanistin sade piksel çizimi. Pianist Mini'de aynı piyanist dik piyanoda çalıyor. Terminal her açıldığında `fastfetch` bu logoyu sistem bilgileriyle birlikte gösterir. Logo masaüstü duvar kâğıdında da var.

- Logo dosyaları: `/usr/share/pianist/`
- fastfetch ayarı: `/etc/xdg/fastfetch/config.jsonc`
- Linux konsolunda (TTY) aynı logonun düz metin hali gösterilir: `/etc/xdg/fastfetch/tty.jsonc`
- Logoyu değiştirmek için `logo/draw_logo.py` dosyasını düzenleyip yeniden çalıştırmak yeterli.

## Kısayollar

| Tuş | Ne yapar |
|---|---|
| `Super` (Windows tuşu) | Uygulama menüsü |
| `Ctrl+Alt+T` | Terminal |
| `Super+E` | Dosya yöneticisi |
| Ses tuşları | Sesi aç, kıs, kapat |

Terminalde `bellek` komutu RAM'i en çok hangi programların kullandığını gösterir.

## Ne açar?

Bir dosyaya çift tıklayın, `pianist-run` türüne bakar ve doğru katmanla açar:

| Dosya | Nasıl açılır |
|---|---|
| `.exe` `.msi` `.bat` `.lnk` | Wine (Windows), ilk kullanımda kendini kurar |
| `.apk` | Waydroid (Android), ilk kullanımda kendini kurar |
| `.AppImage` | Doğrudan |
| `.flatpakref` `.flatpak` | Flatpak (Flathub hazır) |
| `.deb` | apt |
| `.jar` | Java, ilk kullanımda kendini kurar |

Bunlara ek olarak Debian deposundaki ~60.000 paket kullanılabilir.

## İndirme

Hazır ISO, [Releases](../../releases) sayfasında. Son derlemeler ise [Actions](../../actions) sekmesinde, çalıştırmanın altındaki **Artifacts** kısmında.

## Derleme

ISO, GitHub Actions ile otomatik derlenir: `main` dalına her gönderimde ya da Actions → **Pianist ISO** → **Run workflow** ile. `v0.1` gibi bir etiket gönderildiğinde ISO Releases sayfasında yayınlanır.

Kendi bilgisayarında derlemek istersen:

Debian 12/13 ya da Ubuntu çalıştıran bir makinede, internet bağlantısıyla:

```bash
# 1) (İsteğe bağlı) Pianist kernel'ini derle: ~30-90 dk
./kernel/build-pianist-kernel.sh
#    Sadece kendi bilgisayarın için çok daha küçük bir kernel:
#    LOCALMOD=1 ./kernel/build-pianist-kernel.sh

# 2) ISO'yu üret: ~20-40 dk
sudo ./build.sh
```

Çıktı `pianist-amd64.iso` olur. USB'ye yazmak için:

```bash
sudo dd if=pianist-amd64.iso of=/dev/sdX bs=4M status=progress
```

Windows'ta Rufus ya da balenaEtcher de kullanılabilir. ISO'yu önce sanal makinede (VirtualBox/QEMU) denemeniz önerilir:

```bash
qemu-system-x86_64 -m 2G -enable-kvm -cdrom pianist-amd64.iso
```

Canlı oturumda kullanıcı adı `pianist`, şifre `live`. Açılış menüsündeki "Install" seçeneği sistemi diske kurar.

## Bilinmesi gerekenler

- **Windows uygulamaları:** Çoğu çalışır, ama hepsi değil. Kopya korumalı oyunlar, bazı kurumsal yazılımlar ve sürücü isteyen programlar (ör. bazı VPN'ler) Wine'da çalışmaz. Uyumluluğu https://appdb.winehq.org adresinden kontrol edebilirsiniz.
- **Android:** Waydroid sadece Intel/AMD grafikte sorunsuz çalışır. NVIDIA kartlarda yazılımsal çizime düşer ve yavaşlar. Google Play hizmetleri varsayılan olarak yoktur.
- **Ağ:** Wi-Fi'ye paneldeki **Ağ** düğmesiyle bağlanılır (nmtui). Arka planda ağ simgesi çalışmaz, böylece RAM'den tasarruf edilir.
- **Diske kurulumdan sonra:** Masaüstü tty1'de oturum açınca kendiliğinden başlar.

## Dosyalar

```
.github/workflows/iso.yml        Otomatik ISO derlemesi
build.sh                         ISO derleyici (live-build)
kernel/build-pianist-kernel.sh   Pianist kernel derleyici
config/package-lists/            Kurulacak paketler
config/hooks/live/               Wine, Flathub, markalama, servis kısma
config/includes.chroot/          Masaüstü ayarları, pie, pianist-run, zram, sysctl
pianist-mini/                    Pi Zero 2 W sürümünün markalama dosyaları
logo/                            Logoları çizen betik ve görseller
```

Uygulama tarifleri ayrı bir depoda: [sysEthan1/pur](https://github.com/sysEthan1/pur)

## Lisans

**Pianist — sysEthan1 tarafından geliştirildi.** https://github.com/sysEthan1/pianist

- **Kod:** [GPL-3.0-or-later](LICENSE), [NOTICE](NOTICE) dosyasındaki ek şartlarla:
  - Kodu kullanan, değiştiren ya da dağıtan herkes yukarıdaki atfı korumak zorundadır.
  - Kaynak dosyalardaki telif hakkı satırları silinemez.
- **Ad ve logo:** "Pianist", "Pianist Mini" adları ve logolar sysEthan1'e aittir, tüm hakları saklıdır ([logo/LICENSE](logo/LICENSE)). Değiştirilmiş sürümler başka bir adla ve logoyla dağıtılmalıdır. Resmi sürümleri olduğu gibi paylaşmak serbesttir.
- **ISO'daki Debian paketleri:** her biri kendi lisansıyla gelir. Ayrıntılar sistemde `/usr/share/doc/<paket>/copyright` dosyalarında.
- **pur tarifleri:** ayrı depoda, 0BSD lisanslı.

Telif hakkı (C) 2026 sysEthan1
