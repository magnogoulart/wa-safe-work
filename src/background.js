// Service worker: so atalhos de teclado e o selo "OFF" no icone. Sem rede.
if (typeof importScripts === "function" && !self.WPB) importScripts("defaults.js"); // Firefox carrega via manifest
const { DEFAULTS } = self.WPB;

chrome.runtime.onInstalled.addListener(async () => {
  const cur = await chrome.storage.local.get(null);
  await chrome.storage.local.set({ ...DEFAULTS, ...cur });
  badge();
});
chrome.runtime.onStartup.addListener(badge);

chrome.commands.onCommand.addListener(async (cmd) => {
  const s = await chrome.storage.local.get(DEFAULTS);
  if (cmd === "toggle-blur") {
    await chrome.storage.local.set({ enabled: !s.enabled });
  } else if (cmd === "focus") {
    await chrome.storage.local.set({ focus: !s.focus });
  } else if (cmd === "curtain") {
    // Com PIN definido, o atalho so ativa; desbloquear exige o PIN.
    if (!s.curtain) await chrome.storage.local.set({ curtain: true });
    else if (!s.pinHash) await chrome.storage.local.set({ curtain: false });
  }
});

chrome.storage.onChanged.addListener((ch, area) => {
  if (area === "local" && ("enabled" in ch || "curtain" in ch)) badge();
});

async function badge() {
  const s = await chrome.storage.local.get(DEFAULTS);
  const text = s.curtain ? "LOCK" : s.enabled ? "" : "OFF";
  await chrome.action.setBadgeText({ text });
  await chrome.action.setBadgeBackgroundColor({ color: s.curtain ? "__ACCENT__" : "#B42318" });
}
