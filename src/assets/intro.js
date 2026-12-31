// A first visit gets one short portrait reveal. Navigation stays available throughout.
(() => {
  const film = document.querySelector('.intro-film');
  if (!film) return;
  const root = document.documentElement;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const key = 'xalphyn:intro:v1';
  let timer;
  function dismiss(skip = false) {
    if (skip) root.classList.remove('intro-delayed');
    clearTimeout(timer);
    film.hidden = true;
    root.classList.remove('opening');
  }
  function play() {
    if (reduced.matches || !film.hidden) return;
    root.classList.add('opening');
    film.hidden = false;
    timer = window.setTimeout(dismiss, 1600);
  }
  film.addEventListener('animationend', e => {
    if (e.target === film && e.animationName === 'curtain') dismiss();
  });
  for (const event of ['keydown', 'pointerdown', 'touchstart', 'wheel', 'pagehide']) {
    window.addEventListener(event, () => { if (!film.hidden) dismiss(true); }, {passive:true});
  }
  if (!location.hash && !reduced.matches && !document.referrer.startsWith(location.origin + '/')) {
    try {
      if (!sessionStorage.getItem(key)) {
        sessionStorage.setItem(key, 'seen');
        root.classList.add('intro-delayed');
        play();
      }
    } catch { /* Leave the page readable when storage is disabled. */ }
  }
  document.addEventListener('DOMContentLoaded', () => {
    const replay = document.querySelector('[data-replay]');
    if (!replay) return;
    replay.hidden = reduced.matches;
    replay.addEventListener('click', play);
    reduced.addEventListener?.('change', () => {
      replay.hidden = reduced.matches;
      if (reduced.matches) dismiss(true);
    });
  });
})();
