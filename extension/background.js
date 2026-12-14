// Clicking the toolbar icon opens the side panel (no data leaves the browser).
chrome.runtime.onInstalled.addListener(() => {
  chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true });
});
