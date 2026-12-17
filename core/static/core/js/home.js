/* JAY'S NETWORK // home + project pages: boot, hero, globe, threat feed, hover preview. */
(() => {
  'use strict';
  const { reduced, finePointer } = window.JN || { reduced: false, finePointer: false };
  const hasGsap = typeof gsap !== 'undefined';
  const hasST = hasGsap && typeof ScrollTrigger !== 'undefined';
  const hasSplit = hasGsap && typeof SplitText !== 'undefined';
  const $ = (s, r = document) => r.querySelector(s);

  /* ---------- Project hover preview (cursor-following card) ---------- */
  const preview = $('#preview');
  if (preview && finePointer && !reduced) {
    const icon = $('#preview-icon'), summary = $('#preview-summary'), tech = $('#preview-tech');
    let tx = 0, ty = 0, x = 0, y = 0, on = false;
    const toneOf = (row) => [...row.classList].find((c) => c.startsWith('tone-'));
    document.querySelectorAll('[data-work] .work-row[data-summary]').forEach((row) => {
      row.addEventListener('pointerenter', () => {
        icon.className = 'preview-icon ' + row.dataset.icon;
        summary.textContent = row.dataset.summary;
        tech.replaceChildren(...row.dataset.tech.split(',').map((t) => t.trim()).filter(Boolean).map((t) => {
          const s = document.createElement('span'); s.textContent = t; return s;
        }));
        preview.classList.remove('tone-cyan', 'tone-purple', 'tone-red', 'tone-gold', 'tone-green');
        preview.classList.add(toneOf(row));
        preview.classList.add('is-on'); on = true;
        preview.style.transform = `translate3d(${x}px, ${y}px, 0) translate(-50%, -50%) scale(1) rotate(0deg)`;
      });
      row.addEventListener('pointerleave', () => { preview.classList.remove('is-on'); on = false; });
    });
    addEventListener('pointermove', (e) => { tx = e.clientX + 200; ty = e.clientY; }, { passive: true });
    const loop = () => {
      x += (tx - x) * 0.14; y += (ty - y) * 0.14;
      const tilt = Math.max(-8, Math.min(8, (tx - x) * 0.05));
      preview.style.transform = `translate3d(${x}px, ${y}px, 0) translate(-50%, -50%) scale(${on ? 1 : 0.6}) rotate(${on ? tilt : -6}deg)`;
      requestAnimationFrame(loop);
    };
    loop();
  }

  const hero = $('.hero');
  if (!hero) return; // everything below is home-only

  /* ---------- Boot screen (once per session) ---------- */
  const boot = $('#boot-screen');
  const skipBoot = document.documentElement.classList.contains('no-boot');
  const lines = ['INITIALIZING KERNEL...', 'LOADING SECURE MODULES...', 'ESTABLISHING UPLINK...', 'ACCESS GRANTED.'];

  const intro = () => {
    if (!hasSplit || !hasST || reduced) return;
    const split = SplitText.create('.hero-title .line', { type: 'chars', charsClass: 'char' });
    const tl = gsap.timeline({ defaults: { ease: 'expo.out' } });
    tl.from('.hero-meta > *', { y: 20, opacity: 0, stagger: 0.08, duration: 0.8 }, 0)
      .from(split.chars, { yPercent: 120, rotate: 8, opacity: 0, stagger: 0.03, duration: 1.3 }, 0.1)
      .from('.hero-role, .hero-actions, .hero-stats > div', { y: 30, opacity: 0, stagger: 0.08, duration: 1 }, 0.6)
      .from('.hero-globe', { scale: 0.85, opacity: 0, duration: 2, ease: 'power3.out' }, 0);

    // Letters repel from the pointer.
    if (finePointer) {
      const chars = split.chars;
      hero.addEventListener('pointermove', (e) => {
        chars.forEach((c) => {
          const r = c.getBoundingClientRect();
          const dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
          const d = Math.hypot(dx, dy), R = 180;
          if (d < R) gsap.to(c, { x: -dx / d * (R - d) * 0.25, y: -dy / d * (R - d) * 0.25, duration: 0.4, overwrite: 'auto' });
          else if (c._moved) gsap.to(c, { x: 0, y: 0, duration: 0.9, ease: 'elastic.out(1, 0.5)', overwrite: 'auto' });
          c._moved = d < R;
        });
      });
    }
    // Title drifts as you scroll away.
    gsap.to('.hero-content', { yPercent: -12, opacity: 0.2, ease: 'none',
      scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
  };

  const finishBoot = () => {
    if (boot) {
      if (hasGsap && !reduced) gsap.to(boot, { yPercent: -100, duration: 0.9, ease: 'expo.inOut', onComplete: () => boot.remove() });
      else boot.remove();
    }
    try { sessionStorage.setItem('jn-booted', '1'); } catch (e) {}
    intro();
  };

  if (boot && !skipBoot) {
    const pct = $('#boot-pct'), fill = $('#boot-fill'), line = $('#boot-line');
    let p = 0;
    const id = setInterval(() => {
      p = Math.min(100, p + Math.floor(Math.random() * 7) + 2);
      pct.textContent = p; fill.style.width = p + '%';
      line.textContent = lines[Math.min(3, Math.floor(p / 30))];
      if (p >= 100) { clearInterval(id); setTimeout(finishBoot, 350); }
    }, 40);
  } else {
    if (boot) boot.remove();
    intro();
  }

  /* ---------- Count-up numbers ---------- */
  document.querySelectorAll('[data-count]').forEach((el) => {
    const end = Number(el.dataset.count);
    if (!hasGsap || reduced || !end) return;
    const o = { v: 0 };
    gsap.to(o, { v: end, duration: 1.6, ease: 'power2.out', delay: 1.2, onUpdate: () => { el.textContent = Math.round(o.v); } });
  });

  /* ---------- Globe ---------- */
  let globe = null;
  const globeEl = $('#globe');
  const startGlobe = () => {
    if (globe || !window.JNGlobe || !globeEl) return;
    try {
      globe = window.JNGlobe.createGlobe(globeEl, { landUrl: globeEl.dataset.land, reducedMotion: reduced });
      if (hasST) ScrollTrigger.create({ trigger: document.body, start: 'top top', end: 'bottom bottom',
        onUpdate: (s) => globe.setScroll(s.progress) });
      document.dispatchEvent(new Event('jn:globe'));
    } catch (err) {
      globeEl.remove(); // no WebGL: the page still works
      console.warn('Globe disabled:', err);
    }
  };
  window.addEventListener('jn:globe-ready', startGlobe);
  startGlobe();

  /* ---------- Fake-but-lively infra meters (clearly labelled illustrative) ---------- */
  if (!reduced) {
    setInterval(() => {
      ['cpu', 'mem'].forEach((k) => {
        const labels = document.querySelectorAll(`[data-meter-label="${k}"]`);
        document.querySelectorAll(`[data-meter="${k}"]`).forEach((bar, i) => {
          const base = Number(bar.dataset.base) || 0;
          const v = Math.max(1, Math.min(99, base + Math.floor(Math.random() * 5) - 2));
          bar.style.width = v + '%';
          if (labels[i]) labels[i].textContent = v + '%';
        });
      });
    }, 3000);
  }

  /* ---------- Live threat feed (Supabase REST, read-only, escaped) ---------- */
  const list = $('#attack-list');
  const cfgEl = $('#supabase-config');
  const note = (msg) => { const p = document.createElement('p'); p.className = 'feed-note'; p.textContent = '>> ' + msg; list.replaceChildren(p); };
  const counter = $('#hero-threat-count');
  let cfg = {};
  try { cfg = JSON.parse(cfgEl.textContent); } catch (e) {}

  if (!cfg.url || !cfg.key) {
    note('UPLINK OFFLINE (MISSING_KEYS)');
  } else {
    const seen = new Set();
    const endpoint = cfg.url.replace(/\/$/, '') + '/rest/v1/security_blocks?select=*&order=created_at.desc&limit=10';
    let first = true;

    const render = (rows) => {
      if (!rows.length) { note('SYSTEM SECURE. NO ACTIVE THREATS.'); return; }
      const frag = document.createDocumentFragment();
      rows.forEach((r) => {
        const row = document.createElement('div'); row.className = 'threat-entry';
        const mk = (cls, txt) => { const s = document.createElement('span'); s.className = cls; s.textContent = txt; return s; };
        const t = new Date(r.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        row.append(mk('t', `[${t}]`), mk('a', 'BLOCKED'), mk('ip', `${r.country_code || '??'} :: ${r.attacker_ip || 'unknown'}`),
          mk('path', `TARGET: ${r.target_path || '-'}`));
        frag.appendChild(row);
      });
      list.replaceChildren(frag);
    };

    const poll = async () => {
      try {
        const res = await fetch(endpoint, { headers: { apikey: cfg.key, Authorization: 'Bearer ' + cfg.key } });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const rows = await res.json();
        render(rows);
        if (counter) counter.textContent = `RECENT THREATS BLOCKED: ${rows.length}`;
        // Fire a red arc on the globe for each new block.
        rows.slice().reverse().forEach((r) => {
          const id = r.id ?? `${r.created_at}|${r.attacker_ip}`;
          if (!seen.has(id)) { seen.add(id); if (!first && globe) globe.threat(r.country_code); }
        });
        if (first && globe) rows.slice(0, 4).forEach((r, i) => setTimeout(() => globe.threat(r.country_code), 800 + i * 600));
        first = false;
      } catch (err) {
        console.warn('Threat feed error:', err.message);
        if (first) note('UPLINK DEGRADED. RETRYING...');
      }
    };
    poll();
    setInterval(() => { if (!document.hidden) poll(); }, 8000);
  }

  /* ---------- GitHub terminal ---------- */
  const term = $('#gh-term');
  if (term) {
    const user = term.dataset.user;
    const add = (html, cls = '') => { const d = document.createElement('div'); if (cls) d.className = cls; d.innerHTML = html; term.appendChild(d); };
    const run = async () => {
      term.replaceChildren();
      add(`<span class="cmd">$</span> ./fetch_metrics.sh --target ${user}`);
      add('&gt; Initializing API handshake...');
      try {
        const [u, r] = await Promise.all([
          fetch(`https://api.github.com/users/${user}`).then((x) => { if (!x.ok) throw new Error(x.status); return x.json(); }),
          fetch(`https://api.github.com/users/${user}/repos?per_page=100`).then((x) => { if (!x.ok) throw new Error(x.status); return x.json(); }),
        ]);
        const stars = r.reduce((a, b) => a + b.stargazers_count, 0);
        const num = (n) => String(Number(n) || 0);
        add('&gt; <span class="ok">Connection established [200 OK]</span>');
        add(`&gt; USERNAME&nbsp;&nbsp;&nbsp;: <span class="stat"></span>`); term.lastChild.querySelector('.stat').textContent = u.login;
        add(`&gt; REPOS (PUB): <span class="stat">${num(u.public_repos)}</span>`);
        add(`&gt; STARS&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;: <span class="stat">${num(stars)}</span>`);
        add(`&gt; FOLLOWERS&nbsp;&nbsp;: <span class="stat">${num(u.followers)}</span>`);
        add('&gt; STATUS&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;: <span class="ok">ONLINE</span>');
        add('<span class="cmd">$</span> <span class="cursor"></span>');
      } catch (err) {
        add('&gt; <span class="warn">Could not reach GitHub (rate limit or offline).</span>');
        add('<span class="cmd">$</span> <span class="cursor"></span>');
      }
    };
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver((e) => { if (e[0].isIntersecting) { io.disconnect(); run(); } }, { threshold: 0.2 });
      io.observe(term);
    } else run();
  }
})();
