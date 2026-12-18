(() => {
  const object = document.getElementById('personal-logo');
  const toggle = document.getElementById('logo-toggle');
  let svg;
  let visible = true;
  let light = false;

  function paint() {
    const ink = light ? '#500000' : '#ffffff';
    svg.style.setProperty('--ink', ink);
    svg.style.setProperty('--blue', ink);
    svg.style.setProperty('--paper', light ? '#ffffff' : '#500000');
    toggle.title = `Switch logo to ${light ? 'dark' : 'light'} version`;
    toggle.setAttribute('aria-label', toggle.title);
  }

  object.addEventListener('load', () => {
    svg = object.contentDocument?.documentElement;
    if (svg?.localName !== 'svg') return;
    svg.classList.toggle('paused', !visible);
    paint();
    toggle.hidden = false;
  });
  toggle.addEventListener('click', () => {
    light = !light;
    paint();
  });

  // Only request and animate the seal when the reader approaches it.
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      if (visible && !object.hasAttribute('data')) object.data = object.dataset.src;
      svg?.classList.toggle('paused', !visible);
    }, { rootMargin: '240px' });
    observer.observe(object.parentElement);
  } else {
    object.data = object.dataset.src;
  }
})();
