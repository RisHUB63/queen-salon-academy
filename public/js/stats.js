// Visit counter: sends a tiny anonymous ping to our own server (see api/hit.php). No cookies.
(() => {
  if (navigator.doNotTrack === '1') return;
  const send = o => {
    const b = JSON.stringify(o);
    try { if (navigator.sendBeacon && navigator.sendBeacon('/api/hit.php', b)) return; } catch (e) {}
    fetch('/api/hit.php', { method: 'POST', body: b, keepalive: true }).catch(() => {});
  };
  const q = new URLSearchParams(location.search);
  send({ k: 'v', p: location.pathname, r: document.referrer, u: q.get('utm_source') || '', w: innerWidth });
  window.qsaTrack = e => send({ k: 'e', e, p: location.pathname });
  document.addEventListener('click', ev => {
    const a = ev.target.closest && ev.target.closest('a[href]'); if (!a) return;
    const h = a.getAttribute('href') || '';
    if (h.startsWith('tel:')) window.qsaTrack('call');
    else if (/wa\.me|whatsapp/i.test(h)) window.qsaTrack('whatsapp');
    else if (/instagram\.com/i.test(h)) window.qsaTrack('instagram');
    else if (/google\.[a-z.]+\/maps|maps\.app\.goo\.gl|goo\.gl\/maps/i.test(h)) window.qsaTrack('directions');
  });
})();
