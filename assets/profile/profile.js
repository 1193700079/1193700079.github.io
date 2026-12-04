(() => {
  'use strict';
  const root = document.documentElement;
  const languageButton = document.querySelector('.language-button');
  const themeButton = document.querySelector('.theme-button');
  const menuButton = document.querySelector('.menu-button');
  const navigation = document.querySelector('.primary-nav');
  const printButton = document.querySelector('.print-button');
  const setLanguage = (language) => {
    root.dataset.language = language;
    root.lang = language === 'zh' ? 'zh-CN' : 'en';
    languageButton.setAttribute('aria-pressed', String(language === 'zh'));
    languageButton.setAttribute('aria-label', language === 'zh' ? 'Switch to English' : '切换为中文');
    try { localStorage.setItem('profile-language', language); } catch (_) { /* Private browsing may disable storage. */ }
  };
  setLanguage(root.dataset.language || 'en');
  languageButton.addEventListener('click', () => setLanguage(root.dataset.language === 'zh' ? 'en' : 'zh'));
  const applyTheme = (theme) => {
    root.setAttribute('data-theme', theme);
    themeButton.setAttribute('aria-pressed', String(theme === 'dark'));
    themeButton.setAttribute('aria-label', theme === 'dark' ? '切换为浅色玻璃主题' : '切换为深色棱镜主题');
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', theme === 'dark' ? '#0b0d12' : '#eef3f8');
    try { localStorage.setItem('profile-theme', theme); } catch (_) { /* Session-only preference. */ }
  };
  if (themeButton) {
    applyTheme(root.getAttribute('data-theme') || 'light');
    themeButton.addEventListener('click', () => applyTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'));
  }
  const closeMenu = () => {
    navigation.classList.remove('is-open');
    menuButton.setAttribute('aria-expanded', 'false');
  };
  menuButton.addEventListener('click', () => {
    const open = navigation.classList.toggle('is-open');
    menuButton.setAttribute('aria-expanded', String(open));
  });
  navigation.addEventListener('click', (event) => { if (event.target.closest('a')) closeMenu(); });
  document.addEventListener('keydown', (event) => { if (event.key === 'Escape' && navigation.classList.contains('is-open')) { closeMenu(); menuButton.focus(); } });
  document.addEventListener('click', (event) => { if (!event.target.closest('.header-inner')) closeMenu(); });
  if (printButton) printButton.addEventListener('click', () => window.print());
  const revealTargets = [...document.querySelectorAll('.reveal')];
  if (revealTargets.length && 'IntersectionObserver' in window) {
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
    if (reduce.matches) {
      revealTargets.forEach((el) => el.classList.add('is-visible'));
    } else {
      const observer = new IntersectionObserver((entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) { entry.target.classList.add('is-visible'); observer.unobserve(entry.target); }
        }
      }, { threshold: 0.08, rootMargin: '0px 0px -6% 0px' });
      revealTargets.forEach((el) => observer.observe(el));
    }
  } else {
    revealTargets.forEach((el) => el.classList.add('is-visible'));
  }
})();
