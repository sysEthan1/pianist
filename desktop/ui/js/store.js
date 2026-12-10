// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Pianist Desktop: uygulama mağazası (pie arayüzü)
const P = pianist, $ = s => document.querySelector(s);
const SECTIONS = [["kesfet", "Keşfet", "grid"], ["internet", "İnternet", "wifi"], ["ofis", "Ofis", "info"],
  ["grafik", "Grafik", "palette"], ["medya", "Ses ve Video", "play"], ["oyun", "Oyunlar", "spark"],
  ["egitim", "Eğitim", "user"], ["gelistirme", "Geliştirme", "keyboard"], ["sistem", "Sistem", "settings"]];
const SRC = { apt: "Debian", flatpak: "Flathub", pur: "pur", action: "Sistem" };
let featured = [], section = "kesfet", lastQuery = "";

function card(a) {
  const btn = a.installed
    ? (a.source === "action" ? "" : `<button class="btn small" data-act="remove">${icon("trash")}Kaldır</button>`)
    : `<button class="btn small primary" data-act="install">${icon("download")}Kur</button>`;
  return `<div class="card app-card" data-src="${P.esc(a.source)}" data-pkg="${P.esc(a.pkg)}">
    ${P.iconHTML(a.icon, a.name)}
    <div class="info">
      <div class="name"><span class="ellipsis">${P.esc(a.name)}</span><span class="badge ${P.esc(a.source)}">${SRC[a.source] || a.source}</span></div>
      <div class="sum">${P.esc(a.summary || "")}</div>
      <div class="acts">${btn}${a.installed ? `<span class="installed">${icon("check")}Kurulu</span>` : ""}${a.version ? `<span class="muted" style="font-size:12px">${P.esc(a.version)}</span>` : ""}</div>
    </div></div>`;
}

function renderNav() {
  $("#nav").innerHTML = `<div class="brand"><img src="img/logo.png" alt=""><span>Mağaza</span></div>` +
    SECTIONS.map(([k, n, ic]) => `<div class="nav${k === section && !lastQuery ? " on" : ""}" data-sec="${k}">${icon(ic)}<span>${n}</span></div>`).join("");
}

function renderSection() {
  renderNav();
  let html = "";
  if (section === "kesfet") {
    html = `<div class="card hero"><img src="img/logo.png" alt=""><div><h1>Pianist'e hoş geldin</h1>
      <p>Debian'ın 60.000 paketi, Flathub uygulamaları ve Pianist Kullanıcı Deposu (pur) tek yerde. Kur'a bas, gerisini pie halleder.</p></div></div>`;
    for (const [k, n] of SECTIONS.slice(1)) {
      const items = featured.filter(f => f.category === k).slice(0, 4);
      if (items.length) html += `<h2>${n}</h2><div class="cards">${items.map(card).join("")}</div>`;
    }
  } else {
    const [, name] = SECTIONS.find(s => s[0] === section);
    html = `<h1>${name}</h1><p class="lead">Pianist için seçilmiş uygulamalar. Aradığın yoksa yukarıdan ara.</p>
      <div class="cards">${featured.filter(f => f.category === section).map(card).join("")}</div>`;
  }
  $("#content").innerHTML = html;
}

async function search(q) {
  lastQuery = q; renderNav();
  $("#content").innerHTML = `<h1>“${P.esc(q)}” için sonuçlar</h1><p class="lead"><span class="spinner"></span> Debian, Flathub ve pur'da aranıyor…</p>`;
  const res = await P.call("store.search", { q });
  if (q !== lastQuery) return;
  $("#content").innerHTML = `<h1>“${P.esc(q)}” için sonuçlar</h1><p class="lead">${res.length} sonuç</p>` +
    (res.length ? `<div class="cards">${res.map(card).join("")}</div>` : `<div class="empty">Hiçbir kaynakta bulunamadı. Farklı bir kelime deneyin.</div>`);
}

$("#nav").addEventListener("click", e => {
  const n = e.target.closest("[data-sec]"); if (!n) return;
  section = n.dataset.sec; lastQuery = ""; $("#q").value = ""; renderSection(); $("#main").scrollTop = 0;
});
let timer;
$("#q").addEventListener("input", () => {
  clearTimeout(timer);
  const q = $("#q").value.trim();
  if (!q) { lastQuery = ""; return renderSection(); }
  if (q.length >= 2) timer = setTimeout(() => search(q), 450);
});
$("#q").addEventListener("keydown", e => { if (e.key === "Enter" && $("#q").value.trim()) { clearTimeout(timer); search($("#q").value.trim()); } });
$("#content").addEventListener("click", async e => {
  const b = e.target.closest("[data-act]"); if (!b) return;
  const c = b.closest(".app-card");
  const r = await P.call("store.action", { action: b.dataset.act, source: c.dataset.src, pkg: c.dataset.pkg });
  P.toast(r.ok ? "Terminal penceresi açıldı: şifreniz istenebilir. Bitince Yenile'ye basın." : (r.error || "Başlatılamadı"));
});
$("#upd").addEventListener("click", async () => {
  if (lastQuery) return search(lastQuery);
  const r = await P.call("store.update");
  P.toast(r.ok ? "Güncelleme terminalde başladı" : "Başlatılamadı");
});

$("#sicon").innerHTML = icon("search");
$("#upd").innerHTML = `${icon("refresh")}Her şeyi güncelle`;
$("#note").innerHTML = `${icon("info")}<span>Kurulum ve kaldırma, ne yapıldığını görebilmeniz için terminal penceresinde yapılır. Yönetici şifreniz sorulabilir.</span>`;
P.on("query", d => { $("#q").value = d.q; search(d.q); });
window.addEventListener("focus", async () => { if (!lastQuery) { featured = await P.call("store.featured"); renderSection(); } });
P.ready.then(async () => {
  renderSection();
  $("#content").insertAdjacentHTML("beforeend", `<p class="lead"><span class="spinner"></span> Yükleniyor…</p>`);
  featured = await P.call("store.featured");
  const q = new URLSearchParams(location.search).get("q");
  if (q) { $("#q").value = q; search(q); } else renderSection();
});
