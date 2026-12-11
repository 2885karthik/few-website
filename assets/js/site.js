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

  /* ---------- curved project screen: filters keep their tiles, the rest fly back */
  const wall = $('[data-wall]');
  if (wall) {
    const stage = $('[data-wstage]', wall);
    const board = $('.w-tiles', wall);
    const panel = $('.w-panel', wall);
    const prog = $('.w-prog', wall);
    const countEl = $('[data-count]', wall);
    const tourEl = $('[data-tour]', wall);
    const items = $$('.wpi', wall);
    const filters = $('[data-filters]');
    const TOUR = 5200;     // ms each project stays in the panel during the tour
    const RESUME = 2600;   // ms after the pointer leaves before the tour resumes
    const T = $$('.wt', wall)
      .map(el => ({ el, a: $('a', el), k: +el.dataset.k, i: +$('a', el).dataset.i, areas: el.dataset.areas.split(' ') }))
      .sort((x, y) => x.k - y.k);
    wall.classList.add('is-3d');
    panel.style.setProperty('--tour', TOUR + 'ms');

    let list = T.map((_, j) => j);   // tiles on the screen, in screen order
    let sel = -1, paused = false, inView = false, timer = 0, resumeT = 0;
    let home = [];                     // each tile's place in the full layout

    // arrange n tiles on the curve: column-major, centred, edges curving toward you
    const grid = (n, W) => {
      const maxC = W < 640 ? 3 : W < 980 ? 5 : 7;
      let rows = 1, cols = n;
      if (n > maxC) { rows = Math.ceil(n / maxC); cols = Math.ceil(n / rows); }
      return { rows, cols, maxC };
    };
    const geometry = () => {
      const W = stage.getBoundingClientRect().width;
      const { maxC } = grid(T.length, W);
      const tw = Math.min(176, W / (maxC * 1.16));
      const th = tw * 0.84;
      const R = W * (maxC >= 7 ? 0.58 : 0.7);           // radius of the curve
      const step = 2 * Math.asin(Math.min(0.99, (tw * 1.12) / (2 * R)));
      const rowH = th * 1.16;
      return { W, tw, th, R, step, rowH };
    };
    const spots = (n, g) => {
      const { rows, cols } = grid(n, g.W);
      const out = [];
      for (let j = 0; j < n; j++) {
        const col = Math.floor(j / rows), row = j % rows;
        // the last, partly filled column is centred vertically
        const inCol = col === cols - 1 ? n - col * rows : rows;
        const th = (col - (cols - 1) / 2) * g.step;
        const y = (row - (inCol - 1) / 2) * g.rowH;
        out.push({ x: g.R * Math.sin(th), y, z: g.R * (1 - Math.cos(th)) - g.R * 0.08, th });
      }
      return out;
    };
    const tf = (s, extraZ, scale) =>
      `translate3d(${s.x.toFixed(1)}px, ${s.y.toFixed(1)}px, ${(s.z + (extraZ || 0)).toFixed(1)}px) rotateY(${(-s.th).toFixed(4)}rad)` +
      (scale ? ` scale(${scale})` : '');

    const layout = () => {
      const g = geometry();
      const all = grid(T.length, g.W);
      stage.style.setProperty('--tw', g.tw.toFixed(1) + 'px');
      stage.style.setProperty('--th', g.th.toFixed(1) + 'px');
      stage.style.setProperty('--wp', Math.round(g.R * 1.9) + 'px');
      stage.style.height = Math.round(all.rows * g.rowH + g.th * 0.9) + 'px';
      home = spots(T.length, g);
      const on = spots(list.length, g);
      const pos = new Map(list.map((j, r) => [j, on[r]]));
      T.forEach((t, j) => {
        const s = pos.get(j);
        t.el.style.setProperty('--d', (s ? list.indexOf(j) : j % 7) * 28 + 'ms');
        if (s) { t.el.classList.remove('out'); t.el.style.transform = tf(s); }
        else { t.el.classList.add('out'); t.el.style.transform = tf(home[j], -g.R * 1.3, 0.7); }
      });
    };

    const select = j => {
      if (j === sel) return;
      sel = j;
      T.forEach((t, m) => t.el.classList.toggle('on', m === j));
      items.forEach(it => { it.hidden = +it.dataset.i !== T[j].i; });
    };

    /* the tour: walk through the tiles on screen, one at a time */
    const restartBar = () => { prog.classList.remove('run'); void prog.offsetWidth; prog.classList.add('run'); };
    const schedule = () => {
      clearTimeout(timer);
      const stopped = paused || reduce || !inView;
      panel.classList.toggle('paused', stopped);
      tourEl.textContent = reduce ? 'Hover a tile' : stopped ? 'Paused' : 'Auto-tour';
      if (stopped) { prog.classList.remove('run'); return; }
      restartBar();
      timer = setTimeout(() => {
        const at = list.indexOf(sel);
        select(list[(at + 1) % list.length]);
        schedule();
      }, TOUR);
    };
    const pause = () => { clearTimeout(resumeT); paused = true; schedule(); };
    const resumeSoon = () => { clearTimeout(resumeT); resumeT = setTimeout(() => { paused = false; schedule(); }, RESUME); };

    wall.addEventListener('pointerenter', ev => { if (ev.pointerType !== 'touch') pause(); });
    wall.addEventListener('pointerleave', ev => { if (ev.pointerType !== 'touch') { resumeSoon(); board.style.removeProperty('--wx'); board.style.removeProperty('--wy'); } });
    wall.addEventListener('focusin', pause);
    wall.addEventListener('focusout', ev => { if (!wall.contains(ev.relatedTarget)) resumeSoon(); });

    // the screen leans gently toward the pointer
    if (finePointer && !reduce) stage.addEventListener('pointermove', ev => {
      const r = stage.getBoundingClientRect();
      const x = (ev.clientX - r.left) / r.width - 0.5, y = (ev.clientY - r.top) / r.height - 0.5;
      board.style.setProperty('--wy', (x * 7).toFixed(2) + 'deg');
      board.style.setProperty('--wx', (-y * 5).toFixed(2) + 'deg');
    });

    let lastType = 'mouse';
    stage.addEventListener('pointerdown', ev => { lastType = ev.pointerType; });
    T.forEach((t, j) => {
      t.a.addEventListener('pointerenter', ev => { if (ev.pointerType !== 'touch') select(j); });
      t.a.addEventListener('focus', () => select(j));
      // on touch, the first tap reads the project, the second opens it
      t.a.addEventListener('click', ev => {
        if (lastType === 'touch' && sel !== j) { ev.preventDefault(); select(j); pause(); resumeSoon(); }
      });
    });

    /* filters: matching tiles take the middle of the curve, the rest leave */
    if (filters) filters.addEventListener('click', ev => {
      const b = ev.target.closest('button[data-f]');
      if (!b) return;
      const f = b.dataset.f;
      $$('button', filters).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      list = [];
      T.forEach((t, j) => {
        const on = f === 'all' || t.areas.includes(f);
        t.a.tabIndex = on ? 0 : -1;
        if (on) list.push(j);
      });
      countEl.textContent = `${b.dataset.label} · ${list.length}`;
      layout();
      select(list.includes(sel) ? sel : list[0]);
      paused = false;
      schedule();
    });

    layout();
    if ('ResizeObserver' in window) new ResizeObserver(layout).observe(stage);
    else addEventListener('resize', layout);
    select(T.findIndex(t => t.i === 0));

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(en => { inView = en[0].isIntersecting; schedule(); }, { threshold: 0.25 }).observe(stage);
    } else { inView = true; schedule(); }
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
