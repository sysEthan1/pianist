// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Pianist Desktop: görev çubuğu
const P = pianist, $ = s => document.querySelector(s);
let apps = {}, pins = [], wins = [], menuOpen = false, unread = 0, audio = { volume: 0, muted: false, available: false };

const stem = id => id.replace(/\.desktop$/, "").replace(/^debian-/, "").toLowerCase();
function matches(app, w) {   // açık pencere bu uygulamaya mı ait?
  if (!app) return false;
  const s = stem(app.id), c = w.app;
  if (w.inst && w.inst.startsWith("pianist-")) return false;
  return c && (c === app.wmclass || c === s || s.endsWith("." + c) || s.split(".").pop() === c || c.startsWith(s));
}

const OWN = { "pianist-store": "store", "pianist-settings": "settings", "pianist-assistant": "spark" };
function winIcon(w) {
  const own = OWN[w.inst] || OWN[w.app];
  if (own) return `<div class="letter app-icon">${icon(own)}</div>`;
  if (w.icon) return `<img src="${w.icon}" alt="">`;
  return `<div class="letter app-icon">${P.esc((w.title || "?")[0])}</div>`;
}

function render() {
  const used = new Set();
  let html = `<div class="tb start${menuOpen ? " open" : ""}" data-act="menu" title="Başlat"><img src="img/logo.png" alt="Başlat"></div>`;
  for (const id of pins) {
    const a = apps[id]; if (!a) continue;
    const mine = wins.filter(w => matches(a, w)); mine.forEach(w => used.add(w.xid));
    const active = mine.some(w => w.active);
    html += `<div class="tb${active ? " active" : ""}" data-pin="${P.esc(id)}" title="${P.esc(a.name)}">
      ${P.iconHTML(a.icon, a.name, "")}${mine.length ? '<i class="dot"></i>' : ""}</div>`;
  }
  const rest = wins.filter(w => !used.has(w.xid));
  if (rest.length) html += '<div class="sep"></div>';
  for (const w of rest) {
    html += `<div class="tb${w.active ? " active" : ""}" data-xid="${w.xid}" title="${P.esc(w.title)}">
      ${winIcon(w)}<i class="dot"></i></div>`;
  }
  $("#center").innerHTML = html;
}

$("#center").addEventListener("click", e => {
  const t = e.target.closest(".tb"); if (!t) return;
  if (t.dataset.act === "menu") return P.call("shell.menu");
  if (t.dataset.xid) return P.call("shell.activate", { xid: +t.dataset.xid });
  const a = apps[t.dataset.pin];
  const mine = wins.filter(w => matches(a, w));
  if (mine.length) {   // açıksa öne getir; zaten öndeyse sıradakine geç
    const i = mine.findIndex(w => w.active);
    P.call("shell.activate", { xid: mine[(i + 1) % mine.length].xid });
  } else {
    P.call("apps.launch", { id: a.id });
  }
});

// --------------------------------------------------------------- sağ taraf
function clock() {
  const d = new Date();
  $("#clock").innerHTML = `<b>${d.toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" })}</b>
    <span>${d.toLocaleDateString("tr-TR", { day: "numeric", month: "long" })}</span>`;
}
async function status() {
  const [net, au, st] = await Promise.all([P.call("net.status"), P.call("audio.get"), P.call("sys.stats")]);
  audio = au;
  let html = icon(net.online ? (net.type === "ethernet" ? "ethernet" : "wifi") : "wifiOff");
  if (au.available) html += icon(au.muted ? "mute" : "volume") + `<span class="pct">${au.volume}%</span>`;
  if (st.battery) html += icon("battery") + `<span class="pct">${st.battery.level}%${st.battery.charging ? "⚡" : ""}</span>`;
  html += `<span class="bell">${icon("bell")}${unread ? `<i>${unread > 9 ? "9+" : unread}</i>` : ""}</span>`;
  $("#status").innerHTML = html;
  $("#status").title = (net.online ? `Bağlı: ${net.name}` : "Bağlantı yok") + " · fare tekerleği: ses";
  const pct = st.mem_total_mb ? Math.round(100 * st.mem_used_mb / st.mem_total_mb) : 0;
  $("#ram").innerHTML = `${icon("chip")}<span>${st.mem_used_mb} MB</span><span class="bar"><i style="width:${pct}%"></i></span>`;
}
$("#status").addEventListener("click", () => P.call("shell.quick"));
$("#ram").addEventListener("click", () => P.call("shell.open", { app: "settings", query: "sistem" }));
$("#assist").innerHTML = icon("spark");
$("#assist").addEventListener("click", () => P.call("shell.open", { app: "assistant" }));
$("#status").addEventListener("wheel", async e => {
  if (!audio.available) return;
  const v = Math.max(0, Math.min(150, audio.volume + (e.deltaY < 0 ? 5 : -5)));
  audio = await P.call("audio.set", { volume: v, muted: false });
  status();
}, { passive: true });

// --------------------------------------------------------------- olaylar
P.on("windows", list => { wins = list; render(); });
P.on("notes", d => { unread = d.unread; status(); });
P.on("quick-shown", () => $("#status").classList.add("open"));
P.on("quick-hidden", () => { $("#status").classList.remove("open"); status(); });
P.on("menu-shown", () => { menuOpen = true; render(); });
P.on("menu-hidden", async () => { menuOpen = false; pins = (await P.call("conf.get")).pins; render(); });

P.ready.then(async conf => {
  pins = conf.pins;
  (await P.call("apps.list")).forEach(a => apps[a.id] = a);
  wins = await P.call("shell.windows");
  render(); clock(); status();
  setInterval(clock, 10000);
  setInterval(status, 5000);
});
