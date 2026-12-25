import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
import sys, time, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

EXT = sys.argv[1]
MOCK = Path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mock.html")).read_text()
results = []
def check(name, cond, extra=""):
    results.append((name, cond)); print(("PASS " if cond else "FAIL ") + name, extra)

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        tempfile.mkdtemp(), executable_path=os.environ.get("CHROME_PATH") or None, headless=True,
        args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new"])
    ctx.route("https://web.whatsapp.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body=MOCK))
    ctx.route("https://pps.whatsapp.net/**", lambda r: r.abort())
    sw = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker", timeout=10000)
    ext_id = sw.url.split("/")[2]
    print("ext id", ext_id)
    time.sleep(0.5)
    def setst(d): sw.evaluate("d => chrome.storage.local.set(d)", d); time.sleep(0.4)
    def getst(): return sw.evaluate("() => chrome.storage.local.get(null)")

    page = ctx.new_page()
    page.goto("https://web.whatsapp.com/")
    page.mouse.move(500, 300)
    time.sleep(1.2)
    F = lambda sel: page.evaluate("s => getComputedStyle(document.querySelector(s)).filter", sel)
    blurred = lambda sel: "blur" in F(sel)

    print("html class:", page.evaluate("document.documentElement.className"))
    # padrao equilibrado
    check("msg bolha desfocada", blurred("#mrow1"))
    check("msg-container interno nao duplica", not blurred("#mc1"))
    check("midia desfocada", blurred("#mimg"))
    check("emoji nao entra em midia", not blurred("#memoji"))
    check("nome lista tag", page.get_attribute("#lname", "data-wpb") == "name")
    check("previa lista tag", page.get_attribute("#lprev", "data-wpb") == "preview")
    check("nome lista desfocado", blurred("#lname"))
    check("previa lista desfocada", blurred("#lprev"))
    check("hora nao desfocada", not blurred("#ltime"))
    check("foto lista", blurred("#lphoto"))
    check("minha foto", blurred("#myphoto"))
    check("header conversa", blurred("#mhead"))
    check("input nao desfocado (padrao)", not blurred("#inp"))
    check("dialog nao desfocado (padrao)", not blurred("#dlg"))
    time.sleep(1.5)
    check("titulo sem contador", page.title() == "WhatsApp", page.title())

    # hover
    page.hover("#mrow1"); time.sleep(0.5)
    check("hover revela bolha", not blurred("#mrow1"))
    page.hover("#row1"); time.sleep(0.5)
    check("hover na linha revela nome", not blurred("#lname"))
    check("hover na linha revela foto", not blurred("#lphoto"))
    check("outra linha segue desfocada", blurred("#lname2"))
    page.mouse.move(800, 590); time.sleep(0.4)

    # modo texto
    setst({"msgMode": "text"})
    check("modo texto: bolha limpa", not blurred("#mrow1"))
    check("modo texto: texto desfocado", blurred("#mtxt"))
    check("modo texto: span interno nao duplica", not blurred("#mtxt2"))
    check("modo texto: midia ainda desfocada", blurred("#mimg"))

    # peek
    page.keyboard.down("Control"); time.sleep(0.4)
    check("Ctrl espiar revela", not blurred("#mtxt") and not blurred("#lname"))
    page.keyboard.up("Control"); time.sleep(0.4)
    check("soltar Ctrl volta", blurred("#mtxt"))

    # input + typing
    setst({"input": True})
    check("input desfocado", blurred("#inp"))
    page.focus("#ce"); time.sleep(0.4)
    check("digitando revela input", not blurred("#inp"))
    page.evaluate("document.activeElement.blur()")

    # lista inteira + painéis + cinza
    setst({"lall": True, "panels": True, "gray": True, "blur": 12})
    check("lista inteira", blurred("#row1"))
    check("dialog", blurred("#dlg"))
    check("cinza + intensidade", "grayscale(1)" in F("#mtxt") and "12px" in F("#mtxt"), F("#mtxt"))

    # desligar
    setst({"enabled": False})
    check("desligado limpa tudo", not blurred("#mtxt") and not blurred("#lname") and not blurred("#mimg"))
    setst({"enabled": True})

    # away
    page.evaluate("window.dispatchEvent(new Event('blur'))"); time.sleep(0.4)
    check("saiu da janela desfoca #app", blurred("#app"))
    page.mouse.move(400, 300); page.mouse.move(420, 310); time.sleep(0.4)
    check("mouse voltou revela #app", not blurred("#app"))

    # idle
    setst({"idle": 2})
    time.sleep(3.5)
    check("inatividade desfoca #app", blurred("#app"))
    page.mouse.move(430, 300); time.sleep(0.4)
    check("atividade limpa", not blurred("#app"))
    setst({"idle": 0})

    # cortina sem PIN
    setst({"curtain": True}); time.sleep(0.3)
    check("cortina aparece", page.evaluate("!!document.getElementById('wpb-curtain-host')"))
    page.mouse.click(300, 300); time.sleep(0.5)
    check("clique sai da cortina", not page.evaluate("!!document.getElementById('wpb-curtain-host')"))

    # cortina com PIN (hash calculado pelo popup)
    pop = ctx.new_page()
    pop.goto(f"chrome-extension://{ext_id}/popup.html"); time.sleep(0.5)
    pop.click("summary:has-text('Cortina e PIN')")
    pop.fill("#pin", "1234"); pop.click("#pinSave"); time.sleep(0.4)
    check("PIN salvo como hash", len(getst().get("pinHash", "")) == 64)
    pop.click("button[data-preset='maximo']"); time.sleep(0.4)
    st = getst()
    check("preset maximo aplicado", st["lall"] and st["input"] and st["delay"] == 300)
    check("popup mostra atalhos", "Alt+X" in pop.inner_text("#keys"), pop.inner_text("#keys"))
    pop.screenshot(path=os.path.join(OUT, "popup.png"), full_page=True)
    pop.close()

    page.bring_to_front()
    setst({"curtain": True}); time.sleep(0.3)
    page.mouse.click(300, 300); time.sleep(0.3)
    check("com PIN clique nao sai", page.evaluate("!!document.getElementById('wpb-curtain-host')"))
    page.screenshot(path=os.path.join(OUT, "curtain.png"))
    page.keyboard.type("9999"); page.keyboard.press("Enter"); time.sleep(0.5)
    check("PIN errado mantem", page.evaluate("!!document.getElementById('wpb-curtain-host')"))
    setst({"enabled": False})
    check("desligar nao remove cortina", page.evaluate("!!document.getElementById('wpb-curtain-host')"))
    setst({"enabled": True})
    page.keyboard.type("1234"); page.keyboard.press("Enter"); time.sleep(0.6)
    check("PIN certo desbloqueia", not page.evaluate("!!document.getElementById('wpb-curtain-host')"))

    page.mouse.move(700, 600); time.sleep(0.4)
    page.screenshot(path=os.path.join(OUT, "page.png"))
    ctx.close()

fails = [n for n, c in results if not c]
print(f"\n{len(results)-len(fails)}/{len(results)} ok", fails)
