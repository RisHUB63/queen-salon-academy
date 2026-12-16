(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const bar = $('#progress');
  const onScroll = () => { const h = document.documentElement; bar.style.width = (scrollY / (h.scrollHeight - innerHeight || 1) * 100) + '%'; };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  const burger = $('#burger');
  const setMenu = open => { document.body.classList.toggle('menu-open', open); burger.setAttribute('aria-expanded', open); };
  burger.addEventListener('click', () => setMenu(!document.body.classList.contains('menu-open')));
  $$('#menu a').forEach(a => a.addEventListener('click', () => setMenu(false)));

  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: .12, rootMargin: '0px 0px -6% 0px' });
  $$('.reveal').forEach(el => io.observe(el));

  $('#yr').textContent = new Date().getFullYear();
})();

// Nav "More" dropdown: opens on click/tap (and on hover via CSS), closes on outside click or Escape
(() => {
  const w = document.querySelector('.more'); if (!w) return;
  const b = w.querySelector('.more-btn');
  const set = o => { w.classList.toggle('open', o); b.setAttribute('aria-expanded', o); };
  b.addEventListener('click', e => { e.stopPropagation(); set(!w.classList.contains('open')); });
  document.addEventListener('click', e => { if (!w.contains(e.target)) set(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });
})();
