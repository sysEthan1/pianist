// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Pianist Desktop: başlat menüsü
const P = pianist, $ = s => document.querySelector(s);
let apps = [], pins = [], cat = "hepsi", sel = 0, results = [];

const CATS = [["hepsi", "Tümü"], ["internet", "İnternet"], ["ofis", "Ofis"], ["grafik", "Grafik"], ["medya", "Ses ve Video"],
              ["gelistirme", "Geliştirme"], ["oyun", "Oyunlar"], ["egitim", "Eğitim"], ["sistem", "Sistem"], ["diger", "Diğer"]];
const BUILTIN = [   // Pianist'in kendi bölümleri: aramada da çıkar
  { id: "@store", name: "Mağaza", comment: "Yeni bir şey kur", builtin: "store", keywords: "mağaza magaza kur indir program" },
  { id: "@settings", name: "Ayarlar", comment: "Tema, ağ, ses, ekran, klavye", builtin: "settings", keywords: "ayar tema wifi ses ekran klavye" },
  { id: "@assistant", name: "Asistan", comment: "Takıldığın yerde sor", builtin: "assistant", keywords: "asistan yapay zeka ai sohbet" },
];
const BICON = { store: "store", settings: "settings", assistant: "spark", install: "install" };
const INSTALL = { id: "@install", name: "Pianist'i Kur", comment: "Pianist'i bilgisayarınıza kurun", builtin: "install", keywords: "kur kurulum yukle install disk" };

const norm = s => (s || "").toLocaleLowerCase("tr").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/ı/g, "i");
const iconOf = a => a.builtin ? `<div class="app-icon letter">${icon(BICON[a.builtin])}</div>` : P.iconHTML(a.icon, a.name);

function tile(a) {
  const on = pins.includes(a.id);
  return `<div class="tile" data-id="${P.esc(a.id)}" title="${P.esc(a.comment || a.name)}">${iconOf(a)}<span>${P.esc(a.name)}</span>
    ${a.builtin ? "" : `<div class="pinbtn${on ? " on" : ""}" data-pin="${P.esc(a.id)}" title="${on ? "Görev çubuğundan kaldır" : "Görev çubuğuna sabitle"}">${icon("pin")}</div>`}</div>`;
}
function row(a, i) {
  return `<div class="it${i === sel ? " sel" : ""}" data-id="${P.esc(a.id)}">${iconOf(a)}
    <div class="grow"><div class="ellipsis">${P.esc(a.name)}</div><small class="ellipsis">${P.esc(a.comment || "")}</small></div></div>`;
}

function render() {
  const q = norm($("#q").value.trim());
  let html = "";
  if (q) {
    const all = BUILTIN.concat(apps);
    results = all.map(a => {
      const n = norm(a.name), k = norm(a.comment + " " + a.keywords);
      const score = n.startsWith(q) ? 0 : n.includes(q) ? 1 : k.includes(q) ? 2 : 9;
      return [score, a];
    }).filter(x => x[0] < 9).sort((x, y) => x[0] - y[0] || x[1].name.localeCompare(y[1].name, "tr")).map(x => x[1]);
    results.push({ id: "@search", name: `Mağazada ara: “${$("#q").value.trim()}”`, comment: "apt, Flathub ve pur'da ara", builtin: "store", query: $("#q").value.trim() });
    sel = Math.min(sel, results.length - 1);
    html = `<div class="hd"><h3>Sonuçlar</h3><span class="muted">${results.length - 1} uygulama</span></div>
      <div class="lst">${results.map(row).join("")}</div>`;
  } else {
    results = [];
    const pinned = pins.map(id => apps.find(a => a.id === id)).filter(Boolean);
    html += `<div class="hd"><h3>Sabitlenenler</h3><span class="muted">raptiyeyle ekle ya da çıkar</span></div>
      <div class="grid">${BUILTIN.concat(pinned).map(tile).join("")}</div>`;
    const list = apps.filter(a => cat === "hepsi" || a.category === cat);
    const used = new Set(apps.map(a => a.category));
    html += `<div class="hd"><h3>Tüm uygulamalar</h3><span class="muted">${apps.length}</span></div>
      <div class="cats">${CATS.filter(([k]) => k === "hepsi" || used.has(k)).map(([k, n]) => `<span class="chip${k === cat ? " on" : ""}" data-cat="${k}">${n}</span>`).join("")}</div>
      <div class="grid">${list.map(tile).join("")}</div>`;
  }
  $("#body").innerHTML = html;
}

