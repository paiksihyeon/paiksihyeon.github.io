(() => {
  const root = document.documentElement;
  const themeButton = document.querySelector('.theme-toggle');
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.site-nav');
  if (!root.dataset.theme) root.dataset.theme = 'dark';
  function updateTheme() {
    const dark = root.dataset.theme === 'dark';
    themeButton.setAttribute('aria-pressed', String(dark));
    themeButton.setAttribute('aria-label', `Switch to ${dark ? 'light' : 'dark'} mode`);
    themeButton.querySelector('.theme-label').textContent = dark ? 'Light Mode' : 'Dark Mode';
  }
  themeButton?.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
    updateTheme();
  });
  if (themeButton) updateTheme();
  menuButton?.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
  });
  nav?.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
    nav.classList.remove('open');
    menuButton?.setAttribute('aria-expanded', 'false');
    menuButton?.setAttribute('aria-label', 'Open navigation');
  }));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav?.classList.contains('open')) {
      nav.classList.remove('open');
      menuButton.setAttribute('aria-expanded', 'false');
      menuButton.setAttribute('aria-label', 'Open navigation');
      menuButton.focus();
    }
  });

  function setupSectionToc(config) {
    const sections = Array.from(document.querySelectorAll(config.selector));
    if (!sections.length) return;
    const desktopToc = document.getElementById(config.desktopId);
    const mobileToc = document.getElementById(config.mobileId);
    const mobileDetails = document.querySelector(config.mobileDetails);
    const links = [];
    sections.forEach(section => {
      const heading = section.matches('h2') ? section : section.querySelector('h2');
      const label = heading.textContent.trim();
      const slug = label.toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
      if (!section.id) section.id = `${config.prefix}-${slug}`;
      for (const toc of [desktopToc, mobileToc]) {
        if (!toc) continue;
        let link = Array.from(toc.querySelectorAll('a')).find(item => item.getAttribute('href') === `#${section.id}`);
        if (!link) {
          link = document.createElement('a');
          link.href = `#${section.id}`;
          link.textContent = label;
          toc.appendChild(link);
        }
        link.addEventListener('click', () => {
          setActive(section.id);
          if (toc === mobileToc && mobileDetails) mobileDetails.open = false;
        });
        links.push(link);
      }
    });
    function setActive(id) {
      links.forEach(link => {
        const current = link.getAttribute('href') === `#${id}`;
        link.classList.toggle('active', current);
        if (current) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }
    let scheduled = false;
    function updateScrollSpy() {
      const threshold = (document.querySelector('.site-header')?.offsetHeight || 70) + 80;
      let active = sections[0];
      sections.forEach(section => {
        if (section.getBoundingClientRect().top <= threshold) active = section;
      });
      const atPageEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2;
      if (atPageEnd) active = sections[sections.length - 1];
      setActive(active.id);
      scheduled = false;
    }
    window.addEventListener('scroll', () => {
      if (!scheduled) {
        scheduled = true;
        requestAnimationFrame(updateScrollSpy);
      }
    }, { passive: true });
    window.addEventListener('resize', updateScrollSpy);
    if (location.hash.startsWith(`#${config.prefix}-`)) {
      requestAnimationFrame(() => document.getElementById(location.hash.slice(1))?.scrollIntoView());
    }
    updateScrollSpy();
  }
  setupSectionToc({ selector: '[data-cv-section]', desktopId: 'cv-toc-desktop', mobileId: 'cv-toc-mobile', mobileDetails: '.cv-mobile-toc', prefix: 'cv' });
  setupSectionToc({ selector: '[data-project-section], .project-prose > h2', desktopId: 'project-toc-desktop', mobileId: 'project-toc-mobile', mobileDetails: '.project-mobile-toc', prefix: 'project' });

  const filters = document.querySelectorAll('[data-post-filter]');
  const posts = document.querySelectorAll('[data-post-category]');
  filters.forEach(button => button.addEventListener('click', () => {
    const category = button.dataset.postFilter;
    filters.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    posts.forEach(post => { post.hidden = category !== 'All' && post.dataset.postCategory !== category; });
    document.querySelectorAll('[data-post-year]').forEach(year => {
      year.hidden = !Array.from(year.nextElementSibling?.querySelectorAll('[data-post-category]') || []).some(post => !post.hidden);
    });
  }));
})();
