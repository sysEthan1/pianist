// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Pianist Desktop: bildirim balonları (sağ alt köşe)
const P = pianist, $ = s => document.querySelector(s);
const MAX = 4, timers = new Map();

function resize() {   // pencereyi içerik kadar büyüt; boşsa gizle
  P.call("shell.toast.size", { height: $("#stack").children.length ? Math.ceil($("#stack").getBoundingClientRect().height) : 0 });
}
function remove(id, reason) {
  const el = document.querySelector(`[data-id="${id}"]`);
  clearTimeout(timers.get(id)); timers.delete(id);
  if (!el) return;
  el.remove(); resize();
  if (reason) P.call("shell.toast.closed", { id, reason });
}
function show(n) {
  remove(n.id, 0);   // aynı kimlikle güncelleme
  const el = document.createElement("div");
  el.className = "card toast-card" + (n.urgency >= 2 ? " critical" : "");
  el.dataset.id = n.id;
  el.innerHTML = `${P.iconHTML(n.icon, n.app)}
    <div class="b"><div class="h"><span class="ellipsis">${P.esc(n.app)}</span><span class="x" data-x title="Kapat">${icon("close")}</span></div>
      <b>${P.esc(n.summary)}</b>${n.body ? `<p>${P.esc(n.body)}</p>` : ""}
      ${n.actions.length ? `<div class="acts">${n.actions.map(a => `<button class="btn small" data-key="${P.esc(a.key)}">${P.esc(a.label)}</button>`).join("")}</div>` : ""}
    </div>`;
  $("#stack").prepend(el);
  while ($("#stack").children.length > MAX) remove(+$("#stack").lastElementChild.dataset.id, 1);
  // süre: uygulama belirtmediyse 6 sn, kritikse kullanıcı kapatana kadar
  const ms = n.timeout > 0 ? n.timeout : (n.timeout === 0 || n.urgency >= 2 ? 0 : 6000);
  if (ms) timers.set(n.id, setTimeout(() => remove(n.id, 1), ms));
  el.addEventListener("mouseenter", () => clearTimeout(timers.get(n.id)));
  el.addEventListener("mouseleave", () => { if (ms) timers.set(n.id, setTimeout(() => remove(n.id, 1), 2500)); });
  resize();
}

$("#stack").addEventListener("click", e => {
  const card = e.target.closest(".toast-card"); if (!card) return;
  const id = +card.dataset.id;
  if (e.target.closest("[data-x]")) return remove(id, 2);
  const b = e.target.closest("[data-key]");
  P.call("shell.toast.action", { id, key: b ? b.dataset.key : "default" });
  remove(id, 0);
});

P.on("toast", show);
P.on("toast-close", d => remove(d.id, 0));
P.ready.then(async () => (await P.call("shell.toast.ready")).items.forEach(show));
