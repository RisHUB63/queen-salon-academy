(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const tiles = $$('.g');
  if (!tiles.length) return;

  const shown = () => tiles.filter(t => !t.hidden && getComputedStyle(t).display !== 'none');

  // ---------- Viewer ----------
  const IG_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor"/></svg>';
  const root = document.createElement('div');
  root.className = 'glb'; root.hidden = true; root.setAttribute('role', 'dialog'); root.setAttribute('aria-modal', 'true'); root.setAttribute('aria-label', 'Photo viewer');
  root.innerHTML = `
    <div class="glb-top">
      <span class="glb-count" aria-live="polite"></span>
      <div class="glb-actions">
        <a class="glb-ig" target="_blank" rel="noopener" hidden>${IG_SVG}<span>View on Instagram</span></a>
        <button type="button" class="glb-fs" aria-label="Full screen" hidden><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>
        <button type="button" class="glb-close" aria-label="Close">×</button>
      </div>
    </div>
    <button type="button" class="glb-nav prev" aria-label="Previous photo">‹</button>
    <figure class="glb-stage"><img alt=""><figcaption></figcaption></figure>
    <button type="button" class="glb-nav next" aria-label="Next photo">›</button>`;
  document.body.appendChild(root);

  const img = $('img', root), cap = $('figcaption', root), count = $('.glb-count', root);
  const igLink = $('.glb-ig', root), fsBtn = $('.glb-fs', root);
  let list = [], idx = 0, opener = null;

  const visible = shown;
  const preload = i => { const t = list[(i + list.length) % list.length]; if (t) new Image().src = t.dataset.full; };

  const show = i => {
    idx = (i + list.length) % list.length;
    const t = list[idx];
    root.classList.add('swap');
    setTimeout(() => {
      img.src = t.dataset.full; img.alt = $('img', t).alt;
      cap.textContent = t.dataset.cap || '';
      count.textContent = (idx + 1) + ' / ' + list.length;
      if (t.dataset.ig) { igLink.href = t.dataset.ig; igLink.hidden = false; } else { igLink.hidden = true; igLink.removeAttribute('href'); }
      root.classList.remove('swap');
    }, 120);
    preload(idx + 1); preload(idx - 1);
  };

  const open = t => {
    list = visible(); idx = Math.max(0, list.indexOf(t)); opener = document.activeElement;
    root.hidden = false; document.body.classList.add('noscroll');
    requestAnimationFrame(() => root.classList.add('open'));
    fsBtn.hidden = !document.fullscreenEnabled;
    img.src = list[idx].dataset.full; img.alt = $('img', list[idx]).alt;
    cap.textContent = list[idx].dataset.cap || '';
    count.textContent = (idx + 1) + ' / ' + list.length;
    const ig = list[idx].dataset.ig; igLink.hidden = !ig; if (ig) igLink.href = ig;
    $('.glb-close', root).focus(); preload(idx + 1); preload(idx - 1);
  };
  const close = () => {
    if (document.fullscreenElement) document.exitFullscreen();
    root.classList.remove('open'); document.body.classList.remove('noscroll');
    setTimeout(() => { root.hidden = true; img.removeAttribute('src'); }, 250);
    if (opener) opener.focus();
  };

  tiles.forEach(t => $('.open', t).addEventListener('click', () => open(t)));
  $('.glb-close', root).addEventListener('click', close);
  $('.prev', root).addEventListener('click', () => show(idx - 1));
  $('.next', root).addEventListener('click', () => show(idx + 1));
  root.addEventListener('click', e => { if (e.target === root || e.target.classList.contains('glb-stage')) close(); });

  fsBtn.addEventListener('click', () => { document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen().catch(() => {}); });

  addEventListener('keydown', e => {
    if (root.hidden) return;
    if (e.key === 'Escape' && !document.fullscreenElement) close();
    else if (e.key === 'ArrowLeft') show(idx - 1);
    else if (e.key === 'ArrowRight') show(idx + 1);
    else if (e.key === 'Tab') { // keep focus inside the viewer
      const f = $$('button:not([hidden]),a[href]:not([hidden])', root);
      const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  // swipe left / right on touch screens
  let sx = null, sy = 0;
  root.addEventListener('touchstart', e => { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
  root.addEventListener('touchend', e => {
    if (sx === null) return;
    const dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) show(idx + (dx < 0 ? 1 : -1));
    sx = null;
  }, { passive: true });
})();
