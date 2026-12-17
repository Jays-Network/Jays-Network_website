/* View-only certificate lightbox. Deterrents only: a browser cannot be made download-proof. */
(() => {
  'use strict';
  const box = document.getElementById('cert-lightbox');
  if (!box) return;
  const img = document.getElementById('cert-img');
  const cap = document.getElementById('cert-cap');
  const frame = document.getElementById('cert-frame');
  let opener = null;

  const open = (btn) => {
    opener = btn;
    cap.textContent = btn.dataset.title;
    img.alt = btn.dataset.title;
    img.src = btn.dataset.src;
    box.hidden = false;
    document.documentElement.classList.add('cert-open');
    if (window.JN && window.JN.lenis) window.JN.lenis.stop();
    document.getElementById('cert-close').focus();
  };
  const close = () => {
    box.hidden = true;
    img.removeAttribute('src');
    document.documentElement.classList.remove('cert-open');
    if (window.JN && window.JN.lenis) window.JN.lenis.start();
    if (opener) opener.focus();
  };

  document.querySelectorAll('.cert-view').forEach((b) => b.addEventListener('click', () => open(b)));
  document.getElementById('cert-close').addEventListener('click', close);
  box.addEventListener('click', (e) => { if (e.target === box) close(); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !box.hidden) close(); });

  const block = (e) => { e.preventDefault(); };
  ['contextmenu', 'dragstart', 'selectstart', 'copy', 'cut'].forEach((t) => box.addEventListener(t, block));
  // Ctrl/Cmd+S and +P are swallowed while a certificate is open.
  addEventListener('keydown', (e) => {
    if (!box.hidden && (e.ctrlKey || e.metaKey) && ['s', 'p', 'u'].includes(e.key.toLowerCase())) e.preventDefault();
  });
})();
