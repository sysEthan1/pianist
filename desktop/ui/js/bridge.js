// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Pianist Desktop: arayüz <-> sistem köprüsü
(function () {
  const page = document.body.dataset.page;
  const pending = new Map();
  const listeners = {};
  let seq = 0, themes = null;
  const native = window.webkit && webkit.messageHandlers && webkit.messageHandlers.pianist;

  const pianist = {
    page,
    // Sistemden bir şey iste. Sadece arka ucun beyaz listesindeki komutlar çalışır.
    call(cmd, args = {}) {
      return new Promise((resolve, reject) => {
        const id = `${page}:${++seq}`;
        pending.set(id, resolve);
        if (native) native.postMessage(JSON.stringify({ page, id, cmd, args }));
        else if (window.PIANIST_MOCK) Promise.resolve(window.PIANIST_MOCK(cmd, args, page)).then(r => pianist._resolve(id, r));
        else { pending.delete(id); reject(new Error("Pianist köprüsü yok")); }
      });
    },
    _resolve(id, result) {
      const fn = pending.get(id);
      if (fn) { pending.delete(id); fn(result); }
    },
    on(event, fn) { (listeners[event] = listeners[event] || []).push(fn); },
    _event(event, data) { (listeners[event] || []).forEach(fn => { try { fn(data); } catch (e) { console.error(e); } }); },

    applyTheme(conf) {
      if (conf.themes) themes = conf.themes;
      const t = themes && themes[conf.theme];
      if (!t) return;
      const root = document.documentElement, s = root.style;
      for (const k of ["bg", "panel", "card", "text", "muted", "accent", "accent2"]) s.setProperty(`--${k}`, t[k]);
      const r = t.radius ?? 14;
      s.setProperty("--radius", r + "px");
      s.setProperty("--r-sm", Math.round(r * .7) + "px");
      s.setProperty("--r-md", Math.round(r * .85) + "px");
      s.setProperty("--r-lg", Math.round(r * 1.15) + "px");
      s.setProperty("--pill", r >= 8 ? "99px" : r + "px");
      s.setProperty("--font", { serif: 'var(--font-serif)', mono: 'var(--font-mono)' }[t.font] || 'var(--font-sans)');
      root.dataset.dark = t.dark ? "1" : "0";
      root.dataset.texture = t.texture || "none";
    },
    toast(text) {
      let el = document.querySelector(".toast");
      if (!el) { el = document.createElement("div"); el.className = "toast"; document.body.appendChild(el); }
      el.textContent = text; el.classList.add("show");
      clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove("show"), 2600);
    },
    esc(s) { return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); },
    iconHTML(path, name, cls = "app-icon") {
      const letter = pianist.esc((name || "?")[0].toUpperCase());
      if (path) return `<img class="${cls}" src="file://${encodeURI(path)}" alt="" data-letter="${letter}">`;
      return `<div class="${cls} letter">${letter}</div>`;
    },
  };
  window.pianist = pianist;
  // Yüklenemeyen simgelerin yerine baş harf (satır içi olay işleyici kullanmadan; CSP izin vermez)
  document.addEventListener("error", e => {
    const img = e.target;
    if (img.tagName === "IMG" && img.dataset.letter !== undefined) {
      const d = document.createElement("div");
      d.className = img.className + " letter"; d.textContent = img.dataset.letter;
      img.replaceWith(d);
    }
  }, true);
  pianist.on("theme", conf => pianist.applyTheme(conf));
  pianist.ready = pianist.call("conf.get").then(conf => { pianist.applyTheme(conf); pianist.conf = conf; return conf; });
})();
