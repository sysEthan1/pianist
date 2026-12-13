// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Önizleme için sahte arka uç (yalnızca testlerde yüklenir)
(function () {
  const H = "/usr/share/icons/Humanity/apps/48/";
  const ic = n => H + n + ".svg";
  const apps = [
    ["firefox-esr.desktop", "Firefox ESR", "İnternette gezinin", "browser", "internet"],
    ["pcmanfm.desktop", "Dosya Yöneticisi", "Dosyalarınıza göz atın", "system-file-manager", "sistem"],
    ["debian-uxterm.desktop", "Terminal", "Komut satırı", "utilities-terminal", "sistem"],
    ["vlc.desktop", "VLC Medya Oynatıcı", "Video ve müzik", "totem", "medya"],
    ["libreoffice-writer.desktop", "LibreOffice Writer", "Kelime işlemci", "accessories-text-editor", "ofis"],
    ["gimp.desktop", "GIMP", "Görüntü düzenleyici", "gimp", "grafik"],
    ["org.gnome.Calculator.desktop", "Hesap Makinesi", "Hesaplama yapın", "accessories-calculator", "sistem"],
    ["htop.desktop", "Görev Yöneticisi", "İşlemleri izleyin", "utilities-system-monitor", "sistem"],
    ["thunderbird.desktop", "Thunderbird", "E-posta", "evolution", "internet"],
    ["codium.desktop", "VSCodium", "Kod düzenleyici", "accessories-text-editor", "gelistirme"],
    ["pianist-network.desktop", "Ağ / Wi-Fi", "Kablosuz ağa bağlan", "network-wireless", "sistem"],
    ["audacity.desktop", "Audacity", "Ses kaydı ve düzenleme", "audio-player", "medya"],
    ["steam.desktop", "Steam", "Oyun mağazası", "applications-games", "oyun"],
    ["geogebra.desktop", "GeoGebra", "Matematik", "accessories-calculator", "egitim"],
  ].map(([id, name, comment, icon, category]) => ({ id, name, comment, icon: ic(icon), category, keywords: "", wmclass: "" }));
  const themes = {
    gece: { name: "Gece", dark: true, bg: "#1b1a24", panel: "#24222f", card: "#2e2b3b", text: "#ece9f2", muted: "#a29db3", accent: "#c79a4b", accent2: "#7d5aa6" },
    fildisi: { name: "Fildişi", dark: false, bg: "#f4f1ea", panel: "#fbf9f4", card: "#ffffff", text: "#26232e", muted: "#6f6a78", accent: "#7d5aa6", accent2: "#c79a4b" },
    grafit: { name: "Grafit", dark: true, bg: "#17191c", panel: "#202327", card: "#2a2e33", text: "#e8eaed", muted: "#9aa0a6", accent: "#8ab4f8", accent2: "#5f6368" },
    orman: { name: "Orman", dark: true, bg: "#141b17", panel: "#1b241f", card: "#24302a", text: "#e6efe9", muted: "#9db3a5", accent: "#7fc28f", accent2: "#c79a4b" },
    okyanus: { name: "Okyanus", dark: true, bg: "#101a24", panel: "#15222f", card: "#1d2d3d", text: "#e3edf6", muted: "#93a9bd", accent: "#5cb8e6", accent2: "#e6a35c" },
    kehribar: { name: "Kehribar", dark: false, bg: "#f6efe3", panel: "#fcf7ee", card: "#fffdf8", text: "#2d241a", muted: "#7a6a58", accent: "#c26a2b", accent2: "#5a7d4b" },
  };
  if (window.MOCK_THEMES) Object.keys(themes).forEach(k => delete themes[k]), Object.assign(themes, window.MOCK_THEMES);
  let conf = { theme: window.MOCK_THEME || "nocturne", wallpaper: "", pins: ["firefox-esr.desktop", "pcmanfm.desktop", "debian-uxterm.desktop", "vlc.desktop"], keyboard: "tr", themes, user: "Ethan", version: "0.3.0", live: true, dnd: false,
    keyboards: { tr: "Türkçe Q", "tr-f": "Türkçe F", us: "İngilizce (ABD)", gb: "İngilizce (Birleşik Krallık)", de: "Almanca", fr: "Fransızca" } };
  const featured = [
    ["Firefox ESR", "İnternet tarayıcısı", "internet", "apt", "firefox-esr", "browser", true],
    ["VLC", "Her türlü video ve müziği oynatır", "medya", "apt", "vlc", "totem", false],
    ["GIMP", "Fotoğraf ve görüntü düzenleyici", "grafik", "apt", "gimp", "gimp", false],
    ["LibreOffice", "Word, Excel ve PowerPoint dosyalarıyla çalışan ofis paketi", "ofis", "apt", "libreoffice", "accessories-text-editor", false],
    ["Steam", "Oyun mağazası ve kütüphanesi", "oyun", "flatpak", "com.valvesoftware.Steam", "applications-games", false],
    ["Discord", "Sesli ve yazılı sohbet", "internet", "flatpak", "com.discordapp.Discord", "", false],
    ["Spotify", "Müzik dinleme", "medya", "flatpak", "com.spotify.Client", "audio-player", false],
    ["VSCodium", "Kod düzenleyici", "gelistirme", "pur", "vscodium", "accessories-text-editor", true],
    ["Obsidian", "Not alma uygulaması", "ofis", "pur", "obsidian", "", false],
    ["Windows desteği", "Wine ile .exe programlarını çalıştırın", "sistem", "action", "wine", "", false],
    ["GeoGebra", "Etkileşimli matematik", "egitim", "flatpak", "org.geogebra.GeoGebra", "accessories-calculator", false],
    ["Audacity", "Ses kaydı ve düzenleme", "medya", "apt", "audacity", "audio-player", false],
  ].map(([name, summary, category, source, pkg, icon, installed]) => ({ name, summary, category, source, pkg, icon: icon ? ic(icon) : "", installed }));
  const ai = { provider: "ollama", providers: {
    ollama: { name: "Ollama (yerel)", needs_key: false, has_key: false, model: "llama3.2" },
    openai: { name: "OpenAI", needs_key: true, has_key: false, model: "gpt-4o-mini" },
    gemini: { name: "Google Gemini", needs_key: true, has_key: true, model: "gemini-2.0-flash" },
    groq: { name: "Groq", needs_key: true, has_key: false, model: "llama-3.3-70b-versatile" },
    openrouter: { name: "OpenRouter", needs_key: true, has_key: false, model: "openrouter/auto" } },
    actions: { bellek: "RAM kullanımını göster", disk: "Disk doluluğunu göster", guncelle: "Sistemi güncelle" } };
  const wins = [
    { xid: 1, title: "Pianist — Mozilla Firefox", app: "firefox-esr", icon: "", active: true, minimized: false },
    { xid: 2, title: "pianist@pianist: ~", app: "uxterm", icon: "", active: false, minimized: false },
    { xid: 3, title: "Ayarlar", app: "pianist-settings", icon: "", active: false, minimized: false },
  ];
  const notes = [
    { id: 3, app: "Pianist", icon: "", summary: "Ekran görüntüsü kaydedildi", body: "Resimler/Ekran görüntüleri/2026-12-13 14.02.png", actions: [], urgency: 1, timeout: -1, time: "14:02" },
    { id: 2, app: "Firefox", icon: ic("browser"), summary: "İndirme tamamlandı", body: "pianist-amd64.iso (1 GB)", actions: [{ key: "open", label: "Aç" }], urgency: 1, timeout: -1, time: "13:48" },
    { id: 1, app: "pie", icon: "", summary: "Güncellemeler kuruldu", body: "12 paket güncellendi, Pianist Desktop 0.3.0", actions: [], urgency: 1, timeout: -1, time: "13:30" },
  ];
  window.PIANIST_MOCK = (cmd, args) => {
    switch (cmd) {
      case "conf.get": return conf;
      case "apps.list": return apps;
      case "pins.set": conf.pins = args.pins; return { ok: true, pins: args.pins };
      case "shell.windows": return wins;
      case "net.status": return { online: true, type: "wifi", name: "Ev_WiFi" };
      case "audio.get": return { available: true, volume: 65, muted: false };
      case "audio.set": return { available: true, volume: args.volume ?? 65, muted: !!args.muted };
      case "sys.stats": return { mem_total_mb: 3920, mem_used_mb: 412, cpu: 6.5, battery: { level: 82, charging: false } };
      case "brightness.get": return { available: true, value: 70 };
      case "brightness.set": return { available: true, value: args.value };
      case "wifi.radio": return { available: true, on: args.on ?? true };
      case "shell.dnd": conf.dnd = !!args.on; return { ok: true, dnd: conf.dnd };
      case "shell.notes": return { dnd: conf.dnd, items: notes };
      case "shell.toast.ready": return { items: notes.slice(0, 2) };
      case "shell.toast.size": document.title = "h=" + args.height; return { ok: true };
      case "store.featured": return featured;
      case "store.search": return featured.filter(f => f.name.toLowerCase().includes((args.q || "").toLowerCase())).map(f => ({ ...f, version: "1.0" }));
      case "wifi.list": return { ok: true, networks: [
        { ssid: "Ev_WiFi", signal: 86, secure: true, active: true }, { ssid: "Komşu_5G", signal: 61, secure: true, active: false },
        { ssid: "Kafe Misafir", signal: 40, secure: false, active: false }] };
      case "display.list": return { outputs: [{ name: "Virtual-1", modes: ["1920x1080", "1600x900", "1280x800", "1024x768"], current: "1280x800" }] };
      case "wallpapers.list": return window.MOCK_WALLS || [];
      case "theme.set": if (args.theme) conf.theme = args.theme; return { ok: true, theme: conf.theme, wallpaper: conf.wallpaper };
      case "ai.conf": return ai;
      case "ai.chat": return { ok: true, text: "Bilgisayarınızda şu an 3,9 GB RAM'in yaklaşık 412 MB'ı kullanılıyor; bu oldukça az. Hangi programların ne kadar kullandığını görmek isterseniz aşağıdaki düğmeye basabilirsiniz.", actions: [{ id: "bellek", label: "RAM kullanımını göster" }] };
      case "ai.run": return { ok: true, output: "RAM        3920 MB    412 MB   3508 MB\n\n  66.9  Xorg\n  58.2  WebKitWebProcess\n  31.0  pianist-desktop" };
      default: return { ok: true };
    }
  };
})();
