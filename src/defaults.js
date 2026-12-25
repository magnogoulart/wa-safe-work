// Configuracoes padrao e presets. Compartilhado por content script, popup e background.
// Tudo fica em chrome.storage.local (nunca sync, nada sai da maquina).
self.WPB = {
  DEFAULTS: {
    enabled: true,

    // O que desfocar
    msgs: true,          // mensagens da conversa aberta
    msgMode: "bubble",   // "bubble" = bolha inteira | "text" = so o texto
    media: true,         // fotos, videos, figurinhas, GIFs, previas de link
    lname: true,         // nomes na lista de conversas
    lprev: true,         // previa da ultima mensagem na lista
    lall: false,         // linha inteira da lista (modo robusto)
    photos: true,        // fotos de perfil em qualquer lugar
    header: true,        // cabecalho da conversa aberta (nome, foto, status)
    input: false,        // campo de digitacao
    panels: false,       // janelas pop-up e visualizador de midia

    // Modo foco
    focus: false,        // esconde a barra de conversas (Alt+S liga/desliga)
    focusReveal: "button", // como a barra volta: "button" | "hover" | "both"

    // Como revelar
    hover: true,         // revelar ao passar o mouse
    delay: 150,          // atraso (ms) antes de revelar no hover
    typing: true,        // campo de digitacao aparece enquanto voce digita
    peekKey: "Control",  // segurar tecla revela tudo: "" | "Control" | "Shift"
    gray: false,         // preto e branco junto com o desfoque

    // Intensidade
    blur: 8,             // px, textos e listas
    blurMedia: 14,       // px, midias

    // Protecao automatica
    away: true,          // desfoca tudo quando mouse/foco sai do WhatsApp
    idle: 60,            // segundos sem atividade (0 = desligado)
    idleAction: "blur",  // "blur" | "curtain"

    // Extras
    titleCount: true,    // remove "(3)" do titulo da aba

    // Cortina
    curtain: false,
    pinHash: ""
  },

  PRESETS: {
    maximo: {
      msgs: true, msgMode: "bubble", media: true, lname: true, lprev: true, lall: true,
      photos: true, header: true, input: true, panels: true,
      hover: true, delay: 300, typing: true, gray: true,
      blur: 10, blurMedia: 18, away: true, idle: 30, idleAction: "blur", titleCount: true
    },
    equilibrado: {
      msgs: true, msgMode: "bubble", media: true, lname: true, lprev: true, lall: false,
      photos: true, header: true, input: false, panels: false,
      hover: true, delay: 150, typing: true, gray: false,
      blur: 8, blurMedia: 14, away: true, idle: 60, idleAction: "blur", titleCount: true
    },
    conversa: {
      msgs: true, msgMode: "text", media: true, lname: false, lprev: true, lall: false,
      photos: false, header: false, input: false, panels: false,
      hover: true, delay: 100, typing: true, gray: false,
      blur: 7, blurMedia: 12, away: false, idle: 0, idleAction: "blur", titleCount: false
    },
    apresentacao: {
      msgs: true, msgMode: "bubble", media: true, lname: true, lprev: true, lall: true,
      photos: true, header: true, input: true, panels: true,
      hover: false, delay: 0, typing: false, gray: true,
      blur: 12, blurMedia: 20, away: false, idle: 0, idleAction: "blur", titleCount: true
    }
  },

  async hashPin(pin) {
    const data = new TextEncoder().encode("wpb-v2:" + pin);
    const buf = await crypto.subtle.digest("SHA-256", data);
    return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
  }
};
