// Theme: light by default (bright and friendly), dark on request. Loaded in <head> so the
// right theme is set before first paint. The choice is remembered; "auto" is not offered
// on purpose, because following a dark OS made the site look gloomy for most visitors.
(() => {
  const KEY = 'hs-theme';
  const root = document.documentElement;
  const read = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  const write = (v) => { try { localStorage.setItem(KEY, v); } catch { /* private mode */ } };
  const current = () => (root.dataset.theme === 'dark' ? 'dark' : 'light');

  root.classList.add('js');
  root.dataset.theme = read() === 'dark' ? 'dark' : 'light';

  const set = (theme, save = true) => {
    root.dataset.theme = theme;
    if (save) write(theme);
    const button = document.querySelector('.theme-toggle');
    if (button) {
      button.setAttribute('aria-pressed', String(theme === 'dark'));
      button.title = theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme';
      button.textContent = theme === 'dark' ? '☀️' : '🌙';
    }
    window.dispatchEvent(new Event('hs-theme'));
  };

  document.addEventListener('DOMContentLoaded', () => {
    const nav = document.querySelector('.nav');
    if (!nav) return;
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'theme-toggle';
    button.setAttribute('aria-label', 'Dark theme');
    button.addEventListener('click', () => set(current() === 'dark' ? 'light' : 'dark'));
    nav.append(button);
    set(current(), false);
  });

  window.HS_THEME = { current, set };
})();
