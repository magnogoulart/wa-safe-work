import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
import sys, time, tempfile
from playwright.sync_api import sync_playwright
EXT = sys.argv[1]

def page(layout):
    if layout == "flex":
        wrap = 'style="display:flex;height:100vh"'
        cs, cm = 'style="flex:0 0 30%;min-width:0"', 'style="flex:1 1 70%;min-width:0"'
    else:
        wrap = 'style="display:grid;grid-template-columns:64px 30% 6px 1fr;height:100vh"'
        cs, cm = '', ''
    nav = '<nav id="nav" style="width:64px;flex:0 0 64px">icones</nav>'
    return f"""<!doctype html><html><head><title>WhatsApp</title></head><body style="margin:0">
<div id="app"><div id="wrap" {wrap}>{nav}
 <div id="sidecol" {cs}><div id="side" style="height:100%;background:#eee">
   <input id="search" placeholder="Pesquisar">
   <div id="pane-side"><div role="grid">
     <div role="listitem" id="row1" style="height:60px"><span title="Fulano">Fulano</span><span title="oi">oi</span></div>
     <div role="listitem" id="row2" style="height:60px"><span title="Ciclano">Ciclano</span></div>
   </div></div></div></div>
 <div id="divider" style="width:6px;flex:0 0 6px;border-left:1px solid #888;cursor:col-resize"></div>
 <div id="maincol" {cm}><div id="main" style="height:100%;background:#ddd"><header>Fulano</header>
   <div role="application"><div role="row">ola</div></div><footer><div contenteditable="true">x</div></footer></div></div>
</div></div></body></html>"""

res = []
def check(n, c, x=""): res.append((n, c)); print(("PASS " if c else "FAIL ") + n, x)

