(() => {
  const root = document.documentElement;
  const themeButton = document.querySelector('.theme-toggle');
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.site-nav');
  if (!root.dataset.theme) root.dataset.theme = 'dark';
  function updateTheme() {
    const dark = root.dataset.theme === 'dark';
    const actionLabel = `Switch to ${dark ? 'light' : 'dark'} mode`;
    themeButton.setAttribute('aria-pressed', String(dark));
    themeButton.setAttribute('aria-label', actionLabel);
    themeButton.setAttribute('title', actionLabel);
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

  const filters = Array.from(document.querySelectorAll('[data-post-filter]'));
  const posts = Array.from(document.querySelectorAll('#posts-list [data-post-category]'));
  const pagination = document.querySelector('.post-pagination');
  if (filters.length && posts.length && pagination) {
    const pageSize = 10;
    const years = Array.from(document.querySelectorAll('#posts-list [data-post-year]'));
    const numberList = pagination.querySelector('.post-page-numbers');
    const previous = pagination.querySelector('[data-page-direction="previous"]');
    const next = pagination.querySelector('[data-page-direction="next"]');
    const status = document.querySelector('.post-page-status');
    let category = 'All';
    let currentPage = 1;

    function render(focusTarget) {
      const matching = posts.filter(post => category === 'All' || post.dataset.postCategory === category);
      const pageCount = Math.ceil(matching.length / pageSize);
      const visible = new Set(matching.slice((currentPage - 1) * pageSize, currentPage * pageSize));
      posts.forEach(post => { post.hidden = !visible.has(post); });
      years.forEach(year => {
        const hasPosts = Array.from(year.nextElementSibling.querySelectorAll('[data-post-category]')).some(post => !post.hidden);
        year.hidden = !hasPosts;
        year.nextElementSibling.hidden = !hasPosts;
      });

      pagination.hidden = pageCount <= 1;
      previous.disabled = currentPage === 1;
      next.disabled = currentPage === pageCount;
      numberList.replaceChildren();
      if (pageCount > 1) {
        const pages = new Set([1, pageCount, currentPage - 1, currentPage, currentPage + 1]);
        let last = 0;
        for (const page of Array.from(pages).filter(page => page >= 1 && page <= pageCount).sort((a, b) => a - b)) {
          if (page - last > 1) {
            const ellipsis = document.createElement('span');
            ellipsis.className = 'post-page-ellipsis';
            ellipsis.textContent = '…';
            ellipsis.setAttribute('aria-hidden', 'true');
            numberList.append(ellipsis);
          }
          const button = document.createElement('button');
          button.type = 'button';
          button.dataset.page = String(page);
          button.textContent = String(page);
          button.setAttribute('aria-label', `Page ${page}`);
          if (page === currentPage) button.setAttribute('aria-current', 'page');
          numberList.append(button);
          last = page;
        }
      }
      status.textContent = matching.length ? `Page ${currentPage} of ${pageCount}, showing ${visible.size} posts.` : 'No posts in this category.';
      if (focusTarget) {
        const target = focusTarget === 'page' ? numberList.querySelector(`[data-page="${currentPage}"]`) : pagination.querySelector(`[data-page-direction="${focusTarget}"]`);
        target?.focus({ preventScroll: true });
      }
    }

    filters.forEach(button => button.addEventListener('click', () => {
      category = button.dataset.postFilter;
      currentPage = 1;
      filters.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
      render();
    }));
    pagination.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button || button.disabled) return;
      const pageCount = Math.ceil(posts.filter(post => category === 'All' || post.dataset.postCategory === category).length / pageSize);
      const direction = button.dataset.pageDirection;
      const page = direction === 'previous' ? currentPage - 1 : direction === 'next' ? currentPage + 1 : Number(button.dataset.page);
      if (page < 1 || page > pageCount || page === currentPage) return;
      currentPage = page;
      render(direction || 'page');
      const motion = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
      document.getElementById('posts-list').scrollIntoView({ behavior: motion, block: 'start' });
    });
    render();
  }
})();
