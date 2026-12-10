document.addEventListener('DOMContentLoaded', () => {
  // Mobile navigation toggle
  const menuButton = document.querySelector('.menu-button');
  const navList = document.getElementById('primary-nav-links');

  if (menuButton && navList) {
    const closeMenu = () => {
      navList.classList.remove('is-open');
      menuButton.setAttribute('aria-expanded', 'false');
    };

    menuButton.addEventListener('click', () => {
      const isOpen = navList.classList.toggle('is-open');
      menuButton.setAttribute('aria-expanded', String(isOpen));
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

  // Newsletter form submission
  const newsForm = document.getElementById('newsletter-form');
  const newsEmail = document.getElementById('newsletter-email');
  const newsStatus = document.getElementById('newsletter-status');

  if (newsForm && newsEmail && newsStatus) {
    newsForm.addEventListener('submit', (event) => {
      event.preventDefault();
      const email = newsEmail.value.trim();

      if (!email || !newsEmail.checkValidity()) {
        newsStatus.style.color = '#b91c1c';
        newsStatus.textContent = 'Please enter a valid email address.';
        newsEmail.focus();
        return;
      }

      newsStatus.style.color = '#166534';
      newsStatus.textContent = `Thank you for subscribing! Updates will be sent to ${email}.`;
      newsForm.reset();
    });
  }
});
