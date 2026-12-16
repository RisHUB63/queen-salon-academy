(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Preloader
  const hide = () => document.body.classList.remove('loading');
  // Show the page as soon as the first hero photo is ready (not after everything loads)
  const first = new Image(); first.onload = first.onerror = () => setTimeout(hide, 250);
  first.src = '/img/gallery/hero-1.jpg';
  setTimeout(hide, 1600); // safety
  // Load the other hero photos only after the page has finished loading
  window.addEventListener('load', () => document.querySelectorAll('.slide[data-img]').forEach(el => el.style.setProperty('--img', `url('${el.dataset.img}')`)));

  // Nav: solid on scroll, progress bar
  const nav = $('#nav'), bar = $('#progress');
  const onScroll = () => {
    nav.classList.toggle('solid', scrollY > 50);
    const h = document.documentElement;
    bar.style.width = (scrollY / (h.scrollHeight - innerHeight || 1) * 100) + '%';
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // Mobile menu
  const burger = $('#burger');
  const setMenu = open => { document.body.classList.toggle('menu-open', open); burger.setAttribute('aria-expanded', open); };
  burger.addEventListener('click', () => setMenu(!document.body.classList.contains('menu-open')));
  $$('#menu a').forEach(a => a.addEventListener('click', () => setMenu(false)));

  // Hero slider
  const slides = $$('.slide'); let si = 0;
  if (slides.length > 1) setInterval(() => {
    slides[si].classList.remove('on'); si = (si + 1) % slides.length; slides[si].classList.add('on');
  }, 6500);

  // Hero text stagger
  $$('.hero .reveal').forEach((el, i) => el.style.setProperty('--i', 300 + i * 160));

  // Reveal on scroll
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: .12, rootMargin: '0px 0px -6% 0px' });
  $$('.reveal').forEach(el => io.observe(el));

  // Count-up stats
  const cio = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; cio.unobserve(e.target);
    const el = e.target, to = parseFloat(el.dataset.count), dec = +el.dataset.dec || 0;
    if (reduce) return;
    const t0 = performance.now(), d = 1400;
    const tick = t => { const p = Math.min((t - t0) / d, 1), v = to * (1 - Math.pow(1 - p, 3));
      el.textContent = (el.dataset.comma ? Math.round(v).toLocaleString('en-IN') : v.toFixed(dec)) + (p < 1 ? '' : el.dataset.suffix || ''); if (p < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }), { threshold: .6 });
  $$('[data-count]').forEach(el => cio.observe(el));

  // Hero parallax
  const heroText = $('.hero-text');
  if (!reduce) addEventListener('scroll', () => {
    if (scrollY < innerHeight) { heroText.style.transform = `translateY(${scrollY * .25}px)`; heroText.style.opacity = 1 - scrollY / (innerHeight * .9); }
  }, { passive: true });

  // Real Google reviews (public, attributed; text kept as written by the reviewer)
  const reviews = [
    ['Ruchi Yadav', 'Naubasta', 5, 'Varsha ji did an amazing job. The haircut was very good, I got it exactly as I wanted. Both her work and behaviour are truly appreciable. Highly recommended.'],
    ['Kiran Devi', 'Naubasta', 5, 'I got my bridal makeup and pre-bridal service done from here, it is very good, the staff here is very nice and madam too, you must come once.'],
    ['Raj Raj', 'Krishna Nagar', 5, 'Found this on Google randomly and it turned out exceptionally satisfying. Thank you so much for the beautiful makeup and hairstyle. Everyone is customer friendly and listens to the customer\'s needs properly.'],
    ['Pratigya Shukla', 'Naubasta', 5, 'Excellent service and amazing experience! The staff is very polite and professional. Highly recommended!'],
    ['Shristi Awasthi', 'Krishna Nagar', 5, 'Excellent work and make up done by Queen\'s beauty salon. I loved the makeup and staff.'],
    ['Rakhi Pal', 'Naubasta', 4, 'I had an amazing experience at Queen\'s salon!! The ambiance was clean, relaxing and beautiful.'],
    ['priya singh', 'Naubasta', 5, 'Got the hair cut and style from the salon, it was totally worth it. Professional staff and good service.'],
    ['Preeti Vishwakarma', 'Krishna Nagar', 5, 'Service is very good... staff is also very supportive.'],
  ];
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const track = $('#reviewTrack'), dots = $('#dots');
  track.innerHTML = reviews.map(([n, b, r, t]) => `
    <div class="slide-r"><div class="rcard">
      <div class="stars" aria-label="${r} out of 5">${'★'.repeat(r)}${'☆'.repeat(5 - r)}</div>
      <blockquote>“${esc(t)}”</blockquote>
      <footer><b>${esc(n)}</b><span>Google · ${esc(b)}</span></footer>
    </div></div>`).join('');

  let per = 3, page = 0, timer;
  const pages = () => Math.ceil(reviews.length / per);
  const calcPer = () => per = innerWidth <= 760 ? 1 : innerWidth <= 1000 ? 2 : 3;
  const go = p => {
    page = (p + pages()) % pages();
    track.style.transform = `translateX(-${Math.min(page * per, reviews.length - per) * (100 / per)}%)`;
    $$('button', dots).forEach((b, i) => b.classList.toggle('on', i === page));
  };
  const build = () => {
    calcPer(); dots.innerHTML = Array.from({ length: pages() }, (_, i) => `<button aria-label="Reviews page ${i + 1}"></button>`).join('');
    $$('button', dots).forEach((b, i) => b.addEventListener('click', () => { go(i); restart(); }));
    go(0);
  };
  const restart = () => { clearInterval(timer); if (!reduce) timer = setInterval(() => go(page + 1), 6000); };
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(build, 200); });
  build(); restart();
  const car = $('#carousel'); car.addEventListener('mouseenter', () => clearInterval(timer)); car.addEventListener('mouseleave', restart);
  let sx = 0;
  car.addEventListener('touchstart', e => sx = e.touches[0].clientX, { passive: true });
  car.addEventListener('touchend', e => { const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) { go(page + (dx < 0 ? 1 : -1)); restart(); } });

  // Gallery lightbox
  const lb = $('#lightbox'), lbImg = $('img', lb), allFigs = $$('#gallery-grid figure'); let li = 0;
  const vis = () => allFigs.filter(f => f.offsetParent !== null); let figs = vis();
  const show = i => { li = (i + figs.length) % figs.length; lbImg.style.opacity = 0;
    setTimeout(() => { lbImg.src = figs[li].dataset.full; lbImg.alt = $('img', figs[li]).alt; lbImg.style.opacity = 1; }, 150); };
  const openLb = i => { show(i); lb.classList.add('open'); lb.setAttribute('aria-hidden', 'false'); document.body.style.overflow = 'hidden'; };
  const closeLb = () => { lb.classList.remove('open'); lb.setAttribute('aria-hidden', 'true'); document.body.style.overflow = ''; };
  allFigs.forEach(f => f.addEventListener('click', () => { figs = vis(); openLb(figs.indexOf(f)); }));
  $('.lb-close', lb).addEventListener('click', closeLb);
  $('.prev', lb).addEventListener('click', () => show(li - 1));
  $('.next', lb).addEventListener('click', () => show(li + 1));
  lb.addEventListener('click', e => { if (e.target === lb) closeLb(); });
  addEventListener('keydown', e => { if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') closeLb(); if (e.key === 'ArrowLeft') show(li - 1); if (e.key === 'ArrowRight') show(li + 1); });

  $('#yr').textContent = new Date().getFullYear();

  // ---- Enquiry forms: tabs, elegant dropdowns, submit ----
  const IC = {
    brush: '<path d="M9 3h6v6H9zM8 9h8v4H8zM7 13h10v8H7z"/>',
    sparkle: '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9zM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',
    drop: '<path d="M12 3s6 6.4 6 11a6 6 0 0 1-12 0c0-4.6 6-11 6-11z"/>',
    home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    book: '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3zM5 17a3 3 0 0 1 3-3h11"/>',
    briefcase: '<path d="M4 8h16v11H4zM9 8V5h6v3M4 13h16"/>',
    cap: '<path d="M2 9l10-5 10 5-10 5zM6 11.5V16c0 1.5 3 3 6 3s6-1.5 6-3v-4.5"/>'
  };
  const icon = k => k && IC[k] ? `<span class="ic"><svg viewBox="0 0 24 24" aria-hidden="true">${IC[k]}</svg></span>` : '';
  const setVal = (el, v) => { el.value = v; el.dispatchEvent(new Event('change')); };
  const forms = $$('form.enq'), tabsEl = $('.tabs'), tabBtns = $$('.tabs [role=tab]');

  const setTab = name => {
    tabBtns.forEach(b => { const on = b.dataset.tab === name; b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1; });
    tabsEl.dataset.active = name;
    forms.forEach(f => { f.hidden = f.dataset.tab !== name; });
  };
  tabBtns.forEach((b, i) => {
    b.addEventListener('click', () => setTab(b.dataset.tab));
    b.addEventListener('keydown', e => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      const n = tabBtns[(i + (e.key === 'ArrowRight' ? 1 : tabBtns.length - 1)) % tabBtns.length];
      setTab(n.dataset.tab); n.focus();
    });
  });
  // Buttons elsewhere on the page can open a tab (and preselect an option)
  $$('[data-open]').forEach(a => a.addEventListener('click', () => {
    setTab(a.dataset.open);
    if (a.dataset.pick) { const f = $('form.enq[data-tab="' + a.dataset.open + '"]'); setVal(f.elements.purpose || f.elements.service, a.dataset.pick); }
  }));

  // Arriving from another page via /#book or /#learn: open the right tab, then re-align once images have loaded
  if (location.hash === '#learn') setTab('learn');
  if (location.hash === '#book' || location.hash === '#learn') {
    const go = () => $('#book').scrollIntoView();
    const settle = () => { setTimeout(go, 1500); setTimeout(go, 3200); };
    document.readyState === 'complete' ? settle() : addEventListener('load', settle);
  }

  // Elegant dropdowns: the native <select> keeps the value, a styled list replaces the browser popup
  let openCs = null;
  const closeCs = () => { if (openCs) { openCs.wrap.classList.remove('open'); openCs.btn.setAttribute('aria-expanded', 'false'); openCs = null; } };
  addEventListener('pointerdown', e => { if (openCs && !openCs.wrap.contains(e.target)) closeCs(); });
  addEventListener('keydown', e => { if (e.key === 'Escape') closeCs(); });
  const syncs = new Map();
  $$('form.enq select').forEach((sel, n) => {
    const wrap = document.createElement('div'); wrap.className = 'cs';
    sel.parentNode.insertBefore(wrap, sel); wrap.appendChild(sel);
    sel.classList.add('native'); sel.tabIndex = -1; sel.setAttribute('aria-hidden', 'true');
    const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'cs-btn';
    btn.setAttribute('aria-haspopup', 'listbox'); btn.setAttribute('aria-expanded', 'false');
    const lbl = wrap.parentNode.querySelector('.lbl'); if (lbl) { lbl.id = 'csl' + n; btn.setAttribute('aria-labelledby', 'csl' + n); }
    const list = document.createElement('ul'); list.className = 'cs-list'; list.setAttribute('role', 'listbox');
    wrap.append(btn, list);
    const items = [...sel.options].filter(o => o.value !== '').map((o, i) => {
      const li = document.createElement('li'); li.setAttribute('role', 'option'); li.dataset.v = o.value; li.style.setProperty('--i', i);
      li.innerHTML = icon(o.dataset.ic) + `<span class="tx"><b>${o.text}</b>${o.dataset.d ? `<small>${o.dataset.d}</small>` : ''}</span>`;
      list.appendChild(li); return li; });
    let act = -1;
    const mark = i => { act = i; items.forEach((li, k) => li.classList.toggle('act', k === i)); if (items[i]) items[i].scrollIntoView({ block: 'nearest' }); };
    const render = () => {
      const o = sel.selectedOptions[0], has = o && o.value !== '';
      btn.classList.toggle('ph', !has);
      btn.innerHTML = (has ? icon(o.dataset.ic) : '') + `<span class="tx1">${o ? o.text : ''}</span>`;
      items.forEach(li => li.setAttribute('aria-selected', String(has && li.dataset.v === sel.value)));
    };
    const open = () => {
      closeCs();
      const r = btn.getBoundingClientRect(); wrap.classList.toggle('up', innerHeight - r.bottom < 380 && r.top > 380);
      wrap.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); openCs = { wrap, btn };
      mark(Math.max(0, items.findIndex(li => li.dataset.v === sel.value)));
    };
    const choose = i => { setVal(sel, items[i].dataset.v); closeCs(); btn.focus(); };
    btn.addEventListener('click', () => wrap.classList.contains('open') ? closeCs() : open());
    list.addEventListener('click', e => { const li = e.target.closest('li'); if (li) choose(items.indexOf(li)); });
    list.addEventListener('mousemove', e => { const li = e.target.closest('li'); if (li) mark(items.indexOf(li)); });
    btn.addEventListener('keydown', e => {
      const isOpen = wrap.classList.contains('open');
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (!isOpen) open(); else mark((act + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length); }
      else if (e.key === 'Home' && isOpen) { e.preventDefault(); mark(0); }
      else if (e.key === 'End' && isOpen) { e.preventDefault(); mark(items.length - 1); }
      else if ((e.key === 'Enter' || e.key === ' ') && isOpen) { e.preventDefault(); choose(act); }
      else if (e.key === 'Tab') closeCs();
    });
    sel.addEventListener('change', render); render();
    const f = sel.form; syncs.set(f, [...(syncs.get(f) || []), render]);
  });

  // Submit (both forms use the same endpoint; "type" tells the server which one it is)
  const today = new Date().toISOString().split('T')[0];
  forms.forEach(form => {
    const msg = $('.formMsg', form), btn = $('button[type=submit]', form);
    if (form.elements.date) form.elements.date.min = today;
    form.addEventListener('reset', () => setTimeout(() => (syncs.get(form) || []).forEach(f => f())));
    form.addEventListener('submit', async e => {
      e.preventDefault();
      msg.className = 'formMsg'; msg.textContent = 'Sending…'; btn.disabled = true;
      try {
        const body = Object.fromEntries(new FormData(form)); body.type = form.dataset.type;
        const res = await fetch('/api/book.php', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
        const out = await res.json();
        if (!out.ok) throw new Error(out.error);
        msg.className = 'formMsg ok';
        msg.textContent = form.dataset.type === 'learning' ? 'Thank you! Our academy team will call you about your enquiry.' : 'Thank you! Our team will contact you shortly.';
        form.reset();
        if (window.qsaTrack) window.qsaTrack('enquiry');
      } catch (err) {
        msg.className = 'formMsg err'; msg.textContent = err.message || 'Something went wrong. Please call +91 96486 76976.';
      } finally { btn.disabled = false; }
    });
  });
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
