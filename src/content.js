// Content script: so liga/desliga classes CSS e marca a estrutura da lista.
// Nao le o texto das mensagens, nao usa fetch/XHR/WebSocket, nao envia nada para fora.
(() => {
  const { DEFAULTS, hashPin } = self.WPB;
  const BOOL_FLAGS = ["msgs", "media", "lname", "lprev", "lall", "photos", "header",
    "input", "panels", "hover", "typing"];
  const root = document.documentElement;
  let s = { ...DEFAULTS };

  // ---------- Aplicacao das classes ----------
  function apply() {
    root.classList.toggle("wpb-on", !!s.enabled);
    BOOL_FLAGS.forEach((k) => root.classList.toggle("wpb-" + k, !!s[k]));
    root.classList.toggle("wpb-mm-bubble", s.msgMode !== "text");
    root.classList.toggle("wpb-mm-text", s.msgMode === "text");

    const b = clamp(s.blur, 2, 30);
    const bm = clamp(s.blurMedia, 2, 40);
    const g = s.gray ? " grayscale(1)" : "";
    root.style.setProperty("--wpb-f", `blur(${b}px)${g}`);
    root.style.setProperty("--wpb-fm", `blur(${bm}px)${g}`);
    root.style.setProperty("--wpb-ff", `blur(${Math.max(b * 2, 14)}px)${g}`);
    root.style.setProperty("--wpb-delay", clamp(s.delay, 0, 2000) + "ms");

    if (!s.enabled) { setAway(false); setIdle(false); }
    curtainSync();
    titleFix();
    focusSync();
  }
  const clamp = (v, a, z) => Math.min(Math.max(Number(v) || 0, a), z);


  // Se o WhatsApp reescrever as classes do <html>, reaplica
  new MutationObserver(() => {
    if (root.classList.contains("wpb-on") !== !!s.enabled) apply();
  }).observe(root, { attributes: true, attributeFilter: ["class"] });

  // ---------- Marcacao estrutural da lista (nome x previa) ----------
  // Usa apenas a posicao dos elementos, nao o conteudo.
  let tagTimer = 0;
  function tagList() {
    tagTimer = 0;
    const pane = document.getElementById("pane-side");
    if (!pane) return;
    pane.querySelectorAll('[role="listitem"], [role="row"]').forEach((row) => {
      if (row.parentElement && row.parentElement.closest('#pane-side [role="listitem"], #pane-side [role="row"]')) return;
      row.querySelectorAll("span[title]").forEach((el, i) => {
        const want = i === 0 ? "name" : "preview";
        if (el.getAttribute("data-wpb") !== want) el.setAttribute("data-wpb", want);
      });
    });
  }
  new MutationObserver(() => {
    if (!tagTimer) tagTimer = setTimeout(() => { tagList(); focusSync(); }, 120);
  }).observe(root, { childList: true, subtree: true });

  // ---------- Espiar: segurar tecla revela tudo ----------
  window.addEventListener("keydown", (e) => {
    if (s.enabled && s.peekKey && e.key === s.peekKey) root.classList.add("wpb-peek");
  }, true);
  window.addEventListener("keyup", (e) => {
    if (e.key === s.peekKey) root.classList.remove("wpb-peek");
  }, true);
  window.addEventListener("blur", () => root.classList.remove("wpb-peek"));

  // ---------- Saiu da janela ----------
  function setAway(on) { root.classList.toggle("wpb-away", !!on && !!s.enabled && !!s.away); }
  window.addEventListener("blur", () => setAway(true));
  document.addEventListener("mouseout", (e) => { if (!e.relatedTarget) setAway(true); });
  window.addEventListener("focus", () => setAway(false));
  document.addEventListener("mousemove", () => {
    if (root.classList.contains("wpb-away")) setAway(false);
  }, { passive: true });

  // ---------- Inatividade ----------
  let last = Date.now();
  function setIdle(on) { root.classList.toggle("wpb-idle", !!on); }
  ["mousemove", "mousedown", "keydown", "wheel", "touchstart"].forEach((ev) =>
    window.addEventListener(ev, () => {
      last = Date.now();
      if (root.classList.contains("wpb-idle")) setIdle(false);
    }, { passive: true, capture: true }));
  setInterval(() => {
    if (!s.enabled || !s.idle || s.curtain) return;
    if (Date.now() - last < s.idle * 1000) return;
    if (s.idleAction === "curtain") {
      last = Date.now();
      chrome.storage.local.set({ curtain: true });
    } else {
      setIdle(true);
    }
  }, 1000);

  // ---------- Titulo da aba sem contador ----------
  let titleObs = null;
  function titleFix() {
    if (!s.enabled || !s.titleCount) return;
    const t = document.title;
    const clean = t.replace(/^\(\d+\)\s*/, "");
    if (clean !== t) document.title = clean;
    if (!titleObs) {
      const el = document.querySelector("title");
      if (el) {
        titleObs = new MutationObserver(titleFix);
        titleObs.observe(el, { childList: true, characterData: true, subtree: true });
      }
    }
  }
  setInterval(titleFix, 2000);

  // ---------- Cortina (tela de privacidade com PIN opcional) ----------
  let host = null;
  function curtainSync() {
    const on = !!s.curtain; // independe do liga/desliga, para nao contornar o PIN
    root.classList.toggle("wpb-curtain", on);
    if (on && !host) buildCurtain();
    if (!on && host) { host.remove(); host = null; }
    if (on && host) refreshCurtain();
  }

  function buildCurtain() {
    host = document.createElement("div");
    host.id = "wpb-curtain-host";
    host.style.cssText = "position:fixed;inset:0;z-index:2147483647;";
    const sh = host.attachShadow({ mode: "closed" });
    sh.innerHTML = `
      <style>
        .c{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;
           background:__CURTAIN_BG__;font:15px system-ui,sans-serif;color:#fff;cursor:pointer}
        .b{text-align:center;max-width:320px;padding:24px}
        h1{font-size:22px;font-weight:600;margin:0 0 6px}
        p{margin:0 0 16px;opacity:.8}
        form{display:none;gap:8px;justify-content:center}
        input{width:130px;padding:9px 10px;border-radius:8px;border:0;font-size:16px;text-align:center;letter-spacing:4px}
        button{padding:9px 14px;border-radius:8px;border:0;background:#fff;color:#111;font-weight:600;cursor:pointer}
        .err{color:#ffb4b4;font-size:13px;min-height:18px;margin-top:8px}
      </style>
      <div class="c"><div class="b">
        <h1>__CURTAIN_TITLE__</h1>
        <p class="hint"></p>
        <form><input type="password" inputmode="numeric" autocomplete="off" placeholder="PIN"><button>Desbloquear</button></form>
        <div class="err"></div>
      </div></div>`;
    const c = sh.querySelector(".c"), form = sh.querySelector("form"), inp = sh.querySelector("input"),
      err = sh.querySelector(".err");
    // Impede que teclas cheguem aos atalhos do WhatsApp por baixo
    ["keydown", "keyup", "keypress"].forEach((ev) =>
      host.addEventListener(ev, (e) => {
        e.stopPropagation();
        if (ev === "keydown" && !s.pinHash && (e.key === "Enter" || e.key === "Escape")) unlock();
      }));
    c.addEventListener("click", (e) => { if (!s.pinHash && e.target === c) unlock(); });
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if ((await hashPin(inp.value)) === s.pinHash) { unlock(); }
      else { err.textContent = "PIN incorreto"; inp.value = ""; inp.focus(); }
    });
    host._r = { sh, form, inp, err };
    (document.body || root).appendChild(host);
    refreshCurtain();
  }

  function refreshCurtain() {
    const { sh, form, inp } = host._r;
    const hasPin = !!s.pinHash;
    sh.querySelector(".hint").textContent = hasPin
      ? "Digite o PIN para voltar"
      : "Clique ou pressione Enter para voltar";
    form.style.display = hasPin ? "flex" : "none";
    if (hasPin) setTimeout(() => inp.focus(), 50);
  }

  function unlock() {
    last = Date.now();
    chrome.storage.local.set({ curtain: false });
  }

  // ---------- Modo foco: esconde a barra de conversas ----------
  // As colunas sao achadas pela estrutura (o ancestral de #side que e irmao da
  // coluna de #main), sem depender das classes do WhatsApp, que mudam toda hora.
  let cols = null, dyn = null, hideTimer = 0;
  function findCols() {
    const side = document.getElementById("side"), main = document.getElementById("main");
    if (!side || !main) return null;
    let e = side;
    while (e.parentElement && !e.parentElement.contains(main)) e = e.parentElement;
    const parent = e.parentElement;
    if (!parent) return null;
    let m = main;
    while (m.parentElement && m.parentElement !== parent) m = m.parentElement;
    if (m.parentElement !== parent || m === e) return null;
    return { side: e, main: m, parent };
  }
  function untag() {
    if (!cols) return;
    cols.side.removeAttribute("data-wpb-col");
    cols.main.removeAttribute("data-wpb-col");
    cols.gaps.forEach((g) => g.removeAttribute("data-wpb-col"));
    document.querySelectorAll("[data-wpb-line]").forEach((g) => g.removeAttribute("data-wpb-line"));
    cols = null;
  }
  function focusSync() {
    const want = !!s.enabled && !!s.focus;
    if (want && cols && cols.side.isConnected && cols.main.isConnected && document.getElementById("main")) { sideBtn(); return; }
    root.classList.remove("wpb-focus", "wpb-peek-side");
    untag();
    if (!want) { setPinned(false); sideBtn(); return; }
    const c = findCols();
    if (!c) { sideBtn(); return; } // sem conversa aberta: a barra fica normal
    // mede a barra ainda no lugar original, antes de tira-la do fluxo
    const r = c.side.getBoundingClientRect();
    root.style.setProperty("--wpb-sl", Math.round(r.left) + "px");
    root.style.setProperty("--wpb-sw", Math.round(Math.min(Math.max(r.width, 320), 520)) + "px");
    let css = "";
    if (getComputedStyle(c.parent).display.includes("grid")) {
      const gs = parseInt(getComputedStyle(c.side).gridColumnStart, 10) || ([...c.parent.children].indexOf(c.side) + 1);
      css = `html.wpb-focus:not(.wpb-pinned) [data-wpb-col="main"] { grid-column: ${gs} / -1 !important; }`;
    }
    if (!dyn) { dyn = document.createElement("style"); dyn.id = "wpb-dyn"; root.appendChild(dyn); }
    dyn.textContent = css;
    c.side.setAttribute("data-wpb-col", "side");
    c.main.setAttribute("data-wpb-col", "main");
    // O que fica entre a barra e a conversa (o divisor de arrastar a largura) some junto
    const kids = [...c.parent.children], a = kids.indexOf(c.side), b = kids.indexOf(c.main);
    c.gaps = kids.slice(Math.min(a, b) + 1, Math.max(a, b));
    c.gaps.forEach((g) => g.setAttribute("data-wpb-col", "gap"));
    cols = c;
    const edge = Math.round(r.right);
    root.style.setProperty("--wpb-edge", edge + "px");
    root.classList.add("wpb-focus");
    requestAnimationFrame(() => hideLines(edge));
    sideBtn();
  }
  // Procura o que ficou desenhado por cima da conversa na posicao antiga da borda da
  // barra (divisor de arrastar, borda decorativa) e esconde. So olha estrutura e medidas.
  function hideLines(x) {
    if (!cols) return;
    const ys = [20, Math.round(innerHeight / 2), innerHeight - 40];
    for (const dx of [-1, 0, 1]) for (const y of ys) {
      for (const el of document.elementsFromPoint(x + dx, y)) {
        if (el === cols.main || cols.main.contains(el)) break; // daqui para baixo e a propria conversa
        if (el === root || el === document.body || cols.side.contains(el) || el.closest("#wpb-curtain-host")) continue;
        const rc = el.getBoundingClientRect(), cs = getComputedStyle(el);
        const thin = rc.width <= 8 && rc.height >= innerHeight * 0.3;
        const border = (Math.abs(rc.left - x) <= 2 && parseFloat(cs.borderLeftWidth) > 0) ||
                       (Math.abs(rc.right - x) <= 2 && parseFloat(cs.borderRightWidth) > 0);
        const pseudo = ["::before", "::after"].some((ps) => {
          const p = getComputedStyle(el, ps);
          return p.content !== "none" && p.content !== "normal" && parseFloat(p.width) <= 8;
        });
        if (thin) el.setAttribute("data-wpb-line", "hide");
        else if (border) el.setAttribute("data-wpb-line", "border");
        else if (pseudo) el.setAttribute("data-wpb-line", "pseudo");
      }
    }
    // Linha com pointer-events:none nao aparece no elementsFromPoint: varre tambem
    // os outros filhos da mesma coluna-mae (poucos elementos, so na ativacao).
    let budget = 600;
    for (const top of cols.parent.children) {
      if (top === cols.side || top === cols.main) continue;
      for (const el of [top, ...top.querySelectorAll("*")]) {
        if (--budget < 0) return;
        const rc = el.getBoundingClientRect();
        if (rc.height < innerHeight * 0.3) continue;
        const cs = getComputedStyle(el);
        if (rc.width <= 8 && Math.abs(rc.left - x) <= 6) el.setAttribute("data-wpb-line", "hide");
        else if ((Math.abs(rc.left - x) <= 2 && parseFloat(cs.borderLeftWidth) > 0) ||
                 (Math.abs(rc.right - x) <= 2 && parseFloat(cs.borderRightWidth) > 0)) el.setAttribute("data-wpb-line", "border");
        else if (["::before", "::after"].some((ps) => {
          const q = getComputedStyle(el, ps);
          if (q.content === "none" || q.content === "normal" || !(parseFloat(q.width) <= 8)) return false;
          const px = !isNaN(parseFloat(q.left)) ? rc.left + parseFloat(q.left)
                   : !isNaN(parseFloat(q.right)) ? rc.right - parseFloat(q.right) - parseFloat(q.width) : NaN;
          return Math.abs(px - x) <= 6;
        })) el.setAttribute("data-wpb-line", "pseudo");
      }
    }
  }
  function peek(on) {
    clearTimeout(hideTimer);
    root.classList.toggle("wpb-peek-side", !!on && root.classList.contains("wpb-focus"));
  }
  // Encostar o mouse na borda esquerda (inclui a barrinha de icones) mostra a barra;
  // afastar o mouse para a conversa esconde de novo. Digitando na busca, ela fica.
  const hoverOn = () => s.focusReveal !== "button" && !root.classList.contains("wpb-pinned");
  document.addEventListener("mousemove", (e) => {
    if (!root.classList.contains("wpb-focus") || !hoverOn()) return;
    const sl = parseInt(root.style.getPropertyValue("--wpb-sl"), 10) || 0;
    const sw = parseInt(root.style.getPropertyValue("--wpb-sw"), 10) || 400;
    const open = root.classList.contains("wpb-peek-side");
    if (!open && e.clientX <= sl + 6) peek(true);
    else if (open && e.clientX > sl + sw + 24 && !(cols && cols.side.contains(document.activeElement))) {
      if (!hideTimer) hideTimer = setTimeout(() => { hideTimer = 0; peek(false); }, 280);
    } else if (open && e.clientX <= sl + sw) { clearTimeout(hideTimer); hideTimer = 0; }
  }, { passive: true });
  // Escolher uma conversa na barra aberta: ela fecha sozinha
  document.addEventListener("click", (e) => {
    if (cols && root.classList.contains("wpb-peek-side") && e.target.closest && e.target.closest('#pane-side [role="listitem"], #pane-side [role="row"]')) {
      setTimeout(() => peek(false), 150);
    }
  }, true);
  window.addEventListener("resize", () => { if (cols) { untag(); root.classList.remove("wpb-focus"); focusSync(); } });

  // Botao mostrar/ocultar: uma alca na borda esquerda da conversa. Mostrar = a barra volta
  // ao lugar normal e fica fixa; ocultar = esconde de novo. Fica num shadow DOM proprio.
  let btnHost = null, btn = null;
  function setPinned(on) {
    root.classList.toggle("wpb-pinned", !!on);
    if (on) peek(false);
  }
  function sideBtn() {
    const show = root.classList.contains("wpb-focus") && s.focusReveal !== "hover";
    if (!show) { if (btnHost) btnHost.style.display = "none"; return; }
    if (!btnHost) {
      btnHost = document.createElement("div");
      btnHost.id = "wpb-side-btn";
      btnHost.style.cssText = "position:fixed;top:50%;z-index:2147483000;transform:translateY(-50%);";
      const sh = btnHost.attachShadow({ mode: "closed" });
      sh.innerHTML = `<style>
        button{width:18px;height:56px;padding:0;border:0;border-radius:0 10px 10px 0;cursor:pointer;
          background:__ACCENT__;color:#fff;font:700 14px system-ui,sans-serif;opacity:.55;
          box-shadow:2px 0 10px rgba(0,0,0,.25);transition:opacity .15s,width .15s}
        button:hover,button:focus-visible{opacity:1;width:22px;outline:none}
      </style><button type="button"></button>`;
      btn = sh.querySelector("button");
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        setPinned(!root.classList.contains("wpb-pinned"));
        sideBtn();
      });
      root.appendChild(btnHost);
    }
    const pinned = root.classList.contains("wpb-pinned");
    btnHost.style.display = "block";
    btnHost.style.left = `var(${pinned ? "--wpb-edge" : "--wpb-sl"})`;
    btn.textContent = pinned ? "\u2039" : "\u203A";
    btn.title = pinned ? "Ocultar a barra de conversas" : "Mostrar a barra de conversas";
    btn.setAttribute("aria-label", btn.title);
  }

  // ---------- Inicializacao (no fim, apos todas as declaracoes) ----------
  apply();
  chrome.storage.local.get(DEFAULTS, (v) => { s = v; apply(); });
  chrome.storage.onChanged.addListener((ch, area) => {
    if (area !== "local") return;
    for (const [k, v] of Object.entries(ch)) s[k] = v.newValue;
    apply();
  });
})();
