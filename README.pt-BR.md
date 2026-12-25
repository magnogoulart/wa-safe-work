<p align="center"><img src="docs/images/icon.png" width="96" alt="WA Safe Work"></p>

<h1 align="center">WA Safe Work</h1>

<p align="center">Proteção de tela para o WhatsApp Web em ambientes compartilhados ou expostos: desfoca mensagens, nomes, prévias e mídias, esconde a lista de conversas e bloqueia a tela com uma cortina. 100% local.</p>

<p align="center">

[![build](https://github.com/magnogoulart/wa-safe-work/actions/workflows/build.yml/badge.svg)](https://github.com/magnogoulart/wa-safe-work/actions/workflows/build.yml) ![version](https://img.shields.io/badge/version-2.4.1-blue) ![license](https://img.shields.io/badge/license-all%20rights%20reserved-lightgrey) ![data collection](https://img.shields.io/badge/data%20collection-none-brightgreen)

[Read in English](README.md)

</p>

## Instalar

| Navegador | Loja |
| --- | --- |
| Firefox | [addons.mozilla.org](https://addons.mozilla.org/firefox/addon/wa-safe-work/) (em revisão) |
| Chrome | Chrome Web Store (em breve) |
| Edge | Edge Add-ons (em breve) |

![WA Safe Work](docs/images/screenshot.png)

## Funções

- Desfoca mensagens (o balão inteiro ou só o texto), mídias, nomes e prévias na lista de conversas, fotos de perfil, o cabeçalho da conversa e o campo de digitação. Passe o mouse para revelar.
- Presets: Máximo, Equilibrado, Só conversa e Apresentação.
- Modo foco: esconde a lista de conversas e deixa só a conversa aberta. Ela volta por um botão lateral, encostando o mouse na borda esquerda ou pelos dois.
- Cortina: cobre a tela na hora (Alt+Z), com PIN opcional.
- Desfoque total quando você sai da janela ou depois de um tempo sem uso.
- Segure Ctrl para revelar tudo enquanto a tecla estiver pressionada.

## Atalhos

| Teclas | Ação |
| --- | --- |
| `Alt+X` | liga e desliga o desfoque |
| `Alt+S` | modo foco (esconde ou mostra a lista de conversas) |
| `Alt+Z` | cortina (com PIN, só abre digitando o PIN) |
| `hold Ctrl` | revela tudo enquanto segura |

Os atalhos podem ser trocados em `chrome://extensions/shortcuts`, `edge://extensions/shortcuts` ou, no Firefox, `about:addons` > engrenagem > Gerenciar atalhos de extensões.

## Privacidade e permissões

Sem coleta de dados, sem servidor, sem análise de uso e sem requisições de rede feitas pela extensão. Ela atua só em web.whatsapp.com.

| Permissão | Para quê |
| --- | --- |
| `storage` | guarda suas configurações no seu dispositivo; o PIN opcional da cortina fica guardado só como hash SHA-256 |

Política completa: [PRIVACY.md](PRIVACY.md)

## Como funciona por dentro

- O desfoque é só CSS. O `build.py` gera o `content.css` a partir de grupos de seletores, uma regra por seletor: se o WhatsApp mudar um seletor, os outros continuam valendo.
- O script de conteúdo só liga e desliga classes no `<html>`. Ele nunca lê o texto das mensagens, os contatos ou as mídias.
- A cortina e o botão lateral do modo foco ficam num Shadow DOM, isolados dos estilos do próprio WhatsApp.
- O PIN passa por hash na Web Crypto API (SHA-256) antes de ser guardado.
- O script em segundo plano só cuida dos atalhos de teclado e do selo OFF/LOCK no ícone.

## Limites

- A cortina e o PIN são uma proteção visual. Quem tiver acesso ao computador pode desativar a extensão; bloqueie o computador (Win+L) ao sair.
- As notificações do Windows mostram o texto da mensagem. Desative a prévia nas configurações de notificação do WhatsApp.
- Esconder "online"/"digitando" e confirmação de leitura não está incluído de propósito: exigiria interceptar o tráfego do WhatsApp.

## Compilar a partir do código

Requer Python 3.10+ e Pillow.

```
pip install pillow
python3 build.py
```

Saída em `dist/`: `wa-safe-work.zip` (Chrome e Edge) e `wa-safe-work-firefox.zip` (Firefox). Para testar sem empacotar, carregue a pasta `dist/wa-safe-work` em `chrome://extensions` com o Modo do desenvolvedor ligado.

## Testes

240 verificações de ponta a ponta rodam no Chromium headless contra páginas simuladas, com Playwright.

```
pip install playwright pillow
python3 -m playwright install chromium
python3 build.py
sh tests/run_all.sh
```

Defina `CHROME_PATH` para usar outro Chromium. O Google Chrome oficial 137+ não carrega mais extensões sem pacote pela linha de comando; use o Chromium ou o Chrome for Testing.

| Teste | Cobre |
| --- | --- |
| `tests/run.py` | blur groups, presets, curtain and PIN on a mocked WhatsApp page |
| `tests/focus_test2.py` | focus mode layout, hidden dividers |
| `tests/focus_test3.py` | focus mode side button and hover modes |
| `tests/wa_fx_test.py` | popup effects |

## Estrutura

```
src/            extension code (content script, popup, background, defaults)
fx/             small shared UI effects module (popup only)
build.py        generates content.css and builds dist/ for Chrome/Edge and Firefox
tests/          end-to-end tests with a mocked WhatsApp Web page
docs/           LEIA-ME.md shipped inside the package, store images
```

## Versões

Cada Release do GitHub com a tag `vX.Y.Z` (a mesma versão do manifest) recebe os pacotes das lojas anexados automaticamente pelo GitHub Actions. Veja o [CHANGELOG.md](CHANGELOG.md).

## Licença

Copyright (c) 2026 Magno Goulart. Todos os direitos reservados. O código é público para que qualquer pessoa confira o que a extensão faz; ele não pode ser copiado nem redistribuído. Veja o [LICENSE](LICENSE).

## Contato

wasafework@magnogl.com · [issues](https://github.com/magnogoulart/wa-safe-work/issues)
