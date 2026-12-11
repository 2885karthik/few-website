/* Apratim Phadke portfolio: progressive enhancement only.
   Every link and section works without this file. */
(() => {
  const doc = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  /* ---------- nav: scrolled state, mobile toggle, active section */
  const nav = $('[data-nav]');
  const onScroll = () => nav && nav.classList.toggle('scrolled', scrollY > 8);
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const toggle = $('.nav-toggle');
  const menu = $('#nav-menu');
  if (toggle && menu) {
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') !== 'true';
      toggle.setAttribute('aria-expanded', String(open));
      menu.classList.toggle('open', open);
      toggle.textContent = open ? 'Close' : 'Menu';
    });
    $$('a', menu).forEach(a => a.addEventListener('click', () => {
      toggle.setAttribute('aria-expanded', 'false');
      menu.classList.remove('open');
      toggle.textContent = 'Menu';
    }));
  }

  const navLinks = $$('.nav-menu ul a').filter(a => a.hash);
  const secs = navLinks.map(a => document.getElementById(a.hash.slice(1))).filter(Boolean);
  if (secs.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (en.isIntersecting) {
          navLinks.forEach(a => a.classList.toggle('on', a.hash === '#' + en.target.id));
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    secs.forEach(s => io.observe(s));
  }

  /* ---------- scroll reveals */
  const revs = $$('.reveal');
  if (!reduce && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries, obs) => {
      entries.forEach(en => {
        if (en.isIntersecting) { en.target.classList.add('in'); obs.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    revs.forEach(r => io.observe(r));
  } else {
    revs.forEach(r => r.classList.add('in'));
  }

  /* ---------- pointer tilt + parallax (cards, panels, hero) */
  if (finePointer && !reduce) {
    const tilt = (el, max) => {
      let raf = 0;
      el.addEventListener('pointermove', ev => {
        const r = el.getBoundingClientRect();
        const x = (ev.clientX - r.left) / r.width - 0.5;
        const y = (ev.clientY - r.top) / r.height - 0.5;
        cancelAnimationFrame(raf);
        raf = requestAnimationFrame(() => {
          el.style.setProperty('--ry', (x * max).toFixed(2) + 'deg');
          el.style.setProperty('--rx', (-y * max).toFixed(2) + 'deg');
          el.style.setProperty('--mx', x.toFixed(3));
          el.style.setProperty('--my', y.toFixed(3));
        });
      });
      el.addEventListener('pointerleave', () => {
        cancelAnimationFrame(raf);
        ['--rx', '--ry', '--mx', '--my'].forEach(p => el.style.removeProperty(p));
      });
    };
    $$('[data-tilt]').forEach(el => tilt(el, el.classList.contains('pcard') || el.classList.contains('mcard') ? 5 : 7));

  }

  /* ---------- layered stack: hover a layer, drag to rotate */
  const stack = $('[data-stack]');
  if (stack) {
    const plates = $$('.plate', stack);
    const nums = $$('.sn', stack);
    const readout = $('.readout', stack);
    const stage = $('[data-stage]', stack);
    const scene = $('.scene', stack);
    const fams = ['fam-fw', 'fam-robo', 'fam-linux', 'fam-si', 'fam-hw'];
    let current = -1;
    let dragging = false;

    const set = i => {
      if (i === current) return;
      current = i;
      plates.forEach((p, j) => {
        // layers above the active one rise to open a gap; the active one lifts slightly
        p.style.setProperty('--lift', (j < i ? 104 : j === i ? 16 : 0) + 'px');
        p.classList.toggle('on', j === i);
      });
      nums.forEach((n, j) => {
        n.classList.toggle('on', j === i);
        if (j === i) n.setAttribute('aria-current', 'true'); else n.removeAttribute('aria-current');
      });
      const d = nums[i].dataset;
      stack.classList.remove(...fams);
      stack.classList.add('fam-' + d.fam);
      ['num', 'title', 'ident', 'area'].forEach(k => { const n = $(`[data-r="${k}"]`, readout); if (n) n.textContent = d[k]; });
      $('[data-r="href"]', readout).setAttribute('href', d.href);
      if (!reduce) { readout.classList.remove('swap'); void readout.offsetWidth; readout.classList.add('swap'); }
    };

    plates.forEach((p, i) => p.addEventListener('pointerenter', ev => { if (!dragging && ev.pointerType !== 'touch') set(i); }));
    nums.forEach((n, i) => {
      n.addEventListener('pointerenter', () => set(i));
      n.addEventListener('focus', () => set(i));
    });
    // arrow keys move along the layer numbers
    readout.addEventListener('keydown', ev => {
      if (!['ArrowRight', 'ArrowLeft', 'ArrowDown', 'ArrowUp'].includes(ev.key) || !ev.target.classList.contains('sn')) return;
      ev.preventDefault();
      const fwd = ev.key === 'ArrowRight' || ev.key === 'ArrowDown';
      nums[(current + (fwd ? 1 : -1) + nums.length) % nums.length].focus();
    });

    // drag to rotate the whole stack
    let rx = 57, rz = -38, sx = 0, sy = 0, rx0 = rx, rz0 = rz, down = false, moved = false, pid = null;
    const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
    const apply = () => { scene.style.setProperty('--srx', rx.toFixed(1) + 'deg'); scene.style.setProperty('--srz', rz.toFixed(1) + 'deg'); };
    stage.addEventListener('pointerdown', ev => {
      if (ev.button !== 0) return;
      down = true; moved = false; pid = ev.pointerId;
      sx = ev.clientX; sy = ev.clientY; rx0 = rx; rz0 = rz;
    });
    stage.addEventListener('pointermove', ev => {
      if (!down || ev.pointerId !== pid) return;
      const dx = ev.clientX - sx, dy = ev.clientY - sy;
      if (!moved && Math.hypot(dx, dy) > 5) {
        moved = dragging = true;
        stage.classList.add('dragging');
        try { stage.setPointerCapture(pid); } catch (_) {}
      }
      if (!moved) return;
      rz = rz0 + dx * 0.35;
      rx = clamp(rx0 - dy * 0.25, 28, 76);
      apply();
    });
    const end = () => {
      if (!down) return;
      down = false;
      stage.classList.remove('dragging');
      setTimeout(() => { dragging = false; }, 0);
    };
    stage.addEventListener('pointerup', end);
    stage.addEventListener('pointercancel', end);
    stage.addEventListener('lostpointercapture', end);
    // a drag must not count as a click on a layer
    stage.addEventListener('click', ev => { if (moved) { ev.preventDefault(); ev.stopPropagation(); moved = false; } }, true);
    stage.addEventListener('dragstart', ev => ev.preventDefault());
    // double-click resets the view
    stage.addEventListener('dblclick', () => { rx = 57; rz = -38; scene.style.removeProperty('--srx'); scene.style.removeProperty('--srz'); });

    set(0);
  }

  /* ---------- project filters */
  const filters = $('[data-filters]');
  if (filters) {
    const cards = $$('[data-areas]');
    const count = $('[data-count]');
    const empty = $('[data-empty]');
    const moreHead = $('.more-head');
    filters.addEventListener('click', ev => {
      const b = ev.target.closest('button[data-f]');
      if (!b) return;
      const f = b.dataset.f;
      $$('button', filters).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      let shown = 0;
      cards.forEach(c => {
        const on = f === 'all' || c.dataset.areas.split(' ').includes(f);
        c.hidden = !on;
        if (on) shown++;
        if (on && !reduce) { c.classList.remove('in'); requestAnimationFrame(() => c.classList.add('in')); }
      });
      const moreShown = $$('.more-grid [data-areas]').some(c => !c.hidden);
      if (moreHead) moreHead.hidden = !moreShown;
      count.textContent = f === 'all' ? '' : `Showing ${shown} of ${cards.length} · ${b.firstChild.textContent.trim()}`;
      empty.hidden = shown > 0;
    });
  }

  /* ---------- lightbox */
  const shots = $$('[data-lightbox]');
  if (shots.length && 'HTMLDialogElement' in window) {
    const dlg = document.createElement('dialog');
    dlg.className = 'lightbox';
    dlg.setAttribute('aria-label', 'Image viewer');
    dlg.innerHTML = '<button class="lb-close" type="button">Close</button><figure><img alt=""><figcaption></figcaption></figure>';
    document.body.appendChild(dlg);
    const im = $('img', dlg), cap = $('figcaption', dlg);
    $('.lb-close', dlg).addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', ev => { if (ev.target === dlg) dlg.close(); });
    shots.forEach(a => a.addEventListener('click', ev => {
      ev.preventDefault();
      im.src = a.getAttribute('href');
      im.alt = a.dataset.cap || '';
      cap.textContent = a.dataset.cap || '';
      dlg.showModal();
    }));
  }
})();
