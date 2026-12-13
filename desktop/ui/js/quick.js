// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Pianist Desktop: hızlı ayarlar ve bildirim merkezi
const P = pianist, $ = s => document.querySelector(s);
let st = { audio: {}, bri: {}, wifi: {}, net: {}, dnd: false };

function clock() {
  const d = new Date();
  $("#time").textContent = d.toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" });
  $("#date").textContent = d.toLocaleDateString("tr-TR", { weekday: "long", day: "numeric", month: "long" });
}

function sliders() {
  const a = st.audio, b = st.bri;
  $("#vol").innerHTML = a.available
    ? `<div class="ib${a.muted ? " off" : ""}" id="mute" title="${a.muted ? "Sesi aç" : "Sessiz"}">${icon(a.muted ? "mute" : "volume")}</div>
       <input type="range" id="volr" min="0" max="150" value="${a.volume}"><span class="v" id="volv">${a.volume}%</span>`
    : `<div class="ib off">${icon("mute")}</div><span class="muted">Ses aygıtı yok</span>`;
  $("#bri").innerHTML = b.available
    ? `<div class="ib">${icon("sun")}</div><input type="range" id="brir" min="5" max="100" value="${b.value}"><span class="v" id="briv">${b.value}%</span>`
    : "";
  $("#bri").style.display = b.available ? "" : "none";
}

function tiles() {
  const w = st.wifi, n = st.net;
  const netSub = n.online ? n.name : (w.available && !w.on ? "Kapalı" : "Bağlı değil");
  const T = [
    ["wifi", w.on !== false && w.available !== false, n.type === "ethernet" ? "ethernet" : (w.on === false ? "wifiOff" : "wifi"), "Ağ", netSub],
    ["dnd", st.dnd, "bellOff", "Rahatsız Etme", st.dnd ? "Açık" : "Kapalı"],
    ["shot", false, "camera", "Ekran görüntüsü", "Print tuşu"],
    ["lock", false, "lock", "Kilitle", "Super+L"],
    ["settings", false, "settings", "Ayarlar", "Tüm ayarlar"],
    ["power", false, "power", "Güç", "Kapat, yeniden başlat"],
  ];
  $("#tiles").innerHTML = T.map(([k, on, ic, t, s]) =>
    `<div class="tile${on ? " on" : ""}" data-t="${k}">${icon(ic)}<div style="min-width:0"><b>${t}</b><small>${P.esc(s)}</small></div></div>`).join("");
}

async function notes() {
  const r = await P.call("shell.notes");
  st.dnd = r.dnd; tiles();
  $("#notes").innerHTML = r.items.length ? r.items.map(n => `
    <div class="n">${P.iconHTML(n.icon, n.app)}
      <div class="b"><div class="h"><span class="ellipsis">${P.esc(n.app)}</span><span>${n.time}</span></div>
      <b>${P.esc(n.summary)}</b>${n.body ? `<p>${P.esc(n.body)}</p>` : ""}</div></div>`).join("")
    : `<div class="empty">${icon("bell")}<br>Sessiz. Yeni bildirim yok.</div>`;
}

async function refresh() {
  clock();
  const [audio, bri, wifi, net, sys] = await Promise.all([P.call("audio.get"), P.call("brightness.get"),
    P.call("wifi.radio"), P.call("net.status"), P.call("sys.stats")]);
  Object.assign(st, { audio, bri, wifi, net });
  $("#bat").innerHTML = sys.battery ? `${icon("battery")}%${sys.battery.level}${sys.battery.charging ? " · şarj oluyor" : ""}` : "";
  sliders(); tiles(); notes();
}

// ------------------------------------------------------------------ etkileşim
document.addEventListener("input", e => {
  if (e.target.id === "volr") $("#volv").textContent = e.target.value + "%";
  if (e.target.id === "brir") { $("#briv").textContent = e.target.value + "%"; P.call("brightness.set", { value: +e.target.value }); }
});
document.addEventListener("change", async e => {
  if (e.target.id === "volr") { st.audio = await P.call("audio.set", { volume: +e.target.value, muted: false }); sliders(); }
});
document.addEventListener("click", async e => {
  if (e.target.closest("#mute")) { st.audio = await P.call("audio.set", { muted: !st.audio.muted }); return sliders(); }
  if (e.target.closest("#clear")) { await P.call("shell.notes.clear"); return notes(); }
  const t = e.target.closest("[data-t]"); if (!t) return;
  switch (t.dataset.t) {
    case "wifi":
      if (!st.wifi.available) return P.call("shell.open", { app: "settings", query: "ag" });
      st.wifi = await P.call("wifi.radio", { on: !st.wifi.on }); st.net = await P.call("net.status"); return tiles();
    case "dnd": st.dnd = (await P.call("shell.dnd", { on: !st.dnd })).dnd; return tiles();
    case "shot": await P.call("shell.quick", { show: false }); return setTimeout(() => P.call("sys.screenshot"), 350);
    case "lock": await P.call("shell.quick", { show: false }); return P.call("sys.power", { action: "lock" });
    case "settings": return P.call("shell.open", { app: "settings" });
    case "power": await P.call("shell.quick", { show: false }); return P.call("shell.menu", { show: true });
  }
});
document.addEventListener("keydown", e => { if (e.key === "Escape") P.call("shell.quick", { show: false }); });
// çift tıkla: ağ ayarları
$("#tiles").addEventListener("dblclick", e => { if (e.target.closest("[data-t=wifi]")) P.call("shell.open", { app: "settings", query: "ag" }); });

P.on("quick-shown", () => { refresh(); P.call("shell.notes.seen"); });
P.on("notes-changed", notes);
P.ready.then(() => { refresh(); setInterval(clock, 10000); });
