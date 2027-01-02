// Use the device calendar only. Leave the reminder hidden until the date is known.
(() => {
  'use strict';
  const reminder = document.getElementById('friday-reminder');
  const byDay = {4: 'thursday', 5: 'friday'};
  let timer;
  function refresh() {
    clearTimeout(timer);
    const now = new Date();
    const state = byDay[now.getDay()];
    for (const item of reminder.querySelectorAll('[data-friday-state]')) {
      item.hidden = item.dataset.fridayState !== state;
    }
    reminder.hidden = !state;
    const midnight = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
    timer = setTimeout(refresh, Math.max(1000, midnight - now));
  }
  refresh();
  addEventListener('pageshow', refresh);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) refresh();
  });

  // Browsers without an install prompt keep the manual instructions.
  const button = document.getElementById('install-button');
  let offer;
  function clearOffer() {
    offer = null;
    button.hidden = true;
  }
  addEventListener('beforeinstallprompt', event => {
    if (typeof event.prompt !== 'function') return;
    event.preventDefault();
    offer = event;
    button.hidden = false;
  });
  addEventListener('appinstalled', clearOffer);
  addEventListener('pagehide', clearOffer);
  button.addEventListener('click', async () => {
    if (!offer) return;
    const pending = offer;
    clearOffer();
    try {
      await pending.prompt();
    } catch {
      // Permissions or browser state may have changed since the offer.
      document.getElementById('install-guide').focus();
    }
  });
})();
