// Events page: loads events from /api/events.php and handles registration via /api/register.php
(() => {
  const app = document.getElementById('events-app'); if (!app) return;
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const day = d => new Date(d + 'T00:00:00');
  const long = d => day(d).toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  const CH = 'https://whatsapp.com/channel/0029VafxGKX6RGJH05H85110';

  function card(e) {
    const full = e.left === 0;
    const seatsLine = e.seats ? `<li><b>Seats:</b> ${e.seats}${e.left !== null && e.left <= 5 && !full ? `<span class="left">Only ${e.left} left</span>` : ''}${full ? '<span class="left">Full</span>' : ''}</li>` : '';
    const opts = Array.from({ length: Math.min(4, e.left === null ? 4 : Math.max(1, e.left)) }, (_, i) => `<option value="${i + 1}">${i + 1} seat${i ? 's' : ''}</option>`).join('');
    return `<article class="ev reveal in" id="e-${esc(e.id)}" data-id="${esc(e.id)}">
      <div class="dt"><b>${day(e.date).getDate()}</b><span>${day(e.date).toLocaleDateString('en-IN', { month: 'short' })}</span></div>
      <div><span class="tg">${esc(e.type)}</span><h3>${esc(e.title)}</h3>
      <ul class="meta"><li><b>When:</b> ${esc(long(e.date))}${e.time ? ', ' + esc(e.time) : ''}</li><li><b>Where:</b> ${esc(e.place)}</li>${e.fee ? `<li><b>Fee:</b> ${esc(e.fee)}</li>` : ''}${seatsLine}</ul>
      ${e.description ? `<p class="desc">${esc(e.description)}</p>` : ''}
      ${full ? '<p><b>This event is full.</b> Join our WhatsApp Channel to hear about the next one.</p>' : `<button type="button" class="btn small reg">Register</button>
      <form novalidate><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <input name="name" placeholder="Your name" autocomplete="name" required><input name="phone" placeholder="Phone number" inputmode="tel" autocomplete="tel" required>
        <select name="seats" aria-label="Seats">${opts}</select>
        <button type="submit" class="btn full">Confirm registration</button><p class="msg" role="status"></p></form>`}
      </div></article>`;
  }

  function render(d) {
    let h = '';
    if (d.upcoming.length) h += d.upcoming.map(card).join('');
    else h += `<div class="noev"><h3>No events right now</h3><p>We announce new seminars, classes and special days on our WhatsApp Channel. Join to hear first.</p><p><a class="btn" href="${CH}" target="_blank" rel="noopener">Join the Channel</a></p></div>`;
    if (d.past.length) h += `<div class="pastev"><h3>Past events</h3><ul>${d.past.map(p => `<li>${esc(p.title)} · ${esc(long(p.date))}</li>`).join('')}</ul></div>`;
    app.innerHTML = h;
    const hash = location.hash.match(/^#e-([a-f0-9]+)$/);
    if (hash) { const el = document.getElementById('e-' + hash[1]); if (el) { el.classList.add('open'); el.scrollIntoView({ block: 'center' }); } }
  }

  app.addEventListener('click', e => {
    const b = e.target.closest('.reg'); if (!b) return;
    const ev = b.closest('.ev'); ev.classList.toggle('open');
    if (ev.classList.contains('open')) ev.querySelector('input[name=name]').focus();
  });

  app.addEventListener('submit', async e => {
    e.preventDefault();
    const f = e.target, ev = f.closest('.ev'), msg = f.querySelector('.msg'), btn = f.querySelector('button[type=submit]');
    const name = f.name.value.trim(), phone = f.phone.value.trim();
    msg.className = 'msg';
    if (name.length < 2) { msg.textContent = 'Please enter your name.'; msg.classList.add('err'); return; }
    if (!/^\+?[0-9 \-]{10,15}$/.test(phone)) { msg.textContent = 'Please enter a valid phone number.'; msg.classList.add('err'); return; }
    btn.disabled = true; msg.textContent = 'Sending...';
    try {
      const r = await fetch('/api/register.php', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ event_id: ev.dataset.id, name, phone, seats: f.seats.value, website: f.website.value }) });
      const j = await r.json().catch(() => ({}));
      if (j.ok) {
        msg.textContent = j.already ? 'You are already registered with this number. See you there!' : 'You are registered. We will call you to confirm.';
        msg.classList.add('ok'); f.reset(); if (window.qsaTrack) window.qsaTrack('enquiry');
      } else { msg.textContent = j.error || 'Something went wrong. Please call us.'; msg.classList.add('err'); btn.disabled = false; }
    } catch (_) { msg.textContent = 'Could not send. Please call us on +91 96486 76976.'; msg.classList.add('err'); btn.disabled = false; }
  });

  fetch('/api/events.php', { cache: 'no-store' }).then(r => r.json()).then(render)
    .catch(() => { app.innerHTML = '<p class="center">Could not load events. Please call us on +91 96486 76976.</p>'; });
})();
