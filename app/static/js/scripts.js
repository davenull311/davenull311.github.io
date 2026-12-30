// Controls are progressive enhancements. Navigation and ordinary links remain
// available if scripts are blocked or the browser cannot persist a preference.
const root = document.documentElement;
const theme = document.querySelector('#theme');
theme.hidden = false;
theme.setAttribute('aria-pressed', String(root.dataset.theme === 'dark'));
theme.addEventListener('click', () => {
  const dark = root.dataset.theme !== 'dark';
  root.dataset.theme = dark ? 'dark' : 'light';
  theme.setAttribute('aria-pressed', String(dark));
  try {
    localStorage.setItem('portfolio-theme', root.dataset.theme);
  } catch { /* The toggle still works on this page in private browsing. */ }
});

// The menu takes up space in the document instead of covering the card.
// Keep focus and visibility in sync when resizing or rotating a tablet.
const menu = document.querySelector('#menu');
const nav = document.querySelector('#navigation');
const compact = window.matchMedia('(max-width: 44rem)');

function setMenu(open) {
  menu.hidden = !compact.matches;
  menu.setAttribute('aria-expanded', String(open));
  nav.hidden = compact.matches && !open;
}

setMenu(false);
compact.addEventListener('change', () => setMenu(false));
menu.addEventListener('click', () => {
  setMenu(nav.hidden);
  if (!nav.hidden) nav.querySelector('a').focus();
});

document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && compact.matches && !nav.hidden) {
    setMenu(false);
    menu.focus();
  }
});
