<p align="center"><img src="docs/images/icon.png" width="96" alt="WA Safe Work"></p>

<h1 align="center">WA Safe Work</h1>

<p align="center">Privacy screen for WhatsApp Web in shared or exposed spaces: blur messages, names, previews and media, hide the chat list and lock the screen with a curtain. 100% local.</p>

<p align="center">

[![build](https://github.com/magnogoulart/wa-safe-work/actions/workflows/build.yml/badge.svg)](https://github.com/magnogoulart/wa-safe-work/actions/workflows/build.yml) ![version](https://img.shields.io/badge/version-2.4.1-blue) ![license](https://img.shields.io/badge/license-all%20rights%20reserved-lightgrey) ![data collection](https://img.shields.io/badge/data%20collection-none-brightgreen)

[Leia em português](README.pt-BR.md)

</p>

## Install

| Browser | Store |
| --- | --- |
| Firefox | [addons.mozilla.org](https://addons.mozilla.org/firefox/addon/wa-safe-work/) (in review) |
| Chrome | Chrome Web Store (coming soon) |
| Edge | Edge Add-ons (coming soon) |

![WA Safe Work](docs/images/screenshot.png)

## Features

- Blur messages (whole bubble or text only), media, names and previews in the chat list, profile photos, the chat header and the message box. Hover to reveal.
- Presets: Maximum, Balanced, Chat only and Presentation.
- Focus mode: hides the chat list so only the open conversation shows. Bring it back with a side button, by touching the left edge, or both.
- Curtain: covers the screen instantly (Alt+Z), with an optional PIN.
- Full blur when you leave the window or after a period of inactivity.
- Hold Ctrl to reveal everything while the key is pressed.

## Keyboard shortcuts

| Keys | Action |
| --- | --- |
| `Alt+X` | toggle blur |
| `Alt+S` | focus mode (hide or show the chat list) |
| `Alt+Z` | curtain (with a PIN, it only opens with the PIN) |
| `hold Ctrl` | reveal everything while held |

Shortcuts can be changed in `chrome://extensions/shortcuts`, `edge://extensions/shortcuts` or, in Firefox, `about:addons` > gear > Manage Extension Shortcuts.

## Privacy and permissions

No data collection, no server, no analytics and no network requests made by the extension. It runs only on web.whatsapp.com.

| Permission | Why |
| --- | --- |
| `storage` | keeps your settings on your device; the optional curtain PIN is stored only as a SHA-256 hash |

Full policy: [PRIVACY.md](PRIVACY.md)

## How it works

- The blur is pure CSS. `build.py` generates `content.css` from groups of selectors, one rule per selector, so if WhatsApp changes one selector the others keep working.
- The content script only toggles classes on `<html>`. It never reads message text, contacts or media.
- The curtain and the focus-mode side button live in a Shadow DOM, isolated from WhatsApp's own styles.
- The PIN is hashed with the Web Crypto API (SHA-256) before it is stored.
- The background script only handles the keyboard shortcuts and the OFF/LOCK badge on the icon.

## Limits

- The curtain and the PIN are a visual protection. Anyone with access to the computer can disable the extension; lock the computer (Win+L) when you leave.
- Windows notifications show the message text. Turn off previews in WhatsApp's notification settings.
- Hiding "online"/"typing" and read receipts is intentionally not included: it would require intercepting WhatsApp traffic.

## Build from source

Requires Python 3.10+ and Pillow.

```
pip install pillow
python3 build.py
```

Output in `dist/`: `wa-safe-work.zip` (Chrome and Edge) and `wa-safe-work-firefox.zip` (Firefox). To try it unpacked, load `dist/wa-safe-work` in `chrome://extensions` with Developer mode on.

## Tests

240 end-to-end checks run in headless Chromium against mocked pages, with Playwright.

```
pip install playwright pillow
python3 -m playwright install chromium
python3 build.py
sh tests/run_all.sh
```

Set `CHROME_PATH` to use another Chromium build. Branded Google Chrome 137+ no longer loads unpacked extensions from the command line, so use Chromium or Chrome for Testing.

| Test | Covers |
| --- | --- |
| `tests/run.py` | blur groups, presets, curtain and PIN on a mocked WhatsApp page |
| `tests/focus_test2.py` | focus mode layout, hidden dividers |
| `tests/focus_test3.py` | focus mode side button and hover modes |
| `tests/wa_fx_test.py` | popup effects |

## Project structure

```
src/            extension code (content script, popup, background, defaults)
fx/             small shared UI effects module (popup only)
build.py        generates content.css and builds dist/ for Chrome/Edge and Firefox
tests/          end-to-end tests with a mocked WhatsApp Web page
docs/           LEIA-ME.md shipped inside the package, store images
```

## Releases

Each GitHub Release tagged `vX.Y.Z` (the same version as the manifest) gets the store packages attached automatically by GitHub Actions. See [CHANGELOG.md](CHANGELOG.md).

## License

Copyright (c) 2026 Magno Goulart. All rights reserved. The source is public so anyone can check what the extension does; it may not be copied or redistributed. See [LICENSE](LICENSE).

## Contact

wasafework@magnogl.com · [issues](https://github.com/magnogoulart/wa-safe-work/issues)
