#!/usr/bin/env python3
"""Builds WA Safe Work for Chrome/Edge and Firefox from src/.
Usage: python3 build.py   ->  dist/wa-safe-work(.zip) and dist/wa-safe-work-firefox(.zip)
"""
import json, shutil, zipfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
SRC, DIST = ROOT / "src", ROOT / "dist"
VERSION = "2.4.1"

EDITIONS = {
    "wa-safe-work": {
        "NAME": "WA Safe Work",
        "ACCENT": "#189A4A",
        "CURTAIN_BG": "linear-gradient(135deg,#0b3a20,#189A4A)",
        "CURTAIN_TITLE": "Tela protegida",
        "single_logo": False,
    },
}

# ------------------------------------------------------------------ CSS
MSG_C = '[data-testid="msg-container"], .message-in, .message-out, [role="row"]'
MSG = f'#main :is({MSG_C}):not(:is({MSG_C}) *)'
TXT_C = '.copyable-text, [data-testid="quoted-message"], [data-testid="link-preview-container"]'
TXT = f':is({TXT_C}, [data-testid="author"]):not(:is({TXT_C}) *)'
MEDIA = (':is(img:not([class*="emoji"]):not([src*="pps.whatsapp.net"]), video, canvas, '
         '[style*="background-image"], [data-testid="sticker-container"])')
ROW_C = '[role="listitem"], [role="row"]'
ROW = f'#pane-side :is({ROW_C}):not(:is({ROW_C}) *)'
NAME = ':is([data-wpb="name"], ._ak8q)'
PREV = (':is([data-wpb="preview"], '
        'div.xjbqb8w.x1iyjqo2.x1f6kntn.x1fc57z9.x6ikm8r.x10wlt62.x1yc453h.xlyipyv.xuxw1ft.xo1l8bm)')
INPUT_C = '.lexical-rich-text-input, [contenteditable="true"]'
INPUT = f'#main footer :is({INPUT_C}):not(:is({INPUT_C}) *)'
PANELS = ':is([role="dialog"], div.overlay)'

# (classe(s) extra, filtro, seletores a desfocar, seletores que revelam no hover)
GROUPS = [
    (".wpb-msgs.wpb-mm-bubble", "--wpb-f", [MSG], [f"{MSG}:hover"]),
    (".wpb-msgs.wpb-mm-text", "--wpb-f", [f"{MSG} {TXT}"], [f"{MSG}:hover {TXT}"]),
    (".wpb-media", "--wpb-fm",
     [f"{MSG} {MEDIA}", '[data-testid="media-editor-canvas"]', "div.overlay :is(img, video)"],
     [f"{MSG}:hover {MEDIA}", '[data-testid="media-editor-canvas"]:hover', "div.overlay:hover :is(img, video)"]),
    (".wpb-lname", "--wpb-f", [f"#pane-side {NAME}"], [f"{ROW}:hover {NAME}"]),
    (".wpb-lprev", "--wpb-f", [f"#pane-side {PREV}"], [f"{ROW}:hover {PREV}"]),
    (".wpb-lall", "--wpb-f", [ROW], [f"{ROW}:hover"]),
    (".wpb-photos", "--wpb-f",
     ['img[src*="pps.whatsapp.net"]', "#pane-side img", "header img"],
     ['img[src*="pps.whatsapp.net"]:hover', f"{ROW}:hover img", "header:hover img"]),
    (".wpb-header", "--wpb-f", ["#main header"], ["#main header:hover"]),
    (".wpb-input", "--wpb-f", [INPUT], [f"{INPUT}:hover"]),
    (".wpb-panels", "--wpb-f", [PANELS], [f"{PANELS}:hover"]),
]

def build_css():
    on = "html.wpb-on:not(.wpb-peek)"
    out = ["/* WA Safe Work: gerado por build.py. So CSS local.",
           "   Cada seletor fica em regra propria: se o WhatsApp mudar um, os outros continuam valendo. */",
           ""]
    for cls, var, blur_sels, hover_sels in GROUPS:
        out.append(f"/* ---- {cls} ---- */")
        for sel in blur_sels:
            out.append(f"{on}{cls} {sel} {{ filter: var({var}) !important; transition: filter .12s ease 0s !important; }}")
        for sel in hover_sels:
            out.append(f"html.wpb-on.wpb-hover{cls} {sel} {{ filter: none !important; transition-delay: var(--wpb-delay) !important; }}")
        out.append("")
    out += [
        "/* ---- campo de digitacao visivel enquanto digita ---- */",
        f"html.wpb-on.wpb-input.wpb-typing {INPUT}:focus-within {{ filter: none !important; transition-delay: 0s !important; }}",
        "",
        "/* ---- modo foco: barra de conversas fora do fluxo, desliza por cima quando chamada ---- */",
        'html.wpb-focus:not(.wpb-pinned) [data-wpb-col="side"] { position: fixed !important; top: 0 !important; bottom: 0 !important;'
        ' height: 100% !important; left: var(--wpb-sl) !important; width: var(--wpb-sw) !important;'
        ' min-width: 0 !important; max-width: none !important; z-index: 900 !important;'
        ' transform: translateX(calc(-100% - var(--wpb-sl) - 12px)) !important; transition: transform .18s ease !important; }',
        'html.wpb-focus.wpb-peek-side:not(.wpb-pinned) [data-wpb-col="side"] { transform: none !important;'
        ' box-shadow: 6px 0 28px rgba(0,0,0,.28) !important; }',
        'html.wpb-focus:not(.wpb-pinned) [data-wpb-col="main"] { flex: 1 1 auto !important; width: auto !important;'
        ' max-width: none !important; min-width: 0 !important; }',
        'html.wpb-focus:not(.wpb-pinned) [data-wpb-col="gap"], html.wpb-focus:not(.wpb-pinned) [data-wpb-line="hide"] { display: none !important; }',
        'html.wpb-focus:not(.wpb-pinned) [data-wpb-line="border"] { border-left-color: transparent !important; border-right-color: transparent !important; }',
        'html.wpb-focus:not(.wpb-pinned) [data-wpb-line="pseudo"]::before, html.wpb-focus:not(.wpb-pinned) [data-wpb-line="pseudo"]::after { display: none !important; }',
        "",
        "/* ---- desfoque total: saiu da janela, inatividade, cortina ---- */",
        "html.wpb-on:not(.wpb-peek).wpb-away #app, html.wpb-on:not(.wpb-peek).wpb-idle #app"
        " { filter: var(--wpb-ff) !important; transition: filter .2s ease !important; }",
        "html.wpb-curtain #app { filter: blur(24px) !important; }",
        "",
    ]
    return "\n".join(out)

