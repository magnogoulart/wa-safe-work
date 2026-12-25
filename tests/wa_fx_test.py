import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
import sys, time, tempfile, re
from playwright.sync_api import sync_playwright
EXT = sys.argv[1]; res = []
def check(n, c, x=""): res.append((n, c)); print(("PASS " if c else "FAIL ") + n, x)
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=os.environ.get("CHROME_PATH") or None, headless=True,
        args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new"])
    sw = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker", timeout=10000)
    eid = sw.url.split("/")[2]; time.sleep(0.5)
    get = lambda: sw.evaluate("() => chrome.storage.local.get(null)")
    pop = ctx.new_page(); pop.set_viewport_size({"width": 340, "height": 900})
    errs = []; pop.on("pageerror", lambda e: errs.append(str(e)))
    pop.goto(f"chrome-extension://{eid}/popup.html"); time.sleep(0.7)
    check("popup sem erros", not errs, errs)
    check("efeitos carregados (body.fx)", pop.evaluate("document.body.classList.contains('fx')"))
    # aba deslizante: modo da barra
    pop.click("[data-k='focus'] + i"); time.sleep(0.2)
    pop.click("[data-seg='focusReveal'] button[data-v='hover']"); time.sleep(0.35)
    check("seletor deslizante salva o modo", get()["focusReveal"] == "hover")
    ind = pop.evaluate("(() => { const s = document.querySelector('[data-seg=focusReveal]'); const i = s.querySelector('.fx-ind'), b = s.querySelector('button.on'); return [i.offsetLeft, b.offsetLeft, b.offsetWidth, s.clientWidth - i.offsetLeft - i.offsetWidth]; })()")
    check("indicador parou sobre a opcao", abs(ind[0] - ind[1]) <= 1, ind)
    pop.click("[data-seg='msgMode'] button[data-v='text']"); time.sleep(0.3)
    check("forma das mensagens pelo seletor", get()["msgMode"] == "text")
    # balao
    pop.locator("input[data-k='blur']").scroll_into_view_if_needed(); time.sleep(0.2)
    r = pop.locator("input[data-k='blur']").bounding_box()
    pop.mouse.move(r["x"] + 10, r["y"] + r["height"]/2); pop.mouse.down()
    for i in range(6): pop.mouse.move(r["x"] + 10 + i * 30, r["y"] + r["height"]/2); time.sleep(0.016)
    txt = pop.evaluate("document.querySelectorAll('.fx-balloon')[1].textContent")
    vis = pop.evaluate("document.querySelectorAll('.fx-balloon')[1].classList.contains('fx-show')")
    pop.mouse.up(); time.sleep(0.6)
    check("balao mostra o valor com unidade", vis and txt.endswith(" px"), txt)
    check("arrastar muda a intensidade", get()["blur"] != 8, get()["blur"])
    # segurar para confirmar: restaurar padrao
    pop.evaluate("chrome.storage.local.set({blur: 15})"); time.sleep(0.3)
    pop.click("#reset"); time.sleep(0.3)
    check("clique rapido nao restaura", get()["blur"] == 15)
    b = pop.locator("#reset").bounding_box(); pop.mouse.move(b["x"] + 10, b["y"] + 5); pop.mouse.down(); time.sleep(0.85); pop.mouse.up(); time.sleep(0.3)
    check("segurar restaura o padrao", get()["blur"] == 8)
    # ima no botao da cortina
    pop.click("summary:has-text('Cortina e PIN')"); time.sleep(0.2)
    b = pop.locator("#curtainNow").bounding_box()
    pop.mouse.move(b["x"] + b["width"]/2, b["y"] + b["height"] + 25); time.sleep(0.3)
    tr = pop.evaluate("document.getElementById('curtainNow').style.translate")
    check("ima sutil no botao da cortina", tr != "" and all(abs(float(v[:-2])) <= 4 for v in tr.split()), tr)
    # PIN: remover so segurando
    pop.fill("#pin", "1234"); pop.click("#pinSave"); time.sleep(0.4)
    pop.click("#pinClear"); time.sleep(0.3)
    check("clique rapido nao remove o PIN", len(get()["pinHash"]) == 64)
    b = pop.locator("#pinClear").bounding_box(); pop.mouse.move(b["x"] + 10, b["y"] + 5); pop.mouse.down(); time.sleep(0.85); pop.mouse.up(); time.sleep(0.3)
    check("segurar remove o PIN", get()["pinHash"] == "")
    pop.screenshot(path=os.path.join(OUT, "wa_fx_popup.png"), full_page=True)
    ctx.close()
f = [n for n, c in res if not c]; print(f"\n{len(res)-len(f)}/{len(res)} ok", f)
