document.addEventListener('DOMContentLoaded', () => {
  const links = document.querySelectorAll('.sidebar-nav .nav-link');
  const path = window.location.pathname;

  links.forEach(link => {
    const href = link.getAttribute('href');
    if (href && href !== '#' && path === href) {
      link.classList.add('active');
    }
  });
});