# ---------------------------------------------------------------- icone
def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def make_icon(accent, path_sizes):
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=110, fill=hex2rgb(accent) + (255,))
    w = (255, 255, 255, 255)
    # olho
    d.ellipse([86, 166, 426, 346], outline=w, width=34)
    d.ellipse([196, 196, 316, 316], fill=w)
    # barra diagonal (privacidade)
    d.line([118, 410, 394, 102], fill=hex2rgb(accent) + (255,), width=70)
    d.line([118, 410, 394, 102], fill=w, width=34)
    for p, sz in path_sizes:
        im.resize((sz, sz), Image.LANCZOS).save(p)

# ---------------------------------------------------------------- build
def manifest(cfg):
    icons = ({str(k): "icons/logo.png" for k in (16, 32, 48, 128)} if cfg["single_logo"]
             else {str(k): f"icons/icon{k}.png" for k in (16, 32, 48, 128)})
    return {
        "manifest_version": 3,
        "name": cfg["NAME"],
        "version": VERSION,
        "description": "Desfoca e protege o WhatsApp Web em ambientes expostos. 100% local: sem rede, sem coleta.",
        "permissions": ["storage"],
        "icons": icons,
        "background": {"service_worker": "background.js"},
        "content_scripts": [{
            "matches": ["https://web.whatsapp.com/*"],
            "css": ["content.css"],
            "js": ["defaults.js", "content.js"],
            "run_at": "document_start",
        }],
        "action": {"default_title": cfg["NAME"], "default_popup": "popup.html", "default_icon": icons},
        "commands": {
            "toggle-blur": {"suggested_key": {"default": "Alt+X"}, "description": "Ligar/desligar desfoque"},
            "focus": {"suggested_key": {"default": "Alt+S"}, "description": "Modo foco: esconder/mostrar a barra de conversas"},
            "curtain": {"suggested_key": {"default": "Alt+Z"}, "description": "Ativar cortina (bloqueio visual)"},
        },
    }

def main():
    if DIST.exists(): shutil.rmtree(DIST)
    css = build_css()
    for key, cfg in EDITIONS.items():
        out = DIST / key
        (out / "icons").mkdir(parents=True)
        logo = "icons/logo.png" if cfg["single_logo"] else "icons/icon48.png"
        subs = {"__NAME__": cfg["NAME"], "__ACCENT__": cfg["ACCENT"], "__LOGO__": logo,
                "__CURTAIN_BG__": cfg["CURTAIN_BG"], "__CURTAIN_TITLE__": cfg["CURTAIN_TITLE"]}
        for f in ["defaults.js", "content.js", "background.js", "popup.html", "popup.css", "popup.js"]:
            t = (SRC / f).read_text(encoding="utf-8")
            for a, b in subs.items(): t = t.replace(a, b)
            assert "__" not in t.replace("__proto__", ""), f"placeholder sobrando em {f}"
            (out / f).write_text(t, encoding="utf-8")
        (out / "content.css").write_text(css, encoding="utf-8")
        for f in ("fx.js", "fx.css"): shutil.copy(ROOT / "fx" / f, out / f)
        (out / "manifest.json").write_text(json.dumps(manifest(cfg), indent=2, ensure_ascii=False), encoding="utf-8")
        if cfg["single_logo"]:
            make_icon(cfg["ACCENT"], [(out / "icons/logo.png", 128)])
        else:
            make_icon(cfg["ACCENT"], [(out / f"icons/icon{k}.png", k) for k in (16, 32, 48, 128)])
        shutil.copy(ROOT / "docs" / "LEIA-ME.md", out / "LEIA-ME.md")
        with zipfile.ZipFile(DIST / f"{key}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(out.rglob("*")):
                z.write(p, Path(key) / p.relative_to(out))
        # ---- variante Firefox (manifest diferente, arquivos na raiz do zip)
        ff = DIST / f"{key}-firefox"
        shutil.copytree(out, ff)
        m = manifest(cfg)
        m["background"] = {"scripts": ["defaults.js", "background.js"]}
        m["browser_specific_settings"] = {"gecko": {
            "id": f"{key}@magnogl.com", "strict_min_version": "140.0",
            "data_collection_permissions": {"required": ["none"]}},
            "gecko_android": {"strict_min_version": "142.0"}}
        (ff / "manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")
        with zipfile.ZipFile(DIST / f"{key}-firefox.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(ff.rglob("*")):
                z.write(p, p.relative_to(ff))
        print("ok", key)

if __name__ == "__main__":
    main()
