// isnady.net — the light and dark theme, kept per browser
function isnadyTheme() {
  var d = document.documentElement;
  var dark = d.dataset.theme ? d.dataset.theme === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
  d.dataset.theme = dark ? 'light' : 'dark';
  try { localStorage.setItem('theme', d.dataset.theme); } catch (e) {}
}
