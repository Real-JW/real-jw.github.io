// The inline script in the page head applies the saved scheme before first paint.
(() => {
  const key = 'color-scheme';
  const systemDark = matchMedia('(prefers-color-scheme: dark)');
  const root = document.documentElement;
  const theme = document.getElementById('theme-toggle');

  function systemScheme() {
    return systemDark.matches ? 'dark' : 'light';
  }

  function updateTheme() {
    const dark = (root.style.colorScheme || systemScheme()) === 'dark';
    theme.dataset.dark = String(dark);
    theme.title = `Switch to ${dark ? 'light' : 'dark'} theme`;
    theme.setAttribute('aria-label', theme.title);
  }

  function syncTheme() {
    try {
      const saved = localStorage.getItem(key);
      root.style.colorScheme = saved === 'light' || saved === 'dark' ? saved : '';
    } catch {
      // Keep the in-memory choice if storage is unavailable.
    }
    updateTheme();
  }

  // Migrate the original dark-mode flag once.
  try {
    if (localStorage.getItem('dark-mode') === 'enabled' && !localStorage.getItem(key) && !systemDark.matches) {
      localStorage.setItem(key, 'dark');
      root.style.colorScheme = 'dark';
    }
    localStorage.removeItem('dark-mode');
  } catch {}

  theme.addEventListener('click', () => {
    const target = theme.dataset.dark === 'true' ? 'light' : 'dark';
    const override = target === systemScheme() ? '' : target;
    root.style.colorScheme = override;
    updateTheme();
    try {
      if (override) localStorage.setItem(key, override);
      else localStorage.removeItem(key);
    } catch {}
  });
  systemDark.addEventListener('change', updateTheme);
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) syncTheme();
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) syncTheme();
  });
  updateTheme();
  theme.hidden = false;

  const year = document.getElementById('copyright-year');
  year.textContent = new Date().getFullYear();

  const copy = document.getElementById('copy-email');
  if (!copy || !navigator.clipboard?.writeText) return;

  const label = copy.querySelector('[aria-live]');
  const address = document.querySelector('.email-address');
  let reset;
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(address.textContent);
      label.textContent = 'Copied!';
    } catch {
      // Leave the address selected for a manual copy when permission was denied.
      const range = document.createRange();
      range.selectNodeContents(address);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      label.textContent = 'Selected';
    }
    clearTimeout(reset);
    reset = setTimeout(() => { label.textContent = 'Copy'; }, 2000);
  });
})();
