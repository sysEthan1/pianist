// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Pianist Desktop: ayarlar
const P = pianist, $ = s => document.querySelector(s);
const SECTIONS = [["gorunum", "Görünüm", "palette"], ["ag", "Ağ ve Wi-Fi", "wifi"], ["ses", "Ses", "volume"],
  ["ekran", "Ekran", "display"], ["klavye", "Klavye", "keyboard"], ["sistem", "Sistem", "info"]];
let conf = {}, section = "gorunum", timer = null;

function nav() {
  $("#nav").innerHTML = `<div class="brand"><img src="img/logo.png" alt=""><span>Ayarlar</span></div>` +
    SECTIONS.map(([k, n, ic]) => `<div class="nav${k === section ? " on" : ""}" data-sec="${k}">${icon(ic)}<span>${n}</span></div>`).join("");
}
$("#nav").addEventListener("click", e => {
  const n = e.target.closest("[data-sec]"); if (!n) return;
  section = n.dataset.sec; show();
});
const head = (t, d) => `<h1>${t}</h1><p class="lead">${d}</p>`;

// ------------------------------------------------------------------ bölümler
const VIEWS = {
  async gorunum() {
    const walls = await P.call("wallpapers.list");
    const thumb = k => (walls.find(w => w.path.endsWith("/" + k + ".png")) || {}).thumb;
    const FONT = { sans: "Düz yazı", serif: "Tırnaklı yazı", mono: "Daktilo" };
    const th = Object.entries(conf.themes).map(([k, t]) => {
      const tb = thumb(k);
      return `<div class="theme${k === conf.theme ? " on" : ""}" data-theme="${k}">
        <div class="pv" style="background-color:${t.bg};${tb ? `background-image:url('file://${encodeURI(tb)}')` : ""}">
          <div class="sw"><i style="background:${t.bg}"></i><i style="background:${t.accent}"></i><i style="background:${t.accent2}"></i></div></div>
        <div class="nm"><b>${P.esc(t.name)}${k === conf.theme ? icon("check") : ""}</b><small>${P.esc(t.note)}</small></div></div>`;
    }).join("");
    const wl = walls.map(w => `<div class="wall${w.path === conf.wallpaper ? " on" : ""}" data-wall="${P.esc(w.path)}" title="${P.esc(w.name)}"
      style="background-image:url('file://${encodeURI(w.thumb || w.path)}')"></div>`).join("");
    return head("Görünüm", "Bir tema seç: renkler, köşeler, yazı tipi ve duvar kâğıdı birlikte değişir.") +
      `<div class="themes">${th}</div><h2>Yalnızca duvar kâğıdı</h2><p class="lead" style="margin-top:-4px">Temanı koruyup başka bir sahne seçebilirsin.</p>
      ${wl ? `<div class="walls">${wl}</div>` : '<p class="muted">Duvar kâğıdı bulunamadı.</p>'}`;
  },
  async ag() {
    const st = await P.call("net.status");
    setTimeout(loadWifi, 50);
    return head("Ağ ve Wi-Fi", st.online ? `<b>${P.esc(st.name)}</b> ağına bağlısın (${st.type === "wifi" ? "kablosuz" : "kablolu"}).` : "Şu an bir ağa bağlı değilsin.") +
      `<div class="row" style="justify-content:space-between"><h2 style="margin:0">Kablosuz ağlar</h2><button class="btn small" id="rescan">${icon("refresh")}Yenile</button></div>
       <div class="card list net" id="wifi" style="margin-top:10px"><div class="empty"><span class="spinner"></span> Ağlar aranıyor…</div></div>`;
  },
  async ses() {
    const a = await P.call("audio.get");
    if (!a.available) return head("Ses", "Ses aygıtı bulunamadı.");
    return head("Ses", "Kısayol: paneldeki ses simgesinin üstünde fare tekerleğini çevir.") +
      `<div class="card slider">${icon(a.muted ? "mute" : "volume")}<input type="range" id="vol" min="0" max="150" value="${a.volume}">
        <span class="val" id="volv">${a.volume}%</span><button class="btn small" id="mute">${a.muted ? "Sesi aç" : "Sessiz"}</button></div>
       <p class="muted" style="margin-top:12px">Hoparlör ya da kulaklık seçmek için menüdeki "Ses Ayarları"nı aç.</p>`;
  },
  async ekran() {
    const d = await P.call("display.list");
    if (!d.outputs.length) return head("Ekran", "Ekran bilgisi alınamadı.");
    return head("Ekran", "Çözünürlük hemen değişir; beğenmezsen eskisini seçmen yeter.") + d.outputs.map(o => `
      <div class="card list"><div class="item">${icon("display")}<div class="grow"><b>${P.esc(o.name)}</b><div class="muted">Şu an ${o.current}</div></div>
      <select class="field" style="width:180px" data-out="${P.esc(o.name)}">${o.modes.map(m => `<option${m === o.current ? " selected" : ""}>${m}</option>`).join("")}</select></div></div>`).join("");
  },
  async klavye() {
    return head("Klavye", "Seçtiğin düzen bir sonraki açılışta da hatırlanır.") +
      `<div class="card">${Object.entries(conf.keyboards).map(([k, n]) => `<div class="radio${k === conf.keyboard ? " on" : ""}" data-kb="${k}"><span class="o"></span>${n}</div>`).join("")}</div>`;
  },
  async sistem() {
    const s = await P.call("sys.stats");
    const pct = Math.round(100 * s.mem_used_mb / s.mem_total_mb);
    return head("Sistem", "Bilgisayarın şu an nasıl?") +
      `<div class="card kv">
        <dt>Bellek (RAM)</dt><dd>${s.mem_used_mb} MB / ${s.mem_total_mb} MB kullanılıyor<div class="meter"><i style="width:${pct}%"></i></div></dd>
        <dt>İşlemci</dt><dd>%${s.cpu} kullanım</dd>
        ${s.battery ? `<dt>Pil</dt><dd>%${s.battery.level} ${s.battery.charging ? "(şarj oluyor)" : ""}</dd>` : ""}
      </div>
      <div class="row" style="margin-top:14px"><button class="btn primary" id="update">${icon("download")}Sistemi güncelle</button>
        <button class="btn" id="store">${icon("store")}Mağazayı aç</button></div>
      <h2>Hakkında</h2>
      <div class="card about"><img src="img/logo.png" alt=""><div>
        <h1 style="font-size:20px">Pianist ${P.esc(conf.version)}</h1>
        <p class="muted">Debian 13 üstüne, az kaynakla çok iş için.</p>
        <p style="margin-top:8px">sysEthan1 tarafından geliştirildi.</p>
        <p class="muted">github.com/sysEthan1/pianist · GPL-3.0-or-later</p></div></div>`;
  },
};

