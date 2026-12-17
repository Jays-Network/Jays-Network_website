/* JAY'S NETWORK // global behaviour: smooth scroll, nav, cursor, reveals, split text. */
(() => {
  'use strict';
  const doc = document.documentElement;
  const reduced = doc.classList.contains('reduced') || matchMedia('(prefers-reduced-motion: reduce)').matches;
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
  // Every animation dependency is checked on its own so navigation still works if one fails to load.
  const hasGsap = typeof gsap !== 'undefined';
  const hasST = hasGsap && typeof ScrollTrigger !== 'undefined';
  const hasSplit = hasGsap && typeof SplitText !== 'undefined';
  if (hasST) gsap.registerPlugin(ScrollTrigger);
  if (hasSplit) gsap.registerPlugin(SplitText);

  /* ---- Smooth scroll (Lenis) wired into ScrollTrigger ---- */
  let lenis = null;
  if (!reduced && typeof Lenis !== 'undefined' && hasST) {
    lenis = new Lenis({ lerp: 0.1, smoothWheel: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
  }
  window.JN = { lenis, reduced, finePointer, hasGsap, hasST, hasSplit };

  /* ---- Local time in the footer ---- */
  const clock = document.getElementById('local-time');
  if (clock) {
    const tick = () => { clock.textContent = new Date().toLocaleTimeString('en-ZA', { timeZone: 'Africa/Johannesburg', hour: '2-digit', minute: '2-digit' }) + ' SAST'; };
    tick(); setInterval(tick, 30000);
  }

  /* ---- Nav: hide on scroll down, light follows hover, mobile menu ---- */
  const nav = document.getElementById('nav');
  let lastY = scrollY;
  addEventListener('scroll', () => {
    const y = scrollY;
    if (nav && !doc.classList.contains('menu-open') && !nav.contains(document.activeElement)) nav.classList.toggle('is-hidden', y > lastY && y > 240);
    lastY = y;
  }, { passive: true });

  if (nav) nav.addEventListener('focusin', () => nav.classList.remove('is-hidden'));

  const links = document.getElementById('nav-links');
  const light = links && links.querySelector('.nav-light');
  if (links && light) {
    const move = (el) => {
      light.style.opacity = '1';
      light.style.width = el.offsetWidth + 'px';
      light.style.transform = `translateX(${el.offsetLeft - 0}px)`;
    };
    links.querySelectorAll('.nav-link').forEach((a) => {
      a.addEventListener('mouseenter', () => move(a));
      a.addEventListener('focus', () => move(a));
    });
    links.addEventListener('mouseleave', () => {
      const active = links.querySelector('.nav-link.active');
      if (active) move(active); else light.style.opacity = '0';
    });
    const active = links.querySelector('.nav-link.active');
    if (active) requestAnimationFrame(() => move(active));
  }

  const toggle = document.getElementById('nav-toggle');
  const menu = document.getElementById('mobile-menu');
  const setMenu = (open) => {
    doc.classList.toggle('menu-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    menu.setAttribute('aria-hidden', String(!open));
    if (lenis) open ? lenis.stop() : lenis.start();
    nav.classList.remove('is-hidden');
  };
  if (toggle && menu) {
    toggle.addEventListener('click', () => setMenu(!doc.classList.contains('menu-open')));
    menu.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
    addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); });
  }

  /* ---- Pointer light, cursor, magnetic buttons, panel spotlight ---- */
  if (finePointer) {
    doc.classList.add('has-cursor');
    const dot = document.querySelector('.cursor-dot');
    const ring = document.querySelector('.cursor-ring');
    let tx = innerWidth / 2, ty = innerHeight / 2, rx = tx, ry = ty;
    addEventListener('pointermove', (e) => {
      tx = e.clientX; ty = e.clientY;
      doc.style.setProperty('--mx', tx + 'px'); doc.style.setProperty('--my', ty + 'px');
      dot.style.transform = `translate3d(${tx}px, ${ty}px, 0) translate(-50%, -50%)`;
    }, { passive: true });
    const loop = () => {
      rx += (tx - rx) * 0.18; ry += (ty - ry) * 0.18;
      ring.style.transform = `translate3d(${rx}px, ${ry}px, 0) translate(-50%, -50%)`;
      requestAnimationFrame(loop);
    };
    loop();
    document.addEventListener('pointerover', (e) => {
      ring.classList.toggle('is-hover', !!e.target.closest('a, button, [data-magnetic], .work-row, .cert-card, input, textarea, label'));
    });

    if (hasGsap && !reduced) {
      document.querySelectorAll('[data-magnetic]').forEach((el) => {
        const qx = gsap.quickTo(el, 'x', { duration: 0.5, ease: 'power3.out' });
        const qy = gsap.quickTo(el, 'y', { duration: 0.5, ease: 'power3.out' });
        el.addEventListener('pointermove', (e) => {
          const r = el.getBoundingClientRect();
          qx((e.clientX - (r.left + r.width / 2)) * 0.25);
          qy((e.clientY - (r.top + r.height / 2)) * 0.35);
        });
        el.addEventListener('pointerleave', () => { qx(0); qy(0); });
      });
    }

    document.querySelectorAll('.panel.spot').forEach((p) => {
      p.addEventListener('pointermove', (e) => {
        const r = p.getBoundingClientRect();
        p.style.setProperty('--px', e.clientX - r.left + 'px');
        p.style.setProperty('--py', e.clientY - r.top + 'px');
      });
    });

    /* 3D tilt for credential cards */
    if (hasGsap && !reduced) {
      document.querySelectorAll('[data-tilt]').forEach((c) => {
        c.addEventListener('pointermove', (e) => {
          const r = c.getBoundingClientRect();
          const px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
          gsap.to(c, { rotationY: (px - 0.5) * 14, rotationX: (0.5 - py) * 14, transformPerspective: 900, duration: 0.5, ease: 'power3.out' });
          c.style.setProperty('--sheen', (px * 100) + '%');
        });
        c.addEventListener('pointerleave', () => gsap.to(c, { rotationX: 0, rotationY: 0, duration: 0.8, ease: 'elastic.out(1, 0.6)' }));
      });
    }
  }

  /* ---- Scroll reveals ---- */
  const revealEls = document.querySelectorAll('[data-reveal]');
  if (hasST && !reduced) {
    ScrollTrigger.batch(revealEls, {
      start: 'top 88%', once: true,
      onEnter: (batch) => batch.forEach((el, i) => setTimeout(() => el.classList.add('is-in'), i * 90)),
    });
  } else {
    revealEls.forEach((el) => el.classList.add('is-in'));
  }

  /* ---- Split-text headings ---- */
  window.JN.splitReveal = (el, opts = {}) => {
    if (!hasSplit || reduced) return null;
    const split = SplitText.create(el, { type: 'chars,lines', mask: 'lines', charsClass: 'char' });
    gsap.from(split.chars, {
      yPercent: 110, rotate: 6, duration: 1.1, ease: 'expo.out', stagger: 0.025, ...opts,
    });
    return split;
  };
  const startSplits = () => document.querySelectorAll('[data-split]').forEach((el) => window.JN.splitReveal(el, { delay: 0.15 }));
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(startSplits);

  /* ---- Scroll-lit words ---- */
  document.querySelectorAll('[data-words]').forEach((p) => {
    const frag = document.createDocumentFragment();
    p.childNodes.forEach((node) => {
      const hl = node.nodeType === 1 && node.classList.contains('hl');
      const text = node.textContent;
      text.split(/(\s+)/).forEach((w) => {
        if (!w.trim()) { frag.appendChild(document.createTextNode(w)); return; }
        const s = document.createElement('span');
        s.className = 'word' + (hl ? ' hl' : '');
        s.textContent = w;
        frag.appendChild(s);
      });
    });
    p.textContent = '';
    p.appendChild(frag);
    if (hasST && !reduced) {
      gsap.to(p.querySelectorAll('.word'), {
        opacity: 1, stagger: 0.1, ease: 'none',
        scrollTrigger: { trigger: p, start: 'top 80%', end: 'bottom 45%', scrub: 0.6 },
      });
    } else {
      p.querySelectorAll('.word').forEach((w) => { w.style.opacity = 1; });
    }
  });

  /* ---- Parallax on the marquee and page transitions hint ---- */
  const marquee = document.querySelector('.marquee');
  if (marquee && hasST && !reduced) {
    gsap.to('.marquee-track', {
      x: () => -innerWidth * 0.25, ease: 'none',
      scrollTrigger: { trigger: marquee, scrub: 0.5, start: 'top bottom', end: 'bottom top' },
    });
  }
})();
