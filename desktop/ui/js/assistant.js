// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 sysEthan1 — Pianist Desktop: yapay zekâ asistanı
const P = pianist, $ = s => document.querySelector(s);
let ai = null, history = [], busy = false;

const SUGG = ["Bilgisayarım neden yavaş?", "Fotoğraf düzenlemek için ne kurmalıyım?", "Windows programı nasıl açarım?", "Diskimde ne kadar yer kaldı?"];

function hello() {
  $("#log").innerHTML = `<div class="hello"><img src="img/logo.png" alt=""><h2>Merhaba! Ben Pianist Asistan.</h2>
    <p>Bilgisayarınızla ilgili sorularınızı yanıtlarım, uygulama önerir ve sistem işlerinde yardım ederim. Bir işlem önerdiğimde siz onaylamadan hiçbir şey çalışmaz.</p>
    <div class="sugg">${SUGG.map(s => `<span class="chip">${P.esc(s)}</span>`).join("")}</div></div>`;
}
function add(role, html) {
  $(".hello")?.remove();
  const d = document.createElement("div");
  d.className = "msg " + role; d.innerHTML = html;
  $("#log").appendChild(d); $("#log").scrollTop = $("#log").scrollHeight;
  return d;
}
function provLabel() {
  const p = ai.providers[ai.provider];
  $("#prov").textContent = `${p.name} · ${p.model}` + (p.needs_key && !p.has_key ? " · anahtar gerekli" : "");
}

async function send(text) {
  text = (text || "").trim(); if (!text || busy) return;
  busy = true; $("#in").value = "";
  add("user", P.esc(text));
  history.push({ role: "user", content: text });
  const wait = add("assistant", `<span class="typing"><span></span><span></span><span></span></span>`);
  const r = await P.call("ai.chat", { messages: history });
  wait.remove(); busy = false;
  if (!r.ok) { add("error", P.esc(r.error)); history.pop(); return; }
  history.push({ role: "assistant", content: r.text });
  const acts = r.actions.map(a => `<button class="btn small" data-run="${a.id}">${icon("play")}${P.esc(a.label)}</button>`).join("");
  add("assistant", P.esc(r.text) + (acts ? `<div class="acts">${acts}</div>` : ""));
}

$("#log").addEventListener("click", async e => {
  const c = e.target.closest(".chip"); if (c) return send(c.textContent);
  const b = e.target.closest("[data-run]"); if (!b) return;
  b.disabled = true; b.innerHTML = `<span class="spinner"></span> Çalışıyor…`;
  const r = await P.call("ai.run", { action: b.dataset.run });
  if (r.open) { P.call("shell.open", { app: r.open === "magaza" ? "store" : "settings" }); b.innerHTML = `${icon("check")}Açıldı`; return; }
  b.innerHTML = `${icon(r.ok ? "check" : "close")}${r.ok ? "Tamamlandı" : "Hata"}`;
  if (r.output) {
    const box = b.closest(".msg");
    box.insertAdjacentHTML("beforeend", `<pre>${P.esc(r.output)}</pre><div class="acts"><button class="btn small" data-tell>${icon("send")}Sonucu asistana gönder</button></div>`);
    box.querySelector("[data-tell]").onclick = ev => { ev.target.closest("button").remove(); send("İşte sonuç:\n" + r.output.slice(0, 3000)); };
    $("#log").scrollTop = $("#log").scrollHeight;
  }
});
$("#in").addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send($("#in").value); } });
$("#send").addEventListener("click", () => send($("#in").value));
$("#clear").addEventListener("click", () => { history = []; hello(); });

// ------------------------------------------------------------------ ayarlar
function cfgFill() {
  const p = ai.providers[$("#cprov").value];
  $("#cmodel").value = p.model;
  $("#keybox").style.display = p.needs_key ? "" : "none";
  $("#ckey").value = "";
  $("#ckey").placeholder = p.has_key ? "Kayıtlı anahtar var — değiştirmek için yazın" : "Anahtarınızı yapıştırın";
  $("#cnote").textContent = p.needs_key
    ? "Anahtar yalnızca bu bilgisayarda, sadece sizin okuyabileceğiniz bir dosyada saklanır (~/.config/pianist/ai.json)."
    : "Ollama internetsiz çalışır. Kurulu değilse Mağaza › Sistem › Ollama ile kurabilirsiniz.";
}
$("#gear").addEventListener("click", () => {
  $("#cprov").innerHTML = Object.entries(ai.providers).map(([k, p]) => `<option value="${k}"${k === ai.provider ? " selected" : ""}>${P.esc(p.name)}</option>`).join("");
  cfgFill(); $("#cfg").classList.add("on");
});
$("#cprov").addEventListener("change", cfgFill);
$("#ccancel").addEventListener("click", () => $("#cfg").classList.remove("on"));
$("#csave").addEventListener("click", async () => {
  const args = { provider: $("#cprov").value, model: $("#cmodel").value };
  if ($("#ckey").value.trim()) args.key = $("#ckey").value.trim();
  const r = await P.call("ai.conf.set", args);
  if (r.ok) { ai = r; provLabel(); $("#cfg").classList.remove("on"); P.toast("Kaydedildi"); }
  else P.toast(r.error || "Kaydedilemedi");
});

$("#send").innerHTML = icon("send");
$("#gear").innerHTML = `${icon("settings")}Ayarlar`;
$("#clear").innerHTML = icon("refresh");
P.ready.then(async () => { ai = await P.call("ai.conf"); provLabel(); hello(); $("#in").focus(); });
