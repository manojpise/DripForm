document.addEventListener('DOMContentLoaded', () => {
  // Announcement bar ticker rotation
  const announcementEl = document.getElementById('announcement-message');
  const prevBtn = document.getElementById('announcement-prev');
  const nextBtn = document.getElementById('announcement-next');
  const contactUrl = announcementEl?.querySelector('a')?.getAttribute('href') || '/contact/';

  if (announcementEl && prevBtn && nextBtn) {
    const messages = [
      {
        text: 'Remote Cohort Open — Get your personalized PDF offer letter.',
        linkLabel: 'Apply now',
        href: contactUrl,
      },
      {
        text: '7 specialized tracks in web, data, cloud, mobile, and marketing.',
        linkLabel: 'Explore tracks',
        href: '/#internship',
      },
      {
        text: 'Flexible 1 to 6 month remote schedules starting next month.',
        linkLabel: 'Start application',
        href: contactUrl,
      },
    ];
    let currentIndex = 0;

    const renderAnnouncement = () => {
      const item = messages[currentIndex];
      announcementEl.classList.remove('is-animating');
      void announcementEl.offsetWidth;
      announcementEl.textContent = `${item.text} `;
      const link = document.createElement('a');
      link.className = 'announcement-link';
      link.href = item.href;
      link.textContent = item.linkLabel;
      announcementEl.appendChild(link);
      announcementEl.classList.add('is-animating');
    };

    prevBtn.addEventListener('click', () => {
      currentIndex = (currentIndex - 1 + messages.length) % messages.length;
      renderAnnouncement();
    });

    nextBtn.addEventListener('click', () => {
      currentIndex = (currentIndex + 1) % messages.length;
      renderAnnouncement();
    });
  }

  // Sticky header elevation and home-page section scrollspy
  const siteHeader = document.querySelector('.site-header');
  const sectionNavLinks = Array.from(document.querySelectorAll('#primary-nav-links .nav-link[data-section]'));
  const sectionTargets = sectionNavLinks
    .map((link) => {
      const id = link.dataset.section;
      const el = id ? document.getElementById(id) : null;
      return el ? { id, link, el } : null;
    })
    .filter(Boolean);

  const syncHeaderScrollState = () => {
    if (siteHeader) {
      siteHeader.classList.toggle('is-scrolled', window.scrollY > 12);
    }
  };
  syncHeaderScrollState();

  if (sectionTargets.length > 0) {
    let lockedSectionId = null;
    let lockTimer = null;
    let scrollTicking = false;

    const setActiveNav = (activeId) => {
      sectionTargets.forEach(({ id, link }) => {
        if (id === activeId) {
          link.setAttribute('aria-current', id === 'home' ? 'page' : 'location');
        } else {
          link.removeAttribute('aria-current');
        }
      });
    };

    let hasScrolledPastTop = window.scrollY >= 48;

    const resolveActiveSection = () => {
      if (lockedSectionId) return lockedSectionId;

      const headerHeight = siteHeader ? siteHeader.getBoundingClientRect().height : 72;
      const doc = document.documentElement;
      const nearBottom = window.scrollY + window.innerHeight >= doc.scrollHeight - 36;

      if (window.scrollY < 48) {
        if (!hasScrolledPastTop) {
          const hashId = window.location.hash.replace(/^#/, '');
          if (hashId && sectionTargets.some((t) => t.id === hashId)) {
            return hashId;
          }
        }
        return sectionTargets[0].id;
      }

      hasScrolledPastTop = true;

      if (nearBottom) {
        return sectionTargets[sectionTargets.length - 1].id;
      }

      const activationY = headerHeight + Math.min(200, window.innerHeight * 0.28);
      let activeId = sectionTargets[0].id;

      for (const item of sectionTargets) {
        if (item.el.getBoundingClientRect().top <= activationY) {
          activeId = item.id;
        }
      }

      return activeId;
    };

    const syncActiveNav = () => {
      setActiveNav(resolveActiveSection());
    };

    const clearLock = () => {
      lockedSectionId = null;
      if (lockTimer) {
        clearTimeout(lockTimer);
        lockTimer = null;
      }
      syncActiveNav();
    };

    const cancelLockOnUserScroll = () => {
      if (lockedSectionId) clearLock();
    };

    window.addEventListener('wheel', cancelLockOnUserScroll, { passive: true });
    window.addEventListener('touchstart', cancelLockOnUserScroll, { passive: true });

    sectionTargets.forEach(({ id, link, el }) => {
      link.addEventListener('click', (event) => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        lockedSectionId = id;
        setActiveNav(id);

        const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        const behavior = reduceMotion ? 'auto' : 'smooth';
        if (id === 'home') {
          window.scrollTo({ top: 0, behavior });
        } else {
          el.scrollIntoView({
            behavior,
            block: 'start',
          });
        }

        if (window.location.hash !== `#${id}`) {
          history.pushState(null, '', `#${id}`);
        }

        if (lockTimer) clearTimeout(lockTimer);
        lockTimer = setTimeout(clearLock, reduceMotion ? 60 : 850);
      });
    });

    if ('onscrollend' in window) {
      window.addEventListener('scrollend', () => {
        if (lockedSectionId) clearLock();
        else syncActiveNav();
      });
    }

    window.addEventListener(
      'scroll',
      () => {
        syncHeaderScrollState();
        if (!scrollTicking) {
          scrollTicking = true;
          requestAnimationFrame(() => {
            scrollTicking = false;
            syncActiveNav();
          });
        }
      },
      { passive: true }
    );

    window.addEventListener('hashchange', () => {
      const hashId = window.location.hash.replace(/^#/, '');
      if (hashId && sectionTargets.some((t) => t.id === hashId)) {
        lockedSectionId = hashId;
        setActiveNav(hashId);
        if (lockTimer) clearTimeout(lockTimer);
        lockTimer = setTimeout(clearLock, 400);
      } else {
        syncActiveNav();
      }
    });

    const initialHash = window.location.hash.replace(/^#/, '');
    if (initialHash && sectionTargets.some((t) => t.id === initialHash)) {
      lockedSectionId = initialHash;
      setActiveNav(initialHash);
      lockTimer = setTimeout(clearLock, 400);
    } else {
      syncActiveNav();
    }

    if (siteHeader) {
      requestAnimationFrame(() => siteHeader.classList.add('nav-ready'));
    }
  } else {
    window.addEventListener('scroll', syncHeaderScrollState, { passive: true });
    if (siteHeader) {
      requestAnimationFrame(() => siteHeader.classList.add('nav-ready'));
    }
  }

  // Mobile navigation toggle
  const menuButton = document.querySelector('.menu-button');
  const navList = document.getElementById('primary-nav-links');

  if (menuButton && navList) {
    const closeMenu = () => {
      navList.classList.remove('is-open');
      menuButton.setAttribute('aria-expanded', 'false');
      menuButton.setAttribute('aria-label', 'Open navigation menu');
    };

    menuButton.addEventListener('click', () => {
      const isOpen = navList.classList.toggle('is-open');
      menuButton.setAttribute('aria-expanded', String(isOpen));
      menuButton.setAttribute('aria-label', isOpen ? 'Close navigation menu' : 'Open navigation menu');
    });

    navList.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', closeMenu);
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && navList.classList.contains('is-open')) {
        closeMenu();
        menuButton.focus();
      }
    });

    document.addEventListener('click', (event) => {
      if (
        navList.classList.contains('is-open') &&
        !navList.contains(event.target) &&
        !menuButton.contains(event.target)
      ) {
        closeMenu();
      }
    });
  }

  // Native <dialog> modals for Terms & Privacy
  document.querySelectorAll('[data-dialog-open]').forEach((trigger) => {
    trigger.addEventListener('click', () => {
      const dialogId = trigger.getAttribute('data-dialog-open');
      const dialog = dialogId ? document.getElementById(dialogId) : null;
      if (dialog && typeof dialog.showModal === 'function') {
        dialog.showModal();
      }
    });
  });

  document.querySelectorAll('[data-dialog-close]').forEach((closeBtn) => {
    closeBtn.addEventListener('click', () => {
      closeBtn.closest('dialog')?.close();
    });
  });

  document.querySelectorAll('dialog.info-dialog').forEach((dialog) => {
    dialog.addEventListener('click', (event) => {
      if (event.target === dialog) {
        dialog.close();
      }
    });
  });

  // Newsletter form submission
  const newsForm = document.getElementById('newsletter-form');
  const newsEmail = document.getElementById('newsletter-email');
  const newsStatus = document.getElementById('newsletter-status');

  if (newsForm && newsEmail && newsStatus) {
    newsEmail.addEventListener('input', () => {
      if (newsStatus.classList.contains('is-error') && newsEmail.checkValidity()) {
        newsStatus.textContent = '';
        newsStatus.classList.remove('is-error');
        newsEmail.setAttribute('aria-invalid', 'false');
      }
    });

    newsForm.addEventListener('submit', (event) => {
      event.preventDefault();
      const email = newsEmail.value.trim();

      if (!email || !newsEmail.checkValidity()) {
        newsStatus.classList.add('is-error');
        newsStatus.textContent = 'Please enter a valid email address (for example, you@example.com).';
        newsEmail.setAttribute('aria-invalid', 'true');
        newsEmail.focus();
        return;
      }

      newsStatus.classList.remove('is-error');
      newsEmail.setAttribute('aria-invalid', 'false');
      newsStatus.textContent = `Thanks! Updates will be sent to ${email}.`;
      newsForm.reset();
    });
  }

  // Contact / Internship Application Form UX
  const contactForm = document.getElementById('contact-form');
  const submitBtn = document.getElementById('contact-submit');

  if (contactForm && submitBtn) {
    const supportsUserInvalid = CSS.supports('selector(:user-invalid)');
    const fields = Array.from(contactForm.querySelectorAll('input, select, textarea')).filter(
      (el) => el.type !== 'hidden'
    );
    const interacted = new WeakMap();

    const syncCustomValidity = (field) => {
      if (field.id === 'id_name') {
        const trimmed = field.value.trim();
        if (trimmed.length > 0 && trimmed.length < 2) {
          field.setCustomValidity('Please enter at least 2 characters for your full name.');
          return;
        }
      }
      field.setCustomValidity('');
    };

    const getFriendlyError = (field) => {
      syncCustomValidity(field);
      if (field.validity.valid) return '';
      if (field.validity.customError) {
        return field.validationMessage;
      }
      if (field.validity.valueMissing) {
        if (field.tagName === 'SELECT') {
          return 'Please select an option from the list.';
        }
        return 'This field is required.';
      }
      if (field.validity.typeMismatch && field.type === 'email') {
        return 'Enter an email address in the format you@example.com.';
      }
      if (field.validity.tooShort) {
        return `Please enter at least ${field.minLength} characters.`;
      }
      return field.validationMessage || 'Please check this field.';
    };

    const updateFieldUI = (field, showInvalid) => {
      const group = field.closest('.form-group');
      const errorBox = document.getElementById(`${field.id}-client-error`);
      const errorText = errorBox?.querySelector('.error-text');
      const hintId = `${field.id}-hint`;
      const serverErrId = `${field.id}-errors`;
      const describedIds = [];

      if (document.getElementById(hintId)) describedIds.push(hintId);
      if (group?.classList.contains('has-server-error') && document.getElementById(serverErrId)) {
        describedIds.push(serverErrId);
      }

      const message = getFriendlyError(field);
      const isInvalid = Boolean(showInvalid && message);
      const hasServerErr = Boolean(group?.classList.contains('has-server-error'));

      group?.classList.toggle('is-field-invalid', isInvalid);

      if (!supportsUserInvalid) {
        field.classList.toggle('user-invalid-fallback', isInvalid);
        field.classList.toggle('user-valid-fallback', Boolean(showInvalid && !message));
      }

      field.setAttribute('aria-invalid', isInvalid || hasServerErr ? 'true' : 'false');

      if (errorBox && errorText) {
        errorText.textContent = isInvalid ? message : '';
        errorBox.hidden = !isInvalid;
        if (isInvalid) {
          describedIds.push(errorBox.id);
        }
      }

      if (describedIds.length) {
        field.setAttribute('aria-describedby', describedIds.join(' '));
      } else {
        field.removeAttribute('aria-describedby');
      }
    };

    fields.forEach((field) => {
      updateFieldUI(field, false);

      field.addEventListener('blur', () => {
        const state = interacted.get(field) || { dirty: false, blurred: false };
        state.blurred = true;
        interacted.set(field, state);
        if (state.dirty) {
          updateFieldUI(field, true);
        }
      });

      field.addEventListener('input', () => {
        const state = interacted.get(field) || { dirty: false, blurred: false };
        state.dirty = true;
        interacted.set(field, state);

        const group = field.closest('.form-group');
        if (group?.classList.contains('has-server-error')) {
          group.classList.remove('has-server-error');
        }

        syncCustomValidity(field);
        if (state.blurred || field.getAttribute('aria-invalid') === 'true') {
          updateFieldUI(field, !field.validity.valid);
        }
      });

      field.addEventListener('change', () => {
        const state = interacted.get(field) || { dirty: false, blurred: false };
        state.dirty = true;
        state.blurred = true;
        interacted.set(field, state);
        updateFieldUI(field, true);
      });
    });

    // Live offer summary preview
    const domainSelect = document.getElementById('id_domain');
    const durationSelect = document.getElementById('id_duration');
    const summaryDomain = document.getElementById('summary-domain');
    const summaryDuration = document.getElementById('summary-duration');

    const updateSummary = () => {
      if (domainSelect && summaryDomain) {
        const opt = domainSelect.options[domainSelect.selectedIndex];
        summaryDomain.textContent = domainSelect.value && opt ? opt.text : 'Select a domain';
      }
      if (durationSelect && summaryDuration) {
        const opt = durationSelect.options[durationSelect.selectedIndex];
        summaryDuration.textContent = opt ? opt.text : '1 month';
      }
    };

    if (domainSelect && durationSelect) {
      updateSummary();
      domainSelect.addEventListener('change', updateSummary);
      durationSelect.addEventListener('change', updateSummary);
    }

    contactForm.addEventListener('submit', (event) => {
      let firstInvalid = null;

      fields.forEach((field) => {
        interacted.set(field, { dirty: true, blurred: true });
        if (!field.checkValidity()) {
          updateFieldUI(field, true);
          if (!firstInvalid) firstInvalid = field;
        } else {
          updateFieldUI(field, false);
        }
      });

      if (firstInvalid) {
        event.preventDefault();
        firstInvalid.focus();
        return;
      }

      submitBtn.disabled = true;
      submitBtn.classList.add('is-submitting');
      const btnText = submitBtn.querySelector('.submit-btn-text');
      if (btnText) {
        btnText.textContent = 'Sending Offer Letter...';
      }
    });
  }
});
