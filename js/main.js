(() => {
  'use strict';

  const root = document.documentElement;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const header = document.getElementById('site-header');
  const progressBar = document.getElementById('scroll-progress-bar');
  const heroBg = document.getElementById('hero-bg');
  const menuToggle = document.getElementById('menu-toggle');
  const mobileMenu = document.getElementById('mobile-menu');

  /* ----------------------------------------------------------------------
     Mobile navigation
     ---------------------------------------------------------------------- */
  const setMenu = (open) => {
    if (!menuToggle || !mobileMenu) return;
    menuToggle.setAttribute('aria-expanded', String(open));
    menuToggle.setAttribute('aria-label', open ? menuToggle.dataset.labelClose : menuToggle.dataset.labelOpen);
    mobileMenu.classList.toggle('is-open', open);
    mobileMenu.setAttribute('aria-hidden', String(!open));
    if (open) {
      mobileMenu.removeAttribute('inert');
    } else {
      mobileMenu.setAttribute('inert', '');
    }
    document.body.classList.toggle('menu-open', open);
  };

  if (menuToggle && mobileMenu) {
    menuToggle.addEventListener('click', () => {
      setMenu(menuToggle.getAttribute('aria-expanded') !== 'true');
    });

    mobileMenu.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => setMenu(false));
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && menuToggle.getAttribute('aria-expanded') === 'true') {
        setMenu(false);
        menuToggle.focus();
      }
    });

    const desktopMq = window.matchMedia('(min-width: 1161px)');
    const closeOnDesktop = (event) => {
      if (event.matches) setMenu(false);
    };
    if (desktopMq.addEventListener) {
      desktopMq.addEventListener('change', closeOnDesktop);
    } else if (desktopMq.addListener) {
      desktopMq.addListener(closeOnDesktop);
    }
  }

  /* ----------------------------------------------------------------------
     Language switcher: remember the choice for the next visit
     ---------------------------------------------------------------------- */
  document.querySelectorAll('.lang-switch a').forEach((link) => {
    link.addEventListener('click', () => {
      try {
        localStorage.setItem('lang', link.hreflang);
      } catch (error) {
        /* storage blocked: the referrer check still keeps the choice */
      }
    });
  });

  /* ----------------------------------------------------------------------
     Header state, reading progress, hero parallax, active nav link
     ---------------------------------------------------------------------- */
  const navLinks = Array.from(document.querySelectorAll('.desktop-nav a[data-nav]'));
  const sections = navLinks
    .map((link) => document.getElementById(link.dataset.nav))
    .filter(Boolean);

  let ticking = false;

  const updateScroll = () => {
    const y = window.scrollY;
    const max = root.scrollHeight - window.innerHeight;

    if (header) {
      header.classList.toggle('is-scrolled', y > 24);
    }

    if (progressBar) {
      const progress = max > 0 ? Math.min(1, Math.max(0, y / max)) : 0;
      progressBar.style.width = `${(progress * 100).toFixed(2)}%`;
    }

    if (heroBg && !reduceMotion.matches && y < window.innerHeight * 1.1) {
      heroBg.style.transform = `translate3d(0, ${(y * 0.16).toFixed(1)}px, 0) scale(1.04)`;
    }

    let currentId = '';
    const probe = y + window.innerHeight * 0.36;
    sections.forEach((section) => {
      if (section.offsetTop <= probe) currentId = section.id;
    });
    if (max > 0 && y >= max - 4) {
      currentId = sections.length ? sections[sections.length - 1].id : currentId;
    }
    navLinks.forEach((link) => {
      link.classList.toggle('is-active', link.dataset.nav === currentId);
    });

    ticking = false;
  };

  const requestScrollUpdate = () => {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(updateScroll);
    }
  };

  window.addEventListener('scroll', requestScrollUpdate, { passive: true });
  window.addEventListener('resize', requestScrollUpdate);
  updateScroll();

  /* ----------------------------------------------------------------------
     Scroll reveal
     ---------------------------------------------------------------------- */
  const revealEls = Array.from(document.querySelectorAll('.reveal'));
  if ('IntersectionObserver' in window && !reduceMotion.matches) {
    const revealObserver = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -6% 0px' }
    );
    revealEls.forEach((el) => revealObserver.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('is-visible'));
  }

  /* ----------------------------------------------------------------------
     Animated figures in the stats bar
     ---------------------------------------------------------------------- */
  const counters = Array.from(document.querySelectorAll('[data-count]'));

  const animateCounter = (el) => {
    const target = Number(el.dataset.count);
    if (!Number.isFinite(target)) return;
    const duration = 1300;
    const startTime = performance.now();

    const tick = (now) => {
      const progress = Math.min(1, (now - startTime) / duration);
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = String(Math.round(target * eased));
      if (progress < 1) {
        window.requestAnimationFrame(tick);
      } else {
        el.textContent = String(target);
      }
    };
    window.requestAnimationFrame(tick);
  };

  if ('IntersectionObserver' in window && !reduceMotion.matches) {
    const counterObserver = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            animateCounter(entry.target);
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.6 }
    );
    counters.forEach((counter) => counterObserver.observe(counter));
  }

  const onMotionChange = (event) => {
    if (event.matches) {
      revealEls.forEach((el) => el.classList.add('is-visible'));
      counters.forEach((counter) => {
        counter.textContent = String(counter.dataset.count);
      });
      if (heroBg) heroBg.style.transform = '';
      updateScroll();
    }
  };
  if (reduceMotion.addEventListener) {
    reduceMotion.addEventListener('change', onMotionChange);
  } else if (reduceMotion.addListener) {
    reduceMotion.addListener(onMotionChange);
  }
})();
