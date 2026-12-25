import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
import sys, time, tempfile
from playwright.sync_api import sync_playwright
EXT = sys.argv[1]

def page(layout, variant):
    line = {
      "handle": '<div id="ln" style="position:absolute;left:423px;top:0;bottom:0;width:4px;cursor:col-resize;background:#888"></div>',
      "nopointer": '<div id="ln" style="position:absolute;left:423px;top:0;bottom:0;width:1px;background:#888;pointer-events:none"></div>',
      "border": '<div id="ln" style="position:absolute;left:0;top:0;bottom:0;width:423px;border-right:1px solid #888;pointer-events:none"></div>',
      "pseudo": '<style>#lay1::after{content:"";position:absolute;left:423px;top:0;bottom:0;width:1px;background:#888;pointer-events:none}</style><div id="ln"></div>',
    }[variant]
    if layout == "flex":
        wrap = 'style="display:flex;height:100vh;position:relative"'
        cs, cm = 'style="flex:0 0 423px;min-width:0"', 'style="flex:1 1 auto;min-width:0"'
        lay = 'style="position:absolute;left:64px;right:0;top:0;bottom:0;z-index:5;pointer-events:none"'
    else:
        wrap = 'style="display:grid;grid-template-columns:64px 423px 1fr;height:100vh;position:relative"'
        cs, cm = 'style="grid-column:2;grid-row:1"', 'style="grid-column:3;grid-row:1"'
        lay = 'style="grid-column:2/-1;grid-row:1;position:relative;z-index:5;pointer-events:none"'
    nav = '<header id="nav" style="width:64px;flex:0 0 64px;grid-column:1;grid-row:1">icones</header>'
    side_w = 'style="width:423px"' if layout == "flex" else ''
    return f"""<!doctype html><html><head><title>WhatsApp</title></head><body style="margin:0">
<div id="app"><div id="wrap" {wrap}>{nav}
 <div id="lay1" {lay}><div style="position:relative;height:100%;pointer-events:none">{line}</div></div>
 <div id="sidecol" {cs}><div id="side" style="height:100%;background:#eee">
   <input id="search" placeholder="Pesquisar">
   <div id="pane-side"><div role="grid">
     <div role="listitem" id="row1" style="height:60px"><span title="Fulano">Fulano</span><span title="oi">oi</span></div>
     <div role="listitem" id="row2" style="height:60px"><span title="Ciclano">Ciclano</span></div>
   </div></div></div></div>
 <div id="maincol" {cm}><div id="main" style="height:100%;background:#ddd"><header>Fulano</header>
   <div role="application"><div role="row">ola</div></div><footer><div contenteditable="true">x</div></footer></div></div>
</div></div></body></html>"""

res = []
def check(n, c, x=""): res.append((n, c)); print(("PASS " if c else "FAIL ") + n, x)

with sync_playwright() as p:
    for layout, variant in [(l, v) for l in ("flex", "grid") for v in ("handle", "nopointer", "border", "pseudo")]:
        ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=os.environ.get("CHROME_PATH") or None, headless=True,
            viewport={"width": 1280, "height": 720},
            args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new"])
        html = page(layout, variant)
        ctx.route("https://web.whatsapp.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body=html))
        sw = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker", timeout=10000)
        time.sleep(0.5)
        setst = lambda d: (sw.evaluate("d => chrome.storage.local.set(d)", d), time.sleep(0.5))
        # neutraliza o desfoque para medir so o layout
        setst({"msgs": False, "media": False, "lname": False, "lprev": False, "photos": False, "header": False, "away": False, "idle": 0})
        pg = ctx.new_page(); pg.goto("https://web.whatsapp.com/"); time.sleep(0.6)
        rect = lambda sel: pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; }", sel)
        L = layout.upper() + "/" + variant
        s0, m0 = rect("#sidecol"), rect("#maincol")
        check(f"{L} desligado: barra no lugar", s0[0] == 64 and s0[1] == 487, (s0, m0))

        setst({"focus": True, "focusReveal": "hover"}); pg.mouse.move(900, 300); time.sleep(0.6)
        s1, m1 = rect("#sidecol"), rect("#maincol")
        check(f"{L} foco: barra fora da tela", s1[1] <= 0, s1)
        check(f"{L} foco: conversa ocupa da coluna de icones ate o fim", m1[0] == 64 and m1[1] == 1280, m1)
        check(f"{L} foco: coluna de icones continua", rect("#nav")[0] == 0)
        pg.wait_for_timeout(200)
        px = pg.evaluate("""() => { const e = document.elementsFromPoint(487, 360); return 1 }""")
        shot = pg.screenshot(clip={"x": 482, "y": 200, "width": 10, "height": 200})
        from PIL import Image; import io
        im = Image.open(io.BytesIO(shot)).convert("L"); cols_ = [min(im.getpixel((x, y)) for y in range(im.height)) for x in range(im.width)]
        check(f"{L} foco: nenhuma linha no lugar da antiga borda", min(cols_) > 200, cols_)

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
        shot = pg.screenshot(clip={"x": 482, "y": 200, "width": 10, "height": 200})
        im = Image.open(io.BytesIO(shot)).convert("L"); cols_ = [min(im.getpixel((x, y)) for y in range(im.height)) for x in range(im.width)]
        check(f"{L} foco desligado: linha original de volta", min(cols_) < 180, cols_)
        if layout == "grid" and variant == "pseudo":
            setst({"focus": True}); pg.mouse.move(20, 300); time.sleep(0.5)
            pg.screenshot(path=os.path.join(OUT, "focus_peek.png"))
        ctx.close()

f = [n for n, c in res if not c]; print(f"\n{len(res)-len(f)}/{len(res)} ok", f)
