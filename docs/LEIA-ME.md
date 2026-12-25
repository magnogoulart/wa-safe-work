# WA Safe Work 2.2

Extensão pessoal para desfocar o WhatsApp Web em mesas expostas. Ela roda 100% local: pede só a permissão `storage`, só atua em `web.whatsapp.com` e não faz chamadas de rede.

## Instalar
1. Extraia esta pasta para um local fixo, por exemplo `C:\Extensoes\wa-safe-work`.
2. Abra `chrome://extensions` (ou `edge://extensions`) e ative o Modo do desenvolvedor.
3. Clique em "Carregar sem compactação" e selecione a pasta.
4. Recarregue o WhatsApp Web (F5).
5. Fixe o ícone na barra para ter acesso rápido.

Para atualizar, substitua os arquivos e clique em "Recarregar" no card da extensão.

## Atalhos (mude em chrome://extensions/shortcuts)
- Alt+X: liga e desliga o desfoque
- Alt+S: modo foco (esconde ou mostra a barra de conversas)
- Alt+Z: ativa a cortina (com PIN, só sai digitando o PIN)
- Segurar Ctrl: revela tudo enquanto a tecla estiver pressionada (configurável)

## Modo foco
Esconde a barra de conversas e deixa só a conversa aberta, ocupando a largura toda. A barra volta deslizando por cima da conversa quando você encosta o mouse na borda esquerda da janela (incluindo a coluna de ícones) e some de novo quando você leva o mouse de volta para a conversa ou escolhe outro contato. Enquanto você digita na busca de conversas, ela fica aberta. Sem nenhuma conversa aberta, a barra aparece normalmente. Liga e desliga no popup ou com Alt+S.

## Arquivos
- `content.css`: todos os seletores, agrupados por opção. Se o WhatsApp mudar o layout e algo parar de desfocar, é aqui que se ajusta.
- `content.js`: liga e desliga classes, cuida da inatividade, da cortina e do título da aba.
- `popup.*`: tela de opções. `background.js`: atalhos e selo OFF/LOCK no ícone.
- `defaults.js`: valores padrão e presets.

## Limites
- A cortina e o PIN são proteção visual. Quem tiver acesso ao PC pode desativar a extensão. Para se ausentar da mesa, use Win+L.
- Se esquecer o PIN: remova a extensão em chrome://extensions e carregue a pasta de novo (isso apaga as configurações e o PIN).
- As notificações do Windows mostram o texto da mensagem. Para evitar, desative a prévia nas configurações de notificação do WhatsApp.
- Esconder "online"/"digitando" e confirmação de leitura não está incluído de propósito: exige interceptar o tráfego do WhatsApp. Use as opções nativas em Configurações > Privacidade.
