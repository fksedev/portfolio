(function () {
  'use strict';

  const nav = document.getElementById('nav');
  const navToggle = document.getElementById('navToggle');
  const navLinks = document.getElementById('navLinks');
  const contactForm = document.getElementById('contactForm');
  const submitBtn = document.getElementById('submitBtn');

  // Sticky nav background on scroll
  window.addEventListener('scroll', () => {
    nav.classList.toggle('scrolled', window.scrollY > 20);
  }, { passive: true });

  // Mobile menu toggle
  navToggle.addEventListener('click', () => {
    const isOpen = navLinks.classList.toggle('open');
    navToggle.classList.toggle('active', isOpen);
    navToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
  });

  // Close mobile menu on link click
  navLinks.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => {
      navToggle.classList.remove('active');
      navLinks.classList.remove('open');
      navToggle.setAttribute('aria-expanded', 'false');
    });
  });

  // Scroll reveal animations
  const revealElements = document.querySelectorAll('.reveal');
  const revealObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry, i) => {
        if (entry.isIntersecting) {
          setTimeout(() => entry.target.classList.add('visible'), i * 80);
          revealObserver.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.1, rootMargin: '0px 0px -40px 0px' }
  );
  revealElements.forEach(el => revealObserver.observe(el));

  // Contact form — redirect back after FormSubmit success
  const formNext = document.getElementById('formNext');
  const formSuccess = document.getElementById('formSuccess');
  if (formNext) {
    formNext.value = `${window.location.origin}${window.location.pathname}#contact-sent`;
  }
  if (window.location.hash === '#contact-sent' && formSuccess && contactForm) {
    formSuccess.hidden = false;
    contactForm.hidden = true;
    history.replaceState(null, '', `${window.location.pathname}#contact`);
  }
  if (contactForm) {
    contactForm.addEventListener('submit', () => {
      const btnText = submitBtn.querySelector('.btn-text');
      const btnLoading = submitBtn.querySelector('.btn-loading');
      btnText.hidden = true;
      btnLoading.hidden = false;
      submitBtn.disabled = true;
    });
  }

  // Highlight active nav section
  const sections = document.querySelectorAll('section[id]');
  const navItems = navLinks.querySelectorAll('a[href^="#"]');

  const sectionObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const id = entry.target.getAttribute('id');
          navItems.forEach(item => {
            item.style.color = item.getAttribute('href') === `#${id}`
              ? 'var(--text-heading)'
              : '';
          });
        }
      });
    },
    { threshold: 0.3, rootMargin: `-${nav.offsetHeight}px 0px -50% 0px` }
  );
  sections.forEach(section => sectionObserver.observe(section));

  // App image carousels
  document.querySelectorAll('[data-carousel]').forEach(carousel => {
    const track = carousel.querySelector('.carousel-track');
    const dots = carousel.querySelectorAll('.carousel-dot');
    const slides = track.querySelectorAll('img');
    let current = 0;
    let interval;

    function goTo(index) {
      current = index;
      track.style.transform = `translateX(-${current * 100}%)`;
      dots.forEach((dot, i) => dot.classList.toggle('active', i === current));
    }

    dots.forEach(dot => {
      dot.addEventListener('click', () => {
        goTo(Number(dot.dataset.slide));
        clearInterval(interval);
        interval = setInterval(() => goTo((current + 1) % slides.length), 5000);
      });
    });

    interval = setInterval(() => goTo((current + 1) % slides.length), 5000);
  });

  // Image lightbox — full-screen preview with prev/next
  const lightbox = document.getElementById('lightbox');
  const lightboxImage = document.getElementById('lightboxImage');
  const lightboxCounter = document.getElementById('lightboxCounter');
  const lightboxPrev = document.getElementById('lightboxPrev');
  const lightboxNext = document.getElementById('lightboxNext');
  const lightboxClose = lightbox.querySelector('.lightbox-close');
  let lightboxImages = [];
  let lightboxIndex = 0;

  function getGalleryImages(img) {
    const track = img.closest('.carousel-track');
    if (track) return [...track.querySelectorAll('img')];
    const gallery = img.closest('.case-gallery');
    if (gallery) return [...gallery.querySelectorAll('img')];
    return [img];
  }

  function updateLightbox() {
    const img = lightboxImages[lightboxIndex];
    lightboxImage.src = img.src;
    lightboxImage.alt = img.alt;
    lightboxCounter.textContent = `${lightboxIndex + 1} / ${lightboxImages.length}`;
    const single = lightboxImages.length <= 1;
    lightboxPrev.disabled = single;
    lightboxNext.disabled = single;
    lightboxPrev.hidden = single;
    lightboxNext.hidden = single;
  }

  function openLightbox(images, index, options = {}) {
    lightboxImages = images;
    lightboxIndex = index;
    lightbox.classList.toggle('lightbox-profile', !!options.profile);
    updateLightbox();
    lightbox.hidden = false;
    document.body.classList.add('lightbox-open');
    lightboxClose.focus();
  }

  function closeLightbox() {
    lightbox.hidden = true;
    lightbox.classList.remove('lightbox-profile');
    document.body.classList.remove('lightbox-open');
    lightboxImage.src = '';
  }

  function stepLightbox(delta) {
    if (lightboxImages.length <= 1) return;
    lightboxIndex = (lightboxIndex + delta + lightboxImages.length) % lightboxImages.length;
    updateLightbox();
  }

  document.querySelectorAll('.app-carousel .carousel-track img, .case-gallery img').forEach(img => {
    img.addEventListener('click', (e) => {
      e.stopPropagation();
      const gallery = getGalleryImages(img);
      openLightbox(gallery, gallery.indexOf(img));
    });
  });

  document.querySelectorAll('[data-profile-lightbox]').forEach(btn => {
    btn.addEventListener('click', () => {
      const img = btn.querySelector('img');
      if (img) openLightbox([img], 0, { profile: true });
    });
  });

  // Nav profile — dropdown menu (GitHub-style)
  const profileMenu = document.getElementById('profileMenu');
  const navProfileBtn = document.getElementById('navProfileBtn');
  const navProfileWrap = document.querySelector('.nav-profile-wrap');

  function isProfileMenuOpen() {
    return profileMenu && !profileMenu.hidden;
  }

  function openProfileMenu() {
    if (!profileMenu) return;
    profileMenu.hidden = false;
    navProfileBtn?.classList.add('is-open');
    navProfileBtn?.setAttribute('aria-expanded', 'true');
  }

  function closeProfileMenu() {
    if (!profileMenu) return;
    profileMenu.hidden = true;
    navProfileBtn?.classList.remove('is-open');
    navProfileBtn?.setAttribute('aria-expanded', 'false');
  }

  function toggleProfileMenu() {
    if (isProfileMenuOpen()) closeProfileMenu();
    else openProfileMenu();
  }

  navProfileBtn?.addEventListener('click', (e) => {
    e.stopPropagation();
    toggleProfileMenu();
  });

  profileMenu?.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => closeProfileMenu());
  });

  document.addEventListener('click', (e) => {
    if (!isProfileMenuOpen()) return;
    if (!navProfileWrap?.contains(e.target)) closeProfileMenu();
  });

  document.addEventListener('keydown', (e) => {
    if (isProfileMenuOpen() && e.key === 'Escape') {
      closeProfileMenu();
      navProfileBtn?.focus();
    }
  });

  lightbox.querySelectorAll('[data-lightbox-close]').forEach(el => {
    el.addEventListener('click', closeLightbox);
  });

  lightboxPrev.addEventListener('click', (e) => {
    e.stopPropagation();
    stepLightbox(-1);
  });

  lightboxNext.addEventListener('click', (e) => {
    e.stopPropagation();
    stepLightbox(1);
  });

  document.addEventListener('keydown', (e) => {
    if (!lightbox.hidden) {
      if (e.key === 'Escape') closeLightbox();
      if (e.key === 'ArrowLeft') stepLightbox(-1);
      if (e.key === 'ArrowRight') stepLightbox(1);
    }
  });

  // Upwork profile: prefer Freelancer Plus vanity URL, fall back to permanent ID URL.
  // Both were verified live; vanity needs Plus, stable ID always works.
  const UPWORK_VANITY = 'https://www.upwork.com/freelancers/faizankhaliq';
  const UPWORK_STABLE = 'https://www.upwork.com/freelancers/~0139bf00dbe34dcc1f';
  const UPWORK_CACHE_KEY = 'upworkProfileUrl:v1';
  const UPWORK_CACHE_TTL_MS = 6 * 60 * 60 * 1000;

  function applyUpworkUrl(url) {
    document.querySelectorAll('[data-upwork-link]').forEach((link) => {
      link.href = url;
      link.dataset.upworkVanity = UPWORK_VANITY;
      link.dataset.upworkStable = UPWORK_STABLE;
      link.dataset.upworkResolved = url === UPWORK_VANITY ? 'vanity' : 'stable';
      link.title =
        url === UPWORK_VANITY
          ? 'Upwork custom profile URL (Freelancer Plus)'
          : 'Upwork permanent profile URL';
    });
  }

  function readCachedUpworkUrl() {
    try {
      const raw = localStorage.getItem(UPWORK_CACHE_KEY);
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      if (!parsed || !parsed.url || !parsed.checkedAt) return null;
      if (Date.now() - parsed.checkedAt > UPWORK_CACHE_TTL_MS) return null;
      if (parsed.url !== UPWORK_VANITY && parsed.url !== UPWORK_STABLE) return null;
      return parsed.url;
    } catch (_) {
      return null;
    }
  }

  function cacheUpworkUrl(url) {
    try {
      localStorage.setItem(
        UPWORK_CACHE_KEY,
        JSON.stringify({ url, checkedAt: Date.now() })
      );
    } catch (_) { /* ignore quota / private mode */ }
  }

  function looksLikeUpworkProfile(text) {
    const lower = String(text || '').toLowerCase();
    if (
      lower.includes('profile is not available') ||
      lower.includes('page not found') ||
      lower.includes('we can\'t find that page')
    ) {
      return false;
    }
    return (
      lower.includes('faizan') ||
      lower.includes('job success') ||
      lower.includes('top rated') ||
      lower.includes('freelancer')
    );
  }

  async function fetchTextWithTimeout(url, timeoutMs) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const res = await fetch(url, {
        method: 'GET',
        mode: 'cors',
        credentials: 'omit',
        cache: 'no-store',
        redirect: 'follow',
        signal: controller.signal,
      });
      if (!res.ok) return null;
      return await res.text();
    } catch (_) {
      return null;
    } finally {
      clearTimeout(timer);
    }
  }

  async function probeUpworkUrl(url) {
    // 1) Direct (usually blocked by Upwork CORS)
    const direct = await fetchTextWithTimeout(url, 2500);
    if (direct != null) return looksLikeUpworkProfile(direct);

    // 2) Public text proxy so the portfolio can detect Plus vanity expiry
    const proxied = await fetchTextWithTimeout(
      `https://r.jina.ai/http://${url.replace(/^https?:\/\//, '')}`,
      4500
    );
    if (proxied != null) return looksLikeUpworkProfile(proxied);

    return null;
  }

  async function resolveUpworkProfileUrl() {
    const cached = readCachedUpworkUrl();
    applyUpworkUrl(cached || UPWORK_VANITY);

    const vanityOk = await probeUpworkUrl(UPWORK_VANITY);
    if (vanityOk === true) {
      cacheUpworkUrl(UPWORK_VANITY);
      applyUpworkUrl(UPWORK_VANITY);
      return;
    }
    if (vanityOk === false) {
      cacheUpworkUrl(UPWORK_STABLE);
      applyUpworkUrl(UPWORK_STABLE);
      return;
    }

    // Probe inconclusive (network/CORS): keep preferred vanity; stable remains as data fallback.
    applyUpworkUrl(cached || UPWORK_VANITY);
  }

  resolveUpworkProfileUrl();

  // Multi-variant app tabs (e.g. Daadi's Kitchen — User / Driver / Manager)
  document.querySelectorAll('[data-app-tabs]').forEach(card => {
    const tabs = card.querySelectorAll('.app-variant-tab');
    const panels = card.querySelectorAll('.carousel-panel');

    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        const target = tab.dataset.tab;
        tabs.forEach(t => {
          const isActive = t === tab;
          t.classList.toggle('active', isActive);
          t.setAttribute('aria-selected', isActive);
        });
        panels.forEach(panel => {
          const isActive = panel.dataset.panel === target;
          panel.classList.toggle('active', isActive);
          panel.hidden = !isActive;
        });
      });
    });
  });
})();