with sync_playwright() as p:
    for layout in ("flex", "grid"):
        ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=os.environ.get("CHROME_PATH") or None, headless=True,
            viewport={"width": 1280, "height": 720},
            args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new"])
        html = page(layout)
        ctx.route("https://web.whatsapp.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body=html))
        sw = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker", timeout=10000)
        time.sleep(0.5)
        setst = lambda d: (sw.evaluate("d => chrome.storage.local.set(d)", d), time.sleep(0.5))
        # neutraliza o desfoque para medir so o layout
        setst({"msgs": False, "media": False, "lname": False, "lprev": False, "photos": False, "header": False, "away": False, "idle": 0})
        pg = ctx.new_page(); pg.goto("https://web.whatsapp.com/"); time.sleep(0.6)
        rect = lambda sel: pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; }", sel)
        L = layout.upper()
        s0, m0 = rect("#sidecol"), rect("#maincol")
        check(f"{L} desligado: barra no lugar", s0[0] == 64 and s0[1] > 400, (s0, m0))

        setst({"focus": True, "focusReveal": "hover"}); pg.mouse.move(900, 300); time.sleep(0.6)
        s1, m1 = rect("#sidecol"), rect("#maincol")
        check(f"{L} foco: barra fora da tela", s1[1] <= 0, s1)
        check(f"{L} foco: conversa ocupa da coluna de icones ate o fim", m1[0] == 64 and m1[1] == 1280, m1)
        check(f"{L} foco: coluna de icones continua", rect("#nav")[0] == 0)
        check(f"{L} foco: divisor (linha) escondido", pg.evaluate("getComputedStyle(document.getElementById('divider')).display") == "none")

        pg.mouse.move(20, 300); time.sleep(0.5)
        s2 = rect("#sidecol")
        check(f"{L} borda esquerda: barra aparece", s2[0] == 64 and s2[1] > 400, s2)
        check(f"{L} barra aparece por cima, conversa nao encolhe", rect("#maincol") == m1)
        pg.mouse.move(300, 300); time.sleep(0.5)
        check(f"{L} mouse dentro da barra: continua aberta", rect("#sidecol")[0] == 64)
        pg.mouse.move(1000, 300); time.sleep(0.7)
        check(f"{L} mouse de volta na conversa: barra some", rect("#sidecol")[1] <= 0)

        pg.mouse.move(20, 300); time.sleep(0.4); pg.click("#search"); pg.mouse.move(1000, 300); time.sleep(0.7)
        check(f"{L} digitando na busca: barra fica", rect("#sidecol")[0] == 64)
        pg.click("#row2", position={"x": 50, "y": 20}); time.sleep(0.6)
        check(f"{L} escolher conversa: barra fecha", rect("#sidecol")[1] <= 0, rect("#sidecol"))

        pg.evaluate("document.getElementById('main').remove()"); time.sleep(0.6)
        check(f"{L} sem conversa aberta: barra normal", rect("#sidecol")[0] == 64 and rect("#sidecol")[1] > 400)
        pg.reload(); time.sleep(0.8)
        check(f"{L} recarregar com foco ligado: aplica de novo", rect("#sidecol")[1] <= 0)
        setst({"enabled": False}); time.sleep(0.3)
        check(f"{L} extensao desligada: layout original", rect("#sidecol") == s0 and rect("#maincol") == m0)
        setst({"enabled": True, "focus": False}); time.sleep(0.3)
        check(f"{L} foco desligado: layout original", rect("#sidecol") == s0 and rect("#maincol") == m0)
        check(f"{L} foco desligado: divisor de volta", pg.evaluate("getComputedStyle(document.getElementById('divider')).display") != "none")
        # ---- modo botao
        setst({"focus": True, "focusReveal": "button"}); pg.mouse.move(900, 300); time.sleep(0.6)
        btn = lambda: pg.evaluate("() => { const h = document.getElementById('wpb-side-btn'); if (!h || h.style.display === 'none') return null; const r = h.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top + r.height/2)]; }")
        check(f"{L} botao: barra escondida", rect("#sidecol")[1] <= 0)
        b = btn(); check(f"{L} botao: alca na borda da conversa", b is not None and b[0] == 64, b)
        pg.mouse.move(20, 300); time.sleep(0.5)
        check(f"{L} botao: passar o mouse NAO abre", rect("#sidecol")[1] <= 0)
        pg.mouse.click(b[0] + 8, b[1]); time.sleep(0.5)
        check(f"{L} botao: clique mostra a barra no lugar normal", rect("#sidecol") == s0 and rect("#maincol") == m0, (rect("#sidecol"), rect("#maincol")))
        b2 = btn(); check(f"{L} botao: alca vai para a borda da barra", b2 is not None and b2[0] == s0[1], (b2, s0))
        pg.mouse.move(1000, 300); time.sleep(0.6)
        check(f"{L} botao: barra fixa nao some ao tirar o mouse", rect("#sidecol") == s0)
        pg.click("#row2", position={"x": 50, "y": 20}); time.sleep(0.5)
        check(f"{L} botao: escolher conversa mantem fixa", rect("#sidecol") == s0)
        pg.mouse.click(b2[0] + 8, b2[1]); time.sleep(0.5)
        check(f"{L} botao: 2o clique esconde de novo", rect("#sidecol")[1] <= 0 and rect("#maincol")[0] == 64)
        # ---- os dois
        setst({"focusReveal": "both"}); time.sleep(0.3)
        check(f"{L} os dois: alca visivel", btn() is not None)
        pg.mouse.move(20, 300); time.sleep(0.5)
        check(f"{L} os dois: mouse na borda abre", rect("#sidecol")[0] == 64)
        pg.mouse.move(1000, 300); time.sleep(0.7)
        # ---- so hover
        setst({"focusReveal": "hover"}); time.sleep(0.3)
        check(f"{L} so mouse: sem alca", btn() is None)
        setst({"focus": False}); time.sleep(0.3)
        check(f"{L} foco desligado: sem alca", btn() is None)
        if layout == "flex":
            setst({"focus": True, "focusReveal": "button"}); time.sleep(0.5)
            pg.screenshot(path=os.path.join(OUT, "btn_hidden.png"))
            b = btn(); pg.mouse.click(b[0] + 8, b[1]); time.sleep(0.5)
            pg.screenshot(path=os.path.join(OUT, "btn_pinned.png"))
        ctx.close()

f = [n for n, c in res if not c]; print(f"\n{len(res)-len(f)}/{len(res)} ok", f)
