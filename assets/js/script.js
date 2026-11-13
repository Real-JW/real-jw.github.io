// Content and navigation are generated at build time; JavaScript adds interactions.
//
// Color scheme: the page follows the OS preference by default. The nav toggle
// pins the opposite scheme by setting <meta name="color-scheme"> to "light" or
// "dark" (CSS maps the meta onto the color-scheme property). Toggling back to
// the OS scheme clears the override. An inline script in <head> applies the
// stored value before first paint.
(() => {
  const KEY = 'color-scheme';
  const meta = document.querySelector('meta[name="color-scheme"]');
  const systemDark = matchMedia('(prefers-color-scheme: dark)');

  function readStored() {
    try {
      return localStorage.getItem(KEY);
    } catch {
      return null;
    }
  }

  function writeStored(value) {
    try {
      if (value) localStorage.setItem(KEY, value);
      else localStorage.removeItem(KEY);
    } catch {
      // The toggle still works for this page view when storage is unavailable.
    }
  }

  function apply(value) {
    if (meta) meta.content = value === 'light' || value === 'dark' ? value : 'light dark';
  }

  function systemScheme() {
    return systemDark.matches ? 'dark' : 'light';
  }

  function renderedScheme() {
    const value = meta?.content;
    return value === 'light' || value === 'dark' ? value : systemScheme();
  }

  // One-time migration from the old always-light default with a "dark-mode" flag.
  try {
    if (localStorage.getItem('dark-mode') === 'enabled' && !readStored() && !systemDark.matches) {
      writeStored('dark');
      apply('dark');
    }
    localStorage.removeItem('dark-mode');
  } catch {
    // Storage unavailable: nothing to migrate.
  }

  function toggle() {
    const target = renderedScheme() === 'dark' ? 'light' : 'dark';
    // Matching the OS means the user is undoing their override: clear it rather
    // than pinning a value that would ignore future OS changes.
    const override = target === systemScheme() ? null : target;
    writeStored(override);
    apply(override);
  }

  // Keep other open tabs in sync.
  window.addEventListener('storage', (event) => {
    if (event.key === KEY || event.key === null) apply(readStored());
  });

  document.getElementById('theme-toggle')?.addEventListener('click', toggle);

  const year = document.getElementById('copyright-year');
  if (year) year.textContent = new Date().getFullYear();
})();