function open(a) {
  if (!a) return;
  if (a.builtin === "install") { P.call("sys.install"); return P.call("shell.menu", { show: false }); }
  if (a.query !== undefined) P.call("shell.open", { app: "store", query: a.query });
  else if (a.builtin) P.call("shell.open", { app: a.builtin });
  else { P.call("apps.launch", { id: a.id }); P.call("shell.menu", { show: false }); }
}
const byId = id => BUILTIN.find(a => a.id === id) || apps.find(a => a.id === id) || results.find(a => a.id === id);

$("#body").addEventListener("click", async e => {
  const pin = e.target.closest("[data-pin]");
  if (pin) {
    e.stopPropagation();
    const id = pin.dataset.pin;
    pins = pins.includes(id) ? pins.filter(p => p !== id) : pins.concat(id);
    pins = (await P.call("pins.set", { pins })).pins;
    return render();
  }
  const c = e.target.closest("[data-cat]");
  if (c) { cat = c.dataset.cat; return render(); }
  const t = e.target.closest("[data-id]");
  if (t) open(byId(t.dataset.id));
});
$("#q").addEventListener("input", () => { sel = 0; render(); });
document.addEventListener("keydown", e => {
  if (e.key === "Escape") return P.call("shell.menu", { show: false });
  if (!results.length) return;
  if (e.key === "ArrowDown") { sel = (sel + 1) % results.length; render(); e.preventDefault(); }
  if (e.key === "ArrowUp") { sel = (sel - 1 + results.length) % results.length; render(); e.preventDefault(); }
  if (e.key === "Enter") open(results[sel]);
});

// güç düğmeleri: yanlışlıkla kapatmamak için ikinci tıklamada çalışır
const POWER = [["logout", "logout", "Oturumu kapat"], ["reboot", "reboot", "Yeniden başlat"], ["poweroff", "power", "Kapat"]];
$("#power").innerHTML = `<button class="btn ghost icon-btn" data-open="settings" title="Ayarlar">${icon("settings")}</button>` +
  POWER.map(([a, ic, t]) => `<button class="btn ghost icon-btn" data-power="${a}" title="${t}">${icon(ic)}</button>`).join("");
$("#power").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  if (b.dataset.open) return P.call("shell.open", { app: b.dataset.open });
  if (b.classList.contains("primary")) return P.call("sys.power", { action: b.dataset.power });
  document.querySelectorAll("#power .primary").forEach(x => x.classList.remove("primary"));
  b.classList.add("primary");
  P.toast(`${b.title}: onaylamak için tekrar tıklayın`);
  setTimeout(() => b.classList.remove("primary"), 3000);
});

$("#sicon").innerHTML = icon("search");
$("#av").innerHTML = icon("user");
function greet(name) {
  const h = new Date().getHours();
  const g = h < 5 ? "Geç oldu" : h < 11 ? "Günaydın" : h < 17 ? "İyi günler" : h < 22 ? "İyi akşamlar" : "İyi geceler";
  $("#hello").innerHTML = `${g}, <b>${P.esc(name)}</b>. Ne açalım?`;
}
P.on("menu-shown", () => { greet(P.conf?.user || "Pianist"); $("#q").value = ""; sel = 0; cat = "hepsi"; render(); $("#body").scrollTop = 0; $("#q").focus(); });
P.ready.then(async conf => {
  if (conf.live) BUILTIN.unshift(INSTALL);
  pins = conf.pins; $("#uname").textContent = conf.user || "Pianist";
  $("#ver").textContent = (conf.live ? "Canlı oturum · " : "") + "Pianist " + String(conf.version || "").replace(/\.0$/, "");
  greet(conf.user || "Pianist");
  apps = await P.call("apps.list");
  render(); $("#q").focus();
});