async function show() {
  nav(); clearInterval(timer);
  $("#main").innerHTML = `<div class="empty"><span class="spinner"></span></div>`;
  $("#main").innerHTML = await VIEWS[section]();
  $("#main").scrollTop = 0;
  if (section === "sistem") timer = setInterval(() => section === "sistem" && show(), 5000);
}

async function loadWifi() {
  const el = $("#wifi"); if (!el) return;
  const r = await P.call("wifi.list");
  if (!$("#wifi")) return;
  if (!r.ok) { el.innerHTML = `<div class="empty">Wi-Fi bulunamadı ya da kapalı.<br><small>${P.esc(r.error || "")}</small></div>`; return; }
  el.innerHTML = r.networks.length ? r.networks.map(n => `
    <div class="item" data-ssid="${P.esc(n.ssid)}" data-secure="${n.secure ? 1 : 0}">${icon(n.secure ? "lock" : "wifi")}
      <div class="grow ellipsis">${P.esc(n.ssid)} ${n.active ? '<span class="badge pur">Bağlı</span>' : ""}</div>
      <span class="sig">%${n.signal}</span>${n.active ? "" : `<button class="btn small" data-connect>Bağlan</button>`}</div>`).join("")
    : `<div class="empty">Yakında kablosuz ağ yok.</div>`;
}

// ------------------------------------------------------------------ etkileşim
$("#main").addEventListener("click", async e => {
  const t = e.target.closest("[data-theme]");
  if (t) { const r = await P.call("theme.set", { theme: t.dataset.theme }); Object.assign(conf, r); await P.call("shell.theme"); P.applyTheme(conf); return show(); }
  const w = e.target.closest("[data-wall]");
  if (w) { const r = await P.call("theme.set", { wallpaper: w.dataset.wall }); conf.wallpaper = r.wallpaper; return show(); }
  const k = e.target.closest("[data-kb]");
  if (k) { await P.call("keyboard.set", { layout: k.dataset.kb }); conf.keyboard = k.dataset.kb; P.toast("Klavye düzeni değişti"); return show(); }
  if (e.target.closest("#rescan")) { $("#wifi").innerHTML = '<div class="empty"><span class="spinner"></span> Ağlar aranıyor…</div>'; return loadWifi(); }
  if (e.target.closest("#mute")) { await P.call("audio.set", { muted: e.target.textContent.trim() === "Sessiz" }); return show(); }
  if (e.target.closest("#update")) return P.call("store.update").then(() => P.toast("Güncelleme terminalde başladı"));
  if (e.target.closest("#store")) return P.call("shell.open", { app: "store" });
  const c = e.target.closest("[data-connect]");
  if (c) {
    const it = c.closest(".item"), ssid = it.dataset.ssid;
    if (it.dataset.secure === "1" && !it.nextElementSibling?.classList.contains("pw")) {
      it.insertAdjacentHTML("afterend", `<div class="pw"><input class="field" type="password" placeholder="“${P.esc(ssid)}” şifresi">
        <button class="btn primary small" data-join>Bağlan</button></div>`);
      return it.nextElementSibling.querySelector("input").focus();
    }
    return join(ssid, "");
  }
  const j = e.target.closest("[data-join]");
  if (j) { const box = j.closest(".pw"); return join(box.previousElementSibling.dataset.ssid, box.querySelector("input").value); }
});
async function join(ssid, password) {
  P.toast(`${ssid} ağına bağlanılıyor…`);
  const r = await P.call("wifi.connect", { ssid, password });
  P.toast(r.ok ? `${ssid} ağına bağlandın` : `Bağlanamadı. Şifreyi bir daha dener misin?`);
  if (section === "ag") show();
}
$("#main").addEventListener("keydown", e => { if (e.key === "Enter" && e.target.closest(".pw")) e.target.closest(".pw").querySelector("[data-join]").click(); });
$("#main").addEventListener("input", e => { if (e.target.id === "vol") $("#volv").textContent = e.target.value + "%"; });
$("#main").addEventListener("change", async e => {
  if (e.target.id === "vol") return P.call("audio.set", { volume: +e.target.value, muted: false });
  if (e.target.dataset.out) {
    const r = await P.call("display.set", { output: e.target.dataset.out, mode: e.target.value });
    P.toast(r.ok ? "Çözünürlük değişti" : "Değiştirilemedi");
  }
});

P.on("query", d => { if (VIEWS[d.q]) { section = d.q; show(); } });
P.ready.then(c => { conf = c; const q = new URLSearchParams(location.search).get("q"); if (q && VIEWS[q]) section = q; show(); });
