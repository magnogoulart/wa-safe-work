let balloons = [];
const { DEFAULTS, PRESETS, hashPin } = self.WPB;
const $ = (q) => document.querySelector(q);
// Monta HTML ja escapado sem innerHTML (DOMParser nao executa scripts)
const setHTML = (el, html) => el.replaceChildren(...new DOMParser().parseFromString(html, "text/html").body.childNodes);
const $$ = (q) => [...document.querySelectorAll(q)];
let s = {};

function render() {
  $$("[data-k]").forEach((el) => {
    const v = s[el.dataset.k];
    if (el.type === "checkbox") el.checked = !!v;
    else el.value = String(v);
  });
  $$("[data-out]").forEach((el) => { el.textContent = s[el.dataset.out]; });
  $$("[data-seg]").forEach((el) => fx.seg(el, s[el.dataset.seg]));
  balloons.forEach((b) => b.refresh());
  $$("[data-dep]").forEach((el) => el.classList.toggle("dim", !s[el.dataset.dep] || s[el.dataset.dep] === "0"));
  $("#main").classList.toggle("off", !s.enabled);
  $("#status").textContent = s.curtain ? "Cortina ativa" : s.enabled ? "Ativado" : "Desativado";
  $("#pinState").textContent = s.pinHash ? "PIN definido" : "Sem PIN (cortina sai com clique)";
  $("#pinClear").style.display = s.pinHash ? "" : "none";
}

function save(patch) {
  Object.assign(s, patch);
  render();
  chrome.storage.local.set(patch);
}

chrome.storage.local.get(DEFAULTS, (v) => { s = v; render(); });
chrome.storage.onChanged.addListener((ch, area) => {
  if (area !== "local") return;
  for (const [k, v] of Object.entries(ch)) s[k] = v.newValue;
  render();
});

$$("[data-k]").forEach((el) => {
  const k = el.dataset.k;
  const ev = el.type === "range" ? "input" : "change";
  el.addEventListener(ev, () => {
    let v = el.type === "checkbox" ? el.checked : el.value;
    if (el.type === "range" || "num" in el.dataset) v = Number(v);
    save({ [k]: v });
  });
});

$$("[data-preset]").forEach((b) =>
  b.addEventListener("click", () => save({ ...PRESETS[b.dataset.preset], enabled: true })));

$("#curtainNow").addEventListener("click", () => { save({ curtain: true }); window.close(); });

$("#pinSave").addEventListener("click", async () => {
  const p = $("#pin").value.trim();
  if (!/^\d{4,12}$/.test(p)) { $("#pinState").textContent = "Use de 4 a 12 dígitos"; return; }
  save({ pinHash: await hashPin(p) });
  $("#pin").value = "";
});
$("#pinClear").addEventListener("fx-confirm", () => {
  if (s.curtain) { $("#pinState").textContent = "Desbloqueie a cortina antes"; return; }
  save({ pinHash: "" });
});

$("#reset").addEventListener("fx-confirm", () => {
  const { pinHash, curtain, ...rest } = DEFAULTS;
  save(rest);
});

const IS_FF = navigator.userAgent.includes("Firefox");
$("#shortcuts").addEventListener("click", () => {
  if (IS_FF) $("#keys").textContent = "Firefox: about:addons > engrenagem > Gerenciar atalhos de extensões";
  else chrome.tabs.create({ url: "chrome://extensions/shortcuts" });
});

chrome.commands.getAll((cmds) => {
  const names = { "toggle-blur": "liga/desliga", "focus": "modo foco", "curtain": "cortina" };
  setHTML($("#keys"), cmds.filter((c) => names[c.name])
    .map((c) => `<kbd>${c.shortcut || "sem atalho"}</kbd> ${names[c.name]}`).join(" &nbsp; "));
});

// ---------- Efeitos ----------
$$("[data-seg]").forEach((el) => el.addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (b) save({ [el.dataset.seg]: b.dataset.v });
}));
const units = { delay: " ms", blur: " px", blurMedia: " px" };
balloons = $$("input[type=range][data-k]").map((el) => fx.bindBalloon(el, (v) => v + (units[el.dataset.k] || "")));
$$(".fx-hold").forEach(fx.bindHold);
fx.bindMagnet($("#curtainNow"));